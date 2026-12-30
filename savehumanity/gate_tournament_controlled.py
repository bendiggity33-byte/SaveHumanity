"""Controlled validation-gate tournament on IDENTICAL settled opportunities.

WHY THIS EXISTS (2026-12-30)
----------------------------
Earlier tournaments (gate_tournament.py, backtest_tournament.py,
gate_sweep__shf7b3867f.py) answered this question with model-implied EV and
mark-to-market proxies because the demo DB then had no settled signals.
They also scored "model" performance with the market-blended probability.
This module re-runs the tournament the controlled way, on the only ground
truth that exists: settled signals joined to verified Kalshi resolutions
(the signal_roi universe), with per-event clustered uncertainty.

DESIGN (no leakage, no repeated-event inflation)
-------------------------------------------------
- Universe: every resolved signal (seed-synthetic excluded, lookahead
  excluded by signal_roi.classify), each carrying its RECORDED gate
  outcomes and its realised net-of-taker-fee PnL for one hypothetical
  contract at the recorded price. Counterfactual — never actual trading.
- Gate-count sweep k = 1..10 on the identical universe: qualify iff
  recorded passes >= k AND hard gates (provenance, risk_limits) pass.
  The production rule (75% of 10 → k=8, hard gates) is one row of the
  table, compared against every alternative on the same rows.
- Threshold sweep repeats k as fractions 0.50..1.00 — same thing viewed
  as the policy actually written in Config.min_gate_fraction.
- Ablation: for each gate, (a) requiring it on top of the k=8 rule and
  (b) the k=8 rule with that gate dropped from the roster (research
  only; dropping a hard gate is reported to quantify it, never proposed
  as an emitting configuration).
- Independent-EV variant: EDGE_EV recomputed from the reconstructed
  INDEPENDENT probability where available (probability_independence),
  because recorded EDGE_EV/EDGE_VS_MARKET outcomes for legacy 001/005
  rows were computed from the market-blended probability. Rows without a
  reconstruction are excluded from the variant and counted.
- Uncertainty: event-cluster bootstrap (resample whole games/events).
  63 settled signals on 16 games is NOT n=63 evidence; the table prints
  unique events next to every n, and verdicts refuse significance below
  20 independent events regardless of the per-signal p-value.
- Breakdowns at the production rule (k=8): by category and price band.

Negative results are results: if no gate count separates from zero, the
report says so. Nothing here promotes a configuration; ranking for
promotion must be out-of-sample (see probability_independence
walk-forward), and this settled sample IS the (only) labelled history —
tuning k on it and then claiming the tuned k works would be overfitting,
so the tournament's job is measurement, not selection.

CLI:
    python -m savehumanity.gate_tournament_controlled \
        --db data/savehumanity.db \
        --out-md reports/GATE_TOURNAMENT_CONTROLLED.md \
        --out-json data/gate_tournament_controlled.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

from .probability_independence import event_cluster_bootstrap_ci
from .trade_accounting import _fee_estimate

HARD_GATES = ("provenance", "risk_limits")
BOOTSTRAP_SEED = 20261230
N_BOOT = 1000
MIN_EVENTS_DIRECTIONAL = 20


def _canonical(name: str) -> str:
    from .validation import canonical_gate_key
    return canonical_gate_key(name)


def load_resolved_rows(db_path: str | Path) -> dict:
    """Resolved-signal universe (signal_roi classify) + independent probs."""
    from . import signal_roi
    from .db import connect_readonly
    from .probability_independence import load_settled_signal_rows
    conn = connect_readonly(db_path)
    try:
        signals = signal_roi.load_universe(conn)
        ctx = signal_roi.build_settlement_index(conn, None, want_finals=False)
        rows = signal_roi.classify(signals, ctx, sources=("resolutions",))
    finally:
        conn.close()
    resolved = [r for r in rows if r.get("bucket") == signal_roi.BUCKET_RESOLVED]
    # Independent-probability reconstruction per signal (legacy-aware).
    indep_by_id = {}
    try:
        loaded = load_settled_signal_rows(db_path)
        indep_by_id = {r["signal_id"]: r for r in loaded["rows"]}
    except Exception:
        indep_by_id = {}
    out = []
    for r in resolved:
        gates = {_canonical(k): bool(v) for k, v in (r.get("gates") or {}).items()}
        row = dict(r)
        row["gates_canonical"] = gates
        row["gates_passed_canon"] = sum(1 for v in gates.values() if v)
        row["event_key"] = r.get("game_id") or str(r.get("ticker") or "").rsplit("-", 1)[0]
        rec = indep_by_id.get(r.get("id"))
        row["p_independent"] = rec["p_independent"] if rec else None
        row["estimator_a"] = rec["estimator_a"] if rec else None
        row["independent_source"] = rec["independent_source"] if rec else None
        out.append(row)
    return {"rows": out,
            "n_signals_total": len(rows),
            "n_resolved": len(out),
            "n_excluded_non_resolved": len(rows) - len(out)}


def _independent_ev_pass(row: dict, cfg) -> bool | None:
    """EDGE_EV recomputed on the independent probability (None = unknown)."""
    p = row.get("p_independent")
    if p is None:
        # v1 rows: estimator A is the only market-free leg; EV on A is the
        # honest independent-EV statement available for those rows.
        p = row.get("estimator_a")
    if p is None or row.get("price_usd") is None:
        return None
    from .staking import ev_per_contract
    return ev_per_contract(float(p), float(row["price_usd"]), cfg.fee_rate) \
        >= cfg.min_ev_per_contract_usd


def _qualifies(row: dict, *, k: int, hard=HARD_GATES,
               drop_gate: str | None = None, require_gate: str | None = None,
               independent_ev: bool = False, cfg=None) -> bool:
    gates = dict(row.get("gates_canonical") or {})
    if independent_ev:
        evp = _independent_ev_pass(row, cfg)
        if evp is None:
            return False  # variant universe: unknown EV never qualifies
        gates["edge_ev"] = evp
    if drop_gate is not None:
        gates.pop(drop_gate, None)
        hard_eff = tuple(h for h in hard if h != drop_gate)
        needed = math.ceil(0.75 * len(gates)) if gates else 10
        # dropped-roster ablation keeps the 75% FRACTION, not k=8 of 9
        if sum(1 for v in gates.values() if v) < needed:
            return False
    else:
        if sum(1 for v in gates.values() if v) < k:
            return False
        hard_eff = hard
    if any(not gates.get(h, False) for h in hard_eff):
        return False
    if require_gate is not None and not gates.get(require_gate, False):
        return False
    return True


def _roi_statistic(sample: list[dict]) -> float | None:
    stake = sum(float(r.get("stake_usd") or 0) for r in sample)
    if not stake:
        return None
    return sum(float(r.get("pnl_usd") or 0) for r in sample) / stake


def summarise(rows: list[dict], *, bootstrap: bool = True) -> dict:
    n = len(rows)
    events = {r.get("event_key") for r in rows}
    stake = sum(float(r.get("stake_usd") or 0) for r in rows)
    pnl = sum(float(r.get("pnl_usd") or 0) for r in rows)
    wins = sum(1 for r in rows if r.get("won"))
    out = {
        "n": n, "n_unique_events": len(events), "wins": wins,
        "win_rate": round(wins / n, 4) if n else None,
        "stake_usd": round(stake, 4), "pnl_net_usd": round(pnl, 4),
        "roi_net": round(pnl / stake, 4) if stake else None,
    }
    if bootstrap and rows:
        pseudo = [{"event_id": r.get("event_key"), "ts": r.get("ts"),
                   "y": 1 if r.get("won") else 0,
                   "pnl_usd": r.get("pnl_usd"), "stake_usd": r.get("stake_usd")}
                  for r in rows]
        ci = event_cluster_bootstrap_ci(pseudo, _roi_statistic,
                                        n_boot=N_BOOT, seed=BOOTSTRAP_SEED)
        out["roi_cluster_ci95"] = ci["ci95"]
        out["roi_cluster_ci_note"] = ci["note"]
    else:
        out["roi_cluster_ci95"] = None
    if len(events) < MIN_EVENTS_DIRECTIONAL:
        out["verdict"] = "NO EVIDENCE (fewer than 20 independent events)"
    elif out["roi_cluster_ci95"] and out["roi_cluster_ci95"][0] > 0:
        out["verdict"] = "POSITIVE (cluster CI excludes 0)"
    elif out["roi_cluster_ci95"] and out["roi_cluster_ci95"][1] < 0:
        out["verdict"] = "NEGATIVE (cluster CI excludes 0)"
    else:
        out["verdict"] = "INCONCLUSIVE (cluster CI includes 0)"
    return out


def run_tournament(db_path: str | Path) -> dict:
    from .config import Config
    cfg = Config()
    loaded = load_resolved_rows(db_path)
    rows = loaded["rows"]

    def sweep(*, independent_ev: bool) -> list[dict]:
        table = []
        for k in range(1, 11):
            sub = [r for r in rows if _qualifies(r, k=k, independent_ev=independent_ev, cfg=cfg)]
            entry = {"k": k, "fraction": round(k / 10, 2), **summarise(sub)}
            table.append(entry)
        return table

    k_sweep = sweep(independent_ev=False)
    k_sweep_indep_ev = sweep(independent_ev=True)
    # No-hard sweep: on the canonical DB the hard RISK_LIMITS gate passes on
    # only a handful of rows (it encodes "an authenticated demo client was
    # execution-ready that cycle"), which flattens the k sweep. This variant
    # isolates the gate-COUNT effect from the hard-gate filter. Research
    # only — emitting configurations always keep the hard gates.
    k_sweep_no_hard = []
    for k in range(1, 11):
        sub = [r for r in rows if _qualifies(r, k=k, hard=())]
        k_sweep_no_hard.append({"k": k, "fraction": round(k / 10, 2), **summarise(sub)})
    n_indep_ev_known = sum(1 for r in rows if _independent_ev_pass(r, cfg) is not None)

    production = [entry for entry in k_sweep if entry["k"] == 8][0]

    # Ablation at the production rule.
    gate_keys = sorted({k for r in rows for k in (r.get("gates_canonical") or {})})
    ablation = []
    for g in gate_keys:
        required = [r for r in rows if _qualifies(r, k=8, require_gate=g)]
        dropped = [r for r in rows if _qualifies(r, k=8, drop_gate=g)]
        ablation.append({
            "gate": g,
            "is_hard_gate": g in HARD_GATES,
            "require_on_top_of_k8": summarise(required, bootstrap=False),
            "drop_from_roster_research_only": summarise(dropped, bootstrap=False),
        })

    # Single-gate discrimination (descriptive, confounded by selection).
    discrimination = []
    for g in gate_keys:
        passed = [r for r in rows if (r.get("gates_canonical") or {}).get(g)]
        failed = [r for r in rows if (r.get("gates_canonical") or {}).get(g) is False]
        sp, sf = summarise(passed, bootstrap=False), summarise(failed, bootstrap=False)
        discrimination.append({
            "gate": g,
            "pass": sp, "fail": sf,
            "roi_edge_pp_pass_minus_fail": (
                round(100 * (sp["roi_net"] - sf["roi_net"]), 1)
                if sp["roi_net"] is not None and sf["roi_net"] is not None else None),
        })

    # Breakdowns at production rule.
    prod_rows = [r for r in rows if _qualifies(r, k=8)]
    def breakdown(keyfn):
        groups: dict[str, list[dict]] = {}
        for r in prod_rows:
            groups.setdefault(str(keyfn(r)), []).append(r)
        return [{"group": gk, **summarise(v, bootstrap=False)}
                for gk, v in sorted(groups.items())]

    def price_band(r):
        p = float(r.get("price_usd") or 0)
        return ("<$0.10" if p < 0.10 else "$0.10-0.30" if p < 0.30 else
                "$0.30-0.50" if p < 0.50 else "$0.50-0.70" if p < 0.70 else
                "$0.70-0.90" if p < 0.90 else ">=$0.90")

    payload = {
        "method": "identical settled universe; recorded gates; counterfactual "
                  "1-contract net-of-taker-fee PnL; event-cluster bootstrap CIs",
        "universe": {k: loaded[k] for k in
                     ("n_signals_total", "n_resolved", "n_excluded_non_resolved")},
        "n_unique_events_universe": len({r.get("event_key") for r in rows}),
        "production_rule": {"k": 8, "fraction_of_10": 0.8,
                            "note": "Config.min_gate_fraction=0.75 requires >=8/10 "
                                    "with hard gates provenance+risk_limits",
                            **production},
        "k_sweep_recorded_gates_hard_required": k_sweep,
        "k_sweep_independent_ev_variant": k_sweep_indep_ev,
        "k_sweep_no_hard_required_research_only": k_sweep_no_hard,
        "independent_ev_rows_known": n_indep_ev_known,
        "ablation_at_k8": ablation,
        "single_gate_discrimination": discrimination,
        "breakdown_at_k8_by_category": breakdown(lambda r: r.get("category") or "UNKNOWN"),
        "breakdown_at_k8_by_price_band": breakdown(price_band),
        "breakdown_at_k8_by_strategy": breakdown(lambda r: r.get("strategy_id") or "UNKNOWN"),
        "caveats": [
            "Recorded EDGE_EV/EDGE_VS_MARKET outcomes for legacy SH-STRAT-001/005 "
            "rows were computed from the market-blended probability; the "
            "independent-EV variant recomputes EDGE_EV from the reconstructed "
            "independent probability where one exists.",
            "Gate pass/fail was recorded at signal time under the rules then in "
            "force; the tournament measures those recorded gates, it does not "
            "re-simulate signals that were never emitted.",
            "Selecting the best k on this same settled sample would overfit; "
            "k is reported, not tuned. Any adopted change needs a fresh "
            "out-of-sample window.",
            "Counterfactual PnL assumes a fill at the recorded price on every "
            "qualifying signal (no spread/slippage beyond the recorded ask, "
            "no unfilled orders). Actual demo-account results are reported "
            "separately by trade_accounting.",
            "RISK_LIMITS passing is partly a selection effect (an authenticated "
            "execution-ready client existed that cycle), so its pass-vs-fail ROI "
            "gap must not be read as the causal value of the gate.",
            "On the canonical DB the hard gates alone restrict the k sweep to a "
            "handful of rows; the no-hard sweep exists to measure the count "
            "effect, not as a candidate emitting configuration.",
        ],
    }
    payload["payload_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, default=str).encode()).hexdigest()
    return payload


def _fmt_pct(v) -> str:
    return "—" if v is None else f"{v * 100:+.1f}%"


def _fmt_ci(ci) -> str:
    if not ci:
        return "—"
    return f"[{ci[0] * 100:+.1f}%, {ci[1] * 100:+.1f}%]"


def render_markdown(payload: dict) -> str:
    L: list[str] = []
    L.append("# Controlled validation-gate tournament (2026-12-30)")
    L.append("")
    L.append("> **Counterfactual, not trading results.** Every row below is a "
             "hypothetical one-contract position at the recorded price on a "
             "settled signal, net of the published taker fee. Actual demo-account "
             "economics live in `trade_accounting` / the authoritative dashboard. "
             "Uncertainty is an **event-cluster** bootstrap: repeated signals on "
             "one game are one independent observation.")
    L.append("")
    u = payload["universe"]
    L.append(f"Universe: **{u['n_resolved']} resolved signals** on "
             f"**{payload['n_unique_events_universe']} unique events** "
             f"(of {u['n_signals_total']} stored signals; "
             f"{u['n_excluded_non_resolved']} excluded as pending/seed/lookahead).")
    L.append("")

    def sweep_table(title: str, table: list[dict]):
        L.append(f"## {title}")
        L.append("")
        L.append("| passes ≥k | n signals | unique events | win rate | net ROI (1 ctr) | event-cluster 95% CI | verdict |")
        L.append("|---|---|---|---|---|---|---|")
        for e in table:
            L.append(f"| {e['k']}/10 | {e['n']} | {e['n_unique_events']} | "
                     f"{_fmt_pct(e['win_rate'])} | {_fmt_pct(e['roi_net'])} | "
                     f"{_fmt_ci(e['roi_cluster_ci95'])} | {e['verdict']} |")
        L.append("")

    sweep_table("Gate-count sweep, recorded gates (hard gates always required)",
                payload["k_sweep_recorded_gates_hard_required"])
    sweep_table("Gate-count sweep, EDGE_EV recomputed on the INDEPENDENT probability",
                payload["k_sweep_independent_ev_variant"])
    sweep_table("Gate-count sweep WITHOUT hard gates (research only — isolates the "
                "count effect; the hard-gate filter otherwise dominates)",
                payload["k_sweep_no_hard_required_research_only"])
    L.append(f"Independent-EV variant covers {payload['independent_ev_rows_known']} "
             f"of {u['n_resolved']} resolved rows (others have no reconstructable "
             "market-free probability; see probability_independence).")
    L.append("")

    pr = payload["production_rule"]
    L.append("## Production rule in context (k=8, the current 75% rule)")
    L.append("")
    L.append(f"- Current rule: n={pr['n']} signals / {pr['n_unique_events']} events, "
             f"net ROI {_fmt_pct(pr['roi_net'])}, cluster CI {_fmt_ci(pr['roi_cluster_ci95'])} "
             f"→ **{pr['verdict']}**.")
    L.append("- The 75% threshold is k=8 of 10. Compare every row of the sweep "
             "before moving it; do not tune k on this same sample.")
    L.append("")

    L.append("## Gate ablation at k=8 (descriptive — same small sample)")
    L.append("")
    L.append("| gate | hard? | requiring it: n/events/ROI | dropping it*: n/events/ROI |")
    L.append("|---|---|---|---|")
    for a in payload["ablation_at_k8"]:
        rq, dr = a["require_on_top_of_k8"], a["drop_from_roster_research_only"]
        L.append(f"| {a['gate']} | {'yes' if a['is_hard_gate'] else 'no'} | "
                 f"{rq['n']}/{rq['n_unique_events']}/{_fmt_pct(rq['roi_net'])} | "
                 f"{dr['n']}/{dr['n_unique_events']}/{_fmt_pct(dr['roi_net'])} |")
    L.append("")
    L.append("*Dropping keeps the 75% fraction of the reduced roster. Dropping a "
             "hard gate is quantified for research only and is never an emitting "
             "configuration. Ablation on one small settled sample cannot prove a "
             "gate harmful — the honest read is which gates are untested.")
    L.append("")

    L.append("## Single-gate discrimination (pass vs fail, descriptive)")
    L.append("")
    L.append("| gate | pass n/events | pass ROI | fail n/events | fail ROI | edge (pp) |")
    L.append("|---|---|---|---|---|---|")
    for d in payload["single_gate_discrimination"]:
        sp, sf = d["pass"], d["fail"]
        L.append(f"| {d['gate']} | {sp['n']}/{sp['n_unique_events']} | {_fmt_pct(sp['roi_net'])} | "
                 f"{sf['n']}/{sf['n_unique_events']} | {_fmt_pct(sf['roi_net'])} | "
                 f"{d['roi_edge_pp_pass_minus_fail'] if d['roi_edge_pp_pass_minus_fail'] is not None else '—'} |")
    L.append("")

    for title, key in (("By category at k=8", "breakdown_at_k8_by_category"),
                       ("By entry-price band at k=8", "breakdown_at_k8_by_price_band"),
                       ("By strategy at k=8", "breakdown_at_k8_by_strategy")):
        L.append(f"## {title}")
        L.append("")
        L.append("| group | n | unique events | win rate | net ROI |")
        L.append("|---|---|---|---|---|")
        for e in payload[key]:
            L.append(f"| {e['group']} | {e['n']} | {e['n_unique_events']} | "
                     f"{_fmt_pct(e['win_rate'])} | {_fmt_pct(e['roi_net'])} |")
        L.append("")

    L.append("## Caveats (binding)")
    L.append("")
    for c in payload["caveats"]:
        L.append(f"- {c}")
    L.append("")
    L.append(f"Payload sha256 `{payload['payload_sha256']}` · "
             "Reproduce: `python3 -m savehumanity.gate_tournament_controlled --db data/savehumanity.db`")
    L.append("")
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out-md", default="reports/GATE_TOURNAMENT_CONTROLLED.md")
    ap.add_argument("--out-json", default="data/gate_tournament_controlled.json")
    args = ap.parse_args(argv)
    payload = run_tournament(args.db)
    Path(args.out_md).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_md).write_text(render_markdown(payload))
    Path(args.out_json).write_text(json.dumps(payload, indent=1, sort_keys=True, default=str))
    print(f"gate tournament: {payload['universe']['n_resolved']} resolved on "
          f"{payload['n_unique_events_universe']} events; wrote {args.out_md}, {args.out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

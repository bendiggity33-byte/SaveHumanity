"""Authoritative research report (2026-12-30, arena/5a241b77) — Priority 8.

ONE pipeline that re-derives every headline number from the canonical DB
(read-only) and prints the three ROI books, model-vs-market independence
scores, realized gate-tournament results, data coverage and discrepancies
on a single page. Supersedes ad-hoc assemblies of older reports for any
number quoted externally; the older artefacts remain as history and are
labelled as such in the checkpoint doc.

The gate tournament here is REALIZED: configs are scored on resolved
outcomes (1 contract at the recorded price, net fee) on identical
historical opportunities — unlike the model-implied EV sweep in
gate_tournament.py, which ranks by contracts × model EV and therefore
assumes the model is right. Configs span k=1..10 required gate passes ×
three hard-gate sets, plus the emitting config and drop-one ablations.
Ranking uses a chronological EVENT-level holdout (later half of events),
never the best in-sample backtest; configs without enough holdout events
are labelled INSUFFICIENT_OOS, not ranked.

CLI:
  python3 -m savehumanity.authoritative_report --db data/savehumanity.db \
      --out-md reports/AUTHORITATIVE_RESEARCH.md \
      --out-json data/authoritative_latest.json
"""
from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path

from .config import Config
from .db import connect_readonly
from .signal_roi import net_contract_pnl
from .stats_cluster import cluster_bootstrap_ci

HARD_SETS = {
    "prov+risk (current)": ("provenance", "risk_limits"),
    "prov+risk+agreement": ("provenance", "risk_limits", "agreement"),
    "none (research)": (),
}
MIN_OOS_EVENTS = 5


def _roi_statistic(rows):
    stake = sum(r["cf_stake"] for r in rows)
    if stake <= 0:
        return None
    return sum(r["cf_pnl"] for r in rows) / stake


def _drawdown(rows_sorted) -> float:
    peak = cum = worst = 0.0
    for r in rows_sorted:
        cum += r["cf_pnl"]
        peak = max(peak, cum)
        worst = max(worst, peak - cum)
    return round(worst, 4)


def realized_tournament(rows: list[dict], gates_by_id: dict, cfg: Config | None = None) -> list[dict]:
    """Score gate configs on REALIZED outcomes over identical opportunities.

    rows: probability_audit rows (resolved) enriched with cf_pnl/cf_stake.
    Eligibility is gate-driven only (plus the named EV/disagreement axes on
    the emitting config): passed-count >= k over the signal's canonical
    gate roster, all hard gates passed. PnL is 1-contract net-of-fee.
    """
    cfg = cfg or Config()
    enriched = []
    for r in rows:
        g = gates_by_id.get(r["signal_id"])
        if not g:
            continue
        enriched.append({**r, "gates": g.get("gates") or {},
                         "disagreement": g.get("disagreement"),
                         "stored_ev": g.get("ev_per_contract")})
    # Chronological event-level holdout: order clusters by their FIRST
    # signal ts; later half is out-of-sample for ranking.
    first_ts: dict[str, float] = {}
    for r in enriched:
        c = r["cluster"]
        first_ts[c] = min(first_ts.get(c, r["ts"]), r["ts"])
    ordered_clusters = [c for c, _t in sorted(first_ts.items(), key=lambda kv: kv[1])]
    half = len(ordered_clusters) // 2
    oos_clusters = set(ordered_clusters[half:]) if half else set()

    def qualifies(r, k, hard, min_ev_ind=None, max_dis=None):
        gates = r["gates"]
        if len(gates) < 5:
            return False
        if sum(1 for v in gates.values() if v) < k:
            return False
        if any(not gates.get(h, False) for h in hard):
            return False
        if min_ev_ind is not None:
            p = r.get("independent_model")
            if p is not None and r.get("price_usd") is not None:
                ev = p - float(r["price_usd"]) - cfg.fee_rate * float(r["price_usd"]) * (1 - float(r["price_usd"]))
            elif r.get("stored_ev") is not None:
                # Legacy rows have no independent prob; the stored EV is
                # what the historical emitter actually gated on (blended).
                # Eligibility-only fallback — scoring stays realized PnL.
                ev = float(r["stored_ev"])
            else:
                return False
            if ev < min_ev_ind:
                return False
        if max_dis is not None:
            if r.get("disagreement") is None or float(r["disagreement"]) > max_dis:
                return False
        return True

    def score(name, k, hard, min_ev_ind=None, max_dis=None, drop=()):
        def q(r):
            if drop:
                gates = {kk: vv for kk, vv in r["gates"].items() if kk not in drop}
                return qualifies({**r, "gates": gates}, k, hard, min_ev_ind, max_dis)
            return qualifies(r, k, hard, min_ev_ind, max_dis)
        bets = [r for r in enriched if q(r)]
        oos = [r for r in bets if r["cluster"] in oos_clusters]
        stake = sum(r["cf_stake"] for r in bets)
        boot = cluster_bootstrap_ci(bets, lambda r: r["cf_pnl"], n_boot=1000,
                                    statistic=_roi_statistic,
                                    key_fn=lambda r: r["cluster"]) if bets else None
        def roi(rs):
            st = sum(x["cf_stake"] for x in rs)
            return round(sum(x["cf_pnl"] for x in rs) / st, 4) if st > 0 else None
        return {
            "config": name, "k": k, "hard_gates": list(hard), "drop_gates": list(drop),
            "n_bets": len(bets), "n_events": len({r["cluster"] for r in bets}),
            "stake_usd": round(stake, 4),
            "net_pnl_usd": round(sum(r["cf_pnl"] for r in bets), 4),
            "roi_net": roi(bets),
            "win_rate": round(statistics.fmean(1.0 if r["won"] else 0.0 for r in bets), 4) if bets else None,
            "roi_ci_low": boot["ci_low"] if boot else None,
            "roi_ci_high": boot["ci_high"] if boot else None,
            "max_drawdown_usd": _drawdown(sorted(bets, key=lambda r: r["ts"])),
            "oos_n_bets": len(oos),
            "oos_n_events": len({r["cluster"] for r in oos}),
            "oos_roi_net": roi(oos),
            "oos_sufficient": len({r["cluster"] for r in oos}) >= MIN_OOS_EVENTS,
        }

    results = []
    for hard_name, hard in HARD_SETS.items():
        for k in range(1, 11):
            results.append(score(f"k>={k}|{hard_name}", k, hard))
    results.append(score("EMITTING(k>=8,prov+risk,EV>=0.03,dis<=0.15)", 8,
                         HARD_SETS["prov+risk (current)"],
                         min_ev_ind=cfg.min_ev_per_contract_usd,
                         max_dis=cfg.max_estimator_disagreement))
    gate_names = sorted({g for r in enriched for g in r["gates"]})
    for g in gate_names:
        results.append(score(f"ablation drop {g} (k>=8 prov+risk)", 8,
                             HARD_SETS["prov+risk (current)"], drop=(g,)))
    # Rank by OUT-OF-SAMPLE ROI among sufficient configs; insufficient
    # configs sort last by definition (never ranked on in-sample noise).
    for r in results:
        r["rank_eligible"] = bool(r["oos_sufficient"] and r["oos_roi_net"] is not None)
    ranked = sorted(results, key=lambda r: (not r["rank_eligible"],
                                            -(r["oos_roi_net"] or -9e9)))
    for i, r in enumerate(ranked, 1):
        r["oos_rank"] = i if r["rank_eligible"] else None
    return ranked


def coverage_table(conn, audit_rows) -> list[dict]:
    """Per-category data sufficiency. Thresholds (documented, arbitrary but
    pre-committed here): SUFFICIENT = >=30 resolved signals AND >=20 unique
    events; DIRECTIONAL = >=10 resolved signals; else INSUFFICIENT_DATA;
    NO_MODEL_SIGNALS when the category has markets but zero signals."""
    cats: dict[str, dict] = {}
    for r in conn.execute("SELECT category, COUNT(*) n FROM markets GROUP BY category"):
        cats.setdefault(r["category"] or "UNKNOWN", {})["markets"] = r["n"]
    for r in conn.execute(
            "SELECT m.category c, COUNT(*) n FROM market_resolutions mr "
            "JOIN markets m ON m.ticker=mr.ticker GROUP BY m.category"):
        cats.setdefault(r["c"] or "UNKNOWN", {})["resolutions"] = r["n"]
    for r in conn.execute(
            "SELECT m.category c, COUNT(*) n FROM signals s "
            "JOIN markets m ON m.ticker=s.ticker GROUP BY m.category"):
        cats.setdefault(r["c"] or "UNKNOWN", {})["signals"] = r["n"]
    resolved: dict[str, dict] = {}
    for r in audit_rows:
        d = resolved.setdefault(r["category"], {"n": 0, "events": set()})
        d["n"] += 1
        d["events"].add(r["cluster"])
    out = []
    for cat in sorted(cats):
        c = cats[cat]
        rd = resolved.get(cat, {"n": 0, "events": set()})
        if (c.get("signals") or 0) == 0:
            status = "NO_MODEL_SIGNALS"
        elif rd["n"] >= 30 and len(rd["events"]) >= 20:
            status = "SUFFICIENT"
        elif rd["n"] >= 10:
            status = "DIRECTIONAL"
        else:
            status = "INSUFFICIENT_DATA"
        out.append({"category": cat, "markets": c.get("markets", 0),
                    "resolutions": c.get("resolutions", 0),
                    "signals": c.get("signals", 0),
                    "resolved_signals": rd["n"],
                    "resolved_events": len(rd["events"]),
                    "status": status})
    return sorted(out, key=lambda r: -r["resolved_signals"])


def build(db_path) -> dict:
    from . import probability_audit as pa
    from . import reconciliation as rec
    from .gate_tournament import load_signals

    audit = pa.build(db_path)
    # Enrich audit rows with realized 1-contract PnL for tournament/backtest book.
    rows = []
    for r in audit["rows"]:
        price = r.get("price_usd")
        if price is None or not (0.0 < float(price) < 1.0):
            continue
        won = (r["y_yes"] == 1) if r["side"] == "yes" else (r["y_yes"] == 0)
        pnl, fee = net_contract_pnl(round(float(price), 4), bool(won))
        rows.append({**r, "won": bool(won), "cf_pnl": pnl,
                     "cf_stake": round(float(price), 4) + fee})
    conn = connect_readonly(db_path)
    try:
        gates_by_id = {s["id"]: s for s in load_signals(conn)}
        coverage = coverage_table(conn, audit["rows"])
    finally:
        conn.close()
    tournament = realized_tournament(rows, gates_by_id)
    emitting = next((t for t in tournament if t["config"].startswith("EMITTING")), None)
    rec_payload = rec.build(db_path, backtest_book={
        "emitting_config": emitting,
        "n_configs_evaluated": len(tournament),
        "n_rank_eligible_oos": sum(1 for t in tournament if t["rank_eligible"]),
        "note": "realized-outcome tournament (authoritative_report); see RESEARCH_LOG for verdicts",
    })
    audit_summary = {k: v for k, v in audit.items() if k != "rows"}
    return {"generated_from": str(db_path),
            "probability_audit": audit_summary,
            "reconciliation": rec_payload,
            "gate_tournament_realized": tournament,
            "coverage": coverage}


def _f(v):
    return "—" if v is None else str(v)


def render_markdown(payload: dict) -> str:
    pa = payload["probability_audit"]
    rec = payload["reconciliation"]
    d = rec["demo_account_book"]
    cf = rec["counterfactual_signal_book"]
    L = ["# SaveHumanity — authoritative research report", "",
         "> Single source of truth, regenerated read-only from the canonical "
         "DB by `python3 -m savehumanity.authoritative_report`. Older "
         "session reports remain as dated history; quote THIS page. "
         "Hypothetical (counterfactual/backtest) profitability is never "
         "actual trading profitability.", "",
         "## The three ROI books (never blended)", "",
         "| book | n | events | stake $ | net PnL $ | ROI (net) |",
         "|---|---:|---:|---:|---:|---:|",
         f"| ACTUAL demo account | {d['n_trades']} | {d['n_events']} | {d['stake_usd']} | {d['net_pnl_usd']} | {_f(d['roi_net'])} |",
         f"| COUNTERFACTUAL signals | {cf['n_signals']} | {cf['n_events']} | {cf['stake_usd']} | {cf['net_pnl_usd']} | {_f(cf['roi_net'])} |"]
    bt = rec["backtest_book"]
    em = bt.get("emitting_config") or {}
    L.append(f"| BACKTEST emitting config | {em.get('n_bets','—')} | {em.get('n_events','—')} | "
             f"{em.get('stake_usd','—')} | {em.get('net_pnl_usd','—')} | {_f(em.get('roi_net'))} |")
    L += [f"- Demo book fees ${d['fee_usd_total']} ({d['fee_source_counts']}); "
          f"max drawdown ${d['max_drawdown_usd']}; fills {d['fill_verification']}.",
          f"- Open sent exposure ${rec['open_exposure_usd_sent_only']}; trade "
          f"buckets: " + ", ".join(f"{k}={v}" for k, v in rec["buckets"].items()) + ".",
          f"- Discrepancies found: **{rec['n_discrepancies']}** (see reconciliation.py "
          "render for the full list; headline counts in checkpoint doc).", "",
          "## Independent model vs market (identical outcomes/timestamps)", "",
          f"Scored {pa['n_resolved_signals']} resolved signals over "
          f"{pa['n_unique_events']} unique events. Schema v2 independence "
          f"columns present in DB: {pa['has_v2_columns']}.", "",
          "| source | n | events | Brier | log-loss | ECE | accuracy |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for src in ("estimator_a", "estimator_b", "estimator_c", "independent_model",
                "blended_final", "market_prob"):
        s = pa["scores"][src]
        L.append(f"| {src} | {s['n']} | {s['n_events']} | {_f(s['brier'])} | "
                 f"{_f(s['logloss'])} | {_f(s['ece'])} | {_f(s['accuracy'])} |")
    L += ["", "Paired ΔBrier vs market (event-cluster bootstrap, 95% CI):", ""]
    for src, p in pa["paired_vs_market"].items():
        L.append(f"- {src}: Δ={_f(p['mean_brier_diff'])} CI [{_f(p['ci_low'])}, "
                 f"{_f(p['ci_high'])}] n={p['n']} events={p['n_events']} "
                 f"beats-market={_f(p['beats_market_ci_excludes_zero'])}")
    L += ["", "## Realized gate tournament (k=1..10, OOS-ranked) — top 15 by holdout", "",
          "Ranked by chronological event-holdout ROI only when the holdout "
          f"has >={MIN_OOS_EVENTS} events; otherwise unranked (INSUFFICIENT_OOS). "
          "Full table in the JSON payload.", "",
          "| rank | config | bets | events | ROI net | ROI CI | OOS bets/events | OOS ROI |",
          "|---:|---|---:|---:|---:|---|---:|---:|"]
    shown = 0
    for t in payload["gate_tournament_realized"]:
        if shown >= 15:
            break
        L.append(f"| {_f(t['oos_rank'])} | {t['config']} | {t['n_bets']} | {t['n_events']} | "
                 f"{_f(t['roi_net'])} | [{_f(t['roi_ci_low'])},{_f(t['roi_ci_high'])}] | "
                 f"{t['oos_n_bets']}/{t['oos_n_events']} | {_f(t['oos_roi_net'])} |")
        shown += 1
    L += ["", "## Data coverage by category", "",
          "SUFFICIENT = ≥30 resolved signals and ≥20 unique events; "
          "DIRECTIONAL = ≥10 resolved signals; else INSUFFICIENT_DATA / "
          "NO_MODEL_SIGNALS. Nothing here is synthetic.", "",
          "| category | markets | resolutions | signals | resolved | events | status |",
          "|---|---:|---:|---:|---:|---:|---|"]
    for c in payload["coverage"]:
        L.append(f"| {c['category']} | {c['markets']} | {c['resolutions']} | "
                 f"{c['signals']} | {c['resolved_signals']} | {c['resolved_events']} | {c['status']} |")
    L += ["", "## How to reproduce", "",
          "```bash", "python3 -m savehumanity.probability_audit --db data/savehumanity.db",
          "python3 -m savehumanity.reconciliation --db data/savehumanity.db",
          "python3 -m savehumanity.authoritative_report --db data/savehumanity.db \\",
          "    --out-md reports/AUTHORITATIVE_RESEARCH.md \\",
          "    --out-json data/authoritative_latest.json", "```", ""]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Authoritative research report (read-only)")
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out-md", default=None)
    ap.add_argument("--out-json", default=None)
    args = ap.parse_args(argv)
    payload = build(args.db)
    md = render_markdown(payload)
    if args.out_md:
        p = Path(args.out_md)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(md + "\n", encoding="utf-8")
    if args.out_json:
        p = Path(args.out_json)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n",
                     encoding="utf-8")
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Gate-configuration tournament + permanent strategy leaderboard.

Session sh_4b843912 (2026-12-28), implementing the standing directive:
"Create up to ten validation gates per strategy. Systematically test
different gate counts, configurations, thresholds, signal strengths, entry
conditions, and exit conditions... Track and rank every strategy using ROI,
win rate, EV, drawdown, performance by gate count/configuration/sport/
market... Maintain a permanent strategy leaderboard."

Method (honest by construction):
* Every stored signal is replayed through hundreds of candidate gate
  configurations (required passes 5..10 of 10, hard-gate variants, EV
  floors, disagreement caps, entry-price floors) using the STAKES the real
  1-unit ladder would have assigned (staking.confidence_tier_units +
  order_plan), never the stored decision.
* ROI columns are labeled by what they are. With settled_n=0 in the demo
  DB there is NO realized ROI for counterfactual configs; the ranking uses
  (a) model-implied expected PnL at frozen model probabilities and
  (b) mark-to-market PnL at the latest usable price. Realized ROI appears
  only in the per-strategy ledger section, from actual trades.
* Walk-forward stability: each config must show n>=2 and positive mean
  model-implied EV in BOTH time halves to earn the STABLE flag; unstable
  configs can never top the leaderboard. This is the anti-overfit guard.
* Dropping a gate (ablation) is RESEARCH ONLY: hard gates (provenance,
  risk_limits) are never droppable in any emitting configuration.

CLI:
    python -m savehumanity.gate_tournament --db data/savehumanity.db \
        --out-md reports/STRATEGY_LEADERBOARD__sh4b843912.md \
        --out-json data/strategy_leaderboard__sh4b843912.json
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import time
from dataclasses import dataclass, field
from pathlib import Path

from .config import Config
from .staking import confidence_tier_units, ev_per_contract, order_plan
from .validation import canonical_gate_key

HARD_DEFAULT = ("provenance", "risk_limits")
HARD_WITH_AGREEMENT = ("provenance", "risk_limits", "agreement")


@dataclass(frozen=True)
class GateConfig:
    name: str
    required_passes: int = 8                      # of the signal's 10 weighted gates
    hard_gates: tuple = HARD_DEFAULT              # canonical gate keys
    min_ev_usd: float = 0.03                      # after-fee EV/contract floor
    max_disagreement: float | None = 0.15         # None = no cap (research axis)
    min_entry_price_usd: float = 0.0              # sub-10c noise guard axis
    drop_gates: tuple = field(default_factory=tuple)  # ablation only

    def describe(self) -> str:
        hard = "+".join(self.hard_gates) if self.hard_gates else "none"
        dis = "off" if self.max_disagreement is None else f"<={self.max_disagreement}"
        drop = f" drop={','.join(self.drop_gates)}" if self.drop_gates else ""
        return (f"k>={self.required_passes}/10 hard[{hard}] EV>={self.min_ev_usd} "
                f"dis{dis} px>={self.min_entry_price_usd}{drop}")


def _passes(signals_gates: dict, cfg: GateConfig) -> list[str]:
    """Weighted gate keys counted for this signal under cfg (drop-ablated)."""
    return [k for k in signals_gates if k not in cfg.drop_gates]


def signal_qualifies(sig: dict, cfg: GateConfig) -> bool:
    gates = sig.get("gates") or {}
    keys = _passes(gates, cfg)
    if len(keys) < 10 - len(cfg.drop_gates):
        return False  # incomplete gate sets can never qualify (mirrors emit logic)
    needed = cfg.required_passes
    if cfg.drop_gates:  # ablation keeps the same FRACTION of the reduced roster
        needed = math.ceil(cfg.required_passes / 10 * len(keys))
    if sum(1 for k in keys if gates[k]) < needed:
        return False
    if any(not gates.get(h, False) for h in cfg.hard_gates):
        return False
    p, px = sig.get("model_prob"), sig.get("price_usd")
    if p is None or px is None:
        return False
    if ev_per_contract(float(p), float(px)) < cfg.min_ev_usd:
        return False
    if cfg.max_disagreement is not None:
        dis = sig.get("disagreement")
        if dis is None or float(dis) > cfg.max_disagreement:
            return False
    if float(px) < cfg.min_entry_price_usd:
        return False
    return True


def _counterfactual_bet(sig: dict, base: Config) -> dict | None:
    """Stake this qualifying signal would have received under the real ladder."""
    p, px = float(sig["model_prob"]), float(sig["price_usd"])
    ev = ev_per_contract(p, px, base.fee_rate)
    tier = confidence_tier_units(p_final=p, price_usd=px,
                                 disagreement=float(sig.get("disagreement") or 0.5),
                                 ev_usd=ev, cfg=base)
    plan = order_plan(tier["units"], base.unit_usd, px,
                      max_units=base.max_units_per_trade,
                      max_contracts=base.max_contracts_per_trade)
    if plan["contracts"] <= 0:
        return None
    stake = plan["cost_usd"]
    model_pnl = plan["contracts"] * ev
    mtm_pnl = None
    now_px = sig.get("mtm_held_price")
    if now_px is not None and 0.0 < float(now_px) < 1.0:
        mtm_pnl = plan["contracts"] * (float(now_px) - plan["limit_price_usd"])
    return {"signal_id": sig.get("id"), "ticker": sig.get("ticker"),
            "strategy_id": sig.get("strategy_id"), "ts": sig.get("ts"),
            "contracts": plan["contracts"], "price": plan["limit_price_usd"],
            "units": plan["units"], "stake_usd": stake,
            "model_pnl_usd": round(model_pnl, 4), "mtm_pnl_usd": mtm_pnl,
            "ev_per_contract": round(ev, 4)}


def evaluate_config(signals: list[dict], cfg: GateConfig, base: Config) -> dict:
    bets, skipped_no_contracts = [], 0
    for sig in signals:
        if not signal_qualifies(sig, cfg):
            continue
        bet = _counterfactual_bet(sig, base)
        if bet is None:
            skipped_no_contracts += 1
            continue
        bets.append(bet)
    stake = sum(b["stake_usd"] for b in bets)
    model_pnl = sum(b["model_pnl_usd"] for b in bets)
    mtm = [b for b in bets if b["mtm_pnl_usd"] is not None]
    mtm_pnl = sum(b["mtm_pnl_usd"] for b in mtm)
    mtm_stake = sum(b["stake_usd"] for b in mtm)
    # Walk-forward stability: time-median split, both halves must independently
    # show n>=2 and positive mean model-implied EV per contract.
    ordered = sorted(bets, key=lambda b: (b["ts"] or 0))
    halves = []
    if len(ordered) >= 4:
        mid = len(ordered) // 2
        for part in (ordered[:mid], ordered[mid:]):
            halves.append({"n": len(part),
                           "mean_ev": round(statistics.fmean(b["ev_per_contract"] for b in part), 4)})
    stable = (len(ordered) >= 4 and len(halves) == 2
              and all(h["n"] >= 2 and h["mean_ev"] > 0 for h in halves))
    # Worst single-bet model-implied loss (drawdown proxy at signal level).
    worst = min((b["model_pnl_usd"] for b in bets), default=0.0)
    return {
        "config": cfg.name, "description": cfg.describe(),
        "required_passes": cfg.required_passes, "hard_gates": list(cfg.hard_gates),
        "min_ev_usd": cfg.min_ev_usd, "max_disagreement": cfg.max_disagreement,
        "min_entry_price_usd": cfg.min_entry_price_usd, "drop_gates": list(cfg.drop_gates),
        "n_bets": len(bets), "skipped_no_contracts": skipped_no_contracts,
        "total_stake_usd": round(stake, 2),
        "model_implied_pnl_usd": round(model_pnl, 2),
        "model_implied_roi_pct": round(100 * model_pnl / stake, 2) if stake > 0 else 0.0,
        "mean_ev_per_contract": round(statistics.fmean(b["ev_per_contract"] for b in bets), 4) if bets else None,
        "mtm_n": len(mtm), "mtm_pnl_usd": round(mtm_pnl, 2),
        "mtm_roi_pct": round(100 * mtm_pnl / mtm_stake, 2) if mtm_stake > 0 else None,
        "worst_bet_model_pnl_usd": round(worst, 2),
        "halves": halves, "stable": stable,
        "bets": bets,
    }


def sweep_grid() -> list[GateConfig]:
    """The full research grid: gate counts 1..10 x hard variants x EV floors
    x disagreement caps x entry-price floors (720 configs), plus the current
    emitting configuration named explicitly for comparison.

    2026-12-30 (Priority 8): the directive requires comparing 1-10 validation
    gates on identical opportunities; the grid previously started at k=5,
    so the low-gate end of the curve (where every gate's marginal
    contribution shows) was never measured. Low-k configs are RESEARCH
    ONLY — they can never become emitting configurations unless they clear
    the same STABLE + n>=10 eligibility as everything else, and hard gates
    (provenance, risk_limits) stay non-droppable in the emitting path.
    """
    grid = []
    for hard_name, hard in (("prov+risk", HARD_DEFAULT),
                            ("prov+risk+agr", HARD_WITH_AGREEMENT),
                            ("none-research", ())):
        for k in range(1, 11):
            for min_ev in (0.0, 0.02, 0.03, 0.05):
                for max_dis in (0.08, 0.15, None):
                    for min_px in (0.0, 0.10):
                        grid.append(GateConfig(
                            name=f"k{k}|{hard_name}|ev{min_ev}|dis{max_dis}|px{min_px}",
                            required_passes=k, hard_gates=hard, min_ev_usd=min_ev,
                            max_disagreement=max_dis, min_entry_price_usd=min_px))
    return grid


def emitting_config(base: Config) -> GateConfig:
    """The configuration the live strategies actually emit today (>=75% =
    8/10 incl. PROVENANCE+RISK_LIMITS hard, EV>=min_ev, disagreement<=max)."""
    return GateConfig(name="EMITTING(current)", required_passes=8,
                      hard_gates=HARD_DEFAULT, min_ev_usd=base.min_ev_per_contract_usd,
                      max_disagreement=base.max_estimator_disagreement,
                      min_entry_price_usd=base.min_entry_price_usd)


def ablation_configs() -> list[GateConfig]:
    """Drop-one-gate ablation at the emitting thresholds (RESEARCH ONLY —
    hard gates are never ablated; dropping provenance/risk is not offered)."""
    out = []
    droppable = ["freshness", "edge_ev", "agreement", "luck_band", "sample_mc",
                 "injury_risk", "liquidity", "concentration", "edge_vs_market",
                 "event_integrity"]
    for g in droppable:
        out.append(GateConfig(name=f"ablate-drop-{g}", required_passes=8,
                              hard_gates=HARD_DEFAULT, min_ev_usd=0.03,
                              max_disagreement=0.15, min_entry_price_usd=0.10,
                              drop_gates=(g,)))
    return out


def _parse_float(v) -> float | None:
    try:
        return float(str(v).strip())
    except (TypeError, ValueError):
        return None


def load_signals(conn) -> list[dict]:
    """Replay-ready signal rows: canonical gate outcomes, estimator
    disagreement (simulations join preferred, gate value fallback), and a
    mark-to-market held-side price from the latest usable market quote."""
    from .price_tracker import usable_yes_price
    # v2 probability-basis columns when present (arena/0b42067a); pre-v2
    # DBs lack them and rows simply carry no independent probability.
    _cols = {r[1] for r in conn.execute("PRAGMA table_info(signals)")}
    _extra = (", independent_model_prob, estimator_a_prob, estimator_b_prob, "
              "estimator_c_prob, market_anchored_prob, probability_basis"
              if "probability_basis" in _cols else "")
    sigs = conn.execute(
        "SELECT id, ts, game_id, ticker, strategy_id, side, model_prob, "
        "market_prob, price_usd, ev_per_contract, units, decision" + _extra +
        " FROM signals ORDER BY id").fetchall()
    markets = {r["ticker"]: r for r in conn.execute(
        "SELECT ticker, yes_bid, yes_ask, yes_mid, last_price FROM markets").fetchall()}
    sims: dict[str, list] = {}
    try:
        for r in conn.execute(
                "SELECT game_id, ts, disagreement FROM simulations ORDER BY ts").fetchall():
            sims.setdefault(r["game_id"], []).append(r)
    except Exception:
        sims = {}
    out = []
    for s in sigs:
        gates, gate_values = {}, {}
        for g in conn.execute(
                "SELECT gate_name, passed, value FROM validation_gates WHERE signal_id=?",
                (s["id"],)).fetchall():
            key = canonical_gate_key(g["gate_name"])
            if key == "rest_travel":
                continue  # advisory in execution profiles; never counted
            gates[key] = bool(g["passed"])
            gate_values[key] = g["value"]
        dis = None
        cands = [r for r in sims.get(s["game_id"], []) if (r["ts"] or 0) <= (s["ts"] or 0)]
        if cands:
            dis = cands[-1]["disagreement"]
        if dis is None:
            dis = _parse_float(gate_values.get("agreement"))
        mtm_held = None
        m = markets.get(s["ticker"])
        if m is not None:
            yes_px, _src = usable_yes_price(m["yes_bid"], m["yes_ask"],
                                            m["yes_mid"], m["last_price"])
            if yes_px is not None:
                side = (s["side"] or "yes").lower()
                mtm_held = (1.0 - yes_px) if side == "no" else yes_px
        row = {k: s[k] for k in s.keys()}
        row.update({"gates": gates, "disagreement": dis, "mtm_held_price": mtm_held})
        out.append(row)
    return out


def realized_by_strategy(conn) -> list[dict]:
    """Actual demo-ledger outcomes per strategy (the only REALIZED ROI).

    Fee-inclusive (arena/0b42067a): realized cost = contracts*price +
    taker fees actually charged to the stake; realized PnL is NET.
    Post-fix rows carry explicit fees_usd/net pnl; legacy settled rows
    stored gross PnL and are restated here in the REPORT layer (the DB
    is never rewritten by a report) by recomputing the published fee
    from price/contracts/outcome. Legacy closed-by-exit rows subtract
    the entry fee only (exit fill fee unknowable from the trade row)
    and are flagged in ``legacy_closed_fee_note``.
    """
    from .trade_accounting import settlement_economics, taker_fee
    _cols = {r[1] for r in conn.execute("PRAGMA table_info(trades)")}
    _fee_sel = ", fees_usd" if "fees_usd" in _cols else ", NULL AS fees_usd"
    _out_sel = ", outcome" if "outcome" in _cols else ", NULL AS outcome"
    agg: dict[str, dict] = {}

    def _bucket(sid):
        return agg.setdefault(sid, {"strategy_id": sid, "settled": 0,
                                    "closed": 0, "resting": 0, "executed": 0,
                                    "realized_cost_usd": 0.0, "realized_pnl_usd": 0.0,
                                    "realized_fees_usd": 0.0,
                                    "legacy_closed_fee_note": False})

    for r in conn.execute("SELECT strategy_id, status, COUNT(*) n FROM trades "
                          "GROUP BY strategy_id, status ORDER BY strategy_id"):
        a = _bucket(r["strategy_id"])
        a[r["status"]] = a.get(r["status"], 0) + int(r["n"] or 0)
    for t in conn.execute(
            "SELECT strategy_id, status, contracts, price_usd, pnl_usd" + _fee_sel + _out_sel +
            " FROM trades WHERE status IN ('settled','closed')"):
        a = _bucket(t["strategy_id"])
        contracts = float(t["contracts"] or 0)
        price = float(t["price_usd"] or 0)
        stored_pnl = float(t["pnl_usd"] or 0)
        fee = float(t["fees_usd"]) if t["fees_usd"] is not None else None
        if fee is None and t["status"] == "settled" and t["outcome"] in ("win", "loss"):
            econ = settlement_economics(price=price, contracts=contracts,
                                        won=(t["outcome"] == "win"))
            fee = econ["fees_usd"]
            net_pnl = econ["net_pnl_usd"]
        elif fee is None and t["status"] == "closed":
            fee = taker_fee(price, contracts)
            net_pnl = stored_pnl - fee
            a["legacy_closed_fee_note"] = True
        else:
            fee = fee or 0.0
            net_pnl = stored_pnl
        a["realized_cost_usd"] += contracts * price + fee
        a["realized_pnl_usd"] += net_pnl
        a["realized_fees_usd"] += fee
    for a in agg.values():
        a["realized_cost_usd"] = round(a["realized_cost_usd"], 2)
        a["realized_pnl_usd"] = round(a["realized_pnl_usd"], 2)
        a["realized_fees_usd"] = round(a["realized_fees_usd"], 4)
        a["realized_roi_pct"] = (round(100 * a["realized_pnl_usd"] / a["realized_cost_usd"], 2)
                                 if a["realized_cost_usd"] > 0 else None)
    return sorted(agg.values(), key=lambda a: -(a["realized_pnl_usd"]))


def gate_funnel(signals: list[dict]) -> list[dict]:
    keys = sorted({k for s in signals for k in s.get("gates", {})})
    rows = []
    for k in keys:
        present = [s for s in signals if k in s.get("gates", {})]
        passed = sum(1 for s in present if s["gates"][k])
        rows.append({"gate": k, "n": len(present), "passed": passed,
                     "pass_rate_pct": round(100 * passed / len(present), 1) if present else None})
    return rows


def build_leaderboard(conn, base: Config | None = None) -> dict:
    base = base or Config()
    signals = load_signals(conn)
    emit = evaluate_config(signals, emitting_config(base), base)
    results = [evaluate_config(signals, c, base) for c in sweep_grid()]
    # Ranking tiers (session sh_4b843912): a 206% "ROI" on 7 bets is noise,
    # not an edge. Eligible = STABLE and n>=10 counterfactual bets. Empty
    # configs (n=0, ROI defined as 0.0) always rank below any config that
    # actually bets. Within a tier: model-implied ROI, then sample size.
    def _rank(r: dict):
        roi = r["model_implied_roi_pct"] if r["n_bets"] > 0 else -1e18
        return (bool(r["stable"] and r["n_bets"] >= 10), bool(r["stable"]),
                r["n_bets"] >= 10, roi, r["n_bets"])
    results.sort(key=_rank, reverse=True)
    for r in results:
        r["eligible"] = bool(r["stable"] and r["n_bets"] >= 10)
    abl = [evaluate_config(signals, c, base) for c in ablation_configs()]
    abl.sort(key=lambda r: -r["n_bets"])
    settled_n = conn.execute(
        "SELECT COUNT(*) FROM trades WHERE status='settled'").fetchone()[0]
    return {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "n_signals": len(signals),
        "settled_trades": int(settled_n),
        "emitting": {k: v for k, v in emit.items() if k != "bets"},
        "leaderboard": [{k: v for k, v in r.items() if k != "bets"} for r in results],
        "ablation": [{k: v for k, v in r.items() if k != "bets"} for r in abl],
        "realized_by_strategy": realized_by_strategy(conn),
        "gate_funnel": gate_funnel(signals),
        "method": ("Counterfactual replay of stored signals under candidate "
                   "gate configurations with real 1-unit staking. Ranking ROI is "
                   "MODEL-IMPLIED expected ROI (frozen model probs), not realized; "
                   "settled_n is reported separately and is the only ground truth."),
    }


def _row(r: dict) -> list:
    return [r["config"], r["n_bets"], f"${r['total_stake_usd']:.2f}",
            f"{r['model_implied_roi_pct']:.1f}%",
            f"${r['model_implied_pnl_usd']:.2f}",
            ("n/a" if r["mean_ev_per_contract"] is None else f"${r['mean_ev_per_contract']:.3f}"),
            ("n/a" if r["mtm_roi_pct"] is None else f"{r['mtm_roi_pct']:.1f}% ({r['mtm_n']})"),
            "STABLE" if r["stable"] else "—"]


def render_markdown(payload: dict) -> str:
    lines = [
        "# STRATEGY LEADERBOARD — gate-configuration tournament",
        "",
        f"_Generated {payload['generated_at']} UTC from {payload['n_signals']} stored signals "
        f"(settled demo trades: {payload['settled_trades']})._",
        "",
        "> **How to read ROI here:** with settled_n="
        f"{payload['settled_trades']}, counterfactual ROI is ",
        "> **model-implied expected ROI** at frozen model probabilities (plus a",
        "> mark-to-market column at latest usable prices). It ranks hypotheses;",
        "> it is not realized profit. Realized ROI only exists in the ledger",
        "> section below. STABLE = positive mean model-EV in BOTH walk-forward",
        "> time halves (anti-overfit guard); unstable configs never lead.",
        "> ELIGIBLE additionally requires >=10 counterfactual bets — a triple-digit",
        "> ROI on a handful of signals is sampling noise, not an edge, and the",
        "> pre-guard v1 signals (incl. decided-market incidents) are replayed",
        "> here under today's guards, which correctly block most of them.",
        "",
        "## Current emitting configuration",
        "",
    ]
    e = payload["emitting"]
    lines += [
        f"- Config: `{e['description']}`",
        f"- Counterfactual bets: **{e['n_bets']}** on ${e['total_stake_usd']:.2f} stake; "
        f"model-implied ROI {e['model_implied_roi_pct']:.1f}% "
        f"(${e['model_implied_pnl_usd']:.2f}); stable={e['stable']}; halves={e['halves']}",
        "",
        "## Leaderboard (top 25 of sweep, STABLE first, then model-implied ROI)",
        "",
        "| Config | Bets | Stake | Model ROI | Model PnL | Mean EV/ct | MTM ROI (n) | WF |",
        "|---|---:|---:|---:|---:|---:|---:|:---:|",
    ]
    for r in payload["leaderboard"][:25]:
        lines.append("| " + " | ".join(str(c) for c in _row(r)) + " |")
    lines += [
        "",
        "## Gate funnel (stored pass rates)",
        "",
        "| Gate | n | passed | pass % |",
        "|---|---:|---:|---:|",
    ]
    for g in payload["gate_funnel"]:
        lines.append(f"| {g['gate']} | {g['n']} | {g['passed']} | {g['pass_rate_pct']}% |")
    lines += [
        "",
        "## Drop-one-gate ablation at emitting thresholds (RESEARCH ONLY)",
        "",
        "Hard gates (provenance, risk_limits) are never ablated. A gate whose",
        "removal unlocks many bets is a candidate for better DATA, not for a",
        "looser threshold — see gate_counterfactual repairs in validation.py.",
        "",
        "| Ablated gate | Bets unlocked | Model ROI | Stable |",
        "|---|---:|---:|:---:|",
    ]
    for r in payload["ablation"]:
        lines.append(f"| drop `{','.join(r['drop_gates'])}` | {r['n_bets']} | "
                     f"{r['model_implied_roi_pct']:.1f}% | {'STABLE' if r['stable'] else '—'} |")
    lines += [
        "",
        "## Realized demo ledger by strategy (ground truth)",
        "",
        "| Strategy | Settled | Closed | Resting/Exec | Realized cost $ | Realized PnL $ | Realized ROI |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for a in payload["realized_by_strategy"]:
        alive = a.get("resting", 0) + a.get("executed", 0)
        roi = "n/a (settled_n=0)" if a["realized_roi_pct"] is None else f"{a['realized_roi_pct']:.1f}%"
        lines.append(f"| {a['strategy_id']} | {a.get('settled', 0)} | {a.get('closed', 0)} | "
                     f"{alive} | {a['realized_cost_usd']:.2f} | {a['realized_pnl_usd']:.2f} | {roi} |")
    lines += ["", f"_{payload['method']}_", ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Gate tournament + strategy leaderboard")
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out-md", default=None)
    ap.add_argument("--out-json", default=None)
    args = ap.parse_args(argv)
    import sqlite3
    conn = sqlite3.connect(args.db)
    conn.row_factory = sqlite3.Row
    payload = build_leaderboard(conn, Config())
    conn.close()
    md = render_markdown(payload)
    if args.out_md:
        Path(args.out_md).write_text(md)
    if args.out_json:
        Path(args.out_json).write_text(json.dumps(payload, indent=2, default=str))
    print(md[:4000])
    print(f"\n[leaderboard] signals={payload['n_signals']} "
          f"emitting_bets={payload['emitting']['n_bets']} "
          f"top={payload['leaderboard'][0]['config'] if payload['leaderboard'] else 'none'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

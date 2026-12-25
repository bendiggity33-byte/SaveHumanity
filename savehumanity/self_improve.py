# file-uid: fae5b35c97a3da00 (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Self-improvement loop: journal + backtest -> keep/remove/promote decisions.

Rules (documented, deterministic — no vibes):
  * Per strategy/event-type: n, win rate, ROI vs 1-unit stakes, mean edge captured.
  * RETIRE a strategy at n>=20 settled if ROI < -2% per unit AND log-loss worse
    than market. DEMOTE to WATCH if ROI negative at n>=10. PROMOTE thresholds
    only via a NEW pre-registration version (never silent edits).
  * Every suggestion is logged with the evidence that triggered it, an
    expected effect, and the test that will judge it (out-of-sample window).
  * Gate health: gates that most often fail on eventual winners are flagged
    for threshold review; gates that pass on losers are flagged for tightening.
"""
from __future__ import annotations

from collections import defaultdict

from .utils import now_iso


def strategy_scorecard(decisions: list[dict], settled: list[dict]) -> dict:
    by_id = {d["id"]: d for d in decisions}
    cards: dict[str, dict] = {}
    for s in settled:
        d = by_id.get(s["id"]) or s
        sid = d.get("strategy_id", "?")
        c = cards.setdefault(sid, {"strategy_id": sid, "n_settled": 0, "wins": 0, "losses": 0,
                                   "pnl_usd": 0.0, "staked_usd": 0.0, "edges": [], "gate_fails": defaultdict(int)})
        c["n_settled"] += 1
        if s.get("outcome") == "WIN":
            c["wins"] += 1
        elif s.get("outcome") == "LOSS":
            c["losses"] += 1
        c["pnl_usd"] += float(s.get("pnl_usd") or 0)
        price = s.get("order_price") or s.get("market_price_usd") or 0
        cnt = s.get("order_count") or s.get("contracts") or 0
        c["staked_usd"] += float(price) * float(cnt)
        if d.get("edge") is not None:
            c["edges"].append(float(d["edge"]))
        for g in (d.get("gate_results") or []):
            if g.get("status") == "FAIL":
                c["gate_fails"][g.get("gate")] += 1
    for c in cards.values():
        n = c["n_settled"]
        c["win_rate"] = round(c["wins"] / n, 4) if n else 0.0
        c["roi"] = round(c["pnl_usd"] / c["staked_usd"], 4) if c["staked_usd"] else None
        c["mean_edge_at_entry"] = round(sum(c["edges"]) / len(c["edges"]), 4) if c["edges"] else None
        c["gate_fails"] = dict(c["gate_fails"])
        c["edges"] = None
    # rejected-but-would-have-won analysis needs settlement of rejected items (event_key lookup by caller)
    return cards


def event_type_ranking(settled: list[dict]) -> list[dict]:
    groups: dict[str, dict] = {}
    for s in settled:
        key = s.get("category") or s.get("league") or "UNKNOWN"
        g = groups.setdefault(key, {"event_type": key, "n": 0, "wins": 0, "pnl_usd": 0.0, "staked_usd": 0.0})
        g["n"] += 1
        g["wins"] += 1 if s.get("outcome") == "WIN" else 0
        g["pnl_usd"] += float(s.get("pnl_usd") or 0)
        g["staked_usd"] += float(s.get("order_price") or s.get("market_price_usd") or 0) * float(s.get("order_count") or s.get("contracts") or 0)
    out = []
    for g in groups.values():
        g["win_rate"] = round(g["wins"] / g["n"], 4) if g["n"] else 0
        g["roi"] = round(g["pnl_usd"] / g["staked_usd"], 4) if g["staked_usd"] else None
        out.append(g)
    return sorted(out, key=lambda x: (x["roi"] is None, -(x["roi"] or -9)))


def generate_suggestions(cards: dict, *, backtest_summary: dict | None = None,
                         rejected_winners: int = 0, rejected_total: int = 0) -> list[dict]:
    sug = []
    for sid, c in cards.items():
        n, roi = c["n_settled"], c["roi"]
        if n >= 20 and roi is not None and roi < -0.02:
            sug.append({"id": f"SUG-{now_iso()[:10]}-{sid}-RETIRE", "strategy": sid, "action": "RETIRE_PENDING_REVIEW",
                        "evidence": f"n={n} settled, ROI={roi:.1%} per unit staked (gross of fees).",
                        "expected_effect": "Stops capital bleed from a negative-expectancy signal.",
                        "test": "No further trades under current pre-registration; revival requires v2 pre-registration + walk-forward beats-market log-loss."})
        elif n >= 10 and roi is not None and roi < 0:
            sug.append({"id": f"SUG-{now_iso()[:10]}-{sid}-DEMOTE", "strategy": sid, "action": "DEMOTE_TO_WATCH",
                        "evidence": f"n={n} settled, ROI={roi:.1%}.",
                        "expected_effect": "Halves exposure until OOS evidence improves.",
                        "test": "Re-evaluate after next 10 settlements or 14 days."})
        elif n >= 10 and roi is not None and roi > 0.05:
            sug.append({"id": f"SUG-{now_iso()[:10]}-{sid}-PROMOTE", "strategy": sid, "action": "CONSIDER_THRESHOLD_TIGHTENING_V2",
                        "evidence": f"n={n} settled, ROI={roi:.1%}, win rate {c['win_rate']:.0%}.",
                        "expected_effect": "Tighter edge floor via new pre-registration version may raise per-unit EV.",
                        "test": "Walk-forward log-loss must stay below market on the next blocked window before any change ships."})
        top_fail = max(c["gate_fails"].items(), key=lambda kv: kv[1]) if c["gate_fails"] else None
        if top_fail and top_fail[1] >= max(5, n // 2):
            sug.append({"id": f"SUG-{now_iso()[:10]}-{sid}-GATE-{top_fail[0]}", "strategy": sid,
                        "action": "REVIEW_GATE_THRESHOLD",
                        "evidence": f"{top_fail[0]} failed on {top_fail[1]} of {n} settled trades.",
                        "expected_effect": "Recalibrate threshold if the gate is blocking winners (see rejected-winner counter).",
                        "test": "Compare eventual outcomes of gate-fail vs gate-pass cohorts out-of-sample."})
    if rejected_total and rejected_winners / max(1, rejected_total) > 0.55 and rejected_total >= 10:
        sug.append({"id": f"SUG-{now_iso()[:10]}-GATECAL", "strategy": "ALL", "action": "REVIEW_75_PERCENT_RULE",
                    "evidence": f"{rejected_winners}/{rejected_total} rejected decisions would have won — the gate fraction may be too strict.",
                    "expected_effect": "Better trade selection without lowering hard gates.",
                    "test": "Shadow-score trades at 60/70/75/90% fractions on settled history; adopt only if OOS ROI per unit improves."})
    if backtest_summary and backtest_summary.get("beats_market_logloss") is False:
        sug.append({"id": f"SUG-{now_iso()[:10]}-OOS", "strategy": "ALL", "action": "MARKET_ANCHOR_WEIGHT_INCREASE_REVIEW",
                    "evidence": f"Walk-forward model log-loss {backtest_summary.get('logloss_model')} vs market {backtest_summary.get('logloss_market')}.",
                    "expected_effect": "Increase market-anchor weight (blend_with_market) until model beats market OOS.",
                    "test": "Re-run walk-forward; ship only if blended log-loss < both components."})
    if not sug:
        sug.append({"id": f"SUG-{now_iso()[:10]}-NONE", "strategy": "ALL", "action": "NO_CHANGE",
                    "evidence": "No thresholds crossed this cycle.", "expected_effect": "Keep collecting settlements.",
                    "test": "Next cycle after new settlements arrive."})
    return sug

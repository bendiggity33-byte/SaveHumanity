#!/usr/bin/env python3
"""sh_030118ca report generator — detailed per-trade reports + rankings + questions.

Outputs, for every trade recorded in the ledger, a detailed report: reasoning for
entries/exits, why opportunities were accepted or rejected, market conditions,
profitability, ROI, correlation, lessons. Also ranks best-performing trades and
event types, and prints the list of questions to answer to increase performance.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Dict, List, Optional


def per_trade_report(trade: Dict, gate_outcome: Optional[Dict] = None) -> str:
    lines = []
    lines.append(f"# Trade {trade.get('trade_id', '?')} — detailed analysis")
    lines.append(f"- Event: {trade.get('event_id', '?')} (type: {trade.get('event_type', '?')})")
    lines.append(f"- Market/side: {trade.get('market', '?')} / {trade.get('side', '?')}")
    lines.append(f"- Price: ${trade.get('price', 0.0):.4f} | stake: ${trade.get('stake', 0.0):.2f} | units: {trade.get('units', 1.0):.2f}")
    lines.append(f"- Timestamp (UTC): {trade.get('timestamp_utc', '?')}")
    lines.append(f"- Status: {trade.get('status', '?')}")
    parlay = trade.get("legs_parlay", [])
    if parlay:
        lines.append(f"- Parlay legs: {len(parlay)} ({', '.join(str(l) for l in parlay)})")
    lines.append("")
    lines.append("## Entry reasoning")
    lines.append(trade.get("reasoning", "(no reasoning recorded)"))
    lines.append("")
    lines.append("## Gate results (validation)")
    if gate_outcome:
        lines.append(f"- gates: {gate_outcome.get('gates_passed', '?')}/{gate_outcome.get('gates_total', '?')} "
                     f"passed ({gate_outcome.get('pass_fraction', 0)*100:.1f}%)")
        for g in gate_outcome.get("gate_results", []):
            mark = "PASS" if g.get("passed") else "FAIL"
            lines.append(f"  [{mark}] ({g.get('severity')}) {g.get('name')}: {g.get('detail')}")
    else:
        lines.append("  (gate outcome not provided)")
    lines.append("")
    lines.append("## Market conditions & correlation")
    corr = trade.get("correlations", {})
    lines.append(f"- correlated_with: {corr.get('with', 'none')} (rho={corr.get('rho', 'n/a')})")
    lines.append("- Contrast model probability vs market-implied probability at price:")
    lines.append(f"  model_prob={trade.get('model_prob', '?')} vs market_implied={trade.get('market_implied', trade.get('price'))}")
    lines.append("")
    lines.append("## Profitability & ROI (if settled)")
    if trade.get("status") == "settled":
        lines.append(f"- outcome: {trade.get('outcome', '?')}")
        lines.append(f"- payout: ${trade.get('payout', 0.0):.4f}")
        lines.append(f"- ROI: {trade.get('roi')}")
    else:
        lines.append("- (not settled yet)")
    lines.append("")
    lines.append("## Why the trade was / wasn't accepted")
    lines.append(f"- acceptance: {'accepted (gate pass >=75% & EV clears threshold)' if trade.get('status') in ('open','settled') else 'rejected (see below)'}")
    lines.append("- rejection reasons logged for considered-but-not-taken opportunities:")
    lines.append("  (see rejected-opportunity log: docs/trade_analysis_framework__c24babfc8924452b.md)")
    lines.append("")
    lines.append("## Lessons learned")
    lines.append("- (to be filled at settlement; revisit latency, EV realization, correlation with sibling trades)")
    lines.append("")
    lines.append("## Sources (verified)")
    for s in trade.get("sources", []):
        lines.append(f"- {s}")
    return "\n".join(lines)


def ranking_table_by_roi(trades: List[Dict], limit: int = 10) -> str:
    ranked = sorted(
        [t for t in trades if t.get("status") == "settled" and t.get("roi") is not None],
        key=lambda t: t.get("roi", -1e9),
        reverse=True,
    )[:limit]
    lines = ["| Rank | Trade | Event | Market | ROI |",
             "|------|-------|-------|--------|-----|"]
    for i, t in enumerate(ranked, start=1):
        lines.append(f"| {i} | {t.get('trade_id', '?')} | {t.get('event_id', '?')} | {t.get('market', '?')} | {t.get('roi')} |")
    if not ranked:
        lines.append("| — | (no settled trades yet) | — | — | — |")
    return "\n".join(lines)


def ranking_table_by_event_type(trades: List[Dict]) -> str:
    acct: Dict[str, List[float]] = {}
    st_count: Dict[str, int] = {}
    open_count: Dict[str, int] = {}
    for t in trades:
        etype = t.get("event_type", "unknown")
        if t.get("status") == "settled" and t.get("roi") is not None:
            acct.setdefault(etype, []).append(t["roi"])
            st_count[etype] = st_count.get(etype, 0) + 1
        else:
            open_count[etype] = open_count.get(etype, 0) + 1
    rows = []
    for etype in sorted(set(acct) | set(open_count)):
        rois = acct.get(etype, [])
        avg_roi = sum(rois) / len(rois) if rois else None
        rows.append((etype, len(rois), avg_roi, open_count.get(etype, 0)))
    lines = ["| Event Type | Settled Trades | Avg ROI (settled) | Open Trades |",
             "|-----------|---------------|-------------------|-------------|"]
    for etype, n, avg, opens in rows:
        avg_s = f"{avg:.4f}" if avg is not None else "—"
        lines.append(f"| {etype} | {n} | {avg_s} | {opens} |")
    if not rows:
        lines.append("| — | (no trades recorded yet) | — | — |")
    return "\n".join(lines)


PERFORMANCE_QUESTIONS = [
    "Which strategy signals pass 10-gate validation most consistently, and which gates fail most often — and why?",
    "Does rho-adjusted parlay pricing beat the naive product estimate over a rolling window?",
    "Which event types show the best out-of-sample ROI at the 75% gate threshold vs stricter 80/90% thresholds?",
    "How does two-estimator disagreement (headline) relate to actual realized ROI?",
    "For weather markets: does the 1-hour-after-forecast-update reaction window still drift toward the market?",
    "Is home-court advantage still pinned to measured rates (not fitted freely), hurting model edge for road teams?",
    "Is the 1-unit confidence sizing rule actually more stable than a fractional sizing rule (e.g. flat 0.5 units)?",
    "What is the correlation structure of our open-event portfolio (rho across legs and across games)?",
    "Which injury/forecast freshness thresholds cause most skips of otherwise-EV-positive events?",
    "Are closing-line-anchored market priors beating pure model-implied probabilities out-of-sample?",
]


def questions_section() -> str:
    lines = ["## Questions to answer to increase performance", ""]
    for i, q in enumerate(PERFORMANCE_QUESTIONS, start=1):
        lines.append(f"{i}. {q}")
    lines.append("")
    return "\n".join(lines)


def trade_summary_report(trades: List[Dict], gate_outcomes: Optional[Dict[str, Dict]] = None) -> str:
    """Top-level summary: rankings + questions + aggregate metrics."""
    settled = [t for t in trades if t.get("status") == "settled"]
    opens = [t for t in trades if t.get("status") == "open"]
    total_roi = sum(t.get("roi", 0.0) for t in settled if t.get("roi") is not None)
    avg_roi = total_roi / len(settled) if settled else None
    total_stake = sum(t.get("stake", 0.0) for t in trades)
    lines = []
    lines.append("# Trade performance summary")
    lines.append(f"- Timestamp (UTC): {datetime.now(timezone.utc).isoformat(timespec='seconds')}")
    lines.append(f"- Entries: {len(trades)} | settled: {len(settled)} | open: {len(opens)}")
    lines.append(f"- Total stake: ${total_stake:.2f}")
    lines.append(f"- Avg ROI (settled): {avg_roi if avg_roi is not None else '—'}")
    lines.append(f"- Total ROI (settled): {total_roi if settled else '—'}")
    lines.append("")
    lines.append("## Best-performing trades (by ROI)")
    lines.append(ranking_table_by_roi(trades))
    lines.append("")
    lines.append("## Ranking by event type")
    lines.append(ranking_table_by_event_type(trades))
    lines.append("")
    lines.append(questions_section())
    return "\n".join(lines)


def build_full_report(trades: List[Dict], pickle_path: str,
                      gate_outcomes: Optional[Dict[str, Dict]] = None) -> str:
    """Aggregate full report text: summary + per-trade sections."""
    parts = [trade_summary_report(trades, gate_outcomes)]
    for t in trades:
        parts.append("\n---\n")
        gate = (gate_outcomes or {}).get(t.get("trade_id", ""), None)
        parts.append(per_trade_report(t, gate))
    return "\n".join(parts)

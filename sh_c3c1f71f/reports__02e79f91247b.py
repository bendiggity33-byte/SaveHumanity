"""reports — TRADE ANALYSIS & STRATEGY RESEARCH report generator.

The report is the main focus of the dashboard and documents EVERY trade:
entry reasoning (all gate results with evidence), exit reasoning, market
conditions, profitability, ROI, correlations, lessons learned; rejected
opportunities with concerns; ranking tables for best trades and event
types; weather deep-dive; time-price findings; luck z-scores; estimator
disagreement; questions to answer; limitations; flagged-for-review; and
the suggestions/changes log from the self-improvement loop.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

from . import uids

PKG_DIR = os.path.dirname(os.path.abspath(__file__))
REPORTS_DIR = os.path.join(PKG_DIR, "reports")


def _md_table(headers: List[str], rows: List[List[Any]]) -> str:
    if not rows:
        return "_none_\\n"
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out) + "\n"


def _fmt_pnl_c(c: Optional[int]) -> str:
    if c is None:
        return "open"
    return f"${c/100.0:+.2f}"


def _section_trade(t: Dict[str, Any]) -> str:
    gates_rows = [[("PASS" if g.get("passed") else "FAIL") + (" *" if g.get("critical") else ""),
                   g.get("gate") or g.get("gate_id"), g.get("label", ""),
                   g.get("reason", "")] for g in t.get("gate_results", [])]
    lines = [f"### {t.get('ticker')} — {t.get('title', '')}",
             f"- **Event type:** {t.get('event_type')} | **League:** {t.get('league', '-')}",
             f"- **Side:** {t.get('side', '').upper()} | **Entry price:** "
             f"{t.get('price_c')}c (${t.get('price_c', 0)/100.0:.2f}) | "
             f"**Contracts:** {t.get('contracts')}",
             f"- **Timestamps:** sealed {t.get('sealed_t_iso', '-')} | "
             f"filled {t.get('filled_t_iso', '-')} | settled {t.get('settled_t_iso', '-')}",
             f"- **Estimators:** power={t.get('p_power')} "
             f"market_anchored={t.get('p_market_anchored')} "
             f"disagreement={t.get('disagreement')} blend={t.get('p_blend')}",
             f"- **Simulation:** n_sims={t.get('n_sims')} p={t.get('p_sim')} "
             f"edge={t.get('edge_c')}c | **Sizing:** {t.get('sizing_reason')}",
             f"- **Gates:** {t.get('n_gates_passed')}/{t.get('n_gates')} passed "
             f"({t.get('gate_ratio')}) — min 0.75 rule {'satisfied' if t.get('gates_allowed') else 'VIOLATED'}",
             "",
             "**Validation gates (reasoning per gate):**",
             _md_table(["result", "gate", "label", "reasoning"], gates_rows),
             "**Entry reasoning:** " + str(t.get("entry_reasoning", "")),
             "",
             "**Exit reasoning:** " + str(t.get("exit_reasoning", "")),
             f"- **Outcome:** {t.get('result', 'open')} | **P&L:** "
             f"{_fmt_pnl_c(t.get('pnl_c'))} | **Market conditions:** "
             f"spread {t.get('spread_c', '-')}c, {t.get('market_conditions', '')}",
             ""]
    return "\n".join(lines)


def render(bundle: Dict[str, Any]) -> str:
    perf = bundle.get("portfolio", {})
    env = bundle.get("environment", "unknown")
    L: List[str] = []
    L.append("# TRADE ANALYSIS & STRATEGY RESEARCH")
    L.append("")
    L.append(f"**Run:** {bundle.get('run_id')} | **Environment:** `{env}` "
             f"| **Generated:** {bundle.get('generated_at_iso')}")
    L.append("")
    L.append(f"> {bundle.get('ledger', {}).get('stamp', '')}")
    L.append("")
    if env == "mock-sandbox":
        L.append("> ⚠️ This run executed against the OFFLINE MOCK exchange "
                 "(sandbox egress to Kalshi blocked). Trades below are real orders on "
                 "the mock matching engine, clearly stamped; live demo verification "
                 "runs via GitHub Actions once KALSHI_KEY_ID / KALSHI_PRIVATE_KEY "
                 "secrets are set. Nothing here is presented as verified live data.")
        L.append("")
    # 1. portfolio
    L.append("## 1. Portfolio performance (Kalshi DEMO)")
    L.append("")
    L.append(_md_table(
        ["balance", "total P&L", "ROI", "orders", "filled", "settled", "win rate"],
        [[f"${perf.get('balance_dollars', 0):.2f}",
          f"${perf.get('total_pnl_dollars', 0):+.2f}",
          f"{perf.get('roi_pct')}%", perf.get("n_orders", 0), perf.get("n_filled", 0),
          perf.get("n_settled", 0),
          (f"{100*perf['win_rate']:.1f}%" if perf.get("win_rate") is not None else "n/a")]]))
    L.append(f"Total staked: ${perf.get('total_staked_dollars', 0):.2f} "
             f"(1 unit = $25 baseline, confidence-scaled, per-event-type calibrated).")
    L.append("")
    # 2. every trade
    trades = bundle.get("trades", [])
    L.append("## 2. Every trade placed (entry + exit reasoning)")
    L.append("")
    if not trades:
        L.append("_No trades yet this run — see rejections for why._")
    for t in trades:
        L.append(_section_trade(t))
    L.append("### Trade summary table")
    L.append(_md_table(
        ["ticker", "type", "side", "entry", "contracts", "gates", "result", "P&L"],
        [[t.get("ticker"), t.get("event_type"), t.get("side"), f"{t.get('price_c')}c",
          t.get("contracts"), f"{t.get('n_gates_passed')}/{t.get('n_gates')}",
          t.get("result", "open"), _fmt_pnl_c(t.get("pnl_c"))] for t in trades]))
    # 3. rankings
    L.append("## 3. Rankings — best performing trades & event types")
    L.append("")
    settled = [t for t in trades if t.get("pnl_c") is not None]
    best = sorted(settled, key=lambda t: -(t.get("pnl_c") or 0))
    L.append("### Best performing trades")
    L.append(_md_table(["rank", "ticker", "event type", "side", "P&L", "ROI on stake"],
                       [[i + 1, t.get("ticker"), t.get("event_type"), t.get("side"),
                         _fmt_pnl_c(t.get("pnl_c")),
                         f"{100 * (t.get('pnl_c', 0)) / max(1, t.get('contracts', 1) * t.get('price_c', 1)):.1f}%"]
                        for i, t in enumerate(best)]))
    L.append("### Event type / league performance (from OOS backtest + live)")
    L.append(_md_table(["league", "OOS Brier", "n (OOS)", "gated trades",
                        "staked", "P&L", "ROI"],
                       [[lg, v.get("brier"), v.get("n"),
                         (bundle.get("backtest", {}).get("roi_by_league", {}).get(lg, {}) or {}).get("n_trades"),
                         f"${((bundle.get('backtest', {}).get('roi_by_league', {}).get(lg, {}) or {}).get('staked_c', 0))/100:.2f}",
                         f"${((bundle.get('backtest', {}).get('roi_by_league', {}).get(lg, {}) or {}).get('pnl_c', 0))/100:.2f}",
                         f"{(bundle.get('backtest', {}).get('roi_by_league', {}).get(lg, {}) or {}).get('roi_pct')}%"]
                        for lg, v in (bundle.get("backtest", {}).get("by_league", {}) or {}).items()]))
    roi_total = bundle.get("backtest", {}).get("roi_total", {})
    L.append(f"**Overall gated OOS ROI:** {roi_total.get('roi_pct')}% on "
             f"{bundle.get('backtest', {}).get('n_gated_trades')} trades.")
    L.append("")
    # 4. rejections
    L.append("## 4. Opportunities considered and REJECTED (with concerns)")
    L.append("")
    rejections = bundle.get("rejections", [])
    L.append(_md_table(
        ["ticker", "type", "side", "price", "edge", "estimators A/B", "gate ratio",
         "primary concern"],
        [[r.get("ticker"), r.get("event_type"), r.get("side"), f"{r.get('price_c')}c",
          f"{r.get('edge_c')}c", f"{r.get('p_power')}/{r.get('p_market_anchored')}",
          r.get("gate_ratio"), (r.get("concerns") or ["-"])[0][:110]]
         for r in rejections]))
    for r in rejections[:12]:
        L.append(f"- **{r.get('ticker')}**: " + "; ".join(r.get("concerns", [])))
    L.append("")
    # 5. correlations
    L.append("## 5. Correlations & strategy structure")
    L.append("")
    L.append(f"- Estimator disagreement (headline signal): mean "
             f"{bundle.get('disagreement_stats', {}).get('mean')} | max "
             f"{bundle.get('disagreement_stats', {}).get('max')} over "
             f"{bundle.get('disagreement_stats', {}).get('n')} candidates.")
    L.append(f"- Blend weights (measured OOS log-loss): "
             f"{bundle.get('backtest', {}).get('blend_weights')}")
    for row in bundle.get("correlations", []):
        L.append(f"- {row}")
    L.append("")
    # 6. luck z-scores
    L.append("## 6. Luck audit (z-score per team)")
    L.append("")
    luck = bundle.get("luck", {})
    L.append(_md_table(["team", "wins", "expected", "z", "band"],
                       [[team, v.get("wins"), v.get("expected_wins"), v.get("z"),
                         "OUTSIDE noise band" if abs(v.get("z", 0)) > 2 else "within"]
                        for team, v in sorted(luck.items(),
                                              key=lambda kv: -abs(kv[1].get("z", 0)))[:16]]))
    refus = bundle.get("noise_band_refusals", [])
    if refus:
        L.append("Strategies REFUSED publication for leaning on teams outside the "
                 "noise band: " + ", ".join(refus))
    else:
        L.append("No strategy leaned on a team outside the |z| <= 2 noise band.")
    L.append("")
    # 7. weather
    L.append("## 7. Weather markets deep-dive")
    L.append("")
    wx = bundle.get("weather", {})
    for opp in wx.get("opportunities", []):
        L.append(f"### {opp.get('city')} — high >= {opp.get('threshold_f')}F")
        L.append(f"- Forecast {opp.get('forecast_high_f')}F (bias-corrected "
                 f"{-opp.get('bias_f', 0):+.1f}F) -> model P(over) = {opp.get('p_over')}; "
                 f"market {opp.get('market_yes_c')}c -> edge {opp.get('edge_c')}c, "
                 f"EV {opp.get('ev')}")
        ur = opp.get("underreaction")
        if ur and ur.get("n_events"):
            L.append(f"- Underreaction study: {ur.get('n_events')} revision events, mean "
                     f"underreaction {ur.get('mean_underreaction_c')}c, revision-vs-move "
                     f"corr {ur.get('revision_vs_market_move_corr')}")
        steps = opp.get("revision_steps") or []
        if steps:
            L.append("- Revision path: " + " -> ".join(
                f"{s.get('delta_f', 0):+}F @-{s.get('from_lag_h')}h" for s in steps))
        L.append("")
    for lesson in wx.get("lessons", []):
        L.append(f"- Lesson: {lesson}")
    L.append("")
    # 8. time-price
    L.append("## 8. Time x price relationship findings")
    L.append("")
    tp = bundle.get("timeprice", {})
    for etype, agg in (tp.get("by_event_type", {}) or {}).items():
        if not agg.get("enough"):
            continue
        L.append(f"- **{etype}**: |drift| {agg.get('mean_abs_drift_c_per_h')}c/h, realized vol "
                 f"{agg.get('mean_realized_vol')}c/√h, jumps/market {agg.get('mean_jumps')}, "
                 f"mean-reversion half-life {agg.get('mean_half_life_s')}s over "
                 f"{agg.get('n_markets')} markets.")
    conv = tp.get("convergence", [])
    if conv:
        L.append("")
        L.append("Price convergence as settlement approaches: " + "; ".join(
            f"{c['bucket_h_to_settlement']}: avg {c['mean_price_c']}c "
            f"(n={c['n']})" for c in conv))
    jumps = bundle.get("jumps", [])
    if jumps:
        L.append("")
        L.append("### Jumps >= $0.10 (with news links for attribution)")
        L.append(_md_table(["ticker", "t", "from", "to", "news link"],
                           [[j.get("ticker"), j.get("t_iso"), f"{j.get('from_c')}c",
                             f"{j.get('to_c')}c",
                             (j.get("news_links") or [{}])[0].get("url", "")]
                            for j in jumps[:20]]))
    L.append("")
    # 9. parlays
    L.append("## 9. Daily parlays (9-of-10 clearers, rho-priced)")
    L.append("")
    pl = bundle.get("parlays", {})
    L.append(f"Qualifying legs (cleared line in >= 9 of last 10): "
             + ", ".join(f"{l['player']} {l['stat']} {l['line']} ({l['cleared']}/10)"
                         for l in pl.get("qualifying", [])) or "_none_")
    L.append("")
    for p in pl.get("parlays", [])[:5]:
        legs = " + ".join(f"{l['player']} {l['stat']}>={l['line']} (p={l['model_p']}, "
                          f"mkt={l['market_c']}c)" for l in p.get("legs", []))
        L.append(f"- {legs}")
        L.append(f"  rho-priced **{p.get('rho_adjusted')}** vs naive product "
                 f"**{p.get('naive_product')}** (gain {p.get('correlation_gain')}); "
                 f"market naive {p.get('market_naive_product')}; EV {p.get('ev_vs_market')}")
        L.append(f"  rhos: {p.get('pairwise_rhos')}")
    L.append("")
    # 10. questions
    L.append("## 10. Questions to answer (to significantly increase performance)")
    L.append("")
    for i, q in enumerate(bundle.get("questions", []), 1):
        L.append(f"{i}. {q}")
    L.append("")
    # 11. limitations + flagged
    L.append("## 11. Limitations of connected tools (manual review)")
    L.append("")
    for lim in bundle.get("limitations", []):
        L.append(f"- **{lim.get('id')} — {lim.get('title')}** ({lim.get('status')}): "
                 f"{lim.get('detail')} Workaround: {lim.get('workaround')}")
    L.append("")
    L.append("## 12. Flagged for review")
    L.append("")
    for fl in bundle.get("flagged", []):
        L.append(f"- **{fl.get('id')} — {fl.get('title')}**: {fl.get('detail')} "
                 f"(source: {fl.get('source')})")
    L.append("")
    # 13. selfimprove
    L.append("## 13. Suggestions & implemented changes (self-improvement log)")
    L.append("")
    si = bundle.get("selfimprove", {})
    for p in si.get("applied", []):
        L.append(f"- APPLIED: {p.get('param')} {p.get('current')} -> {p.get('proposed')} "
                 f"({p.get('rationale')}; evidence: {p.get('evidence')})")
    for p in si.get("rejected", []):
        L.append(f"- REJECTED (kept current): {p.get('param')} — {p.get('rationale')}")
    for p in si.get("suggestions", []):
        L.append(f"- SUGGESTION (human review): {p.get('rationale')} — evidence: "
                 f"{p.get('evidence')}")
    if not (si.get("applied") or si.get("rejected") or si.get("suggestions")):
        L.append("- no changes proposed this cycle")
    L.append("")
    # 14. sources
    L.append("## 14. Sources & provenance")
    L.append("")
    L.append(_md_table(["source", "trust", "status", "what it feeds"],
                       [[s.get("source_id") or s.get("source"), s.get("trust"),
                         s.get("status"), str(s.get("detail", ""))[:60]]
                        for s in bundle.get("sources", [])]))
    L.append("")
    L.append("---")
    L.append("_Report generated autonomously by the sh_c3c1f71f research pack "
             "(session arena-c3c1f71f-savehumanity). DEMO account only; never "
             "real-money._")
    return "\n".join(L)


def write_report(bundle: Dict[str, Any], run_id: str,
                 reports_dir: Optional[str] = None) -> str:
    d = reports_dir or REPORTS_DIR
    os.makedirs(d, exist_ok=True)
    text = render(bundle)
    path = os.path.join(d, uids.unique_name(f"trade-analysis-strategy-research-{run_id}",
                                            ".md", kind="report"))
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path

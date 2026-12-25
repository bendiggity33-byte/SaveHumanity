"""Report generation: TRADE ANALYSIS & STRATEGY RESEARCH.

One deterministic Markdown document (also exported UID-named) containing:
  * every evaluated trade with entry/exit reasoning (accept AND reject)
  * simple ranking tables: best trades, best/worst event types
  * ROI + probability/outcome correlation per strategy
  * weather deep-dive section (forecast revisions vs price)
  * sharpened open questions that would most increase performance
  * suggestions (evidence-backed) + limitations + flagged-for-review
Nothing here may present synthetic/demo-evaluate-only records as real
money results; labels come from the records themselves.
"""
from __future__ import annotations

from ..stats_math import pearson


def _md_table(headers: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)


def trade_pnl(rec: dict) -> float:
    if rec.get("pnl_usd") is not None:
        return float(rec["pnl_usd"])
    if rec.get("won") is None or rec.get("price") is None or rec.get("contracts") is None:
        return 0.0
    c, p = float(rec["contracts"]), float(rec["price"])
    return c * (1 - p) - rec.get("fee_usd", 0.0) if rec["won"] else -(c * p + rec.get("fee_usd", 0.0))


def build_trade_analysis_report(*, decisions: list[dict], settlements: list[dict] | None = None,
                                strategy_evals: dict | None = None, sharp_moves: list[dict] | None = None,
                                weather_notes: list[str] | None = None, limitations: list[str] | None = None,
                                generated_at: str, data_label: str = "DEMO / EVALUATE-ONLY RECORDS") -> str:
    settlements = settlements or []
    strategy_evals = strategy_evals or {}
    sharp_moves = sharp_moves or []
    won_by_candidate = {}
    for s in settlements:
        won_by_candidate[s.get("candidate_id")] = s

    lines: list[str] = []
    lines.append("# TRADE ANALYSIS & STRATEGY RESEARCH REPORT")
    lines.append("")
    lines.append(f"_Generated {generated_at} UTC · Session arena-3c53ee4a · Label: {data_label}_")
    lines.append("")
    lines.append("> Every decision below — accepted or rejected — carries its reasoning, "
                 "the 10 validation-gate verdicts, model vs market probabilities, "
                 "estimator disagreement (headline confidence), and 1-unit sizing. "
                 "Projection numbers are never blended into bet records.")
    lines.append("")
    lines.append("## 1. Every trade / candidate decision (reasoning for entry AND exit)")
    rows = []
    for d in decisions:
        gates = d.get("gate_report") or {}
        rows.append([
            d.get("candidate_id", "")[:28], d.get("strategy_id", ""), d.get("event_kind", ""),
            d.get("ticker") or "—", d.get("side") or "—",
            f"{d['prob_model']:.3f}" if d.get("prob_model") is not None else "—",
            f"{d['prob_market_devigged']:.3f}" if d.get("prob_market_devigged") is not None else "—",
            f"{d['disagreement']:.3f}" if d.get("disagreement") is not None else "—",
            f"{gates.get('passed_count', '?')}/{gates.get('total_gates', 10)}",
            "YES" if d.get("allows_trade") else "no",
            "placed(demo)" if (d.get("execution") or {}).get("placed") else "not placed",
        ])
    lines.append(_md_table(["Candidate", "Strategy", "Type", "Ticker", "Side", "p_model", "p_market*", "Disagree", "Gates", "GateOK", "Execution"], rows))
    lines.append("")
    lines.append("* p_market = de-vigged market probability. Disagreement = |pA−pB| is the primary confidence signal; blends appear in per-trade detail below.")
    lines.append("")
    lines.append("### Per-trade reasoning (why entered, why exited/not entered)")
    for d in decisions:
        lines.append(f"- **{d.get('candidate_id')}** — {d.get('reasoning', '')}")
        gr = d.get("gate_report") or {}
        for r in gr.get("results", []):
            mark = "PASS" if r.get("passed") else "FAIL"
            lines.append(f"  - `{r.get('gate_id')}` {mark} — {r.get('name')}: {r.get('reason')} "
                         f"(value: {r.get('value')}; threshold: {r.get('threshold')})")
    lines.append("")
    lines.append("## 2. Ranking — best performing event types")
    by_kind: dict[str, list[dict]] = {}
    for d in decisions:
        by_kind.setdefault(d.get("event_kind", "?"), []).append(d)
    krows = []
    for kind, ds in sorted(by_kind.items()):
        placed = [d for d in ds if (d.get("execution") or {}).get("placed")]
        krows.append([kind, len(ds), len(placed),
                      f"{sum(1 for d in ds if d.get('allows_trade'))}", 
                      "see settled ROI table below" if settlements else "no settlements yet"])
    lines.append(_md_table(["Event type", "Candidates", "Demo-placed", "Gate-passed", "Performance"], krows))
    lines.append("")
    lines.append("## 3. Ranking — trades & strategies (settled only)")
    srows = []
    for sid, ev in sorted(strategy_evals.items(), key=lambda kv: -(kv[1].get("roi_all") or -9)):
        srows.append([sid, ev.get("n", 0), ev.get("oos_log_loss_model"), ev.get("oos_log_loss_market"),
                      ev.get("roi_all"), ev.get("prob_outcome_correlation"), ev.get("beats_market_oos")])
    if srows:
        lines.append(_md_table(["Strategy", "n settled", "OOS log-loss model", "OOS log-loss market", "ROI", "corr(p,outcome)", "Beats mkt OOS?"], srows))
    else:
        lines.append("_No settled trades yet — rankings populate automatically after official-finals settlement. "
                     "Empty is the honest state at first run._")
    lines.append("")
    lines.append("## 4. Weather markets — forecast vs price investigation")
    if weather_notes:
        lines.extend(f"- {n}" for n in weather_notes)
    else:
        lines.append("- No weather candidates evaluated yet in this run. The weather module joins NWS forecast "
                     "revisions (temperature/PoP diffs) to Kalshi weather ticks; see docs/METHODOLOGY.md §Weather.")
    lines.append("")
    lines.append("## 5. Sharp moves (≥ $0.10) — cause hunting")
    if sharp_moves:
        for m in sharp_moves[:25]:
            lines.append(f"- `{m['ticker']}` {m['from_price']:.2f} → {m['to_price']:.2f} ({m['move_usd']:+.2f} USD "
                         f"in {m['window_s']}s) · news search: {m['news_search_url']}")
    else:
        lines.append("- None detected in stored ticks yet.")
    lines.append("")
    lines.append("## 6. Questions whose answers would most increase performance")
    for q in OPEN_QUESTIONS:
        lines.append(f"- {q}")
    lines.append("")
    lines.append("## 7. Limitations (manual review)")
    for lim in (limitations or DEFAULT_LIMITATIONS):
        lines.append(f"- {lim}")
    lines.append("")
    lines.append("## 8. Flagged for review")
    lines.append("- See docs/FLAGGED_FOR_REVIEW.md (unverified endpoints, fee-model assumption, "
                 "home-team=yes mapping assumption, sandbox network limits).")
    lines.append("")
    return "\n".join(lines)


OPEN_QUESTIONS = [
    "Does the 8/10-gate band (75–89% pass) actually make money OOS, or should the threshold rise to 90%? (IMP-02)",
    "Which gates discriminate winners from losers in ablation — and which two gates are pure noise right now?",
    "How large is estimation error in the Kalshi fee model vs realised demo fills? (IMP-01)",
    "Do NWS forecast revisions move Kalshi weather prices, with what lag, and is the lag tradeable? (IMP-03)",
    "How much do Out-star injuries move teammates' prop means in sims vs reality? (IMP-04)",
    "Is closing-line value positive per strategy? (IMP-05) — the cleanest promotion criterion.",
    "What is measured rho for same-game player-leg pairs, and how badly does the naive product overprice parlays?",
    "Does Estimator B's market anchor beat pure model OOS once n≥100 — if not, is the 'model' adding anything?",
    "For NFL/NCAA: can official feeds be parsed reliably enough to pass provenance gates, or do those leagues stay projection-only?",
    "What spread/quote-age limits maximise fill quality on the demo book without missing moves?",
]

DEFAULT_LIMITATIONS = [
    "Sandbox egress reaches only github.com/npm/pypi: live Kalshi/NBA/NWS calls were attempted and failed closed; live collection runs in GitHub Actions.",
    "KALSHI demo secrets are GitHub Actions secrets only; if absent, trading stays evaluate-only and every run logs why.",
    "Fee model is a documented assumption until calibrated against realised demo fills.",
]

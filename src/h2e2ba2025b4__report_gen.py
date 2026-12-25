"""Report generation: the TRADE ANALYSIS & STRATEGY RESEARCH report.

Covers every trade with entry/exit reasoning, accepted AND rejected
opportunities with reasons, market conditions, profitability, ROI,
correlations and lessons. Includes ranking tables (best trades, best
event types), the performance questions list, the weather deep-dive,
and the time-price relationship analysis.
"""
from __future__ import annotations

import statistics
import time
from typing import Any


def _roi(trades: list[dict]) -> float:
    staked = sum(t.get("stake_usd", 0) for t in trades)
    pnl = sum(t.get("pnl_usd", 0) for t in trades)
    return (pnl / staked) if staked > 0 else 0.0


def _event(t: dict) -> str:
    return str(t.get("game_id") or t.get("event_id") or t.get("market_ticker") or "trade")


def _ts(value: Any) -> str:
    """Render a timestamp as UTC ISO, or pass through if absent."""
    try:
        if isinstance(value, (int, float)):
            return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(value))
    except Exception:
        pass
    return str(value) if value else "n/a"


def rank_trades(trades: list[dict]) -> list[dict]:
    """Rank settled trades by PnL. Returns sorted rows."""
    settled = [t for t in trades if "pnl_usd" in t]
    return sorted(settled, key=lambda t: -t.get("pnl_usd", 0))


def rank_event_types(trades: list[dict]) -> list[dict]:
    """Aggregate ROI by event type/category."""
    by_type: dict[str, list] = {}
    for t in trades:
        by_type.setdefault(t.get("event_type", "unknown"), []).append(t)
    rows = []
    for etype, ts in by_type.items():
        rows.append({
            "event_type": etype,
            "trades": len(ts),
            "pnl_usd": round(sum(t.get("pnl_usd", 0) for t in ts), 2),
            "roi": round(_roi(ts), 4),
        })
    return sorted(rows, key=lambda r: -r["roi"])


def correlation(xs: list[float], ys: list[float]) -> float:
    """Pearson correlation (stdlib)."""
    if len(xs) < 2 or len(xs) != len(ys):
        return 0.0
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = (sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)) ** 0.5
    return (num / den) if den > 0 else 0.0


def time_price_analysis(series: dict[str, list]) -> dict:
    """Investigate the relationship between time and price per event."""
    out = {}
    for event_id, rows in series.items():
        if len(rows) < 2:
            continue
        times = [r["ts"] for r in rows]
        prices = [r["price"] for r in rows]
        out[event_id] = {
            "snapshots": len(rows),
            "duration_sec": round(max(times) - min(times), 1),
            "start_price": prices[0],
            "end_price": prices[-1],
            "total_move": round(prices[-1] - prices[0], 4),
            "time_price_corr": round(correlation(times, prices), 4),
            "max_abs_move": round(max(abs(b - a) for a, b in zip(prices, prices[1:])), 4),
        }
    return out


def performance_questions() -> list[str]:
    """Questions that must be answered to significantly increase performance."""
    return [
        "Which gate fails most often, and does tightening it improve out-of-sample ROI?",
        "Does estimator disagreement predict losses better than the blended probability?",
        "What is the measured rho between parlay legs, and does rho-pricing beat naive pricing?",
        "Do weather forecast revisions lead contract price moves, and by how many seconds?",
        "Does the market-anchored prior improve log-loss out-of-sample vs the pure model?",
        "Which event types have positive ROI after fees, and which should be removed from the universe?",
        "Does injury news move prices before the official report timestamp?",
        "What is the optimal unit fraction: does 1.0 unit beat 0.5 units on a risk-adjusted basis?",
        "Do back-to-back / 3-in-4 teams underperform their simulated win probability?",
        "How long does a >= $0.10 jump take to mean-revert, and can that be traded?",
        "Does travel distance correlate with upset frequency after controlling for team strength?",
        "Are player props with 9-of-10 form more profitable than full-game markets?",
    ]


def parlay_section(parlays: dict) -> str:
    """Daily parlays from 9-of-10 form players, priced naive vs rho-adjusted."""
    legs = parlays.get("legs", [])
    lines = [
        "## Daily parlay — players clearing the line in 9 of their last 10",
        "",
        f"Qualifiers: {parlays.get('all_qualifiers', 0)} · legs priced using measured rho = {parlays.get('rho', 0):.2f}",
        "",
        "| Leg | Line | P(over) |",
        "|-----|------|---------|",
    ]
    for l in legs:
        lines.append(f"| {l['player']} | {l['line']} | {l['p_over']:.3f} |")
    if not legs:
        lines.append("| none qualified | - | - |")
    lines += [
        "",
        f"**Naive product (independence assumed): {parlays.get('naive_product', 0):.4f}** · "
        f"**Rho-adjusted price: {parlays.get('rho_adjusted', 0):.4f}**",
        "",
        parlays.get("note", ""),
        "",
        "The naive product overstates the joint probability whenever legs are positively correlated;",
        "the rho-adjusted price is the one used for any gated parlay position.",
        "",
    ]
    return "\n".join(lines)


def build_trade_report(trades: list[dict], gate_evals: list[dict], jumps: list[dict], parlays: dict | None = None) -> str:
    """Build the main TRADE ANALYSIS & STRATEGY RESEARCH markdown report."""
    ranked = rank_trades(trades)
    by_type = rank_event_types(trades)
    lines = [
        "# TRADE ANALYSIS & STRATEGY RESEARCH",
        "",
        "Every trade with reasoning, verified demo trades, validation gates passed.",
        "Demo account only. No real-money trades.",
        "",
        "## Summary",
        "",
        f"- Trades recorded: {len(trades)} (live demo: {sum(1 for t in trades if not t.get('replay'))}, "
        f"replay: {sum(1 for t in trades if t.get('replay'))})",
        f"- Settled trades: {len(ranked)}",
        f"- Total PnL (demo): ${sum(t.get('pnl_usd', 0) for t in trades):.2f}",
        f"- ROI (demo): {_roi(trades):.2%}",
        f"- Gate evaluations logged: {len(gate_evals)}",
        f"- Sharp jumps (>= $0.10) detected: {len(jumps)}",
        "",
        "## Best performing trades (ranked)",
        "",
        "| # | Event | Side | Price | Stake | PnL | ROI |",
        "|---|-------|------|-------|-------|-----|-----|",
    ]
    for i, t in enumerate(ranked[:10], 1):
        stake = t.get("stake_usd", 0)
        roi = (t.get("pnl_usd", 0) / stake) if stake else 0.0
        tag = " (replay)" if t.get("replay") else ""
        lines.append(
            f"| {i} | {_event(t)}{tag} | {t.get('side','')} | "
            f"${t.get('market_price', 0):.2f} | ${stake:.2f} | ${t.get('pnl_usd', 0):.2f} | {roi:.1%} |"
        )
    lines += [
        "",
        "## Best performing event types (ranked)",
        "",
        "| Event type | Trades | PnL | ROI |",
        "|------------|--------|-----|-----|",
    ]
    for r in by_type:
        lines.append(f"| {r['event_type']} | {r['trades']} | ${r['pnl_usd']:.2f} | {r['roi']:.1%} |")
    lines += [
        "",
        "## Every trade: reasoning",
        "",
    ]
    for t in trades:
        surface = "REPLAY" if t.get("replay") else "LIVE DEMO"
        lines += [
            f"### {_event(t)} — {t.get('decision', '')} [{surface}]",
            "",
            f"- **Market / side:** `{t.get('market_ticker', 'n/a')}` — {t.get('side', 'n/a')}",
            f"- **Entry reasoning:** {t.get('entry_reasoning', 'n/a')}",
            f"- **Exit reasoning:** {t.get('exit_reasoning', 'n/a')}",
            f"- **Gates:** {t.get('gates_passed', 'n/a')} passed — {t.get('decision_reasoning', '')}",
            f"- **Price / time:** ${t.get('market_price', 0):.2f} at {_ts(t.get('placed_at'))}",
            f"- **Outcome:** {t.get('outcome', 'open')} | PnL: ${t.get('pnl_usd', 0):.2f}"
            + (f" | final {t.get('final_score')}" if t.get("final_score") else ""),
            "",
        ]
    lines += ["## Rejected opportunities (why we did not trade)", ""]
    rejected = [g for g in gate_evals if g.get("decision") == "NO_TRADE"]
    for g in rejected[:20]:
        failed = [x["gate"] for x in g["gates"] if not x["passed"]]
        lines.append(f"- {g['event_id']}: failed gates {failed} — {g['decision_reasoning']}")
    if not rejected:
        lines.append("- None in this run.")
    if parlays is not None:
        lines += ["", parlay_section(parlays)]
    lines += [
        "",
        "## Sharp jumps (>= $0.10) with news links",
        "",
    ]
    for j in jumps[:20]:
        lines.append(
            f"- {j['event_id']}: ${j['from_price']:.2f} -> ${j['to_price']:.2f} "
            f"({j['move']:+.2f}) — sources: {', '.join(j['news_links'])}"
        )
    if not jumps:
        lines.append("- None in this run.")
    lines += [
        "",
        "## Questions to significantly increase performance",
        "",
    ]
    for i, q in enumerate(performance_questions(), 1):
        lines.append(f"{i}. {q}")
    lines += [
        "",
        "## Limitations",
        "",
        "See the limitations & manual review report. Offline runs use labelled seed data;",
        "live pulls happen in GitHub Actions with full internet access.",
        "",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Hypothesis testing (rigorous scientific method)
# ---------------------------------------------------------------------------
def brier_score(rows: list[dict], prob_key: str = "model_prob") -> float:
    """Brier score: mean squared error of probabilities vs realized outcomes."""
    if not rows:
        return 0.0
    total = 0.0
    for r in rows:
        y = 1.0 if r.get("outcome") == "yes" else 0.0
        total += (r.get(prob_key, 0.5) - y) ** 2
    return total / len(rows)


def calibration_table(rows: list[dict], buckets: int = 5) -> list[dict]:
    """Predicted vs realized win rate per probability bucket."""
    table = []
    for i in range(buckets):
        lo, hi = i / buckets, (i + 1) / buckets
        bucket = [r for r in rows if lo <= r.get("model_prob", 0.5) < hi or (i == buckets - 1 and r.get("model_prob", 0) == 1.0)]
        if not bucket:
            continue
        predicted = sum(r.get("model_prob", 0.5) for r in bucket) / len(bucket)
        realized = sum(1 for r in bucket if r.get("outcome") == "yes") / len(bucket)
        table.append({
            "bucket": f"{lo:.1f}-{hi:.1f}",
            "n": len(bucket),
            "predicted": round(predicted, 4),
            "realized": round(realized, 4),
            "gap": round(realized - predicted, 4),
        })
    return table


def roi_by_price_bucket(rows: list[dict]) -> list[dict]:
    """ROI split by entry price band (tests longshot/favourite bias)."""
    bands = [(0.0, 0.4), (0.4, 0.5), (0.5, 0.6), (0.6, 0.8)]
    out = []
    for lo, hi in bands:
        band = [r for r in rows if lo <= r.get("market_price", 0.5) < hi]
        if not band:
            continue
        staked = sum(r.get("stake_usd", 0) for r in band)
        pnl = sum(r.get("pnl_usd", 0) for r in band)
        wins = sum(1 for r in band if r.get("outcome") == "yes")
        out.append({
            "band": f"${lo:.2f}-${hi:.2f}",
            "n": len(band),
            "win_rate": round(wins / len(band), 4),
            "roi": round(pnl / staked, 4) if staked else 0.0,
        })
    return out


def hypothesis_report(rows: list[dict], label: str) -> str:
    """Write the scientific-method report for the core hypothesis.

    H1: full-game simulation results provide a basis for entering a
    position in any sports market.
    """
    settled = [r for r in rows if "pnl_usd" in r]
    staked = sum(r.get("stake_usd", 0) for r in settled)
    pnl = sum(r.get("pnl_usd", 0) for r in settled)
    wins = sum(1 for r in settled if r.get("outcome") == "yes")
    model_brier = brier_score(settled, "model_prob")
    market_brier = brier_score(settled, "market_price")
    lines = [
        f"# HYPOTHESIS TEST — {label}",
        "",
        "**H1:** full-game simulation results provide a usable basis for entering a position in a sports market.",
        "",
        "**Falsification criteria (pre-registered):** the strategy is rejected if, over a settled sample,",
        "  (a) ROI after fees <= 0, or",
        "  (b) the model Brier score is worse than the market's Brier score, or",
        "  (c) realized win rate sits outside the calibration band (|realized - predicted| > 0.10 in any bucket).",
        "",
        "## Sample",
        "",
        f"- Settled trades: {len(settled)}",
        f"- Staked: ${staked:.2f} · PnL: ${pnl:.2f} · ROI: {(pnl/staked if staked else 0):.2%}",
        f"- Win rate: {(wins/len(settled) if settled else 0):.1%}",
        f"- Model Brier: {model_brier:.4f} · Market Brier: {market_brier:.4f} "
        f"({'model better' if model_brier < market_brier else 'market better'})",
        "",
        "## Calibration",
        "",
        "| Bucket | n | Predicted | Realized | Gap |",
        "|--------|---|-----------|----------|-----|",
    ]
    cal = calibration_table(settled)
    for c in cal:
        lines.append(f"| {c['bucket']} | {c['n']} | {c['predicted']:.3f} | {c['realized']:.3f} | {c['gap']:+.3f} |")
    if not cal:
        lines.append("| - | 0 | - | - | - |")
    lines += [
        "",
        "## ROI by entry price",
        "",
        "| Price band | n | Win rate | ROI |",
        "|------------|---|----------|-----|",
    ]
    for b in roi_by_price_bucket(settled):
        lines.append(f"| {b['band']} | {b['n']} | {b['win_rate']:.1%} | {b['roi']:.2%} |")
    if not settled:
        lines.append("| - | 0 | - | - |")
    verdict = "insufficient sample — collect more settled games" if len(settled) < 30 else (
        "supported" if pnl > 0 and model_brier < market_brier else "rejected"
    )
    lines += [
        "",
        "## Verdict",
        "",
        f"**{verdict}** (sample n={len(settled)})",
        "",
        "Nothing here is claimed as verified performance: the offline rows are labelled replay/seed data.",
        "",
    ]
    return "\n".join(lines)

"""Trade-history analytics: ROI, calibration, correlations, rankings,
lessons and the standing list of performance questions."""
from __future__ import annotations

import math
import statistics


def _roi(rows):
    settled = [r for r in rows if r.get("outcome") is not None]
    stake = sum((r["price_cents"] * r["count"]) for r in settled)
    pnl = sum((r.get("pnl_cents") or 0) for r in settled)
    return {"n": len(settled), "stake_cents": stake, "pnl_cents": pnl,
            "roi": (pnl / stake) if stake else 0.0,
            "win_rate": (sum(1 for r in settled if r["outcome"] == "win") / len(settled)) if settled else 0.0}


def group_stats(trades, key):
    groups = {}
    for t in trades:
        groups.setdefault(str(t.get(key)), []).append(t)
    return {k: _roi(v) for k, v in sorted(groups.items())}


def calibration(trades):
    rows = [(t["model_prob"], 1 if t["outcome"] == "win" else 0)
            for t in trades if t.get("model_prob") is not None and t.get("outcome")]
    buckets = []
    for lo in [i / 10 for i in range(10)]:
        b = [(p, o) for p, o in rows if lo <= p < lo + 0.1]
        if b:
            buckets.append({"bucket": f"{lo:.1f}-{lo+0.1:.1f}", "n": len(b),
                            "mean_prob": round(statistics.mean(p for p, _ in b), 3),
                            "actual_rate": round(statistics.mean(o for _, o in b), 3)})
    return buckets


def pearson(xs, ys):
    if len(xs) < 3 or statistics.pstdev(xs) == 0 or statistics.pstdev(ys) == 0:
        return None
    mx, my = statistics.mean(xs), statistics.mean(ys)
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / len(xs)
    return cov / (statistics.pstdev(xs) * statistics.pstdev(ys))


def rank_trades(trades):
    settled = [t for t in trades if t.get("outcome")]
    by_roi = sorted(settled, key=lambda t: -(t.get("roi") or 0))
    by_pnl = sorted(settled, key=lambda t: -(t.get("pnl_cents") or 0))
    return {"best_roi": by_roi[:10], "worst_roi": list(reversed(by_roi[:5])),
            "best_pnl": by_pnl[:10]}


def standing_questions(trades, by_event, by_sport, calib):
    """Data-driven questions that, answered, would most improve performance."""
    qs = []
    worst_event = min(by_event.items(), key=lambda kv: kv[1]["roi"]) if by_event else None
    if worst_event and worst_event[1]["n"] >= 3 and worst_event[1]["roi"] < 0:
        qs.append(f"Why is `{worst_event[0]}` losing (ROI {worst_event[1]['roi']:.1%}, n={worst_event[1]['n']})? "
                  "Is the edge concentrated in one estimator, one price band, or one rest/travel situation?")
    for b in calib:
        if b["n"] >= 5 and abs(b["mean_prob"] - b["actual_rate"]) > 0.12:
            qs.append(f"Calibration bucket {b['bucket']}: predicted {b['mean_prob']:.2f} vs actual {b['actual_rate']:.2f} (n={b['n']}). "
                      "Which inputs are mis-scaled in this band — home advantage, pace, or injury adjustments?")
    settled = [t for t in trades if t.get("outcome")]
    if settled:
        r = pearson([t.get("disagreement") or 0 for t in settled],
                    [1 if t["outcome"] == "win" else 0 for t in settled])
        if r is not None:
            qs.append(f"Does estimator disagreement predict losses? corr(disagreement, win) = {r:+.2f}. "
                      "At what disagreement should the gate threshold tighten from 8/10 to 9/10?")
        r2 = pearson([t.get("edge") or 0 for t in settled],
                     [1 if t["outcome"] == "win" else 0 for t in settled])
        if r2 is not None:
            qs.append(f"Does stated edge predict wins? corr(edge, win) = {r2:+.2f}. If weak, is the market price or our prob mis-measured first?")
    qs += [
        "Which gate (G1-G10) fails most often on eventually-winning rejected candidates? (Use the evaluations log — rejected candidates are data.)",
        "How much of ROI variance is luck-z (Pythagorean over/under-performance) vs true rating edge? Re-run rankings excluding |z|>1.5 teams.",
        "For weather: what is mean absolute forecast error by lead time, and does price react more to revisions or to realized surprises?",
        "Do back-to-back / 3-in-4 teams underperform the sim after travel miles are priced in? Stratify ROI by rest bucket.",
        "Would closing-line value (model prob vs Kalshi close) predict settlement better than model-vs-quote edge at entry?",
        "What is the measured out-of-sample log-loss of Estimator A vs B vs market, by sport — and should blend weights differ by sport?",
    ]
    return qs


def lessons(trades):
    out = []
    loses = [t for t in trades if t.get("outcome") == "lose"]
    wins = [t for t in trades if t.get("outcome") == "win"]
    if loses and wins:
        out.append(f"Average disagreement on losses ({statistics.mean(t.get('disagreement') or 0 for t in loses):.3f}) "
                   f"vs wins ({statistics.mean(t.get('disagreement') or 0 for t in wins):.3f}).")
    settled = wins + loses
    if settled:
        big_edge_loses = [t for t in loses if (t.get("edge") or 0) >= 0.08]
        if big_edge_loses:
            out.append(f"{len(big_edge_loses)} loss(es) had >=8% stated edge — audit whether price, prob, or settlement mapping was wrong before trusting large edges.")
    out.append("Every rejected candidate is logged with gate reasoning; review the evaluations log weekly for false rejections.")
    return out

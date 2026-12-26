"""Time-vs-price edge studies on stored ticks (offline, deterministic).

The project's hypothesis is that a full-game simulation can support a position
in a sports market. The testable part of that hypothesis is a *relationship
between time and price*: if the model is informative, the market's gap to the
model should shrink as seconds-to-close fall (information arrives) and the
model's own edge should decay once the market has absorbed it. This module
measures that directly on ``price_ticks`` + ``signals`` — no new collection.

Two studies, both honest about what the data cannot say:

``gap_by_time_bucket``
    For every ticker with a stored signal, the model's YES-equivalent
    probability is the anchor. Each quoted tick contributes
    ``|mid - p_yes|``; ticks are bucketed by seconds-to-close. Reports mean and
    median gap per bucket, the count, and the Pearson correlation between
    seconds-to-close and gap. A negative correlation means the gap widens as
    expiry approaches (model and market disagreeing more late = the model's
    edge is *growing*, the interesting case for a drift strategy); a positive
    correlation or no correlation is an honest null.

``drift_after_signal``
    For each ticker with a signal, the price move from the first quoted tick
    after the signal timestamp to the last quoted tick, in $ and in "edge
    captured" terms (signed toward the model's side). If the market moves
    toward the model after the signal, the signal has predictive content about
    *price*, not just about outcome.

Guardrails: only two-sided quotes (``0 < mid < 1``) are used — the empty-book
zeros that corrupted the old move detector are excluded by construction; and
nothing here writes to the database.
"""
from __future__ import annotations

import statistics
import time

#: seconds-to-close buckets (label, upper bound). Mirrors deep_analysis.
TIME_BUCKETS: tuple[tuple[str, float], ...] = (
    ("<1h", 3600.0),
    ("1h-6h", 21600.0),
    ("6h-24h", 86400.0),
    ("1d-7d", 604800.0),
    (">7d", float("inf")),
)


def _bucket(seconds_to_close) -> str:
    try:
        s = float(seconds_to_close)
    except (TypeError, ValueError):
        return "unknown"
    if s < 0:
        return "unknown"
    for label, bound in TIME_BUCKETS:
        if s <= bound:
            return label
    return ">7d"


def _quoted(mid) -> bool:
    try:
        return mid is not None and 0.0 < float(mid) < 1.0
    except (TypeError, ValueError):
        return False


def _pearson(xs: list[float], ys: list[float]) -> float | None:
    n = min(len(xs), len(ys))
    if n < 3:
        return None
    xs, ys = xs[:n], ys[:n]
    if statistics.pstdev(xs) == 0 or statistics.pstdev(ys) == 0:
        return None
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = (sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)) ** 0.5
    return round(num / den, 4) if den else None


def _signal_anchors(conn) -> dict[str, dict]:
    """Earliest signal per ticker, YES-adjusted model probability + timestamp."""
    out: dict[str, dict] = {}
    for r in conn.execute(
            "SELECT ticker, side, model_prob, price_usd, ts, strategy_id FROM signals "
            "WHERE model_prob IS NOT NULL ORDER BY ts ASC, id ASC"):
        t = r["ticker"]
        if t in out:
            continue
        yes_p = float(r["model_prob"]) if (r["side"] or "yes").lower() == "yes" \
            else 1.0 - float(r["model_prob"])
        out[t] = {"p_yes": yes_p, "ts": r["ts"], "price": r["price_usd"],
                  "strategy_id": r["strategy_id"],
                  "side": (r["side"] or "yes").lower()}
    return out


def gap_by_time_bucket(conn, *, max_tickers: int = 5000) -> dict:
    """Mean |mid - model p| per seconds-to-close bucket, with a trend stat."""
    anchors = _signal_anchors(conn)
    buckets = {label: [] for label, _ in TIME_BUCKETS}
    buckets["unknown"] = []
    series_x: list[float] = []
    series_y: list[float] = []
    tickers_used = 0
    for ticker, anchor in anchors.items():
        if tickers_used >= max_tickers:
            break
        rows = conn.execute(
            "SELECT ts, seconds_to_close, yes_mid FROM price_ticks WHERE ticker=? "
            "ORDER BY ts", (ticker,)).fetchall()
        quoted = [r for r in rows if _quoted(r["yes_mid"])]
        if not quoted:
            continue
        tickers_used += 1
        for r in quoted:
            gap = abs(float(r["yes_mid"]) - anchor["p_yes"])
            label = _bucket(r["seconds_to_close"])
            buckets[label].append(gap)
            if r["seconds_to_close"] is not None:
                series_x.append(float(r["seconds_to_close"]))
                series_y.append(gap)
    rows_out = []
    for label, _ in TIME_BUCKETS + (("unknown", 0.0),):
        vals = buckets[label]
        rows_out.append({
            "bucket": label, "ticks": len(vals),
            "mean_abs_gap_usd": round(statistics.fmean(vals), 4) if vals else None,
            "median_abs_gap_usd": round(statistics.median(vals), 4) if vals else None,
            "max_abs_gap_usd": round(max(vals), 4) if vals else None,
        })
    corr = _pearson(series_x, series_y)
    bounded = [(x, y) for x, y in zip(series_x, series_y) if 0 <= x <= 7 * 86400]
    corr_bounded = _pearson([x for x, _ in bounded], [y for _, y in bounded])
    return {
        "tickers_with_signals": len(anchors),
        "tickers_used": tickers_used,
        "ticks": len(series_y),
        "buckets": rows_out,
        "corr_seconds_to_close_vs_gap": corr,
        "corr_bounded_7d": corr_bounded,
        "interpretation": (
            "negative corr -> the model/market gap widens as expiry approaches (model edge "
            "growing late, worth a drift strategy); positive corr -> the market converges to "
            "the model (information absorbed, late entries worthless); None/≈0 -> no usable "
            "time-price relationship in this snapshot. Needs n>=30 resolved trades before any "
            "strategy is pre-registered on it."
        ),
        "generated_at": time.time(),
    }


def drift_after_signal(conn, *, max_tickers: int = 5000) -> dict:
    """Price move after each signal, signed toward the model's side."""
    anchors = _signal_anchors(conn)
    rows_out = []
    for ticker, anchor in list(anchors.items())[:max_tickers]:
        ticks = conn.execute(
            "SELECT ts, yes_mid FROM price_ticks WHERE ticker=? AND yes_mid IS NOT NULL "
            "AND yes_mid > 0 AND yes_mid < 1 ORDER BY ts", (ticker,)).fetchall()
        if len(ticks) < 2:
            continue
        after = [r for r in ticks if r["ts"] >= (anchor["ts"] or 0)]
        if len(after) < 2:
            continue
        first, last = float(after[0]["yes_mid"]), float(after[-1]["yes_mid"])
        sign = 1.0 if float(anchor["p_yes"]) >= first else -1.0
        rows_out.append({
            "ticker": ticker, "strategy_id": anchor["strategy_id"],
            "model_p_yes": round(anchor["p_yes"], 4),
            "price_first": round(first, 4), "price_last": round(last, 4),
            "move_usd": round(last - first, 4),
            "move_toward_model_usd": round((last - first) * sign, 4),
            "ticks_after_signal": len(after),
        })
    toward = [r["move_toward_model_usd"] for r in rows_out]
    moved = [r for r in rows_out if r["move_toward_model_usd"] != 0]
    return {
        "tickers": len(rows_out),
        "mean_move_toward_model_usd": round(statistics.fmean(toward), 4) if toward else None,
        "share_moved_toward_model": (round(sum(1 for v in toward if v > 0) / len(toward), 4)
                                     if toward else None),
        "median_abs_move_usd": (round(statistics.median(abs(r["move_usd"]) for r in rows_out), 4)
                                if rows_out else None),
        "nonzero_moves": len(moved),
        "detail": rows_out[:100],
        "interpretation": ("share_moved_toward_model > 0.5 with a positive mean move means the "
                           "signal carries price information (the market drifts toward the "
                           "model after the signal); ≈0.5 is a coin flip, i.e. no edge in "
                           "price space. Demo prices on thin books move for reasons unrelated "
                           "to information, so treat this as descriptive until n>=30 resolved."),
        "generated_at": time.time(),
    }

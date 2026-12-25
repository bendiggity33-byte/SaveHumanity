# SH-UID:unique_id('sh8c4f2a9e1b7d6c/weather.py')
"""Weather-market analysis — the relationship between forecast, forecast
REVISION, actual conditions and contract price.

Model: for a threshold contract (e.g. 'high temp in NYC > 85F'),
P(yes|forecast) = Phi((forecast_mean - threshold)/forecast_sd).
The tradeable object is the REVISION: when the official forecast mean
moves, the model probability moves instantly; the market price lags.
We measure (a) price vs model-probability gap, (b) price-change vs
forecast-revision correlation, (c) post-event actual vs forecast error.
"""
from __future__ import annotations

import math

from .core import norm_cdf


def weather_probability(forecast_mean: float, threshold: float,
                        forecast_sd: float, direction: str = "above") -> float:
    z = (forecast_mean - threshold) / max(forecast_sd, 1e-9)
    p = norm_cdf(z)
    return p if direction == "above" else 1 - p


def analyze_weather_series(rows: list[dict]) -> dict:
    """rows: [{ts, forecast_mean, threshold, forecast_sd, price, actual?}]
    Returns gap, revision-response correlation, and realised errors."""
    gaps, revs, price_moves = [], [], []
    prev_f = prev_p = None
    for r in rows:
        price = r.get("price", r["price_cents"] / 100.0)  # accept USD 0..1 or cents
        p_model = weather_probability(r["forecast_mean"], r["threshold"], r["forecast_sd"])
        gaps.append(p_model - price)
        if prev_f is not None:
            revs.append(r["forecast_mean"] - prev_f)
            price_moves.append(price - prev_p)
        prev_f, prev_p = r["forecast_mean"], price

    def pearson(xs, ys):
        n = len(xs)
        if n < 3:
            return None
        mx, my = sum(xs) / n, sum(ys) / n
        num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
        return round(num / den, 3) if den else None

    errors = [r["actual"] - r["forecast_mean"] for r in rows if r.get("actual") is not None]
    return {
        "n": len(rows),
        "mean_model_minus_price_gap": round(sum(gaps) / len(gaps), 4) if gaps else None,
        "corr_forecast_revision_vs_price_move": pearson(revs, price_moves),
        "forecast_errors_actual_minus_forecast": [round(e, 2) for e in errors],
        "lesson": ("price chases forecast revisions with a lag when "
                   "corr(revision, price move) is high but the contemporaneous "
                   "gap stays positive — trade the revision, not the level"
                   if pearson(revs, price_moves) not in (None, 0) else
                   "insufficient revision observations yet"),
    }


def revision_lag_backtest(rows: list[dict], lags_minutes=(0, 60, 180, 360)) -> list[dict]:
    """Strategy test: when the official forecast revises, model probability
    jumps instantly but market price lags. For each lag, measure the edge
    still available `lag` minutes after a revision (model_p_at_revision −
    price_then). Positive capture at long lags = the revision trade survives
    realistic detection delays; capture decaying to ~0 = price is efficient."""
    from datetime import datetime, timedelta
    def _ts(r):
        v = r.get("ts")
        if isinstance(v, datetime):
            return v
        return datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    parsed = sorted(rows, key=_ts)
    out = []
    for lag in lags_minutes:
        captures = []
        for i in range(1, len(parsed)):
            rev_t = _ts(parsed[i])
            if parsed[i]["forecast_mean"] == parsed[i - 1]["forecast_mean"]:
                continue
            p_model = weather_probability(parsed[i]["forecast_mean"], parsed[i]["threshold"],
                                          parsed[i]["forecast_sd"])
            target = rev_t + timedelta(minutes=lag)
            price_then = None
            for r in parsed[i:]:
                if _ts(r) >= target:
                    price_then = r.get("price", r["price_cents"] / 100.0)
                    break
            if price_then is None:
                price_then = parsed[-1].get("price", parsed[-1]["price_cents"] / 100.0)
            captures.append(p_model - price_then)
        out.append({
            "lag_minutes": lag,
            "n_revisions": len(captures),
            "mean_edge_capture": (round(sum(captures) / len(captures), 4) if captures else None),
            "note": ("edge survives this delay" if captures and sum(captures) / len(captures) > 0.02
                     else "edge mostly gone by this delay"),
        })
    return out

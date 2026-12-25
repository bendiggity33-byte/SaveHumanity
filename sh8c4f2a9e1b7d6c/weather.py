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

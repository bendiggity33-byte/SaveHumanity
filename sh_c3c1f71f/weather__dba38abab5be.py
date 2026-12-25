"""weather — Kalshi weather-market research module.

Focus per the brief: how forecasts, actual conditions, forecast REVISIONS,
and unexpected weather events influence contract prices and opportunities.

Inputs: forecast revision series per city (t-48h, t-24h, t-12h, ...),
observed highs, and market price series for threshold markets
(high >= X F). Outputs:
  - forecast bias (model vs observed) and error by lead time
  - revision momentum: market underreaction = corr(revision delta,
    subsequent price move)
  - expected-value opportunities where the updated forecast disagrees with
    a stale market price, gated by gates-weather.json
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

from .estimators import norm_cdf
from .simulation import simulate_weather


def forecast_bias(revisions: List[Dict[str, Any]], observed_high_f: float) -> Dict[str, Any]:
    """Systematic forecast-vs-observed error (the correction input)."""
    if not revisions:
        return {"bias_f": 0.0, "n": 0}
    errs = [float(r["forecast_high_f"]) - observed_high_f for r in revisions]
    return {"bias_f": round(sum(errs) / len(errs), 2),
            "mae_f": round(sum(abs(e) for e in errs) / len(errs), 2),
            "n": len(errs)}


def revision_series_analysis(revisions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Each revision step: delta and lead time."""
    rs = sorted(revisions, key=lambda r: r.get("lag_h", 999))
    out = []
    for prev, cur in zip(rs, rs[1:]):
        out.append({"from_lag_h": prev["lag_h"], "to_lag_h": cur["lag_h"],
                    "delta_f": round(cur["forecast_high_f"] - prev["forecast_high_f"], 2),
                    "t_s": cur.get("t_s")})
    return out


def market_underreaction(revisions: List[Dict[str, Any]],
                         price_series: List[Dict[str, Any]],
                         observed_high_f: float, threshold_f: float) -> Dict[str, Any]:
    """Measure whether the market fully prices forecast revisions.

    For each revision, compare implied P(high>=threshold) before vs after
    (from the price series around the revision time) with the fair-value
    shift implied by the forecast change.
    """
    rs = sorted(revisions, key=lambda r: r.get("t_s", 0))
    prices = sorted(price_series, key=lambda p: p["t_s"])
    if not rs or len(prices) < 2:
        return {"n_events": 0, "note": "insufficient overlap of revisions and prices"}
    events = []
    for prev, cur in zip(rs, rs[1:]):
        t = cur.get("t_s", 0)
        before = [p["price_c"] for p in prices if p["t_s"] <= t][-3:]
        after = [p["price_c"] for p in prices if p["t_s"] >= t][:3]
        if not before or not after:
            continue
        p_before = sum(before) / len(before)
        p_after = sum(after) / len(after)
        sd = max(1.5, 2.0 + cur.get("lag_h", 12) * 0.05)
        fair_before = 1 - norm_cdf((threshold_f - prev["forecast_high_f"]) / sd)
        fair_after = 1 - norm_cdf((threshold_f - cur["forecast_high_f"]) / sd)
        events.append({
            "t_s": t, "revision_f": round(cur["forecast_high_f"] - prev["forecast_high_f"], 2),
            "market_move_c": round(p_after - p_before, 2),
            "fair_move_c": round((fair_after - fair_before) * 100, 2),
            "underreaction_c": round((fair_after - fair_before) * 100 - (p_after - p_before), 2),
        })
    if not events:
        return {"n_events": 0}
    ur = [e["underreaction_c"] for e in events]
    mean_ur = sum(ur) / len(ur)
    # correlation between revision size and market move
    xs = [e["revision_f"] for e in events]
    ys = [e["market_move_c"] for e in events]
    corr = _pearson(xs, ys)
    return {"n_events": len(events), "events": events,
            "mean_underreaction_c": round(mean_ur, 2),
            "revision_vs_market_move_corr": round(corr, 3) if corr is not None else None}


def weather_opportunity(city: Dict[str, Any], market_yes_c: int,
                         fee_rate: float = 0.07) -> Dict[str, Any]:
    """Fair value vs market for a high-temperature threshold market."""
    bias = forecast_bias(city.get("revisions", []), float(city.get("observed_high_f", 0)))
    latest = max(city.get("revisions", []),
                 key=lambda r: r.get("lag_h", 999), default=None) or {}
    fc_high = float(latest.get("forecast_high_f", city.get("true_high_f", 0)))
    sd = max(1.5, 2.0 + 12 * 0.05)
    sim = simulate_weather(city["city"], float(city.get("threshold_f", 0)), fc_high, sd,
                           seed=abs(hash(city["city"])) & 0xFFFF,
                           observed_bias_f=-float(bias["bias_f"]))
    p = sim["p_over"]
    price = market_yes_c / 100.0
    fee = fee_rate * price * (1 - price)
    ev = p - price - fee
    return {"city": city["city"], "threshold_f": city.get("threshold_f"),
            "forecast_high_f": fc_high, "bias_f": bias["bias_f"],
            "p_over": round(p, 4), "market_yes_c": market_yes_c,
            "edge_c": round((p - price) * 100, 1), "ev": round(ev, 4),
            "sim": sim, "bias": bias}


def _pearson(xs: List[float], ys: List[float]) -> Optional[float]:
    n = len(xs)
    if n < 2:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    dx = [x - mx for x in xs]
    dy = [y - my for y in ys]
    sx = math.sqrt(sum(d * d for d in dx))
    sy = math.sqrt(sum(d * d for d in dy))
    if sx == 0 or sy == 0:
        return None
    return sum(a * b for a, b in zip(dx, dy)) / (sx * sy)


def weather_findings_report(cities: List[Dict[str, Any]],
                             market_prices: Dict[str, int],
                             price_series: Optional[Dict[str, List[Dict[str, Any]]]] = None) -> Dict[str, Any]:
    """Bundle the weather research section for the trade-analysis report."""
    opportunities = []
    for c in cities:
        px = market_prices.get(c["city"])
        if px is None:
            continue
        opp = weather_opportunity(c, int(px))
        opp["revision_steps"] = revision_series_analysis(c.get("revisions", []))
        if price_series and price_series.get(c["city"]):
            opp["underreaction"] = market_underreaction(
                c.get("revisions", []), price_series[c["city"]],
                float(c.get("observed_high_f", 0)), float(c.get("threshold_f", 0)))
        opportunities.append(opp)
    return {"n_cities": len(opportunities), "opportunities": opportunities,
            "lessons": [
                "Markets anchored to stale forecasts leave edges around revision events; "
                "the underreaction measure above quantifies it per city.",
                "Forecast bias correction (model minus observed) materially changes fair "
                "value near thresholds — always correct before valuing.",
                "Unexpected events (storms, fronts) show as jumps >= $0.10 in the price "
                "series; see jump log with news links for attribution.",
            ]}

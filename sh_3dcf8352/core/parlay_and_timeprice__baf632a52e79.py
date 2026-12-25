"""Daily 9-of-10 parlay pricer (measured rho vs naive product) & time-vs-price jump analyzer."""

from __future__ import annotations

import math
import random
from typing import Any


def _norm_ppf(p: float) -> float:
    """Rational approximation of inverse standard normal CDF (Acklam's method)."""
    p = max(1e-9, min(1.0 - 1e-9, p))
    a = [-3.969683028665376e01, 2.209460984245205e02, -2.759285104469687e02,
         1.383577518672690e02, -3.066479806614716e01, 2.506628277459239e00]
    b = [-5.447609879822406e01, 1.615858368580409e02, -1.556989798598866e02,
         6.680131188771972e01, -1.328068155288572e01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e00,
         -2.549732539343734e00, 4.374664141464968e00, 2.938163982698783e00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e00,
         3.754408661907416e00]
    plow, phigh = 0.02425, 1.0 - 0.02425
    if p < plow:
        q = math.sqrt(-2.0 * math.log(p))
        return (((((c[0]*q + c[1])*q + c[2])*q + c[3])*q + c[4])*q + c[5]) / \
               ((((d[0]*q + d[1])*q + d[2])*q + d[3])*q + 1.0)
    if p > phigh:
        q = math.sqrt(-2.0 * math.log(1.0 - p))
        return -(((((c[0]*q + c[1])*q + c[2])*q + c[3])*q + c[4])*q + c[5]) / \
                ((((d[0]*q + d[1])*q + d[2])*q + d[3])*q + 1.0)
    q = p - 0.5
    r = q * q
    return (((((a[0]*r + a[1])*r + a[2])*r + a[3])*r + a[4])*r + a[5])*q / \
           (((((b[0]*r + b[1])*r + b[2])*r + b[3])*r + b[4])*r + 1.0)


def price_correlated_parlay(
    legs: list[dict[str, Any]],
    measured_rho: float,
    n_sims: int = 25000,
    seed: int = 20261225,
) -> dict[str, Any]:
    """Price a parlay using a Gaussian copula with equicorrelation rho, alongside the naive product."""
    if not legs:
        raise ValueError("Parlay requires at least 1 leg.")
    k = len(legs)
    rho = max(-0.99 / max(k - 1, 1), min(0.99, measured_rho))
    probs = [max(0.01, min(0.99, float(leg["p_win"]))) for leg in legs]
    mkt_prices = [max(0.01, min(0.99, float(leg["price_yes_usd"]))) for leg in legs]

    naive_model_prob = math.prod(probs)
    naive_market_price = math.prod(mkt_prices)

    # One-factor Gaussian copula: Z_i = sqrt(rho) * G + sqrt(1 - rho) * e_i (valid for rho >= 0)
    # If rho < 0, use Cholesky for pairwise negative correlation
    thresholds = [_norm_ppf(p) for p in probs]
    rng = random.Random(f"{seed}:{'|'.join(leg['player'] for leg in legs)}")
    joint_hits = 0

    if rho >= 0:
        sr = math.sqrt(rho)
        s1r = math.sqrt(1.0 - rho)
        for _ in range(n_sims):
            common = rng.gauss(0.0, 1.0)
            all_hit = True
            for th in thresholds:
                if (sr * common + s1r * rng.gauss(0.0, 1.0)) > th:
                    all_hit = False
                    break
            if all_hit:
                joint_hits += 1
    else:
        # Pairwise negative fallback for 2-leg negative rho
        for _ in range(n_sims):
            z0 = rng.gauss(0.0, 1.0)
            z1 = rho * z0 + math.sqrt(max(0.0, 1.0 - rho * rho)) * rng.gauss(0.0, 1.0)
            if z0 <= thresholds[0] and z1 <= thresholds[1]:
                joint_hits += 1

    corr_prob = joint_hits / n_sims
    fair_decimal_corr = (1.0 / corr_prob) if corr_prob > 0 else 999.0
    fair_decimal_naive = (1.0 / naive_model_prob) if naive_model_prob > 0 else 999.0
    correlation_tax_pp = (corr_prob - naive_model_prob) * 100.0
    ev_vs_naive_market = corr_prob - naive_market_price

    return {
        "legs": [
            {
                "player": leg["player"],
                "team": leg["team"],
                "game_id": leg["game_id"],
                "market": leg["market"],
                "line": leg["line"],
                "last10_hits": leg["last10_hits"],
                "p_win": round(float(leg["p_win"]), 4),
                "price_yes_usd": round(float(leg["price_yes_usd"]), 4),
            }
            for leg in legs
        ],
        "measured_rho": round(rho, 4),
        "n_sims": n_sims,
        "correlated_joint_prob": round(corr_prob, 4),
        "naive_independent_product": round(naive_model_prob, 4),
        "naive_market_product_price_usd": round(naive_market_price, 4),
        "correlation_shift_pp": round(correlation_tax_pp, 2),
        "fair_price_correlated_usd": round(corr_prob, 4),
        "fair_price_naive_usd": round(naive_model_prob, 4),
        "fair_decimal_odds_correlated": round(fair_decimal_corr, 2),
        "fair_decimal_odds_naive": round(fair_decimal_naive, 2),
        "ev_vs_naive_market_usd": round(ev_vs_naive_market, 4),
    }


def analyze_time_price_series(
    series: list[dict[str, Any]],
    jump_threshold_usd: float = 0.10,
) -> dict[str, Any]:
    """Analyze price (USD) vs time (seconds) dynamics and flag jumps >= $0.10."""
    if len(series) < 2:
        return {"points": len(series), "jumps": [], "mean_delta": 0.0, "vol_per_hour": 0.0, "lag1_autocorr": 0.0}
    ordered = sorted(series, key=lambda r: r["time_s"])
    deltas: list[float] = []
    dt_hours: list[float] = []
    jumps: list[dict[str, Any]] = []
    for a, b in zip(ordered, ordered[1:]):
        dp = b["price_usd"] - a["price_usd"]
        dt_s = max(1, b["time_s"] - a["time_s"])
        deltas.append(dp)
        dt_hours.append(dt_s / 3600.0)
        if abs(dp) >= jump_threshold_usd:
            jumps.append(
                {
                    "from_time_s": a["time_s"],
                    "to_time_s": b["time_s"],
                    "dt_seconds": dt_s,
                    "from_price_usd": round(a["price_usd"], 4),
                    "to_price_usd": round(b["price_usd"], 4),
                    "delta_usd": round(dp, 4),
                    "note": b.get("note", ""),
                }
            )
    mean_d = sum(deltas) / len(deltas)
    var_d = sum((d - mean_d) ** 2 for d in deltas) / max(len(deltas) - 1, 1)
    mean_dt_h = sum(dt_hours) / len(dt_hours)
    vol_per_sqrt_h = math.sqrt(var_d / max(mean_dt_h, 1e-6))

    # Lag-1 autocorrelation of price changes (negative = mean reversion, positive = drift/momentum)
    lag1 = 0.0
    if len(deltas) >= 3:
        x, y = deltas[:-1], deltas[1:]
        mx, my = sum(x) / len(x), sum(y) / len(y)
        num = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y))
        den = math.sqrt(sum((xi - mx) ** 2 for xi in x) * sum((yi - my) ** 2 for yi in y))
        lag1 = (num / den) if den > 1e-12 else 0.0

    return {
        "points": len(ordered),
        "start_price_usd": ordered[0]["price_usd"],
        "end_price_usd": ordered[-1]["price_usd"],
        "total_change_usd": round(ordered[-1]["price_usd"] - ordered[0]["price_usd"], 4),
        "duration_seconds": ordered[-1]["time_s"] - ordered[0]["time_s"],
        "vol_usd_per_sqrt_hour": round(vol_per_sqrt_h, 4),
        "lag1_autocorr": round(lag1, 4),
        "regime": "MEAN_REVERTING" if lag1 < -0.1 else "TRENDING_DRIFT" if lag1 > 0.1 else "RANDOM_WALK_LIKE",
        "jumps_ge_10c": jumps,
    }

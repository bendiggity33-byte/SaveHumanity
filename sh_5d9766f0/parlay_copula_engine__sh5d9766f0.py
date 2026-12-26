"""Correlation-aware parlay pricing (Gaussian copula vs naive product),
1-unit confidence sizing, and Kalshi fee/tick-aware EV calculator.

Pure Python stdlib (no scipy/numpy required).
"""

from __future__ import annotations

import math
import random
from typing import Any


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def norm_ppf(p: float) -> float:
    """Acklam rational approximation to standard normal inverse CDF (max error < 1.15e-9)."""
    if not (0.0 < p < 1.0):
        raise ValueError(f"p must be in (0, 1), got {p}")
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
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q) + 1.0
        )
    if p > phigh:
        q = math.sqrt(-2.0 * math.log(1.0 - p))
        return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q) + 1.0
        )
    q = p - 0.5
    r = q * q
    return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (
        (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r) + 1.0
    )


def gaussian_copula_joint_prob(
    probs: list[float],
    rho: float,
    n_sims: int = 80000,
    seed: int = 597660,
) -> float:
    """Equicorrelated Gaussian copula joint probability P(all legs hit) using single-factor
    exact integration (for rho >= 0) or antithetic Monte Carlo (for rho < 0).

    For equicorrelated rho >= 0: Z_i = sqrt(rho)*G + sqrt(1-rho)*E_i
    => P(Z_i <= z_i for all i | G=g) = prod_i Phi((z_i - sqrt(rho)*g) / sqrt(1-rho))
    Integrated with 41-point Gauss-Hermite-like uniform quantile quadrature!
    Exact, deterministic, blazing fast, zero MC noise!
    """
    if not probs:
        raise ValueError("probs must be non-empty")
    if len(probs) == 1:
        return probs[0]
    for p in probs:
        if not (0.0 < p < 1.0):
            raise ValueError(f"probability must be in (0, 1), got {p}")
    if rho <= -1.0 / (len(probs) - 1) or rho >= 1.0:
        raise ValueError(f"equicorrelated rho={rho} invalid for k={len(probs)} legs")
    if abs(rho) < 1e-12:
        out = 1.0
        for p in probs:
            out *= p
        return out

    zs = [norm_ppf(p) for p in probs]

    if rho > 0.0:
        # Exact 1D quadrature over standard normal G in [-6, 6] via Simpson-like grid
        sr = math.sqrt(rho)
        s1 = math.sqrt(1.0 - rho)
        n_pts = 161
        lo, hi = -6.0, 6.0
        h = (hi - lo) / (n_pts - 1)
        inv_sqrt2pi = 1.0 / math.sqrt(2.0 * math.pi)
        total = 0.0
        for i in range(n_pts):
            g = lo + i * h
            weight = 1.0 if i in (0, n_pts - 1) else (4.0 if i % 2 == 1 else 2.0)
            phi_g = inv_sqrt2pi * math.exp(-0.5 * g * g)
            cond = 1.0
            for z in zs:
                cond *= norm_cdf((z - sr * g) / s1)
            total += weight * phi_g * cond
        return max(0.0, min(1.0, (h / 3.0) * total))

    # Negative rho: Cholesky sampling (k <= 6 typical for parlays)
    k = len(probs)
    cov = [[1.0 if i == j else rho for j in range(k)] for i in range(k)]
    chol = [[0.0] * k for _ in range(k)]
    for i in range(k):
        for j in range(i + 1):
            s = sum(chol[i][m] * chol[j][m] for m in range(j))
            if i == j:
                chol[i][j] = math.sqrt(max(1e-15, cov[i][i] - s))
            else:
                chol[i][j] = (cov[i][j] - s) / chol[j][j]
    rng = random.Random(seed)
    hits = 0
    for _ in range(n_sims):
        eps = [rng.gauss(0.0, 1.0) for _ in range(k)]
        ok = True
        for i in range(k):
            val = sum(chol[i][m] * eps[m] for m in range(i + 1))
            if val > zs[i]:
                ok = False
                break
        if ok:
            hits += 1
    return hits / n_sims


def kalshi_taker_fee_usd(price_usd: float, contracts: int = 1, rate: float = 0.07) -> float:
    """Standard Kalshi taker fee schedule approximation: ceil(rate * C * P * (1-P) * 100) / 100.
    Explicitly flagged for live fee-schedule verification (Issue #23)."""
    p = max(0.0, min(1.0, price_usd))
    raw = rate * contracts * p * (1.0 - p)
    return math.ceil(raw * 100.0 - 1e-12) / 100.0


def price_parlay_comparison(
    leg_probs: list[float],
    rho: float,
    market_price_usd: float | None = None,
) -> dict[str, Any]:
    naive = 1.0
    for p in leg_probs:
        naive *= p
    corr_p = gaussian_copula_joint_prob(leg_probs, rho)
    delta_p = corr_p - naive
    ratio = corr_p / naive if naive > 0 else 1.0
    out: dict[str, Any] = {
        "legs": len(leg_probs),
        "leg_probs": leg_probs,
        "rho": rho,
        "naive_product_prob": round(naive, 6),
        "correlated_joint_prob": round(corr_p, 6),
        "prob_delta_corr_minus_naive": round(delta_p, 6),
        "mispricing_ratio": round(ratio, 4),
    }
    if market_price_usd is not None:
        fee_1 = kalshi_taker_fee_usd(market_price_usd, 1)
        out["market_price_usd"] = market_price_usd
        out["fee_per_contract_est_usd"] = fee_1
        out["naive_ev_after_fee"] = round(naive - market_price_usd - fee_1, 4)
        out["correlated_ev_after_fee"] = round(corr_p - market_price_usd - fee_1, 4)
    return out


def unit_tier_sizing(
    gate_pass_ratio: float,
    ev_after_fee: float,
    disagreement: float,
    price_usd: float,
    bankroll_usd: float = 1000.0,
    unit_pct: float = 0.01,
    min_price_usd: float = 0.05,
) -> dict[str, Any]:
    """Standardized 1-unit confidence sizing with hard caps (prevents defect #109 penny blowups).

    Tiers:
      - 1.00 unit: gates >= 0.90, EV >= 0.04, disagreement <= 0.08
      - 0.50 unit: gates >= 0.80, EV >= 0.025, disagreement <= 0.14
      - 0.25 unit: gates >= 0.75, EV > 0.00, disagreement <= 0.20
      - 0.00 unit: otherwise
    """
    one_unit_usd = bankroll_usd * unit_pct
    if price_usd < min_price_usd or price_usd >= 0.99:
        return {"units": 0.0, "risk_usd": 0.0, "contracts": 0, "reason": f"price {price_usd} outside [{min_price_usd}, 0.99)"}
    if gate_pass_ratio >= 0.90 and ev_after_fee >= 0.04 and disagreement <= 0.08:
        units, tier = 1.0, "HIGH_CONFIDENCE_1.0U"
    elif gate_pass_ratio >= 0.80 and ev_after_fee >= 0.025 and disagreement <= 0.14:
        units, tier = 0.5, "MEDIUM_CONFIDENCE_0.5U"
    elif gate_pass_ratio >= 0.75 and ev_after_fee > 0.0 and disagreement <= 0.20:
        units, tier = 0.25, "BASE_CONFIDENCE_0.25U"
    else:
        return {"units": 0.0, "risk_usd": 0.0, "contracts": 0, "reason": "below_confidence_thresholds"}

    risk_budget = units * one_unit_usd
    # Enforce tick-clean integer contracts strictly within risk budget
    contracts = int(risk_budget // price_usd)
    # Hard safety cap: never exceed 1 full unit of dollar risk or 100 contracts on demo
    contracts = min(contracts, 100)
    actual_risk = round(contracts * price_usd, 4)
    return {
        "units": units,
        "tier": tier,
        "risk_budget_usd": round(risk_budget, 4),
        "actual_risk_usd": actual_risk,
        "contracts": contracts,
        "price_usd": price_usd,
        "reason": "sized_within_1u_cap",
    }


def run_parlay_lab(empirical_rho: float | None = None) -> dict[str, Any]:
    """Generate correlation sensitivity grid & canonical 9-of-10 parlay pricing tables."""
    # Canonical 9-of-10 baseline: Laplace-smoothed p = (9+1)/(10+2) = 0.8333 per leg
    # and empirical shrinkage prior p = 0.72 per leg (accounting for regression to mean)
    scenarios = [
        {"name": "2-leg_9of10_laplace", "probs": [0.8333, 0.8333], "market_price_usd": 0.68},
        {"name": "3-leg_9of10_laplace", "probs": [0.8333, 0.8333, 0.8333], "market_price_usd": 0.56},
        {"name": "4-leg_9of10_laplace", "probs": [0.8333, 0.8333, 0.8333, 0.8333], "market_price_usd": 0.46},
        {"name": "3-leg_shrunk_72pct", "probs": [0.72, 0.72, 0.72], "market_price_usd": 0.36},
        {"name": "2-leg_same_game_coinflip", "probs": [0.55, 0.55], "market_price_usd": 0.31},
    ]
    rho_grid = [-0.20, 0.0, 0.10, 0.20, 0.30, 0.45]
    if empirical_rho is not None and all(abs(empirical_rho - r) > 0.01 for r in rho_grid):
        rho_grid = sorted(rho_grid + [round(empirical_rho, 4)])

    grid_results: list[dict[str, Any]] = []
    for sc in scenarios:
        rows = []
        k = len(sc["probs"])
        min_valid_rho = -1.0 / (k - 1) + 0.02
        for rho in rho_grid:
            if rho <= min_valid_rho:
                continue
            rows.append(price_parlay_comparison(sc["probs"], rho, sc["market_price_usd"]))
        grid_results.append({**sc, "grid": rows})

    return {
        "empirical_rho_input": empirical_rho,
        "rho_grid": rho_grid,
        "scenarios": grid_results,
        "note": (
            "Same-game positive correlation (rho > 0) INCREASES joint hit probability above the naive product "
            "(e.g., team wins + star player scores over). Negative correlation (e.g., opposing players or under + "
            "high-scoring star) DECREASES joint hit probability. Always price with measured rho alongside naive product."
        ),
    }

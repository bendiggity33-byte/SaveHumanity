"""Small, dependency-free statistics helpers (stdlib only).

Formulas are elementary and stated next to each function so a reviewer can
check them without trusting this file.
"""
from __future__ import annotations

import math


def clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


def norm_cdf(x: float) -> float:
    """Standard normal CDF via erf: 0.5*(1+erf(x/sqrt(2)))."""
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def norm_ppf(p: float) -> float:
    """Inverse normal CDF (Acklam's rational approximation, |err| < 1e-9)."""
    if not 0.0 < p < 1.0:
        raise ValueError("p must be in (0,1)")
    a = [-3.969683028665376e01, 2.209460984245205e02, -2.759285104469687e02,
         1.383577518672690e02, -3.066479806614716e01, 2.506628277459239e00]
    b = [-5.447609879822406e01, 1.615858368580409e02, -1.556989798598866e02,
         6.680131188771972e01, -1.328068155288572e01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e00,
         -2.549732539343734e00, 4.374664141464968e00, 2.938163982698783e00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e00,
         3.754408661907416e00]
    plow, phigh = 0.02425, 1 - 0.02425
    if p < plow:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
               ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    if p > phigh:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
               ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    q = p - 0.5
    r = q * q
    return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / \
           (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)


def prob_margin_beats(margin_mean: float, margin_sd: float, line: float = 0.0) -> float:
    """P(margin > line) for margin ~ Normal(margin_mean, margin_sd)."""
    if margin_sd <= 0:
        raise ValueError("margin_sd must be positive")
    return clamp(norm_cdf((margin_mean - line) / margin_sd), 1e-9, 1 - 1e-9)


def logit(p: float) -> float:
    p = clamp(p, 1e-12, 1 - 1e-12)
    return math.log(p / (1 - p))


def sigmoid(x: float) -> float:
    if x >= 0:
        return clamp(1.0 / (1.0 + math.exp(-x)), 1e-12, 1 - 1e-12)
    e = math.exp(x)
    return clamp(e / (1.0 + e), 1e-12, 1 - 1e-12)


def devig_two_way(p_yes: float, p_no: float) -> tuple[float, float]:
    """Remove the bookmaker's margin by proportional normalization."""
    s = p_yes + p_no
    if s <= 0:
        raise ValueError("prices must sum positive")
    return p_yes / s, p_no / s


def log_loss(p: float, outcome_yes: bool) -> float:
    p = clamp(p, 1e-12, 1 - 1e-12)
    return -(math.log(p) if outcome_yes else math.log(1 - p))


def brier(p: float, outcome_yes: bool) -> float:
    return (p - (1.0 if outcome_yes else 0.0)) ** 2


def mean(xs: list[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def pstdev(xs: list[float]) -> float:
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / len(xs))


def pearson(xs: list[float], ys: list[float]) -> float:
    if len(xs) != len(ys) or len(xs) < 3:
        return 0.0
    mx, my = mean(xs), mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return num / den if den > 0 else 0.0


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance on a spherical Earth (R = 6371 km)."""
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(min(1.0, math.sqrt(a)))

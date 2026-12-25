"""Parlay pricing with MEASURED correlation (rho) via Gaussian copula.

UID: parlays__shb0ecbcb77b6be52c
Always print the naive product next to the correlated price. Never withhold
the price entirely; never present the naive product as the fair price.
"""
from __future__ import annotations
import math, random
from core_stats__sh999739317a472127 import norm_cdf, norm_ppf, pearson, clip

def measure_rho(series_a, series_b):
    """Pearson correlation of paired residuals/game-log values. Returns (rho, n)."""
    n = min(len(series_a), len(series_b))
    if n < 5: return None, n
    return pearson([float(x) for x in series_a[:n]], [float(x) for x in series_b[:n]]), n

def _cholesky(m):
    n = len(m); L = [[0.0]*n for _ in range(n)]
    for i in range(n):
        for j in range(i+1):
            s = sum(L[i][k]*L[j][k] for k in range(j))
            L[i][j] = math.sqrt(max(m[i][i]-s, 1e-12)) if i == j else (m[i][j]-s)/L[j][j] if L[j][j] else 0.0
    return L

def copula_joint_prob(probs, rho, n_sim=20000, seed=2024):
    """P(all legs hit) under equicorrelated Gaussian copula with correlation rho.
    rho=0 reproduces the naive product (sanity check in tests)."""
    k = len(probs)
    if k == 0: return 0.0
    if k == 1: return probs[0]
    rho = clip(rho, -0.9, 0.9)
    corr = [[1.0 if i == j else rho for j in range(k)] for i in range(k)]
    L = _cholesky(corr)
    thresholds = [norm_ppf(p) for p in probs]
    rng = random.Random(seed)
    hits = 0
    for _ in range(n_sim):
        z = [rng.gauss(0, 1) for _ in range(k)]
        x = [sum(L[i][j]*z[j] for j in range(i+1)) for i in range(k)]
        if all(x[i] < thresholds[i] for i in range(k)): hits += 1
    return hits / n_sim

def price_parlay(legs, rho, rho_source="measured"):
    """legs: [{label, p_hit}]"""
    probs = [clip(l["p_hit"], 0.001, 0.999) for l in legs]
    naive = 1.0
    for p in probs: naive *= p
    corr_p = copula_joint_prob(probs, rho) if len(probs) > 1 else probs[0]
    return {"legs": legs, "rho": rho, "rho_source": rho_source,
            "naive_product_p": round(naive, 6), "correlated_p": round(corr_p, 6),
            "fair_price_naive": round(naive, 4), "fair_price_copula": round(corr_p, 4),
            "correlation_adjustment": round(corr_p - naive, 6),
            "note": "Naive product assumes independence and understates/overstates joint "
                    "probability when legs are correlated (same game/team/pace effects). "
                    "Use correlated_p as fair price; naive shown for transparency."}

def daily_parlay_candidates(props, min_hits=9, window=10):
    """Select players who cleared their line in >=9 of last 10 games.
    props: [{player, team, prop, line, last10: [values...], games}]"""
    out = []
    for pr in props:
        vals = pr.get("last10", [])[-window:]
        if len(vals) < window: continue
        hits = sum(1 for v in vals if v > pr["line"])
        if hits >= min_hits:
            out.append({**pr, "hits_last10": hits, "hit_rate": hits/window})
    return sorted(out, key=lambda x: -x["hit_rate"])

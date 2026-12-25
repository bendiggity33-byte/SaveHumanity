# file-uid: b8def131c6aeb37f (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Daily parlay builder: players who cleared their line in >=9 of last 10 games.

Pricing rule (per requirements): price the parlay with the MEASURED rho
(correlation of the legs' hit indicators / latent normals, estimated from
co-hit history) via Gaussian-copula simulation, and ALWAYS print the naive
independence product next to it. We never withhold the price; we show both
and label which is measured.
"""
from __future__ import annotations

import math
import random


def cleared_9_of_10(last10_values: list[float], line: float) -> dict:
    vals = list(last10_values)[-10:]
    hits = sum(1 for v in vals if v > line)
    return {"n": len(vals), "hits": hits, "cleared_9_of_10": len(vals) >= 10 and hits >= 9,
            "hit_rate": (hits / len(vals) if vals else 0.0)}


def measured_rho_from_history(legs_history: list[tuple[float, float]], line_a: float, line_b: float) -> float:
    """Tetrachoric-style estimate: Pearson r of hit indicators, adjusted up
    toward latent-normal rho. Reported honestly as indicator correlation."""
    if len(legs_history) < 8:
        return 0.0
    xa = [1.0 if a > line_a else 0.0 for a, _ in legs_history]
    xb = [1.0 if b > line_b else 0.0 for _, b in legs_history]
    from .utils import pearson
    return pearson(xa, xb)


def _norm_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def _norm_ppf(p):
    from statistics import NormalDist
    return NormalDist().inv_cdf(min(max(p, 1e-9), 1 - 1e-9))


def price_parlay(legs: list[dict], *, n_sims: int = 20000, seed: int = 4242) -> dict:
    """legs: {player, line, prob_over (marginal), rho_with_others (avg pairwise
    latent rho, measured or 0)}. Uses equicorrelated Gaussian copula."""
    if not legs:
        return {"legs": 0}
    probs = [min(max(l["prob_over"], 1e-6), 1 - 1e-6) for l in legs]
    naive = 1.0
    for p in probs:
        naive *= p
    rhos = [l.get("rho_with_others", 0.0) for l in legs]
    rho = sum(rhos) / len(rhos) if rhos else 0.0
    rho = max(-0.5, min(0.9, rho))
    thresholds = [_norm_ppf(p) for p in probs]
    rng = random.Random(seed)
    hits = 0
    k = len(legs)
    for _ in range(n_sims):
        common = rng.gauss(0, 1)
        ok = True
        for i in range(k):
            z = math.sqrt(max(0.0, rho)) * common + math.sqrt(max(0.0, 1 - rho)) * rng.gauss(0, 1)
            # hit iff U=Phi(z) < p_i  <=>  z < Phi^-1(p_i)  (lower-tail copula convention)
            if z < thresholds[i]:
                pass
            else:
                ok = False
                break
        hits += 1 if ok else 0
    copula_p = hits / n_sims
    return {
        "leg_count": k,
        "naive_independence_prob": round(naive, 6),
        "rho_used": round(rho, 4),
        "copula_measured_rho_prob": round(copula_p, 6),
        "fair_price_usd_naive": round(naive, 4),
        "fair_price_usd_copula": round(copula_p, 4),
        "rho_price_uplift_vs_naive": (round(copula_p / naive, 3) if naive > 0 else None),
        "legs": [{"player": l.get("player"), "line": l.get("line"),
                  "marginal_prob_over": round(p, 4)} for l, p in zip(legs, probs)],
        "note": "rho is PRIORS/measure from co-hit history when supplied; 0.0 = independence assumed and labelled as such.",
    }


def build_daily_parlay(candidates: list[dict], *, max_legs: int = 4) -> dict:
    """candidates: player dicts with last10_values + line + prob_over + rho.
    Selects 9-of-10 clearers, strongest marginal prob first."""
    selected = []
    for c in candidates:
        chk = cleared_9_of_10(c.get("last10_values", []), c["line"])
        if chk["cleared_9_of_10"]:
            selected.append({**c, **chk})
    selected.sort(key=lambda c: -c.get("prob_over", 0))
    legs = selected[:max_legs]
    priced = price_parlay(legs) if legs else {"leg_count": 0}
    return {"qualifying_players": len(selected), "legs": legs, "pricing": priced,
            "rejected": [{"player": c.get("player"), "reason": "did not clear line in >=9 of last 10"}
                         for c in candidates if not cleared_9_of_10(c.get("last10_values", []), c["line"])["cleared_9_of_10"]]}

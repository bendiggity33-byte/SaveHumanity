"""Player-prop screening + parlays priced with measured correlation (rho).

Daily parlay rule (pre-registered): include a player only if he cleared the
same line in >=9 of his last 10 games (hit rate >= 0.90 on the last-10 window
of official game logs). Leg probabilities are priced two ways and BOTH are
printed: the naive product, and a Gaussian-copula price using the MEASURED
average pairwise hit correlation rho (phi coefficient on overlapping game
dates; equicorrelated copula sampled deterministically). Withholding the
price entirely is not allowed - the naive product is always shown next to
the rho-adjusted price so the correlation cost is visible.
"""
import hashlib
import math
import random
from statistics import NormalDist

_N = NormalDist()


def hit_rate_last_n(values: list[float], line: float, n: int = 10) -> dict:
    window = values[-n:]
    hits = sum(1 for v in window if v >= line)
    return {"games": len(window), "hits": hits, "hit_rate": round(hits / len(window), 4) if window else None,
            "cleared_9_of_10": bool(window and len(window) >= 10 and hits >= 9)}


def phi_coefficient(x: list[int], y: list[int]):
    """Pearson/phi correlation of two aligned binary hit series."""
    if len(x) != len(y) or len(x) < 3:
        return None
    mx, my = sum(x) / len(x), sum(y) / len(y)
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    den = (sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)) ** 0.5
    return round(num / den, 4) if den else 0.0


def measured_rho(hit_series_by_player: dict[str, list[int]]) -> dict:
    """Average pairwise phi across players with overlapping windows."""
    names = list(hit_series_by_player)
    vals = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = hit_series_by_player[names[i]], hit_series_by_player[names[j]]
            m = min(len(a), len(b))
            r = phi_coefficient(a[-m:], b[-m:]) if m >= 3 else None
            if r is not None:
                vals.append(r)
    if vals:
        return {"rho": round(sum(vals) / len(vals), 4), "pairs": len(vals),
                "basis": "measured phi on overlapping game dates"}
    return {"rho": 0.0, "pairs": 0, "basis": "PRIOR rho=0 (no overlapping history yet)"}


def copula_joint_probability(leg_probs: list[float], rho: float, n_sims: int = 20000, seed: int = 20261225) -> float:
    if not leg_probs:
        return 0.0
    if rho == 0.0:
        p = 1.0
        for x in leg_probs:
            p *= x
        return round(p, 6)
    thresholds = [_N.inv_cdf(min(0.999999, max(1e-6, 1 - p))) for p in leg_probs]
    rng = random.Random(seed)
    common_sd = math.sqrt(max(0.0, min(0.99, rho)))
    idio_sd = math.sqrt(max(0.0, 1 - common_sd ** 2))
    hits = 0
    for _ in range(n_sims):
        z0 = rng.gauss(0, 1)
        ok = True
        for t in thresholds:
            z = common_sd * z0 + idio_sd * rng.gauss(0, 1)
            if z < t:
                ok = False
                break
        hits += 1 if ok else 0
    return round(hits / n_sims, 6)


def price_parlay(legs: list[dict], hit_series_by_player: dict | None = None) -> dict:
    """legs: [{player, line, market_price_usd|None, p_hit}]"""
    naive = 1.0
    for leg in legs:
        naive *= leg["p_hit"]
    rho_info = measured_rho(hit_series_by_player or {})
    adjusted = copula_joint_probability([l["p_hit"] for l in legs], rho_info["rho"])
    return {
        "legs": legs,
        "naive_product_prob": round(naive, 6),
        "rho_adjusted_prob": adjusted,
        "correlation_cost": round(naive - adjusted, 6),
        "rho": rho_info,
        "note": "naive product always printed beside rho-adjusted price",
        "parlay_hash": hashlib.sha256(repr(sorted((l["player"], l["line"]) for l in legs)).encode()).hexdigest()[:16],
    }

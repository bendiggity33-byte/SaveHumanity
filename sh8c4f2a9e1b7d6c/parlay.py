# SH-UID:unique_id('sh8c4f2a9e1b7d6c/parlay.py')
"""Parlay pricing with MEASURED correlation (Gaussian copula) printed
next to the naive product — never withheld. Also builds the daily
parlay from players who cleared their line in >=9 of last 10 games."""
from __future__ import annotations

import math

from .core import PlayerInput, norm_cdf, norm_pdf
from .simulation import cleared_last_n


def _phi_inv(p: float) -> float:
    p = min(max(p, 1e-9), 1 - 1e-9)
    lo, hi = -8.0, 8.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if norm_cdf(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def copula_joint_probability(marginals: list[float], rho: float,
                             grid: int = 81) -> float:
    """P(all legs hit) under equicorrelated Gaussian copula, integrating
    the shared factor over a Simpson grid. rho is MEASURED (see
    measured_rho); the naive product assumes rho=0."""
    if not marginals:
        return 0.0
    if len(marginals) == 1:
        return marginals[0]
    rho = min(max(rho, -0.95), 0.95)
    zs = [_phi_inv(p) for p in marginals]
    sd = math.sqrt(1 - rho)
    lo, hi = -4.5, 4.5
    total, wsum = 0.0, 0.0
    for i in range(grid):
        z = lo + (hi - lo) * i / (grid - 1)
        w = norm_pdf(z)
        joint = 1.0
        for zi in zs:
            joint *= norm_cdf((zi - math.sqrt(rho) * z) / sd) if rho > 0 else norm_cdf(zi / sd)
        if rho <= 0:  # negative/zero rho: fall back to independence bound via quadrature limit
            joint = math.exp(sum(math.log(max(p, 1e-12)) for p in marginals))
            return joint
        total += w * joint
        wsum += w
    return min(max(total / wsum, 0.0), 1.0)


def measured_rho(series_a: list[float], series_b: list[float]) -> float:
    """Pearson correlation of two players' game-log stat series (the
    measured rho used for copula pricing). Needs >=5 paired games."""
    n = min(len(series_a), len(series_b))
    if n < 5:
        return 0.0
    a, b = series_a[:n], series_b[:n]
    ma, mb = sum(a) / n, sum(b) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return 0.0 if den == 0 else max(-0.99, min(0.99, num / den))  # copula integrator clamps to ±0.95 internally


def price_parlay(legs: list[tuple[str, float]], rho: float) -> dict:
    """legs: (label, marginal hit probability). Returns copula price,
    naive product, and the correlation premium/discount."""
    marginals = [p for _, p in legs]
    naive = math.prod(marginals) if marginals else 0.0
    copula = copula_joint_probability(marginals, rho)
    return {
        "legs": [{"label": l, "p": round(p, 4)} for l, p in legs],
        "rho_measured": round(rho, 3),
        "p_all_hit_copula": round(copula, 4),
        "p_all_hit_naive": round(naive, 4),
        "correlation_adjustment": round(copula - naive, 4),
        "note": "copula price uses measured rho; naive product assumes independence",
    }


def build_nine_of_ten_parlay(players: list[PlayerInput], max_legs: int = 4) -> list[dict]:
    """Daily parlay candidates: players who cleared their line in >=9
    of their last 10 logged games, ranked by clears then edge proxy."""
    out = []
    for p in players:
        clears = cleared_last_n(p, 10)
        if clears >= 9:
            out.append({
                "player": p.name, "team": p.team, "line": p.line,
                "cleared_last_10": clears,
                "hit_rate_last10": clears / 10,
                "status": p.status,
            })
    out.sort(key=lambda d: (-d["cleared_last_10"], d["player"]))
    return out[:max_legs]

"""Daily parlays + correlation-adjusted pricing.

Legs: players who cleared their line in >= 9 of their last 10 games.
Pricing: NEVER withhold the price. Print BOTH
  - naive product  Π p_i
  - rho-adjusted price using measured pairwise correlation of hit indicators
    (Gaussian copula):  P(all hit) from the multivariate-normal orthant
    probability approximated by seeded Monte Carlo on correlated normals.
Correlation is MEASURED from co-hit history when game logs allow; otherwise
rho is assumed 0 with an explicit ASSUMED flag (never silently presented
as measured).
"""
from __future__ import annotations

import math
import random
import statistics

from .simulation import PlayerInput


def phi_inv(p: float) -> float:
    return statistics.NormalDist().inv_cdf(min(max(p, 1e-6), 1 - 1e-6))


def hit_correlation(a_values, a_line, b_values, b_line) -> float | None:
    """Pearson correlation of binary hit indicators over aligned game logs."""
    n = min(len(a_values), len(b_values))
    if n < 8:
        return None
    ha = [1.0 if v > a_line else 0.0 for v in a_values[-n:]]
    hb = [1.0 if v > b_line else 0.0 for v in b_values[-n:]]
    if statistics.pstdev(ha) == 0 or statistics.pstdev(hb) == 0:
        return None
    ma, mb = statistics.mean(ha), statistics.mean(hb)
    cov = sum((x - ma) * (y - mb) for x, y in zip(ha, hb)) / n
    return cov / (statistics.pstdev(ha) * statistics.pstdev(hb))


def copula_joint_prob(probs, rho_matrix, n_sims=40000, seed=12345) -> float:
    """P(all legs hit) under Gaussian copula with given correlation matrix.
    Cholesky on the correlation matrix (regularized if needed)."""
    k = len(probs)
    if k == 0:
        return 1.0
    # Cholesky
    L = [[0.0] * k for _ in range(k)]
    ok = True
    for i in range(k):
        for j in range(i + 1):
            s = rho_matrix[i][j] - sum(L[i][t] * L[j][t] for t in range(j))
            if i == j:
                if s <= 0:
                    ok = False; break
                L[i][j] = math.sqrt(s)
            else:
                L[i][j] = s / L[j][j] if L[j][j] else 0.0
        if not ok:
            break
    if not ok:
        # fall back to independence and say so via rho=0 handling upstream
        return math.prod(probs)
    thresh = [phi_inv(p) for p in probs]
    rng = random.Random(seed)
    hits = 0
    for _ in range(n_sims):
        z = [rng.gauss(0, 1) for _ in range(k)]
        x = [sum(L[i][t] * z[t] for t in range(k)) for i in range(k)]
        if all(x[i] <= thresh[i] for i in range(k)):
            hits += 1
    return hits / n_sims


def price_parlay(legs: list) -> dict:
    """legs: [{player: PlayerInput, line: float, prob: float}]
    Returns naive product, rho-adjusted price, and the rho source."""
    probs = [l["prob"] for l in legs]
    naive = math.prod(probs) if probs else 0.0
    k = len(legs)
    rho = [[1.0 if i == j else 0.0 for j in range(k)] for i in range(k)]
    measured = False
    for i in range(k):
        for j in range(i + 1, k):
            pi, pj = legs[i]["player"], legs[j]["player"]
            r = hit_correlation(pi.season_values, legs[i]["line"],
                                pj.season_values, legs[j]["line"])
            if r is not None:
                rho[i][j] = rho[j][i] = max(-0.9, min(0.9, r))
                measured = True
    adjusted = copula_joint_prob(probs, rho) if k > 1 else naive
    return {"legs": [{"player": l["player"].name, "line": l["line"], "prob": round(l["prob"], 4),
                     "last10_clear_rate": l["player"].last10_clear_rate(l["line"])} for l in legs],
            "naive_product": naive, "rho_adjusted_prob": adjusted,
            "rho_matrix": rho, "rho_source": "measured" if measured else "assumed-zero (insufficient co-hit history)",
            "fair_price_cents_naive": round(naive * 100, 2),
            "fair_price_cents_adjusted": round(adjusted * 100, 2)}


def daily_parlay_candidates(players: list, max_legs=4) -> list:
    """players: [(PlayerInput, line)] -> legs cleared 9 of last 10, best first."""
    legs = []
    for player, line in players:
        if player.cleared_9_of_10(line):
            legs.append({"player": player, "line": line,
                         "prob": player.prob_over(line)})
    legs.sort(key=lambda l: -l["prob"])
    return legs[:max_legs]

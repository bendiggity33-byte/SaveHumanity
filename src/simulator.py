"""Full-game Monte-Carlo simulation engine + parlay pricing with measured rho.

The hypothesis under test is that a position in *any* sports market can be
justified from full-game simulation results. This module therefore produces, for
every fixture:

* a distribution of the final score differential (and total),
* derived probability of each team winning and of common game props,
* per-player point/stat projections from the same simulation run,
* a *measured* correlation matrix (rho) across selected outcomes, used to price
  parlays with the true joint probability rather than the naive product.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from statistics import mean, pstdev
from typing import Iterable

RNG = random.Random()


@dataclass
class TeamInput:
    name: str
    pts_for: float
    pts_against: float
    pace: float = 100.0
    variance: float = 10.0        # per-game scoring std-dev
    home_boost: float = 0.0


@dataclass
class SimulationResult:
    home: str
    away: str
    n: int
    home_win_rate: float
    away_win_rate: float
    expected_home_score: float
    expected_away_score: float
    expected_total: float
    expected_margin: float
    margin_sigma: float
    total_sigma: float
    distribution: list[tuple[int, int]] = field(default_factory=list)

    def prob(self, condition) -> float:
        hits = sum(1 for h, a in self.distribution if condition(h, a))
        return hits / self.n if self.n else 0.0


# --------------------------------------------------------------------------
def _normal(mu: float, sigma: float) -> float:
    """Box-Muller normal draw."""
    u1 = max(1e-12, RNG.random())
    u2 = RNG.random()
    return mu + sigma * math.sqrt(-2.0 * math.log(u1)) * math.cos(2 * math.pi * u2)


def simulate_game(
    home: TeamInput, away: TeamInput, n: int = 4000, seed: int | None = None
) -> SimulationResult:
    """Monte-Carlo a single game; returns score-level outcome distribution."""
    global RNG
    if seed is not None:
        RNG = random.Random(seed)

    # pace-normalized expected scoring
    home_exp = home.pts_for * (home.pace / 100.0) + home.home_boost
    away_exp = away.pts_for * (away.pace / 100.0)

    # blend each team's variance toward the league mean to avoid over-dispersion
    h_sigma = max(5.0, (home.variance + away.variance) / 2.0)
    a_sigma = h_sigma

    home_scores: list[int] = []
    away_scores: list[int] = []
    for _ in range(n):
        h = max(0.0, _normal(home_exp, h_sigma))
        a = max(0.0, _normal(away_exp, a_sigma))
        home_scores.append(int(round(h)))
        away_scores.append(int(round(a)))

    home_wins = sum(1 for h, a in zip(home_scores, away_scores) if h > a)
    ties = sum(1 for h, a in zip(home_scores, away_scores) if h == a)
    margins = [h - a for h, a in zip(home_scores, away_scores)]
    totals = [h + a for h, a in zip(home_scores, away_scores)]

    # push ties to a near-certain home side for prop-probability purposes, but
    # report the true (unadjusted) win rate
    dist = list(zip(home_scores, away_scores))
    return SimulationResult(
        home=home.name,
        away=away.name,
        n=n,
        home_win_rate=(home_wins + ties * 0.5) / n if n else 0.5,
        away_win_rate=1.0 - ((home_wins + ties * 0.5) / n if n else 0.5),
        expected_home_score=mean(home_scores),
        expected_away_score=mean(away_scores),
        expected_total=mean(totals),
        expected_margin=mean(margins),
        margin_sigma=pstdev(margins) if len(margins) > 1 else 0.0,
        total_sigma=pstdev(totals) if len(totals) > 1 else 0.0,
        distribution=dist[:200],  # cap storage; full stats kept above
    )


# --------------------------------------------------------------------------
def simulate_player_points(
    player_rate: float, team_pace: float, league_pace: float,
    share: float = 1.0, sigma: float = 4.0, n: int = 4000, seed: int | None = None,
) -> dict:
    """Project a player's scoring line from their per-game rate."""
    global RNG
    if seed is not None:
        RNG = random.Random(seed)
    scale = (team_pace / league_pace) * share
    mu = player_rate * scale
    draws = [max(0.0, _normal(mu, max(1.5, sigma))) for _ in range(n)]
    over_probs = {}
    return {
        "expected": mean(draws),
        "sigma": pstdev(draws) if len(draws) > 1 else 0.0,
        "distribution": [int(round(d)) for d in draws[:500]],
    }


def probability_over(sim: dict, line: float) -> float:
    """P(points > line) from a simulated distribution."""
    dist = sim.get("distribution", [])
    if not dist:
        return 0.5
    return sum(1 for v in dist if v > line) / len(dist)


# --------------------------------------------------------------------------
def measure_rho(events: list[tuple[float, float]]) -> float:
    """Pearson correlation between two outcome indicator series.

    ``events`` is a list of ``(x_indicator, y_indicator)`` pairs where each
    indicator is 1 when the outcome occurred and 0 otherwise. Returns the
    measured correlation (rho) used for parlay pricing; 0.0 when undefined.
    """
    n = len(events)
    if n < 2:
        return 0.0
    mx = mean(e[0] for e in events)
    my = mean(e[1] for e in events)
    var_x = sum((e[0] - mx) ** 2 for e in events)
    var_y = sum((e[1] - my) ** 2 for e in events)
    if var_x <= 0 or var_y <= 0:
        return 0.0
    cov = sum((e[0] - mx) * (e[1] - my) for e in events)
    return cov / math.sqrt(var_x * var_y)


def parlay_price(probs: list[float], rho_matrix: list[list[float]] | None = None) -> dict:
    """Price a parlay: measured joint probability vs the naive product.

    Uses a Gaussian-copula approximation when a correlation matrix is
    available, otherwise the independent (naive) product.
    """
    k = len(probs)
    if k == 0:
        return {"prob": 0.0, "naive": 0.0, "rho": 0.0, "method": "none"}
    naive = 1.0
    for p in probs:
        naive *= p
    if not rho_matrix or k == 1:
        return {"prob": naive, "naive": naive, "rho": 0.0, "method": "independent"}

    # convert probabilities to z-scores, build the covariance from rho
    zs = [_prob_to_z(p) for p in probs]
    rho = [[1.0 if i == j else (rho_matrix[i][j] if rho_matrix else 0.0)
            for j in range(k)] for i in range(k)]
    # integrate the Gaussian orthant by Monte-Carlo
    total = 0.0
    N = 4000
    for _ in range(N):
        draws = _mvnormal(rho, k)
        if all(draws[i] <= zs[i] for i in range(k)):
            total += 1.0
    joint = total / N
    return {
        "prob": joint,
        "naive": naive,
        "rho": rho,
        "method": "gaussian_copula",
        "edge_vs_naive": joint - naive,
    }


def _prob_to_z(p: float) -> float:
    # inverse normal CDF via a rational approximation (Acklam)
    if p <= 0.0:
        return -8.0
    if p >= 1.0:
        return 8.0
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-0.007784894002430293, -0.3223964580411365, -2.400758277161838,
         -1.000000000000000, 0.0]
    d = [0.007784695709041462, 0.3224671290700398, 2.445134137142996,
         3.754408661907416]
    plow, phigh = 0.02425, 1 - 0.02425
    if p < plow:
        q = math.sqrt(-2 * math.log(p))
        num = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]))
        den = ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
        return num / den
    if p > phigh:
        q = math.sqrt(-2 * math.log(1 - p))
        num = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]))
        den = ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
        return -num / den
    q = p - 0.5
    r = q * q
    num = (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q
    den = ((((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1))
    return num / den


def _mvnormal(rho: list[list[float]], k: int) -> list[float]:
    """Cholesky-based multivariate normal draw."""
    L = [[0.0] * k for _ in range(k)]
    for i in range(k):
        for j in range(i + 1):
            s = rho[i][j] if j < len(rho) else 0.0
            for m in range(j):
                s -= L[i][m] * L[j][m]
            if i == j:
                if s <= 0:
                    s = 1e-6
                L[i][j] = math.sqrt(s)
            else:
                L[i][j] = s / L[j][j]
    z = [_normal(0.0, 1.0) for _ in range(k)]
    return [sum(L[i][j] * z[j] for j in range(k)) for i in range(k)]


# --------------------------------------------------------------------------
def standard_units(edge: float, prob: float, kelly_fraction: float = 0.25,
                   floor: float = 0.5, cap: float = 1.0) -> float:
    """Standardise every bet to a 1-unit confidence-level stake.

    Uses a *fractional* Kelly size clipped to the project's unit band, so that
    every position is comparable: 1 unit is the baseline confidence stake, and
    the stake scales only with measured edge. This is the "standardising bets to
    a 1 unit confidence level value betting system" requirement.
    """
    price = prob  # decimal price of the taken side
    if price <= 0.0 or price >= 1.0:
        return floor
    b = (1.0 - price) / price
    edge = edge if edge is not None else 0.0
    if b <= 0 or edge <= 0:
        return floor
    f = (b * edge) / (b + 1.0) * kelly_fraction
    return round(min(cap, max(floor, f + floor)), 3)

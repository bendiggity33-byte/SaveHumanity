#!/usr/bin/env python3
"""sh_030118ca full-game simulation engine (illustrative defaults, NOT live stats).

Design intent (see docs/methodology__400a27d0831c8e2e.md):
  Hypothesis: a strategy that uses full-game simulation results as the basis for
  entering a position in any sports market can be pre-registered and tested.
  Method: two INDEPENDENT estimators (normal approximation + Monte Carlo),
  their disagreement published as the headline confidence signal.
  Every report is reproducible: all results derive from an explicit seed.

PARAMETERS ARE ILLUSTRATIVE DEFAULTS (not verified official stats). The pipeline
is structured so official current-season data drops into `TeamSeason` fields;
see docs/limitations_log__d6eb2bd909e42f47.md. NOT for real-money trading; demo
environment only.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Tuple


# ---------------- helpers ----------------

def normal_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def normal_ppf_approx(p: float) -> float:
    """Acklam's rational approximation (error ~1e-9), no external deps."""
    if p <= 0.0 or p >= 1.0:
        return float("inf") if p > 0.5 else float("-inf")
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131568168986e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
         3.754408661907416e+00]
    plow, phigh = 0.02425, 0.97575
    if p < plow:
        q = math.sqrt(-2.0 * math.log(p))
        r = (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / \
            ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
        return -(q + r)
    if p > phigh:
        q = math.sqrt(-2.0 * math.log(1.0 - p))
        r = (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / \
            ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
        return q + r
    q = p - 0.5
    r = q * q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5]) * q / \
           (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)


def ci_95(p: float, n: int) -> Tuple[float, float]:
    se = math.sqrt(max(p * (1.0 - p) / n, 1e-12))
    return max(0.0, p - 1.96 * se), min(1.0, p + 1.96 * se)


# ---------------- data model ----------------

@dataclass
class TeamSeason:
    """Measured current-season inputs for one team (illustrative defaults)."""
    name: str
    points_for: float                       # season avg points per game
    points_against: float                   # season avg points allowed per game
    sigma_offense: float = 4.5              # per-game offensive outcome sigma
    sigma_defense: float = 4.5              # per-game defensive outcome sigma
    games_played: int = 0
    home_win_rate: Optional[float] = None    # measured home win rate (home-court pin)
    luck_z_score: Optional[float] = None     # luck z-score vs expected (|z|<=1.96 required)
    rest_days: int = 1
    back_to_back: bool = False
    three_in_four: bool = False
    travel_miles: float = 0.0              # sourced arena-coordinate table


@dataclass
class GameParams:
    home: TeamSeason
    away: TeamSeason
    home_court_points: float = 2.5        # additive margin edge (illustrative NBA default)
    sigma_diff: Optional[float] = None     # override: sqrt(sum sigma^2)
    over_under: Optional[float] = None      # market line; None => model total
    n_sims: int = 2000
    seed: int = 7
    rho_parlay: float = 0.0               # measured parlay latent correlation
    market: str = "moneyline_home"
    price: float = 0.5


@dataclass
class EventAnalysis:
    market: str
    side: str
    p_model: float
    p_mc: float
    disagreement: float
    expected_value: float
    price: float
    ci_low: float
    ci_high: float
    n_sims: int
    seed: int
    meta: Dict = field(default_factory=dict)

    def to_dict(self) -> Dict:
        return asdict(self)


# ---------------- core math ----------------

def sigma_diff(params: GameParams) -> float:
    if params.sigma_diff is not None:
        return params.sigma_diff
    h, a = params.home, params.away
    return math.sqrt(h.sigma_offense**2 + h.sigma_defense**2
                     + a.sigma_offense**2 + a.sigma_defense**2)


def expected_margin_and_total(params: GameParams) -> Tuple[float, float, float, float]:
    """(mu_margin, mu_total, sigma_diff, sigma_total)."""
    h, a = params.home, params.away
    mu_margin = (h.points_for - a.points_against) + params.home_court_points
    mu_total = max(h.points_for, 0.0) + max(a.points_for, 0.0)
    sd = sigma_diff(params)
    sigma_total = math.sqrt(h.sigma_offense**2 + a.sigma_offense**2)
    return mu_margin, mu_total, sd, sigma_total


def home_win_prob_normal(params: GameParams) -> float:
    mu_margin, _, sd, _ = expected_margin_and_total(params)
    return normal_cdf(mu_margin / sd)


def over_prob_normal(params: GameParams) -> float:
    _, mu_total, _, sigma_total = expected_margin_and_total(params)
    line = params.over_under if params.over_under is not None else mu_total
    return normal_cdf((mu_total - line) / sigma_total)


def expected_value_of_side(model_prob: float, price: float) -> float:
    """EV per unit stake at Kalshi contract price `price` (0 < p <= 1).

    EV per share = p*(1.0/price - 1.0) - (1.0 - p) ... wait, computed as:
    EV per share = p - price  (since buying at `price` and receiving $1 on win).
    EV expressed in units of stake (stake = price per share):
        EV_stake = (p - price) / price
    """
    if price <= 0.0 or price > 1.0:
        return float("nan")
    return (model_prob - price) / price


def monte_carlo(params: GameParams) -> Dict[str, float]:
    rng = random.Random(params.seed)
    mu_margin, mu_total, sd, sigma_total = expected_margin_and_total(params)
    line = params.over_under if params.over_under is not None else mu_total
    home_wins = over_wins = 0
    totals = []
    for _ in range(params.n_sims):
        margin = rng.gauss(mu_margin, sd)
        total = rng.gauss(mu_total, sigma_total)
        totals.append(total)
        if margin > 0.0:
            home_wins += 1
        if total > line:
            over_wins += 1
    mean_total = sum(totals) / len(totals)
    var_total = sum((t - mean_total) ** 2 for t in totals) / len(totals)
    return {
        "home_win_mc": home_wins / params.n_sims,
        "over_mc": over_wins / params.n_sims,
        "mc_total_mean": mean_total,
        "mc_total_sd": math.sqrt(max(var_total, 1e-12)),
        "line": line,
        "n_sims": params.n_sims,
        "seed": params.seed,
    }


def analyze_market(params: GameParams, market: Optional[str] = None,
                   price: Optional[float] = None) -> EventAnalysis:
    market = market or params.market
    price = price if price is not None else params.price
    mc = monte_carlo(params)
    if market == "moneyline_home":
        p = home_win_prob_normal(params)
        mc_p = mc["home_win_mc"]
        side = "home"
    elif market == "moneyline_away":
        p = 1.0 - home_win_prob_normal(params)
        mc_p = 1.0 - mc["home_win_mc"]
        side = "away"
    elif market == "over":
        p = over_prob_normal(params)
        mc_p = mc["over_mc"]
        side = "over"
    elif market == "under":
        p = 1.0 - over_prob_normal(params)
        mc_p = 1.0 - mc["over_mc"]
        side = "under"
    else:
        raise ValueError(f"unsupported market: {market!r}")
    ev = expected_value_of_side(p, price)
    lo, hi = ci_95(mc_p, params.n_sims)
    return EventAnalysis(
        market=market, side=side, p_model=p, p_mc=mc_p,
        disagreement=abs(p - mc_p), expected_value=ev, price=price,
        ci_low=lo, ci_high=hi, n_sims=params.n_sims, seed=params.seed,
        meta={"seed": params.seed, "sigma_diff": sigma_diff(params),
              "over_under": params.over_under,
              "home_court_points": params.home_court_points},
    )


def parlay_probability(leg_probs: List[float], rho: float, n_sims: int = 2000,
                      seed: int = 11) -> Dict[str, float]:
    """Naive product vs rho-adjusted probability with shared-factor correlation.

    Each leg is latent N(0,1) with `rho` correlation to a shared factor:
        X_i = sqrt(rho) * F + sqrt(1 - rho) * e_i
    Leg i is "true" when X_i > normal_ppf_approx(1 - p_i).
    Naive (independence) is prod(p_i); adjusted is measured by simulation.
    """
    if not leg_probs:
        return {"naive": 0.0, "rho_adjusted": 0.0, "rho": rho, "legs": 0}
    naive = 1.0
    for p in leg_probs:
        naive *= p
    rng = random.Random(seed)
    c = [normal_ppf_approx(1.0 - p) for p in leg_probs]
    wins = 0
    for _ in range(n_sims):
        f = rng.gauss(0.0, 1.0)
        ok = True
        for i, p in enumerate(leg_probs):
            e = rng.gauss(0.0, 1.0)
            if rho > 0.0:
                x = math.sqrt(rho) * f + math.sqrt(1.0 - rho) * e
            else:
                x = e
            if x <= c[i]:
                ok = False
                break
        if ok:
            wins += 1
    return {"naive": naive, "rho_adjusted": wins / n_sims, "rho": rho,
            "legs": len(leg_probs)}


def bivariate_parlay_prob(p_a: float, p_b: float, rho: float,
                          n_sims: int = 4000, seed: int = 11) -> Dict[str, float]:
    """Explicit two-leg parlay probability (rho-adjusted vs naive)."""
    out = parlay_probability([p_a, p_b], rho, n_sims=n_sims, seed=seed)
    out["legs_p"] = [p_a, p_b]
    return out

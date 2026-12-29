"""Full-game Monte Carlo simulation with two independent estimators.

Estimator A (possession/pace): expected points from pace x blended
offensive/defensive efficiency. Home-court advantage is PINNED to the
measured home-win rate (converted to a point edge via a logistic link),
never freely fitted.

Estimator B (rating + market-anchored prior): Elo-style rating blended
with the market/closing line, weighted by measured out-of-sample
log-loss. The market prior is an input, not the answer.

The headline confidence signal is the DISAGREEMENT |A - B|; the blended
probability is published underneath, never as the headline.

Luck is reported as a per-team z-score; strategies leaning on teams
outside the |z| < 2 noise band are refused by the gates module.
"""
from __future__ import annotations

import math
import random
import statistics
from typing import Any, Optional

from h3ddd1ed648b__config import (
    DISAGREEMENT_THRESHOLD,
    LUCK_Z_BAND,
    MONTE_CARLO_SIMS,
)


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _logistic(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x))


def home_court_point_edge(measured_home_win_rate: float, scale: float = 12.0) -> float:
    """Pin home-court advantage to the measured home-win rate.

    Inverts the logistic: edge = scale * logit(home_win_rate). With a
    measured 0.55 home-win rate and scale 12 this is ~2.4 points.
    """
    p = min(max(measured_home_win_rate, 0.51), 0.75)
    return scale * math.log(p / (1.0 - p))


def luck_zscore(actual_wins: int, expected_wins: float, games: int) -> float:
    """Luck as a z-score: (actual - expected) / sqrt(n p (1-p))."""
    if games <= 0:
        return 0.0
    p = expected_wins / games
    sd = math.sqrt(games * p * (1.0 - p))
    if sd == 0:
        return 0.0
    return (actual_wins - expected_wins) / sd


def estimator_a(
    home: dict, away: dict, home_edge_pts: float, league_avg_pts: float = 112.0
) -> dict:
    """Pace/possession estimator. Returns expected scores + win prob."""
    pace = (home["pace"] + away["pace"]) / 2.0
    home_exp = (pace / 100.0) * ((home["off_rtg"] + away["def_rtg"]) / 2.0) + home_edge_pts
    away_exp = (pace / 100.0) * ((away["off_rtg"] + home["def_rtg"]) / 2.0)
    margin = home_exp - away_exp
    # Margin std ~ 12 pts in the NBA; win prob via normal CDF.
    win_prob = _norm_cdf(margin / 12.0)
    return {"home_exp": home_exp, "away_exp": away_exp, "margin": margin, "win_prob": win_prob}


def estimator_b(
    home: dict,
    away: dict,
    market_home_prob: float,
    oos_logloss_model: float,
    oos_logloss_market: float,
) -> dict:
    """Rating + market-anchored prior estimator.

    Blends the pure rating win prob with the market line, weighted by
    measured out-of-sample log-loss (lower loss = more weight).
    """
    rating_margin = (home["elo"] - away["elo"]) / 25.0  # ~ points
    rating_prob = _logistic(rating_margin / 6.0)
    total = oos_logloss_model + oos_logloss_market
    w_model = oos_logloss_market / total if total > 0 else 0.5
    blended = w_model * rating_prob + (1.0 - w_model) * market_home_prob
    return {"win_prob": blended, "rating_prob": rating_prob, "w_model": w_model}


def simulate_game(
    home: dict,
    away: dict,
    home_edge_pts: float,
    market_home_prob: float,
    oos_logloss_model: float = 0.65,
    oos_logloss_market: float = 0.60,
    n_sims: int = MONTE_CARLO_SIMS,
    seed: int = 42,
    injury_adjustments: Optional[list] = None,
) -> dict:
    """Run both estimators + Monte Carlo. Returns the full result dict."""
    rng = random.Random(seed)
    est_a = estimator_a(home, away, home_edge_pts)
    est_b = estimator_b(home, away, market_home_prob, oos_logloss_model, oos_logloss_market)

    # Injury adjustments: minutes share removed redistributes production.
    adj_home, adj_away = 0.0, 0.0
    if injury_adjustments:
        for adj in injury_adjustments:
            if adj["team"] == home["team"]:
                adj_home += adj["points_delta"]
            elif adj["team"] == away["team"]:
                adj_away += adj["points_delta"]

    home_mu = est_a["home_exp"] + adj_home
    away_mu = est_a["away_exp"] + adj_away
    home_sd = 11.0
    away_sd = 11.0

    wins = 0
    margins: list[float] = []
    totals: list[float] = []
    for _ in range(n_sims):
        h = rng.gauss(home_mu, home_sd)
        a = rng.gauss(away_mu, away_sd)
        if h > a:
            wins += 1
        margins.append(h - a)
        totals.append(h + a)

    mc_win_prob = wins / n_sims
    se = math.sqrt(mc_win_prob * (1.0 - mc_win_prob) / n_sims)

    disagreement = abs(est_a["win_prob"] - est_b["win_prob"])
    blend = 0.5 * (est_a["win_prob"] + est_b["win_prob"])

    return {
        "estimator_a_win_prob": est_a["win_prob"],
        "estimator_b_win_prob": est_b["win_prob"],
        "disagreement": disagreement,
        "blend_win_prob": blend,
        "mc_win_prob": mc_win_prob,
        "mc_standard_error": se,
        "expected_margin": statistics.mean(margins),
        "margin_std": statistics.pstdev(margins),
        "expected_total": statistics.mean(totals),
        "total_std": statistics.pstdev(totals),
        "n_sims": n_sims,
        "injury_adjustments_applied": injury_adjustments or [],
        "agreement_ok": disagreement <= DISAGREEMENT_THRESHOLD,
    }


def player_prop_prob(player: dict, line: float, over: bool = True) -> dict:
    """P(player clears line) from season + career means/stds.

    Blends current-season and career distributions (50/50), then applies
    a normal CDF. Returns the probability plus the std-dev edge vs a
    market-implied probability when supplied.
    """
    mu = 0.5 * (player["season_mean"] + player["career_mean"])
    sd = 0.5 * (player["season_std"] + player["career_std"])
    if sd <= 0:
        sd = 1.0
    z = (line - mu) / sd
    p_over = 1.0 - _norm_cdf(z)
    return {
        "player": player["name"],
        "line": line,
        "mu": mu,
        "sd": sd,
        "p_over": p_over if over else 1.0 - p_over,
        "z": z,
    }


def cleared_last_10(player: dict, line: float | None = None) -> bool:
    """True when the player cleared the line in 9+ of the last 10 games.

    Accepts either explicit booleans in `last10` or raw stat values in
    `last_10_cleared` (a value counts as cleared when it meets/exceeds line).
    """
    if player.get("last10"):
        return sum(1 for x in player["last10"] if x) >= 9
    line = line if line is not None else player.get("line")
    vals = player.get("last_10_cleared", [])
    if line is None or not vals:
        return False
    return sum(1 for v in vals if v >= line) >= 9


def parlay_price(legs: list[float], rho: float) -> dict:
    """Price a parlay with measured rho (correlation) vs naive product.

    Naive = product of leg probs (assumes independence). With positive
    rho the true joint probability is lower than naive for correlated
    legs; we apply a Gaussian-copula-style haircut and print both.
    """
    naive = 1.0
    for p in legs:
        naive *= p
    # Correlation haircut: effective prob shrinks toward naive^(1+rho).
    adjusted = naive ** (1.0 + max(0.0, rho))
    return {"naive_product": naive, "rho_adjusted": adjusted, "rho": rho}

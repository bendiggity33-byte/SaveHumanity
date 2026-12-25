"""Two INDEPENDENT estimators. Their disagreement is the headline confidence
signal; the blend is published underneath, never as a single blended rating.

Estimator A (fundamentals, no market input):
  season point-differential + measured home-win-rate-pinned home advantage.
  HA is NOT freely fitted: HA_points = sigma * Phi^-1(measured_home_win_rate),
  so the model reproduces the observed home-win frequency by construction.

Estimator B (market-anchored prior + regression features):
  logistic blend of (i) adjusted season win% differential, rest differential,
  modeled injury impact, and (ii) the traded market price, weighted by
  measured out-of-sample log-loss of each component (softmax(-logloss)).
  With no settled history the weight is an explicit 0.50/0.50 PRIOR, flagged
  as such in every output, and gate G9 stays 'na' until settled data exists.

Luck z-score per team: (actual_wins - expected_wins) / sqrt(sum p_i(1-p_i))
using Estimator-A pre-game probabilities. |z|>2 = outside the noise band.
"""
import math
import statistics
from statistics import NormalDist

import core_config_sh2f3f3f38fcdcc938f as C

_N = NormalDist()


def log_loss(probs, outcomes) -> float:
    eps = 1e-9
    tot = 0.0
    for p, y in zip(probs, outcomes):
        p = min(1 - eps, max(eps, p))
        tot += -(y * math.log(p) + (1 - y) * math.log(1 - p))
    return tot / len(probs) if probs else float("nan")


def home_advantage_points(league: str, measured_home_win_rate: float | None = None) -> float:
    """Pinned to measured home-win rate through the margin sigma (not fitted)."""
    rate = measured_home_win_rate if measured_home_win_rate is not None else \
        C.LEAGUE_DEFAULT_HOME_WIN_RATE.get(league, 0.58)
    rate = min(0.75, max(0.50, rate))
    return round(C.LEAGUE_SIGMA.get(league, 12.0) * _N.inv_cdf(rate), 3)


def estimator_a(team: dict) -> dict:
    """Expected home margin from season differentials alone."""
    league = team.get("league", "NBA")
    ha = home_advantage_points(league, team.get("measured_home_win_rate"))
    home_diff = team["home_diff_per_game"]
    away_diff = team["away_diff_per_game"]
    rest_adj = team.get("rest_adjustment_home", 0.0) - team.get("rest_adjustment_away", 0.0)
    injury_adj = team.get("injury_margin_adj_home", 0.0) - team.get("injury_margin_adj_away", 0.0)
    margin = (home_diff - away_diff) / 2.0 + ha + rest_adj + injury_adj
    sigma = C.LEAGUE_SIGMA.get(league, 12.0)
    p_home = _N.cdf(margin / sigma)
    return {"p_home": round(min(0.99, max(0.01, p_home)), 4),
            "expected_margin_home": round(margin, 3),
            "home_advantage_points": ha, "sigma": sigma,
            "home_advantage_basis": "pinned to measured home-win rate via sigma*Phi^-1(rate)"}


def _sigmoid(x):
    return 1.0 / (1.0 + math.exp(-max(-30, min(30, x))))


def estimator_b(team: dict, market_price_usd: float | None, oos: dict | None = None) -> dict:
    """Market-anchored prior blended with a feature regression, OOS-weighted."""
    reg = 0.55 + 1.8 * (team.get("home_win_pct", 0.5) - team.get("away_win_pct", 0.5))
    reg += 0.03 * (team.get("rest_diff_days", 0))
    reg += 0.02 * ((team.get("injury_margin_adj_home", 0.0) - team.get("injury_margin_adj_away", 0.0)))
    p_reg = min(0.97, max(0.03, _sigmoid(2.2 * (reg - 0.5) + 0.8 * (reg - 0.5))))
    if market_price_usd is None:
        out = {"p_home": round(p_reg, 4), "p_regression": round(p_reg, 4), "p_market": None,
               "weight_market": 0.0, "weight_basis": "no market quote; regression only"}
        return out
    if oos and oos.get("n", 0) >= 20 and oos.get("logloss_model") is not None and oos.get("logloss_market") is not None:
        wm, wr = math.exp(-oos["logloss_market"]), math.exp(-oos["logloss_model"])
        w_market = wm / (wm + wr)
        basis = f"out-of-sample log-loss (n={oos['n']})"
    else:
        w_market = 0.50
        basis = "PRIOR 0.50 (no settled OOS history yet; G9 = na)"
    p = w_market * market_price_usd + (1 - w_market) * p_reg
    return {"p_home": round(min(0.99, max(0.01, p)), 4), "p_regression": round(p_reg, 4),
            "p_market": market_price_usd, "weight_market": round(w_market, 4), "weight_basis": basis}


def luck_zscore(team_results: list[dict]) -> dict:
    """team_results: [{p_win_expected, won}] pre-game Estimator-A probs."""
    if not team_results:
        return {"z": None, "note": "no played games"}
    exp_wins = sum(r["p_win_expected"] for r in team_results)
    act_wins = sum(1 for r in team_results if r["won"])
    var = sum(r["p_win_expected"] * (1 - r["p_win_expected"]) for r in team_results)
    z = (act_wins - exp_wins) / math.sqrt(var) if var > 0 else 0.0
    return {"z": round(z, 3), "expected_wins": round(exp_wins, 2), "actual_wins": act_wins,
            "noise_band": 2.0, "outside_band": abs(z) > 2.0}


def disagreement(p_a: float, p_b: float) -> float:
    return round(abs(p_a - p_b), 4)

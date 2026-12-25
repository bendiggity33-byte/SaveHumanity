"""Monte-Carlo full-game simulation.

Hypothesis under test (pre-registered in strategies/): full-game simulation
results, built from current-season + career-season player/team inputs, are a
basis for position entry in any sports market. The simulation samples team
scores from a bivariate-normal approximation calibrated to expected margin
(Estimator A) and expected total (pace-based), with score correlation rho=0.10
(shrinkage prior; updated from settled residuals by the self-improvement loop).

Injury impact enters as modeled minutes/usage redistribution: a star marked
OUT removes his usage share, replaced at replacement-level efficiency, which
lowers expected margin/total BEFORE simulation (see apply_injury_impact).
The same machinery reports in-game win-probability swing potential: the
distribution of |p_after_25pct - p_pre| implied by quarter-margin variance.
"""
import math
import random
import statistics

import core_config_sh2f3f3f38fcdcc938f as C


def apply_injury_impact(base_margin: float, absent_players: list[dict]) -> dict:
    """absent_players: [{usage_share, eff_delta_points}] -> margin adjustment."""
    adj = 0.0
    for p in absent_players:
        adj -= p.get("usage_share", 0.0) * p.get("eff_delta_points", 0.0) * 10.0
    return {"margin_adjusted": round(base_margin + adj, 3), "injury_margin_delta": round(adj, 3),
            "note": "usage redistributed at replacement level; delta applied pre-simulation"}


def simulate_game(expected_margin_home: float, expected_total: float, league: str,
                  n: int = C.MC_SIMULATIONS, seed: int = C.MC_SEED, rho: float = 0.10) -> dict:
    sigma_m = C.LEAGUE_SIGMA.get(league, 12.0)
    sigma_t = sigma_m * 1.35  # total-score dispersion scales with margin sigma
    rng = random.Random(seed)
    home_wins = 0
    ahead_at_25 = 0
    swings = []
    for _ in range(n):
        z1, z2 = rng.gauss(0, 1), rng.gauss(0, 1)
        margin = expected_margin_home + sigma_m * z1
        total = expected_total + sigma_t * (rho * z1 + math.sqrt(1 - rho * rho) * z2)
        home_score = (total + margin) / 2.0
        away_score = (total - margin) / 2.0
        if home_score > away_score:
            home_wins += 1
        # quarter-1 win-prob swing proxy: margin pace at 25% of game
        m25 = margin * 0.25 + sigma_m * 0.5 * rng.gauss(0, 1)
        p25 = 0.5 + 0.5 * math.erf((m25 / (sigma_m)) / math.sqrt(2))
        if m25 > 0:
            ahead_at_25 += 1
        swings.append(abs(p25 - (home_wins / max(1, _ + 1))))
    p = home_wins / n
    se = math.sqrt(p * (1 - p) / n) if n else 0.0
    return {
        "p_home_win_sim": round(p, 4),
        "mc_standard_error": round(se, 4),
        "mc_simulations": n,
        "mc_seed": seed,
        "score_correlation_rho": rho,
        "expected_home_score": round((expected_total + expected_margin_home) / 2.0, 2),
        "expected_away_score": round((expected_total - expected_margin_home) / 2.0, 2),
        "mean_abs_25pct_winprob_swing": round(statistics.fmean(swings), 4) if swings else None,
        "share_home_ahead_at_25pct": round(ahead_at_25 / n, 4) if n else None,
    }


def expected_total(home_pace_pts: float, away_pace_pts: float, league: str) -> float:
    """Pace-based expected total from season scoring inputs (points)."""
    default = {"NBA": 226.0, "NFL": 46.0, "NCAAF": 56.0, "NCAAMB": 142.0, "NCAAWB": 134.0}.get(league, 220.0)
    if home_pace_pts and away_pace_pts:
        return round((home_pace_pts + away_pace_pts), 2)
    return default

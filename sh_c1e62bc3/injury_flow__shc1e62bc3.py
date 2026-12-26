"""In-game injury impact on game flow and win-probability swings.

Quantifies what the canonical static estimator only approximates: how a
pre-game injury (OUT/QUESTIONABLE/...) AND a hypothetical in-game exit of a
rotation player change (a) expected team points via minutes redistribution at
the canonical REPLACEMENT_EFFICIENCY, (b) the quarter-by-quarter win-probability
trajectory, and (c) the *distribution* of the swing (paired Monte Carlo), not
just its mean.

Method (deterministic, seeded, stdlib-only):
- Healthy and injured rotations are priced with the canonical
  ``savehumanity.estimators.adjusted_player_minutes`` /
  ``estimator_b_expected_points`` so this module cannot drift from theModel B
  used for live signals.
- Game flow: each period's margin delta ~ Normal(expected_period_margin,
  sd_total/sqrt(periods)). The trajectory reported is P(home leads after
  period q) — how the lead probability evolves as the game unfolds.
- Paired sims: healthy and injured paths share the same random draws, so the
  per-sim "points cost of injuries" distribution (mean, P10/P50/P90) is a
  clean causal contrast, free of Monte Carlo noise in the difference.
- In-game exit hazard: per period, with probability ``q`` a team's
  highest-minute *available* player exits for the rest of the game; his
  remaining production is replaced at REPLACEMENT_EFFICIENCY. This is the
  tail-risk channel a pre-game status cannot see.

All inputs are plain dicts matching the canonical players-table schema
(player_id, team, name, season_ppg, minutes_share). Statuses are canonical
NBA-style strings. Nothing here places trades; it feeds Gate G7 (injuries
accounted) and the report's injury-swing analysis.
"""
from __future__ import annotations

import math
import random
import statistics
from typing import Any

try:  # canonical estimators (normal case: run from repo root)
    from savehumanity.estimators import (
        REPLACEMENT_EFFICIENCY,
        estimator_b_expected_points,
        norm_cdf,
        pinned_home_court_points,
        adjusted_player_minutes,
        MARGIN_SD,
    )
except Exception:  # pragma: no cover - standalone fallback
    REPLACEMENT_EFFICIENCY = 0.85
    MARGIN_SD = {"NBA": 12.0, "NFL": 13.5, "NCAA Football": 17.0,
                 "NCAA Men's Basketball": 11.0, "NCAA Women's Basketball": 13.0}

    def norm_cdf(x):
        return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))

    def pinned_home_court_points(home_win_rate, league):
        return 0.0

    def adjusted_player_minutes(players, injuries):
        return [dict(p) for p in players]

    def estimator_b_expected_points(team_players, base):
        return base


PERIODS = {"NBA": 4, "NFL": 4, "NCAA Football": 4,
           "NCAA Men's Basketball": 2, "NCAA Women's Basketball": 4}
# NCAA MBB plays 2 halves; trajectories still reported per period.


def _team_expected(players: list[dict], injuries: dict[str, str], base_ppg: float) -> float:
    adj = adjusted_player_minutes(players, injuries)
    return estimator_b_expected_points(adj, base_ppg)


def player_injury_attribution(players: list[dict], injuries: dict[str, str]) -> list[dict]:
    """Per-player production lost to pre-game injury, at replacement efficiency.

    Points lost for player i ≈ season_ppg_i * (1 - minutes_factor_i) *
    (1 - REPLACEMENT_EFFICIENCY) when healthy teammates absorb his minutes
    (mirrors the canonical absorption algebra). Sorted descending by cost.
    """
    from savehumanity.estimators import INJURY_MINUTES_FACTOR  # canonical factors only
    rows = []
    for p in players:
        status = (injuries.get(p.get("player_id", "")) or injuries.get(p.get("name", "")) or "").upper()
        factor = INJURY_MINUTES_FACTOR.get(status, 1.0)
        lost = float(p.get("season_ppg") or 0) * (1 - factor)
        rows.append({
            "player": p.get("name"), "player_id": p.get("player_id"),
            "team": p.get("team"), "status": status or "ACTIVE",
            "minutes_share": float(p.get("minutes_share") or 0),
            "points_lost_gross": round(lost, 3),
            "points_lost_net": round(lost * (1 - REPLACEMENT_EFFICIENCY), 3),
        })
    return sorted(rows, key=lambda r: -r["points_lost_net"])


def _top_available_player(players: list[dict], injuries: dict[str, str]) -> dict | None:
    avail = []
    for p in players:
        status = (injuries.get(p.get("player_id", "")) or injuries.get(p.get("name", "")) or "").upper()
        if status not in ("OUT", "DOUBTFUL"):
            avail.append(p)
    if not avail:
        return None
    return max(avail, key=lambda p: float(p.get("minutes_share") or 0))


def _points_lost_if_exits(player: dict, remaining_fraction: float) -> float:
    """Net points lost when `player` exits now: his remaining production at
    (1 - REPLACEMENT_EFFICIENCY)."""
    return float(player.get("season_ppg") or 0) * remaining_fraction * (1 - REPLACEMENT_EFFICIENCY)


def simulate_game_flow(
    home_players: list[dict], away_players: list[dict],
    injuries: dict[str, str],
    home_base_ppg: float, away_base_ppg: float,
    league: str = "NBA", home_win_rate: float = 0.585,
    n_sims: int = 4000, seed: int = 20261226,
    in_game_exit_prob_per_period: float = 0.0,
) -> dict[str, Any]:
    """Paired healthy-vs-injured flow simulation. See module docstring."""
    if n_sims <= 0:
        raise ValueError("n_sims must be positive")
    periods = PERIODS.get(league, 4)
    sd_total = MARGIN_SD.get(league, 12.0)
    sd_q = sd_total / math.sqrt(periods)
    hca = pinned_home_court_points(home_win_rate, league)

    home_healthy = _team_expected(home_players, {}, home_base_ppg)
    away_healthy = _team_expected(away_players, {}, away_base_ppg)
    home_inj = _team_expected(home_players, injuries, home_base_ppg)
    away_inj = _team_expected(away_players, injuries, away_base_ppg)

    margin_healthy = (home_healthy - away_healthy) + hca
    margin_injured = (home_inj - away_inj) + hca
    pregame_cost_home = home_healthy - home_inj   # points the injuries cost home
    pregame_cost_away = away_healthy - away_inj

    home_star = _top_available_player(home_players, injuries)
    away_star = _top_available_player(away_players, injuries)

    rng = random.Random(seed)
    wins_healthy = wins_injured = wins_hazard = 0
    # flow trajectory: P(home LEADS after period q). (Mean conditional
    # eventual-win prob would be a near-flat martingale and carry no flow
    # information; lead probability shows how the injury bends the game.)
    traj_injured = [0] * periods
    traj_healthy = [0] * periods
    cost_samples: list[float] = []       # margin(healthy) - margin(injured), same draws
    hazard_cost_samples: list[float] = []

    for _ in range(n_sims):
        draws = [rng.gauss(0.0, sd_q) for _ in range(periods)]
        # --- healthy path ---
        cum_h = 0.0
        for q in range(periods):
            cum_h += margin_healthy / periods + draws[q]
            traj_healthy[q] += 1 if cum_h > 0 else 0
        wins_healthy += 1 if cum_h > 0 else 0
        # --- injured path (same draws) ---
        cum_i = 0.0
        for q in range(periods):
            cum_i += margin_injured / periods + draws[q]
            traj_injured[q] += 1 if cum_i > 0 else 0
        wins_injured += 1 if cum_i > 0 else 0
        cost_samples.append(cum_h - cum_i)
        # --- injured path + in-game exit hazard (fresh draws for the hazard only) ---
        cum_hz = 0.0
        home_out = away_out = False
        for q in range(periods):
            if in_game_exit_prob_per_period > 0:
                if not home_out and home_star and rng.random() < in_game_exit_prob_per_period:
                    home_out = True
                if not away_out and away_star and rng.random() < in_game_exit_prob_per_period:
                    away_out = True
            # per-period expected margin; an exit early in the game removes
            # that player's remaining production spread over remaining periods
            exp_q = margin_injured / periods
            remaining = periods - q
            remaining_fraction = remaining / periods
            if home_out and home_star:
                exp_q -= _points_lost_if_exits(home_star, remaining_fraction) / remaining
            if away_out and away_star:
                exp_q += _points_lost_if_exits(away_star, remaining_fraction) / remaining
            cum_hz += exp_q + draws[q]
        wins_hazard += 1 if cum_hz > 0 else 0
        hazard_cost_samples.append(cum_h - cum_hz)

    def _quantiles(xs: list[float]) -> dict[str, float]:
        if not xs:
            return {"p10": 0.0, "p50": 0.0, "p90": 0.0, "mean": 0.0, "sd": 0.0}
        s = sorted(xs)
        def q(p):
            idx = min(len(s) - 1, max(0, int(p * len(s))))
            return round(s[idx], 3)
        return {"p10": q(0.10), "p50": q(0.50), "p90": q(0.90),
                "mean": round(statistics.fmean(xs), 3), "sd": round(statistics.pstdev(xs), 3)}

    p_healthy = wins_healthy / n_sims
    p_injured = wins_injured / n_sims
    attribution = (player_injury_attribution(home_players, injuries)
                   + player_injury_attribution(away_players, injuries))
    return {
        "league": league, "periods": periods, "sd_total": sd_total,
        "hca_points_pinned": round(hca, 3),
        "expected_home_points_healthy": round(home_healthy, 2),
        "expected_home_points_injured": round(home_inj, 2),
        "expected_away_points_healthy": round(away_healthy, 2),
        "expected_away_points_injured": round(away_inj, 2),
        "pregame_points_cost_home": round(pregame_cost_home, 3),
        "pregame_points_cost_away": round(pregame_cost_away, 3),
        "analytic_win_prob_healthy": round(norm_cdf(margin_healthy / sd_total), 4),
        "analytic_win_prob_injured": round(norm_cdf(margin_injured / sd_total), 4),
        "sim_win_prob_healthy": round(p_healthy, 4),
        "sim_win_prob_injured": round(p_injured, 4),
        "win_prob_swing_pp_pregame": round((p_injured - p_healthy) * 100, 2),
        "sim_win_prob_with_ingame_exit_hazard": round(wins_hazard / n_sims, 4),
        "win_prob_swing_pp_with_hazard": round((wins_hazard / n_sims - p_healthy) * 100, 2),
        "paired_points_cost_distribution": _quantiles(cost_samples),
        "hazard_points_cost_distribution": _quantiles(hazard_cost_samples),
        "trajectory_healthy_lead_prob": [round(x / n_sims, 4) for x in traj_healthy],
        "trajectory_injured_lead_prob": [round(x / n_sims, 4) for x in traj_injured],
        "in_game_exit_prob_per_period": in_game_exit_prob_per_period,
        "n_sims": n_sims, "seed": seed,
        "top_home_exit_risk_player": (home_star.get("name") if home_star else None),
        "top_away_exit_risk_player": (away_star.get("name") if away_star else None),
        "player_attribution": [r for r in attribution if r["points_lost_net"] > 0],
        "monte_carlo_se_win_prob": round(math.sqrt(max(p_injured * (1 - p_injured), 1e-9) / n_sims), 4),
    }

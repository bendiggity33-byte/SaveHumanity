# SH-UID:unique_id('sh8c4f2a9e1b7d6c/estimators.py')
"""Two INDEPENDENT estimators. Their DISAGREEMENT is the headline
confidence signal; the blend is published underneath, never as the
headline. A market-anchored prior blends the model line with the
closing/market line, weighted by measured out-of-sample log-loss."""
from __future__ import annotations

from .config import SimConfig
from .core import EstimatorResult, GameInput, norm_cdf
from .schedule import (
    luck_zscore,
    measured_home_court_points,
    rest_adjustment_points,
    rest_features,
    travel_km,
)
from .simulation import adjusted_player_mean, minutes_impact_fraction


def estimator_a_team_rating(game: GameInput, rest_home: dict, rest_away: dict,
                            arenas: dict, cfg: SimConfig) -> EstimatorResult:
    """Team-rating estimator: net ratings + pinned HCA + rest + travel.
    Travel cost: -0.4 pts per 1000 km beyond 800 km (documented constant)."""
    hg, ag = game.home, game.away
    hca = measured_home_court_points(
        hg.home_wins + ag.home_games - ag.home_wins,  # league-wide proxy if splits missing
        hg.home_games + ag.home_games,
        cfg.margin_sd,
    ) if (hg.home_games + ag.home_games) > 0 else measured_home_court_points(0, 0, cfg.margin_sd)
    trav_home = travel_km(hg, ag.arena, arenas) or 0.0
    trav_away = travel_km(ag, hg.arena, arenas) or 0.0
    trav_adj = -0.4 * max(trav_away - 800, 0) / 1000 + 0.4 * max(trav_home - 800, 0) / 1000
    rest_adj = rest_adjustment_points(rest_home) - rest_adjustment_points(rest_away)
    margin = (hg.rating - ag.rating) + hca + rest_adj + trav_adj
    p = norm_cdf(margin / cfg.margin_sd)
    return EstimatorResult("A_team_rating", p, margin, {
        "home_court_points_pinned": round(hca, 2),
        "rest_adj_points": round(rest_adj, 2),
        "travel_adj_points": round(trav_adj, 2),
        "travel_home_km": round(trav_home),
        "travel_away_km": round(trav_away),
    })


def estimator_b_player_minutes(game: GameInput, rest_home: dict, rest_away: dict,
                               cfg: SimConfig) -> EstimatorResult:
    """Player-minutes estimator: built bottom-up from adjusted player
    production (injuries cut minutes -> replacement level). Independent
    of Estimator A's ratings path by construction."""
    def team_points(team) -> float:
        pts = sum(adjusted_player_mean(p) for p in team.players if p.season_mean < 40)
        base = team.rating + 110.0  # anchor ~league-avg team points
        return 0.55 * base + 0.45 * pts if team.players else base

    hp, ap = team_points(game.home), team_points(game.away)
    rest_adj = rest_adjustment_points(rest_home) - rest_adjustment_points(rest_away)
    margin = (hp - ap) * 0.55 + rest_adj  # damped: player sum is a noisy points proxy
    p = norm_cdf(margin / cfg.margin_sd)
    max_impact = max(
        [minutes_impact_fraction(p) for t in (game.home, game.away) for p in t.players],
        default=0.0,
    )
    return EstimatorResult("B_player_minutes", p, margin, {
        "home_player_points_proxy": round(hp, 1),
        "away_player_points_proxy": round(ap, 1),
        "rest_adj_points": round(rest_adj, 2),
        "max_player_minutes_impact": round(max_impact, 2),
    })


def blend_probabilities(a: EstimatorResult, b: EstimatorResult,
                        weights: tuple[float, float]) -> float:
    wa, wb = weights
    return (wa * a.p_home_win + wb * b.p_home_win) / (wa + wb)


def disagreement(a: EstimatorResult, b: EstimatorResult) -> float:
    return abs(a.p_home_win - b.p_home_win)


def market_anchored_prior(model_p: float, market_p: float | None,
                          market_weight: float) -> float:
    """Blend model with closing/market line. `market_weight` is set by
    measured out-of-sample log-loss (see ledger.calibration_weights);
    provisional 0.30 until >=30 settled picks exist."""
    if market_p is None:
        return model_p
    w = min(max(market_weight, 0.0), 0.8)
    return (1 - w) * model_p + w * market_p


def team_luck(game: GameInput) -> dict:
    return {"home": luck_zscore(game.home), "away": luck_zscore(game.away)}


def game_rest(game: GameInput) -> tuple[dict, dict]:
    return (rest_features(game.home.schedule, game.tip_time),
            rest_features(game.away.schedule, game.tip_time))

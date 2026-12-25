# file-uid: 90878fe9898c16a9 (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Two INDEPENDENT estimators; their DISAGREEMENT is the headline confidence
signal (per requirements). No single blended rating is ever the headline.

Estimator A — Ratings: net rating (off - def per 100 poss) difference ->
expected margin -> win probability. Uses season-to-date ratings.
Estimator B — Tempo/Opponent-split: pace-adjusted four-factor style estimate
using offensive rating vs opponent defensive rating specifically (not the
team's own net rating), plus rest/travel. Deliberately different inputs and
formula so agreement is informative rather than mechanical.

Market-anchored prior: final probability blends the model with the market
line, weighted by measured out-of-sample log-loss of each (lower log-loss
gets more weight). The blend is published UNDER the disagreement headline.
"""
from __future__ import annotations

import math
from statistics import NormalDist

from .simulation import TeamInput, expected_points, injury_quality_penalty
from .utils import clamp

_ND = NormalDist()

LEAGUE_MARGIN_SD = {"NBA": 13.5, "NFL": 13.9, "NCAAF": 17.0, "NCAAM": 11.5, "NCAAW": 13.0}


def _wp_from_margin(margin_home: float, league: str) -> float:
    sd = LEAGUE_MARGIN_SD.get(league.upper(), 13.5)
    return _ND.cdf(margin_home / sd)


def estimator_a_ratings(home: TeamInput, away: TeamInput, *, home_edge_points: float,
                        league: str = "NBA") -> dict:
    """Net-rating difference at blended pace -> margin -> WP."""
    pace = 0.5 * (home.pace + away.pace)
    net_h = home.off_rating - home.def_rating
    net_a = away.off_rating - away.def_rating
    margin = (net_h - net_a) * pace / 100.0 + home_edge_points \
        - injury_quality_penalty(home) + injury_quality_penalty(away)
    return {"estimator": "A_ratings", "expected_margin_home": margin,
            "home_win_prob": clamp(_wp_from_margin(margin, league), 0.005, 0.995),
            "inputs": {"net_rating_home": net_h, "net_rating_away": net_a, "pace": pace,
                       "home_edge_points": home_edge_points}}


def estimator_b_tempo_split(home: TeamInput, away: TeamInput, *, home_edge_points: float,
                            league: str = "NBA") -> dict:
    """Matchup-specific: home offence vs away defence and vice versa, tempo
    pulled toward league pace, plus explicit rest/travel penalties. Different
    inputs from A (no net ratings), so A/B agreement means something."""
    neutral = 100.0
    pts_h = expected_points(home, away, home_edge_points, neutral_pace=neutral) + home_edge_points
    pts_a = expected_points(away, home, home_edge_points, neutral_pace=neutral)
    pts_h -= injury_quality_penalty(home)
    pts_a -= injury_quality_penalty(away)
    margin = pts_h - pts_a
    return {"estimator": "B_tempo_split", "expected_margin_home": margin,
            "home_win_prob": clamp(_wp_from_margin(margin, league), 0.005, 0.995),
            "expected_total": pts_h + pts_a,
            "inputs": {"pts_home": pts_h, "pts_away": pts_a, "home_edge_points": home_edge_points}}


def logloss_weights(logloss_a: float, logloss_b: float) -> tuple[float, float]:
    """Inverse-logloss weights (lower measured OOS log-loss -> more weight)."""
    eps = 1e-6
    ia, ib = 1.0 / (logloss_a + eps), 1.0 / (logloss_b + eps)
    return ia / (ia + ib), ib / (ia + ib)


def blend_with_market(p_model: float, p_market: float, logloss_model: float,
                      logloss_market: float) -> dict:
    """Market-anchored prior: weight each by measured OOS log-loss."""
    eps = 1e-6
    wm = 1.0 / (logloss_market + eps)
    wx = 1.0 / (logloss_model + eps)
    w_market = wm / (wm + wx)
    return {"blended_prob": clamp(w_market * p_market + (1 - w_market) * p_model, 0.001, 0.999),
            "weight_on_market": w_market, "weight_on_model": 1 - w_market,
            "logloss_model": logloss_model, "logloss_market": logloss_market}


def compare(home: TeamInput, away: TeamInput, *, home_edge_points: float,
            league: str = "NBA", market_home_prob: float | None = None,
            oos_logloss: dict | None = None) -> dict:
    """Producer of the headline: DISAGREEMENT first, blend underneath."""
    a = estimator_a_ratings(home, away, home_edge_points=home_edge_points, league=league)
    b = estimator_b_tempo_split(home, away, home_edge_points=home_edge_points, league=league)
    pa, pb = a["home_win_prob"], b["home_win_prob"]
    disagreement = abs(pa - pb)
    if oos_logloss:
        wa, wb = logloss_weights(oos_logloss.get("A", 0.7), oos_logloss.get("B", 0.7))
    else:
        wa = wb = 0.5
    blended = clamp(wa * pa + wb * pb, 0.005, 0.995)
    result = {
        "headline_disagreement": disagreement,
        "estimator_A_home_wp": pa, "estimator_B_home_wp": pb,
        "estimator_A_margin": a["expected_margin_home"], "estimator_B_margin": b["expected_margin_home"],
        "weights": {"A": wa, "B": wb},
        "blended_home_wp": blended,
        "confidence_label": ("HIGH_AGREEMENT" if disagreement <= 0.05 else
                             "MEDIUM_AGREEMENT" if disagreement <= 0.12 else "LOW_AGREEMENT_CONTESTED"),
        "estimator_A": a, "estimator_B": b,
    }
    if market_home_prob is not None and oos_logloss:
        result["market_anchor"] = blend_with_market(
            blended, market_home_prob, oos_logloss.get("blended", 0.65),
            oos_logloss.get("market", 0.62))
    return result

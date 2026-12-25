"""Two INDEPENDENT estimators. Their disagreement is the headline confidence
signal; any blend is printed underneath, never as the headline.

Estimator A — pace-adjusted ratings model (no market input):
  expected margin from (offH - defA) - (offA - defH), rescaled by the
  expected possessions from both teams' paces, plus home-court advantage
  PINNED to the measured league home-win rate (not freely fitted):
      HC_points = margin_sd * Phi^{-1}(home_win_rate)
  Derivation: if margin ~ N(hc, sd), then P(home win) = Phi(hc/sd), so
  hc = sd * Phi^{-1}(home_win_rate). home_win_rate and sd are *measured*
  from the collected schedule/results; until they are measured the caller
  must pass measured values (we never silently fit HC).

Estimator B — market-anchored model (independent feature set, market prior):
  builds its own margin from luck-shrunk ratings + rest/back-to-back +
  travel + injury availability, converts to a probability, then blends
  with the de-vigged market probability:
      pB = w * p_features + (1 - w) * p_market_devigged
  w is chosen by measured out-of-sample log-loss on settled history
  (grid search in fit_blend_weight). With no OOS sample, w=None and
  Estimator B is reported as UNMEASURED — gate G5 then fails, by design.

Luck z-score per team:
  luck = actual_win_pct - pythagorean_win_pct(point_diff)
  z = luck / sqrt(p(1-p)/games)   (binomial noise band)
  Strategies leaning on a team with |z| beyond the noise band are refused
  publication (gate G8), because the edge is likely regression bait.

Both estimators expose prob_home_win. For player props / non-game events
the pipeline supplies prop-specific estimators in simulation.py; disagreement
there is |p_sim - p_market_devigged| between the sim and the market anchor.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .models import TeamRatings
from .stats_math import (brier, clamp, log_loss, norm_cdf, norm_ppf, prob_margin_beats)


@dataclass
class EstimatorOutput:
    name: str
    prob_home_win: float
    expected_margin: float
    details: dict


@dataclass
class GameProbabilities:
    est_a: EstimatorOutput
    est_b: EstimatorOutput
    disagreement: float            # |pA - pB|  <-- HEADLINE confidence signal
    blend_prob_home_win: float     # printed underneath, for reference only
    blend_weight_on_a: float       # measured OOS weight if available else 0.5 (labelled)
    blend_measured: bool
    home_court_points: float
    luck_z: dict                   # team -> z


def measured_home_court_points(home_win_rate: float, margin_sd: float) -> float:
    """Pin home-court advantage to the measured home-win rate."""
    if not 0.0 < home_win_rate < 1.0:
        raise ValueError("home_win_rate must be measured and in (0,1)")
    if margin_sd <= 0:
        raise ValueError("margin_sd must be positive")
    return margin_sd * norm_ppf(home_win_rate)


def pythagorean_win_pct(point_diff_per_game: float, exponent: float = 14.0,
                        points_per_game: float = 110.0) -> float:
    """Pythagorean expectation: E = PF^e / (PF^e + PA^e) reparameterised by diff."""
    pf = points_per_game / 2 + point_diff_per_game / 2
    pa = points_per_game / 2 - point_diff_per_game / 2
    if pf <= 0 or pa <= 0:
        return 0.5
    num = pf ** exponent
    return num / (num + pa ** exponent)


def luck_zscore(team: TeamRatings) -> float | None:
    if team.win_pct is None or team.point_diff_per_game is None or team.games_played <= 0:
        return None
    exp = pythagorean_win_pct(team.point_diff_per_game)
    luck = team.win_pct - exp
    sd = math.sqrt(max(exp * (1 - exp), 1e-9) / team.games_played)
    return luck / sd if sd > 0 else None


def _possessions(t: TeamRatings) -> float | None:
    return t.pace


def estimator_a(home: TeamRatings, away: TeamRatings, home_court_points: float,
                margin_sd: float) -> EstimatorOutput:
    """Pace-adjusted ratings margin -> win probability. No market input."""
    if None in (home.off_rating, home.def_rating, away.off_rating, away.def_rating):
        raise ValueError("Estimator A requires off/def ratings for both teams")
    per100 = (home.off_rating - away.def_rating) - (away.off_rating - home.def_rating)
    paces = [p for p in (_possessions(home), _possessions(away)) if p]
    # rescale: ratings are per-100-poss; a game with P possessions scales the edge
    poss = (sum(paces) / len(paces)) if paces else 100.0
    margin = per100 * poss / 100.0 + home_court_points
    prob = prob_margin_beats(margin, margin_sd)
    return EstimatorOutput(
        name="A_pace_adjusted_ratings", prob_home_win=prob, expected_margin=margin,
        details={"per100_edge": per100, "possessions_used": poss,
                 "home_court_points_pinned": home_court_points, "margin_sd": margin_sd},
    )


def _feature_margin(home: TeamRatings, away: TeamRatings) -> tuple[float, dict]:
    """Estimator B's own margin: luck-shrunk net rating + schedule/injury context.

    Net-rating differences are shrunk toward 0 by the luck z-score:
    a team whose wins exceed its point-differential expectation gets its
    rating discounted (regression to the mean), and vice versa.
    """
    if None in (home.net_rating, away.net_rating, home.pace, away.pace):
        raise ValueError("Estimator B requires net ratings and paces")
    def shrunk(t: TeamRatings) -> float:
        z = luck_zscore(t)
        shrink = 1.0 if z is None else clamp(1.0 - 0.10 * max(0.0, abs(z) - 1.0), 0.5, 1.0)
        return t.net_rating * shrink, z, shrink
    nh, zh, sh = shrunk(home)
    na, za, sa = shrunk(away)
    poss = (home.pace + away.pace) / 2.0
    margin = (nh - na) * poss / 100.0
    notes = {"home_luck_z": zh, "away_luck_z": za,
             "home_shrink": sh, "away_shrink": sa}
    # rest / back-to-back / 3-in-4 (from official schedule, computed upstream)
    for label, t, sign in (("home", home, +1), ("away", away, -1)):
        if t.back_to_back:
            margin += sign * -1.5  # CONFIG assumption (points), gate-visible in details
            notes[f"{label}_b2b"] = True
        if t.rest_days is not None and t.rest_days >= 3:
            margin += sign * 0.75
            notes[f"{label}_rest3plus"] = True
        if t.games_last_4_days is not None and t.games_last_4_days >= 3:
            margin += sign * -1.0
            notes[f"{label}_3in4"] = True
        if t.travel_km_last_7d is not None:
            margin += sign * clamp(-t.travel_km_last_7d / 8000.0, -2.0, 0.0)
            notes[f"{label}_travel_km_7d"] = t.travel_km_last_7d
    notes["possessions_used"] = poss
    return margin, notes


def fit_blend_weight(held_out: list[tuple[float, float, float, bool]]) -> float | None:
    """Pick w in p = w*pA + (1-w)*pB minimising OOS log-loss.

    held_out rows: (p_model_a, p_model_b_pure, p_market_devigged, outcome_home).
    Returns None when there is no usable OOS sample (estimator B stays
    UNMEASURED; the system must not invent a weight).
    """
    rows = [r for r in held_out if r and all(v is not None for v in r)]
    if len(rows) < 20:
        return None
    best_w, best_ll = None, math.inf
    for i in range(21):
        w = i / 20.0
        ll = sum(log_loss(w * pa + (1 - w) * pm, y) for pa, _pb, pm, y in rows) / len(rows)
        if ll < best_ll:
            best_ll, best_w = ll, w
    return best_w


def estimate_game(home: TeamRatings, away: TeamRatings, *, home_win_rate: float,
                  margin_sd: float, market_prob_home: float | None,
                  oos_blend_weight: float | None,
                  home_court_points: float | None = None) -> GameProbabilities:
    """Full two-estimator output for one game.

    home_court_points defaults to the value PINNED to the measured
    home_win_rate; passing an explicitly fitted value is refused unless it
    equals the pinned value (within rounding) — that is the point of pinning.
    """
    pinned = measured_home_court_points(home_win_rate, margin_sd)
    if home_court_points is not None and abs(home_court_points - pinned) > 0.51:
        raise ValueError(
            "Home-court advantage must stay pinned to the measured home-win "
            f"rate ({pinned:.2f} pts); refusing freely-fitted {home_court_points}"
        )
    a = estimator_a(home, away, pinned, margin_sd)
    feat_margin, notes = _feature_margin(home, away)
    p_features = prob_margin_beats(feat_margin + pinned, margin_sd)
    if market_prob_home is None:
        # No market anchor yet: B is its pure feature model, labelled as such.
        b_prob, b_details = p_features, {"anchor": "none", **notes}
    else:
        w = 0.5 if oos_blend_weight is None else clamp(oos_blend_weight, 0.0, 1.0)
        b_prob = w * p_features + (1 - w) * clamp(market_prob_home, 1e-6, 1 - 1e-6)
        b_details = {"anchor": "market_devigged", "feature_prob": p_features,
                     "market_prob": market_prob_home, "blend_weight_features": w,
                     "market_prior_weight_measured_oos": oos_blend_weight is not None, **notes}
    b = EstimatorOutput(name="B_market_anchored", prob_home_win=b_prob,
                        expected_margin=feat_margin + pinned, details=b_details)
    measured = oos_blend_weight is not None
    w_blend = oos_blend_weight if measured else 0.5
    blend = clamp(w_blend * a.prob_home_win + (1 - w_blend) * b.prob_home_win, 1e-9, 1 - 1e-9)
    return GameProbabilities(
        est_a=a, est_b=b, disagreement=abs(a.prob_home_win - b.prob_home_win),
        blend_prob_home_win=blend, blend_weight_on_a=w_blend, blend_measured=measured,
        home_court_points=pinned,
        luck_z={home.team: luck_zscore(home), away.team: luck_zscore(away)},
    )


def calibration_oos(records: list[tuple[float, bool]]) -> dict:
    """Measured OOS log-loss / Brier for a probability series (for gate G5)."""
    if not records:
        return {"n": 0, "log_loss": None, "brier": None}
    ll = sum(log_loss(p, y) for p, y in records) / len(records)
    br = sum(brier(p, y) for p, y in records) / len(records)
    return {"n": len(records), "log_loss": ll, "brier": br}

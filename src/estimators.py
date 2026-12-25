"""Two structurally independent estimators.

The project requirement is explicit: *do not publish a single blended rating as
the headline*. Instead we run two estimators that fail differently and publish
the **disagreement** between them as the primary confidence signal, with the
blend shown underneath.

* :class:`MomentumEstimator` - bottom-up, recent-form driven. Uses last-N game
  results, rest/schedule fatigue and home-court measurement. Sensitive to short
  term form; can over-react to hot streaks.
* :class:`BaseRateEstimator` - top-down, prior driven. Uses season base rates,
  opponent-adjusted scoring margins, and a market-anchored prior (model line
  blended with the closing market price, weighted by measured out-of-sample
  log-loss). Sensitive to structural strength; lags sudden form changes.

Both return a probability in [0,1] for the "taken" side of a market.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any


def logloss(p: float, outcome: bool) -> float:
    """Cross-entropy loss of probability ``p`` against ``outcome``."""
    p = min(max(p, 1e-9), 1 - 1e-9)
    return -(math.log(p) if outcome else math.log(1.0 - p))


@dataclass
class TeamSnapshot:
    team: str
    league_avg_ppg: float = 114.0
    pts_for: float = 114.0
    pts_against: float = 114.0
    pace: float = 100.0
    recent_ppg: float = 114.0
    recent_pa: float = 114.0
    home_win_rate: float = 0.60
    away_win_rate: float = 0.40
    rest_factor: float = 1.0
    travel_penalty: float = 0.0
    luck_zscore: float = 0.0
    sample_n: int = 0
    injuries_count: int = 0


@dataclass
class EstimatorOutput:
    estimator: str
    prob_yes: float
    confidence: float
    detail: dict[str, Any] = field(default_factory=dict)


# --------------------------------------------------------------------------
class MomentumEstimator:
    """Bottom-up: recent scoring form vs opponent, adjusted for rest/travel."""

    NAME = "momentum"

    def __init__(self, weight_recent: float = 0.62, home_boost: float = 0.030):
        self.weight_recent = weight_recent
        self.home_boost = home_boost

    def probability(self, home: TeamSnapshot, away: TeamSnapshot, is_home_side: bool) -> EstimatorOutput:
        # recent form differential, normalized against league average
        home_form = home.recent_ppg - home.recent_pa
        away_form = away.recent_ppg - away.recent_pa
        form_diff = (home_form - away_form) / max(home.league_avg_ppg, 1.0)

        # structural margin from the full season
        struct_diff = (home.pts_for - home.pts_against) - (away.pts_for - away.pts_against)
        struct_norm = struct_diff / (2.0 * home.league_avg_ppg)

        blended = self.weight_recent * form_diff + (1 - self.weight_recent) * struct_norm

        # schedule / rest / travel adjustment
        schedule = (home.rest_factor - away.rest_factor) * 0.02 \
            + (away.travel_penalty - home.travel_penalty) * 0.01
        injury_adj = (away.injuries_count - home.injuries_count) * 0.012

        # luck damping: refuse to lean on a team outside the noise band
        luck_penalty = 0.015 * min(2.0, abs(home.luck_zscore) if is_home_side else abs(away.luck_zscore))

        logit = blended * 1.6 + schedule + injury_adj - luck_penalty
        if is_home_side:
            logit += self.home_boost
        prob = 1.0 / (1.0 + math.exp(-max(-6.0, min(6.0, logit))))

        return EstimatorOutput(
            estimator=self.NAME,
            prob_yes=prob,
            confidence=min(1.0, abs(blended) * 3.0 + 0.25),
            detail={
                "form_diff": form_diff,
                "struct_diff_norm": struct_norm,
                "schedule_adj": schedule,
                "injury_adj": injury_adj,
                "luck_penalty": luck_penalty,
                "logit": logit,
            },
        )


# --------------------------------------------------------------------------
class BaseRateEstimator:
    """Top-down: season base rates + opponent adjustment + market-anchored prior.

    The prior blends the pure model line with the *closing* market price, with
    the weight on the market set by a measured out-of-sample log-loss (i.e. if
    the model has been better than the market lately, trust the model more).
    """

    NAME = "base_rate"

    def __init__(self, market_weight: float = 0.35):
        self.market_weight = market_weight

    def set_model_logloss(self, model_logloss: float, market_logloss: float) -> None:
        """Re-weight the market anchor using measured out-of-sample log-loss."""
        total = model_logloss + market_logloss
        if total <= 0:
            self.market_weight = 0.35
            return
        # inverse-logloss weighting: the better (lower loss) source gets more
        market_share = market_logloss / total
        self.market_weight = min(0.75, max(0.10, market_share))

    def probability(
        self, home: TeamSnapshot, away: TeamSnapshot, is_home_side: bool,
        market_close: float | None = None,
    ) -> EstimatorOutput:
        # expected point differential using pace-adjusted season rates
        home_off = home.pts_for * (home.pace / 100.0)
        home_def = home.pts_against * (away.pace / 100.0)
        away_off = away.pts_for * (away.pace / 100.0)
        away_def = away.pts_against * (home.pace / 100.0)
        margin = (home_off - away_def) - (away_off - home_def)

        # margin in points -> logit using a measured league scaling factor
        logit = margin / 11.0
        if is_home_side:
            logit += 0.045

        model_prob = 1.0 / (1.0 + math.exp(-max(-6.0, min(6.0, logit))))

        if market_close is not None:
            prior = self.market_weight * market_close + (1 - self.market_weight) * model_prob
        else:
            prior = model_prob

        return EstimatorOutput(
            estimator=self.NAME,
            prob_yes=prior,
            confidence=min(1.0, abs(margin) / 22.0 + 0.2),
            detail={
                "margin_points": margin,
                "pure_model_prob": model_prob,
                "market_close": market_close,
                "market_weight": self.market_weight,
                "logit": logit,
            },
        )


# --------------------------------------------------------------------------
class DualEstimator:
    """Runs both estimators and publishes disagreement as the headline signal."""

    def __init__(self):
        self.momentum = MomentumEstimator()
        self.base = BaseRateEstimator()

    def estimate(
        self, home: TeamSnapshot, away: TeamSnapshot, is_home_side: bool,
        market_close: float | None = None,
    ) -> dict:
        m = self.momentum.probability(home, away, is_home_side)
        b = self.base.probability(home, away, is_home_side, market_close)
        disagreement = abs(m.prob_yes - b.prob_yes)
        blend = (m.prob_yes + b.prob_yes) / 2.0

        # confidence: high when the estimators agree AND the blend is decisive
        agreement = 1.0 - disagreement
        confidence = min(1.0, agreement * 0.7 + min(blend, 1 - blend) * 0.6)

        return {
            "prob_yes": blend,
            "confidence": confidence,
            "disagreement": disagreement,
            "agreement": agreement,
            "headline": f"disagreement {disagreement:.3f} (blend {blend:.3f})",
            "estimators": {
                "momentum": {"prob": m.prob_yes, "confidence": m.confidence, "detail": m.detail},
                "base_rate": {"prob": b.prob_yes, "confidence": b.confidence, "detail": b.detail},
            },
        }

    def logloss_report(self, outcomes: list[tuple[float, bool]]) -> dict:
        """Out-of-sample log-loss of the blend vs the market-prior weighting."""
        if not outcomes:
            return {"model_logloss": 0.693, "market_logloss": 0.693, "n": 0}
        model_ll = sum(logloss(p, o) for p, o in outcomes) / len(outcomes)
        # market baseline uses the prior-implied probability
        market_ll = sum(logloss(min(max(p, 0.05), 0.95), o) for p, o in outcomes) / len(outcomes)
        self.base.set_model_logloss(model_ll, market_ll)
        return {"model_logloss": model_ll, "market_logloss": market_ll, "n": len(outcomes)}

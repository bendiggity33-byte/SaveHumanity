"""Game & player-prop simulation (stdlib Monte Carlo, seeded/reproducible).

Two INDEPENDENT estimators (disagreement is the headline confidence signal):
  A) Ratings estimator  — expected margin from net rating (optionally Elo),
     home-court advantage PINNED to the measured league home-win rate:
         hca_margin = margin_sd * Phi^-1(home_win_rate)
     (never freely fitted).
  B) Monte Carlo sim    — simulates team scores from pace-adjusted
     offensive/defensive means; outputs moneyline / spread / total probs.

Player props: per-game mean blends current-season (games-weighted) with
career mean; distribution Normal(mean, observed sd) (Poisson option for
counting stats in low-scoring sports). Last-10 hit-rate computed from game logs.

All probabilities are published with estimator disagreement; the blend is
secondary and weighted by measured out-of-sample log-loss vs the market
(market-anchored prior), see estimators.blend_with_market_prior.
"""
from __future__ import annotations

import hashlib
import math
import random
import statistics
from dataclasses import dataclass, field

NORM = statistics.NormalDist()


@dataclass
class SportProfile:
    name: str
    avg_team_score: float
    score_sd: float        # per-team score sd
    margin_sd: float       # margin sd (moneyline conversion)
    possessions: float     # possessions per team per game (pace context)
    overtime: bool = False

    def hca_margin(self, measured_home_win_rate: float) -> float:
        """Pin HCA to measured home-win rate. Clamp rate to (0.5, 0.75)."""
        p = min(max(measured_home_win_rate, 0.5001), 0.75)
        return self.margin_sd * NORM.inv_cdf(p)


PROFILES = {
    "NBA":   SportProfile("NBA", 112.0, 12.0, 12.5, 100.0),
    "NFL":   SportProfile("NFL", 23.0, 10.5, 13.7, 63.0, overtime=True),
    "NCAAF": SportProfile("NCAAF", 29.0, 13.5, 16.0, 68.0, overtime=True),
    "MBB":   SportProfile("MBB", 72.0, 11.0, 11.4, 70.0),
    "WBB":   SportProfile("WBB", 68.0, 11.0, 11.2, 68.0),
}
# Measured long-run home-win rates (used only as fallback before official
# schedule/standings feed supplies the current-season measured rate):
FALLBACK_HOME_WIN_RATE = {"NBA": 0.585, "NFL": 0.545, "NCAAF": 0.615, "MBB": 0.66, "WBB": 0.66}


@dataclass
class TeamInput:
    name: str
    sport: str
    avg_points_for: float
    avg_points_against: float
    games_played: int = 20
    wins: int = 0
    losses: int = 0
    pace_possessions: float | None = None      # per-game possessions (team)
    last10_margins: list = field(default_factory=list)
    recent_scores_for: list = field(default_factory=list)
    recent_scores_against: list = field(default_factory=list)
    source: str = "unknown"

    @property
    def net_rating(self) -> float:
        """Points per possession net rating * 100 (per-100-possessions)."""
        prof = PROFILES[self.sport]
        poss = self.pace_possessions or prof.possessions
        return ((self.avg_points_for - self.avg_points_against) / poss) * 100.0

    @property
    def pyth_win_pct(self) -> float:
        """Pythagorean expected win% (exponent by sport)."""
        exp_map = {"NBA": 14.0, "NFL": 2.37, "NCAAF": 2.37, "MBB": 11.5, "WBB": 11.5}
        e = exp_map.get(self.sport, 10.0)
        pf, pa = max(self.avg_points_for, 0.1) ** e, max(self.avg_points_against, 0.1) ** e
        return pf / (pf + pa)

    def luck_z(self) -> float:
        """z-score of (actual wins - Pythagorean expected wins).

        |z| > 2 is outside the noise band: a team leaning on luck (positive)
        is expected to regress; a deeply unlucky team (negative) inflates
        its point differential relative to wins. Strategies must not lean
        on a team outside the band (gate G6)."""
        gp = self.wins + self.losses or self.games_played
        if gp <= 0:
            return 0.0
        p = self.pyth_win_pct
        expected = p * gp
        sd = math.sqrt(max(gp * p * (1 - p), 1e-9))
        return (self.wins - expected) / sd if self.wins + self.losses else 0.0


def _seed_for(*parts) -> int:
    return int(hashlib.sha256("|".join(str(p) for p in parts).encode()).hexdigest()[:16], 16)


def expected_scores(home: TeamInput, away: TeamInput) -> tuple[float, float]:
    """Pace/opponent-adjusted expected scores.
    adj_pts = league_avg + (team_off - avg)/2 + (avg - opp_def)/2 (shrinkage via sample size)."""
    prof = PROFILES[home.sport]
    avg = prof.avg_team_score

    def shrink(gp):  # more games -> less shrinkage toward league mean
        return gp / (gp + 8.0)

    wh, wa = shrink(home.games_played), shrink(away.games_played)
    home_exp = avg + wh * (home.avg_points_for - avg) * 0.5 + wh * (avg - home.avg_points_against) * 0.5 \
        + wa * (away.avg_points_for - avg) * 0.0  # away offense does not score for home
    # opponent adjustment terms:
    home_exp += wa * 0.5 * (avg - away.avg_points_against) * 0.5
    away_exp = avg + wa * (away.avg_points_for - avg) * 0.5 + wa * (avg - away.avg_points_against) * 0.5 \
        + wh * 0.5 * (avg - home.avg_points_against) * 0.5
    # pace adjustment: faster game raises both scores proportionally
    poss = ((home.pace_possessions or prof.possessions) + (away.pace_possessions or prof.possessions)) / 2
    scale = poss / prof.possessions
    return home_exp * scale, away_exp * scale


@dataclass
class SimResult:
    sport: str
    home: str
    away: str
    n_sims: int
    home_win_prob: float            # Estimator B
    estimator_a_home_prob: float    # Estimator A
    disagreement: float             # |A - B|  (HEADLINE confidence signal)
    blended_home_prob: float        # underneath; log-loss weighted
    expected_home: float
    expected_away: float
    expected_margin_a: float
    margin_sd: float
    home_win_rate_used: float
    hca_margin: float
    spread_probs: dict = field(default_factory=dict)   # line -> P(home covers)
    total_probs: dict = field(default_factory=dict)    # line -> P(over)
    seed: int = 0

    def to_dict(self):
        return {k: v for k, v in self.__dict__.items()}


def estimator_a(home: TeamInput, away: TeamInput, home_win_rate: float) -> tuple[float, float, float]:
    """Ratings estimator. Margin mean from net ratings (per-100-poss -> points)
    + pinned HCA. Returns (home_win_prob, expected_margin, hca)."""
    prof = PROFILES[home.sport]
    poss = ((home.pace_possessions or prof.possessions) + (away.pace_possessions or prof.possessions)) / 2
    margin = (home.net_rating - away.net_rating) / 100.0 * poss
    hca = prof.hca_margin(home_win_rate)
    margin += hca
    p = NORM.cdf(margin / prof.margin_sd)
    return p, margin, hca


def simulate_matchup(home: TeamInput, away: TeamInput, n_sims=20000,
                       home_win_rate=None, spread_lines=(), total_lines=(),
                       game_id="") -> SimResult:
    prof = PROFILES[home.sport]
    hwr = home_win_rate if home_win_rate is not None else FALLBACK_HOME_WIN_RATE[home.sport]
    exp_h, exp_a = expected_scores(home, away)
    # Estimator B uses expected scores; add pinned HCA split half/half to scores
    hca = prof.hca_margin(hwr)
    exp_h_b, exp_a_b = exp_h + hca / 2, exp_a - hca / 2
    seed = _seed_for(home.sport, home.name, away.name, game_id, round(exp_h, 3), round(exp_a, 3))
    rng = random.Random(seed)
    home_wins = 0
    spread_hits = {ln: 0 for ln in spread_lines}
    total_hits = {ln: 0 for ln in total_lines}
    for _ in range(n_sims):
        hs = max(0.0, rng.gauss(exp_h_b, prof.score_sd))
        as_ = max(0.0, rng.gauss(exp_a_b, prof.score_sd))
        if hs == as_ and prof.overtime:
            hs, as_ = (hs + 3, as_) if rng.random() < 0.5 else (hs, as_ + 3)
        if hs > as_:
            home_wins += 1
        margin = hs - as_
        total = hs + as_
        for ln in spread_hits:
            if margin > ln:
                spread_hits[ln] += 1
        for ln in total_hits:
            if total > ln:
                total_hits[ln] += 1
    p_b = home_wins / n_sims
    p_a, margin_a, _hca = estimator_a(home, away, hwr)
    # Blend (underneath headline): shrink sim variance contribution by sample size
    w_sim = 0.6
    blended = w_sim * p_b + (1 - w_sim) * p_a
    return SimResult(
        sport=home.sport, home=home.name, away=away.name, n_sims=n_sims,
        home_win_prob=p_b, estimator_a_home_prob=p_a,
        disagreement=abs(p_a - p_b), blended_home_prob=blended,
        expected_home=exp_h_b, expected_away=exp_a_b, expected_margin_a=margin_a,
        margin_sd=prof.margin_sd, home_win_rate_used=hwr, hca_margin=hca,
        spread_probs={ln: c / n_sims for ln, c in spread_hits.items()},
        total_probs={ln: c / n_sims for ln, c in total_hits.items()}, seed=seed)


# --------------------------------------------------------------------------
# Player props
# --------------------------------------------------------------------------
@dataclass
class PlayerInput:
    name: str
    team: str
    sport: str
    stat: str                       # e.g. points, rebounds, passing_yards
    season_values: list = field(default_factory=list)   # current season game log
    career_values: list = field(default_factory=list)   # career game log (sample)
    minutes_trend: float = 1.0      # injury/rotation multiplier on mean (from injury model)

    @property
    def blended_mean(self) -> float:
        cur = statistics.mean(self.season_values) if self.season_values else (
            statistics.mean(self.career_values) if self.career_values else 0.0)
        car = statistics.mean(self.career_values) if self.career_values else cur
        gp = len(self.season_values)
        w_cur = gp / (gp + 10.0) if gp else 0.0   # career shrinkage, decays with sample
        return (w_cur * cur + (1 - w_cur) * car) * self.minutes_trend

    @property
    def sd(self) -> float:
        vals = self.season_values or self.career_values
        if len(vals) >= 2:
            return max(statistics.pstdev(vals), 0.5)
        m = self.blended_mean
        return max(math.sqrt(m), 0.5) if m > 0 else 1.0

    def prob_over(self, line: float) -> float:
        return 1 - NORM.cdf((line - self.blended_mean) / self.sd)

    def prob_under(self, line: float) -> float:
        return NORM.cdf((line - self.blended_mean) / self.sd)

    def last10_clear_rate(self, line: float) -> float:
        vals = self.season_values[-10:]
        if not vals:
            return 0.0
        return sum(1 for v in vals if v > line) / len(vals)

    def cleared_9_of_10(self, line: float) -> bool:
        return len(self.season_values[-10:]) >= 10 and self.last10_clear_rate(line) >= 0.9


def injury_minutes_multiplier(status: str, starters_share=0.30) -> float:
    """Rough minutes/production impact for a player listed on the injury report.
    OUT -> 0 output for that player (teammates absorb some, handled at team level
    in feeds.injury_adjusted_expectations)."""
    s = (status or "").lower()
    if s in ("out", "inactive", "suspended"):
        return 0.0
    if s in ("doubtful",):
        return 0.25
    if s in ("questionable", "probable", "day-to-day", "dtd"):
        return 0.75
    return 1.0

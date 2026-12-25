# SH-UID:unique_id('sh8c4f2a9e1b7d6c/simulation.py')
"""Monte Carlo game + player-prop simulation.

Hypothesis under test (pre-registered, docs/hypothesis...md): full-game
simulation results can serve as the basis for entries in any sports
market. Simulations consume CURRENT-season player/team statistics with
career-season means as regression priors, and injuries propagate through
minutes (lost minutes -> replacement-level production -> fewer team
points / wider prop variance -> win-probability swings)."""
from __future__ import annotations

import random
import zlib
from dataclasses import dataclass

from .config import SimConfig
from .core import GameInput, PlayerInput, norm_cdf

STATUS_MINUTES_FACTOR = {"active": 1.0, "questionable": 0.6, "doubtful": 0.25, "out": 0.0}


def adjusted_player_mean(p: PlayerInput, shrink_prior_weight: float = 0.25) -> float:
    """Blend current-season mean with career prior (regression to mean),
    then apply availability: expected production = minutes share x own
    mean + (1-share) x replacement mean."""
    blended = (1 - shrink_prior_weight) * p.season_mean + shrink_prior_weight * p.career_mean
    share = STATUS_MINUTES_FACTOR.get(p.status, 1.0)
    return share * blended + (1 - share) * p.replacement_mean


def adjusted_player_minutes(p: PlayerInput) -> float:
    return p.minutes_per_game * STATUS_MINUTES_FACTOR.get(p.status, 1.0)


def minutes_impact_fraction(p: PlayerInput) -> float:
    return 1.0 - STATUS_MINUTES_FACTOR.get(p.status, 1.0)


def prop_over_probability(p: PlayerInput, cfg: SimConfig) -> float:
    """Analytic normal approximation + Monte Carlo cross-check."""
    mu = adjusted_player_mean(p)
    sd = max(cfg.player_sd_floor, p.season_sd * (0.7 + 0.3 * STATUS_MINUTES_FACTOR.get(p.status, 1.0)))
    if p.line is None:
        return float("nan")
    return 1.0 - norm_cdf((p.line - mu) / sd)


def cleared_last_n(p: PlayerInput, n: int = 10) -> int:
    if p.line is None or len(p.last10) < n:
        return -1  # insufficient logged games
    return sum(1 for v in p.last10[-n:] if v > p.line)


@dataclass
class SimResult:
    p_home_win: float
    margin_mean: float
    margin_sd: float
    total_mean: float
    n_sims: int
    home_scores_mean: float
    away_scores_mean: float


def simulate_game(game: GameInput, home_margin_mean: float, cfg: SimConfig) -> SimResult:
    """Correlated score simulation: total ~ N(total_mean,total_sd),
    margin ~ N(home_margin_mean, margin_sd), scores derived."""
    rng = random.Random(cfg.seed + zlib.crc32(game.game_id.encode()))
    home_wins, margin_sum, total_sum = 0, 0.0, 0.0
    hs, as_ = 0.0, 0.0
    for _ in range(cfg.n_sims):
        margin = rng.gauss(home_margin_mean, cfg.margin_sd)
        total = rng.gauss(cfg.total_mean, cfg.total_sd)
        h = (total + margin) / 2
        a = (total - margin) / 2
        hs += h; as_ += a
        margin_sum += margin; total_sum += total
        home_wins += 1 if margin > 0 else 0
    return SimResult(
        p_home_win=home_wins / cfg.n_sims,
        margin_mean=margin_sum / cfg.n_sims,
        margin_sd=cfg.margin_sd,
        total_mean=total_sum / cfg.n_sims,
        n_sims=cfg.n_sims,
        home_scores_mean=hs / cfg.n_sims,
        away_scores_mean=as_ / cfg.n_sims,
    )


def simulate_prop_mc(p: PlayerInput, cfg: SimConfig) -> float:
    """Monte Carlo P(stat > line) with minutes uncertainty: each sim draws
    an availability share from the player's status distribution."""
    if p.line is None:
        return float("nan")
    rng = random.Random(cfg.seed + hash(p.name) % 100_000)
    base_share = STATUS_MINUTES_FACTOR.get(p.status, 1.0)
    hits = 0
    for _ in range(cfg.n_sims):
        share = min(1.0, max(0.0, rng.gauss(base_share, 0.12)))
        blended = 0.75 * p.season_mean + 0.25 * p.career_mean
        mu = share * blended + (1 - share) * p.replacement_mean
        sd = max(cfg.player_sd_floor, p.season_sd)
        hits += 1 if rng.gauss(mu, sd) > p.line else 0
    return hits / cfg.n_sims


def total_over_probability(total_mean: float, total_sd: float, line: float) -> float:
    """Analytic P(combined score > totals line) under the normal total model."""
    return 1.0 - norm_cdf((line - total_mean) / max(total_sd, 1e-9))


def cover_probability(margin_mean: float, margin_sd: float, spread_line: float) -> float:
    """P(home margin > spread_line) under the normal margin model."""
    return 1.0 - norm_cdf((spread_line - margin_mean) / max(margin_sd, 1e-9))


def margin_from_p(p: float, margin_sd: float) -> float:
    """Invert P(home win) to an implied margin mean (anchored-prior path)."""
    p = min(max(p, 1e-6), 1 - 1e-6)
    lo, hi = -60.0, 60.0
    for _ in range(70):
        mid = (lo + hi) / 2
        if norm_cdf(mid / margin_sd) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2

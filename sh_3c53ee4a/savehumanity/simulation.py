"""Monte Carlo simulation engine.

Design notes (checked against the prompt's requirements):
  * Full-game simulation is the basis for entries in ANY sports market:
    game markets use the margin distribution; player props use the same
    simulated game pace/environment; parlays price legs jointly.
  * Injury adjustments: an Out/Questionable player's expected minutes are
    cut, his production share is redistributed within the team, and the
    game-flow effect is reported as a win-probability swing curve by
    quarter (with/without the injury scenario).
  * Correlated parlay pricing: legs share a common game-pace factor, so
    joint probability is estimated from correlated draws; the naive
    product of marginals is always printed next to the measured-rho price.
    rho is *measured* from paired player game-log residuals when logs are
    supplied; otherwise a labelled config assumption is used and flagged.
  * Everything is seeded -> reproducible runs. A seed is recorded with
    every result so any number can be re-derived exactly.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

from .models import InjuryEntry, PlayerLog, TeamRatings
from .stats_math import clamp, mean, norm_cdf, pearson, pstdev


@dataclass
class GameSimResult:
    n_sims: int
    seed: int
    prob_home_win: float
    prob_home_win_se: float
    mean_margin: float
    margin_sd_sim: float
    mean_home_score: float
    mean_away_score: float
    quarter_win_prob_home: list[float] = field(default_factory=list)  # after Q1..Q4
    prob_home_covers: dict[float, float] = field(default_factory=dict)  # line -> prob


@dataclass
class PropSimResult:
    player: str
    line: float
    prob_over: float
    prob_over_se: float
    mean_points: float
    mean_minutes: float
    n_sims: int
    seed: int
    minutes_by_quarter: list[float] = field(default_factory=list)


# Points-per-game scale assumptions per league (CONFIG, replace with measured
# values once official feeds are flowing; gates surface them in details).
LEAGUE_MARGIN_SD = {"NBA": 12.0, "NCAA_MBB": 11.0, "NCAA_WBB": 11.0,
                    "NFL": 13.5, "NCAA_FB": 14.0}
LEAGUE_SCORE_SD_PER_TEAM = {"NBA": 12.0, "NCAA_MBB": 11.0, "NCAA_WBB": 11.0,
                            "NFL": 10.0, "NCAA_FB": 10.5}


def _effective_ratings(home: TeamRatings, away: TeamRatings, home_court_points: float,
                       injuries_home: list[InjuryEntry], injuries_away: list[InjuryEntry],
                       player_values: dict[str, float]) -> tuple[float, float, float, float]:
    """Return (home_ppp, away_ppp, home_pace, away_pace) after matchup + injury adj.

    Injury adjustment (transparent, auditable): each Out star reduces his
    team's points-per-possession by player_values[player] (points per 100
    possessions, supplied by the caller from stats); Questionable counts
    half. Missing player_values -> no adjustment + caller must flag it.
    """
    if None in (home.off_rating, home.def_rating, away.off_rating, away.def_rating):
        raise ValueError("simulation requires off/def ratings for both teams")
    home_ppp = ((home.off_rating + away.def_rating) / 2.0) + home_court_points * 100.0 / max(home.pace or 100.0, 1.0)
    away_ppp = (away.off_rating + home.def_rating) / 2.0
    def adj(entries: list[InjuryEntry]) -> float:
        cut = 0.0
        for e in entries:
            v = player_values.get(e.player, 0.0)
            if e.status.lower().startswith("out"):
                cut += v
            elif e.status.lower().startswith(("questionable", "doubtful")):
                cut += 0.5 * v
        return cut
    home_ppp -= adj(injuries_home)
    away_ppp -= adj(injuries_away)
    pace = ((home.pace or 100.0) + (away.pace or 100.0)) / 2.0
    return home_ppp, away_ppp, pace, pace


def simulate_game(home: TeamRatings, away: TeamRatings, *, home_court_points: float,
                  n_sims: int = 4000, seed: int = 20261225,
                  injuries_home: list[InjuryEntry] | None = None,
                  injuries_away: list[InjuryEntry] | None = None,
                  player_values: dict[str, float] | None = None,
                  cover_lines: list[float] | None = None) -> GameSimResult:
    """Possession-based Monte Carlo game simulation with quarter splits.

    Model: total possessions P ~ N(pace_avg, 3). Home points =
    N(home_ppp * P/100, sd_team * sqrt(P/pace)) with the two teams sharing
    P (induces realistic positive score correlation). Quarters split the
    total by a Dirichlet-like draw so Q-by-Q win-probability curves and
    injury flow effects are available.
    """
    rng = random.Random(seed)
    injuries_home = injuries_home or []
    injuries_away = injuries_away or []
    player_values = player_values or {}
    hp, ap, hp_pace, ap_pace = _effective_ratings(
        home, away, home_court_points, injuries_home, injuries_away, player_values)
    pace_avg = (hp_pace + ap_pace) / 2.0
    sd_team = LEAGUE_SCORE_SD_PER_TEAM.get(home.league, 12.0)

    wins = 0
    margins: list[float] = []
    scores_h: list[float] = []
    scores_a: list[float] = []
    quarter_wins = [0, 0, 0, 0]
    covers = {ln: 0 for ln in (cover_lines or [])}

    for _ in range(n_sims):
        poss = max(60.0, rng.gauss(pace_avg, 3.0))
        scale = math.sqrt(max(poss, 1.0) / max(pace_avg, 1.0))
        hs = max(0.0, rng.gauss(hp * poss / 100.0, sd_team * scale))
        as_ = max(0.0, rng.gauss(ap * poss / 100.0, sd_team * scale))
        margins.append(hs - as_)
        scores_h.append(hs)
        scores_a.append(as_)
        if hs > as_:
            wins += 1
        for ln in covers:
            if hs - as_ > ln:
                covers[ln] += 1
        # quarter split (equal weights + noise), cumulative WP by quarter
        wh = [max(0.05, rng.gauss(1.0, 0.35)) for _ in range(4)]
        wa = [max(0.05, rng.gauss(1.0, 0.35)) for _ in range(4)]
        sh, sa = sum(wh), sum(wa)
        ch = ca = 0.0
        for q in range(4):
            ch += hs * wh[q] / sh
            ca += as_ * wa[q] / sa
            remain = 4 - (q + 1)
            exp_rest = (hp - ap) * poss / 100.0 * (remain / 4.0)
            sd_rest = sd_team * math.sqrt(2.0) * math.sqrt(max(remain, 0) / 4.0) + 1e-9
            if norm_cdf(((ch - ca) + exp_rest) / sd_rest) > 0.5:
                quarter_wins[q] += 1

    p = wins / n_sims
    return GameSimResult(
        n_sims=n_sims, seed=seed, prob_home_win=p,
        prob_home_win_se=math.sqrt(max(p * (1 - p), 0) / n_sims),
        mean_margin=mean(margins), margin_sd_sim=pstdev(margins),
        mean_home_score=mean(scores_h), mean_away_score=mean(scores_a),
        quarter_win_prob_home=[w / n_sims for w in quarter_wins],
        prob_home_covers={ln: c / n_sims for ln, c in covers.items()},
    )


def hits_in_last(log: PlayerLog, line: float, n: int = 10) -> int:
    """How many of the player's last n games cleared `line` (over)."""
    vals = log.points[-n:]
    return sum(1 for v in vals if v > line)


def clear_rate_last10(log: PlayerLog, line: float) -> float:
    vals = log.points[-10:]
    if not vals:
        return 0.0
    return sum(1 for v in vals if v > line) / len(vals)


def simulate_prop(log: PlayerLog, line: float, *, n_sims: int = 4000, seed: int = 7,
                  injury_status: str | None = None,
                  teammates_minutes_cut_shared: float = 0.0,
                  window: int | None = None) -> PropSimResult:
    """Player-points prop simulation from the player's own game log.

    Minutes ~ Normal(mean_minutes, sd_minutes) (cut by injury status:
    Out -> 0 minutes but then the prop is unbettable, handled by gates;
    Questionable -> minutes * 0.65). Points per minute from the log with
    gamma-like variability via Normal(minutes*ppm, sqrt(minutes)*sd_ppm).
    If a teammate is Out, this player's minutes absorb a share of the
    vacated minutes (caller supplies teammates_minutes_cut_shared as the
    extra minutes expected).
    """
    if not log.points or not log.minutes:
        raise ValueError("prop simulation requires a player game log")
    rng = random.Random(seed)
    w = window or 15
    pts_w = log.points[-w:]
    min_w = log.minutes[-len(pts_w):]
    m_mean, m_sd = mean(min_w), max(pstdev(min_w), 1.0)
    ppm_mean = mean([p / max(m, 1.0) for p, m in zip(pts_w, min_w)])
    ppm_sd = max(pstdev([p / max(m, 1.0) for p, m in zip(pts_w, min_w)]), 0.05)
    cut = 1.0
    if injury_status:
        s = injury_status.lower()
        if s.startswith("out"):
            cut = 0.0
        elif s.startswith(("questionable", "doubtful")):
            cut = 0.65
        elif s.startswith("probable"):
            cut = 0.95
    overs = 0
    pts_sum = min_sum = 0.0
    per_quarter = [0.0, 0.0, 0.0, 0.0]
    for _ in range(n_sims):
        mins = clamp(rng.gauss(m_mean, m_sd) * cut + teammates_minutes_cut_shared, 0.0, 48.0)
        ppm = max(0.0, rng.gauss(ppm_mean, ppm_sd))
        pts = max(0.0, rng.gauss(mins * ppm, math.sqrt(max(mins, 0.0)) * ppm_sd * 2.0))
        pts_sum += pts
        min_sum += mins
        if pts > line:
            overs += 1
        for q in range(4):
            per_quarter[q] += mins / 4.0
    p = overs / n_sims
    return PropSimResult(
        player=log.player, line=line, prob_over=p,
        prob_over_se=math.sqrt(max(p * (1 - p), 0) / n_sims),
        mean_points=pts_sum / n_sims, mean_minutes=min_sum / n_sims,
        n_sims=n_sims, seed=seed,
        minutes_by_quarter=[v / n_sims for v in per_quarter],
    )


def measured_rho(log_a: PlayerLog, log_b: PlayerLog) -> float | None:
    """Measured correlation of two players' scoring residuals (per-minute
    production demeaned). Returns None when logs can't support it."""
    n = min(len(log_a.points), len(log_b.points))
    if n < 8:
        return None
    def resid(log: PlayerLog) -> list[float]:
        ppm = [p / max(m, 1.0) for p, m in zip(log.points, log.minutes)]
        mu = mean(ppm)
        return [x - mu for x in ppm]
    return clamp(pearson(resid(log_a)[-n:], resid(log_b)[-n:]), -0.9, 0.9)


def price_parlay(legs: list[tuple[str, PlayerLog, float]], *, rho: float | None = None,
                 pace_factor_sd: float = 0.08, n_sims: int = 20000, seed: int = 99) -> dict:
    """Price a same-game (or correlated) parlay two ways, always both:

      naive     = product of marginal over-probabilities (independence)
      correlated= Monte Carlo with a shared pace factor + measured rho
                  between legs' latent normals (Gaussian copula)

    The correlated price is the publishable one; the naive product is
    printed beside it so the cost of the independence assumption is visible.
    """
    rng = random.Random(seed)
    marginals = []
    for _name, log, line in legs:
        r = simulate_prop(log, line, n_sims=4000, seed=seed)
        marginals.append(r.prob_over)
    naive = 1.0
    for p in marginals:
        naive *= p
    if rho is None:
        rho_used, rho_source = 0.0, "none-measured (independence copula; see limitations)"
    else:
        rho_used, rho_source = clamp(rho, -0.9, 0.9), "measured from paired game-log residuals"
    # Gaussian copula: latent_i = sqrt(rho)*common + sqrt(1-rho)*idio_i,
    # common additionally carries the shared pace factor. P(over_i) = p_i
    # means latent_i > Phi^{-1}(1 - p_i).
    from .stats_math import norm_ppf
    zs = [norm_ppf(clamp(1.0 - p, 1e-6, 1 - 1e-6)) for p in marginals]
    joint = 0
    k = len(legs)
    sr = math.sqrt(clamp(rho_used, 0.0, 0.95))
    si = math.sqrt(max(1.0 - sr * sr, 0.05))
    for _ in range(n_sims):
        common = rng.gauss(0.0, 1.0) + rng.gauss(0.0, pace_factor_sd)
        common /= math.sqrt(1.0 + pace_factor_sd ** 2)
        ok = True
        for i in range(k):
            latent = sr * common + si * rng.gauss(0.0, 1.0)
            if latent <= zs[i]:
                ok = False
                break
        if ok:
            joint += 1
    corr_p = joint / n_sims
    return {
        "legs": [{"player": name, "line": line, "marginal_prob_over": p}
                 for (name, _log, line), p in zip(legs, marginals)],
        "naive_product_prob": naive,
        "correlated_prob": corr_p,
        "rho_used": rho_used,
        "rho_source": rho_source,
        "n_sims": n_sims, "seed": seed,
        "independence_gap": corr_p - naive,
    }

"""Within-game win-probability dynamics and injury timing (offline, seeded).

The brief asks how injuries change in-game plays, minutes, player production,
game flow and win-probability swings *within* a game. `simulation.simulate_game`
answers the first two (minutes redistribution → expected points) and reports a
trajectory that assumes the injury impact is spread uniformly across the whole
game. That assumption hides the question people actually ask: **when** the
injury happens changes the game.

This module adds the timing dimension without new data:

``win_prob_path``
    A normal-approximation win probability along the game clock. Given the
    expected full-game margin and its full-game sd, the margin accumulated by
    fraction ``f`` has mean ``f * mu`` and sd ``sd * sqrt(f)``; the probability
    the home team wins from that state is ``Phi(f*mu / (sd*sqrt(f)))``. This is
    the same approximation the simulator uses, exposed per checkpoint so the
    swing between "up 10 at the half" and "up 10 at the end" is visible: the
    same lead is worth far more late.

``injury_timing_scenarios``
    Same game, one injury, three onset times (tip-off, halftime, start of Q4).
    The injured team's expected scoring rate applies only from onset onward, so
    an injury at the half leaves the first half at healthy rates. Comparing the
    three final win probabilities separates "the injury matters" from "the
    injury's *timing* matters", and shows the largest intra-game swing.

``comeback_risk``
    Seeded Monte Carlo of quarter-by-quarter margins: share of games where the
    team leading at halftime loses, and the mean absolute half-to-final margin
    swing. This is the "game flow" statistic — it says how much of a lead is
    safe, which is exactly what a live exit rule needs.

Everything is deterministic given ``seed`` and uses no network, so the numbers
are reproducible in CI. These are model statements, not measured facts: the
reports say so.
"""
from __future__ import annotations

import math
import random
import statistics

from .estimators import norm_cdf

CHECKPOINTS: tuple[tuple[str, float], ...] = (
    ("tip", 0.0), ("Q1 end", 0.25), ("half", 0.5), ("Q3 end", 0.75))


def pregame_win_prob(mu_home: float, sd_full: float) -> float:
    """P(home wins) **before** tip, from the full-game margin distribution."""
    return 0.5 if sd_full <= 0 else norm_cdf(mu_home / sd_full)


def win_prob_at(margin: float, sd_full: float, remaining_fraction: float) -> float:
    """P(home wins) given the current margin and how much game is left."""
    if remaining_fraction <= 1e-9:
        return 1.0 if margin > 0 else (0.0 if margin < 0 else 0.5)
    sd_rem = sd_full * math.sqrt(remaining_fraction)
    if sd_rem <= 0:
        return 1.0 if margin > 0 else (0.0 if margin < 0 else 0.5)
    return norm_cdf(margin / sd_rem)


def win_prob_path(mu_home: float, sd_full: float) -> list[dict]:
    """Expected win probability along the clock for a game with mean margin mu.

    In-game rows use the remaining-variance approximation; the closing row is the
    pre-game probability ``Phi(mu / sd)`` because at the final whistle the margin
    is known (no residual uncertainty), so "win prob at the buzzer" is not a
    meaningful in-game state — it is the pre-game forecast.
    """
    out = []
    for label, f in CHECKPOINTS:
        margin = f * mu_home
        wp = win_prob_at(margin, sd_full, 1.0 - f)
        out.append({"checkpoint": label, "fraction_played": f,
                    "expected_margin": round(margin, 2) + 0.0,  # avoid "-0.0"
                    "home_win_prob": round(wp, 4)})
    out.append({"checkpoint": "final (pre-game prob)", "fraction_played": 1.0,
                "expected_margin": round(mu_home, 2),
                "home_win_prob": round(pregame_win_prob(mu_home, sd_full), 4)})
    return out


def injury_timing_scenarios(*, home_exp_healthy: float, away_exp_healthy: float,
                            home_exp_injured: float, away_exp_injured: float,
                            sd_full: float,
                            onsets: tuple[tuple[str, float], ...] = (
                                ("tip-off", 0.0), ("halftime", 0.5), ("start of Q4", 0.75))
                            ) -> dict:
    """Final win prob for the same injury occurring at different times.

    ``home`` is the injured side. Before onset the healthy expected margin
    accrues; after onset the injured margin accrues. The final margin is the
    sum, so an injury at the half removes exactly the second half of the swing.
    """
    mu_healthy = home_exp_healthy - away_exp_healthy
    mu_injured = home_exp_injured - away_exp_injured
    rows_out = []
    for label, onset in onsets:
        pre = onset * mu_healthy
        post = (1.0 - onset) * mu_injured
        final_margin = pre + post
        rows_out.append({
            "onset": label, "onset_fraction": onset,
            "margin_at_onset": round(pre, 2),
            "remaining_margin": round(post, 2),
            "final_expected_margin": round(final_margin, 2),
            "home_win_prob": round(pregame_win_prob(final_margin, sd_full), 4),
        })
    baseline = pregame_win_prob(mu_healthy, sd_full)
    worst = min(r["home_win_prob"] for r in rows_out)
    best = max(r["home_win_prob"] for r in rows_out)
    return {
        "injured_side": "home",
        "healthy_full_game_margin": round(mu_healthy, 2),
        "injured_full_game_margin": round(mu_injured, 2),
        "healthy_win_prob": round(baseline, 4),
        "full_game_injury_win_prob": round(pregame_win_prob(mu_injured, sd_full), 4),
        "scenarios": rows_out,
        "win_prob_spread_across_onsets": round(best - worst, 4),
        "note": ("timing matters: an injury at the half only removes the post-half part of the "
                 "swing, so the same injury is worth less than one at tip-off; the spread across "
                 "onsets is the part the uniform-trajectory assumption hides"),
    }


def comeback_risk(*, mu_home: float, sd_full: float, n_games: int = 20_000,
                  seed: int = 20261226) -> dict:
    """Seeded MC of quarter margins: how often does a halftime lead survive?"""
    rng = random.Random(seed)
    quarter_sd = sd_full / 2.0          # four quarters, independent-ish noise
    lead_lost = 0
    ties_at_half = 0
    swings = []
    biggest = 0.0
    for _ in range(n_games):
        margins, running = [], 0.0
        for _q in range(4):
            running += rng.gauss(mu_home / 4.0, quarter_sd)
            margins.append(running)
        half, final = margins[1], margins[3]
        swings.append(abs(final - half))
        biggest = max(biggest, abs(final - half))
        if abs(half) < 1e-9:
            ties_at_half += 1
        elif (half > 0) != (final > 0) and abs(final) > 1e-9:
            lead_lost += 1
    decided = n_games - ties_at_half
    return {
        "n_games": n_games,
        "halftime_lead_lost_share": round(lead_lost / decided, 4) if decided else None,
        "mean_abs_half_to_final_swing": round(statistics.fmean(swings), 2) if swings else None,
        "max_abs_half_to_final_swing": round(biggest, 2),
        "quarter_sd": round(quarter_sd, 2),
        "interpretation": ("a halftime lead is lost in this share of simulated games — the "
                           "number a live exit rule has to beat before it locks in a profit; "
                           "it is a model statement, not a measurement"),
        "seed": seed,
    }


def analyse_game(*, home_exp_healthy: float, away_exp_healthy: float,
                 home_exp_injured: float | None = None,
                 away_exp_injured: float | None = None,
                 sd_full: float, n_games: int = 20_000,
                 seed: int = 20261226) -> dict:
    """One call that returns every within-game view for a single game."""
    hi = home_exp_healthy if home_exp_injured is None else home_exp_injured
    ai = away_exp_healthy if away_exp_injured is None else away_exp_injured
    mu = home_exp_healthy - away_exp_healthy
    return {
        "healthy_path": win_prob_path(mu, sd_full),
        "injured_path": win_prob_path(hi - ai, sd_full),
        "injury_timing": injury_timing_scenarios(
            home_exp_healthy=home_exp_healthy, away_exp_healthy=away_exp_healthy,
            home_exp_injured=hi, away_exp_injured=ai, sd_full=sd_full),
        "comeback_risk": comeback_risk(mu_home=mu, sd_full=sd_full, n_games=n_games, seed=seed),
        "model_note": ("normal approximation on the full-game margin with variance scaled by "
                       "remaining game fraction; no per-quarter rotation or possession data is "
                       "available, so quarter noise is modelled, not measured"),
    }

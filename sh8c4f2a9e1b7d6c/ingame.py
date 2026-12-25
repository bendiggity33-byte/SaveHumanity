# SH-UID:unique_id('sh8c4f2a9e1b7d6c/ingame.py')
"""In-game injury impact: how a mid-game player exit swings win
probability quarter by quarter (game-flow analysis).

Model: remaining margin ~ Normal(expected_remaining_margin, sd_remaining)
where sd_remaining scales with sqrt(fraction of game left). A key player
exiting removes their per-quarter production edge (own production −
replacement production) from every remaining quarter, compounding the
swing. Output: win-probability path with/without the exit, and the
implied fair-price swing in cents — the object a live price tracker
should see jump when the exit is announced."""
from __future__ import annotations

import math
import random
import zlib
from dataclasses import dataclass

from .config import SimConfig
from .core import PlayerInput, norm_cdf
from .simulation import adjusted_player_mean


def _sd_remaining(cfg: SimConfig, fraction_left: float) -> float:
    return cfg.margin_sd * math.sqrt(max(fraction_left, 0.0))


@dataclass
class InGameSwing:
    exit_quarter: int                 # 1..4 (exit occurs at END of this quarter)
    player: str
    team_margin_at_exit: float        # score margin for player's team at exit
    p_win_team_before_exit: float     # immediate pre-exit (priced with player available)
    p_win_team_after_exit: float      # immediately post-exit (replacement level rest of game)
    swing_probability_points: float   # after − before (negative for the exiting team)
    swing_cents_at_fair: float        # swing × 100¢ at fair price
    path_after_exit: list[dict]       # per remaining quarter checkpoints


def _expected_remaining_margin(cfg: SimConfig, total_margin_mean: float,
                               fraction_played: float, player_edge_removed_per_game: float,
                               exit_fraction: float) -> float:
    """Expected final margin contribution from the unplayed portion.
    Before exit the star produces at full edge; after exit only the
    replacement-level share remains."""
    played = total_margin_mean * fraction_played
    remaining = total_margin_mean * (1 - fraction_played)
    if exit_fraction is not None and fraction_played >= exit_fraction:
        # star gone for all remaining play: subtract removed edge share
        remaining -= player_edge_removed_per_game * (1 - fraction_played)
    return played + remaining


def simulate_player_exit(player: PlayerInput, side_is_home: bool,
                         pregame_margin_mean_home: float,
                         margin_at_exit_home: float, exit_quarter: int,
                         cfg: SimConfig, n_sims: int = 20_000) -> InGameSwing:
    """Simulate: game already at `margin_at_exit_home` (home perspective)
    at end of `exit_quarter`; `player` (on home or away side) exits and is
    replaced at replacement level for the rest. Returns the win-probability
    swing for the player's team."""
    quarters_left_after = 4 - exit_quarter
    fraction_played = exit_quarter / 4.0
    # player's per-game edge over replacement (at active status)
    p_active = PlayerInput(**{**player.__dict__, "status": "active"})
    edge_per_game = adjusted_player_mean(p_active) - adjusted_player_mean(
        PlayerInput(**{**player.__dict__, "status": "out"}))
    # points are roughly margin-neutral scaled: a star's scoring edge maps
    # to margin at ~0.55 (opponent possessions also change) — documented constant.
    margin_value = edge_per_game * 0.55
    sign = 1.0 if side_is_home else -1.0  # home-perspective margin delta

    def p_home_win(with_exit: bool, frac_played: float) -> float:
        # expected final home margin = current margin + expected remaining delta
        adj = -sign * margin_value * (1 - frac_played) if with_exit else 0.0
        # expected remaining home margin from now to the final horn
        exp_remaining = pregame_margin_mean_home * (1 - frac_played) + adj
        sd = _sd_remaining(cfg, 1 - frac_played)
        return norm_cdf((margin_at_exit_home + exp_remaining) / sd) if sd > 0 else (1.0 if margin_at_exit_home > 0 else 0.0)

    p_before = p_home_win(False, fraction_played)
    p_after = p_home_win(True, fraction_played)
    team_before = p_before if side_is_home else 1 - p_before
    team_after = p_after if side_is_home else 1 - p_after

    # Monte Carlo path checkpoints (remaining quarters only)
    rng = random.Random(cfg.seed + zlib.crc32(player.name.encode()) + exit_quarter)
    path = []
    for q in range(exit_quarter + 1, 5):
        frac = q / 4.0
        wins = 0
        for _ in range(n_sims):
            # remaining margin from exit point: starless edge for elapsed-after-exit portion
            after_frac = frac - fraction_played
            mu = (pregame_margin_mean_home * after_frac
                  - sign * margin_value * after_frac)
            sd = cfg.margin_sd * math.sqrt(after_frac) if after_frac > 0 else 0.0
            final_margin = margin_at_exit_home + (rng.gauss(mu, sd) if sd > 0 else 0.0)
            # add expected margin-outcome variance beyond current checkpoint approx via sd already
            wins += 1 if final_margin > 0 else 0
        p_home_q = wins / n_sims
        path.append({
            "through_quarter": q,
            "p_home_leading_at_checkpoint_mc": round(p_home_q, 4),
            "p_player_team_leading_at_checkpoint_mc": round(p_home_q if side_is_home else 1 - p_home_q, 4),
        })
    swing = team_after - team_before
    return InGameSwing(
        exit_quarter=exit_quarter, player=player.name,
        team_margin_at_exit=margin_at_exit_home * sign,
        p_win_team_before_exit=round(team_before, 4),
        p_win_team_after_exit=round(team_after, 4),
        swing_probability_points=round(swing, 4),
        swing_cents_at_fair=round(swing * 100, 2),
        path_after_exit=path,
    )

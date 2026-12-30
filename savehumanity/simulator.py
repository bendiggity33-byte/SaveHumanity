"""Player-prop simulation + injury impact on game flow.

Injury model (explicit, auditable):
  * A player ruled OUT (or doubtful->out probability) loses their minutes.
  * Those minutes are redistributed to teammates by documented weights.
  * Team efficiency changes by (replacement_rate - starter_rate) applied to
    the share of possessions the injured player used.
  * We then re-simulate the full game and report the win-probability swing
    and per-player production swings (points/minutes) vs the healthy baseline.

Prop model: player counting stats are simulated as Poisson-gamma mixtures
(rate uncertainty) around (minutes x per-minute rate), seeded for
reproducibility. Lines are priced as P(stat > line) etc.
"""
from __future__ import annotations

import random
from dataclasses import dataclass


def _poisson(rng: random.Random, lam: float) -> int:
    if lam <= 0:
        return 0
    if lam > 30:  # normal approximation for large rates
        return max(0, int(round(rng.gauss(lam, lam ** 0.5))))
    L = pow(2.718281828459045, -lam)
    k, p = 0, 1.0
    while True:
        p *= rng.random()
        if p <= L:
            return k
        k += 1


@dataclass(frozen=True)
class PlayerSeasonLine:
    name: str
    team: str
    position: str = ""
    minutes_per_game: float = 0.0
    pts_per_game: float = 0.0
    reb_per_game: float = 0.0
    ast_per_game: float = 0.0
    usage_share: float = 0.0       # share of team possessions used when on floor
    efficiency_delta: float = 0.0  # pts per possession vs team replacement level


@dataclass
class InjuryAdjustment:
    injured: PlayerSeasonLine
    status: str                    # OUT / DOUBTFUL / QUESTIONABLE / PROBABLE
    out_probability: float         # 0..1 (DOUBTFUL~0.9, QUESTIONABLE~0.5 ...)
    redistribution_minutes: float  # minutes freed if played at out_probability


def redistributed_minutes(roster: list[PlayerSeasonLine],
                          injured: PlayerSeasonLine,
                          out_probability: float) -> dict[str, float]:
    """Minutes gained by each healthy teammate (estimates unchanged rates)."""
    freed = injured.minutes_per_game * out_probability
    bench = [p for p in roster if p.name != injured.name]
    weights = {p.name: max(p.minutes_per_game, 1.0) for p in bench}
    total_w = sum(weights.values()) or 1.0
    return {name: freed * (w / total_w) for name, w in weights.items()}


def team_efficiency_delta(injured: PlayerSeasonLine, replacement_efficiency_delta: float,
                          out_probability: float, team_possessions: float = 100.0) -> float:
    """Expected team points lost per game from the absence (possession-based)."""
    share = injured.usage_share * out_probability
    lost_per_poss = max(injured.efficiency_delta - replacement_efficiency_delta, 0.0)
    return share * team_possessions * lost_per_poss


def simulate_player_prop(player: PlayerSeasonLine, stat: str, line: float,
                         minutes: float | None = None, n_sims: int = 4000,
                         seed: int = 777, rate_cv: float = 0.20) -> dict:
    """P(stat > line) via Poisson-gamma mixture around per-minute rates."""
    if n_sims is None or int(n_sims) < 1:
        raise ValueError(f"simulate_player_prop requires n_sims >= 1, got {n_sims!r}")
    n_sims = int(n_sims)
    rates = {"pts": player.pts_per_game, "reb": player.reb_per_game,
             "ast": player.ast_per_game}
    if stat not in rates:
        raise ValueError(f"Unsupported prop stat {stat!r}; use one of {sorted(rates)}")
    mins = minutes if minutes is not None else player.minutes_per_game
    base = rates[stat] * (mins / player.minutes_per_game) if player.minutes_per_game else rates[stat]
    rng = random.Random(seed)
    hits = 0
    total = 0
    for _ in range(n_sims):
        # Gamma-distributed true rate (shape from coefficient of variation)
        shape = 1.0 / (rate_cv ** 2) if rate_cv > 0 else 1e9
        scale = base / shape if base > 0 else 0.0
        lam = rng.gammavariate(shape, scale) if base > 0 else 0.0
        draws = _poisson(rng, lam)
        total += draws
        if draws > line:
            hits += 1
    return {
        "player": player.name, "team": player.team, "stat": stat, "line": line,
        "minutes_assumed": round(mins, 2),
        "expected_stat": round(total / n_sims, 3),
        "p_over": hits / n_sims,
        "n_sims": n_sims, "seed": seed,
        "model": "Poisson-gamma mixture (rate CV=%.2f)" % rate_cv,
    }


def prop_clear_rate(last_n_values: list[float], line: float) -> dict:
    """How often a player cleared (value > line) in their recent games."""
    n = len(last_n_values)
    clears = sum(1 for v in last_n_values if v > line)
    return {"games": n, "clears": clears,
            "clear_rate": (clears / n) if n else 0.0,
            "last_n_values": list(last_n_values)}

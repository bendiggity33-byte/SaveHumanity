# SH-UID:see sh8c4f2a9e1b7d6c/uid.py unique_id('sh8c4f2a9e1b7d6c/schedule.py')
"""Official-schedule-derived features: rest, back-to-back, 3-in-4,
travel distance (sourced arena-coordinate table), pinned home-court
advantage, and per-team luck z-scores."""
from __future__ import annotations

import csv
import math
from datetime import datetime
from pathlib import Path

from .core import TeamInput, haversine_km, norm_cdf


def load_arena_coordinates(csv_path: str | Path) -> dict[str, tuple[float, float]]:
    """Arena table: columns team,arena,city,lat,lon,source,source_url."""
    out: dict[str, tuple[float, float]] = {}
    with open(csv_path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            out[row["team"]] = (float(row["lat"]), float(row["lon"]))
    return out


def rest_features(schedule: list[datetime], tip: datetime) -> dict:
    """Rest days before `tip`, back-to-back flag, and games in prior 4 days
    (3-in-4). `schedule` includes past tip times (any order)."""
    past = sorted(t for t in schedule if t < tip)
    if not past:
        return {"rest_days": None, "back_to_back": False, "games_last_4d": 0,
                "third_game_in_four": False}
    last = past[-1]
    rest_days = (tip.date() - last.date()).days - 1  # full days off between games
    in_window = [t for t in past if (tip - t).total_seconds() <= 4 * 86400]
    this_is_third_or_more = len(in_window) >= 2  # incl. tonight = 3rd+ in 4 days
    return {
        "rest_days": rest_days,
        "back_to_back": rest_days == 0,
        "games_last_4d": len(in_window) + 1,  # including tonight
        "third_game_in_four": this_is_third_or_more,
    }


def travel_km(team: TeamInput, opponent_arena: str,
              arenas: dict[str, tuple[float, float]]) -> float | None:
    if team.name not in arenas or opponent_arena not in arenas:
        return None
    (la1, lo1), (la2, lo2) = arenas[team.name], arenas[opponent_arena]
    return haversine_km(la1, lo1, la2, lo2)


def measured_home_court_points(home_wins: int, home_games: int,
                               margin_sd: float = 12.0) -> float:
    """Pin HCA to the *measured* home-win rate instead of fitting freely:
    solve mu such that Phi(mu/sd) = measured home-win rate at equal
    ratings. Rate shrunk toward 0.5 with a 20-game prior for stability."""
    if home_games <= 0:
        rate = 0.58  # conservative generic prior when unmeasured (labelled in detail)
    else:
        rate = (home_wins + 10 * 0.58) / (home_games + 20)
    rate = min(max(rate, 0.51), 0.75)
    # invert normal CDF by bisection-free rational approximation via erf inverse search
    lo, hi = 0.0, 8.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if norm_cdf(mid / margin_sd) < rate:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def expected_wins_pythagorean(point_diff_per_game: float, games: int,
                              exponent: float = 14.0) -> float:
    """Pythagorean expected wins from per-game point differential."""
    if games <= 0:
        return 0.0
    pd = point_diff_per_game * games
    pf = max(pd / 2 + 100 * games, 1.0)
    pa = max(100 * games - pd / 2, 1.0)
    return games * (pf ** exponent) / (pf ** exponent + pa ** exponent)


def luck_zscore(team: TeamInput) -> dict:
    """z = (actual wins - expected wins) / sqrt(games * p * (1-p)).
    |z| > 1.5 means the record is mostly luck; gates refuse to lean on it."""
    games = team.wins + team.losses
    if games == 0:
        return {"z": 0.0, "expected_wins": 0.0, "actual_wins": 0,
                "note": "no games played"}
    exp_w = expected_wins_pythagorean(team.point_diff_per_game, games)
    p = exp_w / games
    denom = math.sqrt(max(games * p * (1 - p), 1e-9))
    z = (team.wins - exp_w) / denom
    return {"z": z, "expected_wins": exp_w, "actual_wins": team.wins,
            "note": "within noise band" if abs(z) <= 1.5 else "outside noise band — record is luck-driven"}


def rest_adjustment_points(rest: dict) -> float:
    """Empirical-style rest edge in points (documented, tunable, NOT fitted per bet)."""
    adj = 0.0
    rd = rest.get("rest_days")
    if rd is not None:
        if rd == 0:
            adj -= 1.5      # back-to-back penalty
        elif rd >= 2:
            adj += 0.75     # rested-with-practice edge
    if rest.get("third_game_in_four"):
        adj -= 1.0
    return adj

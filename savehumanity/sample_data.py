"""SYNTHETIC fixture slate for offline testing — NOT real statistics.

Every number here is invented by a seeded RNG / hand-set fixture values so the
pipeline mechanics (estimators, gates, ledger, reports, dashboard) can be
verified end-to-end without credentials or network. Fixtures are labelled
SYNTHETIC in every output they touch. Live runs ignore this module entirely
and use collectors.py against real sources with provenance.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from .collectors import RESULTS_FIELDS
from .models import LeagueContext, TeamSeason

SAMPLE_NOTICE = "SYNTHETIC_FIXTURE_NOT_REAL_STATS"

# League contexts: basketball margin SD ~12, football ~13.5 (typical values,
# used as fixture parameters incl. a *measured* home-win rate input).
BASKETBALL_LEAGUE = LeagueContext(
    mean_points_per_game=112.0, margin_sd=12.0, measured_home_win_rate=0.60,
    home_win_rate_method="FIXTURE parameter (synthetic slate)")
FOOTBALL_LEAGUE = LeagueContext(
    mean_points_per_game=22.5, margin_sd=13.5, measured_home_win_rate=0.545,
    home_win_rate_method="FIXTURE parameter (synthetic slate)")


def _bb(name, pf, pa, poss=100.0):
    # Shooting profile consistent-ish with pf: 3PM ~35% of attempts...
    return TeamSeason(name=name, games=40, points_for_per_game=pf,
                      points_against_per_game=pa,
                      p_two_pt_make=0.36, p_three_pt_make=0.13,
                      p_free_throw_trip_pts=0.18, possessions_per_game=poss)


def _fb(name, pf, pa):
    return TeamSeason(name=name, games=16, points_for_per_game=pf,
                      points_against_per_game=pa, drives_per_game=11.0,
                      p_td_per_drive=pf / 11.0 / 7.0 * 0.85, p_fg_per_drive=0.16)


def sample_games() -> list[dict]:
    """Mix of sports incl. one deliberately weak-edge game (should be rejected)."""
    return [
        {"sport": "NBA", "home": _bb("Boston (SYN)", 121.0, 109.0),
         "away": _bb("New York (SYN)", 113.0, 111.0),
         "league": BASKETBALL_LEAGUE, "market_p_home": 0.62,
         "ticker": "KXNBAGAME-SYN-BOS",
         "event_label": "NBA: New York @ Boston (synthetic fixture)",
         "strategy_id": "SH-FULLGAME-FADE-BLEND-V1", "event_family": "NBA_FULL_GAME"},
        {"sport": "NBA", "home": _bb("Los Angeles (SYN)", 114.0, 113.0),
         "away": _bb("Chicago (SYN)", 115.0, 112.0),
         "league": BASKETBALL_LEAGUE, "market_p_home": 0.56,  # ~model blend: near-zero edge fixture
         "ticker": "KXNBAGAME-SYN-LAL",
         "event_label": "NBA: Chicago @ Los Angeles (synthetic fixture)",
         "strategy_id": "SH-FULLGAME-FADE-BLEND-V1", "event_family": "NBA_FULL_GAME"},
        {"sport": "NFL", "home": _fb("Denver (SYN)", 25.0, 19.0),
         "away": _fb("Miami (SYN)", 27.0, 23.0),
         "league": FOOTBALL_LEAGUE, "market_p_home": 0.48,
         "ticker": "KXNFLGAME-SYN-DEN",
         "event_label": "NFL: Miami @ Denver (synthetic fixture)",
         "strategy_id": "SH-FULLGAME-FADE-BLEND-V1", "event_family": "NFL_FULL_GAME"},
        {"sport": "NCAAMB", "home": _bb("Duke (SYN)", 82.0, 68.0, poss=70.0),
         "away": _bb("Virginia (SYN)", 70.0, 66.0, poss=70.0),
         "league": LeagueContext(72.0, 11.0, 0.62, "FIXTURE parameter (synthetic slate)"),
         "market_p_home": 0.83, "ticker": "KXNCAAMBGAME-SYN-DUKE",
         "event_label": "NCAAM: Virginia @ Duke (synthetic fixture)",
         "strategy_id": "SH-FULLGAME-FADE-BLEND-V1", "event_family": "NCAAMB_FULL_GAME"},
    ]


def sample_props() -> list[dict]:
    """Player props with last-10 logs (synthetic values)."""
    return [
        {"player": "Synthetic Wing A (SYN)", "team": "Boston (SYN)", "stat": "pts",
         "line": 24.5, "last_n_values": [31, 27, 29, 26, 30, 25, 28, 33, 26, 29],
         "sim_p_over": 0.74, "market_price": 0.62, "ticker": "SYN-PROP-A"},
        {"player": "Synthetic Guard B (SYN)", "team": "New York (SYN)", "stat": "pts",
         "line": 21.5, "last_n_values": [24, 19, 26, 23, 22, 28, 20, 25, 23, 24],
         "sim_p_over": 0.66, "market_price": 0.58, "ticker": "SYN-PROP-B"},
        {"player": "Synthetic Big C (SYN)", "team": "Denver (SYN)", "stat": "reb",
         "line": 11.5, "last_n_values": [13, 12, 10, 14, 12, 11, 13, 12, 15, 12],
         "sim_p_over": 0.71, "market_price": 0.60, "ticker": "SYN-PROP-C"},
        {"player": "Synthetic Wing D (SYN)", "team": "Los Angeles (SYN)", "stat": "pts",
         "line": 27.5, "last_n_values": [22, 30, 21, 26, 31, 24, 20, 28, 23, 25],
         "sim_p_over": 0.45, "market_price": 0.52, "ticker": "SYN-PROP-D"},
    ]


def sample_schedule() -> list[dict]:
    base = datetime.now(timezone.utc).date()
    rows = []
    fixtures = [
        ("Boston (SYN)", "New York (SYN)"), ("Los Angeles (SYN)", "Chicago (SYN)"),
        ("Denver (SYN)", "Miami (SYN)"), ("Duke (SYN)", "Virginia (SYN)"),
    ]
    # A few prior games to make rest/back-to-back computations meaningful.
    for i, (h, a) in enumerate(fixtures):
        d = (base - timedelta(days=1 + i)).isoformat()
        rows.append({"date": d, "home_team": h, "away_team": a})
        d2 = (base - timedelta(days=3 + i)).isoformat()
        rows.append({"date": d2, "home_team": a, "away_team": h})
    rows.append({"date": base.isoformat(), "home_team": "Boston (SYN)", "away_team": "New York (SYN)"})
    rows.append({"date": base.isoformat(), "home_team": "Los Angeles (SYN)", "away_team": "Chicago (SYN)"})
    rows.append({"date": base.isoformat(), "home_team": "Denver (SYN)", "away_team": "Miami (SYN)"})
    rows.append({"date": base.isoformat(), "home_team": "Duke (SYN)", "away_team": "Virginia (SYN)"})
    return rows


def sample_results() -> list[dict]:
    """Verified-final-shaped rows (synthetic scores) for luck/settlement tests."""
    base = datetime.now(timezone.utc).date()
    dates = [(base - timedelta(days=i)).isoformat() for i in (1, 2, 3, 4, 5, 6)]
    pairs = [("Boston (SYN)", "New York (SYN)", 118, 110),
             ("New York (SYN)", "Boston (SYN)", 105, 112),
             ("Los Angeles (SYN)", "Chicago (SYN)", 121, 119),
             ("Chicago (SYN)", "Los Angeles (SYN)", 108, 104),
             ("Denver (SYN)", "Miami (SYN)", 27, 20),
             ("Miami (SYN)", "Denver (SYN)", 24, 23)]
    rows = []
    for (h, a, hs, as_), d in zip(pairs, dates):
        row = {k: "" for k in RESULTS_FIELDS}
        q_h = [hs // 4] * 4; q_a = [as_ // 4] * 4
        q_h[0] += hs - sum(q_h); q_a[0] += as_ - sum(q_a)
        row.update({"date": d, "sport": "NBA" if "SYN)" in h and hs > 40 else "NFL",
                    "home_team": h, "away_team": a, "home_score": hs, "away_score": as_,
                    "q1_home": q_h[0], "q1_away": q_a[0], "q2_home": q_h[1], "q2_away": q_a[1],
                    "q3_home": q_h[2], "q3_away": q_a[2], "q4_home": q_h[3], "q4_away": q_a[3],
                    "source_url": "SYNTHETIC_FIXTURE", "verified_final": "True"})
        rows.append(row)
    return rows

"""Canonical data source URLs + provenance metadata.

Every collector references sources through this module so provenance is
centralised and auditable. Each entry records the official publisher, the exact
URL, the retrieval date, the season label (where applicable) and the terms note.

Season labels follow the publisher's own convention (Basketball-Reference and
Sports-Reference label a season by the calendar year in which it ENDS, e.g.
``NBA_2027`` = the 2026-27 season). ``src/freshness.py`` compares these labels
with today's date so that a stale-season source can never feed a bet.
"""

from __future__ import annotations

from dataclasses import dataclass

RETRIEVED = "2026-12-25"


@dataclass(frozen=True)
class Source:
    key: str
    url: str
    publisher: str
    kind: str
    license: str = "Fair use for research/analysis"
    retrieved: str = RETRIEVED
    note: str = ""
    sport: str = ""          # nba | nfl | cfb | cbb | "" (not season-based)
    season: str = ""         # publisher season label, e.g. "2027" = 2026-27 NBA


SOURCES: dict[str, Source] = {
    # ---- NBA: CURRENT season (2026-27) -----------------------------------
    "nba_standings": Source(
        "nba_standings",
        "https://www.basketball-reference.com/leagues/NBA_2027.html",
        "Basketball-Reference.com",
        "standings",
        note="2026-27 conference standings, PS/G, PA/G, SRS (chunk 0 of 19)",
        sport="nba", season="2027",
    ),
    "nba_per_game": Source(
        "nba_per_game",
        "https://www.basketball-reference.com/leagues/NBA_2027_per_game.html",
        "Basketball-Reference.com",
        "player_stats",
        note="2026-27 NBA per-game player statistics (chunk 0 of 22)",
        sport="nba", season="2027",
    ),
    # ---- NBA: prior season (kept for career / trend inputs) --------------
    "nba_standings_prior": Source(
        "nba_standings_prior",
        "https://www.basketball-reference.com/leagues/NBA_2026.html",
        "Basketball-Reference.com",
        "standings",
        note="2025-26 standings (PRIOR season; context only, never current)",
        sport="nba", season="2026",
    ),
    "nba_per_game_prior": Source(
        "nba_per_game_prior",
        "https://www.basketball-reference.com/leagues/NBA_2026_per_game.html",
        "Basketball-Reference.com",
        "player_stats",
        note="2025-26 per-game player statistics (PRIOR season; career-trend input)",
        sport="nba", season="2026",
    ),
    # ---- NFL --------------------------------------------------------------
    "nfl_standings": Source(
        "nfl_standings",
        "https://www.pro-football-reference.com/years/2026/",
        "Pro-Football-Reference.com",
        "standings",
        note="2026 NFL standings, PF/PA/PD, SRS",
        sport="nfl", season="2026",
    ),
    "nfl_team_stats": Source(
        "nfl_team_stats",
        "https://www.pro-football-reference.com/years/2026/#all_team_stats",
        "Pro-Football-Reference.com",
        "team_stats",
        note="NOT YET FETCHED - listed so the freshness gate reports it as missing",
        sport="nfl", season="2026",
    ),
    # ---- NCAA ------------------------------------------------------------
    "cbb_kansas_schedule": Source(
        "cbb_kansas_schedule",
        "https://www.sports-reference.com/cbb/schools/kansas/men/2027-schedule.html",
        "Sports-Reference.com (College Basketball)",
        "schedule",
        note="2026-27 Kansas men's schedule and results (CURRENT season)",
        sport="cbb", season="2027",
    ),
    "cbb_kansas_schedule_prior": Source(
        "cbb_kansas_schedule_prior",
        "https://www.sports-reference.com/cbb/schools/kansas/men/2026-schedule.html",
        "Sports-Reference.com (College Basketball)",
        "schedule",
        note="2025-26 Kansas men's schedule (PRIOR season)",
        sport="cbb", season="2026",
    ),
    "cfb_georgia_schedule": Source(
        "cfb_georgia_schedule",
        "https://www.sports-reference.com/cfb/schools/georgia/2026-schedule.html",
        "Sports-Reference.com (College Football)",
        "schedule",
        note="2026 NCAA FBS football sample schedule/results",
        sport="cfb", season="2026",
    ),
    # ---- Kalshi (demo) ----------------------------------------------------
    "kalshi_events": Source(
        "kalshi_events",
        "https://external-api.demo.kalshi.co/trade-api/v2/events?status=open&limit=2&with_nested_markets=true",
        "Kalshi (demo)",
        "markets",
        note="Open Kalshi demo events with nested markets (verified snapshot)",
    ),
    "kalshi_kxhighny": Source(
        "kalshi_kxhighny",
        "https://external-api.demo.kalshi.co/trade-api/v2/events?series_ticker=KXHIGHNY&status=open&with_nested_markets=true&limit=5",
        "Kalshi (demo)",
        "markets",
        note=("NYC daily high-temperature buckets KXHIGHNY-26DEC25 (Climate and Weather). "
              "Settlement: CLINYC max temp per The Weather Company. Transcribed fields "
              "from fetch_page chunk 0 of 5."),
    ),
    "kalshi_root": Source(
        "kalshi_root",
        "https://external-api.demo.kalshi.co/trade-api/v2/",
        "Kalshi (demo)",
        "api",
    ),
    # ---- NWS (weather forecast) ------------------------------------------
    "noaa_central_park_normals": Source(
        "noaa_central_park_normals",
        "https://www.weather.gov/media/okx/Climate/CentralPark/DailyMaxTNormals.pdf",
        "NOAA / U.S. National Weather Service (OKX)",
        "climate_normals",
        note="Central Park daily maximum temperature normals 1991-2020 (DEC column: Dec 25 = 42 F)",
    ),
    "nws_points_nyc": Source(
        "nws_points_nyc",
        "https://api.weather.gov/points/40.7789,-73.9692",
        "U.S. National Weather Service (api.weather.gov)",
        "api",
        note="Resolves Central Park area point to NWS grid OKX 34,45",
    ),
    "nws_nyc_forecast": Source(
        "nws_nyc_forecast",
        "https://api.weather.gov/gridpoints/OKX/34,45/forecast",
        "U.S. National Weather Service (api.weather.gov)",
        "forecast",
        note=("NWS OKX gridpoint 34,45 daily forecast (periods 1-13 transcribed). "
              "NOTE: grid forecast, not the CLINYC observation station itself."),
    ),
}


def source_for(key: str) -> Source:
    return SOURCES[key]


def provenance_block(keys: list[str]) -> dict:
    return {
        "retrieved": RETRIEVED,
        "sources": [
            {
                "key": s.key,
                "url": s.url,
                "publisher": s.publisher,
                "kind": s.kind,
                "license": s.license,
                "note": s.note,
                "season": s.season,
            }
            for s in (SOURCES[k] for k in keys)
        ],
    }

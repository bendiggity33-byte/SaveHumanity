"""Canonical data source URLs + provenance metadata.

Every collector references sources through this module so provenance is
centralized and auditable. Each entry records the official publisher, the exact
URL, the retrieval timestamp, and the license/terms note.
"""

from __future__ import annotations

from dataclasses import dataclass, field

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


SOURCES: dict[str, Source] = {
    "nba_standings": Source(
        "nba_standings",
        "https://www.basketball-reference.com/leagues/NBA_2026.html",
        "Basketball-Reference.com",
        "standings",
        note="Conference + division standings, PS/G, PA/G, SRS",
    ),
    "nba_per_game": Source(
        "nba_per_game",
        "https://www.basketball-reference.com/leagues/NBA_2026_per_game.html",
        "Basketball-Reference.com",
        "player_stats",
        note="2025-26 NBA per-game player statistics",
    ),
    "nba_totals": Source(
        "nba_totals",
        "https://www.basketball-reference.com/leagues/NBA_2026_totals.html",
        "Basketball-Reference.com",
        "player_stats",
    ),
    "nfl_standings": Source(
        "nfl_standings",
        "https://www.pro-football-reference.com/years/2026/",
        "Pro-Football-Reference.com",
        "standings",
        note="2026 NFL standings, PF/PA/PD, SRS",
    ),
    "nfl_team_stats": Source(
        "nfl_team_stats",
        "https://www.pro-football-reference.com/years/2026/#all_team_stats",
        "Pro-Football-Reference.com",
        "team_stats",
    ),
    "cbb_kansas_schedule": Source(
        "cbb_kansas_schedule",
        "https://www.sports-reference.com/cbb/schools/kansas/men/2026-schedule.html",
        "Sports-Reference.com (College Basketball)",
        "schedule",
        note="NCAA men's basketball sample schedule/results",
    ),
    "cfb_georgia_schedule": Source(
        "cfb_georgia_schedule",
        "https://www.sports-reference.com/cfb/schools/georgia/2026-schedule.html",
        "Sports-Reference.com (College Football)",
        "schedule",
        note="NCAA FBS football sample schedule/results",
    ),
    "kalshi_events": Source(
        "kalshi_events",
        "https://external-api.demo.kalshi.co/trade-api/v2/events?status=open&limit=2&with_nested_markets=true",
        "Kalshi (demo)",
        "markets",
        note="Open Kalshi demo events with nested markets (verified snapshot)",
    ),
    "kalshi_root": Source(
        "kalshi_root",
        "https://external-api.demo.kalshi.co/trade-api/v2/",
        "Kalshi (demo)",
        "api",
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
            }
            for s in (SOURCES[k] for k in keys)
        ],
    }

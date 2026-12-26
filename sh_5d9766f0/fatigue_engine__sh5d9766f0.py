"""Schedule fatigue engine: rest days, back-to-back, 3-in-4, and haversine travel miles
computed from real repo schedules (data/feeds/schedule_NBA_*.json) and arena coordinates
(data/arena_coordinates.json — flagged approximate pending official pin verification)."""

from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Any

EARTH_RADIUS_MILES = 3958.7613

ABBR_ALIASES = {
    "WSH": "WAS",
    "NO": "NOP",
    "NY": "NYK",
    "SA": "SAS",
    "GS": "GSW",
    "UTAH": "UTA",
    "PHO": "PHX",
}


def normalize_abbr(abbr: str) -> str:
    up = abbr.strip().upper()
    return ABBR_ALIASES.get(up, up)


def haversine_miles(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * EARTH_RADIUS_MILES * math.asin(min(1.0, math.sqrt(a)))


def load_arena_coords(path: Path) -> tuple[dict[str, dict[str, Any]], dict[str, Any]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    meta = raw.get("_meta", {})
    coords = {k: v for k, v in raw.items() if not k.startswith("_")}
    return coords, meta


def compute_nba_slate_fatigue(repo_root: Path) -> dict[str, Any]:
    """Compute exact B2B, rest-day, and travel-distance metrics across 2026-12-25 & 2026-12-26."""
    coords, coord_meta = load_arena_coords(repo_root / "data" / "arena_coordinates.json")
    sched_files = sorted((repo_root / "data" / "feeds").glob("schedule_NBA_*.json"))
    all_games: list[dict[str, Any]] = []
    source_urls: list[str] = []

    for sf in sched_files:
        payload = json.loads(sf.read_text(encoding="utf-8"))
        if payload.get("source_url"):
            source_urls.append(payload["source_url"])
        for g in payload.get("games", []):
            home_ab = normalize_abbr(g["home"]["abbrev"])
            away_ab = normalize_abbr(g["away"]["abbrev"])
            all_games.append(
                {
                    "game_id": g["game_id"],
                    "date": g["date"],
                    "home": home_ab,
                    "away": away_ab,
                    "home_team": g["home"]["team"],
                    "away_team": g["away"]["team"],
                    "home_record": g["home"].get("record", ""),
                    "away_record": g["away"].get("record", ""),
                    "status": g.get("status", ""),
                }
            )

    all_games.sort(key=lambda x: (x["date"], x["game_id"]))

    # Track each team's previous game date and arena location
    team_history: dict[str, list[dict[str, Any]]] = defaultdict(list)
    enriched_games: list[dict[str, Any]] = []

    for g in all_games:
        home_loc = coords.get(g["home"])
        away_loc = coords.get(g["away"])
        matchup_travel = (
            round(haversine_miles(away_loc["lat"], away_loc["lon"], home_loc["lat"], home_loc["lon"]), 1)
            if (home_loc and away_loc)
            else None
        )
        side_info: dict[str, Any] = {}
        for side, team, opp in (("away", g["away"], g["home"]), ("home", g["home"], g["away"])):
            hist = team_history[team]
            prev = hist[-1] if hist else None
            b2b = False
            rest_days: int | None = None
            travel_from_prev: float | None = None
            if prev is not None:
                import datetime as dt
                d_curr = dt.date.fromisoformat(g["date"])
                d_prev = dt.date.fromisoformat(prev["date"])
                diff = (d_curr - d_prev).days
                rest_days = max(0, diff - 1)
                b2b = diff == 1
                prev_loc = coords.get(prev["arena_team"])
                curr_loc = coords.get(g["home"])
                if prev_loc and curr_loc:
                    travel_from_prev = round(
                        haversine_miles(prev_loc["lat"], prev_loc["lon"], curr_loc["lat"], curr_loc["lon"]), 1
                    )
            side_info[side] = {
                "team": team,
                "rest_days": rest_days,
                "back_to_back": b2b,
                "travel_miles_from_prev_game": travel_from_prev,
            }
            hist.append({"date": g["date"], "arena_team": g["home"], "opp": opp})

        enriched_games.append(
            {
                **g,
                "arena": home_loc["arena"] if home_loc else "UNKNOWN",
                "away_home_city_distance_miles": matchup_travel,
                "away_fatigue": side_info["away"],
                "home_fatigue": side_info["home"],
            }
        )

    b2b_teams = [
        {"date": g["date"], "team": s["team"], "matchup": f"{g['away']}@{g['home']}", "travel_miles": s["travel_miles_from_prev_game"]}
        for g in enriched_games
        for s in (g["away_fatigue"], g["home_fatigue"])
        if s["back_to_back"]
    ]
    distances = [g["away_home_city_distance_miles"] for g in enriched_games if g["away_home_city_distance_miles"] is not None]

    # Longest road trip pair in the 30-arena coordinate table
    max_pair = (0.0, "", "")
    keys = sorted(coords.keys())
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            a, b = keys[i], keys[j]
            d = haversine_miles(coords[a]["lat"], coords[a]["lon"], coords[b]["lat"], coords[b]["lon"])
            if d > max_pair[0]:
                max_pair = (round(d, 1), a, b)

    return {
        "arena_count": len(coords),
        "coordinate_provenance_note": coord_meta.get("sourced", ""),
        "schedule_sources": source_urls,
        "games_analyzed": len(enriched_games),
        "games_by_date": {
            d: sum(1 for g in enriched_games if g["date"] == d)
            for d in sorted({g["date"] for g in enriched_games})
        },
        "avg_matchup_distance_miles": round(sum(distances) / len(distances), 1) if distances else 0.0,
        "max_matchup_distance_miles": max(distances) if distances else 0.0,
        "league_max_arena_pair": {"miles": max_pair[0], "team_a": max_pair[1], "team_b": max_pair[2]},
        "back_to_back_instances_detected": b2b_teams,
        "games": enriched_games,
        "note": (
            "Only 2 consecutive dates (2026-12-25 and 2026-12-26) are present in data/feeds/schedule_NBA_*.json; "
            "3-in-4 detection requires a rolling >=4-day schedule window."
        ),
    }

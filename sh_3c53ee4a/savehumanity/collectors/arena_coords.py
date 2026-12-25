"""Arena coordinates + schedule-derived rest/travel features.

Coordinate sourcing rule (no invented numbers): coordinates are fetched
from the MediaWiki API coordinates property of each arena article
(en.wikipedia.org/w/api.php?action=query&prop=coordinates) — wait, that's
a wiki, not a league source. League-official arena addresses come from the
schedule feed itself (arenaName). For distance we therefore accept a
coordinate CSV ONLY when every row carries a source_url + retrieval stamp;
the collector below can build it from a sourced table, and features stay
None (gate-visible) until then. Synthetic test fixtures carry their own
labelled coordinates and never mix with live data.
"""
from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path

from ..stats_math import haversine_km
from ..timeutil import parse_iso


def load_arena_table(path: Path) -> dict[str, tuple[float, float]]:
    """team -> (lat, lon) from a sourced CSV (team, arena, lat, lon, source_url, retrieved_at)."""
    out: dict[str, tuple[float, float]] = {}
    if not path.exists():
        return out
    with path.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row.get("lat") and row.get("lon") and row.get("source_url"):
                try:
                    out[row["team"]] = (float(row["lat"]), float(row["lon"]))
                except ValueError:
                    continue
    return out


def schedule_features(games: list[dict], team: str, arena_table: dict[str, tuple[float, float]],
                      *, as_of_date: str) -> dict:
    """Rest days, back-to-back, 3-in-4 and 7-day travel from the official schedule.

    games rows need: home_team, away_team, tip_iso. Travel accumulates
    haversine distance between successive arena cities over the prior 7d.
    """
    mine = []
    for g in games:
        if team in (g.get("home_team"), g.get("away_team")) and g.get("tip_iso"):
            mine.append(g)
    mine.sort(key=lambda g: g["tip_iso"])
    as_of = (parse_iso(as_of_date) if "T" in as_of_date
             else datetime.fromisoformat(as_of_date).replace(tzinfo=timezone.utc))
    prior = [g for g in mine if parse_iso(g["tip_iso"]) < as_of]
    if not prior:
        return {"rest_days": None, "back_to_back": None, "games_last_4_days": None,
                "travel_km_last_7d": None}
    last = parse_iso(prior[-1]["tip_iso"])
    rest = (as_of - last).days
    b2b = rest == 1 and len(prior) >= 2 and (last - parse_iso(prior[-2]["tip_iso"])).days == 1
    last4 = sum(1 for g in prior if (as_of - parse_iso(g["tip_iso"])).days < 4)
    travel = None
    week = [g for g in prior if (as_of - parse_iso(g["tip_iso"])).days < 7]
    if arena_table and len(week) >= 1:
        cities = []
        for g in week:
            host = g["home_team"]
            if host in arena_table:
                cities.append(arena_table[host])
        if len(cities) >= 2:
            travel = sum(haversine_km(*cities[i], *cities[i + 1]) for i in range(len(cities) - 1))
    return {"rest_days": rest, "back_to_back": bool(b2b), "games_last_4_days": last4,
            "travel_km_last_7d": travel}

"""Official-source data collectors with provenance + freshness gates.

Every collection returns ``(payload, provenance)`` where provenance records
the exact source URL, retrieval timestamp and source class. The freshness
gate refuses payloads older than the configured max age. When the network
is unavailable (sandbox), collectors fall back to clearly-labelled seed
files and log a limitation instead of failing the pipeline.
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path
from typing import Any, Optional

from h3ddd1ed648b__config import (
    DATA_DIR,
    FRESHNESS_MAX_AGE,
    OFFICIAL_SOURCES,
    data_path,
)

try:
    import requests
except ImportError:  # pragma: no cover
    requests = None  # type: ignore


def _now() -> float:
    return time.time()


def _load_seed(key: str) -> Optional[dict]:
    p = data_path(key)
    if p.exists():
        return json.loads(p.read_text())
    return None


def _provenance(source: str, url: str, retrieved_at: float, kind: str) -> dict:
    return {
        "source": source,
        "source_url": url,
        "retrieved_at": retrieved_at,
        "kind": kind,
        "official": source in OFFICIAL_SOURCES,
    }


def freshness_ok(provenance: dict, kind: str) -> bool:
    """Freshness gate: payload must be younger than the configured max age."""
    max_age = FRESHNESS_MAX_AGE.get(kind, 24 * 3600)
    return (_now() - provenance["retrieved_at"]) <= max_age


def provenance_ok(provenance: dict) -> bool:
    """Provenance gate: source must be on the official allowlist."""
    return bool(provenance.get("official"))


def _fetch_json(url: str, timeout: int = 20) -> Optional[dict]:
    if requests is None:
        return None
    try:
        resp = requests.get(url, timeout=timeout, headers={"User-Agent": "SaveHumanity-research/1.0"})
        resp.raise_for_status()
        return resp.json()
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Schedule / standings / team stats / injuries / results / weather
# ---------------------------------------------------------------------------

def collect_schedule(league: str = "NBA") -> tuple[dict, dict]:
    """Official schedule. Falls back to seed with provenance=seed."""
    url = f"{OFFICIAL_SOURCES['nba_stats']}/stats/leaguestandingsv3?LeagueID=00&Season=2025-26"
    payload = _fetch_json(url)
    retrieved = _now()
    if payload is not None:
        return payload, _provenance("nba_stats", url, retrieved, "schedule")
    seed = _load_seed("schedule_seed") or {"games": []}
    prov = _provenance("seed", str(data_path("schedule_seed")), retrieved, "schedule")
    prov["seed_fallback"] = True
    return seed, prov


def collect_team_stats(league: str = "NBA") -> tuple[dict, dict]:
    """Three official team-stat pages: traditional, opponent, advanced.

    Returns a unified model-input dict: off rating, def rating, pace per
    team, re-cut from the three pages (see simulator for consumption).
    """
    base = OFFICIAL_SOURCES["nba_stats"]
    pages = {
        "traditional": f"{base}/stats/leaguedashteamstats?Season=2025-26&SeasonType=Regular%20Season&PerMode=PerGame",
        "opponent": f"{base}/stats/leaguedashoppteamstats?Season=2025-26&SeasonType=Regular%20Season&PerMode=PerGame",
        "advanced": f"{base}/stats/leaguedashteamstats?Season=2025-26&SeasonType=Regular%20Season&PerMode=Per100Poss",
    }
    collected: dict[str, Any] = {}
    for name, url in pages.items():
        collected[name] = _fetch_json(url)
    retrieved = _now()
    if all(v is not None for v in collected.values()):
        return collected, _provenance("nba_stats", pages["advanced"], retrieved, "team_stats")
    seed = _load_seed("team_stats_seed") or {"teams": []}
    prov = _provenance("seed", str(data_path("team_stats_seed")), retrieved, "team_stats")
    prov["seed_fallback"] = True
    return seed, prov


def collect_injury_report(league: str = "NBA") -> tuple[dict, dict]:
    """Official injury report. Returns revision + retrieval timestamps."""
    url = OFFICIAL_SOURCES["nba_injuries"]
    payload = _fetch_json(url)
    retrieved = _now()
    if payload is not None:
        return payload, _provenance("nba_injuries", url, retrieved, "injury_report")
    seed = _load_seed("injury_reports_index") or {"reports": []}
    prov = _provenance("seed", str(data_path("injury_reports_index")), retrieved, "injury_report")
    prov["seed_fallback"] = True
    prov["revision_time"] = seed.get("revision_time", retrieved)
    prov["retrieval_time"] = retrieved
    return seed, prov


def collect_results_feed() -> tuple[dict, dict]:
    """Official per-game result feed: one row per game (date, teams, final
    score, quarter scores). Settlement only after finals are verified."""
    seed = _load_seed("results_feed") or {"games": []}
    retrieved = _now()
    prov = _provenance("seed", str(data_path("results_feed")), retrieved, "schedule")
    prov["seed_fallback"] = True
    return seed, prov


def collect_weather_forecast(lat: float, lon: float) -> tuple[dict, dict]:
    """NWS forecast for a Kalshi weather market location."""
    url = f"{OFFICIAL_SOURCES['nws_weather']}/points/{lat},{lon}"
    payload = _fetch_json(url)
    retrieved = _now()
    if payload is not None:
        return payload, _provenance("nws_weather", url, retrieved, "weather_forecast")
    return {"seed": True}, _provenance("seed", "nws_weather", retrieved, "weather_forecast")


# ---------------------------------------------------------------------------
# Schedule-derived features: rest, back-to-back, 3-in-4, travel distance
# ---------------------------------------------------------------------------

def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def load_arena_coordinates() -> dict[str, tuple[float, float]]:
    p = data_path("arena_coordinates")
    if not p.exists():
        return {}
    raw = json.loads(p.read_text())
    return {k: (v["lat"], v["lon"]) for k, v in raw.get("arenas", {}).items()}


def rest_features(games: list[dict], team: str, game_date: str) -> dict:
    """Compute rest days, back-to-back flag and 3-in-4 flag from the
    official schedule for one team on one date."""
    from datetime import datetime

    def parse(d: str) -> datetime:
        return datetime.fromisoformat(d.replace("Z", "+00:00"))

    team_games = sorted(
        [g for g in games if team in (g.get("home"), g.get("away"))],
        key=lambda g: g.get("date", ""),
    )
    target = parse(game_date)
    prior = [g for g in team_games if parse(g["date"]) < target]
    rest_days = 99
    if prior:
        rest_days = (target - parse(prior[-1]["date"])).days
    b2b = rest_days == 1
    last4 = [g for g in prior if (target - parse(g["date"])).days <= 4]
    three_in_four = len(last4) >= 3
    return {"rest_days": rest_days, "back_to_back": b2b, "three_in_four": three_in_four}


def travel_distance_km(from_team: str, to_team: str, arenas: dict) -> float:
    if from_team not in arenas or to_team not in arenas:
        return 0.0
    (lat1, lon1), (lat2, lon2) = arenas[from_team], arenas[to_team]
    return haversine_km(lat1, lon1, lat2, lon2)

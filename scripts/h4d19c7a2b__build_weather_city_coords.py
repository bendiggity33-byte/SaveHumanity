"""Build the verified weather-city coordinate table (UID h4d19c7a2b).

Why this exists
---------------
The non-sports category models need a latitude/longitude for every city that
appears in a Kalshi weather title, because the forecast/climatology feeds are
point queries. ``savehumanity/weather.py`` shipped a 15-city ``CITY_COORDS``
dict compiled by hand; the 2026-12-29 audit found 45 US cities in live weather
titles with no coordinate at all, so no weather model could produce a
probability for the markets that actually carry volume (``KXRAINSHARD2``).

Method (no invented numbers)
----------------------------
1. Coordinates come from ``kelvins/US-Cities-Database`` (US Census derived,
   MIT-licensed, https://github.com/kelvins/US-Cities-Database), pulled at
   build time into a small vendored subset so the build is reproducible
   offline.
2. Kalshi city names are matched to a *curated* (city -> USPS state) table.
   The state choice is a human decision and is written into the output as
   ``selection: "curated"`` with every other candidate state listed under
   ``other_candidates``. Nothing is guessed silently.
3. A city with more than one plausible metro (Springfield IL/MA/MO) is marked
   ``ambiguous: true`` and the model layer refuses to trade it. Guessing a
   Springfield would be a silent data error.

Usage
-----
    python scripts/h4d19c7a2b__build_weather_city_coords.py \
        --source-csv /path/to/us_cities.csv \
        --out data/weather_city_coords__sh4c8a1f2e.json
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import time
from pathlib import Path

SOURCE_REPO = "https://github.com/kelvins/US-Cities-Database"
SOURCE_LICENSE = "MIT (see repo LICENSE); coordinates are US Census derived"

# city title (as printed by Kalshi) -> USPS state code, or None for an
# intentional ambiguity that the model layer must refuse.
CITY_STATE: dict[str, str | None] = {
    "Albuquerque": "NM", "Atlanta": "GA", "Austin": "TX", "Boston": "MA",
    "Charlotte": "NC", "Chicago": "IL", "College Station": "TX",
    "Columbus": "OH", "Dallas": "TX", "Denver": "CO", "Detroit": "MI",
    "Houston": "TX", "Indianapolis": "IN", "Kansas City": "MO",
    "Las Vegas": "NV", "Lexington": "KY", "Los Angeles": "CA", "Miami": "FL",
    "Milwaukee": "WI", "Minneapolis": "MN", "New Orleans": "LA",
    "Newark": "NJ", "Oklahoma City": "OK", "Orlando": "FL",
    "Philadelphia": "PA", "Phoenix": "AZ", "Pittsburgh": "PA",
    "Providence": "RI", "Salt Lake City": "UT", "San Antonio": "TX",
    "San Francisco": "CA", "Seattle": "WA", "Springfield": None,  # IL/MA/MO
    "Tampa": "FL", "Trenton": "NJ", "West Palm Beach": "FL", "Napa": "CA",
    # Kalshi prints "NYC"/"New York City" for the New York metro.
    "NYC": "NY", "New York City": "NY",
}
# Dataset spellings that differ from the Kalshi title.
DATASET_NAME = {"NYC": "New York", "New York City": "New York"}

# Non-dataset points kept from the pre-existing curated table in
# savehumanity/weather.py (already used by the NWS temperature path) plus DC,
# which the dataset stores under a state-code row that is not a city match.
MANUAL = {
    "Washington DC": (38.9072, -77.0369, "curated:district centroid"),
    "Tokyo": (35.68, 139.69, "curated: pre-existing weather.py value"),
    "Seoul": (37.57, 126.98, "curated: pre-existing weather.py value"),
    "Hong Kong": (22.32, 114.17, "curated: pre-existing weather.py value"),
    "Amsterdam": (52.37, 4.90, "curated: pre-existing weather.py value"),
    "Berlin": (52.52, 13.40, "curated: pre-existing weather.py value"),
    "Brussels": (50.85, 4.35, "curated: pre-existing weather.py value"),
    "London": (51.51, -0.13, "curated: pre-existing weather.py value"),
    "Geneva": (46.20, 6.14, "curated: pre-existing weather.py value"),
    "Istanbul": (41.01, 28.98, "curated: pre-existing weather.py value"),
    "São Paulo": (-23.55, -46.63, "curated: pre-existing weather.py value"),
    "Coastal Los Angeles": (33.99, -118.45, "curated: pre-existing weather.py value"),
    "Chicago Metro Area": (41.88, -87.63, "curated: pre-existing weather.py value"),
}


def build(source_csv: Path) -> dict:
    rows = list(csv.DictReader(open(source_csv, encoding="utf-8")))
    idx: dict[tuple[str, str], list[tuple[float, float, str]]] = {}
    for r in rows:
        try:
            la, lo = float(r["LATITUDE"]), float(r["LONGITUDE"])
        except (TypeError, ValueError, KeyError):
            continue
        idx.setdefault((r["CITY"], r["STATE_CODE"]), []).append(
            (la, lo, r.get("COUNTY") or ""))
    by_city: dict[str, list[str]] = {}
    for (city, state) in idx:
        by_city.setdefault(city, [])
        if state not in by_city[city]:
            by_city[city].append(state)

    cities: dict[str, dict] = {}
    for title, state in CITY_STATE.items():
        name = DATASET_NAME.get(title, title)
        states = sorted(by_city.get(name, []))
        if state is None:
            cities[title] = {"lat": None, "lon": None, "state": None,
                             "ambiguous": True, "selection": "refused",
                             "other_candidates": states,
                             "note": "multiple distinct metros share this name; "
                                     "the model layer must refuse to trade it"}
            continue
        pts = idx.get((name, state)) or []
        if not pts:
            cities[title] = {"lat": None, "lon": None, "state": state,
                             "ambiguous": False, "selection": "missing",
                             "other_candidates": states,
                             "note": f"{name},{state} absent from source dataset"}
            continue
        # The dataset stores one row per county subdivision, so a name can
        # appear in a neighbouring county (San Francisco also appears under San
        # Mateo; Trenton under Burlington). Cluster the points at 0.1 deg and
        # keep the largest cluster, preferring a cluster whose county equals the
        # city name on a tie. Naive averaging moved San Francisco to Daly City.
        clusters: list[list[tuple[float, float, str]]] = []
        for la, lo, county in pts:
            for cl in clusters:
                if abs(cl[0][0] - la) <= 0.1 and abs(cl[0][1] - lo) <= 0.1:
                    cl.append((la, lo, county))
                    break
            else:
                clusters.append([(la, lo, county)])
        clusters.sort(key=lambda cl: (-len(cl),
                                      0 if any((c[2] or "").lower() == name.lower()
                                               for c in cl) else 1))
        best = clusters[0]
        la = round(sum(p[0] for p in best) / len(best), 4)
        lo = round(sum(p[1] for p in best) / len(best), 4)
        cities[title] = {"lat": la, "lon": lo, "state": state, "unit": "imperial",
                         "ambiguous": False,
                         "selection": "largest 0.1-deg cluster of county rows",
                         "other_candidates": states,
                         "source_rows": len(pts),
                         "dropped_outlier_rows": len(pts) - len(best),
                         "cluster_counties": sorted({(c[2] or "") for c in best})}

    for title, (la, lo, note) in MANUAL.items():
        cities[title] = {"lat": la, "lon": lo, "state": None, "unit": "imperial",
                         "ambiguous": False, "selection": note,
                         "other_candidates": []}

    sha = hashlib.sha256(source_csv.read_bytes()).hexdigest()
    return {
        "_meta": {
            "purpose": "Point coordinates for Kalshi weather titles -> forecast/"
                       "climatology queries. One row per city string printed by "
                       "the exchange, never a guessed city.",
            "source_repo": SOURCE_REPO,
            "source_license": SOURCE_LICENSE,
            "source_csv_sha256": sha,
            "source_csv_rows": len(rows),
            "built_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "builder": "scripts/h4d19c7a2b__build_weather_city_coords.py",
            "ambiguity_policy": "ambiguous cities are present with lat/lon=None "
                                "so downstream code fails closed instead of "
                                "silently picking a metro",
        },
        "cities": cities,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-csv", required=True, type=Path)
    ap.add_argument("--out", default="data/weather_city_coords__sh4c8a1f2e.json", type=Path)
    a = ap.parse_args()
    out = build(a.source_csv)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=1, sort_keys=True))
    ok = sum(1 for c in out["cities"].values() if c["lat"] is not None)
    amb = sum(1 for c in out["cities"].values() if c["ambiguous"])
    print(f"wrote {a.out}: {len(out['cities'])} cities, {ok} with coords, {amb} ambiguous")


if __name__ == "__main__":
    main()

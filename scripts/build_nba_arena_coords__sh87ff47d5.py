"""Build data/arena_coordinates.csv (the file the pipeline loads) from the
NBA arena table in data/arena_coordinates.json.

Why: the CSV previously held non-NBA placeholder teams, so arena_travel_miles()
returned 0.0 for every NBA game. Keys here are the ESPN display names that the
official schedule feeds use (data/feeds/schedule_NBA_*.json).

Run:  python3 scripts/build_nba_arena_coords__sh87ff47d5.py
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "arena_coordinates.json"
OUT = ROOT / "data" / "arena_coordinates.csv"

# ESPN display name per abbreviation (matches schedule feeds exactly).
ESPN_NAME = {
    "ATL": "Atlanta Hawks", "BOS": "Boston Celtics", "BKN": "Brooklyn Nets",
    "CHA": "Charlotte Hornets", "CHI": "Chicago Bulls", "CLE": "Cleveland Cavaliers",
    "DAL": "Dallas Mavericks", "DEN": "Denver Nuggets", "DET": "Detroit Pistons",
    "GSW": "Golden State Warriors", "HOU": "Houston Rockets", "IND": "Indiana Pacers",
    "LAC": "LA Clippers", "LAL": "Los Angeles Lakers", "MEM": "Memphis Grizzlies",
    "MIA": "Miami Heat", "MIL": "Milwaukee Bucks", "MIN": "Minnesota Timberwolves",
    "NOP": "New Orleans Pelicans", "NYK": "New York Knicks", "OKC": "Oklahoma City Thunder",
    "ORL": "Orlando Magic", "PHI": "Philadelphia 76ers", "PHX": "Phoenix Suns",
    "POR": "Portland Trail Blazers", "SAC": "Sacramento Kings", "SAS": "San Antonio Spurs",
    "TOR": "Toronto Raptors", "UTA": "Utah Jazz", "WAS": "Washington Wizards",
}

# Rows re-checked this session against the arena's Wikipedia infobox
# (fetched 2026-12-26). Value = (lat, lon, wikipedia article title).
CHECKED = {
    "LAC": (33.9451, -118.3431, "Intuit_Dome"),          # corrected: was 33.933
    "IND": (39.76389, -86.15556, "Gainbridge_Fieldhouse"),
    "ORL": (28.53917, -81.38361, "Kia_Center"),
    "HOU": (29.75083, -95.36222, "Toyota_Center"),
    "MIN": (44.97944, -93.27611, "Target_Center"),
    "POR": (45.53167, -122.66667, "Moda_Center"),
    "NOP": (29.94889, -90.08194, "Smoothie_King_Center"),
    "PHI": (39.90111, -75.17194, "Xfinity_Mobile_Arena"),  # formerly Wells Fargo Center
}


def main() -> None:
    data = json.loads(SRC.read_text(encoding="utf-8"))
    rows = []
    for abbr, espn in ESPN_NAME.items():
        rec = data[abbr]
        if abbr in CHECKED:
            lat, lon, article = CHECKED[abbr]
            status = "VERIFIED_WIKIPEDIA_2026-12-26"
            source = f"https://en.wikipedia.org/wiki/{article}"
        else:
            lat, lon = rec["lat"], rec["lon"]
            status = "UNVERIFIED_ROUNDED_COMPILED_2025-12-25"
            source = "https://en.wikipedia.org/wiki/List_of_NBA_arenas"
        rows.append({"team": espn, "abbr": abbr, "lat": lat, "lon": lon,
                     "arena": rec["arena"], "source_url": source, "status": status})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

"""Regression: the pipeline's arena table must cover every official NBA team
name used by the schedule feeds, and travel miles must be non-zero for real
NBA matchups (the old CSV held non-NBA placeholders, so every value was 0.0).
"""
import csv
import glob
import json
from pathlib import Path

from savehumanity.sports_data import arena_travel_miles, load_arena_coords

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "arena_coordinates.csv"


def _schedule_nba_team_names() -> set[str]:
    names = set()
    for f in glob.glob(str(ROOT / "data" / "feeds" / "schedule_NBA_*.json")):
        for g in json.loads(Path(f).read_text(encoding="utf-8")).get("games", []):
            for side in ("home", "away"):
                names.add(g[side]["team"])
    return names


def test_csv_has_30_nba_rows_with_provenance():
    with CSV_PATH.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 30
    for r in rows:
        assert r["source_url"].startswith("https://"), r
        assert r["status"], r
        assert -90 <= float(r["lat"]) <= 90 and -180 <= float(r["lon"]) <= 180


def test_every_schedule_team_is_covered():
    coords = load_arena_coords(CSV_PATH)
    missing = _schedule_nba_team_names() - set(coords)
    assert not missing, f"schedule team names missing from arena table: {missing}"


def test_travel_is_nonzero_for_real_matchups():
    coords = load_arena_coords(CSV_PATH)
    # Boston -> Los Angeles (Lakers) is ~2,600 statute miles great-circle.
    miles = arena_travel_miles("Boston Celtics", "Los Angeles Lakers", coords)
    assert 2400 < miles < 2800, miles
    # Same metro: LA Clippers (Inglewood) vs Lakers (downtown LA) ~ 10-15 miles.
    local = arena_travel_miles("LA Clippers", "Los Angeles Lakers", coords)
    assert 5 < local < 20, local


def test_intuit_dome_pin_matches_wikipedia():
    coords = load_arena_coords(CSV_PATH)
    lat, lon = coords["LA Clippers"]
    assert abs(lat - 33.9451) < 1e-4 and abs(lon + 118.3431) < 1e-4

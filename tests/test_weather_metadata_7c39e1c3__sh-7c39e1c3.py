"""Offline regression tests for the isolated weather metadata evidence pack.

All database rows in this file are synthetic fixtures, not trading evidence.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path

import pytest

from savehumanity_7c39e1c3.weather_metadata__sh7c39e1c3 import (
    build_snapshot,
    load_registry,
    main,
    normalize_place,
    parse_temperature_title,
    parse_weather_title,
    resolve_city,
)

ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = ROOT / "savehumanity_7c39e1c3" / "weather_station_registry__sh7c39e1c3.json"


def _make_db(path: Path, extra_rows=()) -> Path:
    conn = sqlite3.connect(path)
    conn.execute(
        "CREATE TABLE markets ("
        "ticker TEXT PRIMARY KEY, series_ticker TEXT, title TEXT, category TEXT, "
        "source TEXT, retrieved_at REAL)"
    )
    rows = [
        ("KXHIGHNY-26DEC26-T88", "KXHIGHNY",
         "Will the maximum temperature in New York on Dec 26, 2026 be 88° or above?",
         "Weather", "kalshi_demo", 100.0),
        ("KXHIGHNY-26DEC26-B88.95", "KXHIGHNY",
         "Will the maximum temperature in New York on Dec 26, 2026 be between 88° and 89.9°, inclusive?",
         "Weather", "kalshi_demo", 101.0),
        ("KXRAINNYCM-27JAN-1", "KXRAINNYCM", "Rain in NYC in Jan 2027?",
         "Other", "kalshi_demo", 102.0),
        ("KXRAINCRJTT-27JAN-1", "KXRAINCRJTT", "Rain in Tokyo in Jan 2027?",
         "Other", "kalshi_demo", 103.0),
        ("KXRAINSHARD2-NYC", "KXRAINSHARD2", "Will it rain in New York City on Dec 27, 2026?",
         "Other", "kalshi_demo", 104.0),
        ("KXRAINSHARD2-TYO", "KXRAINSHARD2", "Will it rain in Tokyo on Dec 27, 2026?",
         "Other", "kalshi_demo", 105.0),
        ("KXRAINPHILM-DEC", "KXRAINPHILM", "Rain in Philadelphia in Dec 2026?",
         "Other", "kalshi_demo", 106.0),
        ("KXRAINPHILM-JAN", "KXRAINPHILM", "Rain in Philadelphia in Jan 2027?",
         "Other", "kalshi_demo", 107.0),
        ("KXNBAGAME-TEST", "KXNBAGAME", "NBA test market", "NBA", "kalshi_demo", 108.0),
    ]
    conn.executemany("INSERT INTO markets VALUES (?,?,?,?,?,?)", list(rows) + list(extra_rows))
    conn.commit()
    conn.close()
    return path


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_parse_observed_temperature_and_rain_forms():
    temperature = parse_weather_title(
        "Will the minimum temperature in São Paulo on Dec 26, 2026 be -1° or below?"
    )
    assert temperature == {
        "metric": "minimum_temperature", "city": "São Paulo", "period": "Dec 26, 2026"
    }
    assert parse_temperature_title(
        "Will the maximum temperature in New York on Dec 26, 2026 be 88° or above?"
    )["metric"] == "maximum_temperature"
    assert parse_weather_title("Rain in NYC in Jan 2027?")["metric"] == "rain"
    assert parse_weather_title("How much will it rain in Napa in January 2027?")["metric"] == "rain_amount"
    assert parse_weather_title("Will it rain in Tokyo on Dec 27, 2026?")["period"] == "Dec 27, 2026"
    assert parse_weather_title("Wind in Tokyo?") is None
    assert parse_temperature_title("Rain in NYC in Jan 2027?") is None


def test_registry_aliases_are_explicit_and_official():
    registry = load_registry(REGISTRY_PATH)
    assert len(registry["stations"]) == 8
    assert resolve_city("  new   york ", registry)["station_id"] == "KNYC"
    assert resolve_city("New York City", registry)["station_id"] == "KNYC"
    assert resolve_city("São Paulo", registry) is None
    assert normalize_place("São Paulo") == "sao paulo"
    for station in registry["stations"]:
        assert station["source_url"].startswith(
            f"https://api.weather.gov/stations/{station['station_id']}"
        )
        assert station["verification"] == "official_nws_station_metadata"


def test_snapshot_is_read_only_and_splits_multi_city_series(tmp_path):
    db = _make_db(tmp_path / "fixture.db")
    before = _digest(db)
    registry = load_registry(REGISTRY_PATH)
    snapshot = build_snapshot(db, registry, generated_at="2026-12-26T00:00:00Z")
    assert _digest(db) == before
    assert snapshot["source"]["read_only"] is True
    assert snapshot["summary"]["weather_market_rows"] == 8
    assert snapshot["summary"]["weather_series"] == 5
    assert snapshot["summary"]["unparsed_market_rows"] == 0
    hard = [g for g in snapshot["groups"] if g["series_ticker"] == "KXRAINSHARD2"]
    assert len(hard) == 2
    assert all(g["series_spans_multiple_cities"] for g in hard)
    assert all(g["mapping_status"] != "AMBIGUOUS_MARKET_METADATA" for g in hard)
    nyc = next(g for g in hard if g["city"] == "New York City")
    tokyo = next(g for g in hard if g["city"] == "Tokyo")
    assert nyc["station_id"] == "KNYC"
    assert tokyo["station_id"] is None
    phil = [g for g in snapshot["groups"] if g["series_ticker"] == "KXRAINPHILM"]
    assert {g["period"] for g in phil} == {"Dec 2026", "Jan 2027"}


def test_unsupported_title_fails_closed(tmp_path):
    db = _make_db(tmp_path / "fixture.db", extra_rows=[
        ("KXWINDTEST", "KXWINDTEST", "Wind in Tokyo?", "Weather", "kalshi_demo", 109.0),
    ])
    snapshot = build_snapshot(db, load_registry(REGISTRY_PATH))
    unsupported = [g for g in snapshot["groups"] if g["mapping_status"] == "UNSUPPORTED_WEATHER_TITLE"]
    assert len(unsupported) == 1
    assert unsupported[0]["station_id"] is None
    assert snapshot["summary"]["unparsed_market_rows"] == 1


def test_cli_writes_only_session_local_artifacts(tmp_path):
    db = _make_db(tmp_path / "fixture.db")
    before = _digest(db)
    output = tmp_path / "snapshot.json"
    report = tmp_path / "report.md"
    result = main([
        "--db", str(db), "--registry", str(REGISTRY_PATH),
        "--output", str(output), "--report", str(report),
        "--generated-at", "2026-12-26T00:00:00Z",
    ])
    assert result == 0
    assert _digest(db) == before
    payload = json.loads(output.read_text(encoding="utf-8"))
    assert payload["generated_at"] == "2026-12-26T00:00:00Z"
    assert payload["source"]["read_only"] is True
    text = report.read_text(encoding="utf-8")
    assert "Flagged for Review" in text
    assert "Questions that would most improve" in text
    assert "KNYC" in text


def test_cli_refuses_to_overwrite_protected_database(tmp_path):
    db = _make_db(tmp_path / "fixture.db")
    before = _digest(db)
    with pytest.raises(SystemExit):
        main([
            "--db", str(db), "--registry", str(REGISTRY_PATH),
            "--output", str(db), "--report", str(tmp_path / "report.md"),
        ])
    assert _digest(db) == before


def test_duplicate_alias_is_rejected(tmp_path):
    registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    registry["stations"].append(dict(registry["stations"][0], station_id="KXXX"))
    # Keep the source endpoint internally consistent while introducing a
    # duplicate alias; validation must reject the ambiguous registry.
    registry["stations"][-1]["source_url"] = "https://api.weather.gov/stations/KXXX"
    path = tmp_path / "bad-registry.json"
    path.write_text(json.dumps(registry), encoding="utf-8")
    with pytest.raises(ValueError, match="ambiguous registry alias"):
        load_registry(path)

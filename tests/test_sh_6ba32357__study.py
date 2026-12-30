"""Unit tests for sh_6ba32357 read-only Time×Price, Weather & Ledger study."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.sh_6ba32357__time_price_weather_study import (
    DB_PATH,
    OUT_JSON,
    OUT_MD,
    RESOLUTIONS_PATH,
    WEATHER_FCST_PATH,
    WEATHER_OBS_PATH,
    analyze_db,
    analyze_resolutions,
    analyze_weather_archives,
)


def test_ledger_chain_has_zero_breaks() -> None:
    res = analyze_db(DB_PATH)
    audit = res["ledger_audit"]
    assert audit["total_entries"] > 0
    assert audit["chain_links_broken"] == 0
    assert audit["chain_links_ok"] == audit["total_entries"] - 1


def test_resolutions_and_weather_archives_parse() -> None:
    res = analyze_resolutions(RESOLUTIONS_PATH)
    assert res["total_resolutions"] > 0
    assert sum(res["result_counts"].values()) == res["total_resolutions"]

    wa = analyze_weather_archives(WEATHER_OBS_PATH, WEATHER_FCST_PATH)
    assert wa["observations"]["total"] == wa["observations"]["ok_true"] + wa["observations"]["ok_false"]
    assert wa["forecasts"]["total"] == wa["forecasts"]["ok_true"] + wa["forecasts"]["ok_false"]


def test_outputs_exist_and_are_consistent() -> None:
    assert OUT_JSON.exists()
    assert OUT_MD.exists()
    payload = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    assert payload["price_moves"]["total"] > 0
    assert len(payload["validation_gates"]) >= 10
    md = OUT_MD.read_text(encoding="utf-8")
    assert "Time×Price Microstructure" in md
    assert "Flagged for Review" in md

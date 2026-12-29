"""Offline tests for session-scoped read-only research audit helpers."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from core_identity_sh24f09b77 import build_results_feed  # noqa: E402


def _load(script: str):
    path = ROOT / "scripts" / script
    spec = importlib.util.spec_from_file_location("sh24f09b77_" + path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _event(event_id, league, home, away):
    return {
        "event_id": event_id, "league": league, "date": "2026-12-27T18:00:00Z",
        "status": "STATUS_FINAL",
        "home": {"abbr": home, "score": "24", "linescores": [24.0], "winner": True},
        "away": {"abbr": away, "score": "20", "linescores": [20.0], "winner": False},
    }


def test_league_audit_supports_external_snapshot_without_mutation(tmp_path):
    module = _load("league_identity_audit__sh24f09b77.py")
    events = [_event("NFL-1", "NFL", "DEN", "BUF"),
              _event("NBA-1", "NBA", "BOS", "NYK")]
    original = [dict(row, league="NBA") for row in build_results_feed(events)]
    source = tmp_path / "snapshot.json"
    source.write_text(json.dumps({"generated_at": "2026-12-29T00:00:00Z",
                                  "sports_events": events, "results_feed": original}))
    before = hashlib.sha256(source.read_bytes()).hexdigest()

    report, corrected = module.audit(source)

    assert report["summary"]["source_path"] == str(source)
    assert report["summary"]["league_mismatch_count"] == 1
    assert report["summary"]["mislabeled_actual_league_counts"] == {"NFL": 1}
    assert [r["league"] for r in corrected["results_feed"]] == ["NFL", "NBA"]
    assert report["summary"]["source_unchanged"] is True
    assert hashlib.sha256(source.read_bytes()).hexdigest() == before


@pytest.mark.parametrize("bid,ask,expected", [
    (0.0, 0.5, "valid_two_sided_shape"),
    (0.4, 0.4, "valid_two_sided_shape"),
    (0.0, 0.0, "no_positive_ask"),
    (0.2, 1.0, "ask_at_or_above_one"),
    (0.5, 0.4, "crossed"),
    (None, 0.4, "one_sided_or_nonnumeric"),
    (None, None, "both_missing_or_nonnumeric"),
    (-0.1, 0.4, "out_of_range"),
])
def test_market_book_shape_classification(bid, ask, expected):
    module = _load("market_book_audit__sh24f09b77.py")
    assert module.book_shape({"yes_bid": bid, "yes_ask": ask}) == expected


def test_market_event_date_and_close_parsing_fail_closed():
    module = _load("market_book_audit__sh24f09b77.py")
    assert module.event_date_valid("KXNBAGAME", "KXNBAGAME-26DEC29MILOKC")
    assert not module.event_date_valid("KXNFLGAME", "KXNBAGAME-26DEC29MILOKC")
    assert not module.event_date_valid("KXNBAGAME", "KXNBAGAME-26FEB30MILOKC")
    assert not module.event_date_valid("KXNBAGAME", "KXNBAGAME-26XXX29MILOKC")
    expected = datetime(2026, 12, 29, 2, tzinfo=timezone.utc).timestamp()
    assert module.close_epoch("2026-12-29T02:00:00Z") == expected
    assert module.close_epoch("2026-12-29T02:00:00") is None
    assert module.close_epoch(None) is None


def test_simulation_full_and_numeric_duplicate_keys_are_distinct():
    module = _load("simulation_duplicate_audit__sh24f09b77.py")
    rows = [
        {"id": 1, "ts": 1.0, "game_id": "G", "n_sims": 100, "value": 0.5, "notes": "a"},
        {"id": 2, "ts": 2.0, "game_id": "G", "n_sims": 100, "value": 0.5, "notes": "a"},
        {"id": 3, "ts": 3.0, "game_id": "G", "n_sims": 100, "value": 0.5, "notes": "b"},
    ]
    full, _ = module.duplicate_stats(rows, ("game_id", "n_sims", "value", "notes"))
    numeric, _ = module.duplicate_stats(rows, ("game_id", "n_sims", "value"))
    assert full["distinct_payloads"] == 2
    assert full["duplicate_groups"] == 1
    assert full["excess_rows"] == 1
    assert numeric["distinct_payloads"] == 1
    assert numeric["duplicate_groups"] == 1
    assert numeric["excess_rows"] == 2

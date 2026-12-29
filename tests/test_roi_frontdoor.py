"""Tests for savehumanity.roi (ROI front door: ROI.md + reproducibility gate).

Runs against the committed DB (no network, no credentials, read-only) plus a
synthetic-check path that proves the drift gate actually fails.
"""
from __future__ import annotations

import json
import sqlite3
import tempfile
from pathlib import Path

import pytest

from savehumanity import roi as front_door

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "savehumanity.db"
FINALS = ROOT / "data" / "savehumanity.sqlite3"
ROI_MD = ROOT / "ROI.md"
MANIFEST = ROOT / "data" / "roi" / "frontdoor_manifest.json"


def test_recorded_trades_consistent_with_db():
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        total = conn.execute("SELECT COUNT(*) FROM trades WHERE source='kalshi_demo'").fetchone()[0]
    finally:
        conn.close()
    recorded = front_door.recorded_trades(DB)
    assert recorded["n_closed"] + recorded["n_open"] == total
    assert recorded["n_closed"] >= 1
    assert recorded["cost_usd"] > 0
    assert recorded["roi"] == pytest.approx(recorded["pnl_usd"] / recorded["cost_usd"], abs=5e-4)


def test_payload_totals_inputs_agree():
    with tempfile.TemporaryDirectory() as td:
        payload = front_door.build_payload(DB, FINALS, Path(td) / "ds")
        t = payload["totals"]
        assert t["n"] > 0 and t["wins"] > 0
        assert payload["cross_check"]["agrees"] is True or abs(payload["cross_check"]["delta_pp"]) <= 1.0
        assert payload["snapshot_rows"] > t["n"]  # storage is bigger than settled


def test_roi_md_is_deterministic_modulo_stamp():
    with tempfile.TemporaryDirectory() as td:
        p1 = front_door.build_payload(DB, FINALS, Path(td) / "ds")
        t1 = front_door.render_roi_md(p1)
        p2 = front_door.build_payload(DB, FINALS, Path(td) / "ds2")
        t2 = front_door.render_roi_md(p2)
    strip = lambda s: "\n".join(l for l in s.splitlines()
                               if not any(m in l for m in front_door.VOLATILE_MARKERS))
    assert strip(t1) == strip(t2)


def test_check_passes_on_committed_artifacts():
    with tempfile.TemporaryDirectory() as td:
        rc = front_door.check(DB, FINALS, Path(td) / "ds", ROI_MD, MANIFEST)
        assert rc == 0


def test_check_fails_on_tampered_manifest():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        bad_roi = tmp / "ROI.md"
        bad_manifest = tmp / "manifest.json"
        bad_roi.write_text(ROI_MD.read_text())
        bad_manifest.write_text(json.dumps({"roi_md_body_sha256": "0" * 64,
                                             "signal_roi_input_fingerprint": "0" * 64,
                                             "signal_roi_result_fingerprint": "0" * 64,
                                             "snapshot_sha256": "0" * 64}))
        rc = front_door.check(DB, FINALS, tmp / "ds", bad_roi, bad_manifest)
        assert rc == 1


def test_roi_md_contains_top_tables():
    text = ROI_MD.read_text()
    for needle in ("# ROI — best signals by ROI", "R1", "R2", "R3", "R4",
                   "Best signals by ROI", "Best strategies by ROI",
                   "Best gate configurations by ROI",
                   "Worst individual signals by ROI",
                   "How to reproduce", "Provenance"):
        assert needle in text, needle

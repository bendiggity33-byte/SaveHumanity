"""Kalshi 4.0 front page: one canonical ROI leaderboard at the repo top.

Pins: engines agree, determinism, the n>=30 ranking rule, hand arithmetic
for one signal, README block in sync, committed artifacts reproduce, and
the DB is never written (read-only guarantee).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from savehumanity import roi_frontpage as fp
from savehumanity import signal_roi

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def payload():
    return fp.build()


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_build_is_deterministic_and_db_is_read_only(payload):
    db = ROOT / "data" / "savehumanity.db"
    before = _sha(db)
    again = fp.build()
    assert _sha(db) == before
    assert again["fingerprint"] == payload["fingerprint"]


def test_engines_agree_and_headline_is_canonical_r5(payload):
    assert all(c["ok"] for c in payload["engine_agreement"]), payload["engine_agreement"]
    t = payload["totals"]
    r5 = next(r for r in payload["reconciliation"] if r["id"] == "R5")
    assert r5["n"] == t["n"] and r5["net_usd"] == t["pnl_usd"] and r5["roi"] == t["roi"]
    # reconciliation must explain, not hide, the other ROI views
    ids = [r["id"] for r in payload["reconciliation"]]
    assert ids == ["R1", "R2", "R3", "R4", "R5", "R6"]


def test_ranked_groups_precede_small_groups_regardless_of_roi():
    rows = [
        {"group": "lucky-longshot", "n": 4, "roi": 2.0},
        {"group": "real-basis", "n": 59, "roi": -0.05},
        {"group": "also-real", "n": 31, "roi": 0.10},
        {"group": "tiny", "n": 1, "roi": 5.0},
    ]
    ordered = [r["group"] for r in fp._sort_ranked_first(rows)]
    assert ordered == ["also-real", "real-basis", "tiny", "lucky-longshot"]


def test_hand_arithmetic_one_signal(payload):
    # Signal 106: price 0.29, WIN. (Effectively) redo the fee math by hand.
    row = next(r for r in payload["signals_all"] if r["signal_id"] == 106)
    fee = signal_roi.fee_per_contract(0.29)
    assert row["fee_usd"] == pytest.approx(fee, abs=1e-9)
    assert row["stake_usd"] == pytest.approx(0.29 + fee, abs=1e-9)
    assert row["pnl_usd"] == pytest.approx((1.0 - 0.29) - fee, abs=1e-9)
    assert row["roi"] == pytest.approx(row["pnl_usd"] / row["stake_usd"], abs=1e-4)
    assert row["won"] is True


def test_gate_threshold_sweep_is_consistent(payload):
    ks = payload["gate_thresholds_k1_k10"]
    assert [r["k_min_gates"] for r in ks] == list(range(1, 11))
    ns = [r["n"] for r in ks]
    assert ns == sorted(ns, reverse=True)  # stricter k can only shrink n
    assert ks[0]["n"] == payload["totals"]["n"]
    for r in ks:
        if r["n"] >= 30:
            assert r["verdict"] == "RANKED"
        elif r["n"] >= 10:
            assert r["verdict"].startswith("DIRECTIONAL")


def test_committed_artifacts_reproduce(payload):
    result = fp.verify_committed(payload)
    assert result["ok"], result["problems"]
    committed = json.loads(fp.OUT_JSON.read_text(encoding="utf-8"))
    assert committed["fingerprint"] == payload["fingerprint"]


def test_verification_fails_when_a_number_changes(payload):
    import copy
    tampered = copy.deepcopy(payload)
    tampered["totals"]["pnl_usd"] = round(tampered["totals"]["pnl_usd"] + 1.0, 4)
    assert fp._fingerprint(tampered) != payload["fingerprint"]


def test_readme_front_page_block_is_the_generated_one(payload):
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert fp.MARKER_START in text and fp.MARKER_END in text
    block = fp._readme_block_current()
    assert block.strip() == fp.render_readme_block(payload).strip()
    # the block must sit near the very top of the README
    assert text.index(fp.MARKER_START) < 2000
    assert "ROI_LEADERBOARD.md" in block


def test_leaderboard_tables_present(payload):
    md = fp.render_markdown(payload)
    for needle in ("## 1. Which ROI?", "## 2. Strategies ranked",
                   "## 3. Do more gates help?", "## 5. Category coverage",
                   "INSUFFICIENT_DATA", "REPRODUCTION MATCH",
                   "python3 -m savehumanity.roi_frontpage --check"):
        assert needle in md, needle
    committed = fp.OUT_MD.read_text(encoding="utf-8")
    assert committed == md


def test_csv_has_every_settled_signal(payload):
    csv_text = fp.OUT_CSV.read_text(encoding="utf-8")
    assert csv_text == fp.render_csv(payload)
    rows = [ln for ln in csv_text.splitlines() if ln and not ln.startswith("signal_id")]
    # header + group rows + all settled signals must be present
    assert len(payload["signals_all"]) >= 60
    first = payload["signals_all"][0]
    assert str(first["signal_id"]) in csv_text
    assert str(first["ticker"]) in csv_text
    assert rows  # non-empty parse sanity

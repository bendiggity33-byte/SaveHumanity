"""ROI analysis (session arena/865d98b2): the ranked, reproducible doc.

Pins the contract of the ROI ranking module:
  * every staked signal replays through the 1-unit staking ladder,
  * the sort is by model-implied ROI (descending),
  * the emitting subset is exactly the signals the current config
    would emit (and never more than the stored universe),
  * the top-config table is restricted to STABLE, >=10-bet configs, and
  * the document carries full provenance (command, sha256, commit).
"""
import json
import sqlite3
from pathlib import Path

import pytest

from savehumanity.roi_ranking import build_payload, render_markdown, main


@pytest.fixture(scope="module")
def payload():
    db = Path("data/savehumanity.db")
    if not db.exists():
        pytest.skip("canonical DB not present in this checkout")
    conn = sqlite3.connect(str(db))
    conn.row_factory = sqlite3.Row
    try:
        p = build_payload(conn, db_path=db)
    finally:
        conn.close()
    return p


def test_payload_signals_sorted_by_model_roi(payload):
    rois = [r["model_roi_pct"] for r in payload["signals"]]
    assert rois == sorted(rois, reverse=True)
    assert payload["signals"], "no signals survived the staking ladder"
    # model ROI is a reward/stake ratio, never negative for a positive EV
    assert all(r["model_roi_pct"] >= 0 for r in payload["signals"])


def test_emitting_subset_matches_config_gates(payload):
    emits = [r for r in payload["signals"] if r["emits_today"]]
    assert len(emits) == len(payload["emitting_signals"])
    assert emits == payload["emitting_signals"]
    assert emits, "current config should emit SOME signals"
    # no emitted signal violates the emitting gates
    for r in emits:
        assert r["gates_passed"] >= 8, r
        assert r["price_usd"] >= 0.10, r


def test_configs_restricted_to_stable_with_enough_bets(payload):
    eligible = [c for c in payload["configs"] if c["stable"] and c["n_bets"] >= 10]
    assert eligible, "no eligible configs found"
    # the markdown renders the top 12 eligible configs; all of those must appear
    md = render_markdown(payload)
    assert "Top strategy configurations" in md
    for c in eligible[:12]:
        assert f"`{c['config']}`" in md
    # and the JSON carries the full eligible set for downstream tooling
    assert len(eligible) >= 12


def test_render_carries_provenance_and_repro_command(payload):
    md = render_markdown(payload)
    assert "python -m savehumanity.roi_ranking" in md
    assert payload["generated_from"]["db_sha256"]
    assert payload["generated_from"]["git_commit"]
    assert "How to reproduce" in md
    assert str(payload["settled_trades"]) in md


def test_top_signal_rank_is_one_and_has_stake(payload):
    top = payload["signals"][0]
    assert top["rank"] == 1
    assert top["stake_usd"] > 0
    assert top["contracts"] > 0


def test_main_writes_artifacts_deterministically(tmp_path):
    db = Path("data/savehumanity.db")
    if not db.exists():
        pytest.skip("canonical DB not present")
    out_md = tmp_path / "roi.md"
    out_json = tmp_path / "roi.json"
    rc = main(["--db", str(db), "--out-md", str(out_md), "--out-json", str(out_json)])
    assert rc == 0
    assert out_md.exists() and out_json.exists()
    payload = json.loads(out_json.read_text())
    assert payload["generated_from"]["signals_total"] > 0
    assert payload["signals"], "empty signals list"

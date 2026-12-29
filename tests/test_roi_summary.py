"""Tests for savehumanity/roi_summary.py (session arena/b91ce7fa-savehumanity).

The canonical ROI front door must stay simple AND reproducible:

* the two imported engines (1-contract ``signal_roi`` and the staking-ladder
  replay) must agree on the 1-contract net total;
* the signal ranking must be a total order by realized ROI (ties by id);
* the CSV ranking must sum back to the headline totals;
* the fingerprint must be stable across rebuilds (numbers only — a price-tick
  ingestion must not break it) and ``--check`` must FAIL when a committed
  artifact is tampered with;
* building must never write to the database (read-only contract);
* the README ROI block splice must be idempotent.
"""
from __future__ import annotations

import csv
import hashlib
import io
from pathlib import Path

import pytest

from savehumanity import roi_summary as rs
from savehumanity import signal_roi

DB = rs.DEFAULT_DB
pytestmark = pytest.mark.skipif(not DB.exists(), reason="canonical DB not committed")


@pytest.fixture(scope="module")
def summary():
    return rs.build_summary()


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_build_never_writes_db():
    before = _sha(DB)
    rs.build_summary()
    assert _sha(DB) == before


def test_fingerprint_stable_across_rebuild(summary):
    again = rs.build_summary()
    assert again["fingerprint"] == summary["fingerprint"]
    assert len(summary["fingerprint"]) == 64


def test_engines_agree_on_one_contract_net(summary):
    assert abs(summary["engines_agree_one_contract_net_usd"]
               - round(summary["one_contract"]["pnl_usd"], 2)) <= 0.005


def test_ranking_is_roi_descending_tie_by_id(summary):
    rows = summary["signals_ranked"]
    assert rows, "expected resolved signals in the committed DB"
    keys = [(-r["one_contract_roi"], r["signal_id"]) for r in rows]
    assert keys == sorted(keys)


def test_csv_sums_back_to_headline(summary):
    text = rs.render_signals_csv(summary)
    parsed = list(csv.DictReader(io.StringIO(text)))
    assert len(parsed) == summary["universe"]["resolved"]
    total_net = sum(float(r["one_contract_net_usd"]) for r in parsed)
    assert abs(total_net - summary["one_contract"]["pnl_usd"]) < 0.02
    assert [int(r["rank"]) for r in parsed] == list(range(1, len(parsed) + 1))


def test_first_row_hand_arithmetic(summary):
    r = summary["signals_ranked"][0]
    fee = signal_roi.fee_per_contract(float(r["price_usd"]))
    expected = ((1.0 - r["price_usd"] - fee) if r["won"]
                else (-r["price_usd"] - fee))
    assert abs(expected - r["one_contract_net_usd"]) < 0.0115
    # signal_roi rounds per-signal ROI to 4dp in its payload
    assert abs(r["one_contract_roi"]
               - r["one_contract_net_usd"] / (r["price_usd"] + fee)) < 5e-5


def test_report_has_the_simple_tables(summary):
    md = rs.render_report(summary)
    for needle in ("# ROI — simple, ranked, reproducible",
                   "Headline table",
                   "Best signals by ROI",
                   "Best strategies by ROI",
                   "Reproduce these exact numbers",
                   summary["fingerprint"]):
        assert needle in md
    # best signal appears in the Top-15 table
    assert f"#{summary['signals_ranked'][0]['signal_id']}" in md


def test_readme_splice_is_idempotent(summary):
    block = rs.render_readme_block(summary)
    once = rs.splice_readme("# Title\n\nbody\n", block)
    twice = rs.splice_readme(once, block)
    assert once == twice
    assert once.count(rs.BEGIN_MARKER) == 1
    assert once.count(rs.END_MARKER) == 1
    assert "ROI — the answer first" in block


def test_check_detects_tampered_artifact(summary, tmp_path):
    report = tmp_path / "ROI.md"
    js = tmp_path / "roi_summary_latest.json"
    csvp = tmp_path / "roi_summary_signals.csv"
    readme = tmp_path / "README.md"
    readme.write_text("# T\n\n## 2026-12-29 session arena/214a4f89\nbody\n",
                      encoding="utf-8")
    rs.write_outputs(summary, report_path=report, json_path=js,
                     csv_path=csvp, readme_path=readme)
    assert rs.check_outputs(summary, report_path=report, json_path=js,
                            csv_path=csvp, readme_path=readme) == []

    report.write_text(report.read_text(encoding="utf-8") + "\nhacked\n",
                      encoding="utf-8")
    problems = rs.check_outputs(summary, report_path=report, json_path=js,
                                csv_path=csvp, readme_path=readme)
    assert problems and any("markdown" in p for p in problems)


def test_committed_artifacts_reproduce():
    """The committed README block + reports/ROI.md must match a recompute."""
    summary = rs.build_summary()
    assert rs.check_outputs(summary) == []

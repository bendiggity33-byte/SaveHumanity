"""Tests for savehumanity/roi_glance__kalshi4.py (the ROI tables at the top of the repo).

What is verified:

* the top-of-README block is generated from the committed payload and matches it
  (``--check`` passes on the committed repo; a stale README fails);
* the tables sit at the very beginning of the README, before any other section;
* the splice is idempotent and replaces an old block without touching the rest;
* a hand-built payload renders the exact numbers that were put in (no silent
  recomputation, no rounding drift, pipes escaped so tables never break).
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from savehumanity import roi_glance__kalshi4 as g

ROOT = Path(__file__).resolve().parent.parent


def _payload() -> dict:
    return json.loads((ROOT / "data" / "roi" / "signal_roi_latest.json").read_text(encoding="utf-8"))


def _tiny_payload() -> dict:
    """A minimal payload with values we can read back exactly."""
    strat = {"rank": 1, "group": "STRAT|pipe", "n": 40, "wins": 25, "losses": 15,
             "win_rate": 0.625, "win_rate_ci": [0.46, 0.76], "pnl_usd": 4.2, "roi": 0.1234,
             "p_value": 0.0123, "verdict": "RANKED (significant)", "significant_fdr": True,
             "rankable": True}
    sig = {"signal_id": 7, "ticker": "KXT-1", "side": "yes", "price_usd": 0.4,
           "gates_passed": 9, "gates_total": 10, "decision": "BET", "won": False,
           "pnl_usd": -0.4, "roi": -1.0, "resolution_source": "S1_kalshi_resolution"}
    empty = {"rank": 1, "group": "x", "n": 0, "wins": 0, "losses": 0, "win_rate": None,
             "win_rate_ci": None, "pnl_usd": 0.0, "roi": None, "p_value": None,
             "verdict": "NO EVIDENCE"}
    return {
        "generated_at": "2099-01-01T00:00:00Z",
        "totals": {"resolved": 40, "pending": 3, "excluded_synthetic": 2, "pnl_usd": 4.2,
                   "staked_usd": 33.6, "roi": 0.1234, "p_value": 0.0123, "n": 40,
                   "calibration": {"realized_win_rate": 0.625, "model_beat_market": True,
                                   "brier_model": 0.2, "brier_market": 0.21}},
        "rankings": {"strategies": [strat], "signals": [sig], "by_gate_count": [empty],
                     "by_price_band": [empty], "by_category": [strat], "by_decision": [strat]},
        "recommendations": [{"finding": "a|b finding", "proposal": "do x"}],
        "reproduce": {"result_fingerprint": "ab" * 32, "input_fingerprint": "cd" * 32},
    }


# ----------------------------------------------------------------- committed repo
def test_committed_readme_block_matches_payload():
    rc = g.main(["--check"])
    assert rc == 0, "README ROI block is stale — run: python3 -m savehumanity.roi_glance__kalshi4 --write"


def test_block_is_the_first_thing_after_the_title():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    lines = text.split("\n")
    assert lines[0].startswith("# "), "README must open with its H1 title"
    first_h2 = next(i for i, ln in enumerate(lines) if ln.startswith("## "))
    marker = next(i for i, ln in enumerate(lines) if ln.startswith(g.BEGIN.split(" (")[0]))
    assert marker < first_h2, "ROI tables must come before any other section"
    assert lines[first_h2].startswith("## ROI at a glance"), lines[first_h2]


def test_report_file_matches_block_in_readme():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    report = (ROOT / "reports" / "ROI_AT_A_GLANCE.md").read_text(encoding="utf-8").rstrip()
    assert report in readme


def test_committed_block_numbers_equal_payload_totals():
    p = _payload()
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    t = p["totals"]
    assert f"| {t['resolved']} | {t['pending']} |" in text
    assert g.pct(t["roi"]) in text
    assert g.usd(t["pnl_usd"]) in text


# ----------------------------------------------------------------- rendering
def test_render_is_deterministic():
    p = _tiny_payload()
    assert g.render(p) == g.render(p)


def test_render_reads_back_exact_numbers():
    md = g.render(_tiny_payload())
    # the book row: resolved, pending, excluded, P&L, staked, ROI, win rate, p, beat-market
    assert "| 40 | 3 | 2 | +$4.20 | $33.60 | +12.3% | 62.5% | 0.012 | YES" in md
    assert "| -$0.40 |" in md or "-$0.40" in md          # signal net P&L
    assert "-100.0%" in md                                 # signal ROI = -1.0
    assert "| 40 | 3 | 2 |" in md


def test_pipes_are_escaped_so_tables_do_not_break():
    md = g.render(_tiny_payload())
    assert "STRAT\\|pipe" in md
    assert "a\\|b finding" in md
    # every table row has the same number of cells as its header
    for block in md.split("\n\n"):
        rows = [ln for ln in block.split("\n") if ln.startswith("|")]
        if len(rows) >= 2:
            counts = {ln.replace("\\|", "").count("|") for ln in rows}
            assert len(counts) == 1, block


def test_no_nan_or_none_leaks_into_tables():
    md = g.render(_tiny_payload())
    assert "None" not in md and "nan" not in md.lower().replace("finance", "")


def test_empty_rankings_do_not_crash():
    p = _tiny_payload()
    p["rankings"]["strategies"] = []
    p["rankings"]["signals"] = []
    p["recommendations"] = []
    md = g.render(p)
    assert "## ROI at a glance" in md


# ----------------------------------------------------------------- splice
def test_splice_inserts_block_under_title_when_absent():
    blk = g.block("## ROI at a glance\n\nbody")
    out = g.splice("# Title\n\nIntro para.\n\n## Old\n", blk)
    assert out.startswith("# Title\n\n" + g.BEGIN)
    assert out.index(g.END) < out.index("Intro para.")


def test_splice_replaces_existing_block_and_is_idempotent():
    blk1 = g.block("## ROI at a glance\n\nv1")
    blk2 = g.block("## ROI at a glance\n\nv2")
    base = "# Title\n\n" + blk1 + "\n\n## Rest\n\nkeep me\n"
    out = g.splice(base, blk2)
    assert "v2" in out and "v1" not in out
    assert "keep me" in out
    assert g.splice(out, blk2) == out


def test_check_fails_on_stale_readme(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text("# T\n\nstale\n", encoding="utf-8")
    rc = g.main(["--readme", str(readme), "--check"])
    assert rc == 1


def test_write_then_check_round_trip(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text("# T\n\nold intro\n", encoding="utf-8")
    report = tmp_path / "ROI_AT_A_GLANCE.md"
    payload = tmp_path / "p.json"
    payload.write_text(json.dumps(_tiny_payload()), encoding="utf-8")
    assert g.main(["--payload", str(payload), "--readme", str(readme),
                   "--report", str(report), "--write"]) == 0
    assert g.main(["--payload", str(payload), "--readme", str(readme), "--check"]) == 0
    assert "old intro" in readme.read_text(encoding="utf-8")
    # a changed payload makes the committed copy stale
    p2 = _tiny_payload()
    p2["totals"]["resolved"] = 41
    payload.write_text(json.dumps(p2), encoding="utf-8")
    assert g.main(["--payload", str(payload), "--readme", str(readme), "--check"]) == 1

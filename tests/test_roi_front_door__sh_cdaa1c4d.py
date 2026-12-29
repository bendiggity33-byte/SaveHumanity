"""ROI front door (session sh_cdaa1c4d): ROI.md + README block from canonical payload.

These tests pin the presentation contract, not the ROI math (that is
``tests/test_roi_rank__sh214a4f89.py``): the front door must be a faithful,
deterministic render of ``data/roi/signal_roi_latest.json``, the README block
must sit at the top of the repo between its markers, the evidence-tier ordering
must survive rendering, and any drift must be detected by ``--check`` logic.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from savehumanity.roi_front_door import (
    MARKER_END,
    MARKER_START,
    apply_readme_block,
    check_files,
    extract_readme_block,
    render_front_door,
    render_readme_block,
)

ROOT = Path(__file__).resolve().parents[1]
PAYLOAD_PATH = ROOT / "data" / "roi" / "signal_roi_latest.json"
LADDER_PATH = ROOT / "data" / "roi_rankings__sh6cae3694.json"


def _group(group, rank, n, roi, verdict="RANKED (not significant)", **kw):
    row = {
        "group": group, "rank": rank, "n": n, "wins": n // 2, "losses": n - n // 2,
        "win_rate": 0.5, "win_rate_ci": [0.3, 0.7], "pnl_usd": roi * 10,
        "staked_usd": 10.0, "roi": roi, "p_value": 0.5, "q_value": 0.9,
        "verdict": verdict,
    }
    row.update(kw)
    return row


def _signal(sid, roi, pnl):
    return {
        "signal_id": sid, "ticker": f"KXTEST-{sid}", "decision": "BET",
        "gates_passed": 8, "gates_total": 10, "price_usd": 0.30,
        "won": pnl > 0, "pnl_usd": pnl, "roi": roi,
    }


def _payload():
    return {
        "generated_at": "2026-12-29T00:00:00Z",
        "module": "signal-roi-v1",
        "headline": "Across 10 signals, ROI is **-5.1%**.",
        "totals": {
            "resolved": 10, "pending": 4, "excluded_synthetic": 2,
            "excluded_lookahead": 0, "excluded_bad_data": 0,
            "signals_total": 16, "wins": 5, "losses": 5, "win_rate": 0.5,
            "win_rate_ci": [0.24, 0.76], "pnl_usd": -0.51, "staked_usd": 10.0,
            "roi": -0.051, "p_value": 0.65, "max_drawdown_usd": 1.2,
            "verdict": "RANKED (not significant)",
            "resolved_pct_of_eligible": 71.4,
            "calibration": {"n": 10, "realized_win_rate": 0.5,
                            "mean_market_prob": 0.48, "edge_vs_market": 0.02,
                            "brier_model": 0.20, "brier_market": 0.21,
                            "logloss_model": 0.60, "logloss_market": 0.61},
            "category_coverage": [
                {"category": "Weather", "signals": 0, "resolved": 0, "pending": 0,
                 "excluded": 0, "settled_markets_in_db": 40, "coverage_gap": "no signals"},
                {"category": "NBA", "signals": 16, "resolved": 10, "pending": 4,
                 "excluded": 2, "settled_markets_in_db": 30, "coverage_gap": "scored"},
            ],
        },
        "rankings": {
            # engine order: RANKED tier first, then hints — even a +900% hint
            # must render below the ranked row.
            "strategies": [
                _group("STRAT-A", 1, 40, -0.02),
                _group("STRAT-LUCKY", 2, 2, 9.0, verdict="NO EVIDENCE"),
            ],
            "by_decision": [_group("BET", 1, 10, 0.1, verdict="DIRECTIONAL (small n)")],
            "by_gate_count": [_group("9/10", 1, 10, 0.1, verdict="DIRECTIONAL (small n)")],
            "by_price_band": [_group("c. $0.30-0.50", 1, 10, 0.1,
                                     verdict="DIRECTIONAL (small n)")],
            "signals": [_signal(7, 2.0, 0.6)],
            "signals_worst": [_signal(3, -1.0, -0.3), _signal(4, -1.0, -0.9)],
        },
        "gate_diagnostics": [{
            "gate": "edge_ev", "n_passed": 6, "n_failed": 4,
            "passed": {"roi": 0.2}, "failed": {"roi": -0.3},
            "roi_edge_when_passed": 0.5, "note": "helpful",
        }],
        "recommendations": [{"rule": "sample_is_the_constraint",
                             "finding": "pending > resolved.",
                             "proposal": "collect more settlements.",
                             "evidence_strength": "structural",
                             "status": "PROPOSED (nothing changed)"}],
        "reproduce": {"input_fingerprint": "a" * 64, "result_fingerprint": "b" * 64},
        "db": {"sha256": "c" * 64},
    }


def test_render_is_deterministic_and_uses_payload_numbers():
    payload = _payload()
    first = render_front_door(payload)
    assert first == render_front_door(copy.deepcopy(payload))
    # numbers come from the payload, never hard-coded prose
    assert "-5.1%" in first and "Across 10 signals" in first
    assert "STRAT-A" in first and "STRAT-LUCKY" in first and "NO EVIDENCE" in first
    # engine ordering preserved: ranked strategy renders above the lucky hint
    assert first.index("STRAT-A") < first.index("STRAT-LUCKY")
    # scored category floats above the no-signals category
    assert first.index("`NBA`") < first.index("`Weather`")
    # worked fee rule is stated on the page
    assert "0.07" in first and "Pending" in first


def test_render_without_ladder_omits_ladder_row_but_stays_consistent():
    md = render_front_door(_payload(), ladder=None)
    assert "Ladder-stake replay" not in md
    assert "**This page (canonical)**" in md  # taxonomy still explains the canonical rule


def test_worst_signals_sorted_by_dollar_loss_in_render():
    md = render_front_door(_payload())
    section = md.split("Largest dollar losses:")[1]
    assert section.index("#4") < section.index("#3")  # -$0.90 before -$0.30


def test_readme_block_apply_is_idempotent_and_anchored():
    payload = _payload()
    block = render_readme_block(payload)
    assert block.startswith(MARKER_START) and block.endswith(MARKER_END)
    readme = "# Title\n\n> DEMO only. Never put real keys here.\n\n## Old log\n"
    once = apply_readme_block(readme, block)
    assert once.index(MARKER_START) < once.index("## Old log")
    assert once.index("Never put real keys here.") < once.index(MARKER_START)
    assert "# Title" in once and "## Old log" in once
    twice = apply_readme_block(once, block)
    assert twice == once  # regenerate twice == regenerate once
    assert extract_readme_block(twice) == block


def test_check_files_detects_drift(tmp_path):
    payload = _payload()
    out = tmp_path / "ROI.md"
    readme = tmp_path / "README.md"
    out.write_text(render_front_door(payload), encoding="utf-8")
    readme.write_text(
        apply_readme_block("# T\n\nNever put real keys here.\n",
                           render_readme_block(payload)),
        encoding="utf-8")
    assert check_files(payload, None, out, readme) == []

    out.write_text(out.read_text(encoding="utf-8") + "\nhand edit\n", encoding="utf-8")
    problems = check_files(payload, None, out, readme)
    assert problems and any("front door drift" in p for p in problems)

    # a changed payload number must also be caught against the old render
    out.write_text(render_front_door(payload), encoding="utf-8")
    changed = _payload()
    changed["totals"] = dict(changed["totals"], roi=0.99)
    problems = check_files(changed, None, out, readme)
    assert problems


def test_committed_front_door_matches_committed_payload():
    """Repo-integration gate: ROI.md/README at the top of the repo must be the
    render of the committed canonical payload (and ladder payload)."""
    payload = json.loads(PAYLOAD_PATH.read_text(encoding="utf-8"))
    ladder = json.loads(LADDER_PATH.read_text(encoding="utf-8")) \
        if LADDER_PATH.exists() else None
    expected_md = render_front_door(payload, ladder)
    committed = (ROOT / "ROI.md").read_text(encoding="utf-8")
    assert committed == expected_md, (
        "ROI.md drifted from data/roi/signal_roi_latest.json — run "
        "`python3 -m savehumanity.roi_front_door` and commit the result")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    block = extract_readme_block(readme)
    assert block == render_readme_block(payload, ladder), (
        "README ROI block drifted — run `python3 -m savehumanity.roi_front_door`")
    # the block really is at the beginning of the repository, before session logs
    assert readme.index(MARKER_START) < readme.index("session arena/214a4f89")


@pytest.mark.parametrize("rel", ["reports/ROI_BOTTOM_LINE.md",
                                 "reports/SIGNAL_ROI_RANKING.md",
                                 "data/roi/signal_roi_latest.csv"])
def test_linked_artefacts_exist(rel):
    assert (ROOT / rel).exists(), rel

"""Tests for the ROI front door (session arena/bd8d5c86-savehumanity).

The front door (``savehumanity/roi_simple__shbd8d5c86.py``) reads the three
published ROI payloads, cross-checks them, and renders clear tables at the
top of the README plus ``reports/ROI_SIMPLE.md``. These tests pin:

* hand-computed first-per-ticker de-duplication arithmetic;
* cross-check agreement *and* disagreement detection;
* fingerprint stability (wall-clock / input-file-hash changes are NOT drift);
* README block injection idempotence and tail preservation;
* write/check round-trip in tmp dirs only (never in-tree — see conftest);
* the committed artifacts reproducing from the committed payloads.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from savehumanity import roi_simple__shbd8d5c86 as rs
from savehumanity import roi_rank__sh6cae3694 as ladder

ROOT = Path(__file__).resolve().parents[1]


def _fixture_payloads():
    a = {
        "module": "signal-roi-v1",
        "generated_at": "2026-12-29T00:00:00Z",
        "headline": "Across 3 signals ... ROI **-5.1%**.",
        "reproduce": {"input_fingerprint": "in123", "result_fingerprint": "out456"},
        "totals": {
            "n": 3, "wins": 1, "losses": 2, "win_rate": 1 / 3,
            "win_rate_ci": [0.06, 0.79], "pnl_usd": -0.30, "staked_usd": 1.50,
            "roi": -0.20, "p_value": 0.5, "max_drawdown_usd": 1.0,
            "verdict": "NO EVIDENCE", "signals_total": 10, "pending": 5,
            "excluded_synthetic": 2, "excluded_lookahead": 0, "excluded_bad_data": 0,
            "calibration": {"n": 3, "brier_model": 0.20, "brier_market": 0.21,
                            "logloss_model": 0.60, "logloss_market": 0.61},
            "category_coverage": [
                {"category": "NBA", "resolved": 3, "pending": 5,
                 "settled_markets_in_db": 649, "coverage_gap": "scored"},
                {"category": "Weather", "resolved": 0, "pending": 0,
                 "settled_markets_in_db": 40, "coverage_gap": "no signals"},
            ],
        },
        "rankings": {
            "strategies": [{"rank": 1, "group": "S1", "n": 3, "wins": 1, "losses": 2,
                            "win_rate": 1 / 3, "win_rate_ci": [0.06, 0.79],
                            "pnl_usd": -0.30, "staked_usd": 1.50, "roi": -0.20,
                            "p_value": 0.5, "verdict": "NO EVIDENCE"}],
            "signals": [{"signal_id": 1, "ticker": "T-A", "decision": "BET",
                         "gates_passed": 9, "gates_total": 10, "price_usd": 0.5,
                         "won": True, "pnl_usd": 0.48, "roi": 0.93}],
            "signals_worst": [],
            "signals_all": [
                {"signal_id": 2, "ticker": "T-A", "pnl_usd": -0.52, "stake_usd": 0.52, "won": False},
                {"signal_id": 1, "ticker": "T-A", "pnl_usd": 0.48, "stake_usd": 0.52, "won": True},
                {"signal_id": 3, "ticker": "T-B", "pnl_usd": -0.52, "stake_usd": 0.52, "won": False},
            ],
            "by_gate_count": [],
            "by_decision": [],
            "by_price_band": [],
            "by_category": [{"group": "NBA", "roi": -0.20}],
        },
        "gate_diagnostics": [{"gate": "edge_ev", "n_passed": 2, "n_failed": 1,
                              "passed": {"roi": 0.4}, "failed": {"roi": -0.5},
                              "roi_edge_when_passed": 0.9, "note": "helpful"}],
    }
    c = {
        "payload_sha256": "c" * 64, "generator": "roi_rank__sh6cae3694",
        "counts": {"settled": 3, "signals_total": 10},
        "distinct_settled_games": 2, "distinct_settled_tickers": 2,
        "headline": {
            "recorded_trades_n": 1, "recorded_cost_usd": 1.0,
            "recorded_pnl_usd": 0.5, "recorded_roi_pct": 50.0,
            "one_contract_net_total_usd": -0.30,
            "stored_bet": {"n": 1, "net_pnl_usd": 0.4, "roi_pct": 40.0},
        },
    }
    b = {"family_size": 1, "table": [
        {"dimension": "league", "group": "NBA", "n": 3, "roi": -0.205, "net": -0.31}]}
    b_snap = {"snapshot_sha256": "b" * 64, "snapshot_rows": 10,
              "settle_status_counts": {"settled": 3}}
    return a, c, b, b_snap


def _payload():
    a, c, b, snap = _fixture_payloads()
    return rs.build_payload(a, c, b, snap, None)


# ---------------------------------------------------------------------------
# arithmetic (hand-computed, not module-derived)
# ---------------------------------------------------------------------------

def test_dedup_first_per_ticker_hand_computed():
    a, *_ = _fixture_payloads()
    d = rs.dedup_first_per_ticker(a["rankings"]["signals_all"])
    # first per ticker: #1 T-A (+0.48 / 0.52 stake, win), #3 T-B (-0.52 / 0.52, loss)
    assert d["n_tickers"] == 2 and d["n_signals"] == 3 and d["wins"] == 1
    assert d["net_usd"] == pytest.approx(-0.04)
    assert d["staked_usd"] == pytest.approx(1.04)
    # module rounds roi to 4dp (-0.0385); hand value is -0.04/1.04 = -0.03846…
    assert d["roi"] == pytest.approx(-0.04 / 1.04, abs=6e-5)


def test_cross_checks_agree_on_fixture():
    payload = _payload()
    assert payload["cross_checks"], "expected cross-checks to be built"
    assert all(chk["agree"] for chk in payload["cross_checks"])


def test_cross_checks_detect_net_mismatch():
    a, c, b, snap = _fixture_payloads()
    c["headline"]["one_contract_net_total_usd"] = 9.99  # contradict signal_roi
    payload = rs.build_payload(a, c, b, snap, None)
    net_check = [x for x in payload["cross_checks"] if "net" in x["check"].lower()][0]
    assert net_check["agree"] is False


def test_fingerprint_ignores_generated_at():
    p1 = _payload()
    p2 = dict(p1, generated_at="2030-01-01T00:00:00Z")
    assert rs.fingerprint(p1) == rs.fingerprint(p2)


def test_ladder_fingerprint_ignores_db_file_hashes():
    """Regression (shbd8d5c86): whole-file DB hashes churn with price ticks;
    the ladder --check must gate on the numbers, not on file freshness."""
    base = {"counts": {"settled": 63}, "db_sha256": "a" * 64,
            "finals_sha256": "b" * 64, "ran_at_epoch": 1.0, "ran_at_iso": "t1"}
    churned = dict(base, db_sha256="c" * 64, finals_sha256="d" * 64,
                   ran_at_epoch=2.0, ran_at_iso="t2")
    assert ladder.payload_fingerprint(base) == ladder.payload_fingerprint(churned)


# ---------------------------------------------------------------------------
# rendering / injection
# ---------------------------------------------------------------------------

def test_render_contains_tables_and_honest_labels():
    md = rs.render_block(_payload(), standalone=True)
    assert "# ROI — simple version" in md
    assert "Strategies ranked by ROI" in md
    assert "NO EVIDENCE" in md
    assert "Not profit" in md  # R6 labelling
    assert "Cross-check" in md
    assert "roi_simple__shbd8d5c86 --check" in md


def test_inject_is_idempotent_and_preserves_tail():
    block = rs.render_block(_payload(), standalone=False)
    readme = "# Title\n\nintro\n\n## First session\n\nbody\n"
    once = rs.inject_readme_block(readme, block)
    twice = rs.inject_readme_block(once, block)
    assert once == twice
    assert once.index("ROI at a glance") < once.index("First session")
    assert once.endswith("body\n")
    assert rs.extract_readme_block(once) == block


def test_write_check_roundtrip_and_drift_detection(tmp_path):
    payload = _payload()
    md = tmp_path / "ROI_SIMPLE.md"
    js = tmp_path / "payload.json"
    readme = tmp_path / "README.md"
    readme.write_text("# Title\n\nintro\n\n## Session\n\ntail\n")
    rs.write_outputs(payload, md, js, readme)
    assert rs.check_outputs(payload, md, js, readme) == []

    md.write_text(md.read_text() + "\ntampered\n")
    failures = rs.check_outputs(payload, md, js, readme)
    assert failures
    assert any("standalone page drift" in f for f in failures)


# ---------------------------------------------------------------------------
# committed artifacts (read-only; JSON payloads only, no DB recompute)
# ---------------------------------------------------------------------------

def test_committed_artifacts_reproduce_from_committed_payloads():
    payload = rs.load_payloads()
    failures = rs.check_outputs(payload, rs.OUT_MD, rs.OUT_JSON, rs.README)
    assert failures == []
    # The three implementations must agree on the committed universe today.
    assert all(chk["agree"] for chk in payload["cross_checks"])


def test_readme_front_door_is_before_session_chronology():
    text = rs.README.read_text(encoding="utf-8")
    assert rs.BEGIN_MARKER in text and rs.END_MARKER in text
    block_at = text.index(rs.BEGIN_MARKER)
    first_session = text.index("## 2026-12-29 session arena/214a4f89")
    assert block_at < first_session
    assert "reports/ROI_SIMPLE.md" in text[block_at:text.index(rs.END_MARKER)]

"""Kalshi 4.0 — leaderboard, reporting and end-to-end plumbing.

These tests drive a *real* tournament over synthetic events, then check the
artefacts: the leaderboard never overwrites history, tiny samples cannot be
ranked, the report renders every required section, and the pre-registration
survives a round trip.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from kalshi40 import leaderboard as LB
from kalshi40 import prereg as PR
from kalshi40 import report as RP
from kalshi40.backtest import tournament
from kalshi40.events import build_events
from kalshi40.strategies import build_roster
from kalshi40.testfixtures import build_jump_market


@pytest.fixture()
def synthetic_tournament(tmp_path, monkeypatch):
    """Run a genuine tournament on a synthetic jump market, isolated to tmp."""
    archive = build_jump_market()
    events = build_events(archive, {})
    if not events:
        pytest.skip("fixture produced no events")
    roster = [s for s in build_roster() if s.sid in {
        "K40-MOM-JUMP-H5", "K40-REV-JUMP-H5", "K40-NULL-ALWAYS-YES-H5",
        "K40-SETTLE-FAV",
    }]
    # the settlement strategy needs labelled events; drop it if unlabelled
    roster = [s for s in roster if s.sid != "K40-SETTLE-FAV"]
    return tournament(roster, events, n_boot=60, include_ablations=True, null_draws=10)


def test_tournament_scores_every_strategy(synthetic_tournament):
    results = synthetic_tournament["results"]
    assert len(results) == 3
    assert all("metrics" in r and "walk_forward" in r for r in results)
    # results are ordered by ROI, best first
    rois = [r["metrics"]["roi"] for r in results]
    assert rois == sorted(rois, reverse=True)


def test_tournament_records_the_same_event_universe(synthetic_tournament):
    assert synthetic_tournament["events"] > 0
    for result in synthetic_tournament["results"]:
        assert result["fingerprint"]
        assert "gate_ladder" in result and "leave_one_out" in result


def test_leaderboard_is_append_only(tmp_path, monkeypatch, synthetic_tournament):
    monkeypatch.setattr(LB, "STATE_DIR", tmp_path)
    monkeypatch.setattr(LB, "BOARD_PATH", tmp_path / "leaderboard.json")
    monkeypatch.setattr(LB, "HISTORY_PATH", tmp_path / "history.jsonl")

    board1 = LB.record_run(
        synthetic_tournament, universe_version="u2", execution_version="x2",
        prereg_digest="a" * 64, session="test", event_summary={"horizon_events": 10},
        n_tests=12,
    )
    runs_after_first = len(board1["runs"])
    board2 = LB.record_run(
        synthetic_tournament, universe_version="u3", execution_version="x2",
        prereg_digest="b" * 64, session="test", event_summary={"horizon_events": 10},
        n_tests=12,
    )
    # every run is kept, and the older universe's entries are still present
    assert len(board2["runs"]) == runs_after_first + 1
    universes = {e["universe_version"] for e in board2["entries"]}
    assert universes == {"u2", "u3"}
    history = (tmp_path / "history.jsonl").read_text().strip().splitlines()
    assert len(history) == 2
    assert json.loads(history[0])["run_id"] == "a" * 16


def test_small_samples_are_never_ranked(tmp_path, monkeypatch, synthetic_tournament):
    monkeypatch.setattr(LB, "STATE_DIR", tmp_path)
    monkeypatch.setattr(LB, "BOARD_PATH", tmp_path / "leaderboard.json")
    monkeypatch.setattr(LB, "HISTORY_PATH", tmp_path / "history.jsonl")
    board = LB.record_run(
        synthetic_tournament, universe_version="u2", execution_version="x2",
        prereg_digest="c" * 64, session="test", event_summary={}, n_tests=12,
    )
    for entry in board["entries"]:
        if entry["metrics"]["n_trades"] < LB.MIN_RANK_TRADES:
            assert entry["rank"] is None
        else:
            assert entry["rank"] >= 1


def test_controls_are_marked_control_not_retired(tmp_path, monkeypatch, synthetic_tournament):
    monkeypatch.setattr(LB, "STATE_DIR", tmp_path)
    monkeypatch.setattr(LB, "BOARD_PATH", tmp_path / "leaderboard.json")
    monkeypatch.setattr(LB, "HISTORY_PATH", tmp_path / "history.jsonl")
    board = LB.record_run(
        synthetic_tournament, universe_version="u2", execution_version="x2",
        prereg_digest="d" * 64, session="test", event_summary={}, n_tests=12,
    )
    controls = [e for e in board["entries"] if e["family"] == "control"]
    assert controls and all(c["status"] == "control" for c in controls)


def test_report_renders_every_required_section(synthetic_tournament):
    run = {
        "session": "test-session",
        "branch": "test-branch",
        "stamp": "2026-12-28T00:00:00Z",
        "prereg_digest": "e" * 64,
        "audit": {"events": 10, "settlement_events": 2, "tickers": 5,
                  "n_categories": 1, "labels": 0, "categories": {}},
        "tournament": synthetic_tournament,
        "board": {"universe_version": "u2", "execution_version": "x2",
                  "entries": [], "runs": []},
        "sweeps": {},
        "calibration": {},
    }
    text = RP.trade_analysis(run)
    for heading in ("## 1. Headline", "## 3. Full leaderboard",
                    "## 4. Gate-count ablation", "## 6. Rejected opportunities",
                    "## 8. Lessons"):
        assert heading in text
    # the null-control explanation is part of the deliverable, not an appendix
    assert "Dir-null p" in text
    assert RP.data_audit(run).startswith("# DATA AUDIT")
    assert "S-40-01" in RP.suggestions(run)
    assert "FLAGGED" in RP.limitations(run)
    assert "Resume here" in RP.checkpoint(run)


def test_report_is_deterministic(synthetic_tournament):
    run = {
        "session": "s", "branch": "b", "stamp": "t", "prereg_digest": "f" * 64,
        "audit": {"events": 1, "settlement_events": 0, "tickers": 1,
                  "n_categories": 1, "labels": 0, "categories": {}},
        "tournament": synthetic_tournament,
        "board": {"universe_version": "u2", "execution_version": "x2",
                  "entries": [], "runs": []},
        "sweeps": {}, "calibration": {},
    }
    assert RP.trade_analysis(run) == RP.trade_analysis(run)


def test_prereg_round_trip_in_repo(tmp_path, monkeypatch):
    monkeypatch.setattr(PR, "PREREG_DIR", tmp_path)
    prereg = PR.build(build_roster(), "test-session")
    path = PR.write(prereg)
    assert path.exists()
    verified = PR.verify(path)
    assert verified["intact"] is True
    assert verified["n_configurations"] == prereg.n_configurations
    # writing the same document twice must not create a second file
    assert PR.write(prereg) == path
    assert len(list(Path(tmp_path).glob("prereg__*.json"))) == 1


def test_universe_and_execution_versions_are_frozen():
    assert PR.UNIVERSE["version"] == "u2"
    assert PR.EXECUTION["version"] == "x4"
    # the horizon caps quoted in the pre-registration must match the code
    from kalshi40.events import HORIZON_MAX_HOLD_S

    for horizon, cap in PR.UNIVERSE["horizon_max_hold_s"].items():
        assert HORIZON_MAX_HOLD_S[int(horizon)] == cap

    # the free-text assumption list must stay in sync with the code that
    # actually charges the cost, otherwise the pre-registration lies
    from kalshi40.backtest import MAKER_STRESS_SCENARIOS

    assert PR.EXECUTION["maker_stress_scenarios"] == [
        name for name, _ in MAKER_STRESS_SCENARIOS]
    assert "maker_exit_fill_rule" in PR.EXECUTION
    assert "maker_queue_fill_rule" in PR.EXECUTION
    from kalshi40.backtest import CANONICAL_MAKER_STRESS_SCENARIOS

    assert PR.EXECUTION["maker_canonical_stress"] == list(
        CANONICAL_MAKER_STRESS_SCENARIOS)

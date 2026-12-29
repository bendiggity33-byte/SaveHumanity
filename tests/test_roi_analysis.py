"""Regression tests for offline, evidence-separated ROI reproduction."""
from __future__ import annotations

import copy
import json
import math
from pathlib import Path

import pytest

from sh_4262360a.demo_replay import _leaderboard, _render_leaderboard
from sh_4262360a.research_metrics import trade_summary
from sh_4262360a.roi_analysis import (
    ARCHIVE_SETTLEMENT_SOURCE,
    SYNTHETIC_SETTLEMENT_SOURCE,
    build_report,
    eligible_settled_records,
    load_experiments,
    settlement_eligibility,
    verify_ledger,
)
from sh_4262360a.walkforward import Ledger


def _record(game_id: str = "G1", *, evidence: str = "synthetic_fixture") -> dict:
    synthetic = evidence == "synthetic_fixture"
    verified_demo = evidence == "verified_demo"
    conditions = {
        "evidence_class": evidence if not verified_demo else "kalshi_demo",
        "settlement_evidence_class": (
            "synthetic_fixture" if synthetic else "official_verified"
        ),
    }
    record = {
        "evaluation_id": 1,
        "game_id": game_id,
        "league": "NBA",
        "event_type": "full_game_moneyline",
        "ticker": f"T-{game_id}",
        "strategy_id": "TEST-ROI",
        "decision": "BET",
        "execution_class": (
            "paper_synthetic" if synthetic else
            "verified_demo" if verified_demo else "paper_demo_archive_official_final"
        ),
        "outcome": "win",
        "settled": True,
        "stake_usd": 10.0,
        "pnl_usd": 4.0,
        "price_usd": 0.5,
        "ev_per_contract": 0.1,
        "published_at": "2026-12-01T10:00:00Z",
        "event_start": "2026-12-01T11:00:00Z",
        "final_at": "2026-12-01T12:00:00Z",
        "result_available_at": "2026-12-01T12:01:00Z",
        "published_before_tip": True,
        "pick_sha256": f"pick-{game_id}",
        "settlement_source": (
            SYNTHETIC_SETTLEMENT_SOURCE if synthetic else ARCHIVE_SETTLEMENT_SOURCE
        ),
        "verified_demo_trade": verified_demo,
        "verified_demo_fill": verified_demo,
        "market_conditions": conditions,
        "gates": [{"gate_name": "FRESHNESS", "passed": True}],
        "failed_gates": [],
        "gates_total": 10,
        "gate_pass_fraction": 1.0,
    }
    if not synthetic:
        conditions.update({
            "settlement_source_url": "https://official.invalid/final",
            "settlement_payload_sha256": "a" * 64,
        })
        record["verified_official"] = True
    return record


def _experiment(records: list[dict], *, name: str = "fixture.json") -> dict:
    payload = {
        "strategy": {
            "strategy_id": "TEST-ROI",
            "payload_sha256": "s" * 64,
            "payload": {"strategy_id": "TEST-ROI", "thresholds": {}},
        },
        "records": records,
        "prediction_history": [],
        "ledger_entries": [],
        "data_through": "2026-12-02T00:00:00Z",
        "generated_at": 1764691200.0,
        "mode": "paper",
    }
    return {
        "path": Path(name), "payload": payload, "file_sha256": "f" * 64,
        "records_sha256": "r" * 64, "strategy_sha256": "s" * 64,
    }


def test_zero_trade_market_rows_are_unranked_not_zero_roi():
    record = _record(evidence="kalshi_demo_archive")
    record.update({"decision": "REJECT", "outcome": None, "settled": False,
                   "stake_usd": 0.0, "pnl_usd": None})
    report = build_report([_experiment([record])])
    row = report["experiments"][0]
    assert row["settled_paper_trades"] == 0
    assert row["paper_roi_pct"] is None
    assert row["rank"] is None
    assert "no eligible settled records" in row["rank_reason"]
    assert report["rankings"]["archived_demo"] == []


def test_small_sample_is_descriptive_but_not_ranked():
    report = build_report([_experiment([_record()])])
    row = report["experiments"][0]
    assert row["settled_paper_trades"] == 1
    assert row["paper_roi_pct"] == pytest.approx(40.0)
    assert row["rank"] is None
    assert "small sample" in row["rank_reason"]

    records = []
    for index in range(5):
        row = _record(f"G{index}")
        row["evaluation_id"] = index + 1
        records.append(row)
    ranked = build_report([_experiment(records)])["experiments"][0]
    assert ranked["rank"] == 1
    assert ranked["small_sample"] is False


def test_malformed_and_unverified_settlements_fail_closed():
    valid = _record()
    zero_stake = copy.deepcopy(valid)
    zero_stake["stake_usd"] = 0.0
    missing_pnl = copy.deepcopy(valid)
    missing_pnl["pnl_usd"] = None
    unverified_official = _record("OFFICIAL", evidence="kalshi_demo_archive")
    # Remove the explicit official proof: a label and a win/loss are insufficient.
    unverified_official["verified_official"] = False
    unverified_official["market_conditions"].pop("settlement_source_url")
    unverified_official["market_conditions"].pop("settlement_payload_sha256")
    bad_time = _record("TIME")
    bad_time["result_available_at"] = "2026-12-01T10:30:00Z"
    assert eligible_settled_records([valid]) == [valid]
    assert eligible_settled_records([zero_stake, missing_pnl, unverified_official, bad_time]) == []
    assert settlement_eligibility(unverified_official)[1] == "settlement_proof_missing_without_ledger"


def test_verified_demo_requires_explicit_fill_and_official_proof():
    row = _record("DEMO", evidence="verified_demo")
    assert eligible_settled_records([row]) == [row]
    row["verified_demo_fill"] = False
    assert eligible_settled_records([row]) == []
    row = _record("DEMO2", evidence="verified_demo")
    row["verified_official"] = False
    assert eligible_settled_records([row]) == []


def test_ledger_is_independently_verified_and_tampering_fails_closed():
    record = _record("LEDGER")
    ledger = Ledger()
    pick = {
        "strategy_id": "TEST-ROI", "game_id": "LEDGER", "ticker": "T-LEDGER",
        "side": "yes", "price_usd": 0.5, "published_at": record["published_at"],
        "event_start": record["event_start"],
    }
    pick_hash = ledger.pick_hash(pick)
    ledger.append("pick", {"pick_sha256": pick_hash, **pick}, ts=1764574800.0)
    ledger.append("settlement", {
        "game_id": "LEDGER", "pick_sha256": pick_hash, "outcome": "win",
        "pnl_usd": 4.0, "source": SYNTHETIC_SETTLEMENT_SOURCE,
        "verified_official": False,
    }, ts=1764578460.0)
    record["pick_sha256"] = pick_hash
    entries = ledger.entries
    assert verify_ledger(entries)["ok"] is True
    assert settlement_eligibility(record, entries)[0] is True
    tampered = copy.deepcopy(entries)
    tampered[-1]["payload"]["pnl_usd"] = 999.0
    assert verify_ledger(tampered)["ok"] is False
    assert settlement_eligibility(record, tampered)[0] is False


def test_persisted_synthetic_and_archived_replay_reproduction():
    synthetic = Path("research/arena-4262360a/generated/walkforward_results__sh-21f279a13761fff6.json")
    replay = Path("research/arena-demo-replay")
    if not synthetic.exists() or not replay.exists():
        pytest.skip("persisted research artifacts are not present")
    experiments = load_experiments([replay, synthetic])
    report = build_report(experiments)
    assert len(report["experiments"]) == 4
    assert report["rankings"]["archived_demo"] == []
    assert report["rankings"]["verified_demo"] == []
    synthetic_row = next(row for row in report["experiments"]
                         if row["evidence_class"] == "synthetic_fixture")
    assert synthetic_row["settled_paper_trades"] == 44
    assert synthetic_row["cost_basis_usd"] == pytest.approx(183.35664324750002)
    assert synthetic_row["paper_pnl_usd"] == pytest.approx(-3.3566432474999983)
    assert synthetic_row["paper_roi_pct"] == pytest.approx(-1.8306635571251735)
    assert synthetic_row["rank"] == 1
    assert synthetic_row["ledger_verification"]["ok"] is True
    assert synthetic_row["calibration"]["probability_field"] == "p_model"
    assert synthetic_row["calibration"]["n"] == 60
    base_row = next(row for row in report["experiments"]
                    if row["strategy_id"] == "SH-REPLAY-DEMO-BASE-V1")
    assert base_row["calibration"]["probability_field"] == "p_final"
    assert base_row["calibration"]["n"] == 34
    assert base_row["calibration"]["brier"] == pytest.approx(0.23522392728051278)
    assert any(source["status"] == "FLAGGED_FOR_REVIEW"
               for source in report["source_audit"])


def test_zero_stake_is_invalid_not_zero_cost_roi():
    row = _record()
    row["stake_usd"] = 0.0
    metrics = trade_summary([row])
    assert metrics["n"] == 0
    assert metrics["cost_basis_usd"] == 0.0
    assert metrics["roi_pct"] is None
    assert metrics["invalid_settled_records"] == 1


def test_legacy_leaderboard_does_not_rank_zero_trade_strategies():
    paths = sorted(Path("research/arena-demo-replay/strategies").glob("*/result.json"))
    if not paths:
        pytest.skip("persisted replay results are not present")
    results = {path.parent.name: json.loads(path.read_text(encoding="utf-8")) for path in paths}
    rows = _leaderboard(results)
    assert rows
    assert all(row["rank"] is None for row in rows)
    assert all(row["paper_roi_pct"] is None for row in rows)
    rendered = _render_leaderboard(rows)
    assert "Unranked (descriptive only)" in rendered
    assert "| — |" in rendered


def test_report_writes_hashes_and_does_not_modify_inputs(tmp_path):
    source = tmp_path / "result.json"
    payload = _experiment([_record()])["payload"]
    source.write_text(json.dumps(payload), encoding="utf-8")
    before = source.read_bytes()
    experiments = load_experiments([source])
    report = build_report(experiments)
    assert report["artifact_inventory"][0]["source_sha256"]
    assert source.read_bytes() == before

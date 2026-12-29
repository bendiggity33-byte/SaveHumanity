"""Offline tests for the reproducible ROI report generator."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from savehumanity.roi_report import (
    _pass_rule,
    build_leaderboard,
    discover_runs,
    load_source,
    paired_event_comparisons,
    write_leaderboard,
)


GATES4 = ["ENTRY_TIMING", "PROVENANCE", "QUOTE_VALID", "RISK_LIMITS"]
GATES5 = GATES4 + ["SAMPLE_SIZE"]


def _metrics(*, settled: int = 0, cost: float = 0.0, pnl: float = 0.0,
             wins: int = 0, category: str | None = None) -> dict:
    value = {
        "positions": settled, "settled": settled, "open": 0,
        "wins": wins, "losses": settled - wins,
        "pnl_usd": pnl, "cumulative_pnl_usd": pnl, "cost_basis_usd": cost,
        "roi_on_settled_cost": pnl / cost if cost else None,
        "win_rate": wins / settled if settled else None,
        "win_rate_wilson95": [0.0, 1.0] if settled else None,
        "mean_model_ev_per_contract": 0.01 if settled else None,
        "mean_pnl_per_contract": pnl / settled if settled else None,
        "mean_pnl_per_contract_ci95_normal": [-1.0, 1.0] if settled else [None, None],
        "max_drawdown_usd": 0.0, "max_drawdown_pct": 0.0,
        "profit_factor": None, "profit_factor_unbounded": False,
        "risk_reward_mean_win_over_mean_loss": None,
        "complement_assumed_positions": 0, "yes_only_settled": settled,
        "bootstrap": {"iterations": 0, "mean_pnl_per_contract_ci95": [None, None],
                      "positive_mean_probability": None},
        "yes_only_sensitivity": {},
    }
    if category is not None:
        value["category"] = category
    return value


def _result(metrics: dict) -> dict:
    return {
        "metrics": metrics,
        "paper_entries": metrics["settled"], "near_miss_count": 0,
        "evaluation_count": 10, "failed_gate_counts": {},
        "ledger_verify": {"ok": True}, "open_positions": 0,
    }


def _run_payload() -> dict:
    specs = [
        {"strategy_id": "SL2-A-G4-T75-V1", "model": "momentum_blend",
         "gate_names": GATES4, "min_gate_fraction": 0.75, "payload_sha256": "a" * 64},
        {"strategy_id": "SL2-B-G5-T75-V1", "model": "reversion_short",
         "gate_names": GATES5, "min_gate_fraction": 0.75, "payload_sha256": "b" * 64},
    ]
    a_hold = _metrics(settled=2, cost=3.0, pnl=0.3, wins=1)
    b_hold = _metrics(settled=1, cost=2.0, pnl=0.1, wins=1)
    a_hold["by_category"] = [_metrics(settled=2, cost=3.0, pnl=0.3, wins=1, category="NBA")]
    b_hold["by_category"] = [_metrics(settled=1, cost=2.0, pnl=0.1, wins=1, category="NBA")]
    # A zero-entry strategy remains visible but cannot receive an ROI rank.
    empty = _metrics()
    empty["by_category"] = []
    return {
        "run_id": "run-test", "generated_at": "2026-12-28T00:00:00Z",
        "execution_policy": "PAPER_RESEARCH_ONLY_NO_ORDERS",
        "specs": specs + [{"strategy_id": "SL2-EMPTY-G4-T75-V1", "model": "market",
                           "gate_names": GATES4, "min_gate_fraction": 0.75,
                           "payload_sha256": "c" * 64}],
        "runs": {
            "holdout": {"SL2-A-G4-T75-V1": _result(a_hold),
                        "SL2-B-G5-T75-V1": _result(b_hold),
                        "SL2-EMPTY-G4-T75-V1": _result(empty)},
            "development": {"SL2-A-G4-T75-V1": _result(_metrics(settled=1, cost=1.0, pnl=0.2, wins=1)),
                            "SL2-B-G5-T75-V1": _result(_metrics()),
                            "SL2-EMPTY-G4-T75-V1": _result(_metrics())},
            "full": {"SL2-A-G4-T75-V1": _result(a_hold),
                     "SL2-B-G5-T75-V1": _result(b_hold),
                     "SL2-EMPTY-G4-T75-V1": _result(empty)},
        },
        "split": {"resolved_markets": 3, "development_markets": 2, "holdout_markets": 1},
        "inputs": {"archive": {"sha256": "archive-hash"},
                   "resolutions": {"sha256": "resolution-hash"}},
    }


def _position(scope: str, strategy: str, ticker: str, *, cost: float, pnl: float,
              outcome: str = "win", category: str = "NBA") -> dict:
    return {
        "scope": scope, "strategy_id": strategy, "category": category, "ticker": ticker,
        "status": "settled", "outcome": outcome, "audit_error": None,
        "cost_basis_usd": cost, "pnl_usd": pnl, "contracts": 1,
        "entry_price": 0.4, "entry_bid": 0.39, "entry_ask": 0.41,
        "entry_time_utc": "2026-12-26T00:00:00Z", "entry_ts": 100.0,
        "settled_time_utc": "2026-12-26T01:00:00Z", "settled_at": 3700.0,
        "settlement_payout": 1.0 if outcome == "win" else 0.0,
        "gross_price_move_usd": (1.0 if outcome == "win" else 0.0) - 0.4,
        "complement_assumed": False,
    }


def _positions() -> list[dict]:
    return [
        _position("holdout", "SL2-A-G4-T75-V1", "T1", cost=1.0, pnl=0.2),
        _position("holdout", "SL2-A-G4-T75-V1", "T2", cost=2.0, pnl=0.1, outcome="loss"),
        _position("holdout", "SL2-B-G5-T75-V1", "T1", cost=2.0, pnl=0.1),
    ]


def _write_inputs(root: Path) -> tuple[Path, Path]:
    run = root / "data/category4/replay/run.json"
    positions = root / "data/category4/replay/positions.jsonl"
    run.parent.mkdir(parents=True)
    run.write_text(json.dumps(_run_payload()), encoding="utf-8")
    positions.write_text("".join(json.dumps(row) + "\n" for row in _positions()), encoding="utf-8")
    return run, positions


def test_gate_rules_keep_all_four_hard_gates_mandatory():
    assert _pass_rule(4, 0.75)["rule"] == "4/4; 0 max failed"
    assert _pass_rule(5, 0.75)["rule"] == "4/5; 1 max failed"
    assert _pass_rule(6, 0.75)["rule"] == "5/6; 1 max failed"
    assert _pass_rule(10, 0.75)["rule"] == "8/10; 2 max failed"


def test_roi_rank_is_holdout_specific_and_missing_samples_are_not_zero(tmp_path):
    run, _ = _write_inputs(tmp_path)
    source = load_source(run, tmp_path)
    leaderboard = build_leaderboard([source])
    holdout = [row for row in leaderboard["rows"] if row["scope"] == "holdout" and row["category"] == "ALL"]
    assert [row["strategy_id"] for row in sorted(holdout, key=lambda row: row["rank"] or 999)] == [
        "SL2-A-G4-T75-V1", "SL2-B-G5-T75-V1", "SL2-EMPTY-G4-T75-V1"]
    empty = next(row for row in holdout if row["strategy_id"] == "SL2-EMPTY-G4-T75-V1")
    assert empty["rank"] is None and empty["roi_on_settled_cost"] is None
    assert empty["evidence_strength"] == "no_settled_observations"
    development = next(row for row in leaderboard["rows"] if row["scope"] == "development"
                       and row["strategy_id"] == "SL2-A-G4-T75-V1" and row["category"] == "ALL")
    assert development["roi_on_settled_cost"] == pytest.approx(0.2)


def test_paired_comparisons_use_same_tickers_and_include_all_rollup():
    comparisons = paired_event_comparisons(_positions(), dataset="category4_expanded", run_id="run-test")
    all_pairs = [row for row in comparisons if row["scope"] == "holdout" and row["category"] == "ALL"]
    assert len(all_pairs) == 1
    pair = all_pairs[0]
    assert pair["matched_events"] == 1
    assert pair["matched_ticker_examples"] == ["T1"]
    assert pair["a"]["roi_on_settled_cost"] == pytest.approx(0.2)
    assert pair["b"]["roi_on_settled_cost"] == pytest.approx(0.05)
    assert pair["matched_ticker_sha256"] == hashlib.sha256(b"T1").hexdigest()
    # T2 is not silently added to the comparison merely because it occurs in A.
    assert pair["a"]["settled"] == pair["b"]["settled"] == 1


def test_write_is_reproducible_and_crosschecks_ledger_metrics(tmp_path):
    run, positions = _write_inputs(tmp_path)
    kwargs = dict(root=tmp_path, run_paths=[run], position_path=positions,
                  out_dir=tmp_path / "data/roi", report_path=tmp_path / "ROI_LEADERBOARD.md",
                  snapshot_dir=tmp_path / "reports/snapshots")
    first = write_leaderboard(**kwargs)
    first_bytes = {key: (tmp_path / first[key]).read_bytes() for key in ("run", "rows", "report", "checkpoint")}
    second = write_leaderboard(**kwargs)
    assert first == second
    for key, payload in first_bytes.items():
        assert (tmp_path / second[key]).read_bytes() == payload
        assert str(tmp_path).encode() not in payload

    leaderboard = json.loads((tmp_path / first["run"]).read_text())
    linked = [row for row in leaderboard["rows"] if row.get("entry_exit")]
    assert linked
    assert all(row["entry_exit"]["metric_crosscheck"]["ok"] for row in linked)
    assert {"roi_on_settled_cost", "win_rate", "wins", "losses"} <= set(
        linked[0]["entry_exit"]["metric_crosscheck"]["ledger_minus_run"])
    assert leaderboard["verification"]["status"] == "ok"
    assert leaderboard["paired_comparisons"]
    assert (tmp_path / first["report"]).read_text().find("NO ORDERS PLACED") >= 0
    checkpoint = json.loads((tmp_path / first["checkpoint"]).read_text())
    assert checkpoint["hashes"]["run_sha256"] == hashlib.sha256(first_bytes["run"]).hexdigest()
    assert checkpoint["hashes"]["rows_sha256"] == hashlib.sha256(first_bytes["rows"]).hexdigest()
    assert checkpoint["hashes"]["report_sha256"] == hashlib.sha256(first_bytes["report"]).hexdigest()


def test_discovery_prefers_expanded_replay_then_frozen_v2(tmp_path):
    expanded = tmp_path / "data/category4/replay/run.json"
    frozen = tmp_path / "data/strategy_lab_v2/run.json"
    expanded.parent.mkdir(parents=True)
    frozen.parent.mkdir(parents=True)
    expanded.write_text(json.dumps(_run_payload()), encoding="utf-8")
    frozen.write_text(json.dumps(_run_payload()), encoding="utf-8")
    (expanded.parent / "replay_checkpoint.json").write_text(json.dumps({
        "replay": {"outputs": {"run": "data/category4/replay/run.json"}}
    }), encoding="utf-8")
    (frozen.parent / "checkpoint.json").write_text(json.dumps({
        "outputs": {"run": "data/strategy_lab_v2/run.json"}
    }), encoding="utf-8")
    assert discover_runs(tmp_path) == [expanded, frozen]


def test_position_ledger_cannot_be_assigned_to_another_dataset(tmp_path):
    run, positions = _write_inputs(tmp_path)
    frozen = tmp_path / "data/strategy_lab_v2/run.json"
    frozen.parent.mkdir(parents=True)
    frozen.write_text(run.read_text(encoding="utf-8"), encoding="utf-8")
    with pytest.raises(ValueError, match="exactly one supplied run"):
        write_leaderboard(root=tmp_path, run_paths=[frozen], position_path=positions,
                          out_dir=tmp_path / "data/roi", report_path=tmp_path / "ROI.md",
                          snapshot_dir=tmp_path / "reports/snapshots")


def test_invalid_run_payload_fails_closed(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text(json.dumps({"run_id": "bad", "runs": {}}), encoding="utf-8")
    with pytest.raises(ValueError, match="invalid Strategy Lab run"):
        load_source(path, tmp_path)

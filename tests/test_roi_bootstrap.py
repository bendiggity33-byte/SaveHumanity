"""Offline tests for the pre-registered ROI bootstrap."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from savehumanity.roi_bootstrap import bootstrap_rows, write_bootstrap


def _position(scope: str, strategy: str, ticker: str, *, cost: float, pnl: float,
              outcome: str = "win", category: str = "NBA") -> dict:
    return {
        "scope": scope, "strategy_id": strategy, "category": category, "ticker": ticker,
        "position_id": f"{strategy}:{ticker}", "status": "settled", "outcome": outcome,
        "audit_error": None, "cost_basis_usd": cost, "pnl_usd": pnl, "contracts": 1,
        "settled_at": 1000.0, "complement_assumed": False,
    }


def _rows() -> list[dict]:
    return [
        _position("holdout", "A", "T1", cost=1.0, pnl=0.2),
        _position("holdout", "A", "T2", cost=2.0, pnl=-0.1, outcome="loss"),
        _position("holdout", "B", "T1", cost=2.0, pnl=0.1),
    ]


def _metrics(rows: list[dict]) -> dict:
    cost = sum(row["cost_basis_usd"] for row in rows)
    pnl = sum(row["pnl_usd"] for row in rows)
    wins = sum(row["outcome"] == "win" for row in rows)
    return {
        "settled": len(rows), "cost_basis_usd": cost, "pnl_usd": pnl,
        "wins": wins, "losses": len(rows) - wins,
        "roi_on_settled_cost": pnl / cost, "win_rate": wins / len(rows),
    }


def _index(rows: list[dict]) -> dict:
    index = {}
    for strategy in ("A", "B"):
        strategy_rows = [row for row in rows if row["strategy_id"] == strategy]
        index[("holdout", strategy, "ALL")] = _metrics(strategy_rows)
        for category in {row["category"] for row in strategy_rows}:
            index[("holdout", strategy, category)] = _metrics(
                [row for row in strategy_rows if row["category"] == category])
    return index


def test_bootstrap_is_deterministic_and_checks_source_metrics():
    rows = _rows()
    kwargs = dict(run_id="run-test", dataset="category4_expanded", source_sha256="run-hash",
                  preregistration_sha256="prereg-hash", iterations=100, seed=17,
                  run_metrics=_index(rows))
    first = bootstrap_rows(rows, **kwargs)
    second = bootstrap_rows(list(reversed(rows)), **kwargs)
    assert first == second
    assert len(first) == 4  # A/B in NBA and overlapping ALL
    assert all(row["source_metric_crosscheck"]["ok"] for row in first)
    assert all(0.0 <= row["prob_roi_positive"] <= 1.0 for row in first)
    assert all(len(row["bootstrap_roi_ci95"]) == 2 for row in first)
    a_all = next(row for row in first if row["strategy_id"] == "A" and row["category"] == "ALL")
    assert a_all["n"] == 2 and a_all["unique_tickers"] == 2
    assert a_all["roi_on_settled_cost"] == pytest.approx(0.1 / 3.0)
    b_all = next(row for row in first if row["strategy_id"] == "B" and row["category"] == "ALL")
    assert b_all["bootstrap_status"] == "degenerate_n_lt_2"


def test_bootstrap_excludes_invalid_or_unsettled_rows():
    rows = _rows()
    rows.append({"status": "open", "strategy_id": "A", "scope": "holdout", "category": "NBA", "ticker": "T3"})
    rows.append({"status": "settled", "outcome": "win", "audit_error": "conflict",
                 "strategy_id": "A", "scope": "holdout", "category": "NBA", "ticker": "T4"})
    result = bootstrap_rows(rows, run_id="run-test", dataset="category4_expanded",
                            source_sha256="run-hash", preregistration_sha256="prereg-hash",
                            iterations=10, seed=17, run_metrics=_index(_rows()))
    assert all(row["n"] <= 2 for row in result)
    assert all(row["unique_tickers"] <= 2 for row in result)


def _write_fixture(root: Path) -> tuple[Path, Path, Path]:
    rows = _rows()
    run = root / "data/category4/replay/run.json"
    positions = root / "data/category4/replay/positions.jsonl"
    prereg = root / "data/roi_bootstrap/preregistration.json"
    run.parent.mkdir(parents=True)
    prereg.parent.mkdir(parents=True)
    def run_metrics(strategy: str) -> dict:
        strategy_rows = [row for row in rows if row["strategy_id"] == strategy]
        metrics = _metrics(strategy_rows)
        metrics["by_category"] = []
        for category in sorted({row["category"] for row in strategy_rows}):
            category_metrics = _metrics([row for row in strategy_rows if row["category"] == category])
            category_metrics["category"] = category
            metrics["by_category"].append(category_metrics)
        return metrics

    run_payload = {
        "run_id": "run-test", "generated_at": "2026-12-28T00:00:00Z",
        "runs": {"holdout": {
            strategy: {"metrics": run_metrics(strategy)} for strategy in ("A", "B")
        }},
    }
    run.write_text(json.dumps(run_payload), encoding="utf-8")
    positions.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    prereg_payload = {
        "source_run_id": "run-test",
        "source_run_sha256": hashlib.sha256(run.read_bytes()).hexdigest(),
        "source_positions_sha256": hashlib.sha256(positions.read_bytes()).hexdigest(),
        "iterations": 50, "seed": 23,
        "resampling_unit": "settled position row within run, scope, strategy, and category",
        "outcome_policy": "existing paper rows only",
        "execution_policy": "PAPER_RESEARCH_ONLY_NO_ORDERS",
    }
    prereg.write_text(json.dumps(prereg_payload), encoding="utf-8")
    return run, positions, prereg


def test_write_bootstrap_is_reproducible_and_fail_closed(tmp_path):
    run, positions, prereg = _write_fixture(tmp_path)
    kwargs = dict(root=tmp_path, run_path=run, position_path=positions,
                  preregistration_path=prereg, out_dir=tmp_path / "data/roi_bootstrap",
                  report_path=tmp_path / "ROI_BOOTSTRAP.md", snapshot_dir=tmp_path / "reports/snapshots")
    first = write_bootstrap(**kwargs)
    paths = [tmp_path / first[key] for key in ("run", "rows", "report", "checkpoint")]
    before = [path.read_bytes() for path in paths]
    second = write_bootstrap(**kwargs)
    assert first == second
    assert [path.read_bytes() for path in paths] == before
    payload = json.loads(paths[0].read_text())
    assert payload["verification"]["status"] == "ok"
    assert payload["verification"]["orders_placed"] == 0
    assert all(row["source_positions_sha256"] == hashlib.sha256(positions.read_bytes()).hexdigest()
               for row in payload["rows"])
    assert b"NO ORDERS PLACED" in paths[2].read_bytes()
    checkpoint = json.loads(paths[3].read_text())
    assert checkpoint["hashes"]["run_sha256"] == hashlib.sha256(before[0]).hexdigest()
    assert checkpoint["hashes"]["rows_sha256"] == hashlib.sha256(before[1]).hexdigest()

    changed = json.loads(prereg.read_text())
    changed["source_positions_sha256"] = "0" * 64
    prereg.write_text(json.dumps(changed), encoding="utf-8")
    with pytest.raises(ValueError, match="position hash"):
        write_bootstrap(**kwargs)

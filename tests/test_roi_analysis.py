"""Offline tests for the reproducible ROI analysis front end.

No network, credentials, orders, or tracked-file writes are used.  The final
integration test runs the CLI twice against the committed read-only snapshot
and writes only to pytest's temporary directory.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from savehumanity.config import Config
from savehumanity.roi_analysis import (
    DEFAULT_DB,
    DEFAULT_SPEC,
    _load_spec,
    _prepare_signals,
    _rank_signals,
    analyze_trades,
    append_history,
    contract_pnl,
    main,
    summarize,
)


def _record(
    signal_id: int,
    *,
    ticker: str = "KXTEST-1",
    side: str = "yes",
    ts: float | None = 1000.0,
    status: str = "settled",
    outcome_yes: bool = True,
    price: float = 0.40,
    decision: str = "BET",
    game_id: str = "G1",
) -> dict:
    normalized = None
    if status == "settled":
        normalized = contract_pnl(side, price, outcome_yes)
    return {
        "id": signal_id,
        "ts": ts,
        "ticker": ticker,
        "game_id": game_id,
        "side": side,
        "price_usd": price,
        "model_prob": 0.70,
        "market_prob": 0.50,
        "decision": decision,
        "strategy_id": "TEST-STRATEGY",
        "category": "TEST",
        "league": "TEST",
        "gates": {},
        "gates_passed": 0,
        "gates_total": 0,
        "settlement_status": status,
        "normalized": normalized,
        "ladder": None,
    }


def test_contract_pnl_yes_and_no_are_side_aware():
    yes_win = contract_pnl("yes", 0.40, True)
    no_win = contract_pnl("no", 0.40, False)
    no_loss = contract_pnl("no", 0.40, True)
    assert yes_win["won"] is True
    assert no_win["won"] is True
    assert no_win["net_pnl_usd"] == pytest.approx(yes_win["net_pnl_usd"])
    assert no_loss["won"] is False
    assert no_loss["net_pnl_usd"] == pytest.approx(-0.40 - 0.07 * 0.40 * 0.60)
    assert no_loss["roi_net"] < -1


def test_contract_pnl_rejects_ambiguous_outcomes_and_sizes():
    with pytest.raises(ValueError):
        contract_pnl("yes", 0.4, "not-a-boolean")
    with pytest.raises(ValueError):
        contract_pnl("yes", 0.4, True, contracts=0)
    with pytest.raises(ValueError):
        contract_pnl("yes", 0.4, True, contracts=True)


def test_resolver_win_is_not_mistaken_for_yes_outcome_on_no_side():
    signal = _record(1, side="no", outcome_yes=False)
    ctx = {
        "resolutions": {"KXTEST-1": {"result": "no", "settlement_ts": 2000}},
        "games": {},
        "markets": {},
        "espn_finals": {},
    }
    prepared = _prepare_signals([signal], ctx, ("resolutions",), Config(), True)
    row = prepared[0]
    assert row["settlement_status"] == "settled"
    assert row["outcome_yes"] is False
    assert row["won"] is True
    assert row["normalized"]["won"] is True


def test_missing_entry_time_is_not_settled_but_seed_is_still_excluded():
    signal = _record(1, ts=None)
    ctx = {
        "resolutions": {"KXTEST-1": {"result": "yes", "settlement_ts": 2000}},
        "games": {}, "markets": {}, "espn_finals": {},
    }
    prepared = _prepare_signals([signal], ctx, ("resolutions",), Config(), True)
    assert prepared[0]["settlement_status"] == "missing_signal_timestamp"

    seed = _record(2, ticker="KXNRA-SEED-X", ts=None)
    prepared = _prepare_signals([seed], ctx, ("resolutions",), Config(), True)
    assert prepared[0]["settlement_status"] == "seed_excluded"


def test_dedup_uses_first_eligible_settled_emission():
    records = [
        _record(1, status="no_resolution"),
        _record(2, ts=2000, outcome_yes=True),
        _record(3, ts=3000, outcome_yes=False),
    ]
    flat, ranked = _rank_signals(records, population="all", dedup="ticker_side")
    assert [row["signal_id"] for row in ranked] == [2]
    by_id = {row["signal_id"]: row for row in flat}
    assert by_id[1]["exclusion_reason"] == "no_resolution"
    assert by_id[2]["duplicate_of_signal_id"] is None
    assert by_id[3]["duplicate_of_signal_id"] == 2
    assert by_id[3]["exclusion_reason"] == "duplicate_of:2"


def test_game_cluster_prevents_repeated_signals_from_becoming_ranked():
    rows = [
        {
            "signal_id": i,
            "game_id": "SAME-GAME",
            "ticker": f"KXTEST-{i}",
            "ts": 1000 + i,
            "cost_usd": 1.0,
            "net_pnl_usd": 1.0,
            "gross_pnl_usd": 1.0,
            "fee_usd": 0.0,
            "contracts": 1,
            "won": True,
        }
        for i in range(4)
    ]
    result = summarize(rows, min_ranked_n=2)
    assert result["n"] == 4
    assert result["n_distinct_games"] == 1
    assert result["effective_n"] == 1
    assert result["status"] == "PROVISIONAL"
    assert result["n_statistical_units"] == 1
    assert result["p_value"] is None
    assert result["statistically_significant_95"] is False


def test_breakeven_is_not_counted_as_a_loss():
    row = {
        "signal_id": 1, "game_id": "G1", "ts": 1000,
        "cost_usd": 1.0, "net_pnl_usd": 0.0, "won": False,
    }
    result = summarize([row])
    assert result["wins"] == 0
    assert result["losses"] == 0
    assert result["breakeven"] == 1
    assert result["win_rate"] == 0


def test_closed_missing_pnl_and_synthetic_trades_stay_out_of_results():
    base_trade = {
        "id": 1,
        "signal_id": None,
        "ticker": "KXTEST-1",
        "side": "yes",
        "contracts": 2,
        "price_usd": 0.4,
        "status": "closed",
        "placed_at": 1000,
        "source": "kalshi_demo",
        "pnl_usd": None,
    }
    ctx = {"resolutions": {}, "games": {}, "markets": {}, "espn_finals": {}}
    result = analyze_trades([base_trade], [], ctx, ("resolutions",), Config(), min_ranked_n=30)
    assert result["recorded_summary"]["n"] == 0
    assert len(result["audit_only_trades"]) == 1

    synthetic = dict(base_trade, id=2, ticker="KXNRA-SEED-X", pnl_usd=-1.0)
    result = analyze_trades([synthetic], [], ctx, ("resolutions",), Config(), min_ranked_n=30)
    assert result["recorded_summary"]["n"] == 0
    assert len(result["synthetic_excluded_trades"]) == 1


def test_method_spec_sidecar_is_current():
    spec, sha, warnings = _load_spec(DEFAULT_SPEC)
    assert spec["spec_id"] == "SH-ROI-ANALYSIS-v1"
    assert warnings == []
    assert hashlib.sha256(DEFAULT_SPEC.read_bytes()).hexdigest() == sha
    assert DEFAULT_SPEC.with_suffix(".json.sha256").read_text().split()[0] == sha


def test_cli_reproduces_byte_for_byte_without_touching_db(tmp_path):
    db = Path(DEFAULT_DB)
    before = hashlib.sha256(db.read_bytes()).hexdigest()
    out_md = tmp_path / "roi.md"
    out_json = tmp_path / "roi.json"
    out_csv = tmp_path / "roi.csv"
    history = tmp_path / "roi-history.jsonl"
    argv = [
        "--db", str(db), "--spec", str(DEFAULT_SPEC),
        "--out-md", str(out_md), "--out-json", str(out_json), "--out-csv", str(out_csv),
        "--generated-at", "2026-12-29T06:00:00Z", "--no-grid",
        "--history", str(history), "--expect-db-sha256", before,
    ]
    assert main(argv) == 0
    first = (out_md.read_bytes(), out_json.read_bytes(), out_csv.read_bytes())
    first_history = history.read_bytes()
    assert len(first_history.splitlines()) == 1
    history_entry = json.loads(first_history)
    payload = json.loads(out_json.read_text())
    assert history_entry["db_sha256"] == before
    assert history_entry["results_sha256"] == payload["results_sha256"]
    assert payload["config"]["include_grid"] is False
    assert payload["coverage"]["signals_total"] == len(payload["signals"])
    assert payload["actual_demo"]["recorded_summary"]["n"] >= 0
    assert main(argv) == 0
    assert first == (out_md.read_bytes(), out_json.read_bytes(), out_csv.read_bytes())
    assert history.read_bytes() == first_history
    assert hashlib.sha256(db.read_bytes()).hexdigest() == before

    # A rendering-only change is a new immutable output version, while an
    # identical repeat of that version remains idempotent.
    out_md.write_text("rendering changed for history test", encoding="utf-8")
    written = {"markdown": str(out_md), "json": str(out_json), "csv": str(out_csv)}
    changed = append_history(payload, written, history)
    assert changed is not None
    assert changed["entry_id"] != history_entry["entry_id"]
    assert len(history.read_text().splitlines()) == 2
    assert append_history(payload, written, history) is None
    assert len(history.read_text().splitlines()) == 2

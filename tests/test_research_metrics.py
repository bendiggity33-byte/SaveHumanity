"""Tests for reusable, evidence-safe research metrics."""
from __future__ import annotations

import math

from sh_4262360a.research_metrics import (
    gate_summary,
    grouped_trade_summary,
    prediction_summary,
    probability_metrics,
    timing_summary,
    trade_summary,
    wilson_interval,
)


def _trade(outcome, pnl, stake=10.0, decision="BET", league="NBA"):
    return {
        "decision": decision, "outcome": outcome, "pnl_usd": pnl,
        "stake_usd": stake, "price_usd": 0.5, "ev_per_contract": 0.05,
        "league": league, "event_type": "full_game_moneyline",
        "gates": [{"gate_name": "FRESHNESS", "passed": True}],
        "failed_gates": [] if decision == "BET" else ["FRESHNESS"],
        "gates_total": 10,
    }


def test_wilson_interval_is_bounded_and_empty_is_explicit():
    low, high = wilson_interval(0, 10)
    assert 0 <= low <= high < 0.5 <= 1
    assert wilson_interval(0, 0) == (None, None)


def test_probability_metrics_and_prediction_estimators():
    metrics = probability_metrics([(0.9, 1), (0.2, 0), (0.8, 0)])
    assert metrics["n"] == 3
    assert math.isclose(metrics["brier"], (0.01 + 0.04 + 0.64) / 3)
    assert metrics["accuracy"] == 2 / 3
    history = [
        {"y": 1, "p_estimator_a": 0.8, "p_estimator_b": 0.6,
         "p_model": 0.7, "p_market": 0.65, "p_final": 0.7,
         "evidence_class": "synthetic_fixture"},
        {"y": 0, "p_estimator_a": 0.4, "p_estimator_b": 0.3,
         "p_model": 0.35, "p_market": 0.4, "p_final": 0.35,
         "evidence_class": "kalshi_demo_archive"},
    ]
    summary = prediction_summary(history)
    assert summary["n"] == 2
    assert summary["models"]["p_estimator_a"]["n"] == 2
    assert math.isclose(summary["models"]["p_market"]["brier"], (0.35**2 + 0.4**2) / 2)
    assert set(summary["by_evidence_class"]) == {
        "synthetic_fixture", "kalshi_demo_archive",
    }


def test_trade_metrics_exclude_rejected_counterfactual_and_track_drawdown():
    records = [
        _trade("win", 8.0),
        _trade("loss", -10.0),
        _trade("win", 5.0),
        _trade("win", 100.0, decision="REJECT"),
    ]
    metrics = trade_summary(records, bankroll_usd=1000)
    assert metrics["n"] == 3
    assert metrics["wins"] == 2
    assert metrics["losses"] == 1
    assert metrics["pnl_usd"] == 3.0
    assert metrics["cost_basis_usd"] == 30.0
    assert math.isclose(metrics["roi_pct"], 10.0)
    # Equity: +8, -2, +3; peak 8, trough -2 => drawdown 10.
    assert metrics["max_drawdown_usd"] == 10.0
    assert metrics["profit_factor"] == 13.0 / 10.0
    assert metrics["risk_reward_ratio"] == (13.0 / 2) / 10.0


def test_gate_summary_separates_positive_ev_rejections():
    records = [
        _trade("win", 1.0),
        _trade(None, None, decision="REJECT"),
    ]
    records[1]["ev_per_contract"] = 0.2
    records[1]["gates"] = [
        {"gate_name": "FRESHNESS", "passed": False},
        {"gate_name": "LIQUIDITY", "passed": True},
    ]
    summary = gate_summary(records)
    freshness = next(row for row in summary["by_gate"] if row["gate"] == "FRESHNESS")
    assert freshness["evaluated"] == 2
    assert freshness["failed"] == 1
    assert freshness["failed_positive_ev"] == 1
    assert summary["gate_count_distribution"] == {10: 2}


def test_invalid_settled_rows_are_counted_not_zero_filled():
    valid = _trade("win", 4.0)
    malformed = _trade("loss", None)
    malformed["stake_usd"] = None
    metrics = trade_summary([valid, malformed])
    assert metrics["n"] == 1
    assert metrics["pnl_usd"] == 4.0
    assert metrics["cost_basis_usd"] == 10.0
    assert metrics["invalid_settled_records"] == 1
    assert metrics["roi_pct"] == 40.0


def test_invalid_probability_pairs_and_non_boolean_gates_fail_closed():
    metrics = probability_metrics([(0.5, 1), (None, 1), (1.2, 0), (0.4, 2)])
    assert metrics["n"] == 1
    assert metrics["invalid_pairs"] == 3
    gates = gate_summary([{
        "decision": "REJECT", "ev_per_contract": 0.1, "gates_total": 1,
        "gates": [{"gate_name": "FRESHNESS", "passed": "false"}],
        "failed_gates": [],
    }])
    row = gates["by_gate"][0]
    assert row["passed"] == 0
    assert row["failed"] == 1
    assert row["invalid"] == 1


def test_grouped_and_timing_summaries_keep_missing_values_explicit():
    first = _trade("win", 2.0)
    first["seconds_to_close_at_evaluation"] = 600.0
    first["gates"][0]["value"] = {"quote_age_hours": 1.5, "strictly_before_tip": True}
    first["published_before_tip"] = True
    second = _trade(None, None, decision="REJECT", league="NFL")
    second["seconds_to_close_at_evaluation"] = None
    second["gates"][0]["value"] = {"quote_age_hours": None, "strictly_before_tip": False}
    second["published_before_tip"] = False
    groups = grouped_trade_summary([first, second], "league")
    assert {row["league"] for row in groups} == {"NBA", "NFL"}
    nba = next(row for row in groups if row["league"] == "NBA")
    assert nba["n"] == 1 and nba["roi_pct"] == 20.0
    timing = timing_summary([first, second])
    assert timing["seconds_to_close"]["n"] == 1
    assert timing["quote_age_hours"]["n"] == 1
    assert timing["median_seconds_to_close"] == 600.0
    assert timing["strictly_before_tip"] == 1
    assert timing["published_before_tip"] == 1
    assert timing["strictly_before_tip_with_published_flag"] == 1
    empty = trade_summary([])
    assert empty["max_drawdown_usd"] is None
    assert empty["max_drawdown_pct_of_bankroll"] is None
    assert empty["gross_loss_usd"] == 0.0

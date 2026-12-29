"""ROI analysis engine — offline tests.

Covers the pure math and ranking logic of savehumanity/roi_analysis.py:
  * lens priority (REALIZED > MTM > MODEL) and ROI-descending ranking
  * ladder sizing + model ROI math for a known signal
  * seed-row exclusion from the money tables
  * strategy/category rollups counting only seed-excluded rows
plus an integration test (skipped when the canonical DB is absent) that
checks the recomputed realized results against the frozen replay JSON.
"""
import json
import sqlite3
import tempfile
from dataclasses import replace
from pathlib import Path

import pytest

from savehumanity.roi_analysis import (
    _is_seed_row, _best_available, _signal_metrics, _ladder_plan,
    gate_count_performance, strategy_performance, category_performance,
    build_payload, _compare_leaderboard,
)
from savehumanity.config import Config
from savehumanity.gate_tournament import evaluate_config, sweep_grid, GateConfig

CFG = Config()


def _signal_row(**kw):
    base = dict(
        id=1, ts=1798245921.5, game_id="MK-KXNBA-1", ticker="KXNBA-1-HOME",
        strategy_id="SH-STRAT-005-market-slate-neutral-fullgame-v2",
        side="yes", model_prob=0.60, market_prob=0.40, price_usd=0.40,
        ev_per_contract=None, units=0.5, decision="BET",
        game_source=None,
    )
    base.update(kw)
    return base


def _row(**overrides):
    base = dict(
        signal_id=1, seed=False, settlement_status="no_resolution",
        best_lens=None, best_roi_pct=None,
        realized_roi_pct=None, realized_net_pnl_usd=None,
        realized_cost_usd=None, realized_win=None, realized_tier=None,
        realized_gross_pnl_usd=None, realized_fee_usd=None, realized_contracts=None,
        mtm_held_price_usd=None, mtm_pnl_usd=None, mtm_roi_pct=None,
        model_pnl_usd=0.0, model_roi_pct=None, stake_usd=2.0,
        ev_per_contract=0.1, tier="Low", contracts=6, units=0.25,
        gates_passed=8, gates_total=10, decision="BET",
        strategy_id="SH-STRAT-005-market-slate-neutral-fullgame-v2",
        ticker="KXNBA-1-HOME", game_id="MK-KXNBA-1",
        side="yes", model_prob=0.60, market_prob=0.40, price_usd=0.40,
        disagreement=0.05, decision_reason="",
    )
    base.update(overrides)
    return base


# ---------------------------------------------------------------------
# pure-metric tests (offline, no DB)
# ---------------------------------------------------------------------

def test_seed_row_detection():
    assert _is_seed_row({"ticker": "KXNBA-SEED-HOME-HOME"})
    assert _is_seed_row({"ticker": "KXNBAGAME-26DEC29-HOME",
                         "game_id": "SEED-NBA-20261229-HOME"},
                        {"SEED-NBA-20261229-HOME": "SEED_SYNTHETIC"})
    assert not _is_seed_row({"ticker": "KXNBAGAME-26DEC29-HOME",
                             "game_id": "MK-KXNBAGAME-1"},
                            {"MK-KXNBAGAME-1": "kalshi_demo"})


def test_best_available_lens_priority():
    # realized beats mtm beats model
    row = _row(settlement_status="settled", mtm_roi_pct=50.0, model_roi_pct=20.0,
               realized_roi_pct=75.0)
    lens, roi = _best_available(row)
    assert lens == "realized" and roi == 75.0
    row = _row(mtm_roi_pct=50.0, model_roi_pct=20.0)
    lens, roi = _best_available(row)
    assert lens == "mtm" and roi == 50.0
    row = _row(model_roi_pct=20.0)
    lens, roi = _best_available(row)
    assert lens == "model" and roi == 20.0
    row = _row()
    lens, roi = _best_available(row)
    assert lens == "none" and roi is None


def test_ladder_plan_emits_contracts():
    sig = _signal_row(model_prob=0.60, price_usd=0.40, disagreement=0.05)
    plan = _ladder_plan(sig, CFG)
    assert plan is not None
    assert plan["tier"] in ("Medium", "High", "Low")
    assert plan["contracts"] > 0
    assert plan["stake_usd"] <= 10.0 * 1.0 + 1e-6  # 1 unit at $10 cap


def test_ladder_plan_rejects_invalid_price():
    sig = _signal_row(price_usd=0.0)
    assert _ladder_plan(sig, CFG) is None


def test_signal_metrics_model_roi_math():
    sig = _signal_row(model_prob=0.60, price_usd=0.40, disagreement=0.05)
    metrics = _signal_metrics(sig, CFG)
    plan = _ladder_plan(sig, CFG)
    assert metrics["contracts"] == plan["contracts"]
    assert metrics["stake_usd"] == plan["stake_usd"]
    # model ROI = contracts x ev / stake = ev / limit_px (stake = contracts x px)
    assert metrics["model_roi_pct"] == pytest.approx(
        plan["contracts"] * plan["ev_per_contract"] / plan["stake_usd"] * 100, abs=0.5)


def test_gate_count_performance_stable_vs_raw():
    # synthetic configs: one stable-ish with n=12 and 107% ROI, one small-sample 206%
    rows = [
        {"config": "a", "required_passes": 8, "n_bets": 12, "total_stake_usd": 20.0,
         "model_implied_pnl_usd": 21.5, "model_implied_roi_pct": 107.61,
         "stable": True, "eligible": True, "mean_ev_per_contract": 0.1,
         "halves": [{"n": 6, "mean_ev": 0.1}, {"n": 6, "mean_ev": 0.1}]},
        {"config": "b", "required_passes": 8, "n_bets": 7, "total_stake_usd": 5.0,
         "model_implied_pnl_usd": 10.3, "model_implied_roi_pct": 206.14,
         "stable": True, "eligible": False, "mean_ev_per_contract": 0.15,
         "halves": [{"n": 4, "mean_ev": 0.1}, {"n": 3, "mean_ev": 0.2}]},
    ]
    out = gate_count_performance(rows, "EMITTING(current)")
    by_k = {g["gates"]: g for g in out}
    assert by_k[8]["best_config"] == "a"                 # stable n>=10 beats raw 206%
    assert by_k[8]["best_roi_any_config"] == "b"         # raw ROI preserved
    assert by_k[8]["stable_n_ge_10_bets"] == 1


def test_strategy_performance_seed_exclusion():
    rows = [
        _row(seed=False, strategy_id="SH-X", decision="BET", realized_roi_pct=10.0,
             realized_net_pnl_usd=1.0, realized_cost_usd=10.0, realized_win=True,
             model_pnl_usd=1.5, stake_usd=10.0),
        _row(seed=True, strategy_id="SH-X", decision="BET", model_pnl_usd=9.0,
             stake_usd=9.0),
    ]
    out = strategy_performance(rows)
    assert len(out) == 1
    assert out[0]["strategy_id"] == "SH-X"
    assert out[0]["signals"] == 1                        # seed row excluded
    assert out[0]["emitted_bets"] == 1
    assert out[0]["realized_pnl_usd"] == 1.0


def test_category_performance_seed_exclusion():
    rows = [
        _row(seed=False, ticker="KXNBA-1-HOME", decision="BET", model_pnl_usd=1.0, stake_usd=5.0),
        _row(seed=True, ticker="KXNBA-SEED-1", decision="BET", model_pnl_usd=99.0, stake_usd=99.0),
    ]
    out = category_performance(rows, {"KXNBA-1-HOME": "NBA", "KXNBA-SEED-1": "NFL"})
    cats = {c["category"]: c for c in out}
    assert "NFL" not in cats                            # seed row excluded
    assert cats["NBA"]["signals"] == 1


def test_compare_leaderboard_emitting_delta():
    recomputed = {"emitting": {"n_bets": 10, "total_stake_usd": 56.32,
                              "model_implied_pnl_usd": 14.61,
                              "model_implied_roi_pct": 25.93,
                              "mtm_pnl_usd": 7.41, "stable": True},
                    "leaderboard": [{"config": "k5|prov+risk|ev0.05|disNone|px0.0",
                                     "n_bets": 12, "model_implied_roi_pct": 107.61,
                                     "stable": True}]}
    import tempfile, os
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        json.dump({"emitting": {"n_bets": 10, "total_stake_usd": 56.32,
                                "model_implied_pnl_usd": 14.61,
                                "model_implied_roi_pct": 25.93,
                                "mtm_pnl_usd": 1.39, "stable": True},
                            "leaderboard": [{"config": "k5|prov+risk|ev0.05|disNone|px0.0",
                                             "n_bets": 12, "model_implied_roi_pct": 107.61,
                                             "stable": True}]}, fh)
        path = Path(fh.name)
    try:
        out = _compare_leaderboard(recomputed, path)
        assert out["emitting_config_delta_pct"] == 0.0
        assert out["top_config_row_deltas"][0]["stored_roi_pct"] == 107.61
    finally:
        os.unlink(path)


# ---------------------------------------------------------------------
# integration test against the canonical DB (skipped if absent)
# ---------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parent.parent
DB = REPO_ROOT / "data" / "savehumanity.db"
REPLAY = REPO_ROOT / "data" / "settlement_replay__sh5b82e809.json"
BOARD = REPO_ROOT / "data" / "strategy_leaderboard__sh4b843912.json"


@pytest.mark.skipif(not DB.exists(), reason="canonical DB not present")
def test_build_payload_reproduces_frozen_replay():
    payload = build_payload(DB, REPLAY if REPLAY.exists() else None,
                            BOARD if BOARD.exists() else None,
                            finals_db_path=None, top_n=25)
    hc = payload["headline"]
    # frozen replay contract (SH-5B82E809-SETTLEMENT-REPLAY-v2)
    assert hc["settled_signals"] == 51
    assert hc["emitted_bet_realized_net_pnl_usd"] == pytest.approx(2.13, abs=0.02)
    assert hc["emitted_bet_realized_roi_pct"] == pytest.approx(9.01, abs=0.05)
    # ranking invariants
    assert payload["rankings"]["top_best_available"][0]["best_lens"] == "realized"
    assert payload["headline"]["signals_money_ranking"] == 177
    # emitting config must reproduce the frozen stored leaderboard value
    assert payload["emitting_config"]["n_bets"] == 10
    assert payload["emitting_config"]["model_implied_roi_pct"] == pytest.approx(25.93, abs=0.01)

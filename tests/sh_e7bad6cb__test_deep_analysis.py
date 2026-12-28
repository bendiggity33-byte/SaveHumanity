"""Tests for sh_e7bad6cb deep-analysis engine (session arena/e7bad6cb-savehumanity)."""
import importlib.util
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location(
    "sh_e7bad6cb_deep", os.path.join(ROOT, "src/sh_e7bad6cb__deep_analysis.py"))
da = importlib.util.module_from_spec(spec)
spec.loader.exec_module(da)


def test_pearson_perfect_and_none():
    assert da.pearson([1, 2, 3, 4], [2, 4, 6, 8]) == 1.0
    assert da.pearson([1, 2, 3, 4], [8, 6, 4, 2]) == -1.0
    assert da.pearson([1, 2], [1, 2]) is None
    assert da.pearson([1, 1, 1], [1, 2, 3]) is None


def test_brier_logloss_known_values():
    assert da.brier([1.0, 0.0], [1, 0]) == 0.0
    assert da.brier([0.5, 0.5], [1, 0]) == pytest.approx(0.25)
    assert da.log_loss([0.5, 0.5], [1, 0]) == pytest.approx(0.6931, abs=1e-3)
    assert da.brier([], []) is None


def test_stake_pnl_one_unit_geometry():
    # 1 unit = $10 stake; price 0.50 -> 20 contracts; win -> +$10, loss -> -$10
    assert da.stake_pnl(0.50, True, 1.0) == 10.0
    assert da.stake_pnl(0.50, False, 1.0) == -10.0
    assert da.stake_pnl(0.25, True, 0.5) == 15.0  # $5 stake buys 20 contracts


def test_equity_stats_drawdown():
    st = da.equity_stats([10, -5, -8, 3])
    assert st["pnl_usd"] == 0.0
    assert st["max_drawdown_usd"] == 13.0
    assert st["win_rate"] == 0.5


def test_verify_chain_detects_break():
    rows = [{"hash": "a" * 64, "prev_hash": "0" * 64},
            {"hash": "b" * 64, "prev_hash": "a" * 64}]
    assert da.verify_chain(rows)["ok"] is True
    rows[1]["prev_hash"] = "z" * 64
    v = da.verify_chain(rows)
    assert v["ok"] is False and v["linkage_breaks"] == [1]


def test_settled_join_uses_trade_hash():
    a = {"ledger": [
        {"type": "pick_hash", "game_id": "G1", "hash": "p" * 64, "prev_hash": "0" * 64},
        {"type": "trade", "game_id": "G1", "hash": "t" * 64, "prev_hash": "p" * 64,
         "side": "yes", "market_price": 0.5, "model_prob": 0.6},
        {"type": "settlement", "pick_hash": "t" * 64, "hash": "s" * 64,
         "prev_hash": "t" * 64, "outcome": "yes", "pnl_usd": 7.5},
    ], "bt_ledger": []}
    live, _ = da.settled_trades(a)
    assert live[0]["pnl_usd"] == 7.5 and live[0]["won"] is True


def test_staking_systems_rank_and_cap():
    trades = [{"market_price": 0.5, "model_prob": 0.7, "won": True, "disagreement": 0.01},
              {"market_price": 0.5, "model_prob": 0.7, "won": False, "disagreement": 0.01}]
    out = da.staking_backtest(trades)
    assert out["n_usable"] == 2
    assert out["flat_1unit"]["pnl_usd"] == 0.0
    assert out["best_system"] in out


def test_artifacts_load_real_repo_data():
    a = da.load_artifacts()
    assert len(a["ledger"]) >= 31
    assert len(a["sim_results"]) >= 1
    assert len(a["finals"]) >= 1
    live, bt = da.settled_trades(a)
    assert len(live) >= 15
    settled = [t for t in live if t.get("pnl_usd") is not None]
<<<<<<< HEAD
    # Settled-trade count grows as the canonical pipeline settles picks
    # (1 at authoring, 12+ since) — assert the known settlement is present
    # and hash-joined instead of a frozen count (defect fix, claim #207: the
    # frozen count blocked the consolidated canonical cycle's unit-test step).
    assert len(settled) >= 1
    assert any(t["pnl_usd"] == -2.39 for t in settled)  # joined via trade hash
=======
    assert any(t["pnl_usd"] == -2.39 for t in settled)  # known trade joined via trade hash; count grows with settlements
>>>>>>> origin/main
    assert da.verify_chain(a["ledger"])["ok"] is True


def test_gate_threshold_is_75pct_of_ten():
    assert da.GATE_THRESHOLD == 0.75
    a = da.load_artifacts()
    gates = da.gate_ablation(a, *da.settled_trades(a))
    assert len(gates["rows"]) == 10

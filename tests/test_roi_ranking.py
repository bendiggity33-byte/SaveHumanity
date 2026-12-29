"""Tests for savehumanity.roi_ranking (Kalshi GitHub 4.0 ROI ranking).

Expected values are hand-computed from the fixture rows built here; the
two-trade realized example mirrors the live demo book's first two closed
trades ($2.50 stake -> -$1.25, $2.34 stake -> +$0.66).
"""
import json
import sqlite3

import pytest

from savehumanity.roi_ranking import (
    MIN_RANKED_N,
    bootstrap_mean_ci,
    build_rankings,
    expected_roi_pct,
    max_drawdown_usd,
    realized_ranking,
    render_markdown,
    t_stat,
    wilson_ci,
)


def _trade(tid, strategy="S1", status="closed", contracts=10, price=0.25,
           pnl=-1.25, signal_id=None):
    return {"id": tid, "signal_id": signal_id, "strategy_id": strategy,
            "status": status, "contracts": contracts, "price_usd": price,
            "pnl_usd": pnl, "outcome": None, "settled_at": None}


def _signal(sid, strategy="S1", decision="BET", ticker="KXTEST-1",
            price=0.25, ev=0.05, model_prob=0.32, gates_passed=9,
            gates_total=10, game_id="G1"):
    return {"id": sid, "ticker": ticker, "game_id": game_id,
            "strategy_id": strategy, "side": "yes", "decision": decision,
            "price_usd": price, "ev_per_contract": ev,
            "model_prob": model_prob, "gates_passed": gates_passed,
            "gates_total": gates_total}


# --------------------------------------------------------------------------
# pure helpers
# --------------------------------------------------------------------------

def test_expected_roi_math():
    assert expected_roi_pct(0.05, 0.25) == 20.0
    assert expected_roi_pct(-0.05, 0.25) == -20.0
    assert expected_roi_pct(0.05, 0.0) is None
    assert expected_roi_pct(None, 0.25) is None


def test_wilson_ci_bounds():
    lo, hi = wilson_ci(1, 2)
    assert 0.0 < lo < 0.5 < hi < 1.0
    assert wilson_ci(0, 0) == (None, None)


def test_bootstrap_deterministic_and_degenerate():
    vals = [0.05, 0.10, -0.02, 0.08, 0.03]
    assert bootstrap_mean_ci(vals) == bootstrap_mean_ci(vals)
    lo, hi = bootstrap_mean_ci(vals)
    assert lo <= hi
    lo, hi = bootstrap_mean_ci([0.1] * 10)
    assert lo == pytest.approx(0.1) and hi == pytest.approx(0.1)
    assert bootstrap_mean_ci([]) == (None, None)


def test_t_stat_and_drawdown():
    assert t_stat([0.1, 0.1, 0.1]) is None          # zero variance
    assert t_stat([0.1]) is None
    assert t_stat([0.05, 0.06, 0.04, 0.05, 0.055]) > 5
    assert max_drawdown_usd([1.0, -0.5, -1.0, 2.0]) == 1.5
    assert max_drawdown_usd([]) == 0.0


# --------------------------------------------------------------------------
# realized ranking
# --------------------------------------------------------------------------

def test_realized_roi_hand_computed():
    # Mirrors live book trades 1-2: stakes $2.50 and $2.34.
    trades = [_trade(1, contracts=125, price=0.02, pnl=-1.25),
              _trade(2, contracts=6, price=0.39, pnl=0.66)]
    rows = realized_ranking(trades)
    assert len(rows) == 1
    r = rows[0]
    assert r["n_finished"] == 2 and r["wins"] == 1
    assert r["stake_usd"] == pytest.approx(4.84, abs=0.01)
    assert r["pnl_usd"] == pytest.approx(-0.59, abs=0.01)
    assert r["roi_pct"] == pytest.approx(-12.19, abs=0.05)
    assert r["win_rate_pct"] == 50.0
    assert r["status"] == "PROVISIONAL"            # 2 < MIN_RANKED_N


def test_realized_ignores_open_trades_and_unfinished_pnl():
    trades = [_trade(1, status="executed", pnl=None),
              _trade(2, status="resting", pnl=None),
              _trade(3, status="closed", pnl=1.0, contracts=10, price=0.5)]
    r = realized_ranking(trades)[0]
    assert r["n_finished"] == 1 and r["n_open"] == 2
    assert r["roi_pct"] == pytest.approx(20.0)


def test_ranked_threshold_and_sort_order():
    assert MIN_RANKED_N == 30
    many = [_trade(i, strategy="BIG", pnl=0.5, contracts=10, price=0.1)
            for i in range(1, 31)]
    few = [_trade(100, strategy="SMALL", pnl=9.0, contracts=10, price=0.1)]
    rows = realized_ranking(many + few)
    # RANKED (30 trades, +50% ROI) outranks PROVISIONAL (1 trade, +900%).
    assert rows[0]["strategy_id"] == "BIG" and rows[0]["status"] == "RANKED"
    assert rows[1]["strategy_id"] == "SMALL"


# --------------------------------------------------------------------------
# end-to-end over a temp DB
# --------------------------------------------------------------------------

SCHEMA = """
CREATE TABLE signals (id INTEGER PRIMARY KEY, ts REAL, game_id TEXT,
  ticker TEXT, strategy_id TEXT, side TEXT, model_prob REAL,
  market_prob REAL, price_usd REAL, ev_per_contract REAL, units REAL,
  decision TEXT, decision_reason TEXT, created_at REAL);
CREATE TABLE validation_gates (id INTEGER PRIMARY KEY, signal_id INTEGER,
  gate_name TEXT, passed INTEGER, value REAL, detail TEXT);
CREATE TABLE trades (id INTEGER PRIMARY KEY, signal_id INTEGER,
  client_order_id TEXT, ticker TEXT, side TEXT, contracts REAL,
  price_usd REAL, units REAL, strategy_id TEXT, category TEXT, league TEXT,
  status TEXT, entry_reason TEXT, exit_reason TEXT, placed_at REAL,
  settled_at REAL, outcome TEXT, pnl_usd REAL, kalshi_order_id TEXT,
  source TEXT);
"""


def _seed_db(path, signals, trades, gates_per_signal=10):
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    for s in signals:
        conn.execute(
            "INSERT INTO signals VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (s["id"], 0.0, s["game_id"], s["ticker"], s["strategy_id"],
             s["side"], s["model_prob"], s["price_usd"], s["price_usd"],
             s["ev_per_contract"], 0.25, s["decision"], "", 0.0))
        for g in range(gates_per_signal):
            conn.execute(
                "INSERT INTO validation_gates (signal_id, gate_name, passed) "
                "VALUES (?,?,?)", (s["id"], f"G{g}", 1 if g < 9 else 0))
    for t in trades:
        conn.execute(
            "INSERT INTO trades (id, signal_id, ticker, side, contracts, "
            "price_usd, units, strategy_id, category, league, status, "
            "placed_at, settled_at, outcome, pnl_usd, source) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (t["id"], t.get("signal_id"), t["ticker"], "yes", t["contracts"],
             t["price_usd"], 0.25, t["strategy_id"], "NBA", None,
             t["status"], 0.0, None, None, t["pnl_usd"], "kalshi_demo"))
    conn.commit()
    conn.close()


@pytest.fixture
def tmp_db(tmp_path):
    path = str(tmp_path / "test.db")
    signals = [
        _signal(1, price=0.02, ev=0.2394),                    # penny BET
        _signal(2, price=0.39, ev=0.0784),                    # BET
        _signal(3, ticker="KXNRA-SEED-AAA", game_id="SEED-G",  # fixture
                price=0.50, ev=0.90),
        _signal(4, decision="REJECT", ev=0.50),               # not a bet
    ]
    trades = [
        {**_trade(1, contracts=125, price=0.02, pnl=-1.25, signal_id=1),
         "ticker": "KXTEST-1"},
        {**_trade(2, contracts=6, price=0.39, pnl=0.66, signal_id=2),
         "ticker": "KXTEST-2"},
        {**_trade(3, status="executed", pnl=None, signal_id=2),
         "ticker": "KXTEST-2"},
    ]
    _seed_db(path, signals, trades)
    return path


def test_end_to_end_payload_and_markdown(tmp_db):
    p = build_rankings(tmp_db, tournament_json="/nonexistent/snap.json")
    assert p["counts"] == {"signals_total": 4, "signals_fixture_excluded": 1,
                           "trades_total": 3, "trades_finished": 2,
                           "trades_open": 1}
    exp = p["expected_by_strategy"][0]
    assert exp["n_bet_signals"] == 2                 # seed + REJECT excluded
    assert exp["n_penny_price"] == 1
    assert exp["mean_ev_ci95"] is not None
    best = p["best_signals"]
    assert best[0]["signal_id"] == 1 and best[0]["penny_price"] is True
    assert best[0]["realized"]["roi_pct"] == pytest.approx(-50.0, abs=0.1)
    assert best[0]["gates"] == "9/10"
    assert any("seed/fixture" in c for c in p["caveats"])
    assert any("no recorded win/loss outcome" in c for c in p["caveats"])

    md = render_markdown(p)
    for needle in ("REALIZED ROI", "EXPECTED ROI", "Gate configurations",
                   "Best individual signals", "Reproduce these numbers",
                   "PROVISIONAL", "penny"):
        assert needle in md
    # JSON-serializable payload (machine deliverable)
    json.dumps(p)


def test_empty_db_is_safe(tmp_path):
    path = str(tmp_path / "empty.db")
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()
    p = build_rankings(path, tournament_json="/nonexistent/snap.json")
    assert p["realized_by_strategy"] == []
    assert p["expected_by_strategy"] == []
    assert "No finished trades yet" in render_markdown(p)


def test_missing_db_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        build_rankings(str(tmp_path / "nope.db"))

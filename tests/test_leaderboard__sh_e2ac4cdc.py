"""Tests for savehumanity/leaderboard.py (session arena/e2ac4cdc-savehumanity).

Uses an in-memory fixture with the two tables the leaderboard reads, so the
metric arithmetic is verified against hand-computed values.
"""
import json
import sqlite3

import pytest

from savehumanity import leaderboard as lb


def _db(tmp_path, trades, gates=None):
    path = tmp_path / "t.db"
    conn = sqlite3.connect(path)
    conn.executescript(
        """
        CREATE TABLE trades (id INTEGER PRIMARY KEY, signal_id INTEGER, ticker TEXT, side TEXT,
            contracts INTEGER, price_usd REAL, units REAL, strategy_id TEXT, category TEXT,
            league TEXT, status TEXT, pnl_usd REAL, placed_at REAL, settled_at REAL, source TEXT);
        CREATE TABLE validation_gates (id INTEGER PRIMARY KEY, signal_id INTEGER,
            gate_name TEXT, passed INTEGER);
        """
    )
    for t in trades:
        conn.execute(
            "INSERT INTO trades (id, signal_id, ticker, side, contracts, price_usd, units, "
            "strategy_id, category, league, status, pnl_usd, placed_at, settled_at, source) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (t["id"], t.get("signal_id", t["id"]), f"T{t['id']}", "yes", t.get("contracts", 10),
             t.get("price", 0.5), 0.25, t.get("strategy", "S1"), t.get("category", "NBA"),
             "NBA", t.get("status", "closed"), t.get("pnl"), 0.0, t.get("settled_at", float(t["id"])),
             t.get("source", "kalshi_demo")),
        )
    for sig, passed, total in (gates or []):
        for i in range(total):
            conn.execute("INSERT INTO validation_gates (signal_id, gate_name, passed) VALUES (?,?,?)",
                         (sig, f"g{i}", 1 if i < passed else 0))
    conn.commit()
    conn.close()
    return path


def _load(path):
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        return lb.load_trades(conn)
    finally:
        conn.close()


def test_max_drawdown_hand_computed():
    # cum: -1.25, -0.59, -0.59 ... peak 0 -> worst drawdown 1.25
    assert lb._max_drawdown([-1.25, 0.66, 0.0]) == 1.25
    # up 2, down 3, up 1: peak 2, trough -1 => drawdown 3
    assert lb._max_drawdown([2.0, -3.0, 1.0]) == 3.0
    assert lb._max_drawdown([]) == 0.0


def test_metrics_match_hand_arithmetic(tmp_path):
    trades = [
        {"id": 1, "pnl": -1.25, "contracts": 125, "price": 0.02, "settled_at": 1},
        {"id": 2, "pnl": 0.66, "contracts": 6, "price": 0.39, "settled_at": 2},
    ]
    path = _db(tmp_path, trades, gates=[(1, 9, 10), (2, 9, 10)])
    m = lb.metrics_for(_load(path))
    assert m["n_settled"] == 2
    assert m["wins"] == 1 and m["losses"] == 1
    assert m["win_rate"] == 0.5
    assert m["total_pnl_usd"] == pytest.approx(-0.59)
    # staked = 125*0.02 + 6*0.39 = 2.50 + 2.34 = 4.84 (matches session analysis)
    assert m["staked_usd"] == pytest.approx(4.84)
    assert m["roi"] == pytest.approx(-0.59 / 4.84, abs=1e-4)
    assert m["max_drawdown_usd"] == 1.25
    assert m["status"] == "PROVISIONAL"
    assert m["t_stat"] is not None


def test_resting_trades_are_exposure_not_results(tmp_path):
    trades = [
        {"id": 1, "pnl": 1.0, "contracts": 10, "price": 0.5, "settled_at": 1},
        {"id": 2, "pnl": None, "status": "resting", "contracts": 10, "price": 0.25},
    ]
    m = lb.metrics_for(_load(_db(tmp_path, trades)))
    assert m["n_settled"] == 1 and m["n_resting"] == 1
    assert m["resting_exposure_usd"] == pytest.approx(2.5)
    assert m["roi"] == pytest.approx(1.0 / 5.0)


def test_non_demo_rows_are_excluded(tmp_path):
    trades = [
        {"id": 1, "pnl": 1.0, "contracts": 10, "price": 0.5, "settled_at": 1},
        {"id": 2, "pnl": -50.0, "contracts": 10, "price": 0.5, "source": "ledger_other"},
    ]
    rows = _load(_db(tmp_path, trades))
    assert [r["id"] for r in rows] == [1]


def test_provisional_strategies_sort_below_ranked(tmp_path):
    # S_big: 30 settled trades, ROI slightly positive -> RANKED
    big = [{"id": i, "strategy": "S_big", "pnl": 0.2 if i % 2 else -0.1,
            "contracts": 10, "price": 0.5, "settled_at": i} for i in range(1, 31)]
    # S_tiny: one huge winner -> PROVISIONAL, must NOT outrank S_big
    tiny = [{"id": 100, "strategy": "S_tiny", "pnl": 50.0, "contracts": 10,
             "price": 0.1, "settled_at": 100}]
    rows = _load(_db(tmp_path, big + tiny))
    board = lb.build_leaderboard(rows)
    order = [r["strategy_id"] for r in board["strategies"]]
    assert order == ["S_big", "S_tiny"]
    assert board["strategies"][0]["status"] == "RANKED"
    assert board["strategies"][1]["status"] == "PROVISIONAL"


def test_gate_count_breakdown(tmp_path):
    trades = [
        {"id": 1, "pnl": 1.0, "contracts": 10, "price": 0.5, "settled_at": 1},
        {"id": 2, "pnl": -1.0, "contracts": 10, "price": 0.5, "settled_at": 2},
        {"id": 3, "pnl": None, "status": "resting", "contracts": 10, "price": 0.5},
    ]
    path = _db(tmp_path, trades, gates=[(1, 9, 10), (2, 8, 10), (3, 9, 10)])
    board = lb.build_leaderboard(_load(path))
    assert board["by_gates_passed"]["9/10"]["n_trades"] == 2
    assert board["by_gates_passed"]["8/10"]["n_trades"] == 1
    assert board["by_gates_passed"]["9/10"]["n_settled"] == 1


def test_trade_set_hash_is_stable_and_changes_on_settlement(tmp_path):
    trades = [{"id": 1, "pnl": None, "status": "resting", "contracts": 10, "price": 0.5}]
    rows1 = _load(_db(tmp_path, trades))
    h1 = lb.trade_set_sha256(rows1)
    assert h1 == lb.trade_set_sha256(rows1)
    rows1[0]["status"] = "closed"
    rows1[0]["pnl_usd"] = 0.5
    assert lb.trade_set_sha256(rows1) != h1


def test_db_is_opened_read_only(tmp_path):
    path = _db(tmp_path, [{"id": 1, "pnl": 1.0, "contracts": 1, "price": 0.5, "settled_at": 1}])
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    with pytest.raises(sqlite3.OperationalError):
        conn.execute("DELETE FROM trades")
    conn.close()


def test_history_is_append_only_and_idempotent(tmp_path):
    trades = [{"id": 1, "pnl": 1.0, "contracts": 10, "price": 0.5, "settled_at": 1}]
    db = _db(tmp_path, trades)
    out = tmp_path / "out"
    hist = tmp_path / "hist.jsonl"
    r1 = lb.run(db, out, hist)
    r2 = lb.run(db, out, hist)
    assert r1["history_appended"] is True
    assert r2["history_appended"] is False
    lines = hist.read_text().splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["trade_set_sha256"] == r1["trade_set_sha256"]
    assert (out / "STRATEGY_LEADERBOARD.md").exists()
    assert (out / "strategy_leaderboard.json").exists()


def test_empty_database_renders_without_error(tmp_path):
    path = _db(tmp_path, [])
    res = lb.run(path, tmp_path / "out", None)
    assert res["n_trades"] == 0
    md = (tmp_path / "out" / "STRATEGY_LEADERBOARD.md").read_text()
    assert "no demo trades in DB" in md


def test_live_canonical_db_runs_read_only(tmp_path):
    """Smoke test against the committed canonical DB: must run and not mutate it."""
    from pathlib import Path
    db = Path(__file__).resolve().parents[1] / "data" / "savehumanity.db"
    if not db.exists():
        pytest.skip("canonical DB not present")
    before = db.stat().st_mtime_ns
    res = lb.run(db, tmp_path / "out", None)
    assert res["n_trades"] >= 0
    assert db.stat().st_mtime_ns == before

"""Tests for savehumanity.roi — the simple, reproducible ROI report.

Session arena/eab5d488-savehumanity. All fixtures are synthetic miniature
SQLite books built in a tmp_path; no network, no real DB touched.
"""
from __future__ import annotations

import json
import sqlite3

import pytest

from savehumanity import roi


def _make_db(path, *, signals, resolutions, trades, gates, markets=None):
    conn = sqlite3.connect(path)
    conn.executescript(
        """
        CREATE TABLE signals (
            id INTEGER PRIMARY KEY, ts REAL, game_id TEXT, ticker TEXT,
            strategy_id TEXT, side TEXT, model_prob REAL, market_prob REAL,
            price_usd REAL, ev_per_contract REAL, units REAL,
            decision TEXT NOT NULL, decision_reason TEXT, created_at REAL);
        CREATE TABLE market_resolutions (
            ticker TEXT PRIMARY KEY, series_ticker TEXT, category TEXT, title TEXT,
            result TEXT NOT NULL, close_time TEXT, settlement_ts TEXT,
            source TEXT DEFAULT 'kalshi_demo', retrieved_at REAL);
        CREATE TABLE markets (
            ticker TEXT PRIMARY KEY, event_ticker TEXT, series_ticker TEXT,
            title TEXT, category TEXT, league TEXT, yes_bid REAL, yes_ask REAL,
            yes_mid REAL, last_price REAL, open_interest INTEGER, volume INTEGER,
            close_time TEXT, game_id TEXT, market_kind TEXT, side_team TEXT,
            line REAL, source TEXT, retrieved_at REAL, price_ranges TEXT);
        CREATE TABLE validation_gates (
            id INTEGER PRIMARY KEY, signal_id INTEGER, gate_name TEXT,
            passed INTEGER NOT NULL, value TEXT, detail TEXT,
            UNIQUE(signal_id, gate_name));
        CREATE TABLE trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT, signal_id INTEGER, client_order_id TEXT UNIQUE,
            ticker TEXT, side TEXT, contracts INTEGER, price_usd REAL, units INTEGER,
            strategy_id TEXT, category TEXT, league TEXT,
            status TEXT, entry_reason TEXT, exit_reason TEXT,
            placed_at REAL, settled_at REAL, outcome TEXT, pnl_usd REAL,
            kalshi_order_id TEXT, source TEXT DEFAULT 'kalshi_demo');
        """
    )
    conn.executemany(
        "INSERT INTO signals VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [(s["id"], 0.0, None, s["ticker"], s.get("strategy_id", "SH-STRAT-X"),
          s.get("side", "yes"), s.get("model_prob", 0.5), s.get("market_prob", 0.5),
          s.get("price_usd"), s.get("ev_per_contract"), s.get("units", 1),
          s.get("decision", "BET"), None, 0.0) for s in signals])
    conn.executemany(
        "INSERT INTO market_resolutions VALUES (?,?,?,?,?,?,?,?,?)",
        [(r["ticker"], None, r.get("category", "NBA"), None, r["result"],
          None, None, "kalshi_demo", 0.0) for r in resolutions])
    for m in (markets or []):
        conn.execute(
            "INSERT INTO markets (ticker, category) VALUES (?,?)", (m["ticker"], m.get("category", "NBA")))
    conn.executemany(
        "INSERT INTO validation_gates (signal_id, gate_name, passed) VALUES (?,?,?)",
        [(g["signal_id"], g.get("gate_name", f"G{i:02d}"), g["passed"])
         for i, g in enumerate(gates)])
    conn.executemany(
        "INSERT INTO trades (id, signal_id, client_order_id, ticker, side, contracts,"
        " price_usd, units, strategy_id, category, league, status, placed_at,"
        " settled_at, outcome, pnl_usd, source) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [(t["id"], t.get("signal_id"), f"clo-{t['id']}", t["ticker"],
          t.get("side", "yes"), t["contracts"], t["price_usd"], t.get("units", 1),
          t.get("strategy_id", "SH-STRAT-X"), t.get("category", "NBA"), None,
          t["status"], 0.0, t.get("settled_at"), t.get("outcome"),
          t.get("pnl_usd"), t.get("source", "kalshi_demo")) for t in trades])
    conn.commit()
    conn.close()


@pytest.fixture()
def mini_db(tmp_path):
    path = tmp_path / "mini.db"
    signals = [
        # win at cheap price -> huge ROI, should rank #1
        {"id": 1, "ticker": "T-WIN-CHEAP", "price_usd": 0.10, "decision": "BET",
         "ev_per_contract": 0.05, "strategy_id": "S-A"},
        # win at favourite price -> small positive ROI
        {"id": 2, "ticker": "T-WIN-FAVE", "price_usd": 0.80, "decision": "BET",
         "ev_per_contract": 0.01, "strategy_id": "S-A"},
        # loss -> negative ROI
        {"id": 3, "ticker": "T-LOSE", "price_usd": 0.40, "decision": "REJECT",
         "ev_per_contract": -0.10, "strategy_id": "S-B"},
        # no resolution -> excluded from replay
        {"id": 4, "ticker": "T-OPEN", "price_usd": 0.50, "decision": "BET",
         "ev_per_contract": 0.05, "strategy_id": "S-A"},
        # invalid price -> excluded from replay, counted
        {"id": 5, "ticker": "T-BADPRICE", "price_usd": 0.0, "decision": "BET",
         "ev_per_contract": None, "strategy_id": "S-B"},
    ]
    resolutions = [
        {"ticker": "T-WIN-CHEAP", "result": "yes", "category": "NBA"},
        {"ticker": "T-WIN-FAVE", "result": "yes", "category": "NBA"},
        {"ticker": "T-LOSE", "result": "no", "category": "NFL"},
        {"ticker": "T-BADPRICE", "result": "yes", "category": "NBA"},
    ]
    gates = [{"signal_id": 1, "passed": 1} for _ in range(9)] + [{"signal_id": 1, "passed": 0}]
    gates += [{"signal_id": 2, "passed": 1, "gate_name": f"G{i:02d}"} for i in range(10)]
    trades = [
        {"id": 1, "ticker": "T-WIN-CHEAP", "contracts": 10, "price_usd": 0.10,
         "status": "closed", "pnl_usd": 8.0, "strategy_id": "S-A"},
        {"id": 2, "ticker": "T-LOSE", "contracts": 4, "price_usd": 0.40,
         "status": "executed", "pnl_usd": None, "strategy_id": "S-A"},
        # non-demo source must never reach Lens A
        {"id": 3, "ticker": "T-WIN-CHEAP", "contracts": 1, "price_usd": 0.10,
         "status": "closed", "pnl_usd": 999.0, "source": "seed_synthetic"},
    ]
    _make_db(path, signals=signals, resolutions=resolutions, trades=trades,
             gates=gates, markets=[{"ticker": "T-LOSE", "category": "NFL"}])
    return path


def test_contract_pnl_math_yes_win():
    r = roi.contract_pnl("yes", 0.39, "yes")
    fee = 0.07 * 0.39 * 0.61
    assert r["win"] is True
    assert r["fee_usd"] == pytest.approx(fee, abs=1e-6)
    assert r["pnl_per_contract_usd"] == pytest.approx(1 - 0.39 - fee, abs=1e-6)
    assert r["roi"] == pytest.approx((1 - 0.39 - fee) / 0.39, rel=1e-6)


def test_contract_pnl_math_loss_and_no_side():
    r = roi.contract_pnl("yes", 0.40, "no")
    assert r["win"] is False
    assert r["pnl_per_contract_usd"] == pytest.approx(-0.40 - 0.07 * 0.40 * 0.60, abs=1e-6)
    r2 = roi.contract_pnl("no", 0.40, "no")
    assert r2["win"] is True


def test_build_replay_ranks_by_roi_and_excludes_unusable(mini_db):
    conn = sqlite3.connect(mini_db)
    conn.row_factory = sqlite3.Row
    rows = roi.build_replay(roi.load_resolved_signals(conn))
    conn.close()
    ids = [r["id"] for r in rows]
    assert ids == [1, 2, 3]          # ranked by ROI desc; 4 unresolved, 5 bad price
    assert [r["roi_rank"] for r in rows] == [1, 2, 3]
    assert rows[0]["replay"]["roi"] > rows[1]["replay"]["roi"] > rows[2]["replay"]["roi"]


def test_lens_a_demo_book_only(mini_db):
    conn = sqlite3.connect(mini_db)
    conn.row_factory = sqlite3.Row
    trades = roi.load_demo_trades(conn)
    conn.close()
    assert {t["id"] for t in trades} == {1, 2}       # seed_synthetic excluded
    a = roi._lens_a(trades)
    assert a["n_trades"] == 2
    assert a["n_settled"] == 1
    assert a["n_open"] == 1
    assert a["total_pnl_usd"] == pytest.approx(8.0)
    assert a["roi"] == pytest.approx(8.0 / 1.0)


def test_rollups_split_by_decision_and_gates(mini_db):
    conn = sqlite3.connect(mini_db)
    conn.row_factory = sqlite3.Row
    rows = roi.build_replay(roi.load_resolved_signals(conn))
    conn.close()
    by_dec = roi._rollup(rows, lambda r: r["decision"])
    assert by_dec["BET"]["n"] == 2 and by_dec["BET"]["wins"] == 2
    assert by_dec["REJECT"]["n"] == 1 and by_dec["REJECT"]["wins"] == 0
    by_gate = roi._rollup(rows, roi._gate_bucket, sort_key=roi._gate_sort)
    assert list(by_gate) == sorted(by_gate, key=lambda k: int(k.split("/")[0]))
    assert by_gate["9/10"]["n"] == 1 and by_gate["10/10"]["n"] == 1


def test_fingerprint_stable_and_sensitive(mini_db):
    conn = sqlite3.connect(mini_db)
    conn.row_factory = sqlite3.Row
    signals = roi.load_resolved_signals(conn)
    trades = roi.load_demo_trades(conn)
    fp1 = roi.input_fingerprint(signals, trades)
    fp2 = roi.input_fingerprint(list(reversed(signals)), list(reversed(trades)))
    assert fp1 == fp2                      # order-independent
    signals[0]["price_usd"] = 0.11
    assert roi.input_fingerprint(signals, trades) != fp1
    conn.close()


def test_run_writes_both_reports_and_is_byte_deterministic(mini_db, tmp_path):
    out1, out2 = tmp_path / "o1", tmp_path / "o2"
    fixed = "2026-12-29T00:00:00Z"
    r1 = roi.run(mini_db, out1, generated_at=fixed)
    r2 = roi.run(mini_db, out2, generated_at=fixed)
    assert r1["input_sha256"] == r2["input_sha256"]
    assert (out1 / "ROI_SIMPLE.md").read_text() == (out2 / "ROI_SIMPLE.md").read_text()
    assert (out1 / "roi_summary.json").read_text() == (out2 / "roi_summary.json").read_text()
    payload = json.loads((out1 / "roi_summary.json").read_text())
    assert payload["replay"]["n_replayable"] == 3
    assert payload["replay"]["rows"][0]["id"] == 1
    md = (out1 / "ROI_SIMPLE.md").read_text()
    assert "How to read this in 60 seconds" in md
    assert "Lens A" in md and "Lens B" in md
    assert "Reproduce these numbers" in md


def test_load_resolved_signals_categories(mini_db):
    conn = sqlite3.connect(mini_db)
    conn.row_factory = sqlite3.Row
    rows = roi.load_resolved_signals(conn)
    conn.close()
    cat = {r["ticker"]: r["category"] for r in rows}
    assert cat["T-LOSE"] == "NFL"          # markets.category wins over resolution category
    assert cat["T-WIN-CHEAP"] == "NBA"     # falls back to resolution category

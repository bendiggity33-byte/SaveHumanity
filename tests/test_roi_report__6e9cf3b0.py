"""Tests for savehumanity/roi_report.py — simple, reproducible ROI ranking.

Unit tests run against a synthetic in-memory DB so every number is hand-checkable.
Smoke tests run against the committed canonical DB (data/savehumanity.db, read-only)
and assert the committed artifacts are byte-identical to a fresh recompute.
"""
from __future__ import annotations

import csv
import io
import json
import sqlite3
from pathlib import Path

import pytest

from savehumanity import roi_report

REPO = Path(__file__).resolve().parents[1]
REAL_DB = REPO / "data" / "savehumanity.db"

DDL = """
CREATE TABLE signals (id INTEGER PRIMARY KEY, ts REAL, game_id TEXT, ticker TEXT,
  strategy_id TEXT, side TEXT, model_prob REAL, market_prob REAL, price_usd REAL,
  ev_per_contract REAL, units REAL, decision TEXT NOT NULL, decision_reason TEXT, created_at REAL);
CREATE TABLE validation_gates (id INTEGER PRIMARY KEY AUTOINCREMENT, signal_id INTEGER,
  gate_name TEXT, passed INTEGER NOT NULL, value TEXT, detail TEXT,
  UNIQUE(signal_id, gate_name));
CREATE TABLE trades (id INTEGER PRIMARY KEY AUTOINCREMENT, signal_id INTEGER,
  client_order_id TEXT UNIQUE, ticker TEXT, side TEXT, contracts INTEGER, price_usd REAL,
  units REAL, strategy_id TEXT, category TEXT, league TEXT, status TEXT,
  entry_reason TEXT, exit_reason TEXT, placed_at REAL, settled_at REAL, outcome TEXT,
  pnl_usd REAL, kalshi_order_id TEXT, source TEXT DEFAULT 'kalshi_demo');
CREATE TABLE market_resolutions (ticker TEXT PRIMARY KEY, series_ticker TEXT, category TEXT,
  title TEXT, result TEXT NOT NULL, close_time TEXT, settlement_ts TEXT,
  source TEXT, retrieved_at REAL);
"""

SIGNALS = [
    # id, ticker, strategy, side, model_p, market_p, price, ev, decision
    (1, "KXTEST-AAA", "S1", "yes", 0.70, 0.60, 0.50, 0.20, "BET"),
    (2, "KXTEST-BBB", "S1", "yes", 0.30, 0.40, 0.80, -0.50, "REJECT"),
    (3, "KXTEST-CCC", "S2", "yes", 0.90, 0.85, 0.25, 0.65, "BET"),
    (4, "KXTEST-DDD", "S2", "yes", 0.50, 0.50, 0.10, -0.10, "REJECT"),  # unresolved
]
TRADES = [
    # signal 1: closed winner; signal 3: closed loser
    (1, "t-1", "KXTEST-AAA", "yes", 10, 0.50, "S1", "closed", 5.00),
    (3, "t-2", "KXTEST-CCC", "yes", 4, 0.25, "S2", "settled", -1.00),
]
RESOLUTIONS = [("KXTEST-AAA", "yes"), ("KXTEST-BBB", "no"), ("KXTEST-CCC", "no")]


def make_db(path: Path) -> Path:
    conn = sqlite3.connect(path)
    conn.executescript(DDL)
    for sid, ticker, strat, side, mp, kp, price, ev, decision in SIGNALS:
        conn.execute(
            "INSERT INTO signals VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (sid, 1_700_000_000.0, "g", ticker, strat, side, mp, kp, price, ev, 1.0,
             decision, "test", 1_700_000_000.0),
        )
        for g in range(10):
            conn.execute(
                "INSERT INTO validation_gates (signal_id, gate_name, passed) VALUES (?,?,?)",
                (sid, f"G{g}", 1 if g < (8 if sid % 2 else 9) else 0),
            )
    for sid, coid, ticker, side, contracts, price, strat, status, pnl in TRADES:
        conn.execute(
            """INSERT INTO trades (signal_id, client_order_id, ticker, side, contracts,
                     price_usd, strategy_id, status, pnl_usd, source, placed_at)
               VALUES (?,?,?,?,?,?,?,?,?,'kalshi_demo', 1700000000.0)""",
            (sid, coid, ticker, side, contracts, price, strat, status, pnl),
        )
    for ticker, result in RESOLUTIONS:
        conn.execute(
            "INSERT INTO market_resolutions VALUES (?,?,?,?,?,?,?,?,?)",
            (ticker, "KXTEST", "Test", "t", result, None, None, "kalshi_demo", 1_700_000_000.0),
        )
    conn.commit()
    conn.close()
    return path


@pytest.fixture()
def synth_db(tmp_path):
    return make_db(tmp_path / "synth.db")


def test_realized_tier_math(synth_db):
    conn = sqlite3.connect(f"file:{synth_db}?mode=ro", uri=True)
    sigs = roi_report.load_signals(conn)
    conn.close()
    by_id = {s["id"]: s for s in sigs}
    # signal 1: +$5.00 on $5.00 staked → +100% ROI
    assert by_id[1]["realized_roi"] == pytest.approx(1.0)
    # signal 3: -$1.00 on $1.00 staked → -100% ROI
    assert by_id[3]["realized_roi"] == pytest.approx(-1.0)
    # signal 2 & 4: no trades → empty realized tier
    assert by_id[2]["realized_roi"] is None and by_id[4]["realized_roi"] is None


def test_counterfactual_math(synth_db):
    conn = sqlite3.connect(f"file:{synth_db}?mode=ro", uri=True)
    sigs = roi_report.load_signals(conn)
    conn.close()
    by_id = {s["id"]: s for s in sigs}
    assert by_id[1]["hold_outcome"] == "win"
    assert by_id[1]["cf_pnl"] == pytest.approx(0.5)
    assert by_id[1]["cf_roi"] == pytest.approx(1.0)
    assert by_id[3]["hold_outcome"] == "loss"
    assert by_id[4]["cf_roi"] is None            # unresolved


def test_counterfactual_outcome_semantics(synth_db):
    conn = sqlite3.connect(f"file:{synth_db}?mode=ro", uri=True)
    sigs = roi_report.load_signals(conn)
    conn.close()
    by_id = {s["id"]: s for s in sigs}
    # result 'no' with side 'yes' must be a LOSS (this pins the yes/no convention)
    assert by_id[2]["hold_outcome"] == "loss"
    assert by_id[2]["cf_pnl"] == pytest.approx(-0.8)


def test_ranks_and_aggregates(synth_db):
    conn = sqlite3.connect(f"file:{synth_db}?mode=ro", uri=True)
    sigs = roi_report.load_signals(conn)
    conn.close()
    roi_report.assign_ranks(sigs)
    agg = roi_report.aggregate(sigs)
    by_id = {s["id"]: s for s in sigs}
    assert by_id[1]["rank_realized"] == 1
    assert by_id[3]["rank_realized"] == 2
    assert agg["n_resolved"] == 3
    assert agg["counterfactual_bet"]["n"] == 2   # signals 1 and 3 both decision=BET and resolved
    assert agg["realized_total"]["n_settled_trades"] == 2
    assert agg["realized_total"]["staked_usd"] == pytest.approx(6.0)
    assert agg["realized_total"]["pnl_usd"] == pytest.approx(4.0)


def test_determinism_and_check_mode(synth_db, tmp_path):
    out = tmp_path / "out"
    r1 = roi_report.run(Path(synth_db), out, check=False)
    assert r1["check"] == "written"
    r2 = roi_report.run(Path(synth_db), out, check=True)
    assert r2["check"] == "OK" and r2["drift"] == []
    # corrupt one artifact → check must fail and say which file drifted
    (out / "roi_signals.csv").write_text("tampered\n", encoding="utf-8")
    r3 = roi_report.run(Path(synth_db), out, check=True)
    assert r3["check"] == "FAIL" and r3["drift"] == ["roi_signals.csv"]


def test_fee_estimate_monotonic():
    assert roi_report.fee_per_contract(0.5) == pytest.approx(0.02)
    assert roi_report.fee_per_contract(0.01) == pytest.approx(0.01)
    assert roi_report.fee_per_contract(0.99) == pytest.approx(0.01)


@pytest.mark.skipif(not REAL_DB.exists(), reason="canonical DB not present")
def test_committed_artifacts_match_recompute():
    """The reproducibility guarantee: reports/ must be byte-identical to a fresh recompute."""
    result = roi_report.run(REAL_DB, REPO / "reports", check=True)
    assert result["check"] == "OK", f"drift: {result['drift']}"


@pytest.mark.skipif(not REAL_DB.exists(), reason="canonical DB not present")
def test_real_db_smoke():
    conn = sqlite3.connect(f"file:{REAL_DB}?mode=ro", uri=True)
    sigs = roi_report.load_signals(conn)
    conn.close()
    assert len(sigs) >= 290
    resolved = [s for s in sigs if s["cf_roi"] is not None]
    assert len(resolved) >= 51
    settled = [s for s in sigs if s["n_settled_trades"] > 0]
    assert len(settled) >= 2
    csv_text = roi_report.render_csv(sigs)
    rows = list(csv.DictReader(io.StringIO(csv_text)))
    assert len(rows) == len(sigs)
    assert json.loads(roi_report.render_json(sigs, roi_report.aggregate(sigs), "0" * 64))["n_signals"] == len(sigs)

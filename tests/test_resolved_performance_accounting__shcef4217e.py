"""Resolved-performance accounting regression tests (session arena/cef4217e).

Bug (verified 2026-12-26 on the committed DB): a position stops being open in
exactly two ways — it settles at expiry from a VERIFIED official final
(``status='settled'``), or the pre-registered exit ladder fires
(``status='closed'``, exits.apply_exit) and realizes PnL without an expiry
payout. ``apply_exit`` wrote PnL but never an ``outcome`` label, and every
analytics surface filtered ``status='settled'``. Consequence on the committed
snapshot: trades #1 (-$1.25 HARD_STOP) and #2 (+$0.66 THESIS_INVALIDATED) were
invisible, so the dashboard read "Settled: 0 · PnL $0.00" while +$0.59 of
realized PnL existed, and the rankings/category/correlation/calibration
sections all rendered "No rows".

These tests lock the invariant: **resolved == realized PnL present**, whatever
route closed the position.
"""
import time

from savehumanity.config import Config
from savehumanity.db import (backfill_outcomes, connect, outcome_from_pnl,
                             resolution_kind, resolved_sql)
from savehumanity.dashboard import generate_dashboard
from savehumanity.deep_analysis import _ranked_buckets, calibration
from savehumanity.exits import apply_exit
from savehumanity.reports import _category_ranking, _strategy_ranking, _trade_stats


def _open_trade(conn, *, ticker="KX-TEST", entry=0.40, contracts=10, category="NBA",
                strategy="SH-STRAT-TEST"):
    conn.execute(
        "INSERT INTO trades(signal_id,ticker,side,contracts,price_usd,units,strategy_id,"
        "category,league,status,entry_reason,placed_at) "
        "VALUES(NULL,?,'yes',?,?,0.25,?,?,?,'resting','test entry',?)",
        (ticker, contracts, entry, strategy, category, category, time.time()))
    conn.commit()
    return conn.execute("SELECT * FROM trades WHERE client_order_id IS NULL AND ticker=? "
                        "ORDER BY id DESC LIMIT 1", (ticker,)).fetchone()


def test_outcome_helpers_are_total():
    assert outcome_from_pnl(None) is None
    assert outcome_from_pnl(0.66) == "win"
    assert outcome_from_pnl(-1.25) == "loss"
    assert outcome_from_pnl(0) == "push"
    assert outcome_from_pnl("not-a-number") is None
    assert resolution_kind("settled").startswith("expiry")
    assert resolution_kind("closed") == "exit rule"
    assert resolved_sql() == "pnl_usd IS NOT NULL"
    assert resolved_sql("t") == "t.pnl_usd IS NOT NULL"


def test_exit_writes_outcome_and_is_visible_to_every_surface(tmp_path):
    conn = connect(tmp_path / "t.db")
    trade = _open_trade(conn)
    # price collapses from 0.40 to 0.10 -> HARD_STOP, realized = (0.10-0.40)*10
    out = apply_exit(conn, trade, {
        "action": "EXIT", "rule": "HARD_STOP", "reason": "HARD_STOP: test collapse",
        "adverse_usd": 0.30, "gain_usd": -0.30, "ev_now": -0.1,
    }, current_held_price=0.10, mode="seed")

    row = conn.execute("SELECT * FROM trades WHERE id=?", (trade["id"],)).fetchone()
    assert row["status"] == "closed"
    assert row["outcome"] == "loss", "exit must label the realized outcome"
    assert row["pnl_usd"] == -3.0
    assert out["realized_pnl_usd"] == -3.0 and out["outcome"] == "loss"

    stats = _trade_stats(conn)
    assert stats["settled"] == 1, "exit-closed trade must count as resolved"
    assert stats["exit"]["n"] == 1 and stats["expiry"]["n"] == 0
    assert stats["pnl"] == -3.0 and stats["losses"] == 1 and stats["open"] == 0

    cats = _category_ranking(conn)
    assert cats and cats[0]["category"] == "NBA" and cats[0]["n"] == 1
    strat = _strategy_ranking(conn)
    assert strat and strat[0]["strategy"] == "SH-STRAT-TEST"
    assert _ranked_buckets(conn, "category")[0]["settled"] == 1


def test_profitable_exit_counts_as_win_and_scores_calibration(tmp_path):
    conn = connect(tmp_path / "t.db")
    conn.execute(
        "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,market_prob,"
        "price_usd,ev_per_contract,units,decision,decision_reason,created_at) "
        "VALUES(?,?,?,?,'yes',0.80,0.40,0.40,0.20,1.0,'BET','test',?)",
        (time.time(), "G1", "KX-TEST", "SH-STRAT-TEST", time.time()))
    signal_id = conn.execute("SELECT MAX(id) FROM signals").fetchone()[0]
    conn.execute(
        "INSERT INTO trades(signal_id,ticker,side,contracts,price_usd,units,strategy_id,"
        "category,league,status,entry_reason,placed_at) "
        "VALUES(?,'KX-TEST','yes',5,0.40,0.5,'SH-STRAT-TEST','NBA','NBA','resting','x',?)",
        (signal_id, time.time()))
    conn.commit()
    trade = conn.execute("SELECT * FROM trades WHERE ticker='KX-TEST'").fetchone()
    apply_exit(conn, trade, {"action": "EXIT", "rule": "TAKE_PROFIT",
                             "reason": "TAKE_PROFIT: test", "adverse_usd": -0.3,
                             "gain_usd": 0.3, "ev_now": 0.1},
               current_held_price=0.70, mode="seed")
    row = conn.execute("SELECT * FROM trades WHERE id=?", (trade["id"],)).fetchone()
    assert row["outcome"] == "win" and row["pnl_usd"] == 1.5
    cal = calibration(conn)
    assert cal["n"] == 1 and cal["status"] == "OK"


def test_backfill_labels_legacy_rows_without_inventing_pnl(tmp_path):
    conn = connect(tmp_path / "t.db")
    conn.execute("INSERT INTO trades(ticker,side,contracts,price_usd,status,pnl_usd,"
                 "placed_at) VALUES('A','yes',1,0.5,'closed',0.5,?)", (time.time(),))
    conn.execute("INSERT INTO trades(ticker,side,contracts,price_usd,status,pnl_usd,"
                 "placed_at) VALUES('B','yes',1,0.5,'resting',NULL,?)", (time.time(),))
    conn.execute("INSERT INTO trades(ticker,side,contracts,price_usd,status,pnl_usd,outcome,"
                 "placed_at) VALUES('C','yes',1,0.5,'closed',-1.0,'manual',?)", (time.time(),))
    conn.commit()
    res = backfill_outcomes(conn)
    labels = {r["trade_id"]: r["outcome"] for r in res["labelled"]}
    assert list(labels.values()) == ["win"]
    rows = {r["ticker"]: r for r in conn.execute("SELECT * FROM trades")}
    assert rows["A"]["outcome"] == "win"
    assert rows["B"]["outcome"] is None and rows["B"]["pnl_usd"] is None
    assert rows["C"]["outcome"] == "manual", "an existing label is never rewritten"
    # idempotent
    assert backfill_outcomes(conn)["labelled"] == []


def test_dashboard_trade_surface_reports_realized_pnl(tmp_path):
    conn = connect(tmp_path / "t.db")
    cfg = Config()
    trade = _open_trade(conn, entry=0.40, contracts=10)
    apply_exit(conn, trade, {"action": "EXIT", "rule": "STOP_LOSS", "reason": "STOP_LOSS: test",
                             "adverse_usd": 0.15, "gain_usd": -0.15, "ev_now": -0.05},
               current_held_price=0.25, mode="seed")
    generate_dashboard(conn, cfg, tmp_path / "docs")
    page = (tmp_path / "docs" / "trades.html").read_text(encoding="utf-8")
    assert "Resolved: 1" in page
    assert "by exit rule" in page
    assert "-1.50" in page or "PnL $-1.50" in page


def test_open_positions_never_leak_into_performance(tmp_path):
    conn = connect(tmp_path / "t.db")
    _open_trade(conn, ticker="KX-OPEN")
    stats = _trade_stats(conn)
    assert stats["settled"] == 0 and stats["pnl"] == 0.0 and stats["open"] == 1
    assert _category_ranking(conn) == []
    assert calibration(conn)["status"] == "INSUFFICIENT_DATA"


def test_synthetic_rows_never_feed_performance(tmp_path):
    """Issue #108 guard: a fictional (SEED/SYN) resolved row must not appear in
    P&L, ROI, win rate, rankings or calibration — it is counted as excluded."""
    from savehumanity.db import is_synthetic_row, real_performance_sql, synthetic_sql

    assert is_synthetic_row({"source": "SEED_SYNTHETIC", "ticker": "X"})
    assert is_synthetic_row({"source": "kalshi_demo", "ticker": "KXNBA-SYN-1"})
    assert not is_synthetic_row({"source": "kalshi_demo", "ticker": "KXNBA-1"})
    assert "NOT" in real_performance_sql() and "SEED" in synthetic_sql()

    conn = connect(tmp_path / "t.db")
    # real demo trade that lost money
    _open_trade(conn, ticker="KX-REAL", entry=0.40, contracts=5)
    real = conn.execute("SELECT * FROM trades WHERE ticker='KX-REAL'").fetchone()
    apply_exit(conn, real, {"action": "EXIT", "rule": "STOP_LOSS", "reason": "STOP_LOSS: t",
                            "adverse_usd": 0.2, "gain_usd": -0.2, "ev_now": -0.1},
               current_held_price=0.20, mode="seed")
    # fictional seed row that "won" a lot — must be invisible to performance
    conn.execute(
        "INSERT INTO trades(ticker,side,contracts,price_usd,units,strategy_id,category,league,"
        "status,outcome,pnl_usd,source,entry_reason,placed_at) VALUES('SEED-SYN-1','yes',100,0.10,"
        "1.0,'SH-SEED','NBA','NBA','settled','win',90.0,'SEED_SYNTHETIC','seed',?)",
        (time.time(),))
    conn.commit()

    stats = _trade_stats(conn)
    assert stats["pnl"] == -1.0, "only the real trade's PnL counts"
    assert stats["settled"] == 1 and stats["synthetic_excluded"] == 1
    assert stats["wins"] == 0
    cats = _category_ranking(conn)
    assert sum(c["n"] for c in cats) == 1
    assert _ranked_buckets(conn, "category")[0]["settled"] == 1
    assert calibration(conn)["n"] == 0, "synthetic rows never enter calibration"

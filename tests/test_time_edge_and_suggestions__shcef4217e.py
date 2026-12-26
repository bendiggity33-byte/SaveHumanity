"""Time-vs-price edge studies + measured suggestions (session cef4217e).

The project hypothesis is that the simulation supports a position, which is
testable as a time-price relationship: does the market's gap to the model
shrink as the clock runs down, and does price drift toward the model after a
signal? `time_edge` measures both on stored ticks only (two-sided quotes), and
`strategies.suggest_strategy_changes` now derives reviewable suggestions from
measured conditions instead of boilerplate.
"""
import time

from savehumanity.db import connect
from savehumanity.strategies import suggest_strategy_changes
from savehumanity.time_edge import drift_after_signal, gap_by_time_bucket


def _tick(conn, ticker, ts, mid, stc):
    conn.execute("INSERT INTO price_ticks(ticker,ts,seconds_to_close,yes_bid,yes_ask,yes_mid,source) "
                 "VALUES(?,?,?,?,?,?, 'test')",
                 (ticker, ts, stc, mid - 0.02, mid + 0.02, mid))


def _signal(conn, ticker, model_prob, ts, side="yes"):
    conn.execute("INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,market_prob,"
                 "price_usd,ev_per_contract,units,decision,decision_reason,created_at) "
                 "VALUES(?,?,?,?,'yes',?,0.5,0.5,0.1,0.25,'BET','test',?)",
                 (ts, "G", ticker, "SH-TEST", model_prob, ts))


def test_gap_study_uses_only_two_sided_quotes(tmp_path):
    conn = connect(tmp_path / "t.db")
    now = time.time()
    _signal(conn, "A", 0.60, now - 1000)
    _tick(conn, "A", now - 900, 0.50, 7200)     # |0.50-0.60| = 0.10
    _tick(conn, "A", now - 800, 0.58, 3600)     # 0.02
    _tick(conn, "A", now - 700, 0.40, 1800)     # 0.20
    conn.execute("INSERT INTO price_ticks(ticker,ts,seconds_to_close,yes_bid,yes_ask,yes_mid,source) "
                 "VALUES('A',?,?,0.0,0.0,NULL,'test')", (now - 650, 1500))
    conn.commit()
    res = gap_by_time_bucket(conn)
    assert res["tickers_used"] == 1 and res["ticks"] == 3, "empty-book tick excluded"
    buckets = {b["bucket"]: b for b in res["buckets"]}
    assert buckets["1h-6h"]["ticks"] == 1, "7200s tick lands in 1h-6h"
    assert buckets["<1h"]["ticks"] == 2, "3600s and 1800s ticks are inside an hour"
    assert buckets["1d-7d"]["ticks"] == 0
    assert buckets["<1h"]["mean_abs_gap_usd"] == round((0.02 + 0.20) / 2, 4)
    assert res["corr_seconds_to_close_vs_gap"] is not None


def test_drift_study_signs_moves_toward_the_model(tmp_path):
    conn = connect(tmp_path / "t.db")
    now = time.time()
    # model says 0.70, market starts 0.50 and moves to 0.65 -> toward model
    _signal(conn, "UP", 0.70, now - 1000)
    _tick(conn, "UP", now - 900, 0.50, 7200)
    _tick(conn, "UP", now - 100, 0.65, 3600)
    # model says 0.30, market starts 0.50 and moves to 0.60 -> away from model
    _signal(conn, "DOWN", 0.30, now - 1000)
    _tick(conn, "DOWN", now - 900, 0.50, 7200)
    _tick(conn, "DOWN", now - 100, 0.60, 3600)
    conn.commit()
    res = drift_after_signal(conn)
    detail = {d["ticker"]: d for d in res["detail"]}
    assert detail["UP"]["move_toward_model_usd"] == 0.15
    assert detail["DOWN"]["move_toward_model_usd"] == -0.10
    assert res["share_moved_toward_model"] == 0.5
    assert res["tickers"] == 2


def test_suggestions_are_measured_and_deduped(tmp_path):
    conn = connect(tmp_path / "t.db")
    conn.execute("INSERT INTO trades(ticker,side,contracts,price_usd,units,strategy_id,category,"
                 "league,status,outcome,pnl_usd,placed_at) VALUES('KX1','yes',125,0.02,0.25,'S',"
                 "'NBA','NBA','closed','loss',-1.25,?)", (time.time(),))
    conn.execute("INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,market_prob,"
                 "price_usd,ev_per_contract,units,decision,decision_reason,created_at) "
                 "VALUES(?,?,?,?,'yes',0.26,0.02,0.02,0.24,0.25,'BET','x',?)",
                 (time.time(), "G", "KX1", "S", time.time()))
    conn.commit()
    first = suggest_strategy_changes(conn, {"n": 0, "model_logloss": None, "market_logloss": None})
    titles = [s["title"] for s in first]
    assert any("minimum executable-price floor" in t for t in titles)
    assert any("binding rejection gate" in t or "settlement coverage" in t for t in titles)
    rationale = next(s["rationale"] for s in first if "price floor" in s["title"])
    assert "-1.25" in rationale, "the suggestion must quote the number that triggered it"
    second = suggest_strategy_changes(conn, {"n": 0})
    assert second == [], "identical measured suggestions are not re-logged every cycle"

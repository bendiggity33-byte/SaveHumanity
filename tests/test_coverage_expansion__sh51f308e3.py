"""Tests for the coverage expansion (session arena/51f308e3-savehumanity).

Offline; no network, no secrets, no live DB writes. Verifies:
  - league coverage audit covers the 8 target sports (+ the 5 existing ones)
  - NHL is wired into the slate (series mapping + code-feed segment)
  - same-event open-exposure classification: duplicate vs conflict
  - integrated cycle: stored REJECT signals and same-event open positions
    are never re-entered (trades must have a correlating position)
"""
import json
import sqlite3
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import savehumanity.league_coverage__sh8ad98666 as lc
import savehumanity.market_slate as ms
import savehumanity.collectors as collectors
from savehumanity.config import Config
from savehumanity.db import connect
from savehumanity.cycle__sh9531e0ea import run_cycle
from savehumanity.kalshi_client import KalshiClient

TARGET_SPORTS = ("NHL", "Soccer", "Tennis", "Golf", "MMA", "Cricket", "Boxing", "Rugby")
EXISTING_SPORTS = ("NBA", "NFL", "NCAA Football", "NCAA Men's Basketball", "NCAA Women's Basketball")


def _make_minimal_db():
    """Minimal schema with markets/trades/signals/simulations/games for a temp DB."""
    tmpdir = tempfile.mkdtemp(prefix="coverage_expansion_test_")
    db_path = Path(tmpdir) / "test.db"
    conn = sqlite3.connect(str(db_path))
    conn.execute("""CREATE TABLE markets (
      ticker TEXT PRIMARY KEY, event_ticker TEXT, series_ticker TEXT, title TEXT,
      category TEXT, league TEXT, yes_bid REAL, yes_ask REAL, yes_mid REAL,
      last_price REAL, open_interest INTEGER, volume INTEGER, close_time TEXT,
      game_id TEXT, market_kind TEXT, side_team TEXT, line REAL,
      source TEXT, retrieved_at REAL, price_ranges TEXT)""")
    conn.execute("""CREATE TABLE trades (
      id INTEGER PRIMARY KEY, signal_id INTEGER, client_order_id TEXT UNIQUE,
      ticker TEXT, side TEXT, contracts INTEGER, price_usd REAL, units INTEGER,
      strategy_id TEXT, category TEXT, league TEXT, status TEXT, entry_reason TEXT,
      exit_reason TEXT, placed_at REAL, settled_at REAL, outcome TEXT, pnl_usd REAL,
      kalshi_order_id TEXT, source TEXT DEFAULT 'kalshi_demo')""")
    conn.execute("""CREATE TABLE signals (
      id INTEGER PRIMARY KEY, ts REAL, game_id TEXT, ticker TEXT, strategy_id TEXT,
      side TEXT, model_prob REAL, market_prob REAL, price_usd REAL,
      ev_per_contract REAL, units INTEGER, decision TEXT, decision_reason TEXT,
      created_at REAL)""")
    conn.execute("""CREATE TABLE simulations (
      id INTEGER PRIMARY KEY, game_id TEXT, ts REAL, estimator_a_home_win REAL,
      estimator_b_home_win REAL, disagreement REAL, blended_home_win REAL,
      market_home_win REAL, final_home_win REAL, n_sims INTEGER, inj_swing REAL,
      notes TEXT, estimator_c_home_win REAL)""")
    conn.execute("""CREATE TABLE games (
      game_id TEXT PRIMARY KEY, league TEXT NOT NULL, date TEXT NOT NULL, tip_time TEXT,
      away_team TEXT NOT NULL, home_team TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'scheduled',
      away_score INTEGER, home_score INTEGER, q1_away INTEGER, q2_away INTEGER,
      q3_away INTEGER, q4_away INTEGER, q1_home INTEGER, q2_home INTEGER,
      q3_home INTEGER, q4_home INTEGER, source TEXT, verified INTEGER DEFAULT 0,
      retrieved_at REAL)""")
    conn.execute("""CREATE TABLE validation_gates (
      id INTEGER PRIMARY KEY, signal_id INTEGER, gate_name TEXT, passed INTEGER,
      value TEXT, detail TEXT, UNIQUE(signal_id, gate_name))""")
    conn.execute("""CREATE TABLE market_resolutions (
      ticker TEXT PRIMARY KEY, series_ticker TEXT, category TEXT, title TEXT,
      result TEXT NOT NULL, close_time TEXT, settlement_ts TEXT, source TEXT, retrieved_at REAL)""")
    conn.execute("""CREATE TABLE price_ticks (
      id INTEGER PRIMARY KEY, ticker TEXT, ts REAL, seconds_to_close REAL,
      yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL, source TEXT)""")
    conn.execute("""CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT)""")
    return conn, db_path


# ---------------------------------------------------------------------------
# Coverage map: leagues and categories
# ---------------------------------------------------------------------------

def test_target_sports_are_in_coverage_map():
    for league in TARGET_SPORTS:
        assert league in lc.SPORT_LEAGUES, f"{league} missing from SPORT_LEAGUES"
        assert lc.CATEGORY_TO_LEAGUE[league] == league


def test_existing_sports_still_covered():
    for league in EXISTING_SPORTS:
        assert league in lc.SPORT_LEAGUES
        assert lc.CATEGORY_TO_LEAGUE[league] == league


def test_no_invented_mapping_for_zero_market_sports():
    """Golf/MMA/Boxing/Rugby have zero stored demo markets; the slate must not pretend to cover them."""
    for league in ("Golf", "MMA", "Boxing", "Rugby"):
        assert league in lc.SPORT_LEAGUES  # audit slot exists
        assert lc.CATEGORY_TO_LEAGUE[league] == league
        assert league not in {v for v in ms.GAME_SERIES_LEAGUE.values()}  # NOT in the slate


def test_nhl_slate_wiring():
    """NHL: series mapping present, code-feed segment present, and resolvable offline."""
    assert ms.GAME_SERIES_LEAGUE.get("KXNHLGAME") == "NHL"
    sport = ms.CODE_FEED_SPORT.get("NHL")
    assert sport == "NHL"
    segment = collectors.SPORT_MAP.get(sport)
    assert segment == ("hockey", "nhl")


def test_slate_not_extended_to_uncovered_leagues():
    """Soccer/tennis/cricket/golf/mma/boxing/rugby must stay out of the slate until per-league code feeds are sourced."""
    for league_value in ms.GAME_SERIES_LEAGUE.values():
        assert league_value not in ("Soccer", "Tennis", "Cricket", "Golf", "MMA", "Boxing", "Rugby")


# ---------------------------------------------------------------------------
# Same-event open-exposure classification
# ---------------------------------------------------------------------------

def test_same_event_exposure_classifies_conflict_and_duplicates():
    conn, db_path = _make_minimal_db()
    try:
        # LACIND event: 1.0u LAC-yes (executed) + 0.25u IND-yes + 0.25u LAC-no (resting)
        # -> net outcomes LAC / IND / IND -> conflict
        conn.execute("INSERT INTO markets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                     ("KXNBAGAME-26DEC29LACIND-LAC", "KXNBAGAME-26DEC29LACIND", "KXNBAGAME", "LAC wins",
                      "NBA", "NBA", 0.4, 0.25, 0.325, 0.25, 10, 20, "2026-12-31T00:00:00Z",
                      None, None, None, None, "kalshi_demo", 1798240000.0, None))
        conn.execute("INSERT INTO markets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                     ("KXNBAGAME-26DEC29LACIND-IND", "KXNBAGAME-26DEC29LACIND", "KXNBAGAME", "IND wins",
                      "NBA", "NBA", 0.6, 0.26, 0.43, 0.26, 10, 20, "2026-12-31T00:00:00Z",
                      None, None, None, None, "kalshi_demo", 1798240000.0, None))
        conn.execute("INSERT INTO trades VALUES (1, 60, 'co-1', 'KXNBAGAME-26DEC29LACIND-LAC', 'yes', 40, 0.25, 1, 'SH-A', 'NBA', 'NBA', 'executed', '', '', 1798240000.0, NULL, NULL, NULL, NULL, 'kalshi_demo')")
        conn.execute("INSERT INTO trades VALUES (2, 61, 'co-2', 'KXNBAGAME-26DEC29LACIND-IND', 'yes', 9, 0.26, 0.25, 'SH-B', 'NBA', 'NBA', 'resting', '', '', 1798240001.0, NULL, NULL, NULL, NULL, 'kalshi_demo')")
        conn.execute("INSERT INTO trades VALUES (3, 62, 'co-3', 'KXNBAGAME-26DEC29LACIND-LAC', 'no', 9, 0.26, 0.25, 'SH-B', 'NBA', 'NBA', 'resting', '', '', 1798240001.0, NULL, NULL, NULL, NULL, 'kalshi_demo')")
        # CHIATL event: same net outcome (ATL) twice
        conn.execute("INSERT INTO markets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                     ("KXNBAGAME-26DEC29CHIATL-ATL", "KXNBAGAME-26DEC29CHIATL", "KXNBAGAME", "ATL wins",
                      "NBA", "NBA", 0.5, 0.54, 0.52, 0.54, 10, 20, "2026-12-31T00:00:00Z",
                      None, None, None, None, "kalshi_demo", 1798240000.0, None))
        conn.execute("INSERT INTO markets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                     ("KXNBAGAME-26DEC29CHIATL-CHI", "KXNBAGAME-26DEC29CHIATL", "KXNBAGAME", "CHI wins",
                      "NBA", "NBA", 0.5, 0.54, 0.52, 0.54, 10, 20, "2026-12-31T00:00:00Z",
                      None, None, None, None, "kalshi_demo", 1798240000.0, None))
        conn.execute("INSERT INTO trades VALUES (4, 63, 'co-4', 'KXNBAGAME-26DEC29CHIATL-ATL', 'yes', 4, 0.54, 0.25, 'SH-B', 'NBA', 'NBA', 'resting', '', '', 1798240002.0, NULL, NULL, NULL, NULL, 'kalshi_demo')")
        conn.execute("INSERT INTO trades VALUES (5, 64, 'co-5', 'KXNBAGAME-26DEC29CHIATL-CHI', 'no', 4, 0.54, 0.25, 'SH-B', 'NBA', 'NBA', 'resting', '', '', 1798240002.0, NULL, NULL, NULL, NULL, 'kalshi_demo')")
        # a lone trade (not duplicating) on another event
        conn.execute("INSERT INTO markets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                     ("KXNBAGAME-26DEC31MILATL-MIL", "KXNBAGAME-26DEC31MILATL", "KXNBAGAME", "MIL wins",
                      "NBA", "NBA", 0.5, 0.28, 0.39, 0.28, 10, 20, "2026-12-31T00:00:00Z",
                      None, None, None, None, "kalshi_demo", 1798240000.0, None))
        conn.execute("INSERT INTO trades VALUES (6, 65, 'co-6', 'KXNBAGAME-26DEC31MILATL-MIL', 'yes', 17, 0.28, 0.5, 'SH-A', 'NBA', 'NBA', 'executed', '', '', 1798240003.0, NULL, NULL, NULL, NULL, 'kalshi_demo')")
        conn.commit()

        exposure = lc._same_event_exposure(conn)
        events = {e["event"]: e for e in exposure}
        assert "KXNBAGAME-26DEC29LACIND" in events
        lac = events["KXNBAGAME-26DEC29LACIND"]
        assert lac["classification"].startswith("opposite")
        assert lac["total_units"] == 1.5
        assert "KXNBAGAME-26DEC29CHIATL" in events
        chatl = events["KXNBAGAME-26DEC29CHIATL"]
        assert chatl["classification"].startswith("same-net")
        assert chatl["total_units"] == 0.5
        # MILATL is a single trade: never classified as same-event exposure
        assert "KXNBAGAME-26DEC31MILATL" not in events
        # net-outcome computation: trade 3 (LAC no) -> IND
        lac_nets = {o["id"]: o["net_outcome"] for o in lac["outcomes"]}
        assert lac_nets[1] == "LAC"
        assert lac_nets[2] == "IND"
        assert lac_nets[3] == "IND"
    finally:
        conn.close()
        import os
        os.path.exists(str(db_path)) and os.unlink(str(db_path))


def test_readiness_contains_new_leagues():
    conn, db_path = _make_minimal_db()
    try:
        conn.close()
        audit = lc.build_audit(str(db_path))
        assert set(audit["readiness"].keys()) == set(lc.SPORT_LEAGUES)
        assert audit["readiness"]["Golf"]["verdict"] == "blocked"
        assert audit["readiness"]["NHL"]["verdict"] == "blocked"
    finally:
        import os
        os.path.exists(str(db_path)) and os.unlink(str(db_path))


# ---------------------------------------------------------------------------
# Integrated cycle: no re-entry against stored REJECT / open same-event trade
# ---------------------------------------------------------------------------

class FakeTransport:
    def __init__(self):
        self.orders = []

    def __call__(self, method, url, headers, body):
        if "/portfolio/balance" in url:
            return 200, {"balance": 100000, "portfolio_value": 100000}
        if method == "GET" and "/markets" in url:
            return 200, {"markets": [{
                "ticker": "KXTEST-1", "series_ticker": "KXNBA", "title": "Test game",
                "yes_bid_dollars": "0.40", "yes_ask_dollars": "0.42",
                "close_time": "2026-12-29T00:00:00Z", "status": "active"}]}
        if method == "POST" and "/orders" in url:
            self.orders.append(json.loads(body or b"{}"))
            return 200, {"order": {"order_id": "fake-order-1"}}
        return 404, {"error": "not found"}


def _seed_cycle_fixture(tmp_path, *, stored_decision="BET", open_trade=False):
    (tmp_path / "data").mkdir(parents=True, exist_ok=True)
    cfg = Config()
    db_path = tmp_path / "data" / "savehumanity.db"
    conn = connect(db_path)
    try:
        conn.execute("INSERT INTO games VALUES ('g1','NBA','2026-12-28','2026-12-28T00:00:00Z',"
                     "'AAA','BBB','scheduled',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,"
                     "'https://example.invalid/sched',0,1700000000)")
        conn.execute("INSERT INTO signals (id,ts,game_id,ticker,strategy_id,side,model_prob,"
                     "market_prob,price_usd,ev_per_contract,units,decision,decision_reason,"
                     "created_at) VALUES (1,1700000000,'g1','KXTEST-1','s','yes',0.75,0.41,"
                     "0.42,0.30,1.0,?,'seed',1700000000)", (stored_decision,))
        conn.execute("INSERT INTO simulations (id,game_id,ts,estimator_a_home_win,"
                     "estimator_b_home_win,disagreement,blended_home_win,market_home_win,"
                     "final_home_win,n_sims,inj_swing,notes) VALUES (1,'g1',1700000000,0.74,"
                     "0.76,0.02,0.75,0.41,0.75,20000,0.0,'seed')")
        conn.execute("INSERT INTO markets (ticker,event_ticker,series_ticker,title,category,"
                     "league,yes_bid,yes_ask,yes_mid,last_price,open_interest,volume,close_time,"
                     "game_id,market_kind,side_team,line,source,retrieved_at,price_ranges) "
                     "VALUES ('KXTEST-1','KXTEST-A','KXNBA','Test game','NBA','NBA',0.40,0.42,0.41,0.41,"
                     "500,100,'2026-12-29T00:00:00Z','g1','fullgame','BBB',NULL,"
                     "'https://external-api.demo.kalshi.co/trade-api/v2/markets',"
                     "1798700000,NULL)")
        # A second leg in the same event: the cycle's stored-event integrity
        # gate (#388) requires >=2 stored legs to correlate a counterparty.
        conn.execute("INSERT INTO markets (ticker,event_ticker,series_ticker,title,category,"
                     "league,yes_bid,yes_ask,yes_mid,last_price,open_interest,volume,close_time,"
                     "game_id,market_kind,side_team,line,source,retrieved_at,price_ranges) "
                     "VALUES ('KXTEST-2','KXTEST-A','KXNBA','Test game','NBA','NBA',0.56,0.60,0.58,0.58,"
                     "500,100,'2026-12-29T00:00:00Z','g1','fullgame','AAA',NULL,"
                     "'https://external-api.demo.kalshi.co/trade-api/v2/markets',"
                     "1798700000,NULL)")
        if open_trade:
            # an open trade on the same event — a second order must never land
            conn.execute("INSERT INTO trades (id,signal_id,client_order_id,ticker,side,contracts,"
                         "price_usd,units,strategy_id,category,league,status,entry_reason,exit_reason,"
                         "placed_at,settled_at,outcome,pnl_usd,kalshi_order_id,source) "
                         "VALUES (99,1,'co-99','KXTEST-1','yes',5,0.40,0.25,'SH-OTHER-v1','NBA','NBA',"
                         "'resting','','',1798700000.0,NULL,NULL,NULL,'fake-order-99','kalshi_demo')")
        conn.commit()
    finally:
        conn.close()
    return tmp_path


def test_cycle_refuses_stored_reject_signal(tmp_path):
    root = _seed_cycle_fixture(tmp_path, stored_decision="REJECT")
    ft = FakeTransport()
    client = KalshiClient(key_id="test-key", transport=ft, private_key_pem=None)
    s = run_cycle(root, client=client, execute=True)
    assert ft.orders == [], f"stored REJECT signal must never be re-entered: {ft.orders}"


def test_cycle_refuses_same_event_reentry(tmp_path):
    root = _seed_cycle_fixture(tmp_path, stored_decision="BET", open_trade=True)
    ft = FakeTransport()
    client = KalshiClient(key_id="test-key", transport=ft, private_key_pem=None)
    s = run_cycle(root, client=client, execute=True)
    assert ft.orders == [], f"open same-event trade must never be re-entered: {ft.orders}"


def test_cycle_places_on_fresh_bet(tmp_path):
    """Sanity: a fresh BET with no open position is still placed (no over-blocking)."""
    root = _seed_cycle_fixture(tmp_path, stored_decision="BET", open_trade=False)
    ft = FakeTransport()
    client = KalshiClient(key_id="test-key", transport=ft, private_key_pem=None)
    s = run_cycle(root, client=client, execute=True)
    assert len(ft.orders) == 1

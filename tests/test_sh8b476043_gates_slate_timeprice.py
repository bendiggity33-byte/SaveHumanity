"""Session arena/8b476043: gates/staking audit, slate, time-price, weather."""
import hashlib
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from sh_8b476043.core__sh8b476043 import (bucket_label, ev_recomputed,
                                          is_valid_book, pearson, spearman,
                                          wilson_interval)
from sh_8b476043.gates_staking__sh8b476043 import gate_audit, staking_audit
from sh_8b476043.slate__sh8b476043 import (ESPN_TODAY_20261226, classify_series,
                                           ticker_game_date)
from sh_8b476043.timeprice_weather__sh8b476043 import (price_moves_audit,
                                                       time_price_study,
                                                       weather_study)

GATES10 = ["FRESHNESS", "PROVENANCE", "EDGE_EV", "AGREEMENT", "LUCK_BAND",
           "SAMPLE_MC", "INJURY_RISK", "LIQUIDITY", "CONCENTRATION", "RISK_LIMITS"]


def make_db(path):
    c = sqlite3.connect(str(path))
    c.executescript("""
    CREATE TABLE signals (id INTEGER PRIMARY KEY, ts REAL, game_id TEXT, ticker TEXT,
      strategy_id TEXT, side TEXT, model_prob REAL, market_prob REAL, price_usd REAL,
      ev_per_contract REAL, units REAL, decision TEXT, decision_reason TEXT, created_at REAL);
    CREATE TABLE validation_gates (id INTEGER PRIMARY KEY, signal_id INTEGER,
      gate_name TEXT, passed INTEGER, value TEXT, detail TEXT);
    CREATE TABLE trades (id INTEGER PRIMARY KEY, signal_id INTEGER, client_order_id TEXT,
      ticker TEXT, side TEXT, contracts INTEGER, price_usd REAL, units REAL,
      strategy_id TEXT, category TEXT, league TEXT, status TEXT, entry_reason TEXT,
      exit_reason TEXT, placed_at REAL, settled_at REAL, outcome TEXT, pnl_usd REAL,
      kalshi_order_id TEXT, source TEXT);
    CREATE TABLE simulations (id INTEGER PRIMARY KEY, disagreement REAL,
      blended_home_win REAL, market_home_win REAL, estimator_a_home_win REAL,
      estimator_b_home_win REAL);
    CREATE TABLE markets (ticker TEXT, title TEXT, series_ticker TEXT, category TEXT,
      market_kind TEXT, yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL,
      open_interest REAL, volume REAL, close_time TEXT, source TEXT);
    CREATE TABLE price_ticks (id INTEGER PRIMARY KEY, ticker TEXT, ts REAL,
      seconds_to_close REAL, yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL, source TEXT);
    CREATE TABLE price_moves (id INTEGER PRIMARY KEY, ticker TEXT, ts REAL,
      from_price REAL, to_price REAL, move_usd REAL, news_urls TEXT, news_status TEXT, notes TEXT);
    CREATE TABLE weather_revisions (id INTEGER PRIMARY KEY, ticker TEXT, ts REAL,
      forecast_value REAL, source TEXT, payload_sha256 TEXT);
    CREATE TABLE weather_actuals (id INTEGER PRIMARY KEY, ticker TEXT, ts REAL,
      actual_value REAL, source TEXT);
    CREATE TABLE players (player_id TEXT PRIMARY KEY, league TEXT, team TEXT, name TEXT,
      position TEXT, season_ppg REAL, season_sd REAL, career_ppg REAL,
      minutes_share REAL, last10_over_counts TEXT, source TEXT, retrieved_at REAL);
    """)
    # Signal 1: clean BET (9/10 incl hard, EV>0, 0.25u).
    # Signal 2: stored BET but only 7/10 -> recomputation mismatch.
    # Signal 3: legacy v1 REJECT planning 5 units on positive EV (over cap).
    # Signal 4: REJECT 7/10 positive EV -> near miss.
    ev1 = ev_recomputed(0.60, 0.50)
    c.execute("INSERT INTO signals VALUES (1,0,'G1','T1','S-v2','yes',0.60,0.5,0.50,?,?, 'BET','',0)",
              (ev1, 0.25))
    c.execute("INSERT INTO signals VALUES (2,0,'G2','T2','S-v2','yes',0.60,0.5,0.50,?,?, 'BET','',0)",
              (ev1, 0.25))
    ev3 = ev_recomputed(0.70, 0.50)
    c.execute("INSERT INTO signals VALUES (3,0,'G3','T3','S-legacy','yes',0.70,0.5,0.50,?,?, 'REJECT','',0)",
              (ev3, 5))
    c.execute("INSERT INTO signals VALUES (4,0,'G4','T4','S-005','yes',0.70,0.5,0.50,?,?, 'REJECT','',0)",
              (ev3, 0.25))
    fails = {1: {"AGREEMENT"}, 2: {"EDGE_EV", "LIQUIDITY", "AGREEMENT"},
             3: {"AGREEMENT", "LUCK_BAND", "INJURY_RISK", "CONCENTRATION", "FRESHNESS"},
             4: {"AGREEMENT", "LIQUIDITY", "FRESHNESS"}}
    for sid, bad in fails.items():
        for gname in GATES10:
            c.execute("INSERT INTO validation_gates(signal_id,gate_name,passed,value,detail) VALUES(?,?,?,?, '')",
                      (sid, gname, 0 if gname in bad else 1, "x"))
    c.execute("INSERT INTO trades VALUES (1,1,'sh-x','T1','yes',5,0.50,0.25,'S-v2','NBA','NBA','resting','entry','',0,NULL,NULL,NULL,'oid','kalshi_demo')")
    c.execute("INSERT INTO simulations VALUES (1,0.04,0.55,0.5,0.57,0.53)")
    # Markets: one full-game valid book (game date today), one prop with 0/1
    # empty book, one weather bracket closing today with 0/0 book.
    c.execute("INSERT INTO markets VALUES ('KXNBAGAME-26DEC26PHXDAL-PHX','Phoenix wins','KXNBAGAME','NBA',NULL,0.41,0.43,0.42,0.41,100,200,'2026-12-29T01:00:00Z','kalshi_demo')")
    c.execute("INSERT INTO markets VALUES ('KXNBAPTS-26DEC26PHXDAL-PHXBOOKER-30','Devin Booker: 30+ points','KXNBAPTS','NBA',NULL,0.0,1.0,0.505,0.99,0,0,'2026-12-29T01:00:00Z','kalshi_demo')")
    c.execute("INSERT INTO markets VALUES ('KXHIGHNYC-26DEC26-T40','Will NYC high be 40 or above?','KXHIGHNYC','Weather',NULL,0.0,0.0,0.0,0.0,0,0,'2026-12-26T23:00:00Z','kalshi_demo')")
    # Ticks: valid series 0.40 -> 0.55 jump (real), then empty-book 0/1 tick
    # (mid 0.505) which must NOT create a valid jump, then back to valid.
    ticks = [
        ("AAA", 1000.0, 80000.0, 0.39, 0.41, 0.40, 0.40),
        ("AAA", 1100.0, 79900.0, 0.54, 0.56, 0.55, 0.55),   # +0.15 valid jump
        ("AAA", 1200.0, 79800.0, 0.0, 1.0, 0.505, 0.99),    # empty book artifact
        ("AAA", 1300.0, 79700.0, 0.54, 0.56, 0.55, 0.55),
        ("KXHIGH-SEED-DEMO", 1000.0, 5000.0, 0.0, 0.0, 0.0, 0.0),
    ]
    for t in ticks:
        c.execute("INSERT INTO price_ticks(ticker,ts,seconds_to_close,yes_bid,yes_ask,yes_mid,last_price,source) VALUES(?,?,?,?,?,?,?,'kalshi_demo')", t)
    c.execute("INSERT INTO price_moves VALUES (1,'AAA',1100,0.0,0.995,0.995,'','NO_NEWS_FOUND','')")
    c.execute("INSERT INTO weather_revisions(ticker,ts,forecast_value,source) VALUES ('KXHIGH-SEED-DEMO',1000,58.5,'SEED_SYNTHETIC')")
    c.execute("INSERT INTO players VALUES ('P1','NBA','Seed','Real Name','PG',25,7,24,0.25,'{\"points_24\": 9}','SEED_SYNTHETIC',0)")
    c.commit()
    c.close()
    return path


def _conn(tmp_path):
    db = make_db(tmp_path / "t.db")
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    return c, db


def test_pure_helpers():
    assert is_valid_book(0.41, 0.43)
    assert not is_valid_book(0.0, 1.0)
    assert not is_valid_book(0.0, 0.0)
    assert not is_valid_book(None, 0.5)
    assert abs(ev_recomputed(0.6, 0.5) - (0.6 - 0.5 - 0.07 * 0.25)) < 1e-9
    lo, hi = wilson_interval(0, 10)
    assert lo == 0.0 and 0 < hi < 0.4
    assert pearson([1, 2, 3], [2, 4, 6]) == 1.0
    assert spearman([1, 2, 3, 4], [10, 20, 15, 40]) is not None
    assert bucket_label(-5) == "<0 (past close)"
    assert bucket_label(100) == "<1h"
    assert bucket_label(90000) == "1d-7d"


def test_gate_audit_recomputes_75pct_and_hard_gates(tmp_path):
    conn, _ = _conn(tmp_path)
    g = gate_audit(conn)
    assert g["n_signals"] == 4
    assert g["signals_with_exactly_10_gates"] == 4
    # Signal 2 stored BET at 7/10 -> exactly one mismatch.
    assert g["n_mismatches"] == 1
    assert g["decision_mismatches"][0]["signal_id"] == 2
    # Signal 4: 7/10 positive EV REJECT -> near miss.
    assert any(x["signal_id"] == 4 for x in g["near_miss_top"])
    # Sweep is monotone non-decreasing as bar lowers is not required;
    # at 1.00 no signal qualifies (none is 10/10 here).
    assert g["threshold_sweep_bets"]["1.0"] == 0
    assert g["threshold_sweep_bets"]["0.75"] >= 1
    # Dropping AGREEMENT promotes signal 4 (7/10 -> 7/9 with agreement out).
    assert g["drop_one_gate_ablation"]["AGREEMENT"]["new_bets_if_dropped"] >= 1


def test_staking_audit_flags_legacy_over_cap(tmp_path):
    conn, _ = _conn(tmp_path)
    s = staking_audit(conn)
    assert s["legacy_v1_over_cap_signals"] == 1
    assert any(v["kind"] == "units_over_1" and v["signal_id"] == 3 for v in s["violations"])
    assert s["trades"][0]["cost_usd"] == 2.5
    assert s["trades"][0]["implied_units"] == 0.25


def test_slate_classification_and_ticker_date():
    assert classify_series("KXNBAGAME") == "full_game"
    assert classify_series("KXNBAPTS") == "player_prop"
    assert classify_series("KXNBATOTAL") == "game_total_or_spread"
    assert classify_series("KXHIGHNYC") == "weather"
    assert ticker_game_date("KXNBAGAME-26DEC26PHXDAL-PHX") == "2026-12-26"
    assert ticker_game_date("KXBTC-26DEC26") == "2026-12-26"
    assert ticker_game_date("NOPE") is None


def test_time_price_valid_only_excludes_empty_book_artifact(tmp_path):
    conn, _ = _conn(tmp_path)
    tp = time_price_study(conn)
    assert tp["ticks_total"] == 5
    # Only 3 valid ticks (AAA x3); seed weather tick is 0/0 -> invalid.
    assert tp["ticks_valid_book"] == 3
    # Exactly one genuine >=10c valid jump (0.40 -> 0.55); the 0/1 empty
    # book tick in between must not manufacture additional jumps.
    assert tp["jumps_ge_10c_valid_only_within_1h"] == 1
    assert tp["jumps_top"][0]["ticker"] == "AAA"
    pm = price_moves_audit(conn)
    assert pm["n_price_moves_stored"] == 1
    assert pm["extreme_share_pct"] == 100.0


def test_weather_study_synthetic_only(tmp_path):
    conn, _ = _conn(tmp_path)
    w = weather_study(conn, as_of_ts=0)
    assert w["weather_markets_in_db"] == 1
    assert w["forecast_revisions_by_ticker"] == {"KXHIGH-SEED-DEMO": 1}
    assert w["weather_actuals_rows"] == 0
    assert "SYNTHETIC" in w["finding"] or "synthetic" in w["finding"]


def test_espn_constants_mbb_wbb_no_games():
    leagues = {(x[0], x[3]) for x in ESPN_TODAY_20261226}
    assert ("MBB", "No games on 2026-12-26 (ESPN scoreboard, verified negative)") in leagues
    assert ("WBB", "No games on 2026-12-26 (ESPN scoreboard, verified negative)") in leagues
    assert any(x[0] == "NBA" and "Final" in x[3] for x in ESPN_TODAY_20261226)


def test_build_payload_does_not_mutate_db(tmp_path):
    from sh_8b476043.report__sh8b476043 import build_payload, render_trade_report
    db = make_db(tmp_path / "t2.db")
    before = hashlib.sha256(Path(db).read_bytes()).hexdigest()
    payload = build_payload(db, as_of_ts=1766793600, slate_date="2026-12-26")
    after = hashlib.sha256(Path(db).read_bytes()).hexdigest()
    assert before == after
    md = render_trade_report(payload)
    for needle in ("TRADE ANALYSIS", "Validation gates", "1-unit", "Weather",
                   "Open questions", "Rankings"):
        assert needle in md
    assert payload["slate"]["sports_full_game_today"]
    assert payload["parlays_9of10"]["n_legs_ge_9_of_10"] == 1

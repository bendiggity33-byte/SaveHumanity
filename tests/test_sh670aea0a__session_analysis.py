"""Tests for session sh670aea0a analysis engine (read-only, canonical reuse)."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

_spec = importlib.util.spec_from_file_location(
    "sh670aea0a_session_analysis",
    ROOT / "sh_670aea0a" / "sh670aea0a__session_analysis.py")
SA = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SA)

SCHEMA = [
    "CREATE TABLE signals(id INTEGER PRIMARY KEY, ts REAL, game_id TEXT, ticker TEXT,"
    " strategy_id TEXT, side TEXT, model_prob REAL, market_prob REAL, price_usd REAL,"
    " ev_per_contract REAL, units REAL, decision TEXT, decision_reason TEXT, created_at REAL)",
    "CREATE TABLE validation_gates(id INTEGER PRIMARY KEY, signal_id INTEGER,"
    " gate_name TEXT, passed INTEGER, value TEXT, detail TEXT)",
    "CREATE TABLE trades(id INTEGER PRIMARY KEY, signal_id INTEGER, client_order_id TEXT,"
    " ticker TEXT, side TEXT, contracts INTEGER, price_usd REAL, units REAL,"
    " strategy_id TEXT, category TEXT, league TEXT, status TEXT, entry_reason TEXT,"
    " exit_reason TEXT, placed_at REAL, settled_at REAL, outcome TEXT, pnl_usd REAL,"
    " kalshi_order_id TEXT, source TEXT)",
    "CREATE TABLE games(game_id TEXT PRIMARY KEY, league TEXT, date TEXT, tip_time TEXT,"
    " away_team TEXT, home_team TEXT, status TEXT, away_score REAL, home_score REAL,"
    " verified INTEGER, source TEXT, retrieved_at REAL)",
    "CREATE TABLE markets(ticker TEXT, event_ticker TEXT, series_ticker TEXT, title TEXT,"
    " category TEXT, league TEXT, yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL,"
    " open_interest REAL, volume REAL, close_time TEXT, game_id TEXT, market_kind TEXT,"
    " side_team TEXT, line REAL, source TEXT, retrieved_at REAL)",
    "CREATE TABLE price_ticks(id INTEGER PRIMARY KEY, ticker TEXT, ts REAL,"
    " seconds_to_close REAL, yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL,"
    " source TEXT)",
    "CREATE TABLE price_moves(id INTEGER PRIMARY KEY, ticker TEXT, ts REAL,"
    " from_price REAL, to_price REAL, move_usd REAL, news_urls TEXT, news_status TEXT,"
    " notes TEXT)",
    "CREATE TABLE simulations(id INTEGER PRIMARY KEY, game_id TEXT, ts REAL,"
    " estimator_a_home_win REAL, estimator_b_home_win REAL, disagreement REAL,"
    " blended_home_win REAL, market_home_win REAL, final_home_win REAL, n_sims INTEGER,"
    " inj_swing REAL, notes TEXT)",
    "CREATE TABLE players(player_id TEXT, league TEXT, team TEXT, name TEXT, position TEXT,"
    " season_ppg REAL, season_sd REAL, career_ppg REAL, minutes_share REAL,"
    " last10_over_counts TEXT, source TEXT, retrieved_at REAL)",
    "CREATE TABLE weather_events(id INTEGER PRIMARY KEY, ticker TEXT, station TEXT,"
    " event_date TEXT, threshold_value REAL, threshold_unit TEXT, source TEXT)",
    "CREATE TABLE weather_revisions(id INTEGER PRIMARY KEY, ticker TEXT, ts REAL,"
    " forecast_value REAL, source TEXT, payload_sha256 TEXT)",
    "CREATE TABLE ledger(seq INTEGER PRIMARY KEY, ts REAL, kind TEXT, payload TEXT,"
    " prev_hash TEXT, entry_hash TEXT)",
    "CREATE TABLE team_stats(id INTEGER PRIMARY KEY)",
    "CREATE TABLE injuries(id INTEGER PRIMARY KEY)",
    "CREATE TABLE preregistrations(strategy_id TEXT, frozen_at REAL, payload TEXT,"
    " payload_sha256 TEXT)",
    "CREATE TABLE suggestions(id INTEGER PRIMARY KEY, title TEXT, status TEXT)",
    "CREATE TABLE settlements(id INTEGER PRIMARY KEY)",
    "CREATE TABLE market_resolutions(id INTEGER PRIMARY KEY)",
    "CREATE TABLE player_game_stats(id INTEGER PRIMARY KEY)",
]

GATE_NAMES = ["FRESHNESS", "PROVENANCE", "EDGE_VS_MARKET", "EDGE_EV", "AGREEMENT",
              "SAMPLE_MC", "LIQUIDITY", "EVENT_INTEGRITY", "CONCENTRATION", "RISK_LIMITS"]


def _seed(db: Path):
    conn = sqlite3.connect(db)
    for stmt in SCHEMA:
        conn.execute(stmt)
    # signal 1: penny BET, 9/10 gates, AGREEMENT fails with disagreement 0.5215
    conn.execute("INSERT INTO signals VALUES(1,1000,'G1','T1','S1','yes',0.26,0.0,0.02,"
                 "0.2394,0.25,'BET','9/10 gates',1000)")
    for name in GATE_NAMES:
        passed = 0 if name == "AGREEMENT" else 1
        val = "0.5215" if name == "AGREEMENT" else "1"
        conn.execute("INSERT INTO validation_gates(signal_id,gate_name,passed,value,detail)"
                     " VALUES(1,?,?,?, 'd')", (name, passed, val))
    # signal 2: REJECT seed, 5/10
    conn.execute("INSERT INTO signals VALUES(2,1000,'G2','T2','S1','yes',0.50,0.55,0.55,"
                 "-0.06,0.0,'REJECT','5/10 gates; hard fail',1000)")
    for i, name in enumerate(GATE_NAMES):
        conn.execute("INSERT INTO validation_gates(signal_id,gate_name,passed,value,detail)"
                     " VALUES(2,?,?,?, 'd')", (name, 1 if i < 5 else 0, "0"))
    conn.execute("INSERT INTO trades VALUES(1,1,'coid1','T1','yes',100,0.02,0.25,'S1','NBA',"
                 "'NBA','closed','entry reason','HARD_STOP exit',900,950,NULL,-1.0,'oid','kalshi_demo')")
    conn.execute("INSERT INTO trades VALUES(2,1,'coid2','T9','yes',10,0.50,0.25,'S1','NBA',"
                 "'NBA','resting','entry2',NULL,900,NULL,NULL,NULL,'oid2','kalshi_demo')")
    conn.execute("INSERT INTO games VALUES('G1','NBA','2026-12-29',NULL,'Away A','Home B',"
                 "'scheduled',NULL,NULL,0,'kalshi_demo_event_ticker',1000)")
    conn.execute("INSERT INTO markets VALUES('T1','E1','KXNBAGAME','Game','NBA','NBA',0.40,"
                 "0.44,0.42,0.42,100,10,'2026-12-30T00:00:00Z','G1','moneyline','HOME',NULL,"
                 "'kalshi_demo',1000)")
    conn.execute("INSERT INTO markets VALUES('TPROP','E1','KXNBAPTS','Prop','NBA','NBA',0.4,"
                 "0.5,0.45,0.45,100,10,'2026-12-30T00:00:00Z','G1','player_prop','P1',20.0,"
                 "'kalshi_demo',1000)")
    for ts, stc, mid in [(1000, 80000, 0.40), (1100, 79900, 0.45), (1200, 79800, 0.44),
                         (1300, -50, 0.44)]:
        conn.execute("INSERT INTO price_ticks(ticker,ts,seconds_to_close,yes_bid,yes_ask,"
                     "yes_mid,source) VALUES('T1',?,?,?,?,?, 'kalshi_demo')",
                     (ts, stc, mid - 0.02, mid + 0.02, mid))
    conn.execute("INSERT INTO price_moves VALUES(1,'T1',1200,0.40,0.55,0.15,'','NO_NEWS_FOUND','m')")
    conn.execute("INSERT INTO players VALUES('P1','NBA','Team A','Player One','G',24,5,26,0.3,"
                 '\'{"points_20": 10}\',\'SEED_SYNTHETIC\',1000)')
    conn.execute("INSERT INTO players VALUES('P2','NBA','Team B','Player Two','G',20,5,21,0.3,"
                 '\'{"points_20": 9}\',\'SEED_SYNTHETIC\',1000)')
    conn.execute("INSERT INTO players VALUES('P3','NBA','Team C','Player Three','G',20,5,21,0.3,"
                 '\'{"points_20": 5}\',\'SEED_SYNTHETIC\',1000)')
    conn.execute("INSERT INTO weather_events VALUES(1,'WSEED','ST','SEED',60,'F','SEED_SYNTHETIC')")
    conn.execute("INSERT INTO weather_revisions VALUES(1,'WSEED',1000,58.5,'SEED_SYNTHETIC',NULL)")
    conn.execute("INSERT INTO weather_revisions VALUES(2,'WSEED',2000,61.0,'SEED_SYNTHETIC',NULL)")
    conn.commit()
    conn.close()


@pytest.fixture(scope="module")
def payload(tmp_path_factory):
    db = tmp_path_factory.mktemp("sh670") / "fixture.db"
    _seed(db)
    before = hashlib.sha256(db.read_bytes()).hexdigest()
    p = SA.build_payload(str(db))
    assert hashlib.sha256(db.read_bytes()).hexdigest() == before, "payload must be read-only"
    return p


def test_ledger_empty_chain_verifies(payload):
    assert payload["ledger_verification"]["ok"] is True
    assert payload["table_counts"]["signals"] == 2
    assert payload["table_counts"]["validation_gates"] == 20


def test_gate_ablation_ten_gates_and_hard_block(payload):
    ab = payload["gate_ablation"]
    assert ab["signals_n"] == 2 and ab["bets_n"] == 1
    assert ab["signals_ge_8_of_10_n"] == 1
    names = {g["gate"] for g in ab["gates"]}
    assert len(names) == 10
    agreement = next(g for g in ab["gates"] if g["gate"] == "AGREEMENT")
    assert agreement["pass_rate_among_bets"] == 0.0
    assert "AGREEMENT" not in ab["constant_gates"]


def test_trade_ranking_roi_and_flags(payload):
    tr = payload["trades"]
    assert tr["ranked_by_pnl_desc"][0] == 1
    t1 = tr["trades"][0]
    assert t1["roi_on_stake"] == pytest.approx(-0.5)
    assert t1["gates_passed"] == 9 and t1["gates_total"] == 10
    assert any("penny" in f for f in t1["flags"])
    assert any("disagreement" in f for f in t1["flags"])
    assert tr["n_resting"] == 1
    assert tr["realized_pnl_usd"] == pytest.approx(-1.0)


def test_staking_standardization_and_a1_guard(payload):
    st = payload["staking_standardization"]
    row1 = next(r for r in st["rows"] if r["signal_id"] == 1)
    assert row1["standardized_tier"] == "Low"
    assert row1["standardized_units"] == 0.25
    assert row1["guard_block"] is True          # $0.02 < $0.10 floor
    assert row1["guarded_units"] == 0.0
    assert st["bets_blocked_by_A1_guard_n"] == 1
    assert st["tier_histogram_bets_only"] == {"Low": 1}


def test_daily_slate_moneyline_only_and_nine_of_ten(payload):
    ds = payload["daily_slate"]
    g1 = next(g for g in ds["slate"] if g["game_id"] == "G1")
    assert [m["ticker"] for m in g1["markets"]] == ["T1"]       # prop excluded
    assert g1["linked_non_moneyline_markets_n"] == 1
    names = {x["name"] for x in ds["nine_of_ten_legs"]}
    assert names == {"Player One", "Player Two"}
    par = ds["daily_parlay_demo"]
    assert par is not None
    assert {x["team"] for x in par["legs"]} == {"Team A", "Team B"}
    assert par["naive_independence_prob"] == pytest.approx((11 / 12) * (10 / 12), abs=1e-3)
    assert SA.copula_joint(0.5, 0.5, 0.0) == pytest.approx(0.25)
    assert SA.copula_joint(0.9, 0.9, 0.3) > 0.81                 # positive rho lifts joint
    assert SA.pearson([1, 2, 3], [2, 4, 6]) == pytest.approx(1.0)


def test_weather_and_time_price(payload):
    w = payload["weather"]
    assert w["seed_revision_rows"] == 2
    assert len(w["seed_revision_windows"]) == 1
    tp = payload["time_price"]
    neg = next(b for b in tp["buckets"] if "negative" in b["seconds_to_close_bucket"])
    assert neg["n_ticks"] == 1                                   # counted, not hidden
    assert tp["price_moves_n"] == 1 and tp["moves_with_news_urls_n"] == 0


def test_exit_counterfactual_and_renderers(payload):
    ex = payload["exit_counterfactual"]
    assert len(ex["trades"]) == 2
    assert all("v3_penny_guard" in r and "v2_no_penny_guard" in r for r in ex["trades"])
    report = SA.render_trade_report(payload)
    assert "Ranked trades" in report and "Questions" in report
    assert "Trade #1" in report and "HARD_STOP" in report
    assert len(payload["open_questions"]) >= 15
    dash = SA.render_dashboard(payload)
    assert "PROJECTION" in dash and "BET" in dash and "Disagreement" in dash
    slate_md = SA.render_slate_report(payload)
    assert "Sec to close" in slate_md and "9+ of last 10" in slate_md


def test_generated_filenames_windows_safe():
    from savehumanity.ids import validate_windows_safe
    for name in ("sh670aea0a__payload.json",
                 "sh670aea0a__TRADE_ANALYSIS_AND_STRATEGY_RESEARCH.md",
                 "sh670aea0a__DAILY_SLATE_PRICE_TIME.md",
                 "sh670aea0a__dashboard.html",
                 "sh670aea0a__session_analysis.py"):
        validate_windows_safe(name)  # raises if not Windows-safe

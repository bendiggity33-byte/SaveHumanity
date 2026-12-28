"""Kalshi 4.0 (sh726d6842) — settlement bridge, gate ablation, fees, synthetic gates."""
import json
import math
import os
import sqlite3

import pytest

from savehumanity import kalshi4_726d6842 as k4


def _db(tmp_path):
    path = str(tmp_path / "t.db")
    c = sqlite3.connect(path)
    c.executescript("""
    CREATE TABLE markets (ticker TEXT, event_ticker TEXT, series_ticker TEXT, title TEXT,
      category TEXT, league TEXT, yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL,
      open_interest REAL, volume REAL, close_time TEXT, game_id TEXT, market_kind TEXT,
      side_team TEXT, line REAL, source TEXT, retrieved_at REAL, price_ranges TEXT);
    CREATE TABLE signals (id INTEGER PRIMARY KEY, ts REAL, game_id TEXT, ticker TEXT,
      strategy_id TEXT, side TEXT, model_prob REAL, market_prob REAL, price_usd REAL,
      ev_per_contract REAL, units REAL, decision TEXT, decision_reason TEXT, created_at REAL);
    CREATE TABLE validation_gates (id INTEGER PRIMARY KEY, signal_id INTEGER, gate_name TEXT,
      passed INTEGER, value TEXT, detail TEXT);
    CREATE TABLE trades (id INTEGER PRIMARY KEY, signal_id INTEGER, client_order_id TEXT,
      ticker TEXT, side TEXT, contracts INTEGER, price_usd REAL, units REAL, strategy_id TEXT,
      category TEXT, league TEXT, status TEXT, entry_reason TEXT, exit_reason TEXT,
      placed_at REAL, settled_at REAL, outcome TEXT, pnl_usd REAL, kalshi_order_id TEXT, source TEXT);
    CREATE TABLE price_ticks (id INTEGER PRIMARY KEY, ticker TEXT, ts REAL, seconds_to_close REAL,
      yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL, source TEXT);
    CREATE TABLE price_moves (id INTEGER PRIMARY KEY, ticker TEXT, ts REAL, from_price REAL,
      to_price REAL, move_usd REAL, news_urls TEXT, news_status TEXT, notes TEXT);
    CREATE TABLE settlements (id INTEGER PRIMARY KEY);
    CREATE TABLE market_resolutions (ticker TEXT, series_ticker TEXT, category TEXT,
      title TEXT, result TEXT, close_time TEXT, settlement_ts TEXT, source TEXT, retrieved_at REAL);
    CREATE TABLE games (game_id TEXT, league TEXT, date TEXT, tip_time TEXT, away_team TEXT,
      home_team TEXT, status TEXT, away_score INTEGER, home_score INTEGER, q1_away REAL,
      q2_away REAL, q3_away REAL, q4_away REAL, q1_home REAL, q2_home REAL, q3_home REAL,
      q4_home REAL, source TEXT, verified INTEGER, retrieved_at REAL);
    CREATE TABLE team_stats (id INTEGER PRIMARY KEY, league TEXT, team TEXT, season TEXT,
      games_played INTEGER, wins INTEGER, losses INTEGER, points_for REAL, points_against REAL,
      opp_points_for REAL, opp_points_against REAL, pace REAL, off_rating REAL, def_rating REAL,
      net_rating REAL, source TEXT, retrieved_at REAL, payload_sha256 TEXT);
    CREATE TABLE weather_revisions (id INTEGER PRIMARY KEY, ticker TEXT, ts REAL,
      forecast_value REAL, source TEXT, payload_sha256 TEXT);
    CREATE TABLE weather_actuals (id INTEGER PRIMARY KEY, ticker TEXT, ts REAL,
      actual_value REAL, source TEXT);
    """)
    return c, path


def _finals():
    return [{"league": "NBA", "date": "2026-12-26T20:30Z", "home_abbr": "DAL",
             "away_abbr": "PHX", "home_score": 120, "away_score": 100,
             "winner_abbr": "DAL", "source": "ESPN"}]


def test_fee_formula_ceil_to_cent():
    assert k4.kalshi_fee_usd(10, 0.50) == 0.18  # 0.07*10*.5*.5=0.175 -> ceil 0.18
    assert k4.kalshi_fee_usd(10, 0.02) == 0.02  # 0.01372 -> 0.02
    assert k4.kalshi_fee_usd(0, 0.5) == 0.0
    assert k4.kalshi_fee_usd(10, 1.0) == 0.0


def test_parse_nba_ticker():
    assert k4.parse_nba_game_ticker("KXNBAGAME-26DEC25PHILAL-LAL") == ("PHI", "LAL", "LAL")
    assert k4.parse_nba_game_ticker("KXNBAGAME-26DEC26PHXDAL-PHX") == ("PHX", "DAL", "PHX")
    assert k4.parse_nba_game_ticker("KXBTC-26DEC26-T10") is None
    assert k4.parse_nba_game_ticker("KXNBAGAME-26DEC26PHXDAL-XXX") is None


def test_settlement_dual_source_and_conflict(tmp_path):
    c, _ = _db(tmp_path)
    c.execute("INSERT INTO trades (id,ticker,side,contracts,price_usd,status) VALUES "
              "(1,'KXNBAGAME-26DEC26PHXDAL-PHX','yes',10,0.36,'resting'),"
              "(2,'KXNBAGAME-26DEC26PHXDAL-PHX','yes',10,0.36,'closed')")
    c.commit()
    res = {"KXNBAGAME-26DEC26PHXDAL-PHX": {"result": "no"}}  # DAL won -> PHX yes loses
    out = k4.settle_resting_trades(c, res, _finals())
    assert out[0]["tier"] == "DUAL_SOURCE" and out[0]["win"] is False
    assert out[0]["pnl_gross"] == pytest.approx(-3.6)
    # conflicting ESPN (pretend PHX won) -> never settles
    bad = [dict(_finals()[0], winner_abbr="PHX")]
    out2 = k4.settle_resting_trades(c, res, bad)
    assert out2[0]["tier"] == "CONFLICT_NO_SETTLE" and "win" not in out2[0]


def test_drawdown_and_summarise():
    assert k4.drawdown([5, -2, -4, 10, -3]) == 6.0  # peak 5 -> trough -1
    rows = [{"win": True, "cost": 3.6, "fee": 0.2, "contracts": 10,
             "pnl_gross": 6.4, "pnl_net": 6.2, "ts": 1},
            {"win": False, "cost": 3.6, "fee": 0.2, "contracts": 10,
             "pnl_gross": -3.6, "pnl_net": -3.8, "ts": 2}]
    m = k4.summarise_pnl(rows)
    assert m["n"] == 2 and m["wins"] == 1 and m["max_drawdown_usd"] == 3.8
    assert m["poisson_binomial_test"] is not None
    lo, hi = k4.wilson_ci(0, 0)
    assert (lo, hi) == (0.0, 1.0)


def test_gate_ablation_counterfactual(tmp_path):
    c, _ = _db(tmp_path)
    gates = ["FRESHNESS", "PROVENANCE", "EDGE_EV", "AGREEMENT", "LUCK_BAND",
             "SAMPLE_MC", "INJURY_RISK", "LIQUIDITY", "CONCENTRATION", "RISK_LIMITS"]
    c.execute("INSERT INTO markets (ticker,category,league,source) VALUES "
              "('KXNBAGAME-26DEC26PHXDAL-PHX','NBA','NBA','kalshi_demo'),"
              "('KXNBAGAME-26DEC26PHXDAL-DAL','NBA','NBA','kalshi_demo')")
    # signal 1: 9/10 gates (fails LIQUIDITY), PHX yes @0.36 units 0.25 -> resolves no (lose)
    # signal 2: 5/10 gates, DAL yes @0.60 units 0 -> resolves yes (win at Low 0.25u CF stake)
    c.execute("INSERT INTO signals (id,ts,ticker,strategy_id,side,model_prob,market_prob,price_usd,units,decision) VALUES "
              "(1,1,'KXNBAGAME-26DEC26PHXDAL-PHX','S1','yes',0.5,0.36,0.36,0.25,'REJECT'),"
              "(2,2,'KXNBAGAME-26DEC26PHXDAL-DAL','S1','yes',0.7,0.6,0.60,0,'REJECT')")
    for i, g in enumerate(gates):
        c.execute("INSERT INTO validation_gates (signal_id,gate_name,passed) VALUES (1,?,?)",
                  (g, 0 if g == "LIQUIDITY" else 1))
        c.execute("INSERT INTO validation_gates (signal_id,gate_name,passed) VALUES (2,?,?)",
                  (g, 1 if i < 5 else 0))
    c.commit()
    res = {"KXNBAGAME-26DEC26PHXDAL-PHX": {"result": "no"},
           "KXNBAGAME-26DEC26PHXDAL-DAL": {"result": "yes"}}
    cf = k4.counterfactual_signals(c, res)
    by_id = {s["id"]: s for s in cf}
    assert by_id[1]["gates_passed"] == 9 and by_id[1]["win"] is False
    assert by_id[2]["gates_passed"] == 5 and by_id[2]["win"] is True
    assert by_id[2]["units_counterfactual"] == 0.25 and by_id[2]["units_was_zero"] is True
    abl = {r["min_gates_passed_k"]: r for r in k4.gate_ablation(cf)}
    assert abl[0]["plain"]["n"] == 2
    assert abl[9]["plain"]["n"] == 1 and abl[9]["plain"]["wins"] == 0
    assert abl[10]["plain"]["n"] == 0


def test_synthetic_experiment_seeded_shape():
    a = k4.synthetic_gate_experiment(seed=7266842, n=2000)
    b = k4.synthetic_gate_experiment(seed=7266842, n=2000)
    assert a == b  # fully deterministic under the preregistered seed
    for regime in ("informative", "uninformative", "adversarial"):
        rows = a["regimes"][regime]
        assert [r["k"] for r in rows] == list(range(11))
        sel = [r["selected"] for r in rows]
        assert sel == sorted(sel, reverse=True)  # stricter k never selects more


def test_injury_experiment_runs_and_control_zero_swing():
    out = k4.injury_swing_experiment(n_sims=800)
    ctrl = [s for s in out["scenarios"] if "control" in s["scenario"]][0]
    assert ctrl["injury_swing_home_win"] == 0.0
    star_out = [s for s in out["scenarios"] if s["scenario"] == "home star OUT"][0]
    assert star_out["injury_swing_home_win"] > 0.005
    assert star_out["expected_home_points"] < star_out["expected_home_points_healthy"]


def test_deterministic_coid_and_demo_auth_unconfigured(monkeypatch):
    a = k4.deterministic_client_order_id("S", "T", 7)
    assert a == k4.deterministic_client_order_id("S", "T", 7)
    assert a != k4.deterministic_client_order_id("S", "T", 8)
    for v in ("KALSHI_KEY_ID", "KALSHI_PRIVATE_KEY"):
        monkeypatch.delenv(v, raising=False)
    d = k4.demo_auth_check()
    assert d["authenticated"] is False and "not set" in d["reason"]


def test_no_real_money_paths():
    src = open(os.path.join(os.path.dirname(k4.__file__), "kalshi4_726d6842.py")).read()
    assert "api.elections.kalshi.com" not in src  # prod host never contacted
    assert "place_order" not in src  # research module never orders


def test_full_analysis_on_repo_db_smoke():
    """Offline end-to-end on the real stored DB (skip if absent in a sparse checkout)."""
    if not os.path.exists("data/savehumanity.db"):
        pytest.skip("canonical DB not present")
    p = k4.run_analysis(run_synthetic=False, run_injury=False)
    bridge = [t for t in p["settlement_bridge"] if t["status"] in ("resting", "executed", "open")]
    assert bridge, "expected open demo trades in canonical DB"
    settled = [t for t in bridge if "win" in t]
    assert settled, "dual-source bridge should settle at least one resting trade from stored data"
    for t in settled:
        assert t["tier"] in ("DUAL_SOURCE", "KALSHI_ONLY", "ESPN_ONLY")
    abl = p["gate_ablation"]
    assert [r["min_gates_passed_k"] for r in abl] == list(range(11))
    ns = [r["plain"].get("n", 0) for r in abl]
    assert ns == sorted(ns, reverse=True)
    pt = p["price_time"]
    assert pt["series_init_artifacts_from_price_0"] > 0
    assert pt["jump_alignment"]["n"] >= 0


def test_tick_jump_study_alignment():
    rows = [
        {"ts": 100.0, "yes_bid": 0.40, "yes_ask": 0.44},
        {"ts": 200.0, "yes_bid": 0.55, "yes_ask": 0.59},   # +0.15 jump toward yes
        {"ts": 300.0, "yes_bid": 0.30, "yes_ask": 0.34},   # -0.25 jump away from yes
        {"ts": 400.0, "yes_bid": 0.0, "yes_ask": 1.0},     # placeholder book: resets chain
        {"ts": 500.0, "yes_bid": 0.60, "yes_ask": 0.64},   # no prev valid -> no jump
    ]
    by_ticker = {"KXNBAGAME-X": rows}
    markets = {"KXNBAGAME-X": {"close_time": "1970-01-01T01:00:00Z"}}
    res = {"KXNBAGAME-X": {"result": "yes", "detected_at": "1970-01-01T01:00:00Z"}}
    out = k4._tick_jump_study(by_ticker, markets, res)
    assert out["n"] == 2 and out["aligned"] == 1 and out["rate"] == 0.5


def test_db_resolutions_loader(tmp_path):
    c, _ = _db(tmp_path)
    c.execute("INSERT INTO market_resolutions (ticker,result,settlement_ts,source) VALUES "
              "('KXNBAGAME-26DEC26PHXDAL-PHX','no','2026-12-27T16:15:42Z','kalshi_demo'),"
              "('BAD','maybe',NULL,'kalshi_demo')")
    c.commit()
    out = k4.load_db_resolutions(c)
    assert out["KXNBAGAME-26DEC26PHXDAL-PHX"]["result"] == "no"
    assert "BAD" not in out  # non yes/no results never load
    assert k4.load_db_verified_finals(c) == []  # no verified finals in fixture

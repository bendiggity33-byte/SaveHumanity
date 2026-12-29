"""Tests for savehumanity/v4_maxexec.py (session a4989387).

Fixture DBs are synthetic and tiny; the point is to pin the module's
honesty invariants:
- HWR is never standings W/(W+L) (identically 0.5 -> zero HCA).
- Extended grid never drops hard gates; sub-$0.10 entry floor binds.
- Simulation sweep uses unordered pairs (no symmetry duplication).
- MTM/exit replay falls back to NO_MARKET_PRICE, never a stored mid.
- Stored-BET-without-trade audit finds blocked signals.
"""
import json
import sqlite3

import pytest

from savehumanity.config import Config
from savehumanity import v4_maxexec as V


DDL = """
CREATE TABLE markets(ticker TEXT,event_ticker TEXT,series_ticker TEXT,title TEXT,
  category TEXT,league TEXT,yes_bid REAL,yes_ask REAL,yes_mid REAL,last_price REAL,
  open_interest INT,volume INT,close_time TEXT,game_id TEXT,market_kind TEXT,
  side_team TEXT,line REAL,source TEXT,retrieved_at REAL,price_ranges TEXT);
CREATE TABLE signals(id INT,ts REAL,game_id TEXT,ticker TEXT,strategy_id TEXT,side TEXT,
  model_prob REAL,market_prob REAL,price_usd REAL,ev_per_contract REAL,units REAL,
  decision TEXT,decision_reason TEXT,created_at REAL);
CREATE TABLE validation_gates(id INT,signal_id INT,gate_name TEXT,passed INT,value TEXT,detail TEXT);
CREATE TABLE simulations(id INT,game_id TEXT,ts REAL,estimator_a_home_win REAL,
  estimator_b_home_win REAL,estimator_c_home_win REAL,disagreement REAL,
  blended_home_win REAL,market_home_win REAL,final_home_win REAL,n_sims INT,
  inj_swing REAL,notes TEXT);
CREATE TABLE team_stats(id INT,league TEXT,team TEXT,season TEXT,games_played INT,
  wins INT,losses INT,points_for REAL,points_against REAL,opp_points_for REAL,
  opp_points_against REAL,pace REAL,off_rating REAL,def_rating REAL,net_rating REAL,
  source TEXT,retrieved_at REAL,payload_sha256 TEXT);
CREATE TABLE players(player_id TEXT,league TEXT,team TEXT,name TEXT,position TEXT,
  season_ppg REAL,season_sd REAL,career_ppg REAL,minutes_share REAL,
  last10_over_counts TEXT,source TEXT,retrieved_at REAL);
CREATE TABLE games(game_id TEXT,league TEXT,date TEXT,tip_time TEXT,away_team TEXT,
  home_team TEXT,status TEXT,away_score REAL,home_score REAL,q1_away REAL,q2_away REAL,
  q3_away REAL,q4_away REAL,q1_home REAL,q2_home REAL,q3_home REAL,q4_home REAL,
  source TEXT,verified INT,retrieved_at REAL);
CREATE TABLE trades(id INT,signal_id INT,client_order_id TEXT,ticker TEXT,side TEXT,
  contracts INT,price_usd REAL,units REAL,strategy_id TEXT,category TEXT,league TEXT,
  status TEXT,entry_reason TEXT,exit_reason TEXT,placed_at REAL,settled_at REAL,
  outcome TEXT,pnl_usd REAL,kalshi_order_id TEXT,source TEXT);
CREATE TABLE market_resolutions(ticker TEXT,series_ticker TEXT,category TEXT,title TEXT,
  result TEXT,close_time TEXT,settlement_ts TEXT,source TEXT,retrieved_at REAL);
CREATE TABLE price_ticks(id INT,ticker TEXT,ts REAL,seconds_to_close REAL,yes_bid REAL,
  yes_ask REAL,yes_mid REAL,last_price REAL,source TEXT);
CREATE TABLE price_moves(id INT,ticker TEXT,ts REAL,from_price REAL,to_price REAL,
  move_usd REAL,news_urls TEXT,news_status TEXT,notes TEXT);
CREATE TABLE team_abbreviations(league TEXT,abbrev TEXT,team_name TEXT,source TEXT,retrieved_at REAL);
CREATE TABLE settlements(id INT,trade_id INT,game_id TEXT,settled_at REAL,verified_source TEXT,outcome TEXT,pnl_usd REAL);
CREATE TABLE weather_actuals(id INT,ticker TEXT,ts REAL,actual_value REAL,source TEXT);
CREATE TABLE weather_revisions(id INT,ticker TEXT,ts REAL,forecast_value REAL,source TEXT,payload_sha256 TEXT);
CREATE TABLE weather_events(id INT,ticker TEXT);
CREATE TABLE games_extra(x INT);
"""


def make_conn(tmp_path):
    path = tmp_path / "fixture.db"
    conn = sqlite3.connect(path)
    conn.executescript(DDL)
    # seed NBA teams + players (3 per team)
    seed = [("Aurora Aces", 3400.0, 3300.0), ("Empire Statesmen", 3350.0, 3380.0),
            ("Harbor City Tides", 3310.0, 3330.0)]
    for i, (team, pf, pa) in enumerate(seed):
        conn.execute("INSERT INTO team_stats VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                     (i, "NBA", team, "SYNTHETIC_SEED", 30, 16, 14, pf, pa, pa, pf,
                      99.0, 108.0, 105.0, 3.0, "SEED_SYNTHETIC", 0.0, "x"))
        for j in range(3):
            conn.execute("INSERT INTO players VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                         (f"P{i}{j}", "NBA", team, f"Player {i}-{j}", "G",
                          20.0 - 3 * j, 5.0, 20.0, 0.2, "{}", "SEED_SYNTHETIC", 0.0))
    # one stored simulation with NULL estimator_c (the backfill target)
    conn.execute("INSERT INTO simulations VALUES (1,'SEED-NBA-20261226-AUR-EMP',100.0,"
                 "0.62,0.51,NULL,0.11,0.57,0.58,0.57,20000,0.0,'{}')")
    # signals + gates: #1 BET 10/10 but NO trade (blocked), #2 REJECT 6/10
    conn.execute("INSERT INTO signals VALUES (1,100.0,'G1','TICK-BET','S1','yes',0.55,0.5,0.41,0.11,0.25,'BET','',100.0)")
    conn.execute("INSERT INTO signals VALUES (2,110.0,'G1','TICK-REJ','S1','yes',0.4,0.55,0.55,-0.17,0.0,'REJECT','',110.0)")
    # MARKET_PROFILE_GATES roster (validation.py) — the only fixture profile
    gates10 = ["FRESHNESS", "PROVENANCE", "EDGE_VS_MARKET", "EDGE_EV", "AGREEMENT",
               "SAMPLE_MC", "LIQUIDITY", "EVENT_INTEGRITY", "CONCENTRATION", "RISK_LIMITS"]
    for g in gates10:
        conn.execute("INSERT INTO validation_gates VALUES (NULL,1,?,1,'1','')", (g,))
    for i, g in enumerate(gates10):
        conn.execute("INSERT INTO validation_gates VALUES (NULL,2,?,?,'0','')",
                     (g, 1 if i < 6 else 0))
    conn.execute("INSERT INTO simulations VALUES (2,'G1',90.0,0.6,0.5,NULL,0.05,0.55,0.5,0.55,100,0.0,'{}')")
    # markets: one live-ish book for TICK-BET, one dead book for TICK-REJ
    conn.execute("INSERT INTO markets VALUES ('TICK-BET','EV1','SER','t','NBA','NBA',0.4,0.44,0.42,0.42,100,10,'2027-01-01T00:00:00Z','G1',NULL,NULL,NULL,'kalshi_demo',0,NULL)")
    conn.execute("INSERT INTO markets VALUES ('TICK-REJ','EV1','SER','t','NBA','NBA',0.0,0.0,0.0,0.0,0,0,'2027-01-01T00:00:00Z','G1',NULL,NULL,NULL,'kalshi_demo',0,NULL)")
    # resolution mirroring TICK-BET event (YES), plus a no-market resolution
    conn.execute("INSERT INTO market_resolutions VALUES ('TICK-BET','SER','NBA','t','yes','2026-12-31T00:00:00Z',NULL,'kalshi_demo',0)")
    conn.execute("INSERT INTO market_resolutions VALUES ('TICK-X','SER','Crypto','t','no','2026-12-31T00:00:00Z',NULL,'kalshi_demo',0)")
    conn.execute("INSERT INTO price_moves VALUES (1,'TICK-BET',1000.0,0.05,0.3,0.25,'','NO_NEWS_FOUND','')")
    conn.commit()
    conn.row_factory = sqlite3.Row
    return conn, str(path)


def _sig(i=1, px=0.41, p=0.55, gates_passed=10, dis=0.05, ts=100.0):
    names = ["freshness", "provenance", "edge_vs_market", "edge_ev", "agreement",
             "sample_mc", "liquidity", "event_integrity", "concentration", "risk_limits"]
    gates = {n: (idx < gates_passed) for idx, n in enumerate(names)}
    return {"id": i, "ts": ts, "ticker": f"T{i}", "strategy_id": "S", "side": "yes",
            "model_prob": p, "price_usd": px, "gates": gates, "disagreement": dis}


# ---------------------------------------------------------------- pure fns
def test_feed_hwr_uses_home_wins_not_standings_ratio(tmp_path):
    d = tmp_path / "feeds"
    d.mkdir()
    games = [{"home": {"score": 110}, "away": {"score": 100}},
             {"home": {"score": 90}, "away": {"score": 100}},
             {"home": {"score": 105}, "away": {"score": 99}},
             {"home": {"score": 88}, "away": {"score": 120}}]
    (d / "schedule_NBA_20261225.json").write_text(json.dumps({"games": games}))
    hwr, n = V._feed_home_win_rate(str(d), "NBA")
    assert n == 4 and hwr == 0.5
    games[1] = {"home": {"score": 130}, "away": {"score": 100}}
    (d / "schedule_NBA_20261225.json").write_text(json.dumps({"games": games}))
    hwr, n = V._feed_home_win_rate(str(d), "NBA")
    assert hwr == 0.75  # 3 home wins / 4 — not W/(W+L)


def test_feed_hwr_prior_fallback(tmp_path):
    d = tmp_path / "empty"
    d.mkdir()
    hwr, n = V._feed_home_win_rate(str(d), "NBA")
    assert (hwr, n) == (0.59, 0)  # pipeline prior


def test_extended_grid_hard_gates_structural_and_px_floor_binds():
    cfg = Config()
    penny = _sig(i=1, px=0.05, p=0.40)          # would pass EV/gates at px floor 0
    normal = _sig(i=2, px=0.41, p=0.55)
    no_prov = _sig(i=3, px=0.41, p=0.55)
    no_prov["gates"]["provenance"] = False
    sigs = [penny, normal, no_prov]
    r = V.evaluate_v4_config(sigs, required_passes=8,
                             hard_gates=("provenance", "risk_limits"),
                             min_ev=0.0, max_dis=None, min_px=0.10, max_gap=None, base=cfg)
    assert r["bet_signal_ids"] == [2]           # penny excluded, no-prov excluded
    r0 = V.evaluate_v4_config(sigs, required_passes=8,
                              hard_gates=("provenance", "risk_limits"),
                              min_ev=0.0, max_dis=None, min_px=0.0, max_gap=None, base=cfg)
    assert 1 in r0["bet_signal_ids"] and 3 not in r0["bet_signal_ids"]


def test_extended_grid_gap_axis_binds():
    cfg = Config()
    wide = _sig(i=1, px=0.41, p=0.85)           # gap 0.44 > 0.20
    r = V.evaluate_v4_config([wide], required_passes=8,
                             hard_gates=("provenance", "risk_limits"),
                             min_ev=0.0, max_dis=None, min_px=0.0, max_gap=0.20, base=cfg)
    assert r["n_bets"] == 0


def test_gate_pass_analysis_buckets():
    sigs = [_sig(i=1, gates_passed=10), _sig(i=2, gates_passed=6, px=0.55, p=0.4)]
    sigs[0]["decision"] = "BET"
    out = V.gate_pass_analysis(sigs)
    by = {r["gates_passed"]: r for r in out["by_gates_passed"]}
    assert by[10]["n"] == 1 and by[10]["bets_stored"] == 1
    assert by[6]["n"] == 1


# ---------------------------------------------------------------- fixture DB
def test_audit_counts_and_estimator_c_gap(tmp_path):
    conn, _ = make_conn(tmp_path)
    a = V.audit_database(conn)
    assert a["table_counts"]["signals"] == 2
    assert a["estimator_c_null_of_sims"] == "2/2"
    assert a["markets_usable_price"] == 1       # dead book correctly unusable


def test_estimator_c_backfill_recomputes(tmp_path):
    conn, _ = make_conn(tmp_path)
    out = V.estimator_c_backfill(conn)
    assert out["recomputed"] == 1               # AUR-EMP mapped; G1 skipped
    assert out["stored_c_nonnull"] == 0
    row = out["rows"][0]
    assert row["p_c_recomputed"] is not None and 0 < row["p_c_recomputed"] < 1
    assert row["max_pairwise_3way"] >= row["dis_ab"]


def test_open_trades_mtm_no_price_fallback(tmp_path):
    conn, _ = make_conn(tmp_path)
    conn.execute("INSERT INTO trades VALUES (1,1,'coid','TICK-BET','yes',10,0.41,0.25,"
                 "'S','NBA','NBA','executed','','',0,0,NULL,NULL,NULL,'kalshi_demo')")
    conn.execute("INSERT INTO trades VALUES (2,NULL,'coid2','TICK-REJ','yes',10,0.55,0.25,"
                 "'S','NBA','NBA','resting','','',0,0,NULL,NULL,NULL,'kalshi_demo')")
    conn.commit()
    out = V.open_trades_mtm(conn)
    by_id = {r["trade_id"]: r for r in out["rows"]}
    assert by_id[1]["held_px_now"] == pytest.approx(0.42, abs=0.011)  # live book mid
    assert by_id[1]["mtm_pnl_usd"] == pytest.approx(10 * (0.42 - 0.41), abs=0.11)
    assert by_id[2]["held_px_now"] is None       # dead book -> None, never $0.00/$0.50
    assert by_id[2]["exit_replay_rule"] == "NO_MARKET_PRICE"


def test_resolution_coverage_and_jump_study(tmp_path):
    conn, _ = make_conn(tmp_path)
    rc = V.resolution_coverage(conn)
    assert rc["n_resolutions"] == 2
    assert rc["with_usable_price"] == 1
    assert rc["by_category"]["Crypto"]["n"] == 1
    js = V.jump_study(conn)
    assert js["n_moves"] == 1
    assert js["share_from_penny_under_0.10"] == 1.0
    assert js["resolved_subset"]["n_moves_on_resolved_tickers"] == 1
    assert js["resolved_subset"]["match_rate"] == 1.0  # up-jump, resolved YES


def test_stored_bets_without_trades(tmp_path):
    conn, _ = make_conn(tmp_path)
    out = V.stored_bets_without_trades(conn)
    assert out["n_bets_without_trade"] == 1
    assert out["rows"][0]["id"] == 1 and out["rows"][0]["gates_passed"] == 10


def test_simulation_sweep_unordered_pairs(tmp_path):
    conn, _ = make_conn(tmp_path)
    sw = V.simulation_sweep(conn, n_sims=200, seeds=(1,))
    assert sw["n_pairs"] == 3                     # C(3,2), not 6 ordered
    assert sw["n_runs"] == 3 * 3 * 1
    scen = {r["scenario"] for r in sw["rows"]}
    assert scen == {"healthy", "home_star_out", "away_star_out"}


def test_build_payload_end_to_end_smoke(tmp_path, monkeypatch):
    conn, path = make_conn(tmp_path)
    conn.close()
    monkeypatch.setattr(V, "mc_convergence", lambda c: {"rows": []})
    monkeypatch.setattr(V, "parlay_rho_probe", lambda c, n_sims=8000: {"note": "stub"})
    p = V.build_payload(path, n_sims=200, do_probes=False, sim_seeds=(1,))
    assert p["audit"]["table_counts"]["signals"] == 2
    assert p["stored_bets_without_trades"]["n_bets_without_trade"] == 1
    md = V.render_trade_analysis(p)
    assert "TRADE ANALYSIS" in md
    assert "Stored-BET-without-trade" in md
    assert "{js[" not in md                        # f-string bug regression
    lb = V.render_leaderboard(p)
    assert "Guardrails-compliant" in lb
    html = V.render_dashboard_html(p)
    assert "max-exec dashboard" in html

"""Tests for savehumanity/sim_coverage__shc90b98dd.py (session sh_c90b98dd).

Every test builds an isolated tmp DB via the canonical schema; nothing here
touches data/savehumanity.db.
"""
import sqlite3
import time

import pytest

from savehumanity.db import connect
from savehumanity.config import Config
from savehumanity.market_slate import SLATE_SOURCE
from savehumanity.sim_coverage__shc90b98dd import (
    coverage_audit,
    market_linkage,
    slate_opportunity_scan,
    ledger_integrity,
    suggestions_census,
)


def _insert_game(conn, game_id, league="NBA", status="scheduled", source=SLATE_SOURCE,
                away="Team A", home="Team B", date=None):
    conn.execute(
        "INSERT INTO games(game_id,league,date,tip_time,away_team,home_team,status,source,"
        "verified,retrieved_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
        (game_id, league, date or time.strftime("%Y-%m-%d", time.gmtime(time.time() + 3 * 86400)),
         None, away, home, status, source, 0, time.time()))
    conn.commit()


def _insert_team_stats(conn, team, league="NBA", source="site.api.espn.com (Tier B fallback)",
                       games_played=30, wins=22, losses=8, pf=118.0, pa=110.0):
    conn.execute(
        "INSERT INTO team_stats(league,team,season,games_played,wins,losses,points_for,"
        "points_against,opp_points_for,opp_points_against,pace,off_rating,def_rating,net_rating,"
        "source,retrieved_at,payload_sha256) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (league, team, "2026-27", games_played, wins, losses, pf, pa, pa, pf, 100.0, 118.0,
         110.0, 8.0, source, time.time(), "deadbeef" * 8))
    conn.commit()


def _insert_moneyline_leg(conn, game_id, ticker, side_team, ask, bid, event_ticker,
                         close_time=None, market_kind="moneyline"):
    close_time = close_time or time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time() + 3 * 86400))
    conn.execute(
        "INSERT INTO markets(ticker,event_ticker,series_ticker,title,category,league,"
        "yes_bid,yes_ask,yes_mid,last_price,open_interest,volume,close_time,game_id,"
        "market_kind,side_team,line,source,retrieved_at) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (ticker, event_ticker, "KXNBAGAME", f"{side_team} wins", "NBA", "NBA",
         bid, ask, (bid + ask) / 2.0, (bid + ask) / 2.0, 1000, 500, close_time, game_id,
         market_kind, side_team, None, "kalshi_demo", time.time()))
    conn.commit()


@pytest.fixture
def tmp_db(tmp_path):
    con = connect(tmp_path / "t.db")
    yield con
    con.close()


def test_coverage_audit_empty(tmp_db):
    res = coverage_audit(tmp_db)
    assert res["total_sim_rows"] == 0
    assert res["unique_games_with_sims"] == 0
    assert res["duplicated_rows"] == 0
    assert res["identical_within_game"] is True  # vacuous


def test_coverage_audit_detects_duplication(tmp_db):
    _insert_game(tmp_db, "SEED-TEST-1", source="seed")
    for i in range(3):
        tmp_db.execute(
            "INSERT INTO simulations(game_id,ts,estimator_b_home_win,disagreement,"
            "blended_home_win,market_home_win,final_home_win,n_sims,inj_swing,notes) "
            "VALUES(?,?,?,?,?,?,?,?,?,?)",
            ("SEED-TEST-1", time.time(), 0.5128105877927474, 0.108186493982243, 0.5669038347838689,
             0.58, 0.5669038347838689, 20000, 0.0, "{}"))
    tmp_db.commit()
    res = coverage_audit(tmp_db)
    assert res["total_sim_rows"] == 3
    assert res["unique_games_with_sims"] == 1
    assert res["duplicated_rows"] == 2
    assert res["max_duplication_factor"] == 3
    assert res["identical_within_game"] is True
    assert res["distinct_values_per_game"]["SEED-TEST-1"] == 1


def test_coverage_audit_detects_value_drift(tmp_db):
    _insert_game(tmp_db, "SEED-TEST-2", source="seed")
    tmp_db.execute(
        "INSERT INTO simulations(game_id,ts,estimator_b_home_win,disagreement,"
        "blended_home_win) VALUES(?,?,?,?,?)",
        ("SEED-TEST-2", time.time(), 0.5, 0.1, 0.5))
    tmp_db.execute(
        "INSERT INTO simulations(game_id,ts,estimator_b_home_win,disagreement,"
        "blended_home_win) VALUES(?,?,?,?,?)",
        ("SEED-TEST-2", time.time() + 1, 0.6, 0.1, 0.5))
    tmp_db.commit()
    res = coverage_audit(tmp_db)
    assert res["identical_within_game"] is False


def test_market_linkage_counts(tmp_db):
    _insert_game(tmp_db, "MK-KXNBAGAME-TEST-01", date="2999-12-29", source=SLATE_SOURCE)
    _insert_game(tmp_db, "SEED-TEST-A", source="seed")
    _insert_moneyline_leg(tmp_db, "MK-KXNBAGAME-TEST-01", "T-LEG-1", "Team A", 0.30, 0.29,
                         "KXNBAGAME-TEST-01")
    _insert_moneyline_leg(tmp_db, "MK-KXNBAGAME-TEST-01", "T-LEG-2", "Team B", 0.70, 0.69,
                         "KXNBAGAME-TEST-01")
    res = market_linkage(tmp_db)
    assert res["total_markets"] == 2
    assert res["linked_markets"] == 2
    assert res["games_with_markets"] == 1
    assert [g["game_id"] for g in res["slate_games"]] == ["MK-KXNBAGAME-TEST-01"]
    assert res["seed_games"][0]["n_markets"] == 0


def test_slate_scan_scores_legs(tmp_db):
    cfg = Config(slate_allow_past_event_dates=True)
    _insert_game(tmp_db, "MK-TEST-01", date="2999-12-29", source=SLATE_SOURCE)
    _insert_team_stats(tmp_db, "Team A")
    _insert_team_stats(tmp_db, "Team B", wins=18, losses=12, pf=112.0, pa=112.0)
    _insert_moneyline_leg(tmp_db, "MK-TEST-01", "T-LEG-A", "Team A", 0.30, 0.29, "KXNBAGAME-TEST-01")
    _insert_moneyline_leg(tmp_db, "MK-TEST-01", "T-LEG-B", "Team B", 0.70, 0.69, "KXNBAGAME-TEST-01")
    res = slate_opportunity_scan(tmp_db, cfg, n_sims=2_000, seed=42)
    scored = {r["ticker"] for r in res["legs"]}
    assert scored == {"T-LEG-A", "T-LEG-B"}
    for leg in res["legs"]:
        assert 0.0 < leg["p_final"] < 1.0
        assert leg["n_sims"] == 2_000
        assert isinstance(leg["units"], float)
        assert isinstance(leg["ev_per_contract"], float)


def test_slate_scan_skips_invalid_ask(tmp_db):
    cfg = Config(slate_allow_past_event_dates=True)
    _insert_game(tmp_db, "MK-TEST-02", date="2999-12-29", source=SLATE_SOURCE)
    _insert_team_stats(tmp_db, "Team A")
    _insert_team_stats(tmp_db, "Team B")
    _insert_moneyline_leg(tmp_db, "MK-TEST-02", "BAD-LEG", "Team A", 5.0, 0.40, "KXNBAGAME-TEST-02")
    _insert_moneyline_leg(tmp_db, "MK-TEST-02", "BAD-LEG-2", "Team B", 0.4, 0.39, "KXNBAGAME-TEST-02")
    res = slate_opportunity_scan(tmp_db, cfg, n_sims=500, seed=42)
    # team B is the scored leg here (its ask is valid); team A must be skipped
    assert any(s["ticker"] == "BAD-LEG" for s in res["skipped"])


def test_slate_scan_skips_past_dates(tmp_db):
    cfg = Config(slate_allow_past_event_dates=False)
    _insert_game(tmp_db, "MK-TEST-PAST", date="2000-01-01", source=SLATE_SOURCE)
    _insert_team_stats(tmp_db, "Team A")
    _insert_team_stats(tmp_db, "Team B")
    _insert_moneyline_leg(tmp_db, "MK-TEST-PAST", "PAST-LEG-A", "Team A", 0.30, 0.29, "KXNBAGAME-TEST-PAST")
    _insert_moneyline_leg(tmp_db, "MK-TEST-PAST", "PAST-LEG-B", "Team B", 0.70, 0.69, "KXNBAGAME-TEST-PAST")
    res = slate_opportunity_scan(tmp_db, cfg, n_sims=500, seed=42)
    assert res["n_legs_scored"] == 0
    assert any("past" in str(s.get("reason")).lower() for s in res["skipped"])


def test_ledger_integrity_empty_and_appended(tmp_db):
    res = ledger_integrity(tmp_db)
    assert res["chain_ok"] is True
    assert res["entries"] == 0
    from savehumanity.ledger import append_entry
    append_entry(tmp_db, "test_kind", {"x": 1})
    res2 = ledger_integrity(tmp_db)
    assert res2["chain_ok"] is True
    assert res2["entries"] == 1
    assert res2["kinds"] == {"test_kind": 1}


def test_suggestions_census(tmp_db):
    res = suggestions_census(tmp_db)
    assert res["total"] == 0 and res["identical_single_theme"] is False
    for _ in range(3):
        tmp_db.execute(
            "INSERT INTO suggestions(ts,title,rationale,status) VALUES(?,?,?,?)",
            (time.time(), "same title", "r", "proposed"))
    tmp_db.commit()
    res = suggestions_census(tmp_db)
    assert res["total"] == 3
    assert res["distinct_titles"] == 1
    assert res["identical_single_theme"] is True
    assert res["by_status"] == {"proposed": 3}

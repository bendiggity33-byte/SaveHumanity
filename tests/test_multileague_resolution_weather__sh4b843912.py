"""Session sh_4b843912: Estimator C + calibration, multi-league Tier-B ESPN
ingest + slate-final linker, exchange-resolution settlement, live weather.

Offline fixtures only (injected fetchers); no network.
"""
import pytest

from savehumanity import db as dbmod
from savehumanity.config import Config
from savehumanity.estimators import estimator_c_winpct_logit, three_way_disagreement
from savehumanity.resolution_settlement import settle_from_resolutions
from savehumanity.simulation import calibration_report
from savehumanity.sports_data import (fetch_espn_league_tierb,
                                      link_espn_finals_to_slate_games,
                                      parse_espn_scoreboard_games)
from savehumanity.weather import parse_weather_title, refresh_live_weather

CFG = Config()
HOME = {"games_played": 50, "wins": 35, "losses": 15, "points_for": 5750, "points_against": 5400}
AWAY = {"games_played": 50, "wins": 20, "losses": 30, "points_for": 5400, "points_against": 5650}


# ---------------------------------------------------------------- estimator C
def test_estimator_c_pinned_hca_and_monotonic():
    assert estimator_c_winpct_logit(HOME, HOME, "NBA", 0.59)["home_win_prob"] == pytest.approx(0.59)
    strong = estimator_c_winpct_logit(HOME, AWAY, "NBA", 0.59)["home_win_prob"]
    weak = estimator_c_winpct_logit(AWAY, HOME, "NBA", 0.59)["home_win_prob"]
    assert strong > 0.59 > weak and 0.001 <= weak <= 0.999

def test_three_way_disagreement():
    d = three_way_disagreement(0.60, 0.55, 0.90)
    assert d["ab"] == 0.05 and d["max_pairwise"] == 0.35
    assert three_way_disagreement(0.6, 0.55, None)["max_pairwise"] == 0.05

def test_calibration_report_scores_and_empty():
    r = calibration_report([(0.9, 1), (0.8, 1), (0.2, 0), (0.1, 0)])
    assert r["n"] == 4 and r["brier"] == pytest.approx(0.025, abs=1e-4)
    assert calibration_report([])["n"] == 0 and calibration_report([])["brier"] is None
    perfect = calibration_report([(1.0, 1)] * 5 + [(0.0, 0)] * 5)
    assert perfect["brier"] == 0.0 and perfect["ece"] == 0.0

def test_db_migration_adds_estimator_c_column(tmp_path):
    path = tmp_path / "old.db"
    import sqlite3
    c = sqlite3.connect(path)
    c.execute("CREATE TABLE simulations (id INTEGER PRIMARY KEY AUTOINCREMENT, game_id TEXT, ts REAL, "
              "estimator_a_home_win REAL, estimator_b_home_win REAL, disagreement REAL, "
              "blended_home_win REAL, market_home_win REAL, final_home_win REAL, n_sims INTEGER, "
              "inj_swing REAL, notes TEXT)")
    c.commit(); c.close()
    conn = dbmod.connect(path)  # _migrate must add the column
    cols = {r[1] for r in conn.execute("PRAGMA table_info(simulations)")}
    assert "estimator_c_home_win" in cols
    conn.close()


# ---------------------------------------------------------------- ESPN Tier-B
def _standings_payload():
    def entry(name, ab, w, l, pf, pa):
        return {"team": {"displayName": name, "abbrev": ab, "id": "1"},
                "stats": [{"name": "wins", "value": w}, {"name": "losses", "value": l},
                          {"name": "avgPointsFor", "value": pf},
                          {"name": "avgPointsAgainst", "value": pa}]}
    return {"children": [{"standings": {"entries": [
        entry("Kansas City Chiefs", "KC", 12, 5, 26.1, 19.4),
        entry("Buffalo Bills", "BUF", 11, 6, 25.2, 21.0)]}}]}

def _scoreboard_payload():
    return {"events": [{
        "id": "401", "date": "2026-12-27T18:00Z",
        "status": {"type": {"state": "post"}},
        "competitions": [{"competitors": [
            {"homeAway": "home", "team": {"displayName": "Kansas City Chiefs"}, "score": "27"},
            {"homeAway": "away", "team": {"displayName": "Buffalo Bills"}, "score": "24"}]}]},
        {"id": "402", "date": "2026-12-28T01:00Z",
         "status": {"type": {"state": "pre"}},
         "competitions": [{"competitors": [
             {"homeAway": "home", "team": {"displayName": "Denver Broncos"}, "score": None},
             {"homeAway": "away", "team": {"displayName": "Miami Dolphins"}, "score": None}]}]},
        {"id": "403", "date": "2026-12-28T02:00Z",
         "status": {"type": {"state": "in"}},
         "competitions": [{"competitors": [
             {"homeAway": "home", "team": {"displayName": "X"}, "score": "7"},
             {"homeAway": "away", "team": {"displayName": "Y"}, "score": "3"}]}]}]}

def test_scoreboard_parser_skips_in_progress():
    rows = parse_espn_scoreboard_games(_scoreboard_payload(), "NFL", "NFL", "2026-12-27")
    assert len(rows) == 2
    fin = [r for r in rows if r["status"] == "final"][0]
    assert fin["home_score"] == 27 and fin["away_score"] == 24 and fin["date"] == "2026-12-27"

def test_fetch_espn_league_stores_tierb_rows_verified0(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    out = fetch_espn_league_tierb(
        conn, "NFL", season_year=2026, dates_iso=["2026-12-27"],
        standings_fetcher=lambda s, y: (_standings_payload(), {"source_url": "https://x"}),
        scoreboard_fetcher=lambda s, d: (_scoreboard_payload(), {"source_url": "https://y"}))
    assert out["team_rows"] == 2 and out["games_stored"] == 2 and out["finals"] == 1
    ts = conn.execute("SELECT source, points_for FROM team_stats WHERE league='NFL' AND team='Kansas City Chiefs'").fetchone()
    assert "Tier B" in ts[0] and ts[1] == pytest.approx(26.1 * 17)
    g = conn.execute("SELECT verified, status FROM games WHERE game_id='ESPN-NFL-401'").fetchone()
    assert g[0] == 0 and g[1] == "final"  # Tier-B never verifies
    conn.close()

def test_link_espn_finals_to_slate_games_orientation(tmp_path):
    conn = dbmod.connect(tmp_path / "t2.db")
    conn.execute("INSERT INTO games(game_id,league,date,away_team,home_team,status,source,verified) "
                 "VALUES('MK-E1','NBA','2026-12-27','Buffalo Bills','Kansas City Chiefs','scheduled','kalshi_demo_event_ticker',0)")
    conn.execute("INSERT INTO games(game_id,league,date,away_team,home_team,status,away_score,home_score,source,verified) "
                 "VALUES('ESPN-NFL-401','NFL','2026-12-27','Buffalo Bills','Kansas City Chiefs','final',24,27,'espn_scoreboard_tierb',0)")
    conn.execute("INSERT INTO games(game_id,league,date,away_team,home_team,status,source,verified) "
                 "VALUES('MK-E2','NBA','2026-12-27','Miami Dolphins','Denver Broncos','scheduled','kalshi_demo_event_ticker',0)")
    conn.commit()
    assert link_espn_finals_to_slate_games(conn) == 1
    row = conn.execute("SELECT status, home_score, away_score, verified FROM games WHERE game_id='MK-E1'").fetchone()
    assert row[0] == "final" and row[1] == 27 and row[2] == 24 and row[3] == 0  # verified stays 0
    assert conn.execute("SELECT status FROM games WHERE game_id='MK-E2'").fetchone()[0] == "scheduled"
    assert link_espn_finals_to_slate_games(conn) == 0  # idempotent
    conn.close()


# ---------------------------------------------------------------- resolutions
def _open_trade(conn, tid, ticker, side, contracts=10, price=0.40, oid="oid-1", status="executed"):
    # Session 454d39a0: default is 'executed' (a CONFIRMED fill). Settlement
    # never acts on a 'resting' row; see test_resting_order_is_not_settled_by_resolution.
    conn.execute("INSERT INTO trades(id,ticker,side,contracts,price_usd,units,strategy_id,status,placed_at,kalshi_order_id,source) "
                 "VALUES(?,?,?,?,?,0.25,'SH-STRAT-005-market-slate-neutral-fullgame-v1',?,1798000000,?,'kalshi_demo')",
                 (tid, ticker, side, contracts, price, status, oid))

def test_resolution_settlement_dry_run_then_apply(tmp_path):
    conn = dbmod.connect(tmp_path / "t3.db")
    _open_trade(conn, 1, "KXNBAGAME-A-AAA", "yes", 10, 0.40)
    _open_trade(conn, 2, "KXNBAGAME-B-BBB", "no", 10, 0.60, oid="oid-2")
    _open_trade(conn, 3, "KXNBAGAME-C-CCC", "yes", 10, 0.50, oid="oid-3")
    conn.execute("UPDATE trades SET status='placed_local', placed_at=NULL, kalshi_order_id=NULL WHERE id=3")  # unsent signature
    for tk, res in (("KXNBAGAME-A-AAA", "yes"), ("KXNBAGAME-B-BBB", "no"), ("KXNBAGAME-C-CCC", "yes")):
        conn.execute("INSERT INTO market_resolutions(ticker,result,source,retrieved_at) VALUES(?,?,?,?)",
                     (tk, res, "kalshi_demo", 1798000000))
    conn.commit()
    plan = settle_from_resolutions(conn, dry_run=True, now_ts=1799000000.0)
    assert plan["dry_run"] and len([p for p in plan["planned"] if p["action"] == "SETTLE"]) == 2
    assert conn.execute("SELECT status FROM trades WHERE id=1").fetchone()[0] == "executed"  # no writes
    applied = settle_from_resolutions(conn, dry_run=False, now_ts=1799000000.0)
    assert len(applied["settled"]) == 2
    t1 = conn.execute("SELECT status, outcome, pnl_usd FROM trades WHERE id=1").fetchone()
    assert t1[0] == "settled" and t1[1] == "win" and t1[2] == pytest.approx(6.0)     # (1-.4)*10
    t2 = conn.execute("SELECT outcome, pnl_usd FROM trades WHERE id=2").fetchone()
    assert t2[0] == "win" and t2[1] == pytest.approx(4.0)                            # NO side, result no -> win
    assert conn.execute("SELECT status FROM trades WHERE id=3").fetchone()[0] == "placed_local"  # unsent blocked
    src = conn.execute("SELECT verified_source FROM settlements WHERE trade_id=1").fetchone()[0]
    assert src == "kalshi_demo_resolution"
    assert settle_from_resolutions(conn, dry_run=False, now_ts=1799000001.0)["settled"] == []  # idempotent
    conn.close()


# ---------------------------------------------------------------- weather
def test_parse_weather_titles_observed_shapes():
    p = parse_weather_title("Will the maximum temperature in Tokyo on Dec 26, 2026 be 12° or above?")
    assert p["city"] == "Tokyo" and p["kind"] == "high" and p["threshold"] == 12.0
    b = parse_weather_title("Will the minimum temperature in Seoul on Dec 26, 2026 be between -5° and -3.1°, inclusive?")
    assert b["kind"] == "low" and b["direction"] == "between" and b["threshold_hi"] == -3.1
    h = parse_weather_title("Will the temp in Chicago Metro Area be above 38.99° on Dec 27, 2026 at 9pm EST?")
    assert h["kind"] == "hourly" and h["city"] == "Chicago Metro Area"
    assert parse_weather_title("Rain in Philadelphia in Dec 2026?")["kind"] == "precip"
    assert parse_weather_title("KXNBAGAME regular title") is None

def test_refresh_live_weather_with_injected_fetcher(tmp_path):
    conn = dbmod.connect(tmp_path / "t4.db")
    conn.execute("INSERT INTO markets(ticker,series_ticker,title,category,close_time,source,retrieved_at) "
                 "VALUES('KXHIGHCRJTT-26DEC26-T11.9','KXHIGHCRJTT','Will the maximum temperature in Tokyo on Dec 26, 2026 be 12° or above?','Weather','2099-01-01T00:00:00Z','kalshi_demo',1)")
    conn.execute("INSERT INTO markets(ticker,series_ticker,title,category,close_time,source,retrieved_at) "
                 "VALUES('KXRAIN-1','KXRAIN','Rain in Philadelphia in Dec 2026?','Weather','2099-01-01T00:00:00Z','kalshi_demo',1)")
    conn.commit()
    calls = []
    def fake(lat, lon, kind, unit):
        calls.append((lat, lon, kind, unit))
        return {"value": 13.5, "provider": "Open-Meteo", "source_url": "https://x", "sha256": "abc", "tier": "B"}
    s = refresh_live_weather(conn, forecast_fetcher=fake, now_ts=1798000000.0)
    assert s["events_created"] == 2 and s["revisions_recorded"] == 1
    assert calls == [(35.68, 139.69, "high", "C")]
    rev = conn.execute("SELECT forecast_value, source FROM weather_revisions WHERE ticker='KXHIGHCRJTT-26DEC26-T11.9'").fetchone()
    assert rev[0] == 13.5 and rev[1] == "Open-Meteo"
    conn.close()


def test_resting_order_is_not_settled_by_resolution(tmp_path):
    """Session 454d39a0 regression: exchange resolution must not settle an
    order with zero confirmed fills (it held no contracts to pay out)."""
    conn = dbmod.connect(tmp_path / "t5.db")
    _open_trade(conn, 1, "KXNBAGAME-R-RRR", "yes", 10, 0.40, oid="oid-r", status="resting")
    conn.execute("INSERT INTO market_resolutions(ticker,result,source,retrieved_at) VALUES(?,?,?,?)",
                 ("KXNBAGAME-R-RRR", "yes", "kalshi_demo", 1798000000))
    conn.commit()
    plan = settle_from_resolutions(conn, dry_run=True, now_ts=1799000000.0)
    assert [p["action"] for p in plan["planned"]] == ["SKIP_UNFILLED"]
    applied = settle_from_resolutions(conn, dry_run=False, now_ts=1799000000.0)
    assert applied["settled"] == []
    row = conn.execute("SELECT status, pnl_usd FROM trades WHERE id=1").fetchone()
    assert row[0] == "resting" and row[1] is None
    conn.close()

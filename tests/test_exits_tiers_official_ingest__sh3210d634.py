"""v2 integration tests (session arena/3210d634):
standardized 1-unit confidence tiers, pre-registered exit discipline,
parsed official NBA ingest (stats.nba.com x3 pages + scoreboard/linescore),
totals/prop settlement, injury-report blob storage, market->game linking.
All NBA payloads here are faithful resultSets FIXTURES (offline tests);
live payloads are fetched in GitHub Actions.
"""
import json
import time

import pytest

from savehumanity import db as dbmod
from savehumanity.config import Config
from savehumanity.exits import apply_exit, evaluate_exit, evaluate_open_exits
from savehumanity.kalshi_client import KalshiClient, MockKalshiTransport
from savehumanity.settlement import settle_ready_trades, verify_final_consistency
from savehumanity.sports_data import (fetch_official_nba, link_markets_to_games,
                                      merge_linescore, parse_player_stats_payload,
                                      parse_scoreboard, parse_team_stats_payloads,
                                      store_injury_report, upsert_games)
from savehumanity.staking import confidence_tier_units, contracts_for_units
from savehumanity.validation import evaluate_gates

CFG = Config()


# ---------------------------------------------------------------- tiers
def test_tier_high_full_unit():
    r = confidence_tier_units(p_final=0.70, price_usd=0.50, disagreement=0.02, cfg=CFG)
    assert r["tier"] == "High" and r["units"] == 1.0

def test_tier_medium_half_unit():
    # EV = .58-.50-.07*.25 = .0625 ; disagreement .06 -> Medium
    r = confidence_tier_units(p_final=0.58, price_usd=0.50, disagreement=0.06, cfg=CFG)
    assert r["tier"] == "Medium" and r["units"] == 0.5

def test_tier_low_quarter_unit():
    r = confidence_tier_units(p_final=0.54, price_usd=0.50, disagreement=0.20, cfg=CFG)
    assert r["tier"] == "Low" and r["units"] == 0.25

def test_tier_none_on_negative_ev():
    r = confidence_tier_units(p_final=0.45, price_usd=0.50, disagreement=0.0, cfg=CFG)
    assert r["tier"] == "None" and r["units"] == 0.0

def test_kelly_never_sizes_above_one_unit():
    r = confidence_tier_units(p_final=0.90, price_usd=0.50, disagreement=0.01, cfg=CFG)
    assert r["units"] == 1.0 and r["kelly"] > 0.35 and "never sizes" in r["kelly_flag"]

def test_contracts_for_fractional_units():
    assert contracts_for_units(0.5, 10.0, 0.50) == 10
    assert contracts_for_units(0.25, 10.0, 0.51) == 4
    assert contracts_for_units(1.0, 10.0, 0.50) == 20

def test_risk_limits_accept_fractional_units():
    gates = evaluate_gates(cfg=CFG, freshness_hours={"schedule": 1},
                           provenance_ok=True, ev_usd=0.10, disagreement=0.05,
                           luck_z_abs=0.5, n_sims=20000, mc_stderr=0.003,
                           injury_swing=0.03, relied_player_out_unpriced=False,
                           spread_usd=0.04, open_interest=500,
                           exposure_after_fraction=0.05, units_planned=0.25,
                           units_used_today=0.0, duplicate_open_order=False)
    by = {g["gate_name"]: g["passed"] for g in gates}
    assert by["RISK_LIMITS"] is True


# ---------------------------------------------------------------- exits (pure)
def test_exit_hard_stop():
    d = evaluate_exit(entry_price=0.60, current_price=0.29, model_prob_now=0.55, cfg=CFG)
    assert d["action"] == "EXIT" and d["rule"] == "HARD_STOP"

def test_exit_stop_loss_ten_cents():
    d = evaluate_exit(entry_price=0.60, current_price=0.49, model_prob_now=0.55, cfg=CFG)
    assert d["action"] == "EXIT" and d["rule"] == "STOP_LOSS"

def test_exit_thesis_invalidated():
    d = evaluate_exit(entry_price=0.60, current_price=0.59, model_prob_now=0.50, cfg=CFG)
    assert d["action"] == "EXIT" and d["rule"] == "THESIS_INVALIDATED"

def test_exit_take_profit():
    d = evaluate_exit(entry_price=0.40, current_price=0.72, model_prob_now=0.80, cfg=CFG)
    assert d["action"] == "EXIT" and d["rule"] == "TAKE_PROFIT"

def test_exit_hold_and_no_price():
    d = evaluate_exit(entry_price=0.55, current_price=0.54, model_prob_now=0.62, cfg=CFG)
    assert d["action"] == "HOLD"
    d2 = evaluate_exit(entry_price=0.55, current_price=None, model_prob_now=0.62, cfg=CFG)
    assert d2["action"] == "HOLD" and d2["rule"] == "NO_MARKET_PRICE"


# ---------------------------------------------------------------- exits (applied)
def _open_trade(conn, tmp_path, *, ticker="KXTEST-1", entry=0.60, contracts=20,
                side="yes", status="resting", game_id="G1", final_verified=False,
                market_price=0.60, kind="moneyline", line=None, side_team=None):
    conn.execute(
        "INSERT INTO games(game_id,league,date,away_team,home_team,status,away_score,home_score,source,verified) "
        "VALUES(?,?,?,?,?,?,?,?,?,?)",
        (game_id, "NBA", "2026-12-26", "Away", "Home",
         "final" if final_verified else "scheduled",
         100 if final_verified else None, 110 if final_verified else None,
         "stats.nba.com", 1 if final_verified else 0))
    conn.execute(
        "INSERT INTO markets(ticker,title,category,league,yes_bid,yes_ask,yes_mid,last_price,"
        "open_interest,close_time,game_id,market_kind,side_team,line,source,retrieved_at) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (ticker, "t", "NBA", "NBA", market_price - 0.02, market_price + 0.02, market_price,
         market_price, 500, "2026-12-29T00:00:00Z", game_id, kind, side_team, line,
         "kalshi_demo", time.time()))
    cur = conn.execute(
        "INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,strategy_id,"
        "status,entry_reason,placed_at,source) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
        (f"coid-{ticker}", ticker, side, contracts, entry, 1.0, "SH-STRAT-001-fullgame-dual-estimator-v2",
         status, "test entry", time.time(), "kalshi_demo"))
    conn.execute("UPDATE trades SET kalshi_order_id='KOID-FIXTURE' WHERE id=?", (cur.lastrowid,))  # sent order (#109)
    conn.commit()
    return cur.lastrowid


def test_apply_exit_closes_once_and_realizes_pnl(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    tid = _open_trade(conn, tmp_path, entry=0.60, contracts=20)
    # Paper closes are only legal for simulated rows (2026-12-30 accounting fix):
    # an exchange-backed trade in seed mode is refused, see the blocked test below.
    conn.execute("UPDATE trades SET source='mock_kalshi_demo' WHERE id=?", (tid,))
    conn.commit()
    trade = conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()
    dec = evaluate_exit(entry_price=0.60, current_price=0.49, model_prob_now=0.55, cfg=CFG)
    applied = apply_exit(conn, trade, dec, current_held_price=0.49, mode="seed")
    from savehumanity.kalshi_fees__sh22b68fa5 import taker_fee_usd
    expected = round(-2.20 - float(taker_fee_usd(0.60, 20)) - float(taker_fee_usd(0.49, 20)), 2)
    assert applied["action"] == "EXIT" and applied["realized_pnl_usd"] == pytest.approx(expected)
    row = conn.execute("SELECT status, pnl_usd, exit_reason FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "closed" and "STOP_LOSS" in row["exit_reason"]
    # idempotent: second apply is a no-op
    assert apply_exit(conn, trade, dec, current_held_price=0.49, mode="seed") is None
    conn.close()

def test_apply_exit_live_sell_via_mock_and_failure_keeps_open(tmp_path):
    # v3 (session sh20e0bddf): a SELL requires a FILLED position. The fixture
    # default status="resting" (accepted-but-unfilled) is now correctly
    # deferred without a sell attempt (see test_slate_v2_exits_reports), so
    # this live-sell test uses status="executed" — the position actually held.
    conn = dbmod.connect(tmp_path / "x.db")
    tid = _open_trade(conn, tmp_path, entry=0.40, contracts=10, status="executed")
    trade = conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()
    dec = evaluate_exit(entry_price=0.40, current_price=0.72, model_prob_now=0.80, cfg=CFG)
    client = KalshiClient(transport=MockKalshiTransport())
    applied = apply_exit(conn, trade, dec, current_held_price=0.72, client=client, mode="live")
    # Accounting (2026-12-30): the mock sell answers 'resting' (unfilled), so the
    # trade is exit_submitted and NO realized P&L is booked from the quote.
    assert applied["action"] == "EXIT_SUBMITTED"
    row = conn.execute("SELECT lifecycle_state, pnl_usd, exit_order_id FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["lifecycle_state"] == "exit_submitted" and row["pnl_usd"] is None and row["exit_order_id"]
    sells = [json.loads(b.decode()) for (_m, _u, _h, b) in client.transport.calls if b]
    # CreateOrder V2 (session sh98297a21): legacy action/side body removed by
    # Kalshi June 2026 — sell YES is book side "ask" at a dollar-string price.
    assert sells and sells[0]["side"] == "ask" and sells[0]["price"] == "0.7200"
    conn.close()

    conn = dbmod.connect(tmp_path / "y.db")
    tid = _open_trade(conn, tmp_path, ticker="KXFAIL-1", entry=0.60, contracts=10, status="executed")
    trade = conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()
    dec = evaluate_exit(entry_price=0.60, current_price=0.49, model_prob_now=0.55, cfg=CFG)
    bad = KalshiClient(transport=lambda *a: (500, {"error": "boom"}))
    res = apply_exit(conn, trade, dec, current_held_price=0.49, client=bad, mode="live")
    assert res["action"] == "EXIT_FAILED"
    assert conn.execute("SELECT status FROM trades WHERE id=?", (tid,)).fetchone()[0] == "executed"
    conn.close()

def test_evaluate_open_exits_skips_final_verified(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    tid = _open_trade(conn, tmp_path, ticker="KXF-1", entry=0.60, market_price=0.40,
                      final_verified=True, game_id="GF")
    out = evaluate_open_exits(conn, CFG, mode="seed")
    assert out == []
    assert conn.execute("SELECT status FROM trades WHERE id=?", (tid,)).fetchone()[0] == "resting"
    conn.close()


# ---------------------------------------------------------------- official parsers
def _rs(headers, rows):
    return {"resultSets": [{"headers": headers, "rowSet": rows}]}

TRAD = _rs(["TEAM_ID", "TEAM_NAME", "GP", "W", "L", "PTS"],
           [[1610612738, "Boston Celtics", 30, 22, 8, 3600],
            [1610612747, "Los Angeles Lakers", 30, 18, 12, 3450]])
OPP = _rs(["TEAM_ID", "TEAM_NAME", "GP", "PTS", "OPP_PTS"],
          [[1610612738, "Boston Celtics", 30, 3600, 3300],
           [1610612747, "Los Angeles Lakers", 30, 3450, 3420]])
ADV = _rs(["TEAM_ID", "TEAM_NAME", "GP", "PACE", "OFF_RATING", "DEF_RATING", "NET_RATING"],
          [[1610612738, "Boston Celtics", 30, 99.1, 118.2, 110.0, 8.2],
           [1610612747, "Los Angeles Lakers", 30, 100.4, 115.0, 114.0, 1.0]])
PLAYERS = _rs(["PLAYER_ID", "PLAYER_NAME", "TEAM_ID", "TEAM_ABBREVIATION", "GP", "MIN", "PTS"],
              [[1628369, "Jayson Tatum", 1610612738, "BOS", 28, 36.5, 27.1],
               [99999, "Mystery Man", 424242, "XXX", 20, 24.0, 10.0]])

def test_parse_three_official_pages_merges_by_team_id():
    rows, id_name = parse_team_stats_payloads(TRAD, OPP, ADV, "2026-27")
    assert len(rows) == 2
    bos = next(r for r in rows if r["team"] == "Boston Celtics")
    assert bos["points_for"] == 3600 and bos["points_against"] == 3300  # OPP_PTS
    assert bos["pace"] == 99.1 and bos["net_rating"] == 8.2
    assert id_name["1610612738"] == "Boston Celtics"

def test_parse_players_minutes_share_and_team_fallback():
    _, id_name = parse_team_stats_payloads(TRAD, OPP, ADV, "2026-27")
    rows = parse_player_stats_payload(PLAYERS, id_name)
    tatum = next(r for r in rows if r["name"] == "Jayson Tatum")
    assert tatum["team"] == "Boston Celtics"
    assert tatum["minutes_share"] == pytest.approx(36.5 / 240.0)
    assert tatum["season_sd"] is None  # unavailable from aggregates; simulator falls back
    mystery = next(r for r in rows if r["name"] == "Mystery Man")
    assert mystery["team"] == "XXX"  # abbreviation fallback, never guessed full name

def _scoreboard_payload(home_qs, away_qs, home_final, away_final, status=3):
    headers = ["GAME_ID", "HOME_TEAM_ID", "VISITOR_TEAM_ID", "HOME_SCORE", "VISITOR_SCORE", "GAME_STATUS_ID"]
    row = ["0042600001", 1610612738, 1610612747, home_final, away_final, status]
    lh = ["GAME_ID", "TEAM_ID", "PTS_QTR1", "PTS_QTR2", "PTS_QTR3", "PTS_QTR4"]
    lrows = [["0042600001", 1610612738, *home_qs], ["0042600001", 1610612747, *away_qs]]
    return {"resultSets": [{"headers": headers, "rowSet": [row]},
                            {"headers": lh, "rowSet": lrows}]}

def test_scoreboard_linescore_consistency_gate():
    _, id_name = parse_team_stats_payloads(TRAD, OPP, ADV, "2026-27")
    payload = _scoreboard_payload([30, 28, 31, 24], [27, 29, 26, 28], 113, 110)
    games = merge_linescore(parse_scoreboard(payload, "2026-12-25"), payload, id_name)
    g = games[0]
    assert g["home_team"] == "Boston Celtics" and g["consistent"] and g["verified_candidate"]
    bad = _scoreboard_payload([30, 28, 31, 24], [27, 29, 26, 28], 999, 110)
    g2 = merge_linescore(parse_scoreboard(bad, "2026-12-25"), bad, id_name)[0]
    assert g2["consistent"] is False and g2["verified_candidate"] is False

def test_fetch_official_nba_offline_fetcher(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    score = _scoreboard_payload([30, 28, 31, 24], [27, 29, 26, 28], 113, 110)
    by_url = {
        "https://stats.nba.com/stats/leaguedashteamstats?MeasureType=Base&PerMode=Totals&Season=2026-27&LeagueID=00": TRAD,
        "https://stats.nba.com/stats/leaguedashteamstats?MeasureType=Opponent&PerMode=Totals&Season=2026-27&LeagueID=00": OPP,
        "https://stats.nba.com/stats/leaguedashteamstats?MeasureType=Advanced&PerMode=Totals&Season=2026-27&LeagueID=00": ADV,
    }
    def fetcher(url):
        if "leaguedashplayerstats" in url:
            return json.dumps(PLAYERS).encode()
        if "scoreboardV2" in url:
            return json.dumps(score).encode()
        return json.dumps(by_url[url]).encode()
    res = fetch_official_nba(conn, fetcher=fetcher, game_dates=["2026-12-25"])
    assert res["ok"] and res["team_rows"] == 2 and res["player_rows"] == 2
    assert res["verified_finals"] == 1
    gv = conn.execute("SELECT verified, status, q4_home FROM games WHERE game_id='NBA-0042600001'").fetchone()
    assert gv["verified"] == 1 and gv["status"] == "final" and gv["q4_home"] == 24
    kinds = {r[0] for r in conn.execute("SELECT kind FROM ingestions")}
    assert {"nba_stats_traditional", "nba_stats_opponent", "nba_stats_advanced",
            "nba_player_stats", "nba_scoreboard"} <= kinds
    conn.close()


# ---------------------------------------------------------------- settlement
def test_totals_settlement_over_loses_below_line(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    _open_trade(conn, tmp_path, status="executed", ticker="KXTOT-1", entry=0.50, contracts=10,
                kind="total", line=219.5, side_team="over", final_verified=True, game_id="GT")
    out = settle_ready_trades(conn)
    assert len(out) == 1 and out[0]["outcome"] == "loss"  # 110+100=210 < 219.5: over loses
    # 2026-12-30: settled P&L is net of the published taker entry fee.
    from savehumanity.kalshi_fees__sh22b68fa5 import taker_fee_usd
    assert out[0]["pnl_usd"] == pytest.approx(round(-5.0 - float(taker_fee_usd(0.50, 10)), 2))
    conn.close()

def test_totals_over_actually_wins_and_push_waits(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    _open_trade(conn, tmp_path, status="executed", ticker="KXTOT-2", entry=0.50, contracts=10,
                kind="total", line=209.5, side_team="over", final_verified=True, game_id="GT2")
    out = settle_ready_trades(conn)
    assert out and out[0]["outcome"] == "win"  # 210 > 209.5
    conn.close()

    conn = dbmod.connect(tmp_path / "z.db")
    _open_trade(conn, tmp_path, status="executed", ticker="KXTOT-3", entry=0.50, contracts=10,
                kind="total", line=210.0, side_team="over", final_verified=True, game_id="GT3")
    assert settle_ready_trades(conn) == []  # push: stays open, never guessed
    conn.close()

def test_prop_settlement_requires_verified_boxscore(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    _open_trade(conn, tmp_path, status="executed", ticker="KXPROP-1", entry=0.51, contracts=10,
                kind="player_prop", line=24.5, side_team="NBA-1628369",
                final_verified=True, game_id="GP1")
    # unverified box score must NOT settle
    conn.execute("INSERT INTO player_game_stats VALUES(?,?,?,?,?,?,?)",
                 ("GP1", "NBA-1628369", "Boston Celtics", 30.0, "stats.nba.com", 0, time.time()))
    conn.commit()
    assert settle_ready_trades(conn) == []
    conn.execute("UPDATE player_game_stats SET verified=1 WHERE game_id='GP1'")
    conn.commit()
    out = settle_ready_trades(conn)
    assert out and out[0]["outcome"] == "win"  # 30 > 24.5 over
    conn.close()

def test_verify_final_consistency():
    good = {"home_score": 113, "away_score": 110,
            "q1_home": 30, "q2_home": 28, "q3_home": 31, "q4_home": 24,
            "q1_away": 27, "q2_away": 29, "q3_away": 26, "q4_away": 28}
    assert verify_final_consistency(good) is True
    bad = dict(good, q4_home=99)
    assert verify_final_consistency(bad) is False
    missing = dict(good, q3_away=None)
    assert verify_final_consistency(missing) is False


# ---------------------------------------------------------------- blobs + linking
def test_injury_report_blob_content_addressed(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    blob = b"%PDF-1.4 fake injury report bytes"
    r1 = store_injury_report(blob, "https://official.nba.com/nba-injury-report/",
                             conn, base_dir=tmp_path / "inj")
    assert (tmp_path / "inj" / f"{r1['sha256']}.pdf").read_bytes() == blob
    r2 = store_injury_report(blob, "https://official.nba.com/nba-injury-report/",
                             conn, base_dir=tmp_path / "inj")
    assert r2["sha256"] == r1["sha256"]  # same content, same address
    n = conn.execute("SELECT COUNT(*) FROM ingestions WHERE kind='injury_report_pdf'").fetchone()[0]
    assert n == 2  # every retrieval recorded even when bytes are identical
    conn.close()

def test_link_markets_requires_both_teams(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    conn.execute("INSERT INTO games(game_id,league,date,away_team,home_team,status) "
                 "VALUES('G9','NBA','2026-12-26','Los Angeles Lakers','Boston Celtics','scheduled')")
    conn.execute("INSERT INTO markets(ticker,title,category,source,retrieved_at) "
                 "VALUES('KX1','Boston Celtics vs Los Angeles Lakers','NBA','kalshi_demo',1)")
    conn.execute("INSERT INTO markets(ticker,title,category,source,retrieved_at) "
                 "VALUES('KX2','Boston Celtics win','NBA','kalshi_demo',1)")
    conn.commit()
    assert link_markets_to_games(conn) == 1
    assert conn.execute("SELECT game_id FROM markets WHERE ticker='KX1'").fetchone()[0] == "G9"
    assert conn.execute("SELECT game_id FROM markets WHERE ticker='KX2'").fetchone()[0] is None
    conn.close()


def test_auth_check_without_secrets_fails_closed(tmp_path, monkeypatch):
    """Regression: _auth_check summary must carry errors[] even when client
    creation fails (KeyError crash found in live smoke test 2026-12-25)."""
    monkeypatch.delenv("KALSHI_KEY_ID", raising=False)
    monkeypatch.delenv("KALSHI_PRIVATE_KEY", raising=False)
    from savehumanity.pipeline import run_pipeline
    result = run_pipeline(mode="auth-check", db_path=tmp_path / "a.db", cfg=Config())
    assert result["authenticated"] is False
    assert result["errors"] and "KALSHI_KEY_ID" in result["errors"][0]


# ---------------------------------------------------------------- pipeline integration
def test_seed_pipeline_v2_tiers_and_exits_key(tmp_path):
    from savehumanity.pipeline import run_pipeline
    cfg = Config(); cfg.n_simulations = 800
    dbp = tmp_path / "pipe.db"
    result = run_pipeline(mode="seed", db_path=dbp, cfg=cfg, artifact_root=tmp_path / "artifacts")
    assert result["errors"] == []
    assert "exits" in result
    conn = dbmod.connect(dbp)
    units = [r[0] for r in conn.execute("SELECT units FROM signals")]
    assert units and all(u is None or float(u) in (0.0, 0.25, 0.5, 1.0) for u in units)
    # the governing sizing rule must actually be the tier ladder in emitted
    # reasons (guards against silent fallback to the legacy integer ladder)
    reasons = [r[0] for r in conn.execute(
        "SELECT decision_reason FROM signals ORDER BY id DESC LIMIT 8")]
    assert reasons and all("tier=" in (r or "") for r in reasons)
    strats = {r[0] for r in conn.execute("SELECT DISTINCT strategy_id FROM signals")}
    assert strats and all(s.endswith("-v2") for s in strats)
    # v2 pre-registrations frozen; v1 IDs absent from new frozen set
    prereg = {r[0] for r in conn.execute("SELECT strategy_id FROM preregistrations")}
    assert any(s.endswith("-v2") for s in prereg)
    conn.close()

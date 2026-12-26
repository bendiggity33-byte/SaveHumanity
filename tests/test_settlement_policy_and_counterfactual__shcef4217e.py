"""Settlement-policy 002 + exit-ladder counterfactual tests (session cef4217e).

Two capabilities are locked here:

1. ``kalshi_settlement.settle_from_exchange_resolutions`` — closes out open demo
   positions from the exchange's OWN resolution of the exact ticker, but only
   where no verified official final exists, and only after the policy is
   pre-registered (frozen hash on file). Before this, every market-slate
   position stayed ``resting`` forever (9 positions, 0 settlements), so the
   whole learning loop had no realized outcomes.

2. ``counterfactual.exit_vs_hold`` — scores each exit-closed position against
   holding it to resolution, so the exit ladder is measured instead of assumed.
   Unresolved positions are reported as pending, never back-filled.
"""
import time

from savehumanity.config import Config
from savehumanity.counterfactual import counterfactual_for_trade, exit_vs_hold
from savehumanity.db import connect
from savehumanity.kalshi_settlement import (POLICY, POLICY_ID, policy_frozen,
                                            policy_payload_hash,
                                            settle_from_exchange_resolutions)
from savehumanity.ledger import freeze_preregistration, verify_chain


def _market(conn, ticker, game_id=None, kind="moneyline", side_team="HOM"):
    conn.execute(
        "INSERT OR REPLACE INTO markets(ticker,event_ticker,series_ticker,title,category,league,"
        "yes_bid,yes_ask,yes_mid,source,retrieved_at,game_id,market_kind,side_team) "
        "VALUES(?,?,?,'t','NBA','NBA',0.4,0.44,0.42,'kalshi_demo',?,?,?,?)",
        (ticker, "EV", "KXNBAGAME", time.time(), game_id, kind, side_team))
    conn.commit()


def _trade(conn, ticker, *, side="yes", price=0.40, contracts=10, status="resting"):
    conn.execute(
        "INSERT INTO trades(ticker,side,contracts,price_usd,units,strategy_id,category,league,"
        "status,entry_reason,placed_at) VALUES(?,?,?,?,0.25,'SH-STRAT-TEST','NBA','NBA',?,'x',?)",
        (ticker, side, contracts, price, status, time.time()))
    conn.commit()
    return conn.execute("SELECT * FROM trades WHERE ticker=? ORDER BY id DESC LIMIT 1",
                        (ticker,)).fetchone()


def _game(conn, game_id, *, status="scheduled", verified=0, home=110, away=100):
    conn.execute(
        "INSERT OR REPLACE INTO games(game_id,league,date,away_team,home_team,status,"
        "away_score,home_score,source,verified,retrieved_at) VALUES(?,'NBA','2026-12-25',"
        "'AWY','HOM',?,?,?,'stats.nba.com',?,?)",
        (game_id, status, away, home, verified, time.time()))
    conn.commit()


def _resolution(conn, ticker, result, retrieved_at=None):
    conn.execute(
        "INSERT OR REPLACE INTO market_resolutions(ticker,series_ticker,category,title,result,"
        "close_time,settlement_ts,source,retrieved_at) VALUES(?,'KXNBAGAME','NBA','t',?,"
        "'2026-12-26T00:00:00Z','2026-12-26T02:00:00Z','kalshi_demo',?)",
        (ticker, result, retrieved_at if retrieved_at is not None else time.time()))
    conn.commit()


def test_policy_hash_matches_freeze_path(tmp_path):
    conn = connect(tmp_path / "t.db")
    ok, why = policy_frozen(conn)
    assert not ok and "not pre-registered" in why
    frozen = freeze_preregistration(conn, POLICY_ID, POLICY)
    assert frozen["sha256"] == policy_payload_hash()
    ok, why = policy_frozen(conn)
    assert ok and "verified" in why


def test_unfrozen_policy_refuses_to_settle(tmp_path):
    conn = connect(tmp_path / "t.db")
    _market(conn, "T1", game_id=None)
    _trade(conn, "T1")
    _resolution(conn, "T1", "yes")
    assert settle_from_exchange_resolutions(conn) == []
    row = conn.execute("SELECT status FROM trades WHERE ticker='T1'").fetchone()
    assert row["status"] == "resting", "no settlement without a frozen policy"
    lim = conn.execute("SELECT * FROM limitations_log WHERE area='settlement'").fetchone()
    assert lim and "policy" in lim["issue"]


def test_resolution_settles_win_and_loss_with_provenance(tmp_path):
    conn = connect(tmp_path / "t.db")
    freeze_preregistration(conn, POLICY_ID, POLICY)
    _market(conn, "WIN", game_id=None)
    _market(conn, "LOSE", game_id=None)
    _trade(conn, "WIN", price=0.40, contracts=10)
    _trade(conn, "LOSE", price=0.40, contracts=10)
    _resolution(conn, "WIN", "yes")
    _resolution(conn, "LOSE", "no")
    applied = settle_from_exchange_resolutions(conn, now_ts=1_800_000_000.0)
    assert {a["ticker"] for a in applied} == {"WIN", "LOSE"}
    rows = {r["ticker"]: r for r in conn.execute("SELECT * FROM trades")}
    assert rows["WIN"]["status"] == "settled" and rows["WIN"]["outcome"] == "win"
    assert rows["WIN"]["pnl_usd"] == 6.0            # (1-0.40)*10
    assert rows["LOSE"]["outcome"] == "loss" and rows["LOSE"]["pnl_usd"] == -4.0
    assert POLICY_ID in rows["WIN"]["exit_reason"]
    src = conn.execute("SELECT verified_source FROM settlements WHERE trade_id=?",
                       (rows["WIN"]["id"],)).fetchone()["verified_source"]
    assert src.startswith("kalshi_demo_resolution:WIN@")
    assert verify_chain(conn)["ok"], "settlement must extend the hash chain"
    # idempotent: a settled position is never double-booked
    assert settle_from_exchange_resolutions(conn) == []


def test_no_resolution_leaves_position_open(tmp_path):
    conn = connect(tmp_path / "t.db")
    freeze_preregistration(conn, POLICY_ID, POLICY)
    _market(conn, "OPEN1", game_id=None)
    _trade(conn, "OPEN1")
    assert settle_from_exchange_resolutions(conn) == []
    assert conn.execute("SELECT status FROM trades WHERE ticker='OPEN1'").fetchone()["status"] == "resting"


def test_official_final_always_wins_over_resolution(tmp_path):
    conn = connect(tmp_path / "t.db")
    freeze_preregistration(conn, POLICY_ID, POLICY)
    _game(conn, "G-VERIFIED", status="final", verified=1, home=110, away=100)
    _market(conn, "FIN", game_id="G-VERIFIED")
    _trade(conn, "FIN")
    _resolution(conn, "FIN", "no")   # exchange says NO, official final says home won
    assert settle_from_exchange_resolutions(conn) == [], \
        "verified official final must be handled by the finals settler, not the closeout"
    assert conn.execute("SELECT status FROM trades WHERE ticker='FIN'").fetchone()["status"] == "resting"


def test_no_side_flips_the_exchange_result(tmp_path):
    conn = connect(tmp_path / "t.db")
    freeze_preregistration(conn, POLICY_ID, POLICY)
    _market(conn, "NOPE", game_id=None)
    _trade(conn, "NOPE", side="no", price=0.60, contracts=5)
    _resolution(conn, "NOPE", "no")   # NO purchased, NO resolved -> wins
    applied = settle_from_exchange_resolutions(conn)
    assert applied and applied[0]["outcome"] == "win"
    assert applied[0]["pnl_usd"] == 2.0   # (1-0.60)*5


def test_counterfactual_measures_both_sources_and_pending(tmp_path):
    conn = connect(tmp_path / "t.db")
    # a) exit-closed trade whose game has a verified final -> hold counterfactual from the final
    _game(conn, "G1", status="final", verified=1, home=112, away=100)
    _market(conn, "CF1", game_id="G1")
    t1 = _trade(conn, "CF1", price=0.40, contracts=10, status="closed")
    conn.execute("UPDATE trades SET pnl_usd=2.0, outcome='win', "
                 "exit_reason='TAKE_PROFIT: test (entry=$0.40 now=$0.60)' WHERE id=?", (t1["id"],))
    # b) exit-closed trade with only an exchange resolution
    _market(conn, "CF2", game_id=None)
    t2 = _trade(conn, "CF2", price=0.40, contracts=10, status="closed")
    conn.execute("UPDATE trades SET pnl_usd=-1.0, outcome='loss', "
                 "exit_reason='HARD_STOP: test' WHERE id=?", (t2["id"],))
    _resolution(conn, "CF2", "no")
    # c) exit-closed trade linked to a game that is NOT final/verified -> pending
    _game(conn, "G3", status="scheduled", verified=0)
    _market(conn, "CF3", game_id="G3")
    t3 = _trade(conn, "CF3", price=0.30, contracts=4, status="closed")
    conn.execute("UPDATE trades SET pnl_usd=-0.2, outcome='loss', "
                 "exit_reason='STOP_LOSS: test' WHERE id=?", (t3["id"],))
    # d) no linked game and no resolution -> unresolvable (never guessed)
    _market(conn, "CF4", game_id=None)
    t4 = _trade(conn, "CF4", price=0.30, contracts=4, status="closed")
    conn.execute("UPDATE trades SET pnl_usd=-0.4, outcome='loss', "
                 "exit_reason='STOP_LOSS: test' WHERE id=?", (t4["id"],))
    conn.commit()

    res = exit_vs_hold(conn, log_ledger=True)
    assert res["summary"]["resolved"] == 1
    assert res["summary"]["measured_from_exchange_resolution"] == 1
    assert res["summary"]["pending_verified_final"] == 1
    assert res["summary"]["unresolvable"] == 1
    # CF1: held to final = win = (1-0.40)*10 = 6.0 ; exit realized 2.0 -> exit worse
    cf1 = next(p for p in res["per_trade"] if p["ticker"] == "CF1")
    assert cf1["hold_pnl_usd"] == 6.0 and cf1["delta_usd"] == -4.0
    assert cf1["verdict"] == "hold beat exit"
    # CF2: exchange resolved NO -> loss -> hold -4.0 ; realized -1.0 -> exit better
    cf2 = next(p for p in res["per_trade"] if p["ticker"] == "CF2")
    assert cf2["status"] == "RESOLVED_EXCHANGE_RESOLUTION"
    assert cf2["hold_pnl_usd"] == -4.0 and cf2["delta_usd"] == 3.0
    assert res["by_rule"]["TAKE_PROFIT"]["from_verified_final"] == 1
    assert res["by_rule"]["HARD_STOP"]["from_exchange_resolution"] == 1
    assert "STOP_LOSS" not in res["by_rule"], "unmeasured rules never get a verdict"
    assert all(b["verdict"].startswith("provisional") for b in res["by_rule"].values())
    kinds = [r["kind"] for r in conn.execute("SELECT kind FROM ledger")]
    assert "counterfactual_exit_vs_hold" in kinds


def test_pending_counterfactual_is_never_backfilled(tmp_path):
    conn = connect(tmp_path / "t.db")
    _market(conn, "NONE", game_id=None)
    t = _trade(conn, "NONE", status="closed")
    conn.execute("UPDATE trades SET pnl_usd=-0.5, outcome='loss' WHERE id=?", (t["id"],))
    conn.commit()
    row = conn.execute("SELECT * FROM trades WHERE id=?", (t["id"],)).fetchone()
    res = counterfactual_for_trade(conn, row)
    assert res["status"] == "UNRESOLVABLE"
    assert "hold_pnl_usd" not in res
    # a linked but unfinished game is PENDING, not UNRESOLVABLE
    _game(conn, "GX", status="scheduled", verified=0)
    conn.execute("UPDATE markets SET game_id='GX' WHERE ticker='NONE'")
    conn.commit()
    row = conn.execute("SELECT * FROM trades WHERE id=?", (t["id"],)).fetchone()
    assert counterfactual_for_trade(conn, row)["status"] == "PENDING_VERIFIED_FINAL"

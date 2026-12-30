"""Open-position status tracking (session sh685652bf, 2026-12-25).

A Kalshi DEMO order answered ``accepted`` was invisible to the rest of the
system: the exit engine, the settler, the exposure sum and the report counters
each enumerated only ``('open','resting','filled')`` (+ ``placed_local`` in the
exiter). Consequence: a live position was never exited on a stop, never settled
from a verified final, and its cost was excluded from ``_open_exposure`` — so
the CONCENTRATION and RISK_LIMITS gates under-counted real exposure while the
position was open. Reproduced by replaying a gated market-slate trade (the
slate records the raw exchange status) through settlement.

No network, no credentials.
"""
import time

import pytest

from savehumanity import db as dbmod
from savehumanity.config import Config
from savehumanity.db import CLOSED_TRADE_STATUSES, OPEN_TRADE_STATUSES, open_status_sql
from savehumanity.exits import evaluate_open_exits
from savehumanity.pipeline import _open_exposure
from savehumanity.reports import _trade_stats
from savehumanity.settlement import settle_ready_trades

LIVE_STATUSES = ["pending", "accepted", "open", "resting", "matched", "executed",
                 "filled", "placed", "placed_local"]


def _setup(conn, status, *, gstatus="final", verified=1, hs=110, as_=100, yes_ask=0.55):
    conn.execute("INSERT INTO games(game_id,league,date,away_team,home_team,status,away_score,"
                 "home_score,source,verified) VALUES('G1','NBA',?,?,?, ?,?,?, 'official.nba.com',?)",
                 ("2026-12-25", "A", "H", gstatus, as_, hs, verified))
    conn.execute("INSERT INTO markets(ticker,event_ticker,series_ticker,title,league,yes_bid,yes_ask,"
                 "yes_mid,last_price,open_interest,close_time,game_id,market_kind,side_team,source,"
                 "retrieved_at) VALUES('T1','E1','S1','H wins','NBA',?,?,?, ?,1000,?, 'G1',"
                 "'moneyline','H','kalshi_demo',?)",
                 (yes_ask - 0.02, yes_ask, yes_ask, yes_ask, "2026-12-26T00:00:00Z", time.time()))
    conn.execute("INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,market_prob,"
                 "price_usd,ev_per_contract,units,decision,decision_reason,created_at) "
                 "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                 (time.time(), "G1", "T1", "SH-TEST", "yes", 0.7, 0.55, 0.60, 0.05, 1,
                  "BET", "fixture", time.time()))
    cur = conn.execute(
        "INSERT INTO trades(signal_id,client_order_id,ticker,side,contracts,price_usd,units,"
        "strategy_id,category,league,status,entry_reason,placed_at,source,kalshi_order_id) "
        "VALUES(1,'coid-1','T1','yes',10,0.60,1,'SH-TEST','NBA','NBA',?,?,?,'kalshi_demo','KOID-FIXTURE')",
        (status, "fixture", time.time() - 7200))
    conn.commit()
    return cur.lastrowid


@pytest.fixture
def conn(tmp_path):
    c = dbmod.connect(tmp_path / "statuses.db")
    yield c
    c.close()


def test_status_lists_are_disjoint_and_complete():
    assert set(OPEN_TRADE_STATUSES).isdisjoint(CLOSED_TRADE_STATUSES)
    for s in LIVE_STATUSES:
        assert s in OPEN_TRADE_STATUSES, f"{s} is a live Kalshi order state"
    for s in ("settled", "closed", "cancelled", "rejected", "expired"):
        assert s in CLOSED_TRADE_STATUSES and s not in OPEN_TRADE_STATUSES
    assert open_status_sql("t.status").startswith("t.status IN (")
    assert open_status_sql().count("?") == len(OPEN_TRADE_STATUSES)


# Accounting rule (directive P1, 2026-12-30): every live status counts as open
# EXPOSURE, but only a CONFIRMED fill (executed/filled) may settle. An accepted,
# resting, pending or placed order has no confirmed contracts yet.
CONFIRMED_STATUSES = ("executed", "filled")


@pytest.mark.parametrize("status", LIVE_STATUSES)
def test_live_statuses_count_as_exposure_and_only_confirmed_fills_settle(conn, status):
    if status == "placed_local":
        pytest.skip("placed_local = never sent to Kalshi; covered by test_unsent_position_never_settles (issue #109)")
    tid = _setup(conn, status)
    assert _open_exposure(conn, Config()) == pytest.approx(10 * 0.60 / 1000.0), \
        "an unclosed position must count toward exposure before it settles"
    settled = settle_ready_trades(conn)
    if status not in CONFIRMED_STATUSES:
        assert settled == [], f"status {status} has no confirmed fill yet; must not settle"
        row = conn.execute("SELECT status,outcome,pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
        assert row["status"] == status and row["pnl_usd"] is None
        assert _open_exposure(conn, Config()) == pytest.approx(10 * 0.60 / 1000.0)
        return
    assert [s["trade_id"] for s in settled] == [tid], f"status {status} was skipped by settlement"
    row = conn.execute("SELECT status,outcome,pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "settled" and row["outcome"] == "win"
    from savehumanity.kalshi_fees__sh22b68fa5 import taker_fee_usd
    assert row["pnl_usd"] == pytest.approx(round(10 * (1.0 - 0.60) - float(taker_fee_usd(0.60, 10)), 2))
    # settled => no longer exposure, and settlement is idempotent
    assert _open_exposure(conn, Config()) == pytest.approx(0.0)
    assert settle_ready_trades(conn) == []


@pytest.mark.parametrize("status", ["settled", "closed", "cancelled", "rejected", "expired"])
def test_terminal_statuses_are_never_resurrected(conn, status):
    tid = _setup(conn, status)
    conn.execute("UPDATE trades SET outcome='win', pnl_usd=4.0, settled_at=? WHERE id=?",
                 (time.time(), tid))
    assert settle_ready_trades(conn) == []
    assert _open_exposure(conn, Config()) == pytest.approx(0.0)
    assert evaluate_open_exits(conn, Config(), client=None, mode="live") == []


def test_exit_engine_never_closes_an_unconfirmed_position(conn):
    """Accounting (2026-12-30): an accepted-but-unfilled order has nothing to sell.
    The hard-stop rule still FIRES (it is a decision), but the trade is deferred
    with no sell and no realized P&L. Only a confirmed position may be closed,
    and an exchange-backed position cannot be closed without a live client."""
    tid = _setup(conn, "accepted", gstatus="scheduled", verified=0, yes_ask=0.25)
    out = evaluate_open_exits(conn, Config(), client=None, mode="live")
    reasons = [o for o in out if o.get("trade_id") == tid]
    assert reasons and reasons[0]["action"] == "EXIT_DEFERRED_UNFILLED", out
    row = conn.execute("SELECT status,pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "accepted" and row["pnl_usd"] is None
    # Confirmed (executed) but no client: refused, never paper-closed.
    conn.execute("UPDATE trades SET status='executed' WHERE id=?", (tid,))
    conn.commit()
    out2 = evaluate_open_exits(conn, Config(), client=None, mode="live")
    assert [o["action"] for o in out2 if o.get("trade_id") == tid] == ["EXIT_BLOCKED"]
    assert conn.execute("SELECT status FROM trades WHERE id=?", (tid,)).fetchone()[0] == "executed"


def test_reports_count_every_live_status(conn):
    _setup(conn, "accepted")
    stats = _trade_stats(conn)
    assert stats["open"] == 1, "dashboard/report must show the position as open"
    settle_ready_trades(conn)  # unconfirmed: must NOT settle
    stats = _trade_stats(conn)
    assert stats["open"] == 1 and stats["settled"] == 0
    assert stats.get("pnl", 0.0) == pytest.approx(0.0)

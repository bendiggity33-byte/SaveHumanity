"""Open-position status tracking (session sh685652bf, 2026-12-25), revised
for Priority-1 fill accounting (session arena/3cc2740c, 2026-12-30).

History: a Kalshi DEMO order answered ``accepted`` was invisible to the
system — the exit engine, settler, exposure sum and report counters each
enumerated only ``('open','resting','filled')``. That session fixed
VISIBILITY (every live status is open/exposure/report-counted). The
2026-12-30 audit then found the opposite failure: accepted/resting orders
were SETTLED and EXITED at full quantity as if filled — realized PnL was
booked from orders the exchange may never have filled.

Current contract (order_lifecycle is the single source of truth):
  * every live/executed status is OPEN and counts toward exposure/reports;
  * only CONFIRMED fills settle/exit: executed/filled statuses infer a full
    fill for legacy rows (basis recorded), an explicit partial fill settles
    its partial quantity, and a zero-fill accepted/resting/pending order
    books NO PnL — settlement is blocked and audit-logged;
  * 'canceled' and 'cancelled' are the same terminal state.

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

FILLED_STATUSES = ["executed", "filled"]
UNFILLED_STATUSES = ["pending", "accepted", "open", "resting", "matched",
                     "placed", "placed_local"]
LIVE_STATUSES = FILLED_STATUSES + UNFILLED_STATUSES


def _setup(conn, status, *, gstatus="final", verified=1, hs=110, as_=100, yes_ask=0.55,
           filled_contracts=None):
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
        "strategy_id,category,league,status,entry_reason,placed_at,source,kalshi_order_id,"
        "filled_contracts) "
        "VALUES(1,'coid-1','T1','yes',10,0.60,1,'SH-TEST','NBA','NBA',?,?,?,'kalshi_demo','KOID-FIXTURE',?)",
        (status, "fixture", time.time() - 7200, filled_contracts))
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
    for s in ("settled", "closed", "cancelled", "canceled", "rejected", "expired"):
        assert s in CLOSED_TRADE_STATUSES and s not in OPEN_TRADE_STATUSES
    assert open_status_sql("t.status").startswith("t.status IN (")
    assert open_status_sql().count("?") == len(OPEN_TRADE_STATUSES)


@pytest.mark.parametrize("status", FILLED_STATUSES)
def test_filled_statuses_settle_and_count(conn, status):
    tid = _setup(conn, status)
    assert _open_exposure(conn, Config()) == pytest.approx(10 * 0.60 / 1000.0), \
        "a filled position must count toward exposure before it settles"
    settled = settle_ready_trades(conn)
    assert [s["trade_id"] for s in settled] == [tid], f"status {status} was skipped by settlement"
    row = conn.execute("SELECT status,outcome,pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "settled" and row["outcome"] == "win"
    assert row["pnl_usd"] == pytest.approx(3.83)  # NET: 10*(1-.6) - taker fee 0.168 (arena/0b42067a canonical fee-net)
    # settled => no longer exposure, and settlement is idempotent (no dupes)
    assert _open_exposure(conn, Config()) == pytest.approx(0.0)
    assert settle_ready_trades(conn) == []
    assert conn.execute("SELECT COUNT(*) FROM settlements WHERE trade_id=?", (tid,)).fetchone()[0] == 1


@pytest.mark.parametrize("status", UNFILLED_STATUSES)
def test_unfilled_statuses_never_settle(conn, status):
    """Priority 1: accepted/submitted != executed. A zero-fill order books
    NO settlement and NO PnL, stays open (status refresh can still record
    a later fill), and the block is written to the audit ledger."""
    tid = _setup(conn, status)
    assert _open_exposure(conn, Config()) == pytest.approx(10 * 0.60 / 1000.0)
    assert settle_ready_trades(conn) == [], f"status {status} settled with zero confirmed fills"
    row = conn.execute("SELECT status,outcome,pnl_usd,settled_at FROM trades WHERE id=?",
                       (tid,)).fetchone()
    assert row["status"] == status and row["outcome"] is None and row["pnl_usd"] is None
    assert row["settled_at"] is None
    assert conn.execute("SELECT COUNT(*) FROM settlements WHERE trade_id=?", (tid,)).fetchone()[0] == 0
    # audit trail: the block was ledgered (once — second call stays silent)
    n1 = conn.execute("SELECT COUNT(*) FROM ledger WHERE kind='settlement_blocked_unfilled'").fetchone()[0]
    assert settle_ready_trades(conn) == []
    n2 = conn.execute("SELECT COUNT(*) FROM ledger WHERE kind='settlement_blocked_unfilled'").fetchone()[0]
    assert n1 == 1 and n2 == 1


def test_partial_fill_settles_only_the_filled_quantity(conn):
    tid = _setup(conn, "accepted", filled_contracts=4)
    settled = settle_ready_trades(conn)
    assert len(settled) == 1
    assert settled[0]["filled_contracts"] == 4 and settled[0]["ordered_contracts"] == 10
    row = conn.execute("SELECT pnl_usd,gross_pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    # Canonical fee-net storage: pnl_usd NET (4*0.40 gross - taker fee),
    # gross preserved alongside. Quantity is the filled 4, NOT 10.
    assert row["gross_pnl_usd"] == pytest.approx(4 * (1.0 - 0.60))
    assert row["pnl_usd"] == pytest.approx(1.53)


@pytest.mark.parametrize("status", ["settled", "closed", "cancelled", "canceled", "rejected", "expired"])
def test_terminal_statuses_are_never_resurrected(conn, status):
    tid = _setup(conn, status)
    conn.execute("UPDATE trades SET outcome='win', pnl_usd=4.0, settled_at=? WHERE id=?",
                 (time.time(), tid))
    assert settle_ready_trades(conn) == []
    assert _open_exposure(conn, Config()) == pytest.approx(0.0)
    assert evaluate_open_exits(conn, Config(), client=None, mode="live") == []


def test_exit_engine_defers_unfilled_accepted_order(conn):
    """Hard stop on an 'accepted' (unfilled) order must DEFER, not sell:
    there are no held contracts. The old behavior closed the trade and
    booked PnL from a snapshot price — now an audit entry, trade stays open."""
    tid = _setup(conn, "accepted", gstatus="scheduled", verified=0, yes_ask=0.25)
    out = evaluate_open_exits(conn, Config(), client=None, mode="live")
    reasons = [o for o in out if o.get("trade_id") == tid]
    assert reasons, f"accepted order invisible to the exiter: {out}"
    assert reasons[0]["action"] == "EXIT_DEFERRED_UNFILLED"
    row = conn.execute("SELECT status,pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "accepted" and row["pnl_usd"] is None


def test_reports_count_every_live_status(conn):
    _setup(conn, "accepted")
    stats = _trade_stats(conn)
    assert stats["open"] == 1, "dashboard/report must show the order as open"
    # unfilled: settlement books nothing, reports stay honest
    settle_ready_trades(conn)
    stats = _trade_stats(conn)
    assert stats["open"] == 1 and stats["settled"] == 0 and stats["pnl"] == pytest.approx(0.0)
    # once the exchange confirms the fill (status refresh), it settles
    conn.execute("UPDATE trades SET status='executed', filled_contracts=10")
    conn.commit()
    settle_ready_trades(conn)
    stats = _trade_stats(conn)
    assert stats["open"] == 0 and stats["settled"] == 1
    assert stats["pnl"] == pytest.approx(3.83)  # NET of taker fee (arena/0b42067a)

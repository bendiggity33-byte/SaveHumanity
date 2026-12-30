"""Open-position status tracking (session sh685652bf, 2026-12-25).

A Kalshi DEMO order answered ``accepted`` was invisible to the rest of the
system: the exit engine, the settler, the exposure sum and the report counters
each enumerated only ``('open','resting','filled')`` (+ ``placed_local`` in the
exiter). Consequence: a live position was never exited on a stop, never settled
from a verified final, and its cost was excluded from ``_open_exposure``.

DOCUMENTED SEMANTIC UPDATE (session 454d39a0, 2026-12-30)
---------------------------------------------------------
The 2025-12-25 fix was right about *exposure* and wrong about *settlement*: it
let an ``accepted`` order with ZERO confirmed fills settle at its full requested
size and book full P&L (committed demo DB: 10 resting trades, 0 fills). The
rules are now split:

* EXPOSURE: every working or held status still counts (reserved capital is
  real). ``OPEN_TRADE_STATUSES`` is unchanged for that purpose.
* SETTLEMENT, EXITS, P&L: only CONFIRMED filled contracts
  (``order_lifecycle.confirmed_fill``). An accepted/resting order has nothing
  to settle or sell, so settlement skips it and the exit engine defers it.

Tests below that asserted the old behavior were rewritten to assert the new
one; the rewritten tests are named for the new rule.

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


UNFILLED_LIVE = [s for s in LIVE_STATUSES if s not in ("executed", "filled", "placed_local")]


@pytest.mark.parametrize("status", UNFILLED_LIVE)
def test_unfilled_live_status_counts_as_exposure_but_never_settles(conn, status):
    """Session 454d39a0: an order the exchange has not filled holds no
    contracts. It reserves exposure, but settlement must not book P&L on it."""
    tid = _setup(conn, status)
    assert _open_exposure(conn, Config()) == pytest.approx(10 * 0.60 / 1000.0), \
        "an unclosed order must count toward exposure"
    assert settle_ready_trades(conn) == [], f"unfilled status {status} was settled"
    row = conn.execute("SELECT status,outcome,pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == status and row["pnl_usd"] is None, "no P&L from an unfilled order"


@pytest.mark.parametrize("status", ["executed", "filled"])
def test_confirmed_fill_statuses_are_settled_and_counted(conn, status):
    tid = _setup(conn, status)
    assert _open_exposure(conn, Config()) == pytest.approx(10 * 0.60 / 1000.0), \
        "an unclosed position must count toward exposure before it settles"
    settled = settle_ready_trades(conn)
    assert [s["trade_id"] for s in settled] == [tid], f"status {status} was skipped by settlement"
    row = conn.execute("SELECT status,outcome,pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "settled" and row["outcome"] == "win"
    assert row["pnl_usd"] == pytest.approx(10 * (1.0 - 0.60))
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


class _FakeExchange:
    """Minimal demo-exchange double: order book by id, scripted responses."""

    def __init__(self):
        self.orders = {}
        self.placed = []

    def get_order(self, oid):
        return {"order": self.orders[oid]}

    def get_orders(self, status="resting", **_):
        return {"orders": [o for o in self.orders.values() if o["status"] == status]}

    def place_order(self, *, ticker, action, side, count, yes_price_dollars=None,
                    client_order_id=None, **_):
        oid = f"SELL-{len(self.placed) + 1}"
        self.placed.append({"order_id": oid, "action": action, "side": side,
                            "count": count, "client_order_id": client_order_id})
        self.orders[oid] = {"order_id": oid, "status": "resting", "initial_count_fp": f"{count}.00",
                            "fill_count_fp": "0.00", "remaining_count_fp": f"{count}.00"}
        return {"order": self.orders[oid]}


def test_accepted_position_is_deferred_and_never_exited(conn):
    """Session 454d39a0 (replaces the 2025-12-25 expectation that an accepted
    position is closed by the exiter). With zero confirmed fills there is
    nothing to sell: the exit is deferred and the trade stays open, unchanged."""
    tid = _setup(conn, "accepted", gstatus="scheduled", verified=0, yes_ask=0.25)
    out = evaluate_open_exits(conn, Config(), client=None, mode="live")
    actions = [o["action"] for o in out if o.get("trade_id") == tid]
    assert actions == ["EXIT_DEFERRED_UNFILLED"], f"unfilled position was not deferred: {out}"
    row = conn.execute("SELECT status,pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "accepted" and row["pnl_usd"] is None


def test_filled_position_exit_books_pnl_only_after_sell_fill_is_confirmed(conn):
    """Hard stop on a confirmed 10-contract fill. The sell is SUBMITTED first
    (exit_pending, still held, no P&L). P&L is booked only when the exchange
    confirms the sell fill and its price."""
    from savehumanity.exits import confirm_exit_fills
    tid = _setup(conn, "executed", gstatus="scheduled", verified=0, yes_ask=0.25)
    ex = _FakeExchange()
    ex.orders["KOID-FIXTURE"] = {"order_id": "KOID-FIXTURE", "status": "executed",
                                 "initial_count_fp": "10.00", "fill_count_fp": "10.00",
                                 "remaining_count_fp": "0.00", "taker_fill_cost_dollars": "6.00"}
    out = evaluate_open_exits(conn, Config(), client=ex, mode="live")
    assert [o["action"] for o in out if o.get("trade_id") == tid] == ["EXIT_SUBMITTED"]
    row = conn.execute("SELECT status,pnl_usd,exit_kalshi_order_id,exit_contracts FROM trades WHERE id=?",
                       (tid,)).fetchone()
    assert row["status"] == "exit_pending" and row["pnl_usd"] is None, "submitted sell must not book P&L"
    assert row["exit_kalshi_order_id"] == "SELL-1" and row["exit_contracts"] == 10
    assert _open_exposure(conn, Config()) > 0, "a pending exit is still held exposure"
    # Re-evaluating must NOT place a second sell (no duplicate exit orders).
    evaluate_open_exits(conn, Config(), client=ex, mode="live")
    assert len(ex.placed) == 1, "duplicate exit sell placed while one is working"
    # Sell still resting: nothing booked.
    assert confirm_exit_fills(conn, client=ex, mode="live") == []
    # Exchange confirms the sell fill at 0.23 with a fee.
    ex.orders["SELL-1"].update({"status": "executed", "fill_count_fp": "10.00",
                                "remaining_count_fp": "0.00", "taker_fill_cost_dollars": "2.30",
                                "taker_fees_dollars": "0.02"})
    done = confirm_exit_fills(conn, client=ex, mode="live")
    assert [d["action"] for d in done] == ["EXIT_FILLED"]
    row = conn.execute("SELECT status,pnl_usd,exit_reason FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "closed"
    assert row["pnl_usd"] == pytest.approx((0.23 - 0.60) * 10 - 0.02)
    assert row["exit_reason"]


def test_reports_count_every_live_status(conn):
    _setup(conn, "accepted")
    stats = _trade_stats(conn)
    assert stats["open"] == 1, "dashboard/report must show the working order as open"
    assert settle_ready_trades(conn) == []
    assert _trade_stats(conn)["settled"] == 0, "an unfilled order is never reported as settled"
    conn.execute("UPDATE trades SET status='executed' WHERE id=1")
    conn.commit()
    settle_ready_trades(conn)
    stats = _trade_stats(conn)
    assert stats["open"] == 0 and stats["settled"] == 1
    assert stats["pnl"] == pytest.approx(4.0)

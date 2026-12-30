"""Regression tests for the order lifecycle / trade accounting (Priority 1,
session arena/d141beb3).

Each test pins one invariant:
  * only CONFIRMED fills create exposure and settle / exit / earn P&L;
  * an accepted (resting, 0-fill) order is never executed and never has P&L;
  * partial fills settle only the filled quantity at the filled price;
  * an order cancelled with 0 fills books no P&L;
  * settlement and exit are idempotent (no double settle, no double sell);
  * every trade transition is recorded in the hash-chained ledger.

All tests are offline: a fake exchange client replays explicit payloads.
"""
from __future__ import annotations

import time

import pytest

from savehumanity import db as dbmod
from savehumanity.config import Config
from savehumanity.exits import apply_exit, refresh_open_order_statuses
from savehumanity.ledger import verify_chain
from savehumanity.order_lifecycle import (CANCELED, CLOSED, EXECUTED, EXIT_PENDING,
                                          PARTIAL_CANCELED, PARTIALLY_FILLED, REJECTED,
                                          RESTING, normalize_order, record_placement,
                                          settled_quantity, target_status)
from savehumanity.settlement import settle_ready_trades

CFG = Config()


# ----------------------------------------------------------------- fixtures
class FakeExchange:
    """Replays Kalshi order payloads. ``orders`` maps order_id -> payload; the
    listing for a status is every order whose current ``status`` matches."""

    def __init__(self, orders=None, sell_response=None, fail_sell=False):
        self.orders = dict(orders or {})
        self.sell_response = sell_response
        self.fail_sell = fail_sell
        self.sells: list[dict] = []

    def get_orders(self, *, status="resting", cursor=None):
        rows = [dict(o) for o in self.orders.values() if o.get("status") == status]
        return {"orders": rows, "cursor": ""}

    def place_order(self, **kw):
        self.sells.append(kw)
        if self.fail_sell:
            raise RuntimeError("boom")
        oid = f"sell-{len(self.sells)}"
        base = {"order_id": oid, "status": "resting", "initial_count": f"{kw['count']}.00",
                "fill_count": "0.00", "remaining_count": f"{kw['count']}.00"}
        base.update(self.sell_response or {})
        self.orders[oid] = base
        return {"order": base}


def _game_and_market(conn, *, final=True, home_won=True):
    hs, as_ = (110, 100) if home_won else (90, 110)
    conn.execute("INSERT INTO games(game_id,league,date,away_team,home_team,status,away_score,home_score,"
                 "source,verified) VALUES('G1','NBA','2026-12-26','Away','Home',?,?,?,'official',?)",
                 ("final" if final else "scheduled", as_ if final else None, hs if final else None,
                  1 if final else 0))
    conn.execute("INSERT INTO markets(ticker,title,category,league,yes_bid,yes_ask,yes_mid,last_price,"
                 "open_interest,close_time,game_id,market_kind,side_team,line,source,retrieved_at) "
                 "VALUES('MK1','t','NBA','NBA',0.49,0.51,0.50,0.50,500,'2026-12-27T00:00:00Z','G1',"
                 "'moneyline','Home',NULL,'kalshi_demo',?)", (time.time(),))


def _trade(conn, *, status="resting", contracts=10, price=0.50, oid="KO-1", side="yes",
           coid="coid-1", source="kalshi_demo"):
    cur = conn.execute(
        "INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,strategy_id,"
        "status,entry_reason,placed_at,kalshi_order_id,source) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
        (coid, "MK1", side, contracts, price, 1.0, "SH-TEST", status, "test", time.time(), oid, source))
    conn.commit()
    return cur.lastrowid


def _row(conn, tid):
    return conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()


def _entry_order(oid="KO-1", status="resting", fill=0, count=10, **extra):
    return {"order_id": oid, "status": status, "initial_count": f"{count}.00",
            "fill_count": f"{fill}.00", "remaining_count": f"{count - fill}.00", **extra}


@pytest.fixture
def conn(tmp_path):
    c = dbmod.connect(tmp_path / "lifecycle.db")
    yield c
    c.close()


# ----------------------------------------------------------- normalization
def test_normalize_reads_fixed_point_fill_and_cost_and_fees():
    n = normalize_order({"order_id": "x", "status": "executed", "initial_count_fp": "10.00",
                         "fill_count_fp": "10.00", "remaining_count_fp": "0.00",
                         "taker_fill_cost_dollars": "4.20", "taker_fees_dollars": "0.07"})
    assert n["filled_contracts"] == 10 and n["initial_count"] == 10
    assert n["avg_fill_price_usd"] == pytest.approx(0.42)
    assert n["fees_usd"] == pytest.approx(0.07)
    assert n["fill_basis"] == "exchange_fill_count"


def test_resting_order_with_no_fill_field_is_unfilled_not_executed():
    n = normalize_order({"order_id": "x", "status": "resting", "initial_count": 10})
    assert n["filled_contracts"] == 0 and n["fill_basis"] == "no_fill_evidence"
    assert target_status(n) == RESTING


def test_executed_status_without_quantity_is_full_fill_with_basis_label():
    n = normalize_order({"order_id": "x", "status": "executed"}, requested_count=7)
    assert n["filled_contracts"] == 7 and n["fill_basis"] == "exchange_status_executed"
    assert target_status(n) == EXECUTED


def test_remaining_count_alone_derives_fills():
    n = normalize_order({"order_id": "x", "status": "resting", "initial_count": 10,
                         "remaining_count": 6})
    assert n["filled_contracts"] == 4 and n["fill_basis"] == "exchange_remaining_count"
    assert target_status(n) == PARTIALLY_FILLED


def test_overfill_is_flagged_as_anomaly():
    n = normalize_order({"order_id": "x", "status": "executed", "initial_count": 5, "fill_count": 9})
    assert n["anomaly"] and "exceeds" in n["anomaly"]


@pytest.mark.parametrize("exch,fill,expected", [
    ("resting", 0, RESTING),
    ("resting", 3, PARTIALLY_FILLED),
    ("executed", 10, EXECUTED),
    ("canceled", 0, CANCELED),
    ("canceled", 4, PARTIAL_CANCELED),
    ("rejected", 0, REJECTED),
])
def test_status_matrix(exch, fill, expected):
    n = normalize_order({"order_id": "x", "status": exch, "initial_count": 10, "fill_count": fill})
    assert target_status(n) == expected


# ------------------------------------------------------------- settlement
def test_resting_order_with_sent_id_never_settles_or_books_pnl(conn):
    _game_and_market(conn)
    tid = _trade(conn, status="resting")
    assert settle_ready_trades(conn) == []
    row = _row(conn, tid)
    assert row["status"] == "resting" and row["pnl_usd"] is None and row["settled_at"] is None


def test_partial_fill_settles_only_filled_quantity_at_fill_price(conn):
    _game_and_market(conn)
    tid = _trade(conn, status="resting", contracts=10, price=0.50)
    exch = FakeExchange({"KO-1": _entry_order(status="resting", fill=3)})
    refresh_open_order_statuses(conn, client=exch, mode="live")
    assert _row(conn, tid)["status"] == PARTIALLY_FILLED
    assert settled_quantity(conn, _row(conn, tid))[0] == 3
    # Fills at 0.40 average (cost 1.20 for 3 contracts) with a 0.03 fee.
    exch.orders["KO-1"] = _entry_order(status="executed", fill=3, count=10,
                                       taker_fill_cost_dollars="1.20", taker_fees_dollars="0.03")
    exch.orders["KO-1"]["status"] = "canceled"  # filled 3, remainder cancelled
    refresh_open_order_statuses(conn, client=exch, mode="live")
    assert _row(conn, tid)["status"] == PARTIAL_CANCELED
    out = settle_ready_trades(conn)
    assert [o["contracts"] for o in out] == [3]
    row = _row(conn, tid)
    # won YES: (1 - 0.40) * 3 - 0.03 = 1.77
    assert row["status"] == "settled" and row["outcome"] == "win"
    assert row["pnl_usd"] == pytest.approx(1.77)


def test_order_cancelled_with_zero_fills_books_no_pnl_and_never_settles(conn):
    _game_and_market(conn)
    tid = _trade(conn, status="resting")
    exch = FakeExchange({"KO-1": _entry_order(status="canceled", fill=0)})
    changes = refresh_open_order_statuses(conn, client=exch, mode="live")
    assert [c["to"] for c in changes] == [CANCELED]
    row = _row(conn, tid)
    assert row["status"] == "canceled" and row["outcome"] == "unfilled_canceled" and row["pnl_usd"] == 0.0
    assert settle_ready_trades(conn) == []


def test_settlement_is_idempotent_and_never_double_books(conn):
    _game_and_market(conn)
    tid = _trade(conn, status="executed")
    assert len(settle_ready_trades(conn)) == 1
    pnl1 = _row(conn, tid)["pnl_usd"]
    assert settle_ready_trades(conn) == []
    assert _row(conn, tid)["pnl_usd"] == pnl1
    n_settlements = conn.execute("SELECT COUNT(*) FROM settlements WHERE trade_id=?", (tid,)).fetchone()[0]
    assert n_settlements == 1


def test_settlement_uses_exchange_fill_price_not_limit_price(conn):
    _game_and_market(conn)
    tid = _trade(conn, status="resting", contracts=10, price=0.60)  # limit 0.60
    exch = FakeExchange({"KO-1": _entry_order(status="executed", fill=10,
                                              taker_fill_cost_dollars="5.00")})  # filled at 0.50
    refresh_open_order_statuses(conn, client=exch, mode="live")
    settle_ready_trades(conn)
    assert _row(conn, tid)["pnl_usd"] == pytest.approx(5.00)  # (1 - 0.50) * 10


def test_settle_skips_trade_whose_exit_is_still_pending(conn):
    _game_and_market(conn)
    tid = _trade(conn, status="executed")
    conn.execute("UPDATE trades SET status=? WHERE id=?", (EXIT_PENDING, tid))
    conn.execute("INSERT INTO trade_fills(trade_id,filled_contracts,exchange_status,fill_basis) "
                 "VALUES(?,?,?,?)", (tid, 10, "executed", "exchange_fill_count"))
    conn.commit()
    assert settle_ready_trades(conn) == []


# ----------------------------------------------------------- state & audit
def test_sync_is_idempotent_and_writes_one_ledger_entry_per_transition(conn):
    _game_and_market(conn, final=False)
    tid = _trade(conn, status="resting")
    exch = FakeExchange({"KO-1": _entry_order(status="resting", fill=0)})
    first = refresh_open_order_statuses(conn, client=exch, mode="live")
    assert [c["to"] for c in first] == [RESTING]  # first observation is recorded (audit)
    assert refresh_open_order_statuses(conn, client=exch, mode="live") == []  # unchanged: no-op
    exch.orders["KO-1"] = _entry_order(status="resting", fill=4)
    assert len(refresh_open_order_statuses(conn, client=exch, mode="live")) == 1
    assert refresh_open_order_statuses(conn, client=exch, mode="live") == []  # re-sync: no-op
    exch.orders["KO-1"] = _entry_order(status="executed", fill=10)
    refresh_open_order_statuses(conn, client=exch, mode="live")
    kinds = [r[0] for r in conn.execute("SELECT payload FROM ledger WHERE kind='order_state' ORDER BY seq")]
    assert len(kinds) == 3  # observed resting/0, resting/4 fills, executed/10 fills
    assert _row(conn, tid)["status"] == EXECUTED
    assert verify_chain(conn)["ok"] is True


def test_terminal_trade_is_never_regressed_by_a_later_sync(conn):
    _game_and_market(conn)
    tid = _trade(conn, status="executed")
    settle_ready_trades(conn)
    exch = FakeExchange({"KO-1": _entry_order(status="resting", fill=0)})
    refresh_open_order_statuses(conn, client=exch, mode="live")
    assert _row(conn, tid)["status"] == "settled"


def test_fills_never_decrease_when_exchange_reports_fewer(conn):
    _game_and_market(conn, final=False)
    tid = _trade(conn, status="resting")
    exch = FakeExchange({"KO-1": _entry_order(status="resting", fill=6)})
    refresh_open_order_statuses(conn, client=exch, mode="live")
    exch.orders["KO-1"] = _entry_order(status="resting", fill=2)  # stale/regressed listing
    refresh_open_order_statuses(conn, client=exch, mode="live")
    assert settled_quantity(conn, _row(conn, tid))[0] == 6


def test_unlisted_order_is_flagged_not_treated_as_cancelled(conn):
    _game_and_market(conn, final=False)
    tid = _trade(conn, status="resting")
    exch = FakeExchange({})  # complete listings, order absent
    assert refresh_open_order_statuses(conn, client=exch, mode="live") == []
    assert _row(conn, tid)["status"] == "resting"
    assert conn.execute("SELECT COUNT(*) FROM limitations_log WHERE area='order_lifecycle'").fetchone()[0] == 1


def test_rejected_placement_is_recorded_with_zero_fills(conn):
    tid = _trade(conn, status="rejected")
    record_placement(conn, tid, normalize_order({"order_id": "KO-1", "status": "rejected"}, 10), requested=10)
    conn.commit()
    fill_row = conn.execute("SELECT filled_contracts FROM trade_fills WHERE trade_id=?", (tid,)).fetchone()
    assert fill_row[0] == 0


# ------------------------------------------------------------------ exits
def _held_trade(conn, *, fill=10, entry=0.40):
    _game_and_market(conn, final=False)
    tid = _trade(conn, status="executed", contracts=10, price=entry)
    conn.execute("INSERT INTO trade_fills(trade_id,exchange_order_id,initial_contracts,filled_contracts,"
                 "avg_fill_price_usd,fees_usd,exchange_status,fill_basis) VALUES(?,?,?,?,?,?,?,?)",
                 (tid, "KO-1", 10, fill, entry, 0.0, "executed", "exchange_fill_count"))
    conn.commit()
    return tid


def test_live_exit_without_confirmed_fills_is_deferred_and_never_sells(conn):
    _game_and_market(conn, final=False)
    tid = _trade(conn, status="resting")  # no trade_fills row => no confirmed fills
    exch = FakeExchange()
    applied = apply_exit(conn, _row(conn, tid), {"rule": "STOP_LOSS", "reason": "r"},
                         current_held_price=0.10, client=exch, mode="live")
    assert applied["action"] == "EXIT_DEFERRED_UNFILLED"
    assert exch.sells == []


def test_live_exit_is_pending_until_sell_fill_is_confirmed(conn):
    tid = _held_trade(conn)
    exch = FakeExchange()
    applied = apply_exit(conn, _row(conn, tid), {"rule": "STOP_LOSS", "reason": "r"},
                         current_held_price=0.30, client=exch, mode="live")
    assert applied["action"] == "EXIT_SUBMITTED"
    assert _row(conn, tid)["status"] == EXIT_PENDING
    assert exch.sells[0]["count"] == 10  # sells CONFIRMED held quantity
    # A second evaluation while the sell is working must not send another sell.
    again = apply_exit(conn, _row(conn, tid), {"rule": "STOP_LOSS", "reason": "r"},
                       current_held_price=0.30, client=exch, mode="live")
    assert again["action"] == "EXIT_PENDING" and len(exch.sells) == 1


def test_confirmed_full_exit_closes_with_realized_pnl_at_fill_price(conn):
    tid = _held_trade(conn, fill=10, entry=0.40)
    exch = FakeExchange()
    apply_exit(conn, _row(conn, tid), {"rule": "STOP_LOSS", "reason": "r"},
               current_held_price=0.30, client=exch, mode="live")
    sell_id = next(iter(exch.orders))
    exch.orders[sell_id].update({"status": "executed", "fill_count": "10.00",
                                 "remaining_count": "0.00", "taker_fill_cost_dollars": "3.20"})
    refresh_open_order_statuses(conn, client=exch, mode="live")
    row = _row(conn, tid)
    assert row["status"] == CLOSED
    # (0.32 - 0.40) * 10 = -0.80 realized at the actual sell fill
    assert row["pnl_usd"] == pytest.approx(-0.80)


def test_partial_exit_then_cancel_keeps_remaining_position_and_settles_it(conn):
    tid = _held_trade(conn, fill=10, entry=0.40)
    exch = FakeExchange()
    apply_exit(conn, _row(conn, tid), {"rule": "STOP_LOSS", "reason": "r"},
               current_held_price=0.30, client=exch, mode="live")
    sell_id = next(iter(exch.orders))
    exch.orders[sell_id].update({"status": "canceled", "fill_count": "4.00",
                                 "remaining_count": "6.00", "taker_fill_cost_dollars": "1.20"})
    refresh_open_order_statuses(conn, client=exch, mode="live")
    row = _row(conn, tid)
    assert row["status"] == EXECUTED  # 6 contracts still held
    assert settled_quantity(conn, row)[0] == 6
    assert row["pnl_usd"] == pytest.approx((0.30 - 0.40) * 4)  # -0.40 realized on the 4 sold
    conn.execute("UPDATE games SET status='final', away_score=100, home_score=110, verified=1 "
                 "WHERE game_id='G1'")
    conn.execute("UPDATE markets SET market_kind='moneyline', side_team='Home', game_id='G1' WHERE ticker='MK1'")
    conn.commit()
    settle_ready_trades(conn)
    row = _row(conn, tid)
    # total realized = -0.40 (exit) + settlement of 6 @0.40 won: (1-0.40)*6 = 3.60
    assert row["pnl_usd"] == pytest.approx(-0.40 + 3.60)


def test_exit_on_cancelled_with_zero_sell_fills_keeps_position(conn):
    tid = _held_trade(conn, fill=10, entry=0.40)
    exch = FakeExchange()
    apply_exit(conn, _row(conn, tid), {"rule": "STOP_LOSS", "reason": "r"},
               current_held_price=0.30, client=exch, mode="live")
    sell_id = next(iter(exch.orders))
    exch.orders[sell_id].update({"status": "canceled", "fill_count": "0.00", "remaining_count": "10.00"})
    refresh_open_order_statuses(conn, client=exch, mode="live")
    row = _row(conn, tid)
    assert row["status"] == EXECUTED and row["pnl_usd"] is None
    assert settled_quantity(conn, row)[0] == 10


def test_failed_sell_request_leaves_trade_open_without_state_change(conn):
    tid = _held_trade(conn)
    exch = FakeExchange(fail_sell=True)
    applied = apply_exit(conn, _row(conn, tid), {"rule": "STOP_LOSS", "reason": "r"},
                         current_held_price=0.30, client=exch, mode="live")
    assert applied["action"] == "EXIT_FAILED"
    assert _row(conn, tid)["status"] == "executed"


def test_exit_then_reconcile_keeps_hash_chain_valid(conn):
    tid = _held_trade(conn)
    exch = FakeExchange()
    apply_exit(conn, _row(conn, tid), {"rule": "STOP_LOSS", "reason": "r"},
               current_held_price=0.30, client=exch, mode="live")
    sell_id = next(iter(exch.orders))
    exch.orders[sell_id].update({"status": "executed", "fill_count": "10.00", "remaining_count": "0.00",
                                 "taker_fill_cost_dollars": "3.00"})
    refresh_open_order_statuses(conn, client=exch, mode="live")
    assert _row(conn, tid)["status"] == CLOSED
    assert verify_chain(conn)["ok"] is True
    kinds = {r[0] for r in conn.execute("SELECT kind FROM ledger")}
    assert {"exit_submitted", "exit_state"} <= kinds

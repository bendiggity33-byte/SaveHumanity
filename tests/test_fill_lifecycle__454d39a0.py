"""Fill-confirmed order lifecycle regression tests (session arena/454d39a0, 2026-12-30).

Each test pins one defect from the committed demo ledger:
* unfilled orders were settled / counted as trades at requested size;
* exit P&L was booked from a sell that was never confirmed filled;
* a REJECT-linked signal could reach the order path;
* duplicate exchange orders / settlements were not blocked by the schema.

Offline only: no network, no credentials.
"""
import sqlite3

import pytest

from savehumanity import db as dbmod
from savehumanity.order_lifecycle import (
    BASIS_CANCEL_UNREPORTED, BASIS_COLUMN, BASIS_LEGACY_EXECUTED, BASIS_SYNTHETIC_MOCK,
    BASIS_UNCONFIRMED, CANCELLED, FILLED, PARTIALLY_FILLED, ACCEPTED, REJECTED,
    apply_snapshot, assert_bet_signal, classify, confirmed_fill, fill_basis, legacy_status_for,
    order_state_of, parse_order, stamp_live_placement)


@pytest.fixture
def conn(tmp_path):
    c = dbmod.connect(tmp_path / "lc.db")
    yield c
    c.close()


def _trade(conn, *, status="resting", contracts=10, price=0.40, oid="OID-1", source="kalshi_demo",
           signal_id=None, side="yes", ticker="KXTEST-1"):
    cur = conn.execute(
        "INSERT INTO trades(signal_id,client_order_id,ticker,side,contracts,price_usd,units,strategy_id,"
        "status,entry_reason,placed_at,kalshi_order_id,source) VALUES(?,?,?,?,?,?,1,'S',?,'t',1,?,?)",
        (signal_id, f"c-{oid}", ticker, side, contracts, price, status, oid, source))
    conn.commit()
    return cur.lastrowid


def _row(conn, tid):
    return conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()


# ---------------------------------------------------------------- parsing
def test_parse_fixed_point_fill_fields_and_cost():
    p = parse_order({"order_id": "A", "status": "executed", "initial_count_fp": "10.00",
                     "fill_count_fp": "10.00", "remaining_count_fp": "0.00",
                     "taker_fill_cost_dollars": "4.00", "taker_fees_dollars": "0.07"})
    assert p["state"] == FILLED and p["fill_count"] == 10.0 and p["remaining_count"] == 0.0
    assert p["avg_fill_price_usd"] == pytest.approx(0.40) and p["fees_usd"] == pytest.approx(0.07)


def test_missing_quantities_stay_unknown_not_zero():
    p = parse_order({"order_id": "B", "status": "resting"})
    assert p["fill_count"] is None and p["remaining_count"] is None
    assert p["state"] == ACCEPTED


@pytest.mark.parametrize("status,fill,initial,expected", [
    ("resting", 0.0, 10.0, ACCEPTED),
    ("resting", 4.0, 10.0, PARTIALLY_FILLED),
    ("resting", 10.0, 10.0, FILLED),
    ("executed", 10.0, 10.0, FILLED),
    ("canceled", 0.0, 10.0, CANCELLED),
    ("rejected", 0.0, 10.0, REJECTED),
])
def test_classify_partial_and_terminal_states(status, fill, initial, expected):
    assert classify(status, fill, initial) == expected


def test_resting_order_has_no_confirmed_fill_and_partial_is_not_full(conn):
    tid = _trade(conn, status="resting")
    assert confirmed_fill(_row(conn, tid)) == 0.0
    assert fill_basis(_row(conn, tid)) == BASIS_UNCONFIRMED


def test_legacy_executed_with_order_id_is_full_fill_with_label(conn):
    tid = _trade(conn, status="executed", contracts=7)
    r = _row(conn, tid)
    assert confirmed_fill(r) == 7.0 and fill_basis(r) == BASIS_LEGACY_EXECUTED


def test_mock_source_rows_are_labelled_synthetic(conn):
    tid = _trade(conn, status="placed_local", source="mock_kalshi_demo", oid=None)
    r = _row(conn, tid)
    assert fill_basis(r) == BASIS_SYNTHETIC_MOCK and confirmed_fill(r) == 10.0


def test_legacy_status_mapping_never_closes_a_working_order():
    assert legacy_status_for(ACCEPTED, 0.0) == "resting"
    assert legacy_status_for(PARTIALLY_FILLED, 3.0) == "resting"
    assert legacy_status_for(FILLED, 10.0) == "executed"
    assert legacy_status_for(CANCELLED, 0.0) == "canceled"


# ---------------------------------------------------------------- snapshots
def test_snapshot_promotes_only_on_confirmed_fill_and_is_idempotent(conn):
    tid = _trade(conn, status="resting")
    t = _row(conn, tid)
    rec = apply_snapshot(conn, t, parse_order({"order_id": "OID-1", "status": "resting",
                                               "initial_count_fp": "10.00", "fill_count_fp": "0.00",
                                               "remaining_count_fp": "10.00"}), source="test")
    assert rec is None, "a resting order with zero fills must not change the trade"
    assert _row(conn, tid)["status"] == "resting"
    p = parse_order({"order_id": "OID-1", "status": "resting", "initial_count_fp": "10.00",
                     "fill_count_fp": "4.00", "remaining_count_fp": "6.00"})
    rec = apply_snapshot(conn, _row(conn, tid), p, source="test")
    r = _row(conn, tid)
    assert rec["to"] == "resting" and r["filled_contracts"] == 4.0 and r["order_state"] == PARTIALLY_FILLED
    assert confirmed_fill(r) == 4.0, "only the confirmed partial fill may be held"
    assert apply_snapshot(conn, _row(conn, tid), p, source="test") is None, "same snapshot must not re-apply"
    events = conn.execute("SELECT COUNT(*) FROM order_events WHERE trade_id=?", (tid,)).fetchone()[0]
    assert events == 1


def test_zero_fill_cancel_records_unfilled_with_no_pnl(conn):
    tid = _trade(conn, status="resting")
    rec = apply_snapshot(conn, _row(conn, tid), parse_order({
        "order_id": "OID-1", "status": "canceled", "initial_count_fp": "10.00",
        "fill_count_fp": "0.00", "remaining_count_fp": "10.00"}), source="test")
    assert rec["to"] == "canceled"
    r = _row(conn, tid)
    assert r["status"] == "canceled" and r["outcome"] == "unfilled_canceled"
    assert r["pnl_usd"] is None, "an order that never executed has no realized P&L"


def test_cancel_without_fill_field_keeps_stored_fill(conn):
    tid = _trade(conn, status="executed", contracts=10)
    apply_snapshot(conn, _row(conn, tid), parse_order({"order_id": "OID-1", "status": "canceled"}),
                   source="test")
    r = _row(conn, tid)
    assert r["filled_contracts"] == 10.0, "an unreported cancel must not erase a confirmed fill"
    assert r["fill_basis"] == BASIS_COLUMN or r["fill_basis"] == BASIS_CANCEL_UNREPORTED
    assert r["status"] == "executed"


def test_terminal_trades_are_never_modified_by_snapshots(conn):
    tid = _trade(conn, status="settled")
    assert apply_snapshot(conn, _row(conn, tid), parse_order({
        "order_id": "OID-1", "status": "executed", "fill_count_fp": "10.00"}), source="test") is None
    assert _row(conn, tid)["status"] == "settled"


def test_stamp_live_placement_never_invents_a_fill(conn):
    tid = _trade(conn, status="resting")
    stamp_live_placement(conn, tid, {"order_id": "OID-1", "status": "resting"}, 10)
    r = _row(conn, tid)
    assert r["order_state"] == ACCEPTED and r["filled_contracts"] is None
    assert confirmed_fill(r) == 0.0
    tid2 = _trade(conn, status="executed", oid="OID-2")
    stamp_live_placement(conn, tid2, {"order_id": "OID-2", "status": "executed"}, 10)
    assert confirmed_fill(_row(conn, tid2)) == 10.0


# ---------------------------------------------------------------- BET guard
def test_only_stored_bet_signals_may_be_ordered(conn):
    conn.execute("INSERT INTO signals(ts,ticker,strategy_id,side,decision,decision_reason,created_at) "
                 "VALUES(1,'T','S','yes','REJECT','x',1)")
    conn.execute("INSERT INTO signals(ts,ticker,strategy_id,side,decision,decision_reason,created_at) "
                 "VALUES(1,'T','S','yes','BET','x',1)")
    conn.commit()
    assert_bet_signal(conn, 2)
    with pytest.raises(ValueError, match="only BET"):
        assert_bet_signal(conn, 1)
    with pytest.raises(ValueError, match="not found"):
        assert_bet_signal(conn, 999)
    with pytest.raises(ValueError, match="no linked signal"):
        assert_bet_signal(conn, None)


# ---------------------------------------------------------------- schema guards
def test_duplicate_exchange_order_id_is_rejected_by_schema(conn):
    _trade(conn, oid="SAME")
    with pytest.raises(sqlite3.IntegrityError):
        _trade(conn, oid="SAME", ticker="KXOTHER")


def test_duplicate_settlement_is_rejected_by_schema(conn):
    tid = _trade(conn, status="executed", oid="OID-S")
    conn.execute("INSERT INTO settlements(trade_id,settled_at,verified_source,outcome,pnl_usd) "
                 "VALUES(?,1,'x','win',1.0)", (tid,))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO settlements(trade_id,settled_at,verified_source,outcome,pnl_usd) "
                     "VALUES(?,2,'x','win',1.0)", (tid,))


def test_order_events_table_exists_after_connect(conn):
    assert conn.execute("SELECT name FROM sqlite_master WHERE name='order_events'").fetchone()


def test_settlement_settles_only_confirmed_quantity(conn):
    """An executed row whose stored fill is 4 of 10 settles 4 contracts, not 10."""
    from savehumanity.resolution_settlement import settle_from_resolutions
    tid = _trade(conn, status="executed", oid="OID-P", contracts=10, price=0.40, ticker="KXPART-1")
    conn.execute("UPDATE trades SET filled_contracts=4, fill_basis=? WHERE id=?", (BASIS_COLUMN, tid))
    conn.execute("INSERT INTO market_resolutions(ticker,result,source,retrieved_at) VALUES('KXPART-1','yes','kalshi_demo',1)")
    conn.commit()
    applied = settle_from_resolutions(conn, dry_run=False, now_ts=1799000000.0)
    assert len(applied["settled"]) == 1
    row = _row(conn, tid)
    assert row["pnl_usd"] == pytest.approx((1.0 - 0.40) * 4), "P&L must use the 4 confirmed contracts"


# ---------------------------------------------------------------- exits
class _Exch:
    def __init__(self):
        self.orders, self.placed = {}, []

    def get_order(self, oid):
        return {"order": self.orders[oid]}

    def place_order(self, *, ticker, action, side, count, yes_price_dollars=None, client_order_id=None, **_):
        oid = f"SELL-{len(self.placed) + 1}"
        self.placed.append(client_order_id)
        self.orders[oid] = {"order_id": oid, "status": "resting", "initial_count_fp": f"{count}.00",
                            "fill_count_fp": "0.00", "remaining_count_fp": f"{count}.00"}
        return {"order": self.orders[oid]}


def _held_position(conn):
    tid = _trade(conn, status="executed", oid="OID-H", contracts=10, price=0.60, ticker="KXEXIT-1")
    return tid


def test_zero_fill_exit_cancel_returns_position_to_held_and_retry_uses_new_id(conn):
    from savehumanity.config import Config
    from savehumanity.exits import apply_exit, confirm_exit_fills
    from savehumanity.exits import evaluate_exit
    tid = _held_position(conn)
    ex = _Exch()
    ex.orders["OID-H"] = {"order_id": "OID-H", "status": "executed", "fill_count_fp": "10.00",
                          "initial_count_fp": "10.00", "remaining_count_fp": "0.00"}
    dec = evaluate_exit(entry_price=0.60, current_price=0.10, model_prob_now=None, cfg=Config())
    trade = _row(conn, tid)
    out = apply_exit(conn, trade, dec, current_held_price=0.10, client=ex, mode="live")
    assert out["action"] == "EXIT_SUBMITTED"
    ex.orders["SELL-1"]["status"] = "canceled"
    done = confirm_exit_fills(conn, client=ex, mode="live")
    assert [d["action"] for d in done] == ["EXIT_UNFILLED"]
    r = _row(conn, tid)
    assert r["status"] == "executed" and r["pnl_usd"] is None and confirmed_fill(r) == 10.0
    # Retry places a NEW exit id (Kalshi rejects reused client order ids).
    apply_exit(conn, _row(conn, tid), dec, current_held_price=0.10, client=ex, mode="live")
    assert len(ex.placed) == 2 and ex.placed[0] != ex.placed[1]


def test_exit_fill_without_reported_price_books_nothing(conn):
    from savehumanity.config import Config
    from savehumanity.exits import apply_exit, confirm_exit_fills, evaluate_exit
    tid = _held_position(conn)
    ex = _Exch()
    ex.orders["OID-H"] = {"order_id": "OID-H", "status": "executed", "fill_count_fp": "10.00",
                          "initial_count_fp": "10.00", "remaining_count_fp": "0.00"}
    dec = evaluate_exit(entry_price=0.60, current_price=0.10, model_prob_now=None, cfg=Config())
    apply_exit(conn, _row(conn, tid), dec, current_held_price=0.10, client=ex, mode="live")
    ex.orders["SELL-1"].update({"status": "executed", "fill_count_fp": "10.00", "remaining_count_fp": "0.00"})
    assert confirm_exit_fills(conn, client=ex, mode="live") == []
    r = _row(conn, tid)
    assert r["status"] == "exit_pending" and r["pnl_usd"] is None


def test_partial_exit_books_only_the_sold_part_and_keeps_remainder(conn):
    from savehumanity.exits import _book_exit_fill
    from savehumanity.order_lifecycle import parse_order
    tid = _held_position(conn)
    conn.execute("UPDATE trades SET status='exit_pending', exit_kalshi_order_id='SELL-P', "
                 "filled_contracts=10, remaining_contracts=0 WHERE id=?", (tid,))
    conn.commit()
    res = _book_exit_fill(conn, tid, parse_order({"order_id": "SELL-P", "status": "canceled",
                                                  "initial_count_fp": "10.00", "fill_count_fp": "4.00",
                                                  "taker_fill_cost_dollars": "1.60"}), source="test")
    assert res["action"] == "EXIT_PARTIAL"
    r = _row(conn, tid)
    assert r["status"] == "executed" and r["filled_contracts"] == 6.0
    assert r["realized_partial_usd"] == pytest.approx((0.40 - 0.60) * 4)
    assert r["pnl_usd"] is None, "realized P&L is booked when the position fully closes"


def test_exit_pending_contracts_are_never_settled_at_expiry(conn):
    """Session 454d39a0 regression: a position whose exit sell is working must
    not also be paid out at expiry (double-count of the same contracts)."""
    from savehumanity.resolution_settlement import settle_from_resolutions
    tid = _held_position(conn)
    conn.execute("UPDATE trades SET status='exit_pending', exit_kalshi_order_id='SELL-X', "
                 "filled_contracts=10 WHERE id=?", (tid,))
    conn.execute("INSERT INTO market_resolutions(ticker,result,source,retrieved_at) "
                 "VALUES('KXEXIT-1','yes','kalshi_demo',1)")
    conn.commit()
    assert confirmed_fill(_row(conn, tid)) == 0.0
    plan = settle_from_resolutions(conn, dry_run=True, now_ts=1799000000.0)
    assert [p["action"] for p in plan["planned"]] == ["SKIP_UNFILLED"]


def test_evaluate_open_exits_books_a_confirmed_sell_fill(conn):
    """The poll is wired into the exit evaluation: a sell confirmed by the
    exchange on a later cycle closes the position without a manual call."""
    from savehumanity.config import Config
    from savehumanity.exits import evaluate_exit, evaluate_open_exits
    tid = _held_position(conn)
    ex = _Exch()
    ex.orders["OID-H"] = {"order_id": "OID-H", "status": "executed", "fill_count_fp": "10.00",
                          "initial_count_fp": "10.00", "remaining_count_fp": "0.00"}
    conn.execute("UPDATE trades SET status='exit_pending', exit_kalshi_order_id='SELL-1', "
                 "exit_reason='HARD_STOP test' WHERE id=?", (tid,))
    conn.commit()
    ex.orders["SELL-1"] = {"order_id": "SELL-1", "status": "executed", "initial_count_fp": "10.00",
                           "fill_count_fp": "10.00", "remaining_count_fp": "0.00",
                           "taker_fill_cost_dollars": "2.30", "taker_fees_dollars": "0.00"}
    evaluate_open_exits(conn, Config(), client=ex, mode="live")
    r = _row(conn, tid)
    assert r["status"] == "closed" and r["pnl_usd"] == pytest.approx((0.23 - 0.60) * 10)

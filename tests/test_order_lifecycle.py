"""Regression tests: order lifecycle, fill-confirmed exits and settlement (directive P1).

Each test pins one accounting rule that the 2026-12-30 audit found violated in
the committed demo ledger (see reports/ACCOUNTING_RECONCILIATION.md):

* an accepted/resting order is never treated as an executed trade;
* realized P&L is never booked from a quote, only from confirmed exit fills;
* exchange-backed positions are never closed on paper;
* settlement uses CONFIRMED contracts only, nets fees, and is idempotent;
* illegal state transitions fail loudly instead of silently rewriting history.
"""
from __future__ import annotations

import time

import pytest

from savehumanity import db as dbmod
from savehumanity.config import Config
from savehumanity.exits import (apply_exit, confirm_exit_orders, evaluate_exit,
                                refresh_open_order_statuses)
from savehumanity.kalshi_fees__sh22b68fa5 import taker_fee_usd
from savehumanity.order_lifecycle import (CANCELLED, CLOSED, EXIT_SUBMITTED, FILLED,
                                          PARTIALLY_FILLED, REJECTED, RESTING, SETTLED,
                                          SUBMIT_UNKNOWN, IllegalTransition,
                                          apply_classification, assert_transition,
                                          classify_exchange_order, confirmed_quantity,
                                          execution_basis, record_transition)
from savehumanity.settlement import settle_ready_trades

CFG = Config()


class FakeExchange:
    """Minimal Kalshi-like client: scripted sell response and order lists."""

    def __init__(self, sell_order=None, orders=None, sell_exc=None):
        self.sell_order = sell_order or {}
        self.orders = orders or {}
        self.sell_exc = sell_exc
        self.sells = []

    def place_order(self, **kw):
        self.sells.append(kw)
        if self.sell_exc:
            raise self.sell_exc
        return {"order": dict(self.sell_order)}

    def get_orders(self, status="resting"):
        return {"orders": list(self.orders.get(status, []))}


# ---------------------------------------------------------------- classification
@pytest.mark.parametrize("order, requested, state, filled", [
    ({"status": "resting", "fill_count": 0}, 10, RESTING, 0),
    ({"status": "resting", "fill_count": "4.00", "remaining_count": "6.00"}, 10, PARTIALLY_FILLED, 4),
    ({"status": "executed", "fill_count": "10.00", "remaining_count": "0.00"}, 10, FILLED, 10),
    ({"status": "canceled", "fill_count": 0}, 10, CANCELLED, 0),
    ({"status": "canceled", "fill_count": "3.00"}, 10, CANCELLED, 3),
    ({"status": "rejected"}, 10, REJECTED, 0),
    # Status-only executed (no fill fields): confirmed as the full request, flagged.
    ({"status": "executed"}, 10, FILLED, 10),
    # Executed with zero confirmed fills contradicts itself: never trusted.
    ({"status": "executed", "fill_count": 0}, 10, SUBMIT_UNKNOWN, 0),
    # Unknown exchange status words are never trusted to mean "filled".
    ({"status": "weird_new_state"}, 10, SUBMIT_UNKNOWN, 0),
])
def test_classify_uses_confirmed_fills_not_status_words(order, requested, state, filled):
    cls = classify_exchange_order(order, requested)
    assert cls["state"] == state
    assert cls["filled"] == filled


def test_classify_reports_fees_and_average_fill_price():
    cls = classify_exchange_order({"status": "executed", "fill_count": "10.00",
                                   "taker_fill_cost_dollars": "3.50", "taker_fees_dollars": "0.18"}, 10)
    assert cls["avg_fill_price_usd"] == pytest.approx(0.35)
    assert cls["fees_usd"] == pytest.approx(0.18)


def test_status_words_alone_never_yield_a_partial_or_full_fill():
    # 'resting' with a 4-contract fill is PARTIAL; the status word would say 'resting'.
    assert classify_exchange_order({"status": "resting", "fill_count": "4.00"}, 10)["state"] == PARTIALLY_FILLED


# ------------------------------------------------------------------ transitions
def test_illegal_transitions_are_rejected():
    with pytest.raises(IllegalTransition):
        assert_transition(CLOSED, RESTING)          # closed is terminal
    with pytest.raises(IllegalTransition):
        assert_transition(CANCELLED, FILLED)        # a cancelled order cannot fill later
    with pytest.raises(IllegalTransition):
        assert_transition(REJECTED, FILLED)
    with pytest.raises(IllegalTransition):
        assert_transition(RESTING, "not_a_state")


def _trade_row(conn, *, status="resting", kalshi_order_id="K-1", contracts=10, price=0.40,
               source="kalshi_demo", lifecycle=None, filled=None, tid_hint="a"):
    cur = conn.execute(
        "INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,strategy_id,status,"
        "entry_reason,placed_at,kalshi_order_id,source,lifecycle_state,filled_contracts) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (f"coid-{tid_hint}-{time.time_ns()}", "KXT-1", "yes", contracts, price, 1.0,
         "SH-STRAT-001-fullgame-dual-estimator-v2", status, "test", time.time(), kalshi_order_id,
         source, lifecycle, filled))
    conn.commit()
    return cur.lastrowid


def test_record_transition_writes_audit_rows_and_blocks_illegal_edges(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    tid = _trade_row(conn, lifecycle=None)
    assert record_transition(conn, tid, RESTING, source="test", detail="accepted")
    cls = classify_exchange_order({"status": "executed", "fill_count": "10.00"}, 10)
    apply_classification(conn, tid, cls, source="test")
    with pytest.raises(IllegalTransition):
        record_transition(conn, tid, RESTING, source="test")  # filled -> resting is not legal
    events = conn.execute("SELECT from_state,to_state FROM order_events WHERE trade_id=? ORDER BY id",
                          (tid,)).fetchall()
    assert [tuple(e) for e in events] == [("legacy", RESTING), (RESTING, FILLED)]
    conn.close()


def test_schema_migration_adds_lifecycle_columns_to_an_old_db(tmp_path):
    import sqlite3
    path = tmp_path / "old.db"
    raw = sqlite3.connect(path)
    raw.execute("CREATE TABLE trades (id INTEGER PRIMARY KEY AUTOINCREMENT, ticker TEXT, status TEXT, "
                "contracts INTEGER, price_usd REAL, kalshi_order_id TEXT, source TEXT DEFAULT 'kalshi_demo')")
    raw.execute("INSERT INTO trades(ticker,status,contracts,price_usd,kalshi_order_id) "
                "VALUES('KX',  'executed', 5, 0.5, 'K')")
    raw.commit()
    raw.close()
    conn = dbmod.connect(path)
    cols = {r[1] for r in conn.execute("PRAGMA table_info(trades)")}
    for col, _typ in dbmod.TRADE_EXTRA_COLUMNS:
        assert col in cols
    # Legacy row keeps its data and is judged by the legacy rule (executed + id = confirmed).
    row = conn.execute("SELECT * FROM trades WHERE id=1").fetchone()
    assert execution_basis(row) == "exchange_status_executed" and confirmed_quantity(row) == 5
    conn.close()


def test_confirmed_quantity_is_zero_without_fill_evidence(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    resting = conn.execute("SELECT * FROM trades WHERE id=?", (_trade_row(conn, status="resting"),)).fetchone()
    assert confirmed_quantity(resting) == 0
    zero_fill = conn.execute("SELECT * FROM trades WHERE id=?",
                             (_trade_row(conn, status="executed", filled=0, lifecycle=None),)).fetchone()
    assert confirmed_quantity(zero_fill) == 0          # filled_contracts=0 is evidence of NO fill
    partial = conn.execute("SELECT * FROM trades WHERE id=?",
                           (_trade_row(conn, status="partially_filled", lifecycle=PARTIALLY_FILLED,
                                       filled=4),)).fetchone()
    assert confirmed_quantity(partial) == 4
    mock = conn.execute("SELECT * FROM trades WHERE id=?",
                        (_trade_row(conn, status="placed_local", source="mock_kalshi_demo"),)).fetchone()
    assert execution_basis(mock) == "simulated_mock" and confirmed_quantity(mock) == 10
    conn.close()


# ------------------------------------------------------------------------ exits
def _held_trade(conn, *, status="executed", filled=None, lifecycle=None, source="kalshi_demo"):
    tid = _trade_row(conn, status=status, filled=filled, lifecycle=lifecycle, source=source,
                     contracts=10, price=0.40)
    if filled is not None:
        conn.execute("UPDATE trades SET filled_contracts=? WHERE id=?", (filled, tid))
        conn.commit()
    return tid


def _stop(price=0.10):
    return evaluate_exit(entry_price=0.40, current_price=price, model_prob_now=None, cfg=CFG)


def test_live_sell_books_no_pnl_until_the_exit_fills(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    tid = _held_trade(conn, status="executed", filled=10, lifecycle=FILLED)
    trade = conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()
    client = FakeExchange(sell_order={"order_id": "SELL-1", "status": "resting", "fill_count": "0.00"})
    out = apply_exit(conn, trade, _stop(0.30), current_held_price=0.30, client=client, mode="live")
    assert out["action"] == "EXIT_SUBMITTED"
    row = conn.execute("SELECT lifecycle_state,pnl_usd,exit_order_id,status FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["lifecycle_state"] == EXIT_SUBMITTED and row["pnl_usd"] is None
    assert row["exit_order_id"] == "SELL-1" and row["status"] == "executed"
    # Second cycle: no second sell while the first is working.
    again = apply_exit(conn, conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone(),
                       _stop(0.30), current_held_price=0.30, client=client, mode="live")
    assert again["action"] == "EXIT_PENDING" and len(client.sells) == 1
    conn.close()


def test_confirmed_exit_fill_realizes_pnl_with_exchange_fees(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    tid = _held_trade(conn, status="executed", filled=10, lifecycle=FILLED)
    trade = conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()
    client = FakeExchange(sell_order={"order_id": "SELL-1", "status": "resting"})
    apply_exit(conn, trade, _stop(0.30), current_held_price=0.30, client=client, mode="live")
    # Exchange later reports the exit filled at 0.28 with a 0.05 fee.
    client.orders["executed"] = [{"order_id": "SELL-1", "status": "executed", "fill_count": "10.00",
                                  "taker_fill_cost_dollars": "2.80", "taker_fees_dollars": "0.05"}]
    changed = confirm_exit_orders(conn, client)
    assert changed and changed[0]["action"] == "EXIT"
    row = conn.execute("SELECT status,lifecycle_state,pnl_usd,exit_avg_price_usd FROM trades WHERE id=?",
                       (tid,)).fetchone()
    assert row["status"] == "closed" and row["lifecycle_state"] == CLOSED
    assert row["exit_avg_price_usd"] == pytest.approx(0.28)
    entry_fee = float(taker_fee_usd(0.40, 10))  # no entry fill fee recorded -> published estimate
    assert row["pnl_usd"] == pytest.approx(round((0.28 - 0.40) * 10 - entry_fee - 0.05, 2))
    conn.close()


def test_unfilled_exit_order_reverts_and_keeps_the_position(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    tid = _held_trade(conn, status="executed", filled=10, lifecycle=FILLED)
    trade = conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()
    client = FakeExchange(sell_order={"order_id": "SELL-2", "status": "resting"})
    apply_exit(conn, trade, _stop(0.30), current_held_price=0.30, client=client, mode="live")
    client.orders["canceled"] = [{"order_id": "SELL-2", "status": "canceled", "fill_count": "0.00"}]
    out = confirm_exit_orders(conn, client)
    assert out[0]["action"] == "EXIT_UNFILLED_REVERTED"
    row = conn.execute("SELECT status,lifecycle_state,pnl_usd,exit_order_id,contracts FROM trades WHERE id=?",
                       (tid,)).fetchone()
    assert row["lifecycle_state"] == FILLED and row["pnl_usd"] is None
    assert row["exit_order_id"] is None and row["contracts"] == 10 and row["status"] == "executed"
    conn.close()


def test_exchange_backed_trade_is_never_closed_on_paper(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    tid = _held_trade(conn, status="executed", filled=10, lifecycle=FILLED, source="kalshi_demo")
    trade = conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()
    out = apply_exit(conn, trade, _stop(0.30), current_held_price=0.30, mode="seed")
    assert out["action"] == "EXIT_BLOCKED"
    row = conn.execute("SELECT status,pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "executed" and row["pnl_usd"] is None
    conn.close()


def test_paper_mock_trade_still_closes_with_a_simulated_label(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    tid = _held_trade(conn, status="placed_local", source="mock_kalshi_demo")
    trade = conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()
    out = apply_exit(conn, trade, _stop(0.30), current_held_price=0.30, mode="seed")
    assert out["action"] == "EXIT" and out["basis"] == "simulated_mock"
    row = conn.execute("SELECT status,exit_reason FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["status"] == "closed" and "basis=simulated_mock" in row["exit_reason"]
    conn.close()


def test_unfilled_position_is_deferred_not_sold(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    tid = _held_trade(conn, status="resting")
    trade = conn.execute("SELECT * FROM trades WHERE id=?", (tid,)).fetchone()
    client = FakeExchange(sell_order={"order_id": "SELL-X"})
    out = apply_exit(conn, trade, _stop(0.30), current_held_price=0.30, client=client, mode="live")
    assert out["action"] == "EXIT_DEFERRED_UNFILLED" and client.sells == []
    conn.close()


def test_refresh_moves_partial_fill_to_partially_filled(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    tid = _trade_row(conn, status="resting", kalshi_order_id="OID-P", lifecycle=RESTING)
    client = FakeExchange(orders={"resting": [{"order_id": "OID-P", "status": "resting",
                                               "fill_count": "4.00", "remaining_count": "6.00"}]})
    changed = refresh_open_order_statuses(conn, client=client, mode="live")
    assert changed and changed[0]["to"] == PARTIALLY_FILLED
    row = conn.execute("SELECT status,lifecycle_state,filled_contracts FROM trades WHERE id=?", (tid,)).fetchone()
    assert row["lifecycle_state"] == PARTIALLY_FILLED and row["filled_contracts"] == 4
    assert row["status"] == "partially_filled"
    conn.close()


# ------------------------------------------------------------------- settlement
def _settle_fixture(conn, *, result_home_won=True, filled=None, lifecycle=None, status="executed"):
    conn.execute(
        "INSERT INTO games(game_id,league,date,away_team,home_team,status,away_score,home_score,"
        "q1_away,q2_away,q3_away,q4_away,q1_home,q2_home,q3_home,q4_home,source,verified) "
        "VALUES('G1','NBA','2026-12-30','Away','Home','final',?,?,25,25,25,25,28,28,27,27,'stats.nba.com',1)",
        (100, 110) if result_home_won else (110, 100))
    conn.execute(
        "INSERT INTO markets(ticker,title,category,league,yes_bid,yes_ask,yes_mid,last_price,open_interest,"
        "close_time,game_id,market_kind,side_team,source,retrieved_at) "
        "VALUES('KXS-1','t','NBA','NBA',0.5,0.52,0.51,0.51,500,'2026-12-30T00:00:00Z','G1',"
        "'moneyline','Home','kalshi_demo',?)", (time.time(),))
    cur = conn.execute(
        "INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,strategy_id,status,"
        "entry_reason,placed_at,kalshi_order_id,source,lifecycle_state,filled_contracts) "
        "VALUES('coid-s',?,?,?,?,?,?,?,?,?,?,?,?,?)",
        ("KXS-1", "yes", 10, 0.50, 1.0, "SH-TEST", status, "fixture", time.time() - 7200,
         "KOID-S", "kalshi_demo", lifecycle, filled))
    conn.commit()
    return cur.lastrowid


def test_unfilled_order_never_settles_even_when_the_game_is_final(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    tid = _settle_fixture(conn, status="resting", lifecycle=RESTING)
    assert settle_ready_trades(conn) == []
    assert conn.execute("SELECT status,pnl_usd FROM trades WHERE id=?", (tid,)).fetchone()[0] == "resting"
    conn.close()


def test_partial_fill_settles_only_the_confirmed_contracts_once(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    tid = _settle_fixture(conn, status="partially_filled", filled=4, lifecycle=PARTIALLY_FILLED)
    out = settle_ready_trades(conn)
    assert len(out) == 1
    assert out[0]["pnl_usd"] == pytest.approx(round(4 * 0.5 - float(taker_fee_usd(0.5, 4)), 2))
    assert settle_ready_trades(conn) == []                         # idempotent
    assert conn.execute("SELECT COUNT(*) FROM settlements WHERE trade_id=?", (tid,)).fetchone()[0] == 1
    conn.close()


def test_settlement_status_is_settled_and_lifecycle_is_not_left_behind(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    tid = _settle_fixture(conn, status="executed", filled=10, lifecycle=FILLED)
    settle_ready_trades(conn)
    row = conn.execute("SELECT status,outcome,lifecycle_state FROM trades WHERE id=?", (tid,)).fetchone()
    assert tuple(row) == ("settled", "win", SETTLED)
    conn.close()

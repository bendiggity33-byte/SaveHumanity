"""Regression tests for savehumanity.order_lifecycle (fills, reconciliation, ROI sections).

These pin the accounting rules that the audit found broken in the canonical
ledger: a status string is not a fill, settled P&L must pay the fee, a fill
count can never decrease, and re-reading an order must never double-count.
"""
import sqlite3

import pytest

from savehumanity import db as dbmod
from savehumanity.kalshi_fees__sh22b68fa5 import taker_fee_usd
from savehumanity.order_lifecycle import (actual_demo_section, classify_order, conflict_audit,
                                          counterfactual_section, linkage_audit, record_snapshot,
                                          reconcile_trades)


@pytest.fixture
def conn(tmp_path):
    c = dbmod.connect(tmp_path / "ol.db")
    yield c
    c.close()


def _signal(conn, sid, ticker, side="yes", price=0.40, decision="BET", game="EV1", strategy="S1"):
    conn.execute("INSERT INTO signals(id,ts,game_id,ticker,strategy_id,side,model_prob,market_prob,"
                 "price_usd,decision,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                 (sid, 1000.0, game, ticker, strategy, side, 0.5, 0.4, price, decision, 1000.0))


def _trade(conn, tid, sid, ticker, *, side="yes", price=0.40, contracts=10, status="resting",
           strategy="S1", kalshi_order_id=None, pnl=None, settled_at=None):
    conn.execute("INSERT INTO trades(id,signal_id,client_order_id,ticker,side,contracts,price_usd,units,"
                 "strategy_id,status,placed_at,kalshi_order_id,source,pnl_usd,settled_at) "
                 "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                 (tid, sid, f"c{tid}", ticker, side, contracts, price, 0.25, strategy, status,
                  1000.0, kalshi_order_id or f"oid{tid}", "kalshi_demo", pnl, settled_at))
    conn.commit()


# ------------------------------------------------------------ classification

@pytest.mark.parametrize("order,state,filled", [
    ({"status": "executed", "initial_count": 10, "fill_count": 10, "remaining_count": 0}, "filled", 10),
    ({"status": "resting", "initial_count": 10, "fill_count": 0, "remaining_count": 10}, "resting", 0),
    ({"status": "resting", "initial_count": 10, "fill_count": 3, "remaining_count": 7}, "partially_filled", 3),
    ({"status": "canceled", "initial_count": 10, "fill_count": 4, "remaining_count": 6}, "cancelled", 4),
    ({"status": "canceled", "initial_count": 10, "fill_count": 0, "remaining_count": 10}, "cancelled", 0),
    ({"status": "rejected", "initial_count": 10, "fill_count": 0, "remaining_count": 0}, "rejected", 0),
    ({"status": "pending", "initial_count": 10, "fill_count": 0, "remaining_count": 10}, "submitted", 0),
])
def test_classify_uses_fill_count_not_status_alone(order, state, filled):
    c = classify_order(order)
    assert c["canonical_state"] == state
    assert c["filled_contracts"] == filled


def test_fixed_point_string_fields_are_parsed():
    c = classify_order({"status": "resting", "initial_count_fp": "10.00",
                        "fill_count_fp": "2.00", "remaining_count_fp": "8.00"})
    assert c["canonical_state"] == "partially_filled"
    assert c["filled_contracts"] == 2.0 and c["requested_contracts"] == 10.0


def test_executed_without_fill_evidence_is_unknown_not_filled():
    c = classify_order({"status": "executed", "initial_count": 10, "fill_count": 0})
    assert c["canonical_state"] == "unknown"
    assert any("fill_count" in i for i in c["issues"])


def test_missing_fill_count_is_unknown():
    c = classify_order({"status": "resting", "initial_count": 10})
    assert c["canonical_state"] == "unknown" and c["filled_contracts"] is None


# ------------------------------------------------------------ append-only snapshots

def test_record_snapshot_writes_trade_and_appends_event(conn):
    _signal(conn, 1, "T1")
    _trade(conn, 1, 1, "T1")
    snap = record_snapshot(conn, 1, {"order_id": "oid1", "status": "resting", "initial_count": 10,
                                     "fill_count": 4, "remaining_count": 6}, now_ts=2000.0)
    assert snap["canonical_state"] == "partially_filled"
    t = conn.execute("SELECT canonical_state, filled_contracts, remaining_contracts, fill_checked_at "
                     "FROM trades WHERE id=1").fetchone()
    assert (t["canonical_state"], t["filled_contracts"], t["remaining_contracts"]) == ("partially_filled", 4, 6)
    assert t["fill_checked_at"] == 2000.0
    ev = conn.execute("SELECT COUNT(*) FROM order_events WHERE trade_id=1").fetchone()[0]
    assert ev == 1


def test_order_events_cannot_be_updated_or_deleted(conn):
    _signal(conn, 1, "T1")
    _trade(conn, 1, 1, "T1")
    record_snapshot(conn, 1, {"status": "resting", "initial_count": 10, "fill_count": 0,
                              "remaining_count": 10}, now_ts=2000.0)
    conn.commit()
    with pytest.raises(sqlite3.DatabaseError):
        conn.execute("UPDATE order_events SET filled_contracts=99")
    with pytest.raises(sqlite3.DatabaseError):
        conn.execute("DELETE FROM order_events")


def test_fill_count_never_decreases(conn):
    _signal(conn, 1, "T1")
    _trade(conn, 1, 1, "T1")
    record_snapshot(conn, 1, {"status": "resting", "initial_count": 10, "fill_count": 6,
                              "remaining_count": 4}, now_ts=2000.0)
    snap = record_snapshot(conn, 1, {"status": "resting", "initial_count": 10, "fill_count": 2,
                                     "remaining_count": 8}, now_ts=2001.0)
    assert snap["monotonic_ok"] is False
    assert conn.execute("SELECT filled_contracts FROM trades WHERE id=1").fetchone()[0] == 6


def test_settlements_are_unique_per_trade(conn):
    conn.execute("INSERT INTO settlements(trade_id,game_id,settled_at,outcome,pnl_usd) VALUES(1,'g',1,'win',1)")
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO settlements(trade_id,game_id,settled_at,outcome,pnl_usd) VALUES(1,'g',2,'win',1)")


# ------------------------------------------------------------ reconciliation

def test_reconcile_records_snapshots_and_reports_errors(conn):
    _signal(conn, 1, "T1")
    _signal(conn, 2, "T2")
    _trade(conn, 1, 1, "T1", kalshi_order_id="A")
    _trade(conn, 2, 2, "T2", kalshi_order_id="B")
    orders = {"A": {"status": "executed", "initial_count": 10, "fill_count": 10, "remaining_count": 0}}

    def fetch(oid):
        if oid == "B":
            raise RuntimeError("503 from demo")
        return orders[oid]

    out = reconcile_trades(conn, fetch, now_ts=3000.0)
    assert out["checked"] == 2 and out["updated"] == 1
    assert out["errors"][0]["trade_id"] == 2 and "503" in out["errors"][0]["error"]
    assert conn.execute("SELECT canonical_state FROM trades WHERE id=1").fetchone()[0] == "filled"
    assert conn.execute("SELECT canonical_state FROM trades WHERE id=2").fetchone()[0] is None


def test_reconcile_does_not_refetch_terminal_orders(conn):
    _signal(conn, 1, "T1")
    _trade(conn, 1, 1, "T1", kalshi_order_id="A")
    calls = []

    def fetch(oid):
        calls.append(oid)
        return {"status": "executed", "initial_count": 10, "fill_count": 10, "remaining_count": 0}

    reconcile_trades(conn, fetch, now_ts=3000.0)
    reconcile_trades(conn, fetch, now_ts=3001.0)
    assert calls == ["A"]  # filled is terminal: no second read, no duplicate event
    assert conn.execute("SELECT COUNT(*) FROM order_events").fetchone()[0] == 1


def test_reconcile_never_touches_non_demo_rows(conn):
    _signal(conn, 1, "T1")
    conn.execute("INSERT INTO trades(id,signal_id,client_order_id,ticker,side,contracts,price_usd,units,"
                 "strategy_id,status,kalshi_order_id,source) VALUES(1,1,'c','T1','yes',1,0.4,0.1,'S','resting','X','mock_kalshi_demo')")
    conn.commit()
    calls = []
    reconcile_trades(conn, lambda oid: calls.append(oid) or {}, now_ts=1.0)
    assert calls == []


# ------------------------------------------------------------ audits

def test_linkage_flags_trade_that_does_not_match_its_signal(conn):
    _signal(conn, 1, "T1", side="yes", price=0.40, decision="BET")
    _signal(conn, 2, "T2", side="yes", price=0.40, decision="REJECT")
    _trade(conn, 1, 1, "T1", side="yes", price=0.40)               # consistent
    _trade(conn, 2, 2, "T2", side="no", price=0.40)                # side and decision wrong
    bad = {x["trade_id"]: x for x in linkage_audit(conn)}
    assert 1 not in bad
    assert 2 in bad
    assert "side differs from signal" in bad[2]["reasons"]
    assert "signal decision is REJECT" in bad[2]["reasons"]


def test_linkage_flags_missing_signal(conn):
    _trade(conn, 9, 999, "TX", side="yes", price=0.3)
    reasons = {x["trade_id"]: x["reasons"] for x in linkage_audit(conn)}
    assert reasons[9] == ["no linked signal"]


def test_conflict_audit_flags_two_live_positions_on_one_event(conn):
    conn.execute("INSERT INTO markets(ticker,event_ticker) VALUES('T1','EVX'),('T2','EVX'),('T3','EVY')")
    _signal(conn, 1, "T1")
    _signal(conn, 2, "T2")
    _signal(conn, 3, "T3")
    _trade(conn, 1, 1, "T1", status="resting")
    _trade(conn, 2, 2, "T2", side="no", status="executed")
    _trade(conn, 3, 3, "T3", status="closed")  # closed trades do not count
    conf = conflict_audit(conn)
    assert len(conf) == 1
    assert conf[0]["event_key"] == "EVX" and conf[0]["opposite_sides"] is True
    assert sorted(conf[0]["trade_ids"]) == [1, 2]


# ------------------------------------------------------------ P&L sections

def test_settled_pnl_is_fee_adjusted_and_split_by_fill_confirmation(conn):
    _signal(conn, 1, "T1", price=0.5)
    _trade(conn, 1, 1, "T1", price=0.5, contracts=10, status="settled", pnl=5.0, settled_at=5000.0)
    sec = actual_demo_section(conn)
    fee = float(taker_fee_usd(0.5, 10))
    assert fee == pytest.approx(0.175)
    assert sec["settled_n"] == 1
    assert sec["gross_pnl_usd"] == pytest.approx(5.0)
    assert sec["net_pnl_usd"] == pytest.approx(5.0 - fee, abs=1e-6)
    assert sec["settled_fill_unconfirmed_n"] == 1  # no fill snapshot yet
    # The headline ROI must not be presented from unconfirmed fills.
    assert sec["net_roi_fill_confirmed"] is None
    assert sec["net_roi_unconfirmed_settled_not_actual"] == pytest.approx((5.0 - fee) / 5.0, abs=1e-6)


def test_linkage_mismatched_trades_are_excluded_from_actual_roi(conn):
    _signal(conn, 1, "T1", price=0.5, decision="REJECT")
    _trade(conn, 1, 1, "T1", price=0.5, contracts=10, status="settled", pnl=5.0, settled_at=5000.0)
    sec = actual_demo_section(conn)
    assert sec["trades_excluded_linkage"] == 1
    assert sec["settled_n"] == 0 and sec["net_roi_fill_confirmed"] is None


def test_counterfactual_matches_hand_arithmetic(conn):
    _signal(conn, 1, "T1", price=0.40, game="G1")
    conn.execute("INSERT INTO market_resolutions(ticker,result,close_time,settlement_ts,source) "
                 "VALUES('T1','yes','2026-12-01T00:00:00Z','2026-12-02T00:00:00Z','kalshi_demo')")
    conn.commit()
    sec = counterfactual_section(conn, n_boot=50)
    fee = float(taker_fee_usd(0.40, 1))  # 0.07*0.4*0.6 = 0.0168
    assert fee == pytest.approx(0.0168)
    assert sec["signals_n"] == 1 and sec["events_n"] == 1
    assert sec["net_pnl_per_contract_usd"] == pytest.approx(1 - 0.40 - fee, abs=1e-6)
    assert sec["roi_flat"] == pytest.approx((1 - 0.40 - fee) / 0.40, abs=1e-6)


def test_counterfactual_ignores_reject_signals(conn):
    _signal(conn, 1, "T1", price=0.40, decision="REJECT")
    conn.execute("INSERT INTO market_resolutions(ticker,result,close_time,settlement_ts,source) "
                 "VALUES('T1','yes','2026-12-01T00:00:00Z','2026-12-02T00:00:00Z','kalshi_demo')")
    conn.commit()
    assert counterfactual_section(conn, n_boot=10)["signals_n"] == 0


def test_fill_confirmed_roi_uses_only_snapshot_backed_trades(conn):
    _signal(conn, 1, "T1", price=0.5)
    _signal(conn, 2, "T2", price=0.5)
    _trade(conn, 1, 1, "T1", price=0.5, contracts=10, status="settled", pnl=5.0, settled_at=5000.0)
    _trade(conn, 2, 2, "T2", price=0.5, contracts=10, status="settled", pnl=-5.0, settled_at=5001.0)
    record_snapshot(conn, 1, {"status": "executed", "initial_count": 10, "fill_count": 10,
                              "remaining_count": 0}, now_ts=4000.0)
    conn.execute("UPDATE trades SET canonical_state='filled' WHERE id=1")
    conn.commit()
    sec = actual_demo_section(conn)
    fee = float(taker_fee_usd(0.5, 10))
    assert sec["settled_fill_confirmed_n"] == 1
    assert sec["net_pnl_fill_confirmed_usd"] == pytest.approx(5.0 - fee, abs=1e-6)
    assert sec["net_roi_fill_confirmed"] == pytest.approx((5.0 - fee) / 5.0, abs=1e-6)
    assert sec["settled_n"] == 2

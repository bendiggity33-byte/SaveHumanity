"""Regression tests for the authoritative accounting report (session be3d297b, Priority 2).

Hermetic: every DB is built in tmp_path. The one real-DB test is read-only and skips when
the store is absent. Nothing here writes to reports/, docs/ or data/.
"""
import json
import sqlite3
from pathlib import Path

import pytest

from savehumanity import accounting_report as AR
from savehumanity.fill_reconciliation import sell_fill_tickers

ROOT = Path(__file__).resolve().parents[1]

TRADE_COLS = ("id, ticker, side, contracts, price_usd, status, source, kalshi_order_id, pnl_usd, "
              "exit_reason, entry_fee_usd, exit_order_id, exit_status")


def _db(tmp_path, rows):
    db = tmp_path / "t.db"
    c = sqlite3.connect(db)
    c.execute("CREATE TABLE trades (id INTEGER PRIMARY KEY, ticker TEXT, side TEXT, contracts INTEGER, "
              "price_usd REAL, status TEXT, source TEXT, kalshi_order_id TEXT, pnl_usd REAL, "
              "exit_reason TEXT, entry_fee_usd REAL, exit_order_id TEXT, exit_status TEXT)")
    for r in rows:
        c.execute("INSERT INTO trades (id, ticker, side, contracts, price_usd, status, source, kalshi_order_id, "
                  "pnl_usd, exit_reason, entry_fee_usd, exit_order_id, exit_status) "
                  "VALUES (:id,:ticker,:side,:contracts,:price_usd,:status,:source,:kalshi_order_id,:pnl_usd,"
                  ":exit_reason,:entry_fee_usd,:exit_order_id,:exit_status)",
                  {"exit_reason": None, "entry_fee_usd": None, "exit_order_id": None, "exit_status": None,
                   "pnl_usd": None, "kalshi_order_id": None, **r})
    c.commit()
    c.close()
    return db


def _buy(oid, ticker, n, px):
    return {"action": "buy", "order_id": oid, "ticker": ticker, "count": str(n),
            "price_dollars": f"{px:.4f}", "outcome_side": "yes", "fee_cost_observed": "0"}


def _sell(oid, ticker, n, px):
    return {"action": "sell", "order_id": oid, "ticker": ticker, "count": str(n),
            "price_dollars": f"{px:.4f}", "outcome_side": "yes", "fee_cost_observed": "0"}


def _actual(db, fills=None):
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        return AR.actual_section(conn, fills=fills)
    finally:
        conn.close()


def test_unfilled_and_resting_orders_never_count_as_verified_pnl(tmp_path):
    # A resting order has a stored pnl of 5.0 (should never happen, but must not be trusted)
    # and no fill. It must not produce verified P&L or cost.
    db = _db(tmp_path, [
        {"id": 1, "ticker": "KXNBA-A-X", "side": "yes", "contracts": 10, "price_usd": 0.4,
         "status": "resting", "source": "kalshi_demo", "kalshi_order_id": "o1", "pnl_usd": 5.0},
    ])
    a = _actual(db, fills=[])
    assert a["verified_n"] == 0
    assert a["verified_net_pnl_usd"] == 0
    assert a["verified_cost_basis_usd"] == 0
    assert a["open_unconfirmed_no_fill_evidence"] == 1


def test_closed_pnl_without_exit_evidence_is_excluded_from_verified(tmp_path):
    db = _db(tmp_path, [
        {"id": 2, "ticker": "KXNBA-B-Y", "side": "yes", "contracts": 5, "price_usd": 0.4,
         "status": "closed", "source": "kalshi_demo", "kalshi_order_id": "o2", "pnl_usd": 0.66},
    ])
    a = _actual(db, fills=[_buy("o2", "KXNBA-B-Y", 5, 0.4)])
    assert a["verified_n"] == 0
    assert a["closed_pnl_without_exit_evidence"]["n"] == 1
    assert a["closed_pnl_without_exit_evidence"]["stored_pnl_usd"] == pytest.approx(0.66)


def test_sell_fill_on_ticker_is_exit_evidence_and_is_verified(tmp_path):
    fills = [_buy("o3", "KXNBA-C-Z", 13, 0.19), _sell("s3", "KXNBA-C-Z", 13, 0.01)]
    db = _db(tmp_path, [
        {"id": 3, "ticker": "KXNBA-C-Z", "side": "yes", "contracts": 13, "price_usd": 0.19,
         "status": "closed", "source": "kalshi_demo", "kalshi_order_id": "o3", "pnl_usd": -2.34},
    ])
    a = _actual(db, fills=fills)
    assert a["verified_n"] == 1
    assert a["verified_net_pnl_usd"] == pytest.approx(-2.34)
    # cost = stored entry price x stored contracts for a held (closed) row
    assert a["verified_cost_basis_usd"] == pytest.approx(0.19 * 13)


def test_price_mismatch_is_excluded_from_verified(tmp_path):
    # Stored entry 0.02 vs exchange fill 0.01: stored P&L was computed on the wrong basis.
    fills = [_buy("o4", "KXNBA-D-W", 125, 0.01), _sell("s4", "KXNBA-D-W", 125, 0.0)]
    db = _db(tmp_path, [
        {"id": 4, "ticker": "KXNBA-D-W", "side": "yes", "contracts": 125, "price_usd": 0.02,
         "status": "closed", "source": "kalshi_demo", "kalshi_order_id": "o4", "pnl_usd": -1.25},
    ])
    a = _actual(db, fills=fills)
    assert a["verified_n"] == 0
    assert [m["trade_id"] for m in a["price_mismatch_excluded_from_verified"]] == [4]


def test_same_event_multiple_open_trades_are_reported_as_guard_violations(tmp_path):
    db = _db(tmp_path, [
        {"id": 5, "ticker": "KXNBAGAME-26DEC29X-AAA", "side": "yes", "contracts": 1, "price_usd": 0.5,
         "status": "resting", "source": "kalshi_demo", "kalshi_order_id": "o5"},
        {"id": 6, "ticker": "KXNBAGAME-26DEC29X-BBB", "side": "yes", "contracts": 1, "price_usd": 0.5,
         "status": "resting", "source": "kalshi_demo", "kalshi_order_id": "o6"},
        {"id": 7, "ticker": "KXNBAGAME-26DEC30Q-CCC", "side": "yes", "contracts": 1, "price_usd": 0.5,
         "status": "resting", "source": "kalshi_demo", "kalshi_order_id": "o7"},
    ])
    a = _actual(db, fills=[])
    assert "KXNBAGAME-26DEC29X" in a["same_event_open_guard_violations"]
    assert "KXNBAGAME-26DEC30Q" not in a["same_event_open_guard_violations"]


def test_mock_and_seed_sources_never_enter_actual_section(tmp_path):
    db = _db(tmp_path, [
        {"id": 8, "ticker": "KX-SEED-1", "side": "yes", "contracts": 10, "price_usd": 0.4,
         "status": "settled", "source": "mock_kalshi_demo", "kalshi_order_id": "m8", "pnl_usd": 6.0},
    ])
    a = _actual(db, fills=[])
    assert a["orders_recorded"] == 0
    assert a["verified_n"] == 0


def test_sell_fill_tickers_is_the_single_exit_rule():
    fills = [_buy("o", "T1", 1, 0.5), _sell("s", "T2", 1, 0.5), {"action": "SELL", "ticker": "T3"}]
    assert sell_fill_tickers(fills) == {"T2", "T3"}
    assert sell_fill_tickers(None) == set()


def test_usd_formatting_is_signed():
    assert AR._usd(-2.92) == "-$2.92"
    assert AR._usd(70.2567) == "$70.26"
    assert AR._usd(None) == "—"


def test_render_is_deterministic_for_same_payload(tmp_path):
    db = _db(tmp_path, [
        {"id": 9, "ticker": "KXNBA-E-V", "side": "yes", "contracts": 3, "price_usd": 0.3,
         "status": "executed", "source": "kalshi_demo", "kalshi_order_id": "o9"},
    ])
    fills = [_buy("o9", "KXNBA-E-V", 3, 0.3)]
    a1 = _actual(db, fills=fills)
    a2 = _actual(db, fills=fills)
    assert json.dumps(a1, sort_keys=True, default=str) == json.dumps(a2, sort_keys=True, default=str)


@pytest.mark.skipif(not (ROOT / "data" / "savehumanity.db").exists(), reason="real store absent")
def test_real_store_report_is_reproducible_and_buckets_sum(tmp_path):
    p1 = AR.build(ROOT / "data" / "savehumanity.db")
    p2 = AR.build(ROOT / "data" / "savehumanity.db")
    assert p1["payload_sha256"] == p2["payload_sha256"]
    assert p1["signal_reconciliation"]["bucket_sum_check_ok"] is True
    # Section D must be labelled as blended and never used as a decision metric.
    assert "NOT a decision metric" in p1["D_blended_all_signals"]["label"]
    # Actual and counterfactual sections are separate keys; none is summed into another.
    assert "verified_net_pnl_usd" in p1["A_actual"]
    assert "pnl_usd" not in p1["A_actual"]

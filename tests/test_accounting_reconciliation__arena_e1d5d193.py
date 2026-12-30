"""Regression tests for savehumanity.accounting_reconciliation (synthetic fixtures only)."""
import sqlite3

import pytest

from savehumanity import accounting_reconciliation as ar
from savehumanity.kalshi_fees__sh22b68fa5 import taker_fee_usd


def _db(rows):
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE signals(id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE settlements(trade_id INTEGER, pnl_usd REAL)")
    conn.execute("""CREATE TABLE trades(id INTEGER PRIMARY KEY, client_order_id TEXT, kalshi_order_id TEXT,
        ticker TEXT, side TEXT, contracts INTEGER, price_usd REAL, status TEXT, pnl_usd REAL,
        settled_at REAL, exit_reason TEXT, signal_id INTEGER, strategy_id TEXT)""")
    for i, r in enumerate(rows, start=1):
        base = dict(id=i, client_order_id=f"c{i}", kalshi_order_id=f"k{i}", ticker="NBA-A-B-X",
                    side="yes", contracts=10, price_usd=0.50, status="executed", pnl_usd=None,
                    settled_at=None, exit_reason=None, signal_id=None, strategy_id="S")
        base.update(r)
        conn.execute("INSERT INTO trades VALUES(:id,:client_order_id,:kalshi_order_id,:ticker,:side,"
                     ":contracts,:price_usd,:status,:pnl_usd,:settled_at,:exit_reason,:signal_id,:strategy_id)",
                     base)
    for i in range(1, 30):
        conn.execute("INSERT INTO signals(id) VALUES(?)", (i,))
    return conn


def test_resting_and_unsent_are_not_counted_as_filled():
    conn = _db([{"status": "resting"}, {"status": "placed_local", "kalshi_order_id": None},
                {"status": "executed"}])
    a = ar.actual_activity(conn)
    assert a["sent_to_exchange"] == 2          # placed_local never sent
    assert a["filled_or_exited"] == 1           # only the exchange-reported fill
    assert a["resting_reserved_usd"] == pytest.approx(5.0)


def test_fees_on_closed_trades_only_in_realized_net():
    # one closed trade (entry 0.50 -> exit 0.70, 10 contracts) and one OPEN position
    conn = _db([
        {"id": None, "status": "closed", "price_usd": 0.50, "pnl_usd": 2.0, "exit_reason": "x [exit_coid=q]"},
        {"status": "executed", "price_usd": 0.40, "contracts": 10},
    ])
    a = ar.actual_activity(conn)
    entry = float(taker_fee_usd(0.50, 10))
    exit_fee = float(taker_fee_usd(0.70, 10))
    assert a["estimated_fees_usd"] == pytest.approx(round(entry + exit_fee, 4), abs=1e-4)
    # the open position's entry fee must NOT reduce realized net
    assert a["estimated_net_pnl_usd"] == pytest.approx(round(2.0 - (entry + exit_fee), 4), abs=1e-4)
    assert a["estimated_entry_fees_on_open_positions_usd"] == pytest.approx(
        round(float(taker_fee_usd(0.40, 10)), 4), abs=1e-4)


def test_duplicate_client_order_id_detected():
    conn = _db([{"client_order_id": "dup"}, {"client_order_id": "dup"}])
    checks = {c["id"]: c for c in ar.integrity_checks(conn)}
    assert checks["D1"]["status"] == "FAIL" and checks["D1"]["violations"] == 2


def test_more_than_one_open_position_per_game_flagged():
    conn = _db([{"ticker": "NBA-PHX-DAL-YES"}, {"ticker": "NBA-PHX-DAL-NO", "status": "resting"}])
    checks = {c["id"]: c for c in ar.integrity_checks(conn)}
    assert checks["D3"]["violations"] == 2


def test_orphan_signal_and_bad_price_flagged():
    conn = _db([{"signal_id": 999}, {"price_usd": 1.0}])
    checks = {c["id"]: c for c in ar.integrity_checks(conn)}
    assert checks["D8"]["violations"] == 1
    assert checks["D9"]["violations"] == 1


def test_closed_without_pnl_is_unreconciled():
    conn = _db([{"status": "settled", "pnl_usd": None}])
    checks = {c["id"]: c for c in ar.integrity_checks(conn)}
    assert checks["D4"]["violations"] == 1


def test_build_keeps_three_sources_separate_and_labelled():
    conn = _db([{"status": "executed"}])
    p = ar.build(conn, {"n": 1, "unique_events": 1, "unique_markets": 1, "roi": 0.1, "pnl_usd": 0.1,
                        "stake_usd": 1.0, "p_value": 0.5, "naive_p_value": 0.5,
                        "roi_ci95_event_bootstrap": [0, 0.2]})
    assert set(p["labels"]) == {"actual_demo_account", "counterfactual_signal_roi", "backtest_roi"}
    md = ar.render_markdown(p)
    assert "NOT demo-account money" in md and "gross of fees" in md


def test_headline_formats_none_p_value_without_crashing():
    from savehumanity import signal_roi as sr
    totals = {"resolved": 1, "unique_events": 1, "pnl_usd": -0.5, "staked_usd": 1.0, "roi": -0.5,
              "win_rate": 0.0, "p_value": None, "naive_p_value": None, "pending": 0,
              "excluded_synthetic": 0, "one_position_per_event": {}}
    text = sr._headline(totals, [])
    assert "n/a" in text


def test_counterfactual_section_rounds_p_and_handles_none():
    conn = _db([{"status": "executed"}])
    cf = {"n": 3, "unique_events": 2, "unique_markets": 2, "roi": -0.0506, "pnl_usd": -1.0,
          "stake_usd": 20.0, "p_value": 3.54976e-08, "naive_p_value": None,
          "roi_ci95_event_bootstrap": [-0.0558, -0.0459]}
    md = ar.render_markdown(ar.build(conn, cf))
    assert "3.55e-08" in md and "naive signal-level p n/a" in md and "-5.1%" in md

"""Regression: the scheduled demo cycle (cycle__sh9531e0ea) must never lose an order.

Before 2026-12-30 a timed-out or ambiguous POST wrote NO local row, so a live
order could exist on Kalshi with no record, and a success row had no lifecycle
state or audit event. The cycle now mirrors pipeline._emit_signal: a definitive
4xx refusal is REJECTED; everything else is SUBMIT_UNKNOWN under the same
client_order_id, which blocks re-sends until reconciled.
"""
from __future__ import annotations

import time

import pytest

from savehumanity import cycle__sh9531e0ea as cyc
from savehumanity import db as dbmod
from savehumanity.config import Config
from savehumanity.kalshi_client import KalshiError
from savehumanity.order_lifecycle import REJECTED, RESTING, SUBMIT_UNKNOWN


def _insert_candidate_row(conn, coid):
    conn.execute("INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,strategy_id,"
                 "status,entry_reason,placed_at,source) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                 (coid, "KXNBA-1", "yes", 3, 0.42, 1.0, cyc.STRATEGY_ID, "resting", "t", time.time(), "kalshi_demo"))
    conn.commit()


_C = {"signal_id": 1}
_EVD = {"side": "yes", "sizing": {"units": 1.0}}
_PLAN = {"contracts": 3, "limit_price_usd": 0.42}


@pytest.mark.parametrize("exc, expected_state, expected_legacy", [
    (TimeoutError("read timed out"), SUBMIT_UNKNOWN, "submit_unknown"),
    (KalshiError("HTTP 503 POST /portfolio/orders", 503), SUBMIT_UNKNOWN, "submit_unknown"),
    (KalshiError("HTTP 429 too many", 429), SUBMIT_UNKNOWN, "submit_unknown"),   # retryable -> unknown
    (KalshiError("HTTP 400 bad price", 400), REJECTED, "rejected"),               # definitive refusal
])
def test_failed_post_is_recorded_not_silently_dropped(tmp_path, exc, expected_state, expected_legacy):
    conn = dbmod.connect(tmp_path / "c.db")
    coid = f"coid-{time.time_ns()}"
    cyc._record_failed_submit(conn, _C, _EVD, _PLAN, coid, "KXNBA-1", exc, Config())
    row = conn.execute("SELECT status,lifecycle_state,pnl_usd,kalshi_order_id FROM trades WHERE client_order_id=?",
                       (coid,)).fetchone()
    assert row["status"] == expected_legacy and row["lifecycle_state"] == expected_state
    assert row["pnl_usd"] is None and row["kalshi_order_id"] is None      # no exchange id, no P&L
    ev = conn.execute("SELECT to_state FROM order_events WHERE trade_id=(SELECT id FROM trades WHERE client_order_id=?)",
                      (coid,)).fetchall()
    assert [e[0] for e in ev] == [expected_state]
    conn.close()


def test_success_row_gets_resting_lifecycle_and_audit_event(tmp_path):
    conn = dbmod.connect(tmp_path / "c.db")
    coid = f"coid-{time.time_ns()}"
    _insert_candidate_row(conn, coid)
    cyc._record_order_state(conn, "KXNBA-1", coid, RESTING, "cycle_submit")
    row = conn.execute("SELECT lifecycle_state FROM trades WHERE client_order_id=?", (coid,)).fetchone()
    assert row[0] == RESTING
    assert conn.execute("SELECT COUNT(*) FROM order_events").fetchone()[0] == 1
    conn.close()

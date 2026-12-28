"""INCIDENT #182 reconciliation logic — session sh6e70c39b.

Offline tests with a fake client: window filtering, DB diffing,
unknown-time handling, verdict selection. No network, no secrets.
"""
import importlib.util
from pathlib import Path

import pytest

from savehumanity.db import connect

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "reconcile_demo", ROOT / "scripts" / "reconcile_demo_orders__sh6e70c39b.py")
rec = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rec)

WINDOW = rec.parse_epoch("2026-12-26T21:47:00Z")
IN = "2026-12-26T21:50:00Z"     # inside incident window
BEFORE = "2026-12-26T20:00:00Z"  # before window


def _order(oid, cid, created, ticker="KXNBAGAME-X"):
    return {"order_id": oid, "client_order_id": cid, "ticker": ticker,
            "status": "resting", "side": "bid", "created_time": created}


class FakeClient:
    def __init__(self, by_status=None, positions=None, fail_balance=False):
        self.by_status = by_status or {}
        self.positions = positions or {"market_positions": []}
        self.fail_balance = fail_balance

    def get_balance(self):
        if self.fail_balance:
            raise RuntimeError("403 geo")
        return {"balance": 1000}

    def get_orders(self, *, status="resting"):
        return {"orders": self.by_status.get(status, [])}

    def get_positions(self):
        return self.positions

    def request(self, method, path):
        assert method == "GET"  # read-only invariant
        return {"orders": []}


def _db(tmp_path):
    db = tmp_path / "savehumanity.db"
    conn = connect(db)
    conn.execute(
        "INSERT INTO trades(ticker,client_order_id,kalshi_order_id,status) "
        "VALUES(?,?,?,?)", ("KXREC", "cid-recorded", "oid-recorded", "resting"))
    conn.commit()
    conn.close()
    return db


def test_parse_epoch_variants():
    assert rec.parse_epoch("2026-12-26T21:47:00Z") == WINDOW
    assert rec.parse_epoch("2026-12-26T21:47:00+00:00") == WINDOW
    assert rec.parse_epoch(WINDOW) == WINDOW
    assert rec.parse_epoch(None) is None
    assert rec.parse_epoch("not-a-date") is None


def test_unrecorded_in_window_order_flagged(tmp_path):
    db = _db(tmp_path)
    client = FakeClient(by_status={"resting": [
        _order("oid-recorded", "cid-recorded", IN),
        _order("oid-ghost", "cid-ghost", IN),          # the lost-run order
        _order("oid-old", "cid-old", BEFORE),           # pre-window: ignored
    ]})
    rep = rec.build_report(client, db, WINDOW)
    assert rep["verdict"] == "UNRECORDED_DEMO_ORDERS_POSSIBLE"
    assert [o["order_id"] for o in rep["unrecorded_candidates"]] == ["oid-ghost"]
    assert [o["order_id"] for o in rep["orders_in_window_recorded"]] == ["oid-recorded"]


def test_clean_window_verdict(tmp_path):
    db = _db(tmp_path)
    client = FakeClient(by_status={"resting": [_order("oid-recorded", "cid-recorded", IN)]})
    rep = rec.build_report(client, db, WINDOW)
    assert rep["verdict"] == "NO_UNRECORDED_ORDERS_IN_WINDOW"
    assert rep["unrecorded_candidates"] == []


def test_auth_failure_is_inconclusive_not_clean(tmp_path):
    db = _db(tmp_path)
    rep = rec.build_report(FakeClient(fail_balance=True), db, WINDOW)
    assert rep["verdict"] == "INCONCLUSIVE"
    assert any("get_balance" in e for e in rep["errors"])


def test_unknown_time_orders_surfaced_not_hidden(tmp_path):
    db = _db(tmp_path)
    mystery = _order("oid-mystery", "cid-mystery", None)
    mystery.pop("created_time")
    client = FakeClient(by_status={"resting": [mystery]})
    rep = rec.build_report(client, db, WINDOW)
    assert [o["order_id"] for o in rep["unknown_time_orders"]] == ["oid-mystery"]


def test_no_order_placing_surface():
    src = (ROOT / "scripts" / "reconcile_demo_orders__sh6e70c39b.py").read_text()
    # the script must never call the order-placement API
    assert "place_order" not in src
    assert '"POST"' not in src

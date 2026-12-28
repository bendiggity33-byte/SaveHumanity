"""INCIDENT #182 reconciliation logic v2 — session sh6e70c39b.

Offline tests with a paginating fake client: cursor pagination, narrow
incident-window classification, canonical (sh-) vs other-system verdicts.
No network, no secrets.
"""
import importlib.util
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from savehumanity.db import connect

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "reconcile_demo", ROOT / "scripts" / "reconcile_demo_orders__sh6e70c39b.py")
rec = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rec)

START = rec.parse_epoch("2026-12-26T21:47:00Z")
END = rec.parse_epoch("2026-12-26T22:47:00Z")
IN = "2026-12-26T21:57:43Z"       # inside narrow incident window
AFTER = "2026-12-27T19:28:06Z"    # after window (other fleet systems)
BEFORE = "2026-12-26T20:00:00Z"   # before window


def _order(oid, cid, created, ticker="KXNBAGAME-X"):
    return {"order_id": oid, "client_order_id": cid, "ticker": ticker,
            "status": "executed", "side": "bid", "created_time": created}


class FakeClient:
    """Serves /portfolio/orders pages per status via cursor=<page index>."""

    def __init__(self, pages_by_status=None, positions=None, fail_balance=False):
        self.pages = pages_by_status or {}
        self.positions = positions or {"market_positions": []}
        self.fail_balance = fail_balance
        self.paths = []

    def get_balance(self):
        if self.fail_balance:
            raise RuntimeError("403 geo")
        return {"balance": 1000}

    def get_positions(self):
        return self.positions

    def request(self, method, path):
        assert method == "GET"  # read-only invariant
        self.paths.append(path)
        q = parse_qs(urlparse(path).query)
        status = (q.get("status") or ["resting"])[0]
        idx = int((q.get("cursor") or ["0"])[0])
        pages = self.pages.get(status, [[]])
        batch = pages[idx] if idx < len(pages) else []
        cursor = str(idx + 1) if idx + 1 < len(pages) else ""
        return {"orders": batch, "cursor": cursor}


def _db(tmp_path):
    db = tmp_path / "savehumanity.db"
    conn = connect(db)
    conn.execute(
        "INSERT INTO trades(ticker,client_order_id,kalshi_order_id,status) "
        "VALUES(?,?,?,?)", ("KXREC", "sh-recorded00000000aa", "oid-recorded", "resting"))
    conn.commit()
    conn.close()
    return db


def _report(client, db):
    return rec.build_report(client, db, START, END)


def test_parse_epoch_variants():
    assert rec.parse_epoch("2026-12-26T21:47:00Z") == START
    assert rec.parse_epoch("2026-12-26T21:47:00+00:00") == START
    assert rec.parse_epoch(START) == START
    assert rec.parse_epoch(None) is None
    assert rec.parse_epoch("not-a-date") is None


def test_canonical_unrecorded_in_window_confirmed(tmp_path):
    """The lost-run signature: sh- orders inside the window, absent from DB."""
    db = _db(tmp_path)
    client = FakeClient(pages_by_status={"executed": [[
        _order("oid-recorded", "sh-recorded00000000aa", IN),
        _order("oid-ghost", "sh-55f07a68ae2207de7d85685c", IN),
        _order("oid-old", "sh-oldorder00000000000", BEFORE),
        _order("oid-later", "T115-G10-20261227-01", AFTER),
    ]]})
    rep = _report(client, db)
    assert rep["verdict"] == "CONFIRMED_UNRECORDED_CANONICAL_ORDERS"
    assert [o["order_id"] for o in rep["canonical_unrecorded_in_incident_window"]] == ["oid-ghost"]
    assert [o["order_id"] for o in rep["orders_in_window_recorded"]] == ["oid-recorded"]
    # later other-system order is context, not part of the incident verdict
    assert rep["other_system_unrecorded_in_incident_window"] == []
    assert any(o["order_id"] == "oid-later"
               for o in rep["unrecorded_candidates_after_window_start"])


def test_other_system_only_in_window(tmp_path):
    db = _db(tmp_path)
    client = FakeClient(pages_by_status={"executed": [[
        _order("oid-s65", "S65-8aa3263eb7e1-N2-574a787f-H16", IN),
    ]]})
    rep = _report(client, db)
    assert rep["verdict"] == "UNRECORDED_OTHER_SYSTEM_ORDERS_IN_WINDOW"
    assert rep["canonical_unrecorded_in_incident_window"] == []


def test_clean_window_verdict(tmp_path):
    db = _db(tmp_path)
    client = FakeClient(pages_by_status={"resting": [[
        _order("oid-recorded", "sh-recorded00000000aa", IN)]]})
    rep = _report(client, db)
    assert rep["verdict"] == "NO_UNRECORDED_ORDERS_IN_WINDOW"
    assert rep["pagination_complete"] is True


def test_pagination_follows_cursor_to_page_two(tmp_path):
    """Page-1-truncation regression (#182 v1): a ghost on page 2 must be found."""
    db = _db(tmp_path)
    client = FakeClient(pages_by_status={"executed": [
        [_order(f"oid-p1-{i}", f"T115-p1-{i}", AFTER) for i in range(3)],
        [_order("oid-ghost", "sh-62f0d90753390ae20c7ed7d4", IN)],
    ]})
    rep = _report(client, db)
    assert rep["fetch"]["executed"]["pages"] == 2
    assert rep["fetch"]["executed"]["count"] == 4
    assert rep["verdict"] == "CONFIRMED_UNRECORDED_CANONICAL_ORDERS"


def test_auth_failure_is_inconclusive_not_clean(tmp_path):
    db = _db(tmp_path)
    rep = _report(FakeClient(fail_balance=True), db)
    assert rep["verdict"] == "INCONCLUSIVE"
    assert any("get_balance" in e for e in rep["errors"])


def test_unknown_time_orders_surfaced_not_hidden(tmp_path):
    db = _db(tmp_path)
    mystery = _order("oid-mystery", "sh-mystery0000000000", None)
    mystery.pop("created_time")
    client = FakeClient(pages_by_status={"resting": [[mystery]]})
    rep = _report(client, db)
    assert [o["order_id"] for o in rep["unknown_time_orders"]] == ["oid-mystery"]


def test_no_order_placing_surface():
    src = (ROOT / "scripts" / "reconcile_demo_orders__sh6e70c39b.py").read_text()
    assert "place_order" not in src
    assert '"POST"' not in src

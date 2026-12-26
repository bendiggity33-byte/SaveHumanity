"""Offline tests for sh_38396c98 reconcile_orders (incident #182, claim #189).

All Kalshi interaction is faked (duck-typed client); no network, no secrets.
"""

import json
import sqlite3
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

import reconcile_orders as R  # noqa: E402


class FakeClient:
    """Duck-typed stand-in: only GET /portfolio/orders is paged via
    request(); balance/positions use the client's own methods."""

    def __init__(self, orders_by_status, positions=None, balance=None,
                 fail_statuses=(), page_size=100, pages=None):
        self._orders = orders_by_status
        self._positions = positions or []
        self._balance = balance or {"value": 1000}
        self._fail = set(fail_statuses)
        self._page_size = page_size
        self._pages = pages or {}

    def get_balance(self):
        return self._balance

    def get_positions(self):
        return {"positions": self._positions}

    def request(self, method, path):
        assert method == "GET" and "/portfolio/orders" in path
        status = path.split("status=")[1].split("&")[0]
        if status in self._fail:
            raise RuntimeError("invalid status %s" % status)
        if status in self._pages:  # explicit multi-page script
            cursor = None
            if "cursor=" in path:
                cursor = path.split("cursor=")[1]
            pages = self._pages[status]
            idx = 0 if cursor is None else int(cursor)
            if idx >= len(pages):
                return {"orders": [], "cursor": ""}
            return {"orders": pages[idx],
                    "cursor": str(idx + 1) if idx + 1 < len(pages) else ""}
        return {"orders": self._orders.get(status, [])}


def _order(order_id, client_order_id=None, ticker="KXNBAGAME-X",
           creation_time=None, status_extra=None):
    o = {"order_id": order_id, "client_order_id": client_order_id,
         "ticker": ticker, "side": "bid", "action": "buy",
         "initial_count_fp": "10.00", "remaining_count_fp": "10.00",
         "fill_count_fp": "0.00", "yes_price_dollars": "0.21",
         "status": status_extra or "resting"}
    if creation_time is not None:
        o["created_time"] = creation_time
    return o


def _db(tmp_path, trades):
    p = tmp_path / "savehumanity.db"
    con = sqlite3.connect(p)
    con.execute("CREATE TABLE trades (id INTEGER PRIMARY KEY, "
                "client_order_id TEXT, kalshi_order_id TEXT, ticker TEXT, "
                "side TEXT, contracts INTEGER, price_usd REAL, status TEXT, "
                "placed_at REAL, outcome TEXT, pnl_usd REAL)")
    con.executemany(
        "INSERT INTO trades (client_order_id, kalshi_order_id, ticker, side,"
        " contracts, price_usd, status, placed_at) VALUES (?,?,?,?,?,?,?,?)",
        trades)
    con.commit()
    con.close()
    return p


RECORDED = [
    ("sh-aaa", "01a2afcf-0000", "KXNBAGAME-A", "yes", 5, 0.20, "resting",
     1798245921.0),
    ("sh-bbb", "01a2afcf-1111", "KXNBAGAME-B", "yes", 7, 0.25, "filled",
     1798245922.0),
]


def test_collect_dedupes_orders_across_status_queries():
    dup = _order("o1", "sh-aaa")
    c = FakeClient({"resting": [dup], "filled": [dict(dup)]})
    state = R.collect_kalshi(c)
    assert len(state["orders"]) == 1
    assert state["status_queries_ok"] == ["resting", "filled", "canceled"]


def test_collect_tolerates_invalid_status():
    c = FakeClient({"resting": []}, fail_statuses=("canceled",))
    state = R.collect_kalshi(c)
    assert any(f["status"] == "canceled" for f in state["status_queries_failed"])
    assert "resting" in state["status_queries_ok"]
    assert state["orders"] == []


def test_collect_paginates_via_cursor():
    pages = {"filled": [[_order("p0"), _order("p1")], [_order("p2")]]}
    c = FakeClient({}, pages=pages)
    state = R.collect_kalshi(c)
    ids = [o["order_id"] for o in state["orders"]]
    assert ids == ["p0", "p1", "p2"]


def test_reconcile_flags_unrecorded_order_and_attributes_run():
    # created inside run 52013461482's window (2026-12-26T21:47:29Z ≈ epoch)
    import datetime as dt
    ts = dt.datetime(2026, 12, 26, 21, 50, 0,
                     tzinfo=dt.timezone.utc).timestamp()
    unknown = _order("o9", "sh-unknown", creation_time=ts)
    known = _order("o1", "sh-aaa")
    state = {"balance": {}, "positions": [], "orders": [known, unknown],
             "status_queries_ok": ["resting"], "status_queries_failed": []}
    recon = R.reconcile(state, [dict(zip(
        ("client_order_id", "kalshi_order_id", "ticker", "side",
         "contracts", "price_usd", "status", "placed_at"), t))
        for t in RECORDED])
    assert recon["matched_count"] == 1
    assert len(recon["unrecorded_orders"]) == 1
    u = recon["unrecorded_orders"][0]
    assert u["order_id"] == "o9"
    assert u["attributed_runs"] == [52013461482]
    assert u["created_iso"] == "2026-12-26T21:50:00Z"


def test_reconcile_matches_by_kalshi_order_id_when_client_id_missing():
    o = _order("01a2afcf-1111")  # no client_order_id in response
    state = {"orders": [o], "positions": [], "balance": {},
             "status_queries_ok": ["filled"], "status_queries_failed": []}
    recon = R.reconcile(state, [dict(zip(
        ("client_order_id", "kalshi_order_id", "ticker", "side",
         "contracts", "price_usd", "status", "placed_at"), t))
        for t in RECORDED])
    assert recon["matched_count"] == 1
    assert recon["unrecorded_orders"] == []


def test_reconcile_reports_recorded_not_seen_on_kalshi():
    state = {"orders": [], "positions": [], "balance": {},
             "status_queries_ok": [], "status_queries_failed": []}
    recon = R.reconcile(state, [dict(zip(
        ("client_order_id", "kalshi_order_id", "ticker", "side",
         "contracts", "price_usd", "status", "placed_at"), t))
        for t in RECORDED])
    assert len(recon["recorded_not_seen_on_kalshi"]) == 2


def test_legacy_creation_time_field_still_parsed():
    o = {"creation_time": "2026-12-26T21:57:46Z"}
    assert R._order_ts(o)[1] == "2026-12-26T21:57:46Z"
    assert 52013461482 in R.attribute_runs(o)


def test_epoch_ms_and_iso_creation_times_both_parsed():
    import datetime as dt
    iso = _order("oA", creation_time="2026-12-26T21:25:00Z")
    ms = _order("oB", creation_time=1798320330000)  # ms = 21:25:30Z (inside run 1's 24s window)
    assert R._order_ts(iso)[1] == "2026-12-26T21:25:00Z"
    secs, iso_ms = R._order_ts(ms)
    assert secs is not None and abs(secs - 1798320330.0) < 0.001
    # ms value lands in run 52010688607's window too
    assert 52010688607 in R.attribute_runs(ms)


def test_report_verdict_lines():
    state = {"orders": [], "positions": [], "balance": {},
             "status_queries_ok": ["resting"], "status_queries_failed": []}
    recon = R.reconcile(state, [])
    r = R.render_report(recon, state)
    assert "RECONCILED — no unrecorded orders" in r
    state2 = {"orders": [_order("o9", "sh-x", creation_time=1798320330)],
              "positions": [], "balance": {},
              "status_queries_ok": ["resting"], "status_queries_failed": []}
    recon2 = R.reconcile(state2, [])
    r2 = R.render_report(recon2, state2)
    assert "DISCREPANCY" in r2 and "52010688607" in r2


def test_load_recorded_readonly(tmp_path):
    p = _db(tmp_path, RECORDED)
    rows = R.load_recorded(p)
    assert len(rows) == 2
    assert rows[0]["client_order_id"] == "sh-aaa"
    assert R.load_recorded(tmp_path / "missing.db") == []


def test_main_offline_without_credentials(tmp_path, capsys):
    import os
    for k in ("KALSHI_KEY_ID", "KALSHI_PRIVATE_KEY"):
        os.environ.pop(k, None)
    assert R.main(tmp_path) == 0
    assert "nothing to do" in capsys.readouterr().err


def test_hashed_name_matches_monitor_convention():
    from monitor import hashed_name
    assert R.hashed_name("x", "json", "abc") == hashed_name("x", "json", "abc")


def test_evidence_json_is_serializable_roundtrip():
    import datetime as dt
    ts = dt.datetime(2026, 12, 26, 21, 50, 0,
                     tzinfo=dt.timezone.utc).timestamp()
    state = {"orders": [_order("o9", "sh-u", creation_time=ts)],
             "positions": [{"ticker": "KXNBAGAME-X", "count": 3}],
             "balance": {"value": 1}, "status_queries_ok": ["resting"],
             "status_queries_failed": []}
    recon = R.reconcile(state, [])
    blob = json.dumps({"reconciliation": recon}, indent=2, sort_keys=True,
                      default=str)
    assert json.loads(blob)["reconciliation"]["unrecorded_orders"][0][
        "order_id"] == "o9"

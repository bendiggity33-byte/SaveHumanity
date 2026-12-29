"""S-40-02/S-40-01 machinery: live collector + read-only demo fee probe.

Everything runs against a duck-typed fake client — no network, no secrets.
The invariants that matter:

* collector output round-trips through the REAL loader/labels code paths
  (a format drift would silently starve the settlement universe again);
* collector dedups resolutions against the existing log;
* the fee probe issues **GET requests only** and publishes aggregates only
  (no balances, no raw payloads, no credential material);
* a dead network degrades to recorded errors, never an exception or a
  half-written mystery.
"""
from __future__ import annotations

import json

import pytest

from kalshi40 import demo_probe as DP
from kalshi40 import labels as LB
from kalshi40 import live_collect as LC
from kalshi40.archive import Archive


class FakeClient:
    """Duck-typed stand-in for savehumanity.kalshi_client.KalshiClient."""

    def __init__(self, *, markets_open=(), markets_settled=(), trades=(),
                 orders=None, fills=None, fail_balance=False):
        self._open = list(markets_open)
        self._settled = list(markets_settled)
        self._trades = list(trades)
        self._orders = orders or {}
        self._fills = fills
        self._fail_balance = fail_balance
        self.calls: list[tuple[str, str]] = []

    def get_markets(self, status="open", limit=100, cursor=None):
        self.calls.append(("GET", f"/markets?status={status}"))
        batch = self._open if status == "open" else self._settled
        return {"markets": batch, "cursor": ""}

    def request(self, method, path, body=None, signed=True):
        self.calls.append((method, path))
        if path.startswith("/markets/trades"):
            return {"trades": self._trades}
        if path.startswith("/markets/") and path.endswith("/orderbook"):
            return {"orderbook": {"yes": [["0.40", 120], ["0.39", 30]],
                                  "no": [["0.55", 80], ["0.50", 10]]}}
        if path.startswith("/portfolio/fills"):
            if self._fills is None:
                raise RuntimeError("404")
            return {"fills": self._fills}
        raise RuntimeError(f"unmocked {method} {path}")

    def get_balance(self):
        self.calls.append(("GET", "/portfolio/balance"))
        if self._fail_balance:
            raise RuntimeError("401")
        return {"balance": 100000}

    def get_orders(self, status="resting"):
        self.calls.append(("GET", f"/portfolio/orders?status={status}"))
        return {"orders": self._orders.get(status, [])}

    def assert_get_only(self):
        assert self.calls and all(m == "GET" for m, _ in self.calls)


OPEN_MARKET = {"ticker": "KXTEST-A", "series_ticker": "KXTEST",
               "yes_bid_dollars": "0.40", "yes_ask_dollars": "0.44",
               "title": "Test A?", "status": "active"}
SETTLED_MARKET = {"ticker": "KXTEST-B", "result": "no", "status": "settled",
                  "title": "Test B?"}
TRADE = {"ticker": "KXTEST-A", "yes_price_dollars": "0.42", "count": "17.00",
         "created_time": "2026-12-28T12:00:00Z"}


def test_parse_poll_row_dollars_and_cents():
    row = LC.parse_poll_row(OPEN_MARKET, 1000.0)
    assert row["ticker"] == "KXTEST-A"
    assert row["yes_bid_usd"] == pytest.approx(0.40)
    assert row["yes_ask_usd"] == pytest.approx(0.44)
    legacy = LC.parse_poll_row({"ticker": "T", "yes_bid": 41, "yes_ask": 45}, 0.0)
    assert legacy["yes_bid_usd"] == pytest.approx(0.41)
    assert LC.parse_poll_row({"title": "no ticker"}, 0.0) is None
    assert LC.parse_poll_row({"ticker": "T"}, 0.0) is None


def test_parse_resolution_and_trade_rows():
    row = LC.parse_resolution_row(SETTLED_MARKET, "2026-12-28T12:00:00Z")
    assert row["resolved_yes_no"] == "no" and row["ticker"] == "KXTEST-B"
    assert LC.parse_resolution_row({"ticker": "X", "result": ""}, "t") is None
    trade = LC.parse_trade_row(TRADE)
    assert trade["price_usd"] == pytest.approx(0.42)
    assert trade["size"] == pytest.approx(17.0)
    assert trade["ts"] > 0


def test_collect_round_trips_through_loader_and_labels(tmp_path, monkeypatch):
    poll = tmp_path / "poll.jsonl"
    resolutions = tmp_path / "resolutions.jsonl"
    prints = tmp_path / "prints.jsonl"
    client = FakeClient(markets_open=[OPEN_MARKET], markets_settled=[SETTLED_MARKET],
                        trades=[TRADE])
    summary = LC.collect(client, poll_path=poll, resolution_path=resolutions,
                         prints_path=prints, now_ts=1700000000.0)
    assert summary["errors"] == []
    assert summary["poll_rows"] == 1 and summary["resolution_rows"] == 1
    assert summary["print_rows"] == 1
    client.assert_get_only()

    archive = Archive()
    assert archive.load_poll_jsonl(poll) == 1
    quotes = archive.series["KXTEST-A"].quotes
    assert quotes and quotes[0][1] == pytest.approx(0.40) and quotes[0][2] == pytest.approx(0.44)

    monkeypatch.setattr(LB, "RESOLUTION_LOG", resolutions)
    labels = LB.load_labels()
    assert labels["KXTEST-B"].outcome == "no"

    # second cycle: resolution is deduped against the existing log
    summary2 = LC.collect(client, poll_path=poll, resolution_path=resolutions,
                          prints_path=prints, now_ts=1700000000.0)
    assert summary2["resolution_rows"] == 0


def test_collect_failure_is_recorded_not_raised(tmp_path):
    class DeadClient:
        def get_markets(self, **kw):
            raise ConnectionError("TLS terminated")

        def request(self, *a, **kw):
            raise ConnectionError("TLS terminated")

    summary = LC.collect(DeadClient(), poll_path=tmp_path / "p",
                         resolution_path=tmp_path / "r", prints_path=tmp_path / "t")
    assert summary["rows_written"] == 0
    assert len(summary["errors"]) == 3


def test_probe_fees_aggregates_explicit_maker_taker_fields():
    client = FakeClient(
        orders={"settled": [
            {"order_id": "o1", "maker_fees_dollars": "0.00",
             "taker_fees_dollars": "1.25"},
            {"order_id": "o2", "maker_fees_dollars": "0.00",
             "taker_fees_dollars": "0.75"},
        ]},
        fills=[
            {"is_taker": False, "fees_dollars": "0.00", "count": "10"},
            {"is_taker": True, "fees_dollars": "0.35", "count": "10"},
            {"fees_dollars": "0.10", "count": "5"},  # unclassified
        ],
    )
    out = DP.probe_fees(client)
    client.assert_get_only()
    assert out["auth"] == "ok"
    settled = out["sources"]["orders[settled]"]
    assert settled["n_records"] == 2
    assert settled["fee_totals_usd"]["taker_fees_dollars"] == pytest.approx(2.00)
    assert settled["fee_totals_usd"]["maker_fees_dollars"] == pytest.approx(0.00)
    fills = out["sources"]["fills"]
    assert fills["explicit_maker_fill_count"] == 1
    assert fills["explicit_maker_fee_total_usd"] == pytest.approx(0.0)
    assert fills["explicit_taker_fee_total_usd"] == pytest.approx(0.35)
    # sanitized: no balance figure, no payload echoes, no credential material
    blob = json.dumps(out)
    assert "100000" not in blob and "o1" not in blob
    assert "KALSHI" not in blob and "PRIVATE" not in blob


def test_probe_fees_auth_failure_short_circuits():
    client = FakeClient(fail_balance=True)
    out = DP.probe_fees(client)
    assert out["auth"].startswith("failed")
    assert not any("orders" in path for _, path in client.calls)


def test_probe_orderbooks_parses_depth():
    client = FakeClient()
    rows = DP.probe_orderbooks(client, ["KXTEST-A", "KXTEST-B"])
    client.assert_get_only()
    assert len(rows) == 2
    row = rows[0]
    assert row["best_yes_bid"] == pytest.approx(0.40)
    assert row["best_yes_bid_size"] == pytest.approx(120)
    assert row["best_yes_ask_implied"] == pytest.approx(0.45)
    assert row["yes_bid_total_size"] == pytest.approx(150)


def test_probe_main_skips_without_credentials(monkeypatch, capsys):
    monkeypatch.delenv("KALSHI_KEY_ID", raising=False)
    assert DP.main(["fees"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["status"] == "skipped" and out["demo_only"] is True

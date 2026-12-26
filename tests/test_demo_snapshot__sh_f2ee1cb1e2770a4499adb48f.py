"""Offline tests for the read-only DEMO snapshot collector."""
from __future__ import annotations

import json
from datetime import datetime, timezone

from arena_4650fc18 import demo_snapshot__sh_f3d6922c09f951dc39de9faf as snap


class FakeClient:
    def __init__(self):
        self.calls = []

    def get_balance(self):
        self.calls.append("balance")
        return {"balance_dollars": "1000.00", "portfolio_value_dollars": "1100.00", "balance": 100000}

    def get_positions(self):
        self.calls.append("positions")
        return {"positions": {"data": {
            "event_positions": [],
            "market_positions": [{"ticker": "T1", "market_exposure_dollars": "12.50", "realized_pnl_dollars": "-0.25"}],
        }}}

    def get_orders(self):
        self.calls.append("orders")
        return {"orders": [{"order_id": "o1", "ticker": "T1", "status": "resting"}]}

    def get_markets(self, *, status, limit, cursor=None):
        self.calls.append(("markets", cursor))
        if cursor is None:
            return {"markets": [{
                "ticker": "KXNBAGAME-T1", "series_ticker": "KXNBAGAME", "title": "Home wins",
                "yes_bid": "0.40", "yes_ask": "0.42", "yes_mid": "0.41", "last_price": "0.41",
                "close_time": "2026-12-27T00:00:00Z", "open_interest": 10,
            }], "cursor": "next"}
        return {"markets": [{
            "ticker": "KXBTC-T2", "series_ticker": "KXBTC", "title": "BTC threshold",
            "yes_bid": 40, "yes_ask": "0.60", "yes_mid": None, "last_price": None,
            "close_time": "not-a-date", "open_interest": 0,
        }], "cursor": ""}


def test_collects_paginated_markets_and_nested_portfolio_without_order_calls():
    client = FakeClient()
    result = snap.collect_snapshot(client, page_size=1, max_pages=3, max_markets=10)
    assert result["authenticated"] is True
    assert result["orders_placed"] == 0
    assert result["markets"]["count"] == 2
    assert result["markets"]["rows"][0]["yes_bid_usd"] == 0.40
    assert result["markets"]["rows"][0]["seconds_to_close"] is not None
    assert result["markets"]["rows"][1]["yes_bid_usd"] is None
    assert any(w["type"] == "ambiguous_price_unit" for w in result["warnings"])
    assert result["portfolio"]["positions"][0]["ticker"] == "T1"
    assert result["summary"]["market_exposure_usd"] == 12.5
    assert result["summary"]["realized_pnl_usd"] == -0.25
    assert result["summary"]["resting_order_count"] == 1
    assert not any(call == "place_order" for call in client.calls)


def test_empty_event_positions_do_not_hide_market_positions():
    rows = snap._find_rows({"event_positions": [], "market_positions": [{"ticker": "T"}]},
                           ("event_positions", "market_positions"))
    assert rows == [{"ticker": "T"}]


def test_endpoint_failure_does_not_prevent_public_market_collection():
    class Partial(FakeClient):
        def get_balance(self):
            raise RuntimeError("demo unavailable")

    result = snap.collect_snapshot(Partial(), max_pages=1, max_markets=1)
    assert result["authenticated"] is False
    assert result["markets"]["count"] == 1
    assert any(w["endpoint"] == "GET /portfolio/balance" for w in result["warnings"])
    assert result["orders_placed"] == 0


def test_issue_bodies_are_compact_and_contain_no_credentials():
    result = snap.collect_snapshot(FakeClient(), page_size=1, max_pages=2, max_markets=10,
                                   secrets=("secret-key", "secret-pem"))
    bodies = snap.issue_bodies(result)
    assert bodies
    encoded = "\n".join(bodies)
    assert "secret-key" not in encoded
    assert "secret-pem" not in encoded
    assert "KXNBAGAME-T1" in encoded
    assert "orders placed: **0**" in encoded
    json.dumps(result)

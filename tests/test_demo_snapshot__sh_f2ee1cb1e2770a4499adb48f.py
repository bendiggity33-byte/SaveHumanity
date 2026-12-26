"""Offline tests for the read-only DEMO snapshot collector."""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from urllib.parse import parse_qs, unquote, urlparse

from arena_4650fc18 import demo_snapshot__sh_f3d6922c09f951dc39de9faf as snap

NOW = datetime(2026, 12, 26, 21, 0, tzinfo=timezone.utc)


class FakeClient:
    def __init__(self):
        self.calls = []

    def request(self, method, path, signed=True):
        assert method == "GET"
        self.calls.append({"method": method, "path": path, "signed": signed})
        parsed = urlparse(path)
        query = parse_qs(parsed.query)
        cursor = query.get("cursor", [""])[0]
        if path == "/exchange/status":
            return {"exchange_active": True, "trading_active": True}
        if path == "/portfolio/balance":
            return {
                "balance": 100000, "balance_dollars": "1000.0000",
                "portfolio_value": 110000, "portfolio_value_dollars": "1100.0000",
            }
        if path.startswith("/portfolio/positions"):
            if query.get("count_filter") == ["position"]:
                if not cursor:
                    return {
                        "event_positions": [],
                        "market_positions": [{
                            "ticker": "KXNBAGAME-T1", "position_fp": "10.00",
                            "market_exposure_dollars": "12.500000", "realized_pnl_dollars": "-0.250000",
                        }],
                        "cursor": "current-2",
                    }
                return {
                    "event_positions": [{"event_ticker": "E2", "event_exposure_dollars": "3.000000"}],
                    "market_positions": [{
                        "ticker": "KXBTC-T2", "position_fp": "-2.00",
                        "market_exposure_dollars": "3.000000", "realized_pnl_dollars": "0.500000",
                    }],
                    "cursor": "",
                }
            return {
                "event_positions": [{"event_ticker": "E1", "realized_pnl_dollars": "1.250000"}],
                "market_positions": [{"ticker": "KXNBAGAME-T1", "realized_pnl_dollars": "0.750000"}],
                "cursor": "",
            }
        if path.startswith("/portfolio/orders"):
            if query.get("status", ["resting"])[0] != "resting":
                return {"orders": [], "cursor": ""}
            return {"orders": [{
                "order_id": "order-1", "client_order_id": "client-1", "user_id": "user-secret",
                "ticker": "KXNBAGAME-T1", "status": "resting", "action": "buy", "side": "yes",
                "yes_price_dollars": "0.4000", "remaining_count_fp": "1.00",
            }], "cursor": ""}
        if path.startswith("/portfolio/settlements"):
            return {"settlements": [{
                "ticker": "OLD-T1", "event_ticker": "OLD-E1", "market_result": "yes",
                "revenue": 100, "settled_time": "2026-12-25T00:00:00Z", "fee_cost": "1.0000",
            }], "cursor": ""}
        if path.startswith("/markets?"):
            assert query.get("mve_filter") == ["exclude"]
            if not cursor:
                return {"markets": [{
                    "ticker": "KXNBAGAME-T1", "event_ticker": "KXNBA-E1", "title": "Home wins",
                    "status": "active", "yes_bid_dollars": "0.4000", "yes_ask_dollars": "0.4200",
                    "no_bid_dollars": "0.5800", "no_ask_dollars": "0.6000", "last_price_dollars": "0.4100",
                    "yes_bid_size_fp": "10.00", "close_time": "2026-12-27T00:00:00Z",
                }], "cursor": "market-2"}
            return {"markets": [{
                "ticker": "KXBTC-T2", "event_ticker": "KXBTC-E2", "title": "BTC threshold",
                "status": "active", "yes_bid_dollars": "40", "yes_ask_dollars": "0.6000",
                "last_price_dollars": None, "close_time": "not-a-date",
            }], "cursor": ""}
        if path.startswith("/markets/"):
            ticker = unquote(path.rsplit("/", 1)[-1])
            return {"market": {
                "ticker": ticker, "event_ticker": "DETAIL-E", "title": "detail " + ticker,
                "status": "active", "yes_bid_dollars": "0.5000", "yes_ask_dollars": "0.5200",
                "close_time": "2026-12-27T00:00:00Z",
            }}
        raise AssertionError(path)


def collect(fake=None, **kwargs):
    fake = fake or FakeClient()
    options = dict(page_size=1, max_pages=3, max_markets=10, portfolio_limit=1000,
                   max_portfolio_pages=3, max_held_details=10, request_delay_s=0, now=NOW)
    options.update(kwargs)
    return snap.collect_snapshot(fake, **options), fake


def test_collects_native_prices_paginated_positions_and_get_only_requests():
    result, fake = collect()
    assert result["authenticated"] is True
    assert result["orders_placed"] == 0
    assert result["markets"]["count"] == 2
    first = result["markets"]["rows"][0]
    assert first["yes_bid_dollars"] == "0.4000"
    assert first["mid_usd"] == "0.4100"
    assert first["seconds_to_close"] == 10800
    assert result["markets"]["rows"][1]["yes_bid_dollars"] == "40"
    assert any(w["type"] == "invalid_price" for w in result["warnings"])
    assert result["summary"]["current_event_position_count"] == 1
    assert result["summary"]["current_market_position_count"] == 2
    assert result["summary"]["current_event_exposure_dollars"] == "3.000000"
    assert result["summary"]["current_market_exposure_dollars"] == "15.500000"
    assert result["summary"]["traded_event_realized_pnl_dollars"] == "1.250000"
    assert result["summary"]["traded_market_realized_pnl_dollars"] == "0.750000"
    assert result["summary"]["resting_order_count"] == 1
    assert result["summary"]["settlement_count"] == 1
    assert result["summary"]["balance"]["status"] == "consistent"
    assert len(result["markets"]["position_details"]) == 2
    assert result["summary"]["collection_complete"] is True
    assert all(call["method"] == "GET" for call in fake.calls)
    assert not any(call["path"].startswith("/portfolio/events/orders") for call in fake.calls)
    assert any("mve_filter=exclude" in call["path"] for call in fake.calls)


def test_empty_event_page_does_not_hide_market_positions():
    result, _ = collect()
    current = result["portfolio"]["current_positions"]
    assert current["event_positions"][0]["event_ticker"] == "E2"
    assert {row["ticker"] for row in current["market_positions"]} == {"KXNBAGAME-T1", "KXBTC-T2"}


def test_balance_failure_does_not_prevent_public_market_collection():
    class Partial(FakeClient):
        def request(self, method, path, signed=True):
            if path == "/portfolio/balance":
                self.calls.append({"method": method, "path": path, "signed": signed})
                raise RuntimeError("demo unavailable")
            return super().request(method, path, signed=signed)

    result, _ = collect(Partial())
    assert result["authenticated"] is False
    assert result["markets"]["count"] == 2
    assert result["orders_placed"] == 0
    assert any(w["endpoint"] == "/portfolio/balance" for w in result["warnings"])


def test_issue_bodies_are_bounded_valid_jsonl_and_hide_account_ids():
    result, _ = collect()
    # Force multiple chunks to test fence closure and part labeling.
    template = result["markets"]["rows"][0]
    result["markets"]["rows"] = [dict(template, ticker=f"T{i}", title="x" * 300) for i in range(200)]
    bodies = snap.issue_bodies(result, mode="all")
    assert len(bodies) > 2
    encoded = "\n".join(bodies)
    assert "user-secret" not in encoded
    assert "client-1" not in encoded
    assert "order-1" not in encoded
    assert "order_id_sha256" in encoded
    assert "client_order_id_sha256" in encoded
    for body in bodies:
        assert len(body) <= 60000
        for block in re.findall(r"```jsonl\n(.*?)\n```", body, re.S):
            for line in block.splitlines():
                json.loads(line)
    json.dumps(result)


def test_order_history_and_empty_client_id_are_explicit():
    result, fake = collect(include_order_history=True)
    assert result["summary"]["executed_order_count"] == 0
    assert result["summary"]["canceled_order_count"] == 0
    assert any("status=executed" in call["path"] for call in fake.calls)
    assert any("status=canceled" in call["path"] for call in fake.calls)
    compact = snap._compact_order({"order_id": "o", "client_order_id": ""})
    assert compact["client_order_id_present"] is False
    assert "client_order_id_sha256" not in compact
    assert snap._hash_id("") is None


def test_subcent_balance_difference_is_review_flag_not_scale_error():
    result = snap._balance_summary({
        "balance": 100000, "balance_dollars": "1000.0069",
        "portfolio_value": 110000, "portfolio_value_dollars": "1100.0022",
    })
    assert result["status"] == "subcent_rounding_difference"
    assert result["balance_difference_dollars"] == "0.006900"
    assert result["portfolio_value_difference_dollars"] == "0.002200"


def test_summary_mode_is_bounded_and_includes_reconciliation_fields():
    result, _ = collect()
    bodies = snap.issue_bodies(result, mode="summary", row_limit=1)
    assert len(bodies) <= 12
    assert not any("open markets JSONL" in body for body in bodies)
    assert any("current market positions JSONL" in body for body in bodies)
    assert "Balance cents -> USD" in bodies[0]
    assert result["summary"]["market_quote_coverage"]["yes_bid_dollars_present"] == 2
    assert result["summary"]["get_only"] is True
    assert all(len(body) <= 60000 for body in bodies)


def test_unicode_jsonl_round_trip_uses_utf8_not_unicode_escapes():
    row = {"title": "Dennis Schröder: 3+ steals"}
    line = snap._compact_json(row)
    assert json.loads(line) == row
    assert "\\u00f6" not in line


def test_error_sanitization_removes_secrets_and_auth_material():
    error = snap._safe_error(RuntimeError("secret-key secret-pem -----BEGIN PRIVATE KEY-----"), ("secret-key", "secret-pem"))
    assert "secret-key" not in error["error"]
    assert "secret-pem" not in error["error"]
    assert "BEGIN PRIVATE KEY" not in error["error"]

"""Read/write host split (Kalshi REST read-host migration, 2026-12-24).

Kalshi moved ALL REST GET endpoints to a dedicated read host and the trading
host stopped accepting GETs on 2026-12-28 (410 read_endpoint_moved). These
tests pin the default routing (GET -> read host, writes -> trading host),
the legacy single-host behavior for explicit base_url, and the mutation
refusals. Fully offline via mock transports.
"""
from __future__ import annotations

import pytest

from savehumanity.config import (KALSHI_DEMO_READ_BASE_URL,
                                 KALSHI_DEMO_WRITE_BASE_URL)
from savehumanity.kalshi_client import KalshiClient, KalshiError, MockKalshiTransport


class _Capture:
    def __init__(self):
        self.calls = []

    def __call__(self, method, url, headers, body):
        self.calls.append((method, url))
        return 200, {}


def test_default_client_routes_get_to_read_host_and_post_to_trading_host():
    transport = _Capture()
    client = KalshiClient(transport=transport)
    client.request("GET", "/exchange/status", signed=False)
    client.place_order(ticker="KXTEST", action="buy", side="yes", count=1,
                       yes_price_cents=50, client_order_id="host-split-1")
    assert transport.calls[0] == ("GET", f"{KALSHI_DEMO_READ_BASE_URL}/exchange/status")
    assert transport.calls[1] == ("POST", f"{KALSHI_DEMO_WRITE_BASE_URL}/portfolio/events/orders")


def test_default_client_base_url_equals_trading_host_back_compat():
    client = KalshiClient()
    assert client.base_url == KALSHI_DEMO_WRITE_BASE_URL
    assert client.read_base_url == KALSHI_DEMO_READ_BASE_URL
    assert client.write_base_url == KALSHI_DEMO_WRITE_BASE_URL


def test_explicit_base_url_keeps_legacy_single_host_behavior():
    legacy = "https://demo-api.kalshi.co/trade-api/v2/"
    client = KalshiClient(base_url=legacy, transport=_Capture())
    assert client.read_base_url == client.write_base_url == legacy.rstrip("/")
    assert client.base_url == legacy.rstrip("/")
    transport = _Capture()
    client = KalshiClient(base_url=legacy, transport=transport)
    client.request("GET", "/exchange/status", signed=False)
    assert transport.calls[0][1] == legacy.rstrip("/") + "/exchange/status"


def test_explicit_read_and_write_overrides():
    client = KalshiClient(read_base_url=KALSHI_DEMO_READ_BASE_URL,
                          write_base_url="https://demo-api.kalshi.co/trade-api/v2",
                          transport=_Capture())
    assert client.read_base_url == KALSHI_DEMO_READ_BASE_URL
    assert client.write_base_url == "https://demo-api.kalshi.co/trade-api/v2"


def test_get_balance_routes_to_read_host_with_mock_transport():
    transport = MockKalshiTransport(balance_cents=42)
    client = KalshiClient(transport=transport)
    balance = client.get_balance()
    assert balance["balance"] == 42
    assert transport.calls[0][0] == "GET"
    assert transport.calls[0][1].startswith(KALSHI_DEMO_READ_BASE_URL)


def test_mutation_of_base_url_refuses_reads_and_writes():
    transport = _Capture()
    client = KalshiClient(transport=transport)
    client.base_url = "https://evil.invalid/trade-api/v2"
    with pytest.raises(KalshiError):
        client.get_balance()
    with pytest.raises(KalshiError):
        client.place_order(ticker="KXTEST", action="buy", side="yes", count=1,
                           yes_price_cents=50, client_order_id="must-not-send")
    assert transport.calls == []


def test_mutation_of_read_base_url_refuses_get():
    transport = _Capture()
    client = KalshiClient(transport=transport)
    client.read_base_url = "https://evil.invalid/trade-api/v2"
    with pytest.raises(KalshiError):
        client.get_balance()
    assert transport.calls == []


def test_read_host_provenance_prefix_used_for_markets_fallback():
    from savehumanity.kalshi_markets import KALSHI_DEMO_READ_BASE_URL as FALLBACK

    assert FALLBACK == KALSHI_DEMO_READ_BASE_URL

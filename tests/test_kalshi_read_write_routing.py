"""Regression tests for Kalshi's split REST read/write hosts (2026-12).

All tests use an in-process transport.  They pin the December 2026 API rule:
GETs (public and authenticated) use the demo read host; writes use the demo
trading host.  No network or real-money endpoint is contacted.
"""
from __future__ import annotations

import base64

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from savehumanity.config import (KALSHI_DEMO_READ_BASE_URLS,
                                 KALSHI_DEMO_WRITE_BASE_URLS)
from savehumanity.kalshi_client import KalshiClient, KalshiError
from savehumanity import settled_history__sh04453c81 as settled_history
from savehumanity.validation import DEMO_MARKET_URL_PREFIXES

READ = KALSHI_DEMO_READ_BASE_URLS[0]
WRITE = KALSHI_DEMO_WRITE_BASE_URLS[0]


class RoutingTransport:
    def __init__(self, status=200, payload=None):
        self.calls = []
        self.status = status
        self.payload = payload

    def __call__(self, method, url, headers, body):
        self.calls.append((method, url, headers, body))
        if self.status >= 400:
            return self.status, self.payload
        if method == "POST":
            return 201, {"order": {"order_id": "demo-order-1", "status": "resting"}}
        if url.endswith("/portfolio/balance"):
            return 200, {"balance": 100000}
        if "/markets" in url:
            return 200, {"markets": [], "cursor": ""}
        return 200, {}


def test_default_client_routes_every_get_to_read_and_order_to_write():
    transport = RoutingTransport()
    client = KalshiClient(transport=transport)
    assert client.read_base_url == READ
    assert client.write_base_url == WRITE

    client.exchange_status()
    client.get_markets()
    client.get_market("KXDEMO-1")
    client.get_events()
    client.get_balance()
    client.get_positions()
    client.get_orders()
    client.request("GET", "/portfolio/fills?limit=1")
    client.place_order(ticker="KXDEMO-1", action="buy", side="yes", count=1,
                       yes_price_cents=50, client_order_id="route-test")

    gets = [call for call in transport.calls if call[0] == "GET"]
    posts = [call for call in transport.calls if call[0] == "POST"]
    assert len(gets) == 8
    assert all(call[1].startswith(READ + "/") for call in gets)
    assert len(posts) == 1
    assert posts[0][1].startswith(WRITE + "/")
    assert not any(call[1].startswith(READ + "/") for call in posts)


def test_read_url_can_be_supplied_without_weakening_order_route():
    transport = RoutingTransport()
    client = KalshiClient(base_url=READ, transport=transport)
    assert client.base_url == READ
    assert client.read_base_url == READ
    assert client.write_base_url == WRITE
    client.get_balance()
    client.place_order(ticker="KXDEMO-1", action="buy", side="yes", count=1,
                       yes_price_cents=50, client_order_id="read-config-order")
    assert transport.calls[0][1].startswith(READ + "/")
    assert transport.calls[1][1].startswith(WRITE + "/")


def test_read_and_write_allowlists_are_enforced_independently():
    with pytest.raises(KalshiError):
        KalshiClient(read_base_url=WRITE, transport=RoutingTransport())
    with pytest.raises(KalshiError):
        KalshiClient(base_url=READ, read_base_url=WRITE,
                     transport=RoutingTransport())
    with pytest.raises(KalshiError):
        KalshiClient(base_url="https://external-api-read.demo.kalshi.co.evil.invalid/trade-api/v2")
    with pytest.raises(KalshiError):
        KalshiClient(base_url="https://api.kalshi.com/trade-api/v2")


def test_mutating_either_route_fails_closed_before_transport():
    transport = RoutingTransport()
    client = KalshiClient(transport=transport)
    client.read_base_url = WRITE
    with pytest.raises(KalshiError):
        client.get_balance()
    assert transport.calls == []

    client = KalshiClient(transport=transport)
    client.write_base_url = READ
    with pytest.raises(KalshiError):
        client.place_order(ticker="KXDEMO-1", action="buy", side="yes", count=1,
                           yes_price_cents=50, client_order_id="must-not-send")
    assert transport.calls == []


def test_read_endpoint_moved_is_structured_and_not_retried():
    transport = RoutingTransport(410, {"error": {
        "code": "read_endpoint_moved",
        "message": "Use https://external-api-read.demo.kalshi.co with the same request path.",
    }})
    client = KalshiClient(transport=transport)
    with pytest.raises(KalshiError) as exc:
        client.get_markets()
    assert exc.value.status == 410
    assert exc.value.payload["error"]["code"] == "read_endpoint_moved"
    assert "read endpoint moved" in str(exc.value)
    assert len(transport.calls) == 1


def test_signing_path_is_identical_on_read_and_write_hosts(monkeypatch):
    key = Ed25519PrivateKey.generate()
    pem = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ).decode()
    monkeypatch.setattr("savehumanity.kalshi_client.time.time", lambda: 1798500000.0)
    outputs = []
    for base in (READ, WRITE):
        transport = RoutingTransport()
        client = KalshiClient(key_id="demo-key", private_key_pem=pem,
                              base_url=base, transport=transport)
        client.get_balance() if base == READ else client.place_order(
            ticker="KXDEMO-1", action="buy", side="yes", count=1,
            yes_price_cents=50, client_order_id="signed-route")
        outputs.append(transport.calls[0])
    read_call, write_call = outputs
    # The signed message contains timestamp + method + full path, never host.
    read_message = (read_call[2]["KALSHI-ACCESS-TIMESTAMP"] + "GET"
                    + "/trade-api/v2/portfolio/balance").encode()
    write_message = (write_call[2]["KALSHI-ACCESS-TIMESTAMP"] + "POST"
                     + "/trade-api/v2/portfolio/events/orders").encode()
    key.public_key().verify(base64.b64decode(read_call[2]["KALSHI-ACCESS-SIGNATURE"]),
                            read_message)
    key.public_key().verify(base64.b64decode(write_call[2]["KALSHI-ACCESS-SIGNATURE"]),
                            write_message)


def test_settled_history_and_provenance_use_read_host():
    assert settled_history._demo_base() == READ
    assert READ + "/" in DEMO_MARKET_URL_PREFIXES
    assert WRITE + "/" in DEMO_MARKET_URL_PREFIXES  # legacy/shared provenance remains auditable


def test_legacy_auth_module_delegates_to_read_only_pipeline(monkeypatch, capsys):
    from savehumanity import auth_check
    calls = []

    def fake_run(*, mode):
        calls.append(mode)
        return {"mode": mode, "authenticated": False, "errors": ["not configured"]}

    monkeypatch.setattr(auth_check, "run_pipeline", fake_run)
    assert auth_check.main() == 2
    assert calls == ["auth-check"]
    assert '"authenticated": false' in capsys.readouterr().out

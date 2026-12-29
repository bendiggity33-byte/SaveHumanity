"""Regression tests for Kalshi's dedicated REST read host (DEMO only).

Kalshi moved every REST GET, including authenticated account reads, away from
its trading host in December 2026.  These tests use only in-memory transports;
they never contact the service or place a real-money order.
"""
from __future__ import annotations

import base64

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from savehumanity.config import Config
from savehumanity.db import connect
from savehumanity.kalshi_client import KalshiClient, KalshiError, MockKalshiTransport
from savehumanity.kalshi_markets import ingest_kalshi_markets
from savehumanity.validation import market_provenance

READ = "https://external-api-read.demo.kalshi.co/trade-api/v2"
TRADE = "https://external-api.demo.kalshi.co/trade-api/v2"
SHARED = "https://demo-api.kalshi.co/trade-api/v2"


class RecordingTransport:
    def __init__(self):
        self.calls = []

    def __call__(self, method, url, headers, body):
        self.calls.append((method, url, headers, body))
        if method == "GET":
            if "/markets" in url:
                return 200, {"markets": [], "cursor": ""}
            if "/events" in url:
                return 200, {"events": [], "cursor": ""}
            if "/portfolio/balance" in url:
                return 200, {"balance": 100000}
            if "/portfolio/positions" in url:
                return 200, {"positions": []}
            if "/portfolio/orders" in url:
                return 200, {"orders": []}
            return 200, {}
        return 201, {"order": {"order_id": "mock-order"}}


def test_every_rest_read_uses_read_host_and_order_uses_trade_host():
    transport = RecordingTransport()
    client = KalshiClient(transport=transport)
    client.exchange_status()
    client.get_markets()
    client.get_market("KXTEST-1")
    client.get_events()
    client.get_balance()
    client.get_positions()
    client.get_orders()
    client.place_order(ticker="KXTEST-1", action="buy", side="yes", count=1,
                       yes_price_cents=50, client_order_id="read-route-test")

    gets = [call for call in transport.calls if call[0] == "GET"]
    posts = [call for call in transport.calls if call[0] != "GET"]
    assert len(gets) == 7
    assert len(posts) == 1
    assert all(call[1].startswith(READ + "/") for call in gets)
    assert posts[0][1].startswith(TRADE + "/")


def test_read_host_configuration_still_routes_writes_to_trade_host():
    transport = RecordingTransport()
    client = KalshiClient(base_url=READ, transport=transport)
    client.get_balance()
    client.place_order(ticker="KXTEST-1", action="buy", side="yes", count=1,
                       yes_price_cents=50, client_order_id="read-config-test")
    assert transport.calls[0][1].startswith(READ + "/")
    assert transport.calls[1][1].startswith(TRADE + "/")


def test_read_and_write_role_tampering_fails_before_transport():
    transport = RecordingTransport()
    client = KalshiClient(transport=transport)
    client.trade_base_url = READ
    with pytest.raises(KalshiError):
        client.place_order(ticker="KXTEST-1", action="buy", side="yes", count=1,
                           yes_price_cents=50, client_order_id="must-not-send")
    assert transport.calls == []

    client = KalshiClient(transport=transport)
    client.read_base_url = TRADE
    with pytest.raises(KalshiError):
        client.get_balance()
    assert transport.calls == []


def test_read_endpoint_moved_falls_back_only_for_get():
    calls = []

    def transport(method, url, headers, body):
        calls.append((method, url))
        if url.startswith(SHARED):
            return 410, {"error_code": "read_endpoint_moved"}
        return 200, {"markets": [], "cursor": ""}

    client = KalshiClient(base_url=SHARED, read_base_url=SHARED, transport=transport)
    client.get_markets()
    assert [url for _, url in calls] == [SHARED + "/markets?limit=100&status=open",
                                         READ + "/markets?limit=100&status=open"]
    assert client.read_base_url == READ


def test_signed_read_keeps_full_signed_path_on_read_host():
    key = Ed25519PrivateKey.generate()
    pem = key.private_bytes(serialization.Encoding.PEM,
                            serialization.PrivateFormat.PKCS8,
                            serialization.NoEncryption()).decode()
    transport = RecordingTransport()
    client = KalshiClient(key_id="test-key", private_key_pem=pem,
                          transport=transport)
    client.get_balance()
    _, url, headers, _ = transport.calls[0]
    assert url.startswith(READ + "/")
    message = (headers["KALSHI-ACCESS-TIMESTAMP"] + "GET"
               + "/trade-api/v2/portfolio/balance").encode()
    key.public_key().verify(base64.b64decode(headers["KALSHI-ACCESS-SIGNATURE"]), message)


def test_parallel_active_clients_use_the_same_read_write_split():
    from savehumanity.arena_d6aa.config import Settings as ArenaSettings
    from savehumanity.arena_d6aa.kalshi_client import KalshiDemoClient as ArenaClient
    from sh_arena8804f45e.config import Settings as LegacySettings
    from sh_arena8804f45e.kalshi_client import KalshiDemoClient as LegacyClient

    arena = ArenaClient(ArenaSettings())
    assert arena._base_for_method("GET") == "https://external-api-read.demo.kalshi.co"
    assert arena._base_for_method("POST") == arena.base
    legacy = LegacyClient(LegacySettings())
    assert legacy._base_for_method("GET") == READ
    assert legacy._base_for_method("POST") == TRADE


def test_ingestion_records_read_host_and_passes_provenance(tmp_path):
    raw = {
        "ticker": "KXNBAGAME-TEST-READ",
        "event_ticker": "KXNBAGAME-TEST-READ-EVENT",
        "series_ticker": "KXNBAGAME",
        "title": "Home Team wins",
        "yes_bid_dollars": "0.40",
        "yes_ask_dollars": "0.42",
        "last_price_dollars": "0.41",
        "open_interest_fp": "500.00",
    }
    transport = MockKalshiTransport(markets={raw["ticker"]: raw})
    client = KalshiClient(transport=transport)
    conn = connect(tmp_path / "read-ingest.db")
    summary = {"errors": []}
    assert ingest_kalshi_markets(conn, client, Config(), summary) == 1
    ingestion = conn.execute(
        "SELECT source_url FROM ingestions WHERE kind='kalshi_demo_markets'").fetchone()
    assert ingestion["source_url"].startswith(READ + "/")
    market = conn.execute("SELECT * FROM markets WHERE ticker=?", (raw["ticker"],)).fetchone()
    ok, reasons = market_provenance(conn, dict(market))
    assert ok, reasons
    conn.close()


def test_arena_get_fallback_is_read_only_and_uses_dedicated_host(monkeypatch):
    """The parallel client must migrate only GETs, never order mutations."""
    import io
    import urllib.error
    import urllib.request

    from savehumanity.arena_d6aa.config import Settings
    from savehumanity.arena_d6aa.kalshi_client import KalshiDemoClient, KalshiError

    shared = "https://demo-api.kalshi.co"
    dedicated = "https://external-api-read.demo.kalshi.co"
    client = KalshiDemoClient(Settings(http_base=shared, read_http_base=shared))
    calls = []

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return b'{"markets": []}'

    def opener(req, timeout):
        calls.append(req.full_url)
        if req.full_url.startswith(shared):
            raise urllib.error.HTTPError(
                req.full_url, 410, "moved", {},
                io.BytesIO(b'{"error_code":"read_endpoint_moved"}'))
        return Response()

    monkeypatch.setattr(urllib.request, "urlopen", opener)
    result = client.request("GET", "/trade-api/v2/markets", signed=False)
    assert result == {"markets": []}
    assert calls == [shared + "/trade-api/v2/markets", dedicated + "/trade-api/v2/markets"]

    calls.clear()
    with pytest.raises(KalshiError) as exc:
        client.request("POST", "/trade-api/v2/portfolio/orders", body={}, signed=False)
    assert exc.value.status == 410
    # The fallback changed only the read base; the mutation anchor remains shared.
    assert calls == [shared + "/trade-api/v2/portfolio/orders"]

"""Kalshi demo read/trade host split (session shd41d9813, 2026-12-29).

Kalshi deprecated REST GETs on the demo trading host on 2026-12-28:
GETs must go to https://external-api-read.demo.kalshi.co/trade-api/v2
and POST/PUT/DELETE stay on https://external-api.demo.kalshi.co/trade-api/v2
(HTTP 410 `read_endpoint_moved` otherwise; paths/signing unchanged).
Source: https://docs.kalshi.com/getting_started/api_environments
"""
import pytest

from savehumanity.kalshi_client import (
    KalshiClient, KalshiError, MockKalshiTransport,
    resolve_read_base_url, resolve_trade_base_url,
)
from savehumanity.config import (
    KALSHI_DEMO_READ_BASE_URL, KALSHI_DEMO_TRADE_BASE_URL,
)

READ = "https://external-api-read.demo.kalshi.co/trade-api/v2"
TRADE = "https://external-api.demo.kalshi.co/trade-api/v2"
SHARED = "https://demo-api.kalshi.co/trade-api/v2"


def _client(base=TRADE):
    transport = MockKalshiTransport(markets={
        "T1": {"ticker": "T1", "yes_bid": "0.40", "yes_ask": "0.42"}})
    return KalshiClient(transport=transport, base_url=base), transport


@pytest.mark.parametrize("base", [TRADE, SHARED, READ])
def test_get_routes_to_read_host(base):
    client, transport = _client(base)
    client.get_balance()
    assert transport.calls[-1][1].startswith(READ + "/")


@pytest.mark.parametrize("base,expected", [
    (TRADE, TRADE), (READ, TRADE), (SHARED, SHARED),
])
def test_post_routes_to_trade_host(base, expected):
    # Writes stay on the configured trading host; a read-host-configured
    # client maps writes back to the trading host. The legacy shared
    # host accepts writes as-is (Kalshi docs: shared hosts serve both).
    client, transport = _client(base)
    client.place_order(ticker="T1", action="buy", side="yes", count=5,
                       yes_price_dollars="0.42", client_order_id="c1")
    assert transport.calls[-1][0] == "POST"
    assert transport.calls[-1][1].startswith(expected + "/")


def test_resolvers():
    assert resolve_read_base_url(TRADE) == READ
    assert resolve_read_base_url(SHARED) == READ
    assert resolve_read_base_url(READ) == READ
    assert resolve_trade_base_url(READ) == TRADE
    assert resolve_trade_base_url(TRADE) == TRADE
    assert resolve_trade_base_url(SHARED) == SHARED  # shared host writes
    assert KALSHI_DEMO_READ_BASE_URL == READ
    assert KALSHI_DEMO_TRADE_BASE_URL == TRADE


def test_read_host_client_still_exposes_trade_base():
    client, _ = _client(READ)
    assert client.base_url == TRADE
    assert client.read_base_url == READ


@pytest.mark.parametrize("bad", [
    "https://external-api-read.demo.kalshi.co.evil.invalid/trade-api/v2",
    "https://external-api-read.kalshi.com/trade-api/v2",  # production read host
    "http://external-api-read.demo.kalshi.co/trade-api/v2",
    "https://external-api-read.demo.kalshi.co@evil.invalid/trade-api/v2",
])
def test_lookalike_and_production_read_hosts_refused(bad):
    with pytest.raises(KalshiError):
        KalshiClient(base_url=bad)
    with pytest.raises(KalshiError):
        resolve_read_base_url(bad)


def test_mutated_read_base_url_fails_closed():
    client, _ = _client()
    client.read_base_url = "https://external-api-read.demo.kalshi.co.evil.invalid/trade-api/v2"
    with pytest.raises(KalshiError):
        client.get_balance()


def test_signing_path_unchanged_by_routing():
    # Signature covers timestamp+method+full path only (host-independent),
    # so the read-host routing must not change the signed message.
    client, transport = _client(SHARED)
    client._sign_path("/portfolio/balance")
    assert client._sign_path("/portfolio/balance") == "/trade-api/v2/portfolio/balance"


def test_arena_d6aa_read_routing():
    from savehumanity.arena_d6aa.config import read_demo_url, assert_demo_url
    assert read_demo_url("https://demo-api.kalshi.co") == \
        "https://external-api-read.demo.kalshi.co"
    assert read_demo_url("https://external-api.demo.kalshi.co") == \
        "https://external-api-read.demo.kalshi.co"
    assert read_demo_url("https://external-api-read.demo.kalshi.co") == \
        "https://external-api-read.demo.kalshi.co"
    with pytest.raises(ValueError):
        assert_demo_url("https://external-api-read.kalshi.com")

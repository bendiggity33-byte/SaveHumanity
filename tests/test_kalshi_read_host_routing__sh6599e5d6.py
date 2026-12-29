"""Kalshi demo read/write host split (2026-12-28 breaking change).

Evidence: GETs on https://external-api.demo.kalshi.co now return
HTTP 410 read_endpoint_moved ("Use https://external-api-read.demo.kalshi.co
with the same request path"); POSTs stay on the trading host.
Source: https://docs.kalshi.com/getting_started/api_environments

Routing contract: GET/HEAD -> read host, writes -> trading host, shared
host -> itself; lookalike/production mutation still fails closed with no
transport call; a stray 410 on a GET is resent once on the read host and
never on a write.
"""
import pytest

from savehumanity.config import (KALSHI_DEMO_READ_BASE_URL,
                                 KALSHI_DEMO_SHARED_BASE_URL,
                                 KALSHI_DEMO_TRADE_BASE_URL)
from savehumanity.kalshi_client import (KalshiClient, KalshiError,
                                        MockKalshiTransport,
                                        _assert_demo_base_url)


def _client(**kw):
    return KalshiClient(transport=MockKalshiTransport(
        markets={"T1": {"ticker": "T1"}}), **kw)


def test_default_routing_get_read_post_trade():
    c = _client()
    assert c.base_url == KALSHI_DEMO_TRADE_BASE_URL
    assert c.read_base_url == KALSHI_DEMO_READ_BASE_URL
    assert c.trade_base_url == KALSHI_DEMO_TRADE_BASE_URL
    c.get_balance()
    assert c.transport.calls[-1][1].startswith(KALSHI_DEMO_READ_BASE_URL + "/")
    c.place_order(ticker="T1", action="buy", side="yes", count=1,
                  yes_price_cents=50, client_order_id="rh-1")
    assert c.transport.calls[-1][1].startswith(KALSHI_DEMO_TRADE_BASE_URL + "/")


def test_shared_host_used_for_both():
    c = _client(base_url=KALSHI_DEMO_SHARED_BASE_URL)
    assert c.read_base_url == KALSHI_DEMO_SHARED_BASE_URL
    assert c.trade_base_url == KALSHI_DEMO_SHARED_BASE_URL
    c.get_balance()
    assert c.transport.calls[-1][1].startswith(KALSHI_DEMO_SHARED_BASE_URL + "/")


def test_read_configured_client_still_trades_on_trade_host():
    c = _client(base_url=KALSHI_DEMO_READ_BASE_URL)
    c.place_order(ticker="T1", action="buy", side="yes", count=1,
                  yes_price_cents=50, client_order_id="rh-2")
    assert c.transport.calls[-1][1].startswith(KALSHI_DEMO_TRADE_BASE_URL + "/")


@pytest.mark.parametrize("url", [
    "https://external-api-read.demo.kalshi.co/trade-api/v2",
    "https://external-api.demo.kalshi.co/trade-api/v2",
    "https://demo-api.kalshi.co/trade-api/v2",
])
def test_all_three_demo_bases_allowed(url):
    assert _assert_demo_base_url(url) == url


@pytest.mark.parametrize("url", [
    "https://external-api-read.kalshi.com/trade-api/v2",      # production read host
    "https://external-api-read.demo.kalshi.co.evil.invalid/trade-api/v2",
    "http://external-api-read.demo.kalshi.co/trade-api/v2",
])
def test_non_demo_read_hosts_refused(url):
    with pytest.raises(KalshiError):
        _assert_demo_base_url(url)


def test_mutated_base_url_still_fails_closed_without_transport():
    c = _client()
    c.base_url = "https://external-api-read.kalshi.com/trade-api/v2"
    with pytest.raises(KalshiError):
        c.get_balance()
    with pytest.raises(KalshiError):
        c.place_order(ticker="T1", action="buy", side="yes", count=1,
                      yes_price_cents=50, client_order_id="rh-3")
    assert c.transport.calls == []


def test_mutated_read_base_fails_closed():
    c = _client()
    c.read_base_url = "https://evil.invalid/trade-api/v2"
    with pytest.raises(KalshiError):
        c.get_balance()
    assert c.transport.calls == []


def test_410_read_endpoint_moved_get_falls_back_once(monkeypatch):
    """A GET somehow routed to the trading host gets exactly one resend
    on the read host (explicit read_base_url override pointing at trade)."""
    calls = []

    def transport(method, url, headers, body):
        calls.append(url)
        if "external-api-read" not in url:
            return 410, {"error": {"code": "read_endpoint_moved"}}
        return 200, {"balance": 7}

    c = KalshiClient(transport=transport, read_base_url=KALSHI_DEMO_TRADE_BASE_URL)
    assert c.get_balance() == {"balance": 7}
    assert len(calls) == 2
    assert calls[0].startswith(KALSHI_DEMO_TRADE_BASE_URL)
    assert calls[1].startswith(KALSHI_DEMO_READ_BASE_URL)


def test_410_on_post_is_never_rerouted_or_retried():
    calls = []

    def transport(method, url, headers, body):
        calls.append((method, url))
        return 410, {"error": {"code": "read_endpoint_moved"}}

    c = KalshiClient(transport=transport)
    with pytest.raises(KalshiError):
        c.place_order(ticker="T1", action="buy", side="yes", count=1,
                      yes_price_cents=50, client_order_id="rh-4")
    assert len(calls) == 1
    assert calls[0][1].startswith(KALSHI_DEMO_TRADE_BASE_URL)


def test_public_markets_read_goes_to_read_host():
    c = _client()
    c.get_markets(limit=1)
    assert c.transport.calls[-1][1].startswith(KALSHI_DEMO_READ_BASE_URL + "/markets")

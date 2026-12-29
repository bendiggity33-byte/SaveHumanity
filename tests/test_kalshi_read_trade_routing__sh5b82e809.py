"""Kalshi demo read/trade host split (session sh5b82e809).

Kalshi split demo REST on 2026-12-24: GETs belong on
external-api-read.demo.kalshi.co, writes on external-api.demo.kalshi.co,
and the trading host stopped accepting GETs on 2026-12-28 (HTTP 410
read_endpoint_moved — seen in pipeline_summary.json at the base commit,
which zeroed an entire collect cycle). Docs:
https://docs.kalshi.com/getting_started/api_environments

These tests pin method routing, the allowlist (production read host must
stay refused), mutation-safety, and that signing still covers only the
path (hostname is never signed, so routing cannot break signatures).
"""
import base64

import pytest

from savehumanity.config import (KALSHI_DEMO_BASE_URLS,
                                 KALSHI_DEMO_READ_BASE_URLS,
                                 KALSHI_DEMO_TRADE_BASE_URLS)
from savehumanity.kalshi_client import (KalshiError, KalshiClient,
                                        MockKalshiTransport,
                                        _assert_demo_base_url)

READ = KALSHI_DEMO_READ_BASE_URLS[0]
TRADE = KALSHI_DEMO_TRADE_BASE_URLS[0]
SHARED = "https://demo-api.kalshi.co/trade-api/v2"


def _client(**kw):
    kw.setdefault("transport", MockKalshiTransport(
        markets={"KXTEST-1": {"ticker": "KXTEST-1"}}))
    return KalshiClient(**kw)


def test_default_client_gets_go_to_read_host():
    c = _client()
    assert c.exchange_status() == {"exchange_open": True, "mock": True}
    method, url, _h, _b = c.transport.calls[-1]
    assert method == "GET"
    assert url.startswith(READ + "/exchange/status")


def test_default_client_posts_go_to_trade_host():
    c = _client()
    c.place_order(ticker="KXTEST-1", action="buy", side="yes", count=1,
                  yes_price_cents=50, client_order_id="route-test-1")
    method, url, _h, _b = c.transport.calls[-1]
    assert method == "POST"
    assert url.startswith(TRADE + "/portfolio/events/orders")


def test_balance_read_routes_to_read_host():
    c = _client()
    out = c.get_balance()
    assert out["balance"] == 100_000
    assert c.transport.calls[-1][1].startswith(READ + "/portfolio/balance")


def test_shared_host_used_for_both_families():
    c = _client(base_url=SHARED)
    c.exchange_status()
    c.place_order(ticker="KXTEST-1", action="buy", side="yes", count=1,
                  yes_price_cents=50, client_order_id="route-shared-1")
    urls = [call[1] for call in c.transport.calls]
    assert all(u.startswith(SHARED + "/") for u in urls)


def test_explicit_trade_base_still_routes_gets_to_read_counterpart():
    c = _client(base_url=TRADE)
    c.get_markets()
    assert c.transport.calls[-1][1].startswith(READ + "/markets")


def test_explicit_read_base_still_routes_posts_to_trade_counterpart():
    c = _client(base_url=READ)
    c.place_order(ticker="KXTEST-1", action="buy", side="no", count=1,
                  yes_price_cents=50, client_order_id="route-read-1")
    assert c.transport.calls[-1][1].startswith(TRADE + "/portfolio/events/orders")


def test_read_host_allowlisted_production_read_host_refused():
    assert _assert_demo_base_url(READ) == READ
    assert _assert_demo_base_url(TRADE) == TRADE
    for bad in ("https://external-api-read.kalshi.com/trade-api/v2",
                "https://external-api-read.demo.kalshi.co.evil.invalid/trade-api/v2",
                "https://external-api-read.demo.kalshi.co@evil.invalid/trade-api/v2",
                "http://external-api-read.demo.kalshi.co/trade-api/v2"):
        with pytest.raises(KalshiError):
            _assert_demo_base_url(bad)


def test_mutated_read_base_fails_closed():
    c = _client()
    c.read_base_url = "https://external-api-read.demo.kalshi.co.evil.invalid/trade-api/v2"
    with pytest.raises(KalshiError):
        c.get_balance()
    assert not c.transport.calls


def test_mutated_anchor_base_fails_closed_on_order():
    c = _client()
    c.base_url = "https://demo-api.kalshi.co.evil.invalid/trade-api/v2"
    with pytest.raises(KalshiError):
        c.place_order(ticker="KXTEST-1", action="buy", side="yes", count=1,
                      yes_price_cents=50, client_order_id="must-not-send")
    assert not c.transport.calls


def test_signing_message_unchanged_by_host_routing():
    """Kalshi signs timestamp+method+full path; hostname never enters the
    message, so read/trade routing must not alter signed payloads."""
    seen = {}

    def signer(msg: bytes) -> str:
        seen["msg"] = msg.decode()
        return base64.b64encode(b"x" * 64).decode()

    c = _client(key_id="KEYID")
    c._signer = signer
    c.get_balance()
    ts = c.transport.calls[-1][2]["KALSHI-ACCESS-TIMESTAMP"]
    assert seen["msg"] == f"{ts}GET/trade-api/v2/portfolio/balance"
    assert c.transport.calls[-1][1].startswith(READ)


def test_410_read_endpoint_moved_surfaces_as_kalshi_error():
    def transport(method, url, headers, body):
        return 410, {"error": {"code": "read_endpoint_moved",
                               "message": "Use the read host"}}

    c = KalshiClient(transport=transport)
    with pytest.raises(KalshiError) as exc:
        c.exchange_status()
    assert exc.value.status == 410


def test_config_union_order_read_first():
    assert KALSHI_DEMO_BASE_URLS[0] == READ
    assert set(KALSHI_DEMO_BASE_URLS) == {READ, TRADE, SHARED}

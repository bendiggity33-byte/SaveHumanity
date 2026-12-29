"""Session sh73ffd36c: Kalshi HTTP 410 read_endpoint_moved fix.

Evidence: canonical cycle 2026-12-29T02:29Z (pipeline_summary.json) failed
GET /exchange/status and GET /markets with HTTP 410
{"code":"read_endpoint_moved","message":"Use
https://external-api-read.demo.kalshi.co with the same request path."}
Live probe same day: GET external-api-read.../exchange/status -> 200.
Contract under test:
  * public market-data GETs route to the read host;
  * signed portfolio GETs stay on the trade host, but a 410 there retries
    once on the read host (same signed path);
  * POST orders NEVER go to the read host and refuse a read-host base;
  * lookalike/production hosts still fail closed.
"""
import pytest

from savehumanity.config import KALSHI_DEMO_READ_BASE_URLS, KALSHI_DEMO_TRADE_BASE_URLS
from savehumanity.kalshi_client import (KalshiClient, KalshiError,
                                        MockKalshiTransport,
                                        _assert_demo_base_url)

READ = KALSHI_DEMO_READ_BASE_URLS[0]
TRADE = KALSHI_DEMO_TRADE_BASE_URLS[0]


def _client(transport=None, **kw):
    return KalshiClient(transport=transport or MockKalshiTransport(), **kw)


def test_public_gets_route_to_read_host():
    c = _client()
    c.exchange_status()
    c.get_markets(limit=5)
    hosts = [url.split("/trade-api/v2")[0] + "/trade-api/v2"
             for _, url, _, _ in c.transport.calls]
    assert hosts == [READ, READ]
    # /events and /series share the prefix rule (unit-level; mock has no /events)
    assert c._route_base("GET", "/events?limit=5") == READ
    assert c._route_base("GET", "/series/KXBTC") == READ
    assert c._route_base("POST", "/markets") == TRADE


def test_portfolio_gets_stay_on_trade_host():
    c = _client()
    c.get_balance()
    c.get_orders()  # mock implements /portfolio/orders (not /positions)
    hosts = [url.split("/trade-api/v2")[0] + "/trade-api/v2"
             for _, url, _, _ in c.transport.calls]
    assert hosts == [TRADE, TRADE]


def test_order_post_stays_on_trade_host():
    c = _client()
    c.place_order(ticker="KXTEST-1", action="buy", side="yes", count=1,
                  yes_price_dollars="0.50", client_order_id="t-1")
    method, url, _, _ = c.transport.calls[-1]
    assert method == "POST" and url.startswith(TRADE + "/portfolio/events/orders")


class _MovedTransport:
    """Trade host answers 410 read_endpoint_moved; read host answers 200."""

    def __init__(self):
        self.calls = []

    def __call__(self, method, url, headers, body):
        self.calls.append((method, url))
        if url.startswith(READ):
            return 200, {"ok": True, "host": "read"}
        return 410, {"error": {"code": "read_endpoint_moved",
                               "message": f"Use {READ} with the same request path."}}


def test_410_on_portfolio_get_retries_once_on_read_host():
    tr = _MovedTransport()
    c = KalshiClient(transport=tr)
    out = c.get_balance()  # normally trade-host; 410 must reroute, not fail
    assert out == {"ok": True, "host": "read"}
    assert [u.split("/trade-api/v2")[0] + "/trade-api/v2" for _, u in tr.calls] == [TRADE, READ]
    assert c._read_redirects == 1


def test_410_never_reroutes_post_orders():
    tr = _MovedTransport()
    c = KalshiClient(transport=tr)
    with pytest.raises(KalshiError) as ei:
        c.place_order(ticker="KXTEST-1", action="buy", side="yes", count=1,
                      yes_price_dollars="0.50", client_order_id="t-2")
    assert ei.value.status == 410
    assert len(tr.calls) == 1 and tr.calls[0][1].startswith(TRADE)


def test_read_host_base_refused_for_trading():
    with pytest.raises(KalshiError):
        _assert_demo_base_url(READ, for_trading=True)
    c = KalshiClient(base_url=READ, transport=MockKalshiTransport())
    with pytest.raises(KalshiError):
        c.place_order(ticker="KXTEST-1", action="buy", side="yes", count=1,
                      yes_price_dollars="0.50", client_order_id="t-3")
    assert c.transport.calls == []  # nothing was sent anywhere


@pytest.mark.parametrize("url", [
    "https://external-api.kalshi.com/trade-api/v2",
    "https://api.kalshi.com/trade-api/v2",
    "https://external-api-read.demo.kalshi.co.evil.example/trade-api/v2",
    "http://external-api-read.demo.kalshi.co/trade-api/v2",
    "https://external-api-read.demo.kalshi.co/trade-api/v2?x=1",
])
def test_non_allowlisted_hosts_fail_closed(url):
    with pytest.raises(KalshiError):
        _assert_demo_base_url(url)


def test_read_base_derivation_and_explicit_override():
    c = _client()
    assert (c.base_url, c.read_base_url) == (TRADE, READ)
    c2 = KalshiClient(base_url="https://demo-api.kalshi.co/trade-api/v2",
                      transport=MockKalshiTransport())
    assert c2.read_base_url == READ  # only one known read host

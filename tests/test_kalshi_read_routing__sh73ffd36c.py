"""Session sh73ffd36c: Kalshi HTTP 410 read_endpoint_moved — MERGE NOTE.

History: this session first fixed the 410 with public-GETs-to-read +
portfolio-GETs-stay-on-trade + 410-retry semantics. In parallel, session
sh5b82e809 implemented the same migration more completely (ALL GETs to the
read host, writes to the derived trading host, shared-host pair) and it
merged to main first via PR #330, live-verified by subsequent cycles.
This branch's merge therefore ADOPTS the sh5b82e809 client/config
verbatim; this file now pins (a) the merged routing contract from the
sh73ffd36c side (balance reads, shared host, production-read refusal),
(b) the standalone auth_check entry point this session repaired, and
(c) the KalshiDemoClient legacy alias.
"""
import pytest

from savehumanity.config import (KALSHI_DEMO_READ_BASE_URLS,
                                 KALSHI_DEMO_TRADE_BASE_URLS)
from savehumanity.kalshi_client import (KalshiClient, KalshiDemoClient,
                                        KalshiError, MockKalshiTransport,
                                        _assert_demo_base_url)

READ = KALSHI_DEMO_READ_BASE_URLS[0]
TRADE = KALSHI_DEMO_TRADE_BASE_URLS[0]
SHARED = "https://demo-api.kalshi.co/trade-api/v2"


def _client(**kw):
    kw.setdefault("transport", MockKalshiTransport(
        markets={"KXTEST-1": {"ticker": "KXTEST-1"}}))
    return KalshiClient(**kw)


def test_all_gets_route_to_read_host_incl_balance():
    c = _client()
    c.exchange_status()
    c.get_markets(limit=5)
    c.get_balance()  # authenticated account read: read host (410 evidence)
    hosts = [u.split("/trade-api/v2")[0] + "/trade-api/v2"
             for _, u, _, _ in c.transport.calls]
    assert hosts == [READ, READ, READ]


def test_orders_route_to_trade_host_never_read():
    c = _client()
    c.place_order(ticker="KXTEST-1", action="buy", side="yes", count=1,
                  yes_price_dollars="0.50", client_order_id="sh73-order-1")
    method, url, _, _ = c.transport.calls[-1]
    assert method == "POST" and url.startswith(TRADE + "/portfolio/events/orders")
    # Even a read-anchored client derives the trading counterpart for writes.
    c2 = _client(base_url=READ)
    c2.place_order(ticker="KXTEST-1", action="buy", side="yes", count=1,
                   yes_price_dollars="0.50", client_order_id="sh73-order-2")
    assert c2.transport.calls[-1][1].startswith(TRADE + "/")


def test_shared_host_serves_both_families():
    c = _client(base_url=SHARED)
    c.get_balance()
    c.place_order(ticker="KXTEST-1", action="buy", side="yes", count=1,
                  yes_price_cents=50, client_order_id="sh73-shared-1")
    assert all(u.startswith(SHARED + "/") for _, u, _, _ in c.transport.calls)


@pytest.mark.parametrize("url", [
    "https://external-api.kalshi.com/trade-api/v2",
    "https://api.kalshi.com/trade-api/v2",
    "https://external-api-read.kalshi.com/trade-api/v2",  # production read host
    "https://external-api-read.demo.kalshi.co.evil.example/trade-api/v2",
    "http://external-api-read.demo.kalshi.co/trade-api/v2",
    "https://external-api-read.demo.kalshi.co/trade-api/v2?x=1",
])
def test_non_allowlisted_hosts_fail_closed(url):
    with pytest.raises(KalshiError):
        _assert_demo_base_url(url)


def test_mutated_bases_fail_closed():
    c = _client()
    c.read_base_url = "https://external-api-read.demo.kalshi.co.evil.invalid/trade-api/v2"
    with pytest.raises(KalshiError):
        c.get_balance()
    assert not c.transport.calls


def test_legacy_alias_is_canonical_client():
    assert KalshiDemoClient is KalshiClient


def test_standalone_auth_check_no_credentials_exits_2(monkeypatch, capsys):
    monkeypatch.delenv("KALSHI_KEY_ID", raising=False)
    monkeypatch.delenv("KALSHI_PRIVATE_KEY", raising=False)
    from savehumanity.auth_check import main
    assert main() == 2
    assert "NO_CREDENTIALS" in capsys.readouterr().out

"""Demo-only safety invariants not pinned elsewhere.

Session: arena/322a3fd6-savehumanity (claim #367). Complements
tests/test_canonical_safety_66858f31.py (URL allowlist basics, anchor-base
mutation) by pinning the remaining layers of the demo-only boundary:

* the real-money flag is False and cannot be enabled via environment
  variables (``Config.from_env`` exposes no such switch);
* the ``place_order`` two-key gate (project flag AND per-client opt-in)
  refuses before any transport call;
* every configured REST/WebSocket host is a demo host;
* production hosts and malformed base URLs are refused at construction;
* per-request revalidation also covers mutated read/trade base URLs,
  not just the anchor ``base_url``.

Offline only: mock transport, no network, no credentials are read.
"""
from __future__ import annotations

from urllib.parse import urlparse

import pytest

from savehumanity import config as config_module
from savehumanity.config import (KALSHI_DEMO_BASE_URLS,
                                 KALSHI_DEMO_READ_BASE_URLS,
                                 KALSHI_DEMO_SHARED_BASE_URLS,
                                 KALSHI_DEMO_TRADE_BASE_URLS,
                                 KALSHI_DEMO_WS_URLS, Config)
from savehumanity.kalshi_client import (KalshiClient, KalshiError,
                                        MockKalshiTransport)


def test_real_money_flag_is_false_and_env_cannot_enable_it(monkeypatch):
    assert config_module.ALLOW_REAL_MONEY is False
    for name in ("SH_ALLOW_REAL_MONEY", "ALLOW_REAL_MONEY",
                 "KALSHI_ALLOW_LIVE_TRADING", "SH_ALLOW_LIVE_TRADING"):
        monkeypatch.setenv(name, "1")
    cfg = Config.from_env()
    assert config_module.ALLOW_REAL_MONEY is False
    # Config carries no real-money switch at all, env-driven or otherwise.
    assert getattr(cfg, "allow_real_money", False) is False
    assert getattr(cfg, "allow_live_trading", False) is False


def test_place_order_two_key_gate_blocks_before_transport(monkeypatch):
    monkeypatch.setattr("savehumanity.kalshi_client.ALLOW_REAL_MONEY", True)
    transport = MockKalshiTransport()
    locked = KalshiClient(transport=transport)  # allow_live_trading=False
    with pytest.raises(KalshiError):
        locked.place_order(ticker="KXTEST", action="buy", side="yes", count=1,
                           yes_price_cents=50,
                           client_order_id="gate-must-not-send")
    assert transport.calls == []
    # Second key present (explicit per-instance opt-in): the demo mock
    # accepts, proving the refusal above came from the gate, not the mock.
    unlocked = KalshiClient(transport=transport, allow_live_trading=True)
    resp = unlocked.place_order(ticker="KXTEST", action="buy", side="yes",
                                count=1, yes_price_cents=50,
                                client_order_id="gate-demo-ok")
    assert resp["order"]["client_order_id"] == "gate-demo-ok"
    assert [call[0] for call in transport.calls] == ["POST"]


def test_all_configured_hosts_are_demo_only():
    rest = (KALSHI_DEMO_READ_BASE_URLS + KALSHI_DEMO_TRADE_BASE_URLS
            + KALSHI_DEMO_SHARED_BASE_URLS + KALSHI_DEMO_BASE_URLS)
    assert rest and KALSHI_DEMO_WS_URLS
    for url in rest:
        parsed = urlparse(url)
        assert parsed.scheme == "https"
        assert parsed.hostname is not None
        assert parsed.hostname.endswith(".kalshi.co")
        assert "demo" in parsed.hostname
        assert not parsed.hostname.endswith(".kalshi.com")
    for url in KALSHI_DEMO_WS_URLS:
        parsed = urlparse(url)
        assert parsed.scheme == "wss"
        assert parsed.hostname is not None
        assert parsed.hostname.endswith(".kalshi.co")
        assert "demo" in parsed.hostname


@pytest.mark.parametrize("url", [
    "https://external-api-read.kalshi.com/trade-api/v2",  # production read host
    "https://api.kalshi.com/trade-api/v2",                # production API host
    "https://demo-api.kalshi.co/trade-api/v2#fragment",
    "https://demo-api.kalshi.co/trade-api/v2/../orders",
    "wss://demo-api.kalshi.co/trade-api/v2",              # WS scheme != REST base
])
def test_client_rejects_prod_and_malformed_bases(url):
    with pytest.raises(KalshiError):
        KalshiClient(base_url=url, transport=MockKalshiTransport(),
                     allow_live_trading=True)


def test_mutated_read_or_trade_base_is_revalidated_per_request():
    transport = MockKalshiTransport()
    reader = KalshiClient(transport=transport)
    reader.read_base_url = "https://external-api-read.kalshi.com/trade-api/v2"
    with pytest.raises(KalshiError):
        reader.get_balance()
    assert transport.calls == []

    writer = KalshiClient(transport=transport)
    writer.trade_base_url = "https://api.kalshi.com/trade-api/v2"
    with pytest.raises(KalshiError):
        writer.place_order(ticker="KXTEST", action="buy", side="yes", count=1,
                           yes_price_cents=50,
                           client_order_id="mutated-trade-base")
    assert transport.calls == []

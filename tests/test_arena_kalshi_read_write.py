"""Offline regression tests for the alternate arena Kalshi client."""
from __future__ import annotations

import json

import pytest

from savehumanity.arena_d6aa.config import Settings, assert_demo_url
from savehumanity.arena_d6aa.kalshi_client import KalshiDemoClient

READ = "https://external-api-read.demo.kalshi.co"
WRITE = "https://external-api.demo.kalshi.co"


class _Response:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return b"{}"


def test_alternate_client_routes_reads_and_writes_to_distinct_hosts(monkeypatch):
    calls = []

    def fake_urlopen(req, timeout):
        calls.append(req)
        return _Response()

    monkeypatch.setattr("savehumanity.arena_d6aa.kalshi_client.urllib.request.urlopen", fake_urlopen)
    client = KalshiDemoClient(Settings(http_base=WRITE, read_http_base=READ))
    client.request("GET", "/trade-api/v2/markets", signed=False)
    client.request("POST", "/trade-api/v2/portfolio/events/orders", body={}, signed=False)
    assert calls[0].full_url == READ + "/trade-api/v2/markets"
    assert calls[1].full_url == WRITE + "/trade-api/v2/portfolio/events/orders"


def test_alternate_client_v2_no_price_is_converted_to_yes_scale(monkeypatch):
    client = KalshiDemoClient(Settings(http_base=WRITE, read_http_base=READ))
    seen = {}

    def fake_request(method, path, params=None, body=None, signed=True):
        seen.update(method=method, path=path, body=body)
        return {"order": {"order_id": "demo-1"}}

    monkeypatch.setattr(client, "request", fake_request)
    client.place_order(ticker="KXDEMO", side="no", action="buy", count=2,
                       no_price_cents=40, idempotency_key="stable-key")
    assert seen["method"] == "POST"
    assert seen["path"] == "/trade-api/v2/portfolio/events/orders"
    assert seen["body"]["side"] == "ask"
    assert seen["body"]["price"] == "0.6000"
    assert seen["body"]["count"] == "2.00"
    assert seen["body"]["client_order_id"] == KalshiDemoClient.client_order_id("stable-key")


def test_alternate_url_guard_rejects_lookalikes_and_normalizes_full_base():
    assert assert_demo_url(WRITE + "/trade-api/v2") == WRITE
    assert assert_demo_url(READ + "/trade-api/v2") == READ
    for bad in (WRITE + ".evil.invalid", "https://demo-api.kalshi.co@evil.invalid",
                "http://demo-api.kalshi.co", "https://api.kalshi.com"):
        with pytest.raises(ValueError):
            assert_demo_url(bad)


def test_settings_read_url_does_not_become_write_destination(monkeypatch):
    monkeypatch.setenv("KALSHI_DEMO_BASE", READ + "/trade-api/v2")
    monkeypatch.delenv("KALSHI_DEMO_READ_BASE", raising=False)
    settings = Settings.from_env()
    assert settings.read_http_base == READ
    assert settings.http_base == WRITE

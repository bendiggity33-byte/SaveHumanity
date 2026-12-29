"""Regression tests for Kalshi demo split REST read/write routing.

Official routing (docs.kalshi.com/getting_started/api_environments, checked
2026-12-29): all REST GETs, public or signed, use
``external-api-read.demo.kalshi.co``; mutations use
``external-api.demo.kalshi.co``.  The shared ``demo-api`` host remains an
explicit compatibility option.  These tests use an in-memory transport only.
"""
from __future__ import annotations

import io
import json
import urllib.error

import pytest

from savehumanity import auth_check
from savehumanity.config import Config, KALSHI_DEMO_ALL_BASE_URLS
from savehumanity.db import connect
from savehumanity.kalshi_markets import ingest_kalshi_markets
from savehumanity.validation import market_provenance
from savehumanity.kalshi_client import (
    KalshiClient,
    KalshiError,
    _assert_demo_base_url,
    _assert_demo_write_base_url,
    is_read_endpoint_moved,
)

READ = "https://external-api-read.demo.kalshi.co/trade-api/v2"
WRITE = "https://external-api.demo.kalshi.co/trade-api/v2"
SHARED = "https://demo-api.kalshi.co/trade-api/v2"


def signer(msg):
    return "c2lnbmF0dXJl"


def make_client(calls, *, base_url=None, **kwargs):
    def transport(method, url, headers, body):
        calls.append({"method": method, "url": url, "headers": headers, "body": body})
        return 200, {"ok": True, "balance": 12345}
    client = KalshiClient(
        key_id="test-key-id", base_url=base_url,
        transport=transport, **kwargs,
    )
    client._signer = signer
    return client


def test_default_gets_use_dedicated_read_host_and_writes_use_trading_host():
    calls = []
    client = make_client(calls)
    signed_messages = []
    client._signer = lambda msg: signed_messages.append(msg) or "signature"
    client.get_markets(limit=7, cursor="a b&c")
    client.get_balance()
    client.get_positions()
    client.get_orders(status="executed")
    client.get_fills(limit=5, cursor="c/+= ")
    client.place_order(ticker="NBA-TEST", action="buy", side="yes", count=1,
                       yes_price_cents=50, client_order_id="det-order")
    assert [c["method"] for c in calls] == ["GET"] * 5 + ["POST"]
    assert all(c["url"].startswith(READ + "/") for c in calls[:5])
    assert calls[0]["url"].endswith("/markets?limit=7&status=open&cursor=a%20b%26c")
    assert calls[4]["url"].endswith("/portfolio/fills?limit=5&cursor=c%2F%2B%3D%20")
    assert calls[-1]["url"] == WRITE + "/portfolio/events/orders"
    # Signing covers the full /trade-api/v2 path, but not the hostname/query.
    first_signed = calls[1]
    timestamp = first_signed["headers"]["KALSHI-ACCESS-TIMESTAMP"]
    assert signed_messages[0] == (
        f"{timestamp}GET/trade-api/v2/portfolio/balance".encode()
    )
    assert signed_messages[-1].endswith(b"POST/trade-api/v2/portfolio/events/orders")
    assert all(b"?" not in message for message in signed_messages)


def test_public_gets_are_unsigned_and_keep_query_parameters():
    calls = []
    client = KalshiClient(transport=lambda *args: calls.append(args) or (200, {}))
    client.get_markets(limit=3, status="closed", series_ticker="NBA")
    method, url, headers, body = calls[0]
    assert method == "GET"
    assert url == READ + "/markets?limit=3&status=closed&series_ticker=NBA"
    assert "KALSHI-ACCESS-SIGNATURE" not in headers
    assert body is None


def test_read_host_is_never_used_for_mutations_even_when_base_url_is_read_host():
    calls = []
    client = make_client(calls, base_url=READ)
    with pytest.raises(KalshiError):
        _assert_demo_write_base_url(READ)
    client.place_order(ticker="T", action="buy", side="yes", count=1,
                       yes_price_cents=50, client_order_id="still-safe")
    assert calls[0]["url"].startswith(WRITE + "/")


def test_explicit_shared_host_compatibility_still_works():
    calls = []
    client = make_client(calls, base_url=SHARED, read_base_url=SHARED,
                         write_base_url=SHARED)
    client.exchange_status()
    client.place_order(ticker="T", action="buy", side="yes", count=1,
                       yes_price_cents=50, client_order_id="shared-order")
    assert [c["url"] for c in calls] == [
        SHARED + "/exchange/status", SHARED + "/portfolio/events/orders"
    ]


def test_non_demo_and_credentials_in_urls_are_rejected():
    for url in (
        "https://api.kalshi.com/trade-api/v2",
        "https://external-api-read.demo.kalshi.co.evil.example/trade-api/v2",
        "http://external-api-read.demo.kalshi.co/trade-api/v2",
        "https://user:pass@external-api-read.demo.kalshi.co/trade-api/v2",
        "https://external-api-read.demo.kalshi.co/other/v2",
        "https://external-api-read.demo.kalshi.co/trade-api/v2?cursor=x",
    ):
        with pytest.raises(KalshiError):
            _assert_demo_base_url(url)


def test_mutating_base_url_after_construction_cannot_bypass_demo_guard():
    client = KalshiClient(transport=lambda *args: (200, {}))
    client.base_url = "https://api.kalshi.com/trade-api/v2"
    with pytest.raises(KalshiError):
        client.request("GET", "/exchange/status", signed=False)
    client.base_url = WRITE
    client.read_base_url = "https://api.kalshi.com/trade-api/v2"
    with pytest.raises(KalshiError):
        client.get_balance()


def test_read_host_410_migrates_once_without_retrying_writes():
    calls = []

    def transport(method, url, headers, body):
        calls.append((method, url))
        if len(calls) == 1:
            return 410, {"error": {"code": "read_endpoint_moved"}}
        return 200, {"balance": 0}

    client = KalshiClient(transport=transport, read_base_url=SHARED)
    client.get_balance()
    assert calls == [
        ("GET", SHARED + "/portfolio/balance"),
        ("GET", READ + "/portfolio/balance"),
    ]


def test_read_moved_failure_does_not_cause_post_retry():
    calls = []

    def transport(method, url, headers, body):
        calls.append((method, url))
        return 410, {"error": {"code": "read_endpoint_moved"}}

    client = KalshiClient(transport=transport)
    with pytest.raises(KalshiError):
        client.place_order(ticker="T", action="buy", side="yes", count=1,
                           yes_price_cents=50, client_order_id="no-retry")
    assert len(calls) == 1


def test_read_moved_detection_is_specific():
    assert is_read_endpoint_moved(410, {"error": {"code": "read_endpoint_moved"}})
    assert not is_read_endpoint_moved(410, {"error": {"code": "other"}})
    assert not is_read_endpoint_moved(429, {"error": {"code": "read_endpoint_moved"}})


def test_all_configured_hosts_have_the_v2_prefix():
    for url in KALSHI_DEMO_ALL_BASE_URLS:
        assert url.endswith("/trade-api/v2")


def test_auth_probe_without_secrets_makes_no_request(tmp_path):
    def factory(**kwargs):
        raise AssertionError("client must not be constructed without credentials")
    result = auth_check.probe(key_id="", private_key_pem="", client_factory=factory)
    assert result["authenticated"] is False
    assert result["secrets_present"] is False
    assert result["orders_placed"] == 0


def test_auth_probe_uses_canonical_client_and_redacts_account_values_and_secrets():
    captured = {}

    class FakeClient:
        def __init__(self, **kwargs):
            captured.update(kwargs)

        def get_balance(self):
            return {"balance": 987654, "private_note": "do-not-log"}

        def get_positions(self):
            return {"positions": [{"ticker": "private"}]}

        def exchange_status(self):
            return {"exchange_open": True}

    result = auth_check.probe(key_id="secret-key-id", private_key_pem="secret-pem",
                              client_factory=FakeClient)
    assert captured["key_id"] == "secret-key-id"
    assert result["authenticated"] is True
    assert result["orders_placed"] == 0
    rendered = json.dumps(result)
    assert "987654" not in rendered
    assert "private_note" not in rendered
    assert "secret-key-id" not in rendered
    assert "secret-pem" not in rendered
    assert result["balance_payload_keys"] == ["balance"]


def test_market_ingestion_records_the_actual_read_host_for_provenance(tmp_path):
    raw = {
        "ticker": "KXNBAGAME-TEST", "event_ticker": "KXNBAGAME-TEST-EVENT",
        "series_ticker": "KXNBAGAME", "title": "Home Team wins",
        "yes_bid_dollars": "0.5600", "yes_ask_dollars": "0.6000",
        "last_price_dollars": "0.5800", "open_interest_fp": "500.00",
        "close_time": "2026-12-29T00:00:00Z",
    }

    class Client:
        base_url = WRITE
        read_base_url = READ

        def get_markets(self, **kwargs):
            return {"markets": [raw], "cursor": ""}

    conn = connect(tmp_path / "markets.db")
    summary = {"errors": []}
    assert ingest_kalshi_markets(conn, Client(), Config(), summary,
                                 sports_series=()) == 1
    ingestion = conn.execute(
        "SELECT source_url FROM ingestions WHERE kind='kalshi_demo_markets'"
    ).fetchone()
    assert ingestion[0] == READ + "/markets"
    market = dict(conn.execute("SELECT * FROM markets").fetchone())
    assert market_provenance(conn, market)[0] is True
    conn.close()


def test_public_collection_does_not_require_credentials_and_auth_artifact_is_safe(
        tmp_path, monkeypatch):
    from savehumanity import kalshi4_726d6842 as research
    import savehumanity.kalshi_client as client_module

    class Client:
        def __init__(self, **kwargs):
            self.kwargs = kwargs
            self.read_base_url = READ

        def exchange_status(self):
            return {"exchange_open": True}

        def get_markets(self, **kwargs):
            return {"markets": [{"ticker": "KXNBAGAME-TEST"}], "cursor": ""}

        def get_balance(self):
            return {"balance": 987654, "private_note": "must-not-be-written"}

    monkeypatch.setattr(client_module, "KalshiClient", Client)
    monkeypatch.setattr(research, "_fetch", lambda *args, **kwargs: (_ for _ in ()).throw(
        RuntimeError("offline test fixture")))
    monkeypatch.delenv("KALSHI_KEY_ID", raising=False)
    monkeypatch.delenv("KALSHI_PRIVATE_KEY", raising=False)
    public_path = tmp_path / "public.jsonl"
    result = research.collect_live(str(public_path), dates=(), leagues=())
    assert result["records_written"] >= 2
    public_text = public_path.read_text()
    assert READ + "/markets?limit=100&status=open" in public_text
    assert "kalshi_demo_balance_schema" not in public_text

    monkeypatch.setenv("KALSHI_KEY_ID", "secret-key-id")
    monkeypatch.setenv("KALSHI_PRIVATE_KEY", "secret-pem")
    auth_path = tmp_path / "auth.jsonl"
    research.collect_live(str(auth_path), dates=(), leagues=())
    auth_text = auth_path.read_text()
    assert "kalshi_demo_balance_schema" in auth_text
    assert "987654" not in auth_text
    assert "must-not-be-written" not in auth_text
    assert "secret-key-id" not in auth_text
    assert "secret-pem" not in auth_text


def test_public_settled_collector_migrates_a_legacy_get_once(monkeypatch):
    from savehumanity import settled_history__sh04453c81 as collector

    calls = []

    class Response:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return b'{"markets": [], "cursor": ""}'

    def open_url(req, timeout):
        calls.append(req.full_url)
        if len(calls) == 1:
            raise urllib.error.HTTPError(
                req.full_url, 410, "Gone", {},
                io.BytesIO(b'{"error": {"code": "read_endpoint_moved"}}'),
            )
        return Response()

    monkeypatch.setattr(collector.urllib.request, "urlopen", open_url)
    monkeypatch.setattr(collector.time, "sleep", lambda _seconds: None)
    transport = collector.PublicTransport(base_url=SHARED, min_interval_s=0)
    status, payload, _raw = transport.get("/markets?status=settled&limit=1")
    assert status == 200 and payload["markets"] == []
    assert calls == [
        SHARED + "/markets?status=settled&limit=1",
        READ + "/markets?status=settled&limit=1",
    ]
    assert transport.requests_made == 2

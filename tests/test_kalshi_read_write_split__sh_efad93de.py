"""Regression tests for Kalshi's dedicated DEMO REST read host.

Kalshi stopped accepting GETs on external-api.demo.kalshi.co on 2026-12-28.
These tests use only an in-memory transport: they prove routing and fail-closed
behavior without credentials, network access, or real orders.
"""
from __future__ import annotations

import base64
import json
import time

import pytest

from savehumanity.config import Config
from savehumanity.db import connect
from savehumanity.kalshi_client import KalshiClient, KalshiError
from savehumanity.kalshi_markets import ingest_kalshi_markets
from savehumanity.pipeline import _auth_check
from savehumanity.sports_data import record_ingestion
from savehumanity.validation import DEMO_MARKET_URL_PREFIXES, market_provenance
from savehumanity import settled_history__sh04453c81 as settled_history
from savehumanity import category_probe__sh41d75d7f as category_probe
from savehumanity import kalshi4_726d6842 as kalshi4_research

WRITE = "https://external-api.demo.kalshi.co/trade-api/v2"
READ = "https://external-api-read.demo.kalshi.co/trade-api/v2"
SHARED = "https://demo-api.kalshi.co/trade-api/v2"


class RecordingTransport:
    def __init__(self):
        self.calls = []

    def __call__(self, method, url, headers, body):
        self.calls.append((method, url, headers, body))
        if method == "GET":
            return 200, {"ok": True, "method": method, "url": url}
        return 201, {"order": {"order_id": "mock-order", "status": "resting"}}


def _order(client, client_order_id="mock-idempotency-key"):
    return client.place_order(
        ticker="KXTEST", action="buy", side="yes", count=1,
        yes_price_cents=50, client_order_id=client_order_id,
    )


def test_default_gets_use_read_host_and_all_writes_use_trading_host():
    transport = RecordingTransport()
    client = KalshiClient(transport=transport)
    assert client.read_base_url == READ
    assert client.base_url == WRITE

    client.exchange_status()
    client.get_markets(limit=1)
    client.get_balance()
    client.get_positions()
    client.get_orders(status="resting")
    _order(client)
    client.request("DELETE", "/portfolio/events/orders/mock-order")

    gets = [call for call in transport.calls if call[0] == "GET"]
    writes = [call for call in transport.calls if call[0] != "GET"]
    assert len(gets) == 5
    assert all(call[1].startswith(READ + "/") for call in gets)
    assert [call[0] for call in writes] == ["POST", "DELETE"]
    assert all(call[1].startswith(WRITE + "/") for call in writes)


def test_shared_demo_host_retains_legacy_single_url_compatibility():
    transport = RecordingTransport()
    client = KalshiClient(base_url=SHARED + "/", transport=transport)
    assert client.base_url == SHARED
    assert client.read_base_url == SHARED
    client.get_balance()
    _order(client)
    assert all(call[1].startswith(SHARED + "/") for call in transport.calls)


def test_read_only_host_cannot_be_configured_for_writes_and_writes_cannot_read():
    with pytest.raises(KalshiError):
        KalshiClient(base_url=READ, transport=RecordingTransport())
    with pytest.raises(KalshiError):
        KalshiClient(read_base_url=WRITE, transport=RecordingTransport())
    for bad in (
        "https://api.kalshi.com/trade-api/v2",
        "https://external-api-read.kalshi.com/trade-api/v2",
        "https://demo-api.kalshi.co.evil.invalid/trade-api/v2",
        "http://external-api-read.demo.kalshi.co/trade-api/v2",
    ):
        with pytest.raises(KalshiError):
            KalshiClient(read_base_url=bad, transport=RecordingTransport())


def test_mutating_either_role_fails_closed_before_transport():
    transport = RecordingTransport()
    client = KalshiClient(transport=transport)
    client.read_base_url = "https://api.kalshi.com/trade-api/v2"
    with pytest.raises(KalshiError):
        client.get_balance()
    assert transport.calls == []

    transport = RecordingTransport()
    client = KalshiClient(transport=transport)
    client.base_url = READ
    with pytest.raises(KalshiError):
        _order(client)
    assert transport.calls == []


def test_signed_read_and_write_messages_keep_full_api_path():
    transport = RecordingTransport()
    client = KalshiClient(key_id="test-key-id", transport=transport)
    # Inject a deterministic signer; no private key or credential is needed.
    client._signer = lambda message: base64.b64encode(message).decode()
    client.get_balance()
    _order(client)

    get_headers = transport.calls[0][2]
    post_headers = transport.calls[1][2]
    get_message = base64.b64decode(get_headers["KALSHI-ACCESS-SIGNATURE"]).decode()
    post_message = base64.b64decode(post_headers["KALSHI-ACCESS-SIGNATURE"]).decode()
    assert get_message.endswith("GET/trade-api/v2/portfolio/balance")
    assert post_message.endswith("POST/trade-api/v2/portfolio/events/orders")
    assert get_headers["KALSHI-ACCESS-KEY"] == "test-key-id"


class EmptyMarketClient:
    base_url = WRITE
    read_base_url = READ

    def __init__(self):
        self.calls = 0

    def get_markets(self, **kwargs):
        self.calls += 1
        return {"markets": [], "cursor": ""}


def test_market_ingest_records_read_host_and_rejects_poisoned_read_role(tmp_path):
    conn = connect(tmp_path / "ingest.db")
    client = EmptyMarketClient()
    summary = {"errors": []}
    assert ingest_kalshi_markets(conn, client, Config(), summary, sports_series=()) == 0
    assert client.calls == 1
    row = conn.execute("SELECT source_url FROM ingestions").fetchone()
    assert row["source_url"].startswith(READ + "/markets")
    conn.close()

    conn = connect(tmp_path / "poisoned.db")
    client = EmptyMarketClient()
    client.read_base_url = "https://api.kalshi.com/trade-api/v2"
    summary = {"errors": []}
    assert ingest_kalshi_markets(conn, client, Config(), summary, sports_series=()) == 0
    assert client.calls == 0
    assert summary["errors"]
    assert conn.execute("SELECT COUNT(*) FROM ingestions").fetchone()[0] == 0
    conn.close()


def test_pipeline_auth_check_is_read_only_and_uses_read_host(tmp_path):
    transport = RecordingTransport()
    client = KalshiClient(transport=transport)
    conn = connect(tmp_path / "auth.db")
    result = _auth_check(conn, Config(), client)
    assert result["authenticated"] is True
    assert result["errors"] == []
    assert len(transport.calls) == 2
    assert all(call[0] == "GET" for call in transport.calls)
    assert all(call[1].startswith(READ + "/") for call in transport.calls)


def test_settled_history_public_transport_uses_read_role_only():
    assert settled_history._demo_base() == READ
    transport = settled_history.PublicTransport(min_interval_s=0)
    assert transport.base_url == READ
    with pytest.raises(KalshiError):
        settled_history.PublicTransport(base_url=WRITE)


def test_read_host_batch_satisfies_market_provenance(tmp_path):
    conn = connect(tmp_path / "provenance.db")
    retrieved_at = time.time()
    record_ingestion(
        conn, "kalshi_demo", READ + "/markets", b"{}",
        "kalshi_demo_markets", 0, retrieved_at=retrieved_at,
    )
    assert READ + "/" in DEMO_MARKET_URL_PREFIXES
    # Historical write/shared URLs remain valid for old durable batches.
    assert WRITE + "/" in DEMO_MARKET_URL_PREFIXES
    ok, reasons = market_provenance(
        conn, {"source": "kalshi_demo", "retrieved_at": retrieved_at})
    assert ok, reasons
    ok, _ = market_provenance(
        conn, {"source": "kalshi_demo", "retrieved_at": retrieved_at + 1})
    assert not ok
    conn.close()


def test_category_probe_cli_configures_read_role(monkeypatch, tmp_path):
    captured = {}

    class FakeClient:
        def __init__(self, **kwargs):
            captured.update(kwargs)

    def stop_probe(_client):
        raise KalshiError("stop after constructor capture")

    monkeypatch.setattr(category_probe, "KalshiClient", FakeClient)
    monkeypatch.setattr(category_probe, "run_probe", stop_probe)
    result = category_probe.main([
        "--out", str(tmp_path / "probe.json"),
        "--history", str(tmp_path / "history.jsonl"),
        "--report", str(tmp_path / "probe.md"),
    ])
    assert result == 1
    assert captured == {"read_base_url": READ}


def test_pipeline_auth_summary_does_not_persist_balance_values(tmp_path):
    class SensitiveTransport(RecordingTransport):
        def __call__(self, method, url, headers, body):
            if method == "GET" and url.endswith("/portfolio/balance"):
                self.calls.append((method, url, headers, body))
                return 200, {"balance": 987654, "private_note": "do-not-persist"}
            return super().__call__(method, url, headers, body)

    client = KalshiClient(transport=SensitiveTransport())
    conn = connect(tmp_path / "sensitive-auth.db")
    result = _auth_check(conn, Config(), client)
    encoded = json.dumps(result)
    assert result["authenticated"] is True
    assert result["balance_payload_keys"] == ["balance", "private_note"]
    assert "987654" not in encoded
    assert "do-not-persist" not in encoded


def test_kalshi4_auth_payload_does_not_persist_balance_values(monkeypatch):
    class FakeClient:
        def __init__(self, **kwargs):
            pass

        def auth_check(self):
            return {"authenticated": True,
                    "balance": {"balance": 987654, "private_note": "do-not-persist"}}

    monkeypatch.setenv("KALSHI_KEY_ID", "test-key")
    monkeypatch.setenv("KALSHI_PRIVATE_KEY", "test-pem")
    monkeypatch.setattr("savehumanity.kalshi_client.KalshiClient", FakeClient)
    result = kalshi4_research.demo_auth_check()
    encoded = json.dumps(result)
    assert result["authenticated"] is True
    assert result["auth_check"]["balance_payload_keys"] == ["balance", "private_note"]
    assert "987654" not in encoded
    assert "do-not-persist" not in encoded

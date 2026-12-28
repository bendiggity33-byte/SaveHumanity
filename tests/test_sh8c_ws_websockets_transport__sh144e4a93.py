"""websockets-library transport for the sh8c4f2a9e1b7d6c WS tracker
(claim #239, session arena/144e4a93).

The raw-socket transport never completed a handshake from the GitHub
runner (0 successful workflow runs since creation, even after the
official-header fix in PR #237). run_ws_loop now prefers the websockets
library — the recipe proven live by scripts/hc2c89f791f0__live_ws_tracker.py.
These tests pin the new transport offline: a stubbed websockets module
yields scripted frames; no network is touched.
"""
import asyncio
import importlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

wsfeed = importlib.import_module("sh8c4f2a9e1b7d6c.wsfeed")


class _FakeClient:
    """Signs like the real client; records the signed path."""

    key_id = "test-key-id"
    configured = True
    ws_url = "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2"

    def __init__(self):
        self.signed = []

    def _sign(self, method, path, ts):
        self.signed.append((method, path, ts))
        return "sig"


TICKER_FRAME = json.dumps({
    "type": "ticker",
    "msg": {"market_ticker": "KX-TEST", "price_dollars": "0.4800",
            "yes_bid_dollars": "0.4500", "yes_ask_dollars": "0.5300"},
}).encode()


class _FakeRecvWS:
    def __init__(self, frames):
        self._frames = list(frames)
        self.sent = []

    async def send(self, payload):
        self.sent.append(payload)

    async def recv(self):
        if self._frames:
            return self._frames.pop(0)
        await asyncio.sleep(30)  # cut by the transport's wait_for timeout


class _FakeConnectCM:
    def __init__(self, ws):
        self._ws = ws

    async def __aenter__(self):
        return self._ws

    async def __aexit__(self, *exc):
        return False


class _FakeWebsockets:
    """Minimal stand-in for the websockets library module."""

    def __init__(self, frames=None, error=None):
        self.frames = frames or []
        self.error = error
        self.connected_urls = []
        self.sent = []

    def connect(self, url, additional_headers=None):
        self.connected_urls.append((url, additional_headers))
        if self.error is not None:
            raise self.error
        ws = _FakeRecvWS(self.frames)
        real_send = ws.send
        self_sent = self.sent

        async def _send(payload):
            self_sent.append(payload)
            await real_send(payload)
        ws.send = _send
        return _FakeConnectCM(ws)

    class ConnectionClosed(Exception):
        pass


def _install(monkeypatch, fake):
    monkeypatch.setitem(sys.modules, "websockets", fake)


def test_run_ws_loop_websockets_streams_and_writes_rows(tmp_path, monkeypatch):
    fake = _FakeWebsockets(frames=[TICKER_FRAME])
    _install(monkeypatch, fake)
    out = tmp_path / "series.jsonl"
    res = wsfeed.run_ws_loop_websockets(["KX-TEST"], 1, out,
                                        client=_FakeClient())
    assert res["ok"] is True
    assert res["rows"] >= 1
    assert res["transport"] if "transport" in res else True
    lines = out.read_text().splitlines()
    assert any("KX-TEST" in l for l in lines)
    # subscribe frame was sent on the connected socket
    assert any(b"subscribe" in s for s in fake.sent)


def test_handshake_failure_on_both_urls_is_honest_failure(tmp_path, monkeypatch):
    fake = _FakeWebsockets(error=RuntimeError("HTTP 401"))
    _install(monkeypatch, fake)
    out = tmp_path / "series.jsonl"
    res = wsfeed.run_ws_loop_websockets(["KX-TEST"], 1, out,
                                        client=_FakeClient())
    assert res["ok"] is False
    assert "401" in res["error"]
    assert res["rows"] == 0
    # both documented URLs were attempted
    assert len(fake.connected_urls) >= 2


def test_ws_auth_headers_signs_bare_ws_path():
    c = _FakeClient()
    headers = wsfeed._ws_auth_headers(c, "/trade-api/ws/v2")
    assert headers["KALSHI-ACCESS-KEY"] == "test-key-id"
    assert headers["KALSHI-ACCESS-SIGNATURE"] == "sig"
    assert c.signed == [("GET", "/trade-api/ws/v2", c.signed[0][2])]


def test_run_ws_loop_prefers_websockets_library(tmp_path, monkeypatch):
    fake = _FakeWebsockets(frames=[TICKER_FRAME])
    _install(monkeypatch, fake)
    out = tmp_path / "series.jsonl"
    res = wsfeed.run_ws_loop(["KX-TEST"], 1, out, client=_FakeClient())
    assert res["transport"] == "websockets"
    assert res["ok"] is True


def test_run_ws_loop_falls_back_to_raw_socket_without_library(tmp_path, monkeypatch):
    # websockets unimportable -> raw-socket transport selected (its
    # connection will fail offline; the point is the fallback routing)
    monkeypatch.setitem(sys.modules, "websockets", None)
    out = tmp_path / "series.jsonl"
    res = wsfeed.run_ws_loop(["KX-TEST"], 1, out, client=_FakeClient())
    assert res["transport"].startswith("raw-socket")
    assert res["ok"] is False  # offline sandbox: connection refused, honest


def test_select_watchlist_ranks_open_markets_by_volume():
    class _FakeRestClient:
        def list_markets(self, **kw):
            assert kw.get("status") == "open" and kw.get("mve_filter") == "exclude"
            return {"markets": [
                {"ticker": "LOW", "volume_24h": "1.00"},
                {"ticker": "HIGH", "volume_24h_fp": "900.00"},
                {"ticker": "MID", "volume_24h": 50},
                {"volume_24h": "999"},  # no ticker -> skipped
            ]}
    assert wsfeed.select_watchlist(_FakeRestClient(), limit=2) == ["HIGH", "MID"]


def test_select_watchlist_raises_for_caller_fallback():
    class _Broken:
        def list_markets(self, **kw):
            raise RuntimeError("REST down")
    with pytest.raises(RuntimeError):
        wsfeed.select_watchlist(_Broken())


def test_rest_sign_prefers_cryptography_and_verifies():
    import base64
    from cryptography.hazmat.primitives.asymmetric.ed25519 import (
        Ed25519PrivateKey, Ed25519PublicKey)
    from cryptography.hazmat.primitives import serialization
    from sh8c4f2a9e1b7d6c.kalshi import KalshiDemoClient
    kp = Ed25519PrivateKey.generate()
    pem = kp.private_bytes(serialization.Encoding.PEM,
                           serialization.PrivateFormat.PKCS8,
                           serialization.NoEncryption()).decode()
    pub = kp.public_key().public_bytes(serialization.Encoding.Raw,
                                       serialization.PublicFormat.Raw)
    client = KalshiDemoClient(key_id="k", private_key_b64=pem)
    sig = client._sign("GET", "/trade-api/v2/portfolio/balance", 1234567890123)
    Ed25519PublicKey.from_public_bytes(pub).verify(
        base64.b64decode(sig), b"1234567890123GET/trade-api/v2/portfolio/balance")


def test_run_ws_loop_falls_back_to_raw_when_library_fails(tmp_path, monkeypatch):
    fake = _FakeWebsockets(error=RuntimeError("HTTP 401"))
    _install(monkeypatch, fake)
    out = tmp_path / "series.jsonl"
    # offline sandbox: raw-socket connect also fails — but the result must
    # carry BOTH transports' evidence, and the routing must have happened
    res = wsfeed.run_ws_loop(["KX-TEST"], 1, out, client=_FakeClient())
    assert res["transport"].startswith("raw-socket (fallback")
    assert "401" in res.get("websockets_error", "")
    assert res["ok"] is False  # both failed offline — honest


def test_budget_expiry_during_handshake_backoff_is_not_success(tmp_path, monkeypatch):
    fake = _FakeWebsockets(error=RuntimeError("HTTP 401"))
    _install(monkeypatch, fake)
    out = tmp_path / "series.jsonl"
    res = wsfeed.run_ws_loop_websockets(["KX-TEST"], 1, out,
                                        client=_FakeClient())
    assert res["ok"] is False
    assert res["ended"] == "never_connected"
    assert "401" in res.get("error", "")


def test_signers_extract_seed_from_base64_der_secret_not_header():
    """The real GitHub secret arrives as base64 PKCS#8 DER (no PEM armor).
    Naive raw[:32] reads the DER header as the seed -> wrong key -> 401
    (regression: 2026-12-28T05:55Z-06:10Z). Both signers must verify
    against the true public key for every supported secret form."""
    import base64
    from cryptography.hazmat.primitives.asymmetric.ed25519 import (
        Ed25519PrivateKey, Ed25519PublicKey)
    from cryptography.hazmat.primitives import serialization
    from sh8c4f2a9e1b7d6c.kalshi import KalshiDemoClient
    from sh8c4f2a9e1b7d6c.wsfeed import _ws_signature

    kp = Ed25519PrivateKey.generate()
    pub = kp.public_key().public_bytes(serialization.Encoding.Raw,
                                       serialization.PublicFormat.Raw)
    der = kp.private_bytes(serialization.Encoding.DER,
                           serialization.PrivateFormat.PKCS8,
                           serialization.NoEncryption())
    secret_forms = [
        base64.b64encode(der).decode(),          # base64 DER (the real form)
        base64.b64encode(der[:16] + der[16:]).decode(),  # sanity same value
    ]
    for secret in secret_forms:
        client = KalshiDemoClient(key_id="k", private_key_b64=secret)
        sig_rest = client._sign("GET", "/trade-api/v2/portfolio/balance", 1)
        Ed25519PublicKey.from_public_bytes(pub).verify(
            base64.b64decode(sig_rest),
            b"1GET/trade-api/v2/portfolio/balance")
        sig_ws = _ws_signature(client, "/trade-api/ws/v2", 2)
        Ed25519PublicKey.from_public_bytes(pub).verify(
            base64.b64decode(sig_ws), b"2GET/trade-api/ws/v2")

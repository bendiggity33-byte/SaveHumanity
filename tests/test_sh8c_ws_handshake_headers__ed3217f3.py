"""Regression (arena/ed3217f3): the sh8c4f2a9e1b7d6c WebSocket and REST helpers
sent 'KALSHI-ACCESS-KEY-ID', which Kalshi does not recognise (401). The
official header is 'KALSHI-ACCESS-KEY'.
Sources: https://docs.kalshi.com/getting_started/api_keys ;
https://docs.kalshi.com/getting_started/quick_start_authenticated_requests"""
from pathlib import Path

from sh8c4f2a9e1b7d6c.wsfeed import build_handshake

ROOT = Path(__file__).resolve().parents[1]


class _FakeClient:
    configured = True
    key_id = "test-key-id"

    def _sign(self, method, path, ts):
        assert method == "GET" and path == "/trade-api/ws/v2"
        return "sig"


def test_handshake_uses_official_header_names():
    raw = build_handshake(_FakeClient(), "external-api-ws.demo.kalshi.co", "/trade-api/ws/v2").decode()
    assert "\r\nKALSHI-ACCESS-KEY: test-key-id\r\n" in raw
    assert "KALSHI-ACCESS-KEY-ID" not in raw
    assert "KALSHI-ACCESS-SIGNATURE: sig" in raw


def test_no_wrong_key_header_in_package():
    for f in (ROOT / "sh8c4f2a9e1b7d6c").glob("*.py"):
        assert "KALSHI-ACCESS-KEY-ID" not in f.read_text(), f.name


def test_rows_from_message_reads_current_string_dollar_schema():
    import json as _j
    from datetime import datetime, timezone
    from sh8c4f2a9e1b7d6c.wsfeed import rows_from_message
    frame = {"type": "ticker", "msg": {"market_ticker": "KX-TEST", "price_dollars": "0.4800",
                                       "yes_bid_dollars": "0.4500", "yes_ask_dollars": "0.5300"}}
    rows = rows_from_message(_j.dumps(frame).encode(), ts=datetime(2026, 12, 28, tzinfo=timezone.utc))
    assert len(rows) == 1
    assert rows[0]["ticker"] == "KX-TEST"
    assert abs(rows[0]["price_usd"] - 0.48) < 1e-9


def _pem_and_seed():
    from cryptography.hazmat.primitives.asymmetric import ed25519
    from cryptography.hazmat.primitives import serialization
    k = ed25519.Ed25519PrivateKey.generate()
    pem = k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                          serialization.NoEncryption()).decode()
    seed = k.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw,
                           serialization.NoEncryption())
    return k, pem, seed


def test_load_private_key_handles_escaped_single_line_pem():
    from sh8c4f2a9e1b7d6c.kalshi import load_private_key
    _, pem, seed = _pem_and_seed()
    escaped = pem.replace("\n", "\\n")  # what a pasted GitHub secret often looks like
    assert load_private_key(pem) == seed
    assert load_private_key(escaped) == seed
    assert load_private_key(pem.replace("\n", "\r\n")) == seed


def test_signature_verifies_with_reference_implementation():
    from cryptography.exceptions import InvalidSignature
    from sh8c4f2a9e1b7d6c.kalshi import ed25519_sign, load_private_key
    k, pem, _ = _pem_and_seed()
    msg = b"1700000000000GET/trade-api/ws/v2"
    sig = ed25519_sign(msg, load_private_key(pem.replace("\n", "\\n")))
    k.public_key().verify(sig, msg)  # raises InvalidSignature on mismatch


def test_load_private_key_handles_base64_der_and_raw_forms():
    """Second 401 root cause: a base64 PKCS#8 DER secret (no PEM headers) was
    read as raw bytes, so its seed was the DER header. Forms below are all
    accepted by the working savehumanity loader (load_signer)."""
    import base64
    from cryptography.hazmat.primitives import serialization
    from sh8c4f2a9e1b7d6c.kalshi import load_private_key
    k, pem, seed = _pem_and_seed()
    der = k.private_bytes(serialization.Encoding.DER, serialization.PrivateFormat.PKCS8,
                          serialization.NoEncryption())
    b64_der = base64.b64encode(der).decode()
    assert load_private_key(b64_der) == seed
    assert load_private_key(f'"{b64_der}"') == seed           # quoted secret
    assert load_private_key(base64.b64encode(seed).decode()) == seed
    assert load_private_key(base64.b64encode(seed + k.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw)).decode()) == seed


def test_select_active_tickers_ranks_open_markets_by_volume():
    from sh8c4f2a9e1b7d6c import cli

    class _C:
        def _request(self, method, path, signed=True, **kw):
            assert "status=open" in path and "mve_filter=exclude" in path and signed is False
            return {"markets": [{"ticker": "A", "volume_24h": "5"},
                                {"ticker": "B", "volume_24h_fp": "90"}, {"ticker": "C"}]}
    assert cli.select_active_tickers(2, client=_C()) == ["B", "A"]

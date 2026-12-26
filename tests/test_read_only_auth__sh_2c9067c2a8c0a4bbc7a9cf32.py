"""Tests for the isolated read-only authentication probe (no network)."""
from __future__ import annotations

import json

from arena_4650fc18 import read_only_auth__sh_c25fca2170279964a89bb9f9 as auth


def test_missing_secrets_make_no_request_and_emit_safe_result(tmp_path, monkeypatch):
    monkeypatch.delenv("KALSHI_KEY_ID", raising=False)
    monkeypatch.delenv("KALSHI_PRIVATE_KEY", raising=False)
    output = tmp_path / "auth.json"
    assert auth.main(["--output", str(output)]) == 0
    result = json.loads(output.read_text())
    assert result["authenticated"] is False
    assert result["orders_placed"] == 0
    assert result["read_only_endpoints"] == ["GET /portfolio/balance", "GET /exchange/status"]
    assert "not configured" in result["error"]


def test_successful_probe_never_emits_balance_values_or_credentials(monkeypatch):
    class FakeClient:
        def __init__(self, *, key_id, private_key_pem):
            assert key_id == "key-id-that-must-not-leak"
            assert private_key_pem == "pem-that-must-not-leak"

        def get_balance(self):
            return {"balance": 987654, "private_note": "also-not-for-artifact"}

        def exchange_status(self):
            return {"exchange_open": True}

    monkeypatch.setattr(auth, "KalshiClient", FakeClient)
    result = auth.probe(key_id="key-id-that-must-not-leak", private_key_pem="pem-that-must-not-leak")
    assert result["authenticated"] is True
    assert result["exchange_status_ok"] is True
    assert result["orders_placed"] == 0
    encoded = json.dumps(result)
    assert "987654" not in encoded
    assert "also-not-for-artifact" not in encoded
    assert "key-id-that-must-not-leak" not in encoded
    assert "pem-that-must-not-leak" not in encoded


def test_redaction_handles_pem_and_signature_fields():
    text = "-----BEGIN PRIVATE KEY-----\nabc\n-----END PRIVATE KEY----- KALSHI-ACCESS-SIGNATURE=secret"
    redacted = auth._redact(text, ("secret",))
    assert "abc" not in redacted
    assert "secret" not in redacted
    assert "[redacted]" in redacted

"""Offline safety tests for the isolated read-only DEMO auth probe."""
from __future__ import annotations

import base64
import json

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from sh_d0bdd66f.read_only_auth import (
    assert_demo_url,
    build_auth_headers,
    get_json,
    key_secret_format,
    load_ed25519_private_key,
    normalize_pem,
    run_auth,
)


def test_demo_host_allowlist_rejects_production_and_lookalikes():
    assert assert_demo_url(
        "https://external-api.demo.kalshi.co/trade-api/v2/exchange/status"
    ).endswith("/exchange/status")
    for url in (
        "https://api.kalshi.com/trade-api/v2/portfolio/balance",
        "https://external-api.demo.kalshi.co.evil.example/trade-api/v2/exchange/status",
        "http://external-api.demo.kalshi.co/trade-api/v2/exchange/status",
        "https://external-api.demo.kalshi.co/other/exchange/status",
    ):
        with pytest.raises(ValueError):
            assert_demo_url(url)


def test_ed25519_presign_text_and_headers_verify_offline():
    key = Ed25519PrivateKey.generate()
    timestamp = "1700000000123"
    path = "/trade-api/v2/portfolio/balance"
    headers = build_auth_headers("offline-test-key", key, "GET", path, timestamp)
    signature = base64.b64decode(headers["KALSHI-ACCESS-SIGNATURE"])
    key.public_key().verify(signature, f"{timestamp}GET{path}".encode("utf-8"))
    assert headers["KALSHI-ACCESS-KEY"] == "offline-test-key"
    assert headers["KALSHI-ACCESS-TIMESTAMP"] == timestamp


def test_supported_secret_encodings_normalize_to_same_ed25519_key():
    key = Ed25519PrivateKey.generate()
    pem = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )
    text = pem.decode("ascii")
    encoded = base64.b64encode(pem).decode("ascii")
    wrapped = "\n".join(encoded[i:i + 64] for i in range(0, len(encoded), 64))
    encoded_variants = (
        text,
        text.replace("\n", "\\n"),
        text.replace("\n", "\\\\n"),
        '"' + text.replace("\n", "\\n") + '"',
        encoded,
        wrapped,
    )
    for variant in encoded_variants:
        assert normalize_pem(variant) == pem
        loaded = load_ed25519_private_key(variant)
        assert loaded.private_bytes(
            serialization.Encoding.Raw,
            serialization.PrivateFormat.Raw,
            serialization.NoEncryption(),
        ) == key.private_bytes(
            serialization.Encoding.Raw,
            serialization.PrivateFormat.Raw,
            serialization.NoEncryption(),
        )
    assert key_secret_format(text) == "pem"
    assert key_secret_format(text.replace("\n", "\\n")) == "pem"
    assert key_secret_format(text.replace("\n", "\\\\n")) == "pem"
    assert key_secret_format(base64.b64encode(pem).decode("ascii")) == "base64_pem"
    assert key_secret_format("not-a-key") == "unrecognized"

    der = key.private_bytes(
        serialization.Encoding.DER,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )
    seed = key.private_bytes(
        serialization.Encoding.Raw,
        serialization.PrivateFormat.Raw,
        serialization.NoEncryption(),
    )
    public = key.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw
    )
    expected_public = key.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw
    )
    raw_variants = (
        (base64.b64encode(der).decode("ascii"), "base64_der"),
        (base64.b64encode(seed).decode("ascii"), "base64_seed"),
        (base64.b64encode(seed + public).decode("ascii"), "base64_seed_pub"),
        (seed.hex(), "hex"),
        (base64.b64encode(seed.hex().encode("ascii")).decode("ascii"), "base64_hex"),
    )
    for variant, label in raw_variants:
        loaded = load_ed25519_private_key(variant)
        assert loaded.public_key().public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw
        ) == expected_public
        assert key_secret_format(variant) == label
    with pytest.raises(ValueError):
        load_ed25519_private_key(base64.b64encode(seed + bytes(32)).decode("ascii"))


def test_http_200_is_safe_auth_evidence_without_returning_balance_values(monkeypatch):
    class FakeResponse:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self, limit):
            return b'{"balance": 10000, "portfolio_value": 10000}'

    calls = []

    def fake_urlopen(request, timeout):
        calls.append((request.full_url, request.get_method()))
        return FakeResponse()

    monkeypatch.setattr("sh_d0bdd66f.read_only_auth.urllib.request.urlopen", fake_urlopen)
    key = Ed25519PrivateKey.generate()
    status, payload, error = get_json(
        "https://external-api-read.demo.kalshi.co/trade-api/v2/portfolio/balance",
        key_id="offline-test-key",
        private_key=key,
    )
    assert status == 200
    assert error is None
    assert "balance" in payload  # The local client received it; the auth result does not copy it.
    assert calls == [(
        "https://external-api-read.demo.kalshi.co/trade-api/v2/portfolio/balance", "GET"
    )]


def test_missing_secrets_fail_closed_without_writing_credentials(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("KALSHI_KEY_ID", raising=False)
    monkeypatch.delenv("KALSHI_PRIVATE_KEY", raising=False)
    output = tmp_path / "auth.json"
    assert run_auth(output) == 2
    result = json.loads(output.read_text(encoding="utf-8"))
    assert result["credentials_present"] is False
    assert result["authenticated"] is False
    assert result["orders_placed"] == 0
    assert result["error_codes"] == ["missing_secrets"]
    assert "KALSHI_PRIVATE_KEY" not in capsys.readouterr().out


def test_key_parse_failure_does_not_echo_secret_material(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("KALSHI_KEY_ID", "offline-test-key-id")
    monkeypatch.setenv("KALSHI_PRIVATE_KEY", "offline-test-private-material")

    def no_network(*args, **kwargs):
        raise AssertionError("network must not be attempted after key parse failure")

    monkeypatch.setattr("sh_d0bdd66f.read_only_auth.urllib.request.urlopen", no_network)
    output = tmp_path / "auth.json"
    assert run_auth(output) == 2
    text = output.read_text(encoding="utf-8")
    assert "offline-test-key-id" not in text
    assert "offline-test-private-material" not in text
    assert "offline-test-private-material" not in capsys.readouterr().out
    result = json.loads(text)
    assert result["orders_placed"] == 0
    assert result["authenticated"] is False
    assert result["key_type"] == "unverified"

"""Tests for savehumanity.credentials__59406df1 (session arena/59406df1).

Scope: runtime credential safety — env loading, secret redaction, and the
log-scrubbing filter. Complements issue #358 (committed-file scanner) and does
not touch that module.

No network, no real secrets. The only cryptography use generates an in-memory
Ed25519 key that is destroyed at the end of the test.
"""
import logging

import pytest

from savehumanity.credentials__59406df1 import (
    MissingCredential,
    LiveTradingRefused,
    RedactingFilter,
    assert_demo_only,
    install_redaction,
    load_credentials,
    load_signing_key,
    pem_info,
    redact,
)

_PEM = "-----BEGIN PRIVATE KEY-----\nabcdef0123456789\n-----END PRIVATE KEY-----"
_EC = "-----BEGIN EC PRIVATE KEY-----\nXYZ\n-----END EC PRIVATE KEY-----"

# Fake vendor-token fixtures, assembled at runtime (not written literally) so
# the repo-wide secret scanner (tests/test_no_secrets.py) does not flag these
# harmless test strings. The assembled values still match the real patterns.
_GHP = "ghp_" + "Ab3" * 12          # ghp_ + 36 alnum chars
_SK = "sk-" + "Zm9v" * 7            # sk- + 28 alnum chars
_AKIA = "AKIA" + "Q7" * 8           # AKIA + 16 [0-9A-Z] chars


# --- redaction ------------------------------------------------------------- #
def test_redact_pem_block():
    out = redact(f"key {_PEM} end")
    assert "[REDACTED:PRIVATE_KEY]" in out
    assert "abcdef" not in out


def test_redact_ec_pem_block():
    out = redact(f"key {_EC} end")
    assert "[REDACTED:PRIVATE_KEY]" in out
    assert "XYZ" not in out


def test_redact_key_assignments():
    assert "KALSHI_PRIVATE_KEY='[REDACTED]'" in redact("KALSHI_PRIVATE_KEY='x'")
    assert "KALSHI_KEY_ID='[REDACTED]'" in redact("KALSHI_KEY_ID='id'")
    assert "x" not in redact("KALSHI_PRIVATE_KEY='x'")


def test_redact_vendor_tokens():
    for tok in (_GHP, _SK, _AKIA):
        assert "[REDACTED:TOKEN]" in redact(tok), tok


def test_redact_non_string_passthrough():
    # Non-string inputs are stringified. Secrets only ever appear as text, so
    # this is safe for scrubbing; the logging filter leaves genuinely
    # structured args (dicts, numbers) untouched anyway.
    assert redact(123) == "123"
    assert redact(None) == "None"


def test_redact_idempotent():
    once = redact(f"k {_PEM}")
    twice = redact(once)
    assert once == twice


# --- structural diagnostics ------------------------------------------------- #
def test_pem_info_never_leaks():
    info = pem_info(_PEM)
    assert "PRIVATE KEY" in info
    assert "abcdef" not in info
    assert pem_info("") == "(empty)"


# --- credential loading ----------------------------------------------------- #
def test_load_credentials_require_true_raises():
    with pytest.raises(MissingCredential) as exc:
        load_credentials({}, require=True)
    msg = str(exc.value)
    assert "KALSHI_KEY_ID" in msg and "KALSHI_PRIVATE_KEY" in msg


def test_load_credentials_require_false_returns_empty():
    assert load_credentials({}, require=False) == ("", "")


def test_load_credentials_from_mapping():
    creds = load_credentials(
        {"KALSHI_KEY_ID": "id1", "KALSHI_PRIVATE_KEY": "pem-data"},
        require=True,
    )
    assert creds == ("id1", "pem-data")


def test_load_credentials_allow_dotenv_missing_file():
    # No .env in cwd here; behaviour must match plain env loading.
    assert load_credentials({}, require=False, allow_dotenv=True) == ("", "")


# --- logging filter --------------------------------------------------------- #
def test_redacting_filter_scrubs_records():
    logger = logging.getLogger("test_cred_filter")
    logger.setLevel(logging.DEBUG)
    records = []
    handler = logging.Handler()
    handler.emit = lambda r: records.append(r.getMessage())
    logger.addHandler(handler)
    try:
        install_redaction(logger)
        logger.info("secret %s and %s", _PEM, _GHP)
        assert len(records) == 1
        msg = records[0]
        assert "[REDACTED:PRIVATE_KEY]" in msg
        assert "abcdef" not in msg
        assert "[REDACTED:TOKEN]" in msg
    finally:
        logger.removeHandler(handler)


def test_install_redaction_idempotent():
    logger = logging.getLogger("test_cred_idem")
    n0 = len(logger.filters)
    install_redaction(logger)
    n1 = len(logger.filters)
    install_redaction(logger)
    assert len(logger.filters) == n1 == n0 + 1


# --- fail-closed guard ------------------------------------------------------ #
def test_assert_demo_only_ok_when_disabled():
    # ALLOW_REAL_MONEY is False in config; must not raise.
    assert_demo_only()


def test_assert_demo_only_refuses_when_enabled(monkeypatch):
    import savehumanity.config as cfg

    monkeypatch.setattr(cfg, "ALLOW_REAL_MONEY", True)
    from savehumanity.credentials__59406df1 import assert_demo_only as ado

    with pytest.raises(LiveTradingRefused):
        ado()


# --- signing-key loading (cryptography optional) ---------------------------- #
def test_load_signing_key_generated():
    cryptography = pytest.importorskip("cryptography")
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ed25519

    key = ed25519.Ed25519PrivateKey.generate()
    pem = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ).decode()
    loaded = load_signing_key(pem)
    assert isinstance(loaded, ed25519.Ed25519PrivateKey)


def test_load_signing_key_rejects_garbage():
    pytest.importorskip("cryptography")
    with pytest.raises(RuntimeError):
        load_signing_key("not a key at all")

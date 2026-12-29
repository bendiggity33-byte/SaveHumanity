"""Repo-review hardening (session arena/052e7e62, 2026-12-29).

Pins two changes made in that review:

1. ``savehumanity.signing.sign_message`` now signs RSA keys with
   PSS salt_length=DIGEST_LENGTH (Kalshi's documented scheme, and the
   scheme the canonical ``kalshi_client.load_signer`` already used).
   The previous MAX_LENGTH value verified fine under PSS, but diverged
   from the spec and from the other implementations in the tree.
2. ``Config.from_env`` fails fast with the offending variable named,
   refuses non-finite/non-positive bankroll and simulation counts, and
   treats blank env values as unset (GitHub Actions expands empty
   vars/secrets to "") instead of crashing on ``float("")``.

No real credentials are involved: keys here are generated in-test.
"""
import base64

import pytest
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ed25519, padding, rsa

from savehumanity.config import Config
from savehumanity.signing import auth_headers, load_private_key, sign_message


def _pem(key) -> str:
    return key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ).decode()


# --- signing -----------------------------------------------------------

def test_rsa_signature_verifies_with_digest_length_salt():
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    loaded = load_private_key(_pem(key))
    sig = base64.b64decode(
        sign_message(loaded, "1700000000000", "GET", "/trade-api/v2/portfolio/balance"))
    assert len(sig) == 256  # 2048-bit modulus
    # Raises InvalidSignature if the scheme is anything else.
    key.public_key().verify(
        sig,
        b"1700000000000GET/trade-api/v2/portfolio/balance",
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.DIGEST_LENGTH),
        hashes.SHA256(),
    )


def test_ed25519_signature_verifies_and_headers_carry_no_key_material():
    key = ed25519.Ed25519PrivateKey.generate()
    pem = _pem(key)
    loaded = load_private_key(pem)
    headers = auth_headers("demo-key-id", loaded, "GET",
                           "/trade-api/v2/portfolio/balance",
                           timestamp_ms="1700000000000")
    assert set(headers) == {"KALSHI-ACCESS-KEY", "KALSHI-ACCESS-TIMESTAMP",
                            "KALSHI-ACCESS-SIGNATURE", "Content-Type"}
    assert headers["KALSHI-ACCESS-KEY"] == "demo-key-id"
    key.public_key().verify(
        base64.b64decode(headers["KALSHI-ACCESS-SIGNATURE"]),
        b"1700000000000GET/trade-api/v2/portfolio/balance",
    )
    # The PEM body must not leak into headers or errors.
    body_line = pem.splitlines()[1]
    assert body_line not in "".join(headers.values())


# --- Config.from_env ---------------------------------------------------

def test_from_env_defaults_without_overrides(monkeypatch):
    for name in ("SH_BANKROLL_USD", "SH_N_SIMULATIONS", "SH_RNG_SEED"):
        monkeypatch.delenv(name, raising=False)
    cfg = Config.from_env()
    assert (cfg.bankroll_usd, cfg.n_simulations, cfg.rng_seed) == \
        (Config().bankroll_usd, Config().n_simulations, Config().rng_seed)


def test_from_env_applies_valid_overrides(monkeypatch):
    monkeypatch.setenv("SH_BANKROLL_USD", "2500.50")
    monkeypatch.setenv("SH_N_SIMULATIONS", "5000")
    monkeypatch.setenv("SH_RNG_SEED", "42")
    cfg = Config.from_env()
    assert (cfg.bankroll_usd, cfg.n_simulations, cfg.rng_seed) == (2500.50, 5000, 42)
    assert cfg.unit_usd == 25.00  # 1% unit of the overridden bankroll


def test_from_env_blank_values_count_as_unset(monkeypatch):
    monkeypatch.setenv("SH_BANKROLL_USD", "")
    monkeypatch.setenv("SH_N_SIMULATIONS", "  ")
    cfg = Config.from_env()
    assert cfg.bankroll_usd == Config().bankroll_usd
    assert cfg.n_simulations == Config().n_simulations


@pytest.mark.parametrize("name,value", [
    ("SH_BANKROLL_USD", "not-a-number"),
    ("SH_N_SIMULATIONS", "1.5"),
    ("SH_RNG_SEED", "abc"),
])
def test_from_env_malformed_values_name_the_variable(monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    with pytest.raises(ValueError, match=name):
        Config.from_env()


@pytest.mark.parametrize("name,value", [
    ("SH_BANKROLL_USD", "0"),
    ("SH_BANKROLL_USD", "-100"),
    ("SH_BANKROLL_USD", "inf"),
    ("SH_BANKROLL_USD", "nan"),
    ("SH_N_SIMULATIONS", "0"),
    ("SH_N_SIMULATIONS", "-5"),
])
def test_from_env_refuses_meaningless_values(monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    with pytest.raises(ValueError, match=name):
        Config.from_env()

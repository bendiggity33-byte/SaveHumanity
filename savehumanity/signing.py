"""Kalshi request signing (Ed25519 or RSA-PSS/SHA-256).

Kalshi signs the string ``{timestamp_ms}{METHOD}{path}`` where *path* is the
full URL path from the root, e.g. ``/trade-api/v2/portfolio/balance``.
Verified against https://docs.kalshi.com (authentication guide), 2026-12-25.

Requires the third-party ``cryptography`` package (declared in
requirements.txt and installed by every GitHub Actions workflow). If it is
missing we raise a precise error and the caller logs + continues offline —
we never fabricate a signature.
"""
from __future__ import annotations

import base64
import hashlib
import time


class SigningUnavailable(RuntimeError):
    pass


def _load_cryptography():
    try:
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import ed25519, padding, rsa
    except ImportError as exc:  # pragma: no cover - exercised only w/o dep
        raise SigningUnavailable(
            "The 'cryptography' package is required for Kalshi signing. "
            "Install requirements.txt (GitHub Actions does this automatically)."
        ) from exc
    return hashes, serialization, ed25519, padding, rsa


def load_private_key(pem: str):
    """Load an Ed25519 or RSA private key from PEM text."""
    hashes, serialization, ed25519, padding, rsa = _load_cryptography()
    key = serialization.load_pem_private_key(pem.encode("utf-8"), password=None)
    if not isinstance(key, (ed25519.Ed25519PrivateKey, rsa.RSAPrivateKey)):
        raise SigningUnavailable(
            f"Unsupported Kalshi key type: {type(key).__name__}. "
            "Use Ed25519 or RSA (Kalshi supports both)."
        )
    return key


def sign_message(private_key, timestamp_ms: str, method: str, path: str) -> str:
    """Return base64 signature for ``timestamp_ms + METHOD + path``."""
    hashes, _, ed25519, padding, rsa = _load_cryptography()
    message = f"{timestamp_ms}{method.upper()}{path}".encode("utf-8")
    if isinstance(private_key, ed25519.Ed25519PrivateKey):
        raw = private_key.sign(message)
    elif isinstance(private_key, rsa.RSAPrivateKey):
        raw = private_key.sign(
            message,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH,
            ),
            hashes.SHA256(),
        )
    else:  # pragma: no cover
        raise SigningUnavailable(f"Unsupported key object: {type(private_key)!r}")
    return base64.b64encode(raw).decode("ascii")


def auth_headers(key_id: str, private_key, method: str, path: str,
                 timestamp_ms: str | None = None) -> dict[str, str]:
    ts = timestamp_ms or str(int(time.time() * 1000))
    return {
        "KALSHI-ACCESS-KEY": key_id,
        "KALSHI-ACCESS-SIGNATURE": sign_message(private_key, ts, method, path),
        "KALSHI-ACCESS-TIMESTAMP": ts,
        "Content-Type": "application/json",
    }


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

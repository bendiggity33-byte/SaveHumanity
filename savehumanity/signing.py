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


def normalize_pem(pem: str) -> str:
    """Repair common secret-storage mangling of PEM text.

    Secrets pasted into GitHub Actions often arrive with literal ``\\n``
    sequences, surrounding quotes, or CRLF endings (each observed in the
    wild; the framing error this fixes was hit in CI on 2026-12-25).
    Key *material* is never printed — only framing is repaired.
    """
    text = (pem or "").strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in ("'", '"'):
        text = text[1:-1].strip()
    text = text.replace("\\\\n", "\n")          # double-escaped first
    while "\\n" in text:                        # literal backslash-n
        text = text.replace("\\n", "\n")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    return "\n".join(lines) + "\n"


def pem_header(pem: str) -> str:
    """First PEM framing line (public structural info, safe to log)."""
    for line in normalize_pem(pem).splitlines():
        if "BEGIN" in line:
            return line
    return "(no PEM BEGIN line found)"


def _try_der_variants(pem: str, serialization, errors: list[str]):
    """Fallbacks for secrets stored as base64/DER rather than PEM text.

    Tries, in order: base64-decoded DER (PKCS8), raw DER bytes of the
    stripped text, and base64 body wrapped in PEM framing. Never logs
    key material — only lengths and error class names.
    """
    import base64 as _b64

    compact = "".join((pem or "").split()).strip("'\"")
    candidates: list[bytes] = []
    try:
        candidates.append(_b64.b64decode(compact, validate=False))
    except Exception as exc:
        errors.append(f"b64decode: {type(exc).__name__}")
    if candidates and b"BEGIN" in candidates[0]:
        try:
            return serialization.load_pem_private_key(candidates[0], password=None)
        except Exception as exc:
            errors.append(f"b64->PEM: {type(exc).__name__}")
    for der in candidates:
        try:
            return serialization.load_der_private_key(der, password=None)
        except Exception as exc:
            errors.append(f"DER: {type(exc).__name__}")
        # wrap the same bytes as a PKCS8 PEM block and retry
        try:
            body = _b64.b64encode(der).decode()
            wrapped = ("-----BEGIN PRIVATE KEY-----\n"
                       + "\n".join(body[i:i + 64] for i in range(0, len(body), 64))
                       + "\n-----END PRIVATE KEY-----\n")
            return serialization.load_pem_private_key(wrapped.encode(), password=None)
        except Exception as exc:
            errors.append(f"DER-as-PEM: {type(exc).__name__}")
    errors.append(f"compact_len={len(compact)}")
    return None


def load_private_key(pem: str):
    """Load an Ed25519 or RSA private key from PEM text."""
    hashes, serialization, ed25519, padding, rsa = _load_cryptography()
    errors: list[str] = []
    try:
        key = serialization.load_pem_private_key(normalize_pem(pem).encode("utf-8"), password=None)
    except Exception as exc:
        errors.append(f"PEM: {type(exc).__name__}")
        key = _try_der_variants(pem, serialization, errors)
    if key is None:
        raise SigningUnavailable(
            f"Could not parse private key (header: {pem_header(pem)}; "
            f"attempts failed: {'; '.join(errors)}). Re-copy the key from Kalshi "
            "demo API settings as a full PEM block "
            "(-----BEGIN PRIVATE KEY----- ... -----END PRIVATE KEY-----), "
            "or as the raw key file Kalshi downloads.")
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
        # Kalshi's RSA spec: PSS with SHA-256, MGF1(SHA-256) and a salt
        # length equal to the digest length. This module previously used
        # MAX_LENGTH, which PSS verification accepts but which diverges
        # from the documented scheme and from kalshi_client.load_signer
        # (the canonical client). DIGEST_LENGTH keeps all three
        # implementations byte-for-byte consistent in scheme.
        raw = private_key.sign(
            message,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.DIGEST_LENGTH,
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

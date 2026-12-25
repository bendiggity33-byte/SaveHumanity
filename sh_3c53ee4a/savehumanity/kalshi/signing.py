"""Kalshi request signing, per official Kalshi documentation (retrieved
2026-12-25; https://docs.kalshi.com/getting_started/api_keys and
https://docs.kalshi.com/getting_started/quick_start_authenticated_requests):

  * Headers: KALSHI-ACCESS-KEY (key id), KALSHI-ACCESS-TIMESTAMP (ms since
    epoch, must be within 30 s of server clock), KALSHI-ACCESS-SIGNATURE
    (base64).
  * Signed message = timestamp + HTTP method + path WITHOUT query string,
    path from API root, e.g. "1703123456789GET/trade-api/v2/portfolio/balance".
  * Ed25519 keys (current default; the user's key type) sign the message
    directly. RSA keys use RSA-PSS with SHA-256, MGF1(SHA-256), salt length
    = digest length. The PEM header does NOT identify the key type, so we
    detect from the parsed key object.
"""
from __future__ import annotations

import base64


def build_auth_headers(key_id: str, private_key, method: str, path: str, timestamp_ms: int) -> dict:
    """private_key: cryptography Ed25519PrivateKey or RSAPrivateKey object."""
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import ed25519, padding

    path_no_query = path.split("?")[0]
    message = f"{timestamp_ms}{method.upper()}{path_no_query}".encode("utf-8")
    if isinstance(private_key, ed25519.Ed25519PrivateKey):
        signature = private_key.sign(message)
    else:  # RSA-PSS SHA-256
        signature = private_key.sign(
            message,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.DIGEST_LENGTH),
            hashes.SHA256(),
        )
    return {
        "KALSHI-ACCESS-KEY": key_id,
        "KALSHI-ACCESS-TIMESTAMP": str(timestamp_ms),
        "KALSHI-ACCESS-SIGNATURE": base64.b64encode(signature).decode("utf-8"),
    }


def normalize_pem(pem: str) -> str:
    """Repair common secret-storage mangling (literal \\n, quotes, CRLF).

    Learned from CI evidence 2026-12-25: the repo's Kalshi secret needed
    DER/base64 fallbacks and framing repair; plain-PEM-only loading failed
    the auth-check step while other sessions' checks passed. Key material
    is never logged — only framing is repaired.
    """
    text = (pem or "").strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in ("'", '"'):
        text = text[1:-1].strip()
    text = text.replace("\\\\n", "\n")  # double-escaped first
    while "\\n" in text:               # literal backslash-n
        text = text.replace("\\n", "\n")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    return "\n".join(lines) + "\n"


def pem_header(pem: str) -> str:
    """First PEM framing line (structural, safe to log)."""
    for line in normalize_pem(pem).splitlines():
        if "BEGIN" in line:
            return line
    return "(no PEM BEGIN line found)"


def load_private_key(pem: str):
    """Load an Ed25519/RSA private key from PEM, literal-\\n PEM, base64(PEM),
    or base64(DER) secret encodings. Raises ValueError with framing-only
    diagnostics (never key material) when nothing parses."""
    from cryptography.hazmat.primitives.serialization import (
        load_der_private_key,
        load_pem_private_key,
    )

    errors: list[str] = []
    normalized = normalize_pem(pem)
    try:
        return load_pem_private_key(normalized.encode("utf-8"), password=None)
    except Exception as exc:
        errors.append(f"PEM: {type(exc).__name__}")
    # Fallbacks: secrets stored as base64 (of DER or of PEM text)
    compact = "".join((pem or "").split()).strip("'\"")
    try:
        decoded = base64.b64decode(compact, validate=False)
    except Exception as exc:
        decoded = b""
        errors.append(f"b64decode: {type(exc).__name__}")
    if decoded:
        if b"BEGIN" in decoded:
            try:
                return load_pem_private_key(decoded, password=None)
            except Exception as exc:
                errors.append(f"b64->PEM: {type(exc).__name__}")
        try:
            return load_der_private_key(decoded, password=None)
        except Exception as exc:
            errors.append(f"DER: {type(exc).__name__}")
        try:
            body = base64.b64encode(decoded).decode()
            wrapped = ("\n".join([
                "-----BEGIN PRIVATE KEY-----",
                *[body[i:i + 64] for i in range(0, len(body), 64)],
                "-----END PRIVATE KEY-----", ""]))
            return load_pem_private_key(wrapped.encode(), password=None)
        except Exception as exc:
            errors.append(f"DER-as-PEM: {type(exc).__name__}")
    raise ValueError(
        f"Could not parse Kalshi private key (header: {pem_header(pem)}; "
        f"attempts: {'; '.join(errors)}; compact_len={len(compact)}). "
        "Re-copy the full PEM block from Kalshi demo API settings."
    )

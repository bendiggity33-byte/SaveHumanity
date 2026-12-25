# file-uid: f2d4698b6d419b21 (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Pure-Python Ed25519 (RFC 8032) signing — stdlib only, no dependencies.

Implements the reference algorithm from RFC 8032 so Kalshi demo request
signing works in any minimal environment (GitHub Actions, Windows, ...).
Verified against the RFC 8032 test vectors in tests/test_core.py.

Kalshi detail (docs.kalshi.com): sign ``timestamp_ms + METHOD + path`` (path
without query string); Ed25519 keys sign the message directly; base64-encode.
Private keys arrive as PKCS#8 PEM (``BEGIN PRIVATE KEY``); we extract the
32-byte seed from the DER. Raw 32-byte seed files are also accepted.
RSA keys are detected and rejected here with a pointer to the optional
``cryptography``-based path in kalshi_client.py.
"""
from __future__ import annotations

import base64
import hashlib
import re

_q = 2**255 - 19
_l = 2**252 + 27742317777372353535851937790883648493
_d = (-121665 * pow(121666, _q - 2, _q)) % _q
_I = pow(2, (_q - 1) // 4, _q)


def _xrecover(y: int) -> int:
    xx = (y * y - 1) * pow(_d * y * y + 1, _q - 2, _q) % _q
    x = pow(xx, (_q + 3) // 8, _q)
    if (x * x - xx) % _q != 0:
        x = (x * _I) % _q
    if x % 2 != 0:
        x = _q - x
    return x


_By = (4 * pow(5, _q - 2, _q)) % _q
_Bx = _xrecover(_By)
_B = (_Bx % _q, _By % _q)


def _edwards(P, Q):
    x1, y1 = P
    x2, y2 = Q
    t = _d * x1 * x2 * y1 * y2 % _q
    x3 = (x1 * y2 + x2 * y1) * pow(1 + t, _q - 2, _q) % _q
    y3 = (y1 * y2 + x1 * x2) * pow(1 - t, _q - 2, _q) % _q
    return x3, y3


def _scalarmult(P, e: int):
    if e == 0:
        return (0, 1)
    Q = _scalarmult(P, e // 2)
    Q = _edwards(Q, Q)
    if e & 1:
        Q = _edwards(Q, P)
    return Q


def _encodeint(y: int) -> bytes:
    return y.to_bytes(32, "little")


def _encodepoint(P) -> bytes:
    x, y = P
    bits = [(y >> i) & 1 for i in range(255)] + [x & 1]
    return bytes(sum(bits[i * 8 + j] << j for j in range(8)) for i in range(32))


def _decodeint(s: bytes) -> int:
    return int.from_bytes(s, "little")


def _hint(m: bytes) -> int:
    return int.from_bytes(hashlib.sha512(m).digest(), "little")


def _clamp(h: bytes) -> int:
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= (1 << 254)
    return a


def public_key_from_seed(seed: bytes) -> bytes:
    if len(seed) != 32:
        raise ValueError("Ed25519 seed must be 32 bytes")
    h = hashlib.sha512(seed).digest()
    a = _clamp(h)
    return _encodepoint(_scalarmult(_B, a))


def sign(seed: bytes, message: bytes) -> bytes:
    """Return the 64-byte Ed25519 signature of ``message`` under ``seed``."""
    if len(seed) != 32:
        raise ValueError("Ed25519 seed must be 32 bytes")
    h = hashlib.sha512(seed).digest()
    a = _clamp(h)
    A = _encodepoint(_scalarmult(_B, a))
    r = _hint(h[32:] + message) % _l
    R = _encodepoint(_scalarmult(_B, r))
    S = (r + _hint(R + A + message) * a) % _l
    return R + _encodeint(S)


def verify(public_key: bytes, message: bytes, signature: bytes) -> bool:
    if len(public_key) != 32 or len(signature) != 64:
        return False
    try:
        R_enc, S = signature[:32], _decodeint(signature[32:])
        if S >= _l:
            return False
        # Decode public key point (y from bits 0..254, x sign bit 255).
        y = _decodeint(public_key) & ((1 << 255) - 1)
        x = _xrecover(y)
        if public_key[31] & 0x80:
            x = _q - x
        A = (x % _q, y % _q)
        # Decode R point.
        yr = _decodeint(R_enc) & ((1 << 255) - 1)
        xr = _xrecover(yr)
        if R_enc[31] & 0x80:
            xr = _q - xr
        R = (xr % _q, yr % _q)
        # Check [S]B == R + [H(R,A,M)]A
        lhs = _scalarmult(_B, S)
        rhs = _edwards(R, _scalarmult(A, _hint(R_enc + public_key + message) % _l))
        return lhs == rhs
    except Exception:
        return False


def normalize_key_text(text: str) -> str:
    """Secrets are often pasted with literal \\n escapes or surrounding quotes."""
    t = (text or "").strip().lstrip("\ufeff")
    if len(t) >= 2 and t[0] == t[-1] and t[0] in "\"'":
        t = t[1:-1].strip()
    return t.replace("\\r\\n", "\n").replace("\\n", "\n").replace("\\r", "\n")


def describe_key_shape(pem_text: str) -> dict:
    """Safe diagnostics only: lengths, header type, framing flags. Never content."""
    t = normalize_key_text(pem_text)
    import re as _re
    m = _re.search(r"-----BEGIN ([^-]+)-----", t)
    return {
        "length_chars": len(t),
        "header": m.group(1).strip() if m else None,
        "has_end_marker": "-----END " in t,
        "line_count": t.count("\n") + 1,
        "had_literal_escapes": "\\n" in (pem_text or ""),
        "looks_like_uuid_key_id": bool(_re.fullmatch(r"[0-9a-fA-F-]{36}", (pem_text or "").strip())),
    }


def seed_from_pem(pem_text: str) -> bytes:
    """Extract the 32-byte Ed25519 seed from PKCS#8 PEM (or a raw seed file)."""
    text = normalize_key_text(pem_text)
    if "BEGIN PUBLIC KEY" in text:
        raise ValueError(
            "A PUBLIC key was supplied where the PRIVATE key is required. "
            "Kalshi shows the private key once at creation/download; re-create a "
            "demo API key and store its private key (BEGIN PRIVATE KEY) in the secret.")
    if "BEGIN RSA" in text or "BEGIN PRIVATE KEY" in text and "RSA" in text:
        raise ValueError(
            "RSA private key detected. Kalshi Ed25519 keys are required here; "
            "install the optional 'cryptography' package for the RSA-PSS path "
            "(see kalshi_client.load_signer)."
        )
    m = re.search(r"-----BEGIN [^-]+-----([A-Za-z0-9+/=\s]+)-----END", text)
    if m:
        der = base64.b64decode(re.sub(r"\s+", "", m.group(1)))
        # PKCS#8 Ed25519: OCTET STRING(0x22) wrapping OCTET STRING seed:
        # ... 04 22 04 20 <32-byte seed>
        idx = der.rfind(b"\x04\x22\x04\x20")
        if idx >= 0 and len(der) >= idx + 36:
            return der[idx + 4 : idx + 36]
        # Fall back: last 32 bytes of a 34-byte-wrapped seed structure.
        idx = der.rfind(b"\x04\x20")
        if idx >= 0 and len(der) >= idx + 34:
            return der[idx + 2 : idx + 34]
        raise ValueError("Could not locate Ed25519 seed inside PEM/DER key")
    compact = re.sub(r"\s+", "", text)
    if re.fullmatch(r"[A-Za-z0-9+/=]+", compact) and len(compact) >= 60:
        # Headerless DER (base64): scan for the PKCS#8 seed wrapper directly.
        try:
            der = base64.b64decode(compact)
        except Exception:
            der = b""
        idx = der.rfind(b"\x04\x22\x04\x20")
        if idx >= 0 and len(der) >= idx + 36:
            return der[idx + 4 : idx + 36]
        if len(der) == 32:
            return der
    raw = base64.b64decode(text) if re.fullmatch(r"[A-Za-z0-9+/=]+", text.replace("\n", "")) else text.encode()
    if len(raw) == 32:
        return raw
    if len(text) == 64 and re.fullmatch(r"[0-9a-fA-F]{64}", text):
        return bytes.fromhex(text)
    raise ValueError("Unrecognised private key format (expected PKCS#8 PEM or 32-byte seed)")


def sign_kalshi_message(seed: bytes, timestamp_ms: str, method: str, path: str) -> str:
    """Kalshi signature: base64(Ed25519(timestamp + METHOD + path_no_query))."""
    path_no_query = path.split("?")[0]
    msg = f"{timestamp_ms}{method.upper()}{path_no_query}".encode("utf-8")
    return base64.b64encode(sign(seed, msg)).decode("ascii")

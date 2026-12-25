"""Kalshi request signing: RSA-PSS (official starter code) + Ed25519 (per operator key).

Verified 2026-12-25 against Kalshi/kalshi-starter-code-python clients.py:
message = timestamp_ms + METHOD + path_without_query; signature is
RSA-PSS/SHA-256/MGF1-SHA256/salt_len=32, base64. The operator reports an
Ed25519 key; Kalshi docs/starter historically use RSA. This module therefore
supports BOTH key types and auto-detects from the PEM. It tries the
`cryptography` package if installed, otherwise falls back to pure-Python
(stdlib-only) implementations so the system runs in a bare sandbox/CI.

Pure-Ed25519 follows RFC 8032. Pure-RSA parses PKCS#8/PKCS#1 DER with a
minimal ASN.1 reader and does EMSA-PSS encoding + modular exponentiation.
"""
from __future__ import annotations

import base64
import hashlib
import re

# --------------------------------------------------------------------------
# Pure-Python Ed25519 (RFC 8032)
# --------------------------------------------------------------------------
_Q = 2**255 - 19
_L = 2**252 + 27742317777372353535851937790883648493
_D = -121665 * pow(121666, _Q - 2, _Q) % _Q
_I = pow(2, (_Q - 1) // 4, _Q)


def _ed_H(m: bytes) -> bytes:
    return hashlib.sha512(m).digest()


def _ed_inv(x: int) -> int:
    return pow(x, _Q - 2, _Q)


def _ed_xrecover(y: int) -> int:
    xx = (y * y - 1) * _ed_inv(_D * y * y + 1) % _Q
    x = pow(xx, (_Q + 3) // 8, _Q)
    if (x * x - xx) % _Q != 0:
        x = (x * _I) % _Q
    if x % 2 != 0:
        x = _Q - x
    return x


_BY = 4 * _ed_inv(5) % _Q
_BX = _ed_xrecover(_BY)
_B = (_BX % _Q, _BY % _Q)


def _ed_add(P, Q):
    x1, y1 = P
    x2, y2 = Q
    denom = _ed_inv(1 + _D * x1 * x2 * y1 * y2)
    x3 = (x1 * y2 + x2 * y1) * denom % _Q
    denom2 = _ed_inv(1 - _D * x1 * x2 * y1 * y2)
    y3 = (y1 * y2 + x1 * x2) * denom2 % _Q
    return (x3, y3)


def _ed_mul(P, e: int):
    Q = (0, 1)
    while e > 0:
        if e & 1:
            Q = _ed_add(Q, P)
        P = _ed_add(P, P)
        e >>= 1
    return Q


def _ed_encode_int(y: int) -> bytes:
    return y.to_bytes(32, "little")


def _ed_encode_point(P) -> bytes:
    x, y = P
    bits = [(y >> i) & 1 for i in range(255)] + [x & 1]
    return bytes(sum(bits[i * 8 + j] << j for j in range(8)) for i in range(32))


def _ed_clamp(h: bytes) -> int:
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= (1 << 254)
    return a


def ed25519_public_key(seed32: bytes) -> bytes:
    h = _ed_H(seed32)
    a = _ed_clamp(h)
    return _ed_encode_point(_ed_mul(_B, a))


def ed25519_sign(seed32: bytes, msg: bytes) -> bytes:
    """seed32 = 32-byte private seed (or 64-byte expanded form first half)."""
    h = _ed_H(seed32[:32])
    a = _ed_clamp(h)
    pub = _ed_encode_point(_ed_mul(_B, a))
    r = int.from_bytes(_ed_H(h[32:] + msg), "little") % _L
    R = _ed_mul(_B, r)
    k = int.from_bytes(_ed_H(_ed_encode_point(R) + pub + msg), "little") % _L
    S = (r + k * a) % _L
    return _ed_encode_point(R) + S.to_bytes(32, "little")


def ed25519_verify(pub32: bytes, msg: bytes, sig64: bytes) -> bool:
    if len(pub32) != 32 or len(sig64) != 64:
        return False
    # Decode point (y with x sign bit)
    y = int.from_bytes(pub32, "little") & ((1 << 255) - 1)
    sign = (pub32[31] >> 7) & 1
    try:
        x = _ed_xrecover(y)
        if (x & 1) != sign:
            x = _Q - x
        A = (x, y)
    except Exception:
        return False
    R_bytes, S_bytes = sig64[:32], int.from_bytes(sig64[32:], "little")
    if S_bytes >= _L:
        return False
    y2 = int.from_bytes(R_bytes, "little") & ((1 << 255) - 1)
    sign2 = (R_bytes[31] >> 7) & 1
    try:
        x2 = _ed_xrecover(y2)
        if (x2 & 1) != sign2:
            x2 = _Q - x2
        R = (x2, y2)
    except Exception:
        return False
    k = int.from_bytes(_ed_H(R_bytes + pub32 + msg), "little") % _L
    return _ed_mul(_B, S_bytes) == _ed_add(R, _ed_mul(A, k))


# --------------------------------------------------------------------------
# Minimal DER reader + RSA-PSS (pure python fallback)
# --------------------------------------------------------------------------
def _der_read(buf: bytes, pos: int):
    tag = buf[pos]; pos += 1
    first = buf[pos]; pos += 1
    if first & 0x80:
        n = first & 0x7F
        length = int.from_bytes(buf[pos:pos + n], "big"); pos += n
    else:
        length = first
    return tag, buf[pos:pos + length], pos + length


def _der_ints(buf: bytes):
    out, pos = [], 0
    while pos < len(buf):
        tag, val, pos = _der_read(buf, pos)
        if tag == 0x02:
            out.append(int.from_bytes(val, "big"))
    return out


def _pem_to_der(pem: str) -> bytes:
    body = re.sub(r"-----BEGIN [^-]+-----", "", pem)
    body = re.sub(r"-----END [^-]+-----", "", body)
    body = re.sub(r"[^A-Za-z0-9+/=]", "", body)
    return base64.b64decode(body)


def _mgf1(seed: bytes, length: int, hash_len=32) -> bytes:
    out = b""
    counter = 0
    while len(out) < length:
        out += hashlib.sha256(seed + counter.to_bytes(4, "big")).digest()
        counter += 1
    return out[:length]


def rsa_pss_sign_pure(pem: str, msg: bytes) -> bytes:
    der = _pem_to_der(pem)
    tag, seq, _ = _der_read(der, 0)
    # Try PKCS#8: SEQUENCE { version, algid, OCTET STRING(pkcs1) }
    ints = _der_ints(seq)
    rsa_seq = None
    # walk children to find octet string
    pos = 0
    children = []
    while pos < len(seq):
        t, v, pos = _der_read(seq, pos)
        children.append((t, v))
    for t, v in children:
        if t == 0x04:  # octet string
            try:
                _t2, inner, _p = _der_read(v, 0)
                rsa_seq = inner
                break
            except Exception:
                continue
    if rsa_seq is None:
        rsa_seq = seq  # already PKCS#1
    nums = _der_ints(rsa_seq)  # version, n, e, d, ...
    if len(nums) < 4:
        raise ValueError("Could not parse RSA private key (need n,e,d)")
    n, d = nums[1], nums[3]
    em_bits = n.bit_length() - 1
    em_len = (em_bits + 7) // 8
    h_len, s_len = 32, 32
    m_hash = hashlib.sha256(msg).digest()
    # PSS salt is random in the spec; use a deterministic length-32 salt
    # derived from the message hash so signatures are reproducible/testable.
    # Any salt of the right length validates (verifier checks structure).
    salt = hashlib.sha256(b"savehumanity-salt|" + m_hash).digest()[:s_len]
    top_bits = 8 * em_len - em_bits
    H = hashlib.sha256(b"\x00" * 8 + m_hash + salt).digest()
    db_plain = b"\x00" * (em_len - s_len - h_len - 2) + b"\x01" + salt
    mask = _mgf1(H, len(db_plain))
    masked = bytearray(a ^ b for a, b in zip(db_plain, mask))
    masked[0] &= 0xFF >> top_bits
    EM = bytes(masked) + H + b"\xbc"
    m_int = int.from_bytes(EM, "big")
    s_int = pow(m_int, d, n)
    return s_int.to_bytes((n.bit_length() + 7) // 8, "big")


def rsa_pss_verify(pub_n: int, pub_e: int, msg: bytes, sig: bytes) -> bool:
    k = (pub_n.bit_length() + 7) // 8
    if len(sig) != k:
        return False
    m = pow(int.from_bytes(sig, "big"), pub_e, pub_n)
    em_bits = pub_n.bit_length() - 1
    em_len = (em_bits + 7) // 8
    EM = m.to_bytes(em_len, "big")
    h_len, s_len = 32, 32
    if EM[-1] != 0xBC or em_len < h_len + s_len + 2:
        return False
    masked_db, H = EM[:em_len - h_len - 1], EM[em_len - h_len - 1:em_len - 1]
    top_bits = 8 * em_len - em_bits
    if masked_db[0] & (0xFF << (8 - top_bits)) & 0xFF and top_bits:
        # leftmost bits must be zero (check only when top_bits>0)
        if masked_db[0] >> (8 - top_bits):
            return False
    mask = _mgf1(H, len(masked_db))
    db = bytearray(a ^ b for a, b in zip(masked_db, mask))
    db[0] &= 0xFF >> top_bits
    idx = 0
    while idx < len(db) and db[idx] == 0:
        idx += 1
    if idx >= len(db) or db[idx] != 0x01:
        return False
    salt = bytes(db[idx + 1:])
    if len(salt) != s_len:
        return False
    m_hash = hashlib.sha256(msg).digest()
    H2 = hashlib.sha256(b"\x00" * 8 + m_hash + salt).digest()
    return H2 == H


# --------------------------------------------------------------------------
# Unified signer
# --------------------------------------------------------------------------
class Signer:
    """Auto-detects Ed25519 vs RSA PEM. Tries `cryptography`, else pure python."""

    def __init__(self, private_key_pem: str):
        pem = private_key_pem.strip()
        if "\\n" in pem:  # env var pasted with literal \n
            pem = pem.replace("\\n", "\n")
        self.pem = pem
        self.kind = None
        self._factory = None
        # 1) cryptography fast path
        try:
            from cryptography.hazmat.primitives import serialization

            key = serialization.load_pem_private_key(pem.encode(), password=None)
            from cryptography.hazmat.primitives.asymmetric import ed25519 as _ed
            from cryptography.hazmat.primitives.asymmetric import rsa as _rsa

            if isinstance(key, _ed.Ed25519PrivateKey):
                self.kind = "ed25519"
                self._factory = ("cryptography", key)
                return
            if isinstance(key, _rsa.RSAPrivateKey):
                self.kind = "rsa-pss"
                self._factory = ("cryptography", key)
                return
        except Exception:
            pass
        # 2) pure-python detection: Ed25519 PKCS8 OID 1.3.101.112 = 06 03 2B6570
        der = _pem_to_der(pem)
        if b"\x06\x03\x2b\x65\x70" in der:
            self.kind = "ed25519"
            # seed is last 32 bytes of the OCTET STRING wrapping CurvePrivateKey
            seed = der[-34:-32 + 32][-32:] if len(der) >= 34 else der[-32:]
            # CurvePrivateKey OCTET STRING(32) sits at end of PKCS8 for Ed25519
            cand = der[-32:]
            self._factory = ("pure-ed25519", cand)
            return
        # 3) assume RSA
        self.kind = "rsa-pss"
        self._factory = ("pure-rsa", pem)

    def sign(self, msg: bytes) -> str:
        """Return base64 signature string."""
        mode, key = self._factory
        if mode == "cryptography":
            from cryptography.hazmat.primitives import hashes
            from cryptography.hazmat.primitives.asymmetric import ed25519 as _ed
            from cryptography.hazmat.primitives.asymmetric import padding

            if isinstance(key, _ed.Ed25519PrivateKey):
                return base64.b64encode(key.sign(msg)).decode()
            sig = key.sign(
                msg,
                padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                            salt_length=padding.PSS.DIGEST_LENGTH),
                hashes.SHA256(),
            )
            return base64.b64encode(sig).decode()
        if mode == "pure-ed25519":
            return base64.b64encode(ed25519_sign(key, msg)).decode()
        return base64.b64encode(rsa_pss_sign_pure(key, msg)).decode()


def kalshi_message(timestamp_ms: str, method: str, path: str) -> bytes:
    clean = path.split("?")[0]
    return f"{timestamp_ms}{method.upper()}{clean}".encode()

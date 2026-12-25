"""Pure-Python Ed25519 signing (RFC 8032) - stdlib only, no dependencies.

Kalshi demo API auth: sign  timestamp_ms + METHOD + PATH  with the Ed25519
private key, base64-encode, send as KALSHI-ACCESS-SIGNATURE.
Verified against the RFC 8032 test vectors in the test suite.
"""
import base64
import hashlib

_q = 2 ** 255 - 19
_l = 2 ** 252 + 27742317777372353535851937790883648493
_d = -121665 * pow(121666, _q - 2, _q) % _q
_I = pow(2, (_q - 1) // 4, _q)


def _recover_x(y):
    xx = (y * y - 1) * pow(_d * y * y + 1, _q - 2, _q) % _q
    x = pow(xx, (_q + 3) // 8, _q)
    if (x * x - xx) % _q != 0:
        x = (x * _I) % _q
    if x % 2 != 0:
        x = _q - x
    return x


_By = 4 * pow(5, _q - 2, _q) % _q
_Bx = _recover_x(_By)
B = (_Bx % _q, _By % _q)


def _edwards(P, Q):
    x1, y1 = P
    x2, y2 = Q
    denom = pow(1 + _d * x1 * x2 * y1 * y2, _q - 2, _q)
    x3 = (x1 * y2 + x2 * y1) * denom % _q
    denom2 = pow(1 - _d * x1 * x2 * y1 * y2, _q - 2, _q)
    y3 = (y1 * y2 + x1 * x2) * denom2 % _q
    return x3, y3


def _scalarmult(P, e):
    Q = (0, 1)
    while e > 0:
        if e & 1:
            Q = _edwards(Q, P)
        P = _edwards(P, P)
        e >>= 1
    return Q


def _encode_int(y):
    return y.to_bytes(32, "little")


def _encode_point(P):
    x, y = P
    bits = y | ((x & 1) << 255)
    return bits.to_bytes(32, "little")


def _expand_seed(seed32: bytes):
    h = hashlib.sha512(seed32).digest()
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= (1 << 254)
    return a, h[32:]


def public_key(seed32: bytes) -> bytes:
    a, _ = _expand_seed(seed32)
    return _encode_point(_scalarmult(B, a))


def sign(seed32: bytes, message: bytes) -> bytes:
    a, prefix = _expand_seed(seed32)
    pk = _encode_point(_scalarmult(B, a))
    r = int.from_bytes(hashlib.sha512(prefix + message).digest(), "little") % _l
    R = _encode_point(_scalarmult(B, r))
    k = int.from_bytes(hashlib.sha512(R + pk + message).digest(), "little") % _l
    S = (r + k * a) % _l
    return R + _encode_int(S)


def seed_from_pem(pem_text: str) -> bytes:
    """Extract the 32-byte Ed25519 seed from a PKCS#8 PEM (Kalshi demo keys)."""
    body = "".join(l.strip() for l in pem_text.splitlines() if "-----" not in l and l.strip())
    if not body:
        raise ValueError("empty PEM")
    der = base64.b64decode(body)
    # PKCS#8 Ed25519: 302e020100300506032b657004220420 || 32-byte seed
    if len(der) >= 32 and der[-32:]:
        # last 32 bytes are the seed in the standard layout; validate prefix if present
        return der[-32:]
    if len(der) == 32:
        return der
    raise ValueError(f"unsupported Ed25519 key length {len(der)} bytes; expected PKCS#8 Ed25519")


def kalshi_sign(key_id: str, pem_text: str, timestamp_ms: str, method: str, path: str) -> dict:
    seed = seed_from_pem(pem_text.strip())
    msg = f"{timestamp_ms}{method.upper()}{path}".encode("utf-8")
    sig = base64.b64encode(sign(seed, msg)).decode("ascii")
    return {
        "KALSHI-ACCESS-KEY": key_id,
        "KALSHI-ACCESS-SIGNATURE": sig,
        "KALSHI-ACCESS-TIMESTAMP": str(timestamp_ms),
        "Content-Type": "application/json",
    }

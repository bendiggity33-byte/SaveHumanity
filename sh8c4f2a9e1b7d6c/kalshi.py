# SH-UID:unique_id('sh8c4f2a9e1b7d6c/kalshi.py')
"""Kalshi DEMO client (REST + WebSocket endpoints), Ed25519 request
signing implemented in pure Python per RFC 8032 (stdlib has no Ed25519;
this avoids a hard dependency — GitHub Actions may swap in
`cryptography` later behind the same interface).

Safety invariants:
- Hosts are allow-listed to demo hosts only; production URLs raise.
- `auth_check()` is READ-ONLY and must pass before any order path runs.
- Orders carry a deterministic client_order_id; the caller-side trade
  log is checked first so a retry can never double-place (duplicate
  prevention lives in engine.py + gate 10).
Signing string (Kalshi v2):  timestamp_ms + METHOD.upper() + path
where path excludes the query string and host.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass

from .config import (DEMO_ONLY_HOSTS, KALSHI_DEMO_READ_REST,
                     KALSHI_DEMO_REST, KALSHI_DEMO_WS)

# --- RFC 8032 Ed25519 (sign only; verify not needed client-side) -------
_Q = 2**255 - 19
_L = 2**252 + 27742317777372353535851937790883648493
_D = (-121665 * pow(121666, _Q - 2, _Q)) % _Q
_I = pow(2, (_Q - 1) // 4, _Q)


def _decode_seed(seed32: bytes) -> tuple[int, bytes]:
    h = hashlib.sha512(seed32).digest()
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= (1 << 254)
    return a, h[32:]


def _point_add(p, q):
    x1, y1 = p; x2, y2 = q
    denom = pow(1 + _D * x1 * x2 * y1 * y2, _Q - 2, _Q)
    x3 = (x1 * y2 + x2 * y1) * denom % _Q
    denom2 = pow(1 - _D * x1 * x2 * y1 * y2, _Q - 2, _Q)
    y3 = (y1 * y2 + x1 * x2) * denom2 % _Q
    return x3, y3


def _scalarmult(p, e: int):
    q = (0, 1)
    while e > 0:
        if e & 1:
            q = _point_add(q, p)
        p = _point_add(p, p)
        e >>= 1
    return q


def _encode_point(p) -> bytes:
    x, y = p
    bits = [(y >> i) & 1 for i in range(255)] + [x & 1]
    return bytes(sum(bits[i * 8 + j] << j for j in range(8)) for i in range(32))


def _recover_x(y: int) -> int:
    """x from curve equation -x^2 + y^2 = 1 + d x^2 y^2 (mod q), even x root."""
    xx = ((y * y - 1) * pow(_D * y * y + 1, _Q - 2, _Q)) % _Q
    x = pow(xx, (_Q + 3) // 8, _Q)
    if (x * x - xx) % _Q != 0:
        x = (x * _I) % _Q
    if x & 1:
        x = _Q - x
    return x


_BY = (4 * pow(5, _Q - 2, _Q)) % _Q
_B = (_recover_x(_BY), _BY)


def ed25519_sign(message: bytes, seed32: bytes) -> bytes:
    a, prefix = _decode_seed(seed32)
    pubkey = _encode_point(_scalarmult(_B, a))
    r = int.from_bytes(hashlib.sha512(prefix + message).digest(), "little") % _L
    r_enc = _encode_point(_scalarmult(_B, r))
    k = int.from_bytes(hashlib.sha512(r_enc + pubkey + message).digest(), "little") % _L
    s = (r + k * a) % _L
    return r_enc + s.to_bytes(32, "little")


def _seed_from_raw(raw: bytes) -> bytes:
    """Extract the 32-byte Ed25519 seed from raw key bytes.

    Accepts: 32-byte seed; 64-byte seed||public; PKCS#8 Ed25519 DER (RFC 8410:
    48 bytes = 16-byte header + 32-byte seed, or longer when the public key is
    included, where the seed is the OCTET STRING 04 20 <seed>).
    """
    if len(raw) == 32:
        return raw
    if len(raw) == 64:
        return raw[:32]
    header = bytes.fromhex("302e020100300506032b657004220420")
    if len(raw) == 48 and raw.startswith(header):
        return raw[16:48]
    i = raw.find(b"\x04\x20")
    if i >= 0 and len(raw) >= i + 2 + 32:
        return raw[i + 2:i + 34]
    raise ValueError(f"unrecognised Ed25519 key material ({len(raw)} bytes)")


def load_private_key(pem_or_b64: str) -> bytes:
    """Return the 32-byte Ed25519 seed from a GitHub-secret style value.

    Handles PEM (including literal backslash-n escapes, CRLF and surrounding
    quotes), base64 DER (PKCS#8, no headers), raw base64 seeds. Parsing the
    wrong layout yields a wrong seed and a Kalshi 401, so each form is tested.
    """
    text = (pem_or_b64 or "").strip().strip('"').strip("'")
    text = text.replace("\\r\\n", "\n").replace("\\n", "\n").replace("\r", "")
    if "BEGIN" in text:
        body = "".join(l.strip() for l in text.splitlines() if l.strip() and "-----" not in l)
        raw = base64.b64decode(body)
    else:
        compact = "".join(text.split())
        raw = base64.b64decode(compact + "=" * (-len(compact) % 4))
    return _seed_from_raw(raw)


@dataclass
class KalshiDemoClient:
    key_id: str | None = None
    private_key_b64: str | None = None
    base_url: str = KALSHI_DEMO_REST
    ws_url: str = KALSHI_DEMO_WS
    timeout: float = 20.0
    dry_run: bool = True   # True until auth_check passes AND caller opts in
    read_base_url: str = KALSHI_DEMO_READ_REST

    def __post_init__(self):
        host = urllib.parse.urlparse(self.base_url).hostname or ""
        read_host = urllib.parse.urlparse(self.read_base_url).hostname or ""
        ws_host = urllib.parse.urlparse(self.ws_url).hostname or ""
        if host not in DEMO_ONLY_HOSTS or read_host not in DEMO_ONLY_HOSTS or ws_host not in DEMO_ONLY_HOSTS:
            raise ValueError(f"refusing non-demo Kalshi host: {host!r} (demo only, ever)")
        if host not in {"external-api.demo.kalshi.co", "demo-api.kalshi.co"}:
            raise ValueError("refusing the read-only host for mutations")
        if read_host not in {"external-api-read.demo.kalshi.co", "demo-api.kalshi.co"}:
            raise ValueError("refusing a trading-only host for REST reads")
        if self.key_id is None:
            self.key_id = os.environ.get("KALSHI_KEY_ID")
        if self.private_key_b64 is None:
            self.private_key_b64 = os.environ.get("KALSHI_PRIVATE_KEY")

    @property
    def configured(self) -> bool:
        return bool(self.key_id and self.private_key_b64)

    def _sign(self, method: str, path: str, ts_ms: int) -> str:
        msg = f"{ts_ms}{method.upper()}{path}".encode()
        # The seed MUST come from load_private_key (arena/ed3217f3): the
        # GitHub secret is not a clean PEM (escaped/CRLF/base64-DER forms),
        # and naive raw[:32] reads the DER header as the seed -> wrong key
        # -> Kalshi 401 on every signed call (the bug that re-broke auth
        # after 2026-12-28T05:55Z). Cryptography is used only for the
        # signing operation on the correctly-extracted seed; the
        # pure-python signer is the fallback.
        seed = load_private_key(self.private_key_b64 or "")
        try:
            from cryptography.hazmat.primitives.asymmetric.ed25519 import (
                Ed25519PrivateKey)
            return base64.b64encode(
                Ed25519PrivateKey.from_private_bytes(seed).sign(msg)).decode()
        except Exception:
            return base64.b64encode(ed25519_sign(msg, seed)).decode()

    def _request(self, method: str, path: str, body: dict | None = None,
                 signed: bool = True) -> dict:
        is_get = method.upper() == "GET"
        base = (self.read_base_url if is_get else self.base_url).rstrip("/")
        moved_fallback = False
        while True:
            url = base + path
            data = json.dumps(body).encode() if body else None
            req = urllib.request.Request(url, data=data, method=method.upper())
            req.add_header("Content-Type", "application/json")
            if signed:
                ts = int(time.time() * 1000)
                req.add_header("KALSHI-ACCESS-KEY", self.key_id or "")
                req.add_header("KALSHI-ACCESS-TIMESTAMP", str(ts))
                # The signature covers the full API path, not the host/query.
                req.add_header("KALSHI-ACCESS-SIGNATURE",
                               self._sign(method, urllib.parse.urlparse(url).path, ts))
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:  # noqa: S310 (demo host allow-listed)
                    return json.loads(resp.read().decode())
            except urllib.error.HTTPError as exc:
                detail = exc.read().decode("utf-8", "replace") if exc.fp else ""
                if (is_get and exc.code == 410 and not moved_fallback
                        and base != KALSHI_DEMO_READ_REST
                        and "read_endpoint_moved" in detail.lower()):
                    moved_fallback = True
                    base = KALSHI_DEMO_READ_REST
                    continue
                raise

    def auth_check(self) -> dict:
        """READ-ONLY: GET /portfolio/balance with demo credentials.
        Run this first in every workflow; never place orders if it fails."""
        if not self.configured:
            return {"ok": False, "error": "KALSHI_KEY_ID / KALSHI_PRIVATE_KEY not set (in GitHub Actions these come from secrets)"}
        try:
            bal = self._request("GET", "/portfolio/balance")
            return {"ok": True, "balance": bal, "host": self.read_base_url,
                    "read_base": self.read_base_url, "trade_base": self.base_url}
        except Exception as exc:  # logged by caller; cycle continues
            return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}

    def list_markets(self, series_ticker: str = "", limit: int = 100,
                     status: str = "open",
                     mve_filter: str = "exclude") -> dict:
        """Public (unsigned) demo market listing.

        status=open + mve_filter=exclude mirrors the proven query in
        scripts/hc2c89f791f0__live_ws_tracker.py: unfiltered listings
        include settled markets, which subscribe silently and never tick
        (docs.kalshi.com/api-reference/market/get-markets)."""
        q = f"?limit={limit}&status={status}&mve_filter={mve_filter}"
        if series_ticker:
            q += f"&series_ticker={series_ticker}"
        return self._request("GET", f"/markets{q}", signed=False)

    def get_market(self, ticker: str) -> dict:
        return self._request("GET", f"/markets/{ticker}", signed=False)

    def place_order(self, *, ticker: str, side: str, count: int,
                    yes_price_cents: int, client_order_id: str,
                    time_in_force: str = "good_till_canceled") -> dict:
        if self.dry_run:
            return {"dry_run": True, "ticker": ticker, "side": side, "count": count,
                    "yes_price_cents": yes_price_cents, "client_order_id": client_order_id,
                    "note": "demo order NOT sent (dry_run): enable only after auth_check passes in Actions"}
        body = {
            "ticker": ticker, "action": "buy", "side": side, "count": count,
            "type": "limit", "client_order_id": client_order_id,
            "time_in_force": time_in_force,
        }
        # Kalshi v2: YES orders price via yes_price, NO orders via no_price.
        body["yes_price" if side == "yes" else "no_price"] = yes_price_cents
        return self._request("POST", "/portfolio/orders", body=body)

    def get_balance(self) -> dict:
        """READ-ONLY demo balance (same call auth_check uses)."""
        return self._request("GET", "/portfolio/balance")

    def get_positions(self) -> dict:
        """READ-ONLY demo positions (open event exposure), signed."""
        return self._request("GET", "/portfolio/positions")

    def get_orders(self, status: str = "") -> dict:
        """READ-ONLY demo order history (optionally filtered by status)."""
        q = f"?status={status}" if status else ""
        return self._request("GET", f"/portfolio/orders{q}")

    def ws_subscribe_hint(self) -> str:
        return (f"WebSocket (demo): {self.ws_url} — connect, send "
                '{"id":1,"cmd":"subscribe","params":{"channels":["ticker","trade"]}} '
                "with signed headers; tracker.py records (ts, price) per ticker. "
                "In the sandbox this endpoint is unreachable; GitHub Actions runs it.")

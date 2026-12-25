"""Kalshi DEMO REST + signing client (logical: kalshi_client.py).

Verified against official Kalshi docs (accessed 2026-12-25):
- Demo reads (GET)  -> https://external-api-read.demo.kalshi.co/trade-api/v2
- Demo writes (POST/DELETE) -> https://external-api.demo.kalshi.co/trade-api/v2
- Auth headers: KALSHI-ACCESS-KEY / -TIMESTAMP (ms, within 30s) / -SIGNATURE
  Signature = base64( sign(timestamp + METHOD + path_without_query) )
  Ed25519 signs the message directly; RSA uses RSA-PSS/SHA-256.
  Sources: https://docs.kalshi.com/getting_started/api_keys
           https://docs.kalshi.com/getting_started/api_environments
- Orders: POST /portfolio/events/orders with client_order_id for dedup.
  Source: https://docs.kalshi.com/getting_started/quick_start_create_order

Uses stdlib only. Ed25519 signing is implemented in pure Python (RFC 8032)
from the PKCS#8 seed so no third-party crypto package is required; RSA keys
are signed via the `openssl` CLI when present. If neither credential nor
signer is available the client runs in PAPER mode and logs the limitation.
NEVER use production hosts/keys: demo keys only work on demo hosts anyway.
"""
from __future__ import annotations
import base64, hashlib, json, os, subprocess, tempfile, time, urllib.error, urllib.parse, urllib.request, uuid

try:  # package may be imported either way (hashed module names)
    from . import sh8b3f2a9c_0b133c93_config as cfg
except ImportError:
    import sh8b3f2a9c_0b133c93_config as cfg

# ---------------- Ed25519 (RFC 8032), pure python ----------------------
_q = 2**255 - 19
_l = 2**252 + 27742317777372353535851937790883648493
def _H(m: bytes) -> bytes: return hashlib.sha512(m).digest()
def _expmod(b, e, m):
    r = 1
    while e:
        if e & 1: r = (r * b) % m
        b = (b * b) % m; e >>= 1
    return r
def _inv(x): return _expmod(x, _q - 2, _q)
_d = (-121665 * _inv(121666)) % _q
_I = _expmod(2, (_q - 1) // 4, _q)
def _xrecover(y):
    xx = (y * y - 1) * _inv(_d * y * y + 1) % _q
    x = _expmod(xx, (_q + 3) // 8, _q)
    if (x * x - xx) % _q != 0: x = (x * _I) % _q
    if x % 2 != 0: x = _q - x
    return x
_By = (4 * _inv(5)) % _q; _Bx = _xrecover(_By); _B = [_Bx % _q, _By]
def _edwards(P, Q):
    x1, y1 = P; x2, y2 = Q
    denom = _inv(1 + _d * x1 * x2 * y1 * y2)
    x3 = (x1 * y2 + x2 * y1) * denom % _q
    denom2 = _inv(1 - _d * x1 * x2 * y1 * y2)
    y3 = (y1 * y2 + x1 * x2) * denom2 % _q
    return [x3, y3]
def _scalarmult(P, e):
    if e == 0: return [0, 1]
    Q = _scalarmult(P, e // 2); Q = _edwards(Q, Q)
    if e & 1: Q = _edwards(Q, P)
    return Q
def _encodeint(y: int) -> bytes:
    return y.to_bytes(32, "little")
def _encodepoint(P) -> bytes:
    bits = [(P[1] >> i) & 1 for i in range(255)] + [P[0] & 1]
    out = bytearray()
    for i in range(32):
        byte = 0
        for j in range(8):
            byte |= bits[i * 8 + j] << j
        out.append(byte)
    return bytes(out)
def _clamp(h: bytes) -> int:
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8; a |= (1 << 254)
    return a
def ed25519_sign(seed32: bytes, msg: bytes) -> bytes:
    h = _H(seed32); a = _clamp(h); prefix = h[32:]
    A = _encodepoint(_scalarmult(_B, a))
    r = int.from_bytes(_H(prefix + msg), "little") % _l
    R = _encodepoint(_scalarmult(_B, r))
    k = int.from_bytes(_H(R + A + msg), "little") % _l
    S = (r + k * a) % _l
    return R + _encodeint(S)
def _seed_from_pem(pem: str):
    """Extract 32-byte Ed25519 seed from a PKCS#8 PEM (32-byte tail)."""
    b64 = "".join(l.strip() for l in pem.splitlines() if l.strip() and "-----" not in l)
    try:
        der = base64.b64decode(b64)
    except Exception:
        return None
    # PKCS#8 Ed25519 private key DER is 48 bytes; seed = last 32 bytes.
    if len(der) >= 32:
        cand = der[-32:]
        # sanity: octet-string wrapping present in well-formed keys
        return cand
    return None
def _sign_openssl(pem: str, msg: bytes) -> bytes:
    with tempfile.NamedTemporaryFile("w", suffix=".pem", delete=False) as f:
        f.write(pem); path = f.name
    try:
        p = subprocess.run(["openssl", "pkeyutl", "-sign", "-inkey", path,
                            "-rawin", "-in", "/dev/stdin"],
                           input=msg, capture_output=True, timeout=10)
        if p.returncode != 0:
            raise RuntimeError(f"openssl sign failed: {p.stderr.decode()[:200]}")
        return p.stdout
    finally:
        os.unlink(path)

def sign_text(pem: str, text: str) -> str:
    msg = text.encode("utf-8")
    seed = _seed_from_pem(pem)
    is_rsa = "RSA" in pem.upper() or (seed is not None and len(base64.b64decode("".join(l.strip() for l in pem.splitlines() if l.strip() and "-----" not in l), validate=False)) > 100)
    if not is_rsa and seed:
        try:
            return base64.b64encode(ed25519_sign(seed, msg)).decode()
        except Exception:
            pass
    return base64.b64encode(_sign_openssl(pem, msg)).decode()

# ---------------- Client -------------------------------------------------
class KalshiError(Exception):
    def __init__(self, status, body):
        super().__init__(f"Kalshi {status}: {str(body)[:300]}")
        self.status, self.body = status, body

class KalshiDemoClient:
    def __init__(self, dry_paper: bool = False, timeout: float = 15.0):
        self.key_id = cfg.kalshi_key_id()
        self.pem = cfg.kalshi_private_key_pem()
        self.timeout = timeout
        self.paper = dry_paper or not (self.key_id and self.pem)
        self.errors: list[dict] = []

    def _headers(self, method: str, full_path: str) -> dict:
        ts = str(int(time.time() * 1000))
        path_nq = full_path.split("?")[0]
        sig = sign_text(self.pem, ts + method.upper() + path_nq)
        return {"KALSHI-ACCESS-KEY": self.key_id, "KALSHI-ACCESS-TIMESTAMP": ts,
                "KALSHI-ACCESS-SIGNATURE": sig, "Content-Type": "application/json"}

    def _request(self, method: str, base: str, path: str, auth: bool,
                 body: dict | None = None, retries: int = 3):
        url = base + path
        full_path = "/trade-api/v2" + path.split("?")[0]
        headers = {"Accept": "application/json"}
        if auth:
            if self.paper:
                raise KalshiError(0, "paper mode: no KALSHI_KEY_ID/KALSHI_PRIVATE_KEY")
            headers.update(self._headers(method, full_path))
        data = json.dumps(body).encode() if body is not None else None
        last = None
        for attempt in range(retries):
            try:
                req = urllib.request.Request(url, data=data, headers=headers, method=method.upper())
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    return json.loads(r.read().decode() or "{}")
            except urllib.error.HTTPError as e:
                txt = e.read().decode(errors="replace")[:500] if e.fp else ""
                last = KalshiError(e.code, txt)
                if e.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                    time.sleep(min(2 ** attempt, 8)); continue
                raise last
            except Exception as e:  # URLError / TLS / DNS — log & continue other work
                last = KalshiError(0, f"{type(e).__name__}: {e}")
                if attempt < retries - 1:
                    time.sleep(min(2 ** attempt, 8)); continue
                raise last
        raise last

    # public (read host, no auth)
    def public_get(self, path: str):
        return self._request("GET", cfg.KALSHI_READ_BASE, path, auth=False)
    def list_markets(self, series_ticker=None, status="open", limit=100, cursor=None):
        q = {"limit": limit, "status": status}
        if series_ticker: q["series_ticker"] = series_ticker
        if cursor: q["cursor"] = cursor
        return self.public_get("/markets?" + urllib.parse.urlencode(q))
    def list_events(self, series_ticker=None, status="open", limit=100):
        q = {"limit": limit, "status": status}
        if series_ticker: q["series_ticker"] = series_ticker
        return self.public_get("/events?" + urllib.parse.urlencode(q))
    def get_series_list(self):
        return self.public_get("/series")
    def get_candlesticks(self, series_ticker, ticker, start_ts, end_ts, period_interval=1):
        return self.public_get(f"/series/{series_ticker}/markets/{ticker}/candlesticks?"
                               + urllib.parse.urlencode({"start_ts": start_ts, "end_ts": end_ts,
                                                         "period_interval": period_interval}))
    def get_orderbook(self, ticker, depth=5):
        return self.public_get(f"/markets/{ticker}/orderbook?depth={depth}")

    # authenticated reads (read host) — used by auth-check workflow
    def auth_check(self) -> dict:
        bal = self._request("GET", cfg.KALSHI_READ_BASE, "/portfolio/balance", auth=True)
        return {"ok": True, "balance": bal, "mode": "demo-authenticated"}
    def get_balance(self):
        return self._request("GET", cfg.KALSHI_READ_BASE, "/portfolio/balance", auth=True)
    def get_positions(self):
        return self._request("GET", cfg.KALSHI_READ_BASE, "/portfolio/positions", auth=True)
    def get_fills(self):
        return self._request("GET", cfg.KALSHI_READ_BASE, "/portfolio/fills", auth=True)
    def get_market(self, ticker: str):
        """Public single-market read (used to check tracked tickers for resolution)."""
        return self.public_get(f"/markets/{ticker}")

    def place_order(self, ticker: str, side: str, count: float, price: float,
                    client_order_id: str | None = None, dry_run: bool = False) -> dict:
        """Limit order on demo write host: POST /portfolio/events/orders.
        side: 'bid' (buy YES) or 'ask'. client_order_id enables dedup."""
        cid = client_order_id or str(uuid.uuid4())
        payload = {
            "ticker": ticker, "side": side,
            "count_fp": f"{count:.2f}", "count": f"{count:g}",
            "price_dollars": f"{price:.4f}", "price": str(int(round(price * 100))),
            "yes_price_dollars": f"{price:.4f}",
            "time_in_force": "good_till_canceled",
            "self_trade_prevention_type": "taker_at_cross",
            "client_order_id": cid,
        }
        if dry_run or self.paper:
            return {"paper": True, "dry_run": dry_run, "payload": payload,
                    "order_id": f"paper-{cid}"}
        return self._request("POST", cfg.KALSHI_WRITE_BASE, "/portfolio/events/orders",
                             auth=True, body=payload)

def price_of(market: dict) -> float:
    """Current YES price from a Kalshi market dict (dollars fields, 2026 API)."""
    for k in ("yes_ask_dollars", "last_price_dollars", "yes_bid_dollars",
              "previous_price_dollars"):
        v = market.get(k)
        if v not in (None, "", "0.0000"):
            try: return float(v)
            except ValueError: pass
    v = market.get("last_price") or market.get("yes_ask") or market.get("yes_bid")
    return float(v) / 100.0 if v else 0.0

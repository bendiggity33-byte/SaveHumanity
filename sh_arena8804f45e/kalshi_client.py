"""Kalshi DEMO REST + WebSocket client (Ed25519, demo-only).

Auth per official docs: sign  timestamp_ms + METHOD + path-without-query
with Ed25519 (RFC 8032); headers KALSHI-ACCESS-KEY / -TIMESTAMP / -SIGNATURE.
Sources:
  https://docs.kalshi.com/getting_started/api_keys
  https://docs.kalshi.com/getting_started/quick_start_authenticated_requests
  https://docs.kalshi.com/getting_started/demo_env

Design rules:
- DEMO ONLY: any non-demo base URL is refused (see config.assert_demo_url).
- Read-only auth check runs FIRST (GET /portfolio/balance); no order is ever
  placed before it succeeds.
- Duplicate orders are prevented by deterministic client order IDs
  (sha256 of ticker|side|price|qty|date) checked against a local ledger file.
- Every attempt (success or failure) is appended to a connection log.
  If the network/credentials are unavailable the client returns
  status="unavailable" and the pipeline continues with clearly-labelled
  paper trades. It never raises for network reasons.
- Stdlib only: Ed25519 signing uses `cryptography` if installed, else a
  pure-Python RFC 8032 implementation (slow but correct; fine for a few
  signed requests per run).
"""
from __future__ import annotations
import base64, hashlib, json, time, urllib.request, urllib.error
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from .config import Settings, assert_demo_url, DEMO_READ_BASE, DEMO_WRITE_BASE

# ---------------------------------------------------------------- Ed25519 ---
# Pure-Python RFC 8032 Ed25519 (reference math, public-domain style).
_B = 256
_Q = 2**255 - 19
_L = 2**252 + 27742317777372353535851937790883648493
def _inv(x): return pow(x, _Q - 2, _Q)
_D = (-121665 * _inv(121666)) % _Q
_I = pow(2, (_Q - 1) // 4, _Q)
def _xrecover(y):
    xx = (y * y - 1) * _inv(_D * y * y + 1)
    x = pow(xx, (_Q + 3) // 8, _Q)
    if (x * x - xx) % _Q != 0: x = (x * _I) % _Q
    if x % 2 != 0: x = _Q - x
    return x
_BY = (4 * _inv(5)) % _Q
_BX = _xrecover(_BY)
_BPT = (_BX % _Q, _BY % _Q, 1, (_BX * _BY) % _Q)
def _edwards(P, Q):
    x1, y1, z1, t1 = P; x2, y2, z2, t2 = Q
    a = (y1 - x1) * (y2 - x2) % _Q; b = (y1 + x1) * (y2 + x2) % _Q
    c = 2 * _D * t1 * t2 % _Q; d = 2 * z1 * z2 % _Q
    e, f, g, h = b - a, d - c, d + c, b + a
    return (e * f % _Q, g * h % _Q, f * g % _Q, e * h % _Q)
def _scalarmult(P, e):
    if e == 0: return (0, 1, 1, 0)
    Q = _scalarmult(P, e // 2)
    Q = _edwards(Q, Q)
    if e & 1: Q = _edwards(Q, P)
    return Q
def _encodeint(y):
    return y.to_bytes(32, "little")
def _encodepoint(P):
    x, y, z, _ = P
    zi = _inv(z); x = (x * zi) % _Q; y = (y * zi) % _Q
    bits = [(y >> i) & 1 for i in range(_B - 1)] + [x & 1]
    return bytes(sum(bits[i * 8 + j] << j for j in range(8)) for i in range(32))
def _bit(h, i): return (h[i // 8] >> (i % 8)) & 1
def _publickey(seed32: bytes) -> bytes:
    h = hashlib.sha512(seed32).digest()
    a = 2**(_B - 2) + sum(2**i * _bit(h, i) for i in range(3, _B - 2))
    return _encodepoint(_scalarmult(_BPT, a))
def _hint(m): return int.from_bytes(hashlib.sha512(m).digest(), "little")
def ed25519_sign(seed32: bytes, msg: bytes) -> bytes:
    h = hashlib.sha512(seed32).digest()
    a = 2**(_B - 2) + sum(2**i * _bit(h, i) for i in range(3, _B - 2))
    A = _publickey(seed32)
    r = _hint(h[32:] + msg) % _L
    R = _encodepoint(_scalarmult(_BPT, r))
    S = (r + _hint(R + A + msg) * a) % _L
    return R + _encodeint(S)
def _seed_from_pem(pem: str) -> bytes:
    """Extract the 32-byte Ed25519 seed from a PKCS#8 PEM (no deps)."""
    body = "".join(l.strip() for l in pem.splitlines()
                   if l.strip() and not l.startswith("-----"))
    der = base64.b64decode(body)
    marker = bytes.fromhex("04220420")          # OCTET STRING + 32-byte seed
    i = der.find(marker)
    if i < 0:
        raise ValueError("PEM does not contain an Ed25519 PKCS#8 private key")
    return der[i + 4: i + 36]
RSA_OID = bytes.fromhex("06092a864886f70d010101")      # rsaEncryption


def key_type(pem: str) -> str:
    """'ed25519' | 'rsa' | 'unknown' from a PEM body."""
    body = "".join(l.strip() for l in pem.splitlines()
                   if l.strip() and not l.startswith("-----"))
    try:
        der = base64.b64decode(body)
    except Exception:
        return "unknown"
    if RSA_OID in der:
        return "rsa"
    if bytes.fromhex("06032b6570") in der or der.find(bytes.fromhex("04220420")) >= 0:
        return "ed25519"
    return "unknown"


def sign_request_text(seed32: bytes | None, timestamp_ms: str, method: str,
                      path: str, pem: str | None = None) -> str:
    """Sign `timestamp + METHOD + full-path` (path INCLUDING /trade-api/v2).

    Kalshi docs: sign the timestamp, method and path *with* the API prefix,
    e.g. `/trade-api/v2/portfolio/balance`, and strip any query string.
    """
    clean_path = path.split("?")[0]
    msg = f"{timestamp_ms}{method.upper()}{clean_path}".encode()
    if pem and key_type(pem) == "rsa":
        try:
            from cryptography.hazmat.primitives import hashes, serialization
            from cryptography.hazmat.primitives.asymmetric import padding
        except ImportError as e:
            raise RuntimeError("RSA key configured but `cryptography` is not "
                               "installed on this runner") from e
        key = serialization.load_pem_private_key(pem.encode(), password=None)
        sig = key.sign(msg, padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                                        salt_length=hashes.SHA256().digest_size),
                       hashes.SHA256())
        return base64.b64encode(sig).decode()
    if seed32 is None:
        raise RuntimeError("no usable private key material")
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        key = Ed25519PrivateKey.from_private_bytes(seed32)
        return base64.b64encode(key.sign(msg)).decode()
    except ImportError:
        return base64.b64encode(ed25519_sign(seed32, msg)).decode()

# ----------------------------------------------------------------- client ---
@dataclass
class KalshiResult:
    status: str            # ok | unavailable | refused_duplicate | error
    endpoint: str = ""
    data: dict = field(default_factory=dict)
    detail: str = ""
    at: str = ""

class KalshiDemoClient:
    def __init__(self, settings: Settings, log_path: str | Path | None = None):
        # Default log location can be redirected with SH_CONNECTION_LOG
        # (tests/conftest.py points it at a tmp dir so pytest never appends
        # to the tracked log in-tree; production behavior unchanged).
        if log_path is None:
            import os as _os
            log_path = _os.environ.get("SH_CONNECTION_LOG", "data/sh-arena8804f45e-connection-log.jsonl")
        self.s = settings
        assert_demo_url(settings.demo_base_url)
        self.base = settings.demo_base_url.rstrip("/")
        self.log_path = Path(log_path)
        self._seed: bytes | None = None
        self._auth_checked = False
        if settings.kalshi_private_key_pem:
            self.key_kind = key_type(settings.kalshi_private_key_pem)
            if self.key_kind == "ed25519":
                try:
                    self._seed = _seed_from_pem(settings.kalshi_private_key_pem)
                except Exception as e:
                    self._log("key_parse_error", str(e))
            self._log("key_loaded", f"type={self.key_kind}")
        elif settings.kalshi_private_key_path:
            try: self._seed = _seed_from_pem(Path(settings.kalshi_private_key_path).read_text())
            except Exception as e: self._log("key_parse_error", str(e))

    def _log(self, event: str, detail: str):
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        rec = {"at": datetime.now(timezone.utc).isoformat(), "event": event,
               "detail": str(detail)[:500], "demo_only": True}
        with self.log_path.open("a") as f: f.write(json.dumps(rec) + "\n")

    def _headers(self, method: str, path: str) -> dict:
        ts = str(int(time.time() * 1000))
        # the signed path MUST include the API prefix (/trade-api/v2/...)
        from urllib.parse import urlparse
        api_prefix = urlparse(self.base).path.rstrip("/")
        sig = sign_request_text(self._seed, ts, method, api_prefix + path,
                                pem=self.s.kalshi_private_key_pem or None)
        return {"KALSHI-ACCESS-KEY": self.s.kalshi_key_id,
                "KALSHI-ACCESS-TIMESTAMP": ts,
                "KALSHI-ACCESS-SIGNATURE": sig,
                "Content-Type": "application/json"}

    # Read requests retry on 429/5xx with backoff; WRITE requests (POST/DELETE)
    # are never retried — an unacknowledged order must be looked up, not resent.
    RETRY_STATUSES = (429, 500, 502, 503, 504)
    MIN_INTERVAL_S = 0.2

    def _throttle(self):
        last = getattr(self, "_last_at", 0.0)
        wait = self.MIN_INTERVAL_S - (time.time() - last)
        if wait > 0:
            time.sleep(wait)
        self._last_at = time.time()

    def _request(self, method: str, path: str, body: dict | None = None,
                 timeout: int = 15, attempts: int | None = None) -> KalshiResult:
        at = datetime.now(timezone.utc).isoformat()
        usable = self._seed is not None or (
            self.s.kalshi_private_key_pem
            and key_type(self.s.kalshi_private_key_pem) == "rsa")
        if not self.s.has_credentials or not usable:
            self._log("unavailable", f"{method} {path}: no demo credentials in env")
            return KalshiResult("unavailable", path, {}, "no KALSHI_KEY_ID/KALSHI_PRIVATE_KEY", at)
        is_read = method.upper() == "GET"
        n = attempts if attempts is not None else (3 if is_read else 1)
        # Host split (demo cutoff 2026-12-28; session shf41d53bd): GETs on a
        # trading-host base are routed to the READ host (410 otherwise);
        # writes on a read-host base are routed to the TRADING host (the
        # read host refuses orders). Shared host (demo-api...) passes
        # through for both. Exact-hostname match only.
        from urllib.parse import urlparse as _urlparse
        _host = _urlparse(self.base).hostname
        if is_read and _host == "external-api.demo.kalshi.co":
            _base = DEMO_READ_BASE
        elif not is_read and _host == "external-api-read.demo.kalshi.co":
            _base = DEMO_WRITE_BASE
        else:
            _base = self.base
        for i in range(n):
            self._throttle()
            url = _base + path
            data = json.dumps(body).encode() if body is not None else None
            req = urllib.request.Request(url, data=data, method=method,
                                         headers=self._headers(method, path))
            try:
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    payload = json.loads(r.read().decode() or "{}")
                self._log("ok", f"{method} {path}")
                return KalshiResult("ok", path, payload, "", at)
            except urllib.error.HTTPError as e:
                detail = e.read().decode()[:300] if hasattr(e, "read") else str(e)
                self._log("http_error", f"{method} {path} -> {e.code}: {detail}")
                if is_read and e.code in self.RETRY_STATUSES and i + 1 < n:
                    time.sleep(2 ** i)
                    continue
                return KalshiResult("error", path, {}, f"HTTP {e.code}: {detail}", at)
            except Exception as e:  # network blocked / DNS / TLS etc.
                self._log("unavailable", f"{method} {path}: {type(e).__name__}: {e}")
                if is_read and i + 1 < n:
                    time.sleep(2 ** i)
                    continue
                return KalshiResult("unavailable", path, {}, f"{type(e).__name__}: {e}", at)
        return KalshiResult("error", path, {}, "exhausted retries", at)

    # --- read-only auth check MUST pass before any order --------------------
    def auth_check(self) -> KalshiResult:
        r = self._request("GET", "/portfolio/balance")
        self._auth_checked = (r.status == "ok")
        return r

    def get_markets(self, limit: int = 50, status: str | None = None,
                    series_ticker: str | None = None,
                    cursor: str | None = None) -> KalshiResult:
        q = [f"limit={limit}"]
        if status:
            q.append(f"status={status}")
        if series_ticker:
            q.append(f"series_ticker={series_ticker}")
        if cursor:
            q.append(f"cursor={cursor}")
        return self._request("GET", "/markets?" + "&".join(q))

    def get_events(self, limit: int = 200, status: str = "open",
                   with_nested: bool = True) -> KalshiResult:
        q = f"limit={limit}&status={status}"
        if with_nested:
            q += "&with_nested_markets=true"
        return self._request("GET", "/events?" + q)

    def cancel_order(self, order_id: str) -> KalshiResult:
        return self._request("DELETE", f"/portfolio/orders/{order_id}")
    def get_market(self, ticker: str) -> KalshiResult:
        return self._request("GET", f"/markets/{ticker}")
    def get_orderbook(self, ticker: str) -> KalshiResult:
        return self._request("GET", f"/markets/{ticker}/orderbook")
    # --- balances & exchange shards ----------------------------------------
    # Kalshi splits cash across exchange shards (exchange_index). API orders are
    # NOT funded automatically, so a shard must hold cash before an order there.
    def get_balance(self, exchange_index: int | None = None) -> KalshiResult:
        path = "/portfolio/balance"
        if exchange_index is not None:
            path += f"?exchange_index={int(exchange_index)}"
        return self._request("GET", path)

    def shard_balances(self) -> dict[int, int]:
        """{exchange_index: balance_cents} from balance_breakdown (best effort)."""
        r = self.get_balance()
        out: dict[int, int] = {}
        if r.status != "ok":
            return out
        def to_cents(v):
            """balance_breakdown uses DOLLAR strings ('73.6864'); top-level
            `balance` is integer cents. Normalise both to cents."""
            if isinstance(v, bool):
                raise ValueError("bool")
            if isinstance(v, int):
                return v
            if isinstance(v, float):
                return int(round(v * 100))
            if isinstance(v, str):
                return int(round(float(v.replace("$", "").replace(",", "")) * 100))
            raise ValueError(f"unparseable balance {v!r}")

        for row in (r.data.get("balance_breakdown") or []):
            try:
                out[int(row.get("exchange_index", 0))] = to_cents(row.get("balance", 0))
            except Exception:
                continue
        if not out and r.data.get("balance") is not None:
            try:
                out[0] = to_cents(r.data["balance"])
            except Exception:
                pass
        return out

    def transfer_between_shards(self, source: int, destination: int,
                               amount_cents: int,
                               client_transfer_id: str | None = None) -> KalshiResult:
        """Move cash between exchange shards of this same account.

        NOTE: `amount` is in CENTICENTS (1 USD = 10,000), not cents.
        """
        if source == destination:
            return KalshiResult("error", "/portfolio/intra_exchange_instance_transfer",
                                {}, "source and destination shard are identical")
        if amount_cents <= 0:
            return KalshiResult("error", "/portfolio/intra_exchange_instance_transfer",
                                {}, "amount must be positive")
        import uuid
        body = {
            "source_exchange_shard": int(source),
            "destination_exchange_shard": int(destination),
            "amount": int(amount_cents) * 100,          # centicents
            # the API validates `source`/`destination` as an exchange instance:
            # "event_contract" (Predictions) or "margined"
            "source": "event_contract",
            "destination": "event_contract",
            # the API requires a real UUID; reuse only to retry the SAME request
            "client_transfer_id": client_transfer_id or str(uuid.uuid4()),
        }
        return self._request("POST", "/portfolio/intra_exchange_instance_transfer", body)

    def get_positions(self) -> KalshiResult:
        return self._request("GET", "/portfolio/positions")
    def get_orders(self) -> KalshiResult:
        return self._request("GET", "/portfolio/orders")
    def get_fills(self) -> KalshiResult:
        return self._request("GET", "/portfolio/fills")

    # --- orders (V2 only) ---------------------------------------------------
    # Kalshi retired the legacy mutation endpoints in June 2026: POST
    # /portfolio/orders now returns 410 deprecated_v1_order_endpoint. V2 keeps a
    # single YES book: buy YES = bid at p, buy NO = ask at (1 - p); price and
    # count are strings; time_in_force and self_trade_prevention_type required.
    @staticmethod
    def client_order_id(ticker: str, side: str, price_cents: int, qty: int, day: str,
                        nonce: str = "") -> str:
        """UUID-shaped client order id.

        A nonce makes each *attempt* unique: Kalshi keeps answering 409
        order_already_exists for an ID it has seen, even after that order was
        cancelled, so a deterministic-only ID blocks legitimate later orders.
        Duplicate POSITIONS are prevented by the pick journal instead, and a
        retry of the same attempt reuses the same nonce.
        """
        raw = f"{ticker}|{side}|{price_cents}|{qty}|{day}|{nonce}".encode()
        h = hashlib.sha256(raw).hexdigest()
        # uuid-shaped so the exchange accepts it; deterministic so retries are safe
        return (f"{h[:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:32]}")

    @staticmethod
    def to_v2_order(ticker: str, side: str, price_cents: int, qty: int,
                    client_order_id: str,
                    tif: str = "good_till_canceled") -> dict:
        """Map (outcome, price-of-that-outcome) onto the V2 YES-scale book.

        buy YES at 56c -> bid  0.5600
        buy NO  at 40c -> ask  0.6000   (1 - 0.40)
        """
        if side not in ("yes", "no"):
            raise ValueError("side must be 'yes' or 'no'")
        if not (1 <= int(price_cents) <= 99):
            raise ValueError("price must be 1..99 cents")
        if side == "yes":
            v2_side, yes_cents = "bid", int(price_cents)
        else:
            v2_side, yes_cents = "ask", 100 - int(price_cents)
        return {
            "ticker": ticker,
            "side": v2_side,
            "count": f"{qty:.0f}",
            "price": f"{yes_cents / 100:.4f}",
            "time_in_force": tif,
            "self_trade_prevention_type": "taker_at_cross",
            "client_order_id": client_order_id,
        }

    def place_order(self, ticker: str, side: str, price_cents: int, qty: int,
                    day: str, seen_ids: set[str],
                    tif: str = "good_till_canceled",
                    nonce: str | None = None) -> KalshiResult:
        """Place a demo order through the V2 endpoint. Returns status ok only on
        a 2xx acceptance (201)."""
        import uuid
        cid = self.client_order_id(ticker, side, price_cents, qty, day,
                                   nonce if nonce is not None else str(uuid.uuid4()))
        if cid in seen_ids:
            self._log("refused_duplicate", cid)
            return KalshiResult("refused_duplicate", "/portfolio/events/orders",
                                {"client_order_id": cid},
                                "duplicate order prevented",
                                datetime.now(timezone.utc).isoformat())
        if not self._auth_checked:
            chk = self.auth_check()
            if chk.status != "ok":
                return KalshiResult("unavailable", "/portfolio/events/orders", {},
                                    f"auth check failed first: {chk.detail}",
                                    datetime.now(timezone.utc).isoformat())
        body = self.to_v2_order(ticker, side, price_cents, qty, cid, tif)
        r = self._request("POST", "/portfolio/events/orders", body)
        if r.status == "ok":
            seen_ids.add(cid)
            order_id = (r.data or {}).get("order_id")
            r.data = {"order_id": order_id, "raw": r.data}
            r.detail = f"accepted order_id={order_id}"
        return r

    def cancel_order(self, order_id: str, market_ticker: str) -> KalshiResult:
        """Cancel a V2 order. The ticker routes the cancel to the right shard;
        without it a 404 does not mean the order is gone."""
        if not order_id:
            return KalshiResult("error", "/portfolio/events/orders", {},
                                "no order_id")
        return self._request(
            "DELETE", f"/portfolio/events/orders/{order_id}"
                      f"?market_ticker={market_ticker}")

    def ws_connect_check(self) -> KalshiResult:
        """Best-effort WebSocket handshake check (stdlib has no ws client;
        we attempt a TCP/TLS connect to the demo WS host and log the result)."""
        import socket, ssl
        host = "external-api-ws.demo.kalshi.co"
        at = datetime.now(timezone.utc).isoformat()
        try:
            ctx = ssl.create_default_context()
            with socket.create_connection((host, 443), timeout=8) as sock:
                with ctx.wrap_socket(sock, server_hostname=host) as ss:
                    self._log("ws_reachable", f"{host}:443 TLS ok, cert CN verified")
            return KalshiResult("ok", "wss://" + host + "/trade-api/ws/v2", {}, "TLS reachable", at)
        except Exception as e:
            self._log("ws_unavailable", f"{host}: {type(e).__name__}: {e}")
            return KalshiResult("unavailable", "wss://" + host + "/trade-api/ws/v2", {},
                                f"{type(e).__name__}: {e}", at)

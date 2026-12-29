"""Kalshi DEMO client: REST (signed Ed25519/RSA) + WebSocket message handling.

UID: kalshi_client__sh3540e5294dff36ee
Safety invariants enforced in code:
- DEMO hosts only. Any base URL without 'demo' is refused.
- Read-only auth check is a separate function; order placement requires an
  explicit execute=True and a deterministic client_order_id (dedupe).
- Duplicate protection: the same signal_key always yields the same
  client_order_id (uuid5), and the ledger/dedupe store is checked first.
Docs: https://docs.kalshi.com  Demo REST base:
https://external-api.demo.kalshi.co/trade-api/v2 (alt https://demo-api.kalshi.co/trade-api/v2)
Demo WS: wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2
"""
from __future__ import annotations
import base64, hashlib, json, os, subprocess, tempfile, time, urllib.request, urllib.error, uuid
from urllib.parse import urlparse

DEMO_READ_BASES = ["https://external-api-read.demo.kalshi.co/trade-api/v2",
                   "https://demo-api.kalshi.co/trade-api/v2"]
DEMO_BASES = ["https://external-api.demo.kalshi.co/trade-api/v2",
              "https://demo-api.kalshi.co/trade-api/v2"]
DEMO_WS = "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2"
NS = uuid.UUID("12345678-1234-5678-1234-567812345678")  # project namespace for client_order_id

def assert_demo_base(base):
    parsed = urlparse(base)
    if (parsed.scheme != "https" or parsed.hostname not in {
            "external-api.demo.kalshi.co", "external-api-read.demo.kalshi.co",
            "demo-api.kalshi.co"} or parsed.username is not None
            or parsed.password is not None or parsed.query or parsed.fragment
            or parsed.port not in (None, 443)
            or parsed.path.rstrip("/") not in {"", "/trade-api/v2"}):
        raise ValueError(f"REFUSING non-demo base URL: {base}. This system is demo-only.")
    return base.rstrip("/")


def _assert_role(base, hosts, role):
    value = assert_demo_base(base)
    if urlparse(value).hostname not in hosts:
        raise ValueError(f"REFUSING non-{role} Kalshi demo base URL: {base}")
    return value

def client_order_id(signal_key):
    """Deterministic idempotency key: same signal -> same order id forever."""
    return str(uuid.uuid5(NS, str(signal_key)))

def _sign_openssl(message_bytes, pem_text):
    """Sign with openssl CLI (works for Ed25519 and RSA-PSS). Returns base64 sig."""
    with tempfile.NamedTemporaryFile("w", suffix=".pem", delete=False) as f:
        f.write(pem_text); key_path = f.name
    try:
        # Detect key type
        is_ed = "ED25519" in pem_text.upper() or subprocess.run(
            ["openssl", "pkey", "-in", key_path, "-text", "-noout"],
            capture_output=True, text=True).stdout.find("ED25519") >= 0
        if is_ed:
            cmd = ["openssl", "pkeyutl", "-sign", "-inkey", key_path, "-rawin"]
        else:
            cmd = ["openssl", "dgst", "-sha256", "-sign", key_path]
        r = subprocess.run(cmd, input=message_bytes, capture_output=True)
        if r.returncode != 0:
            raise RuntimeError(f"openssl signing failed: {r.stderr.decode()[:300]}")
        return base64.b64encode(r.stdout).decode()
    finally:
        try: os.unlink(key_path)
        except OSError: pass

def sign_request(key_id, private_key_pem, timestamp_ms, method, path):
    """Kalshi signature: sign(timestamp_ms + method.upper() + path). path excludes query? 
    Kalshi docs: sign the string timestamp+method+path where path is the API path
    WITHOUT base URL and WITHOUT query string. Verified by auth-check workflow."""
    msg = f"{timestamp_ms}{method.upper()}{path}".encode()
    try:
        from cryptography.hazmat.primitives.serialization import load_pem_private_key
        from cryptography.hazmat.primitives.asymmetric import ed25519, rsa, padding
        from cryptography.hazmat.primitives import hashes
        key = load_pem_private_key(private_key_pem.encode(), password=None)
        if isinstance(key, ed25519.Ed25519PrivateKey):
            sig = key.sign(msg)
        elif isinstance(key, rsa.RSAPrivateKey):
            sig = key.sign(msg, padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                                            salt_length=padding.PSS.DIGEST_LENGTH), hashes.SHA256())
        else:
            raise ValueError(f"Unsupported key type: {type(key)}")
        return base64.b64encode(sig).decode()
    except ImportError:
        return _sign_openssl(msg, private_key_pem)

class KalshiDemoClient:
    def __init__(self, base=None, key_id=None, private_key_pem=None, timeout=20, read_base=None):
        self.base = _assert_role(
            base or os.environ.get("KALSHI_BASE", DEMO_BASES[0]),
            {"external-api.demo.kalshi.co", "demo-api.kalshi.co"}, "trade")
        self.read_base = _assert_role(
            read_base or os.environ.get("KALSHI_DEMO_READ_BASE_URL")
            or os.environ.get("KALSHI_READ_BASE", DEMO_READ_BASES[0]),
            {"external-api-read.demo.kalshi.co", "demo-api.kalshi.co"}, "read")
        self.key_id = key_id or os.environ.get("KALSHI_KEY_ID")
        pk = private_key_pem or os.environ.get("KALSHI_PRIVATE_KEY", "")
        self.private_key_pem = pk.replace("\\n", "\n") if pk else None
        self.timeout = timeout

    def _headers(self, method, path_no_query, signed=True):
        h = {"Content-Type": "application/json", "Accept": "application/json"}
        if signed:
            if not (self.key_id and self.private_key_pem):
                raise RuntimeError("Missing KALSHI_KEY_ID / KALSHI_PRIVATE_KEY (set as GitHub Actions secrets).")
            ts = str(int(time.time() * 1000))
            h["KALSHI-ACCESS-KEY"] = self.key_id
            h["KALSHI-ACCESS-TIMESTAMP"] = ts
            h["KALSHI-ACCESS-SIGNATURE"] = sign_request(self.key_id, self.private_key_pem, ts, method, path_no_query)
        return h

    def request(self, method, path, params=None, body=None, signed=False):
        is_get = method.upper() == "GET"
        base = self.read_base if is_get else self.base
        moved_fallback = False
        while True:
            url = base + path
            if params:
                from urllib.parse import urlencode
                url += "?" + urlencode({k: v for k, v in params.items() if v is not None})
            data = json.dumps(body).encode() if body is not None else None
            # Sign the full API path, never the query string.  The hostname
            # changes between read and trade hosts, but this path does not.
            sign_path = urlparse(url).path
            req = urllib.request.Request(url, data=data, method=method.upper(),
                                         headers=self._headers(method, sign_path, signed=signed))
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    return json.loads(r.read().decode() or "{}")
            except urllib.error.HTTPError as e:
                detail = e.read().decode(errors="replace")[:500]
                if (is_get and e.code == 410 and not moved_fallback
                        and base != DEMO_READ_BASES[0] and "read_endpoint_moved" in detail.lower()):
                    moved_fallback = True
                    base = DEMO_READ_BASES[0]
                    continue
                raise RuntimeError(f"Kalshi demo API {method} {path} -> HTTP {e.code}: {detail}") from e

    # --- public (no auth) ---
    def list_markets(self, **params): return self.request("GET", "/markets", params=params)
    def get_market(self, ticker): return self.request("GET", f"/markets/{ticker}")
    def get_series_markets(self, series_ticker, **params):
        params.setdefault("series_ticker", series_ticker); return self.list_markets(**params)
    def get_candlesticks(self, ticker, start_ts, end_ts, period_interval=1):
        return self.request("GET", f"/markets/{ticker}/candlesticks",
                            params={"start_ts": start_ts, "end_ts": end_ts, "period_interval": period_interval})
    def get_event(self, event_ticker): return self.request("GET", f"/events/{event_ticker}")

    # --- authenticated read-only (auth check uses ONLY these) ---
    def get_balance(self): return self.request("GET", "/portfolio/balance", signed=True)
    def get_positions(self): return self.request("GET", "/portfolio/positions", signed=True)
    def get_orders(self, **params): return self.request("GET", "/portfolio/orders", params=params, signed=True)

    def place_order(self, ticker, side, price_dollars, contracts, signal_key, execute=False, dedupe_store=None):
        """Place a demo order. execute=False (default) builds + dedupe-checks the
        payload but does NOT send. Payload shape follows current Kalshi v2 docs;
        VERIFY against demo docs before first execute (flagged in limitations)."""
        if side not in ("yes", "no"): raise ValueError("side must be yes/no")
        cid = client_order_id(signal_key)
        if dedupe_store is not None and dedupe_store.seen(cid):
            return {"sent": False, "duplicate_prevented": True, "client_order_id": cid,
                    "reason": "client_order_id already submitted; duplicate refused."}
        payload = {"ticker": ticker, "client_order_id": cid, "side": side,
                   "count_fp": f"{contracts:.2f}",
                   ("yes_price_dollars" if side == "yes" else "no_price_dollars"): f"{price_dollars:.4f}"}
        if not execute:
            return {"sent": False, "would_send": True, "client_order_id": cid, "payload": payload,
                    "reason": "execute=False (dry run)."}
        resp = self.request("POST", "/portfolio/orders", body=payload, signed=True)
        if dedupe_store is not None: dedupe_store.mark(cid, resp)
        return {"sent": True, "client_order_id": cid, "response": resp}

class DedupeStore:
    """JSON-file dedupe store (safe across workflow runs when committed/cached)."""
    def __init__(self, path):
        self.path = path
        self.data = {}
        if path and os.path.exists(path):
            try: self.data = json.load(open(path))
            except Exception: self.data = {}
    def seen(self, cid): return cid in self.data
    def mark(self, cid, resp):
        self.data[cid] = {"marked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "response": resp}
        if self.path:
            os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)
            with open(self.path, "w") as f: json.dump(self.data, f, indent=2, sort_keys=True)

# --- WebSocket message handling (pure functions; transport via `websockets` if installed) ---
def process_ws_message(msg):
    """Normalize one WS message into audit-friendly records. Handles ticker,
    orderbook_delta, trade messages per Kalshi WS v2 schema."""
    t = msg.get("type", "")
    m = msg.get("msg", {}) or {}
    if t == "ticker":
        mid = (m.get("yes_bid_dollars") or m.get("yes_bid")) and m.get("yes_ask_dollars")
        return [{"kind": "ticker", "ticker": m.get("market_ticker"),
                 "yes_bid": m.get("yes_bid_dollars"), "yes_ask": m.get("yes_ask_dollars"),
                 "yes_last": m.get("yes_last_price_dollars") or m.get("last_price_dollars"),
                 "ts": m.get("ts") or m.get("timestamp")}]
    if t == "trade":
        return [{"kind": "trade", "ticker": m.get("market_ticker"), "yes_price": m.get("yes_price_dollars"),
                 "count": m.get("count_fp") or m.get("count"), "taker_side": m.get("taker_side"), "ts": m.get("ts")}]
    if t == "orderbook_delta":
        return [{"kind": "book_delta", "ticker": m.get("market_ticker"), "side": m.get("side"),
                 "price": m.get("price_dollars") or m.get("price"), "delta": m.get("delta_fp") or m.get("delta"), "ts": m.get("ts")}]
    return [{"kind": t or "unknown", "raw_keys": sorted(m.keys())}]

def build_ws_subscription(tickers):
    return {"id": int(time.time()), "cmd": "subscribe", "params": {"channels": ["ticker", "trade", "orderbook_delta"], "market_tickers": tickers}}

async def stream_ws(tickers, on_record, url=DEMO_WS):
    """Live 24/7 tracking loop (used by the collect workflow with a time-box).
    Requires `websockets` (in requirements.txt). Binds no local port."""
    import websockets
    assert "demo" in url, "WS must be the demo endpoint"
    async with websockets.connect(url) as ws:
        await ws.send(json.dumps(build_ws_subscription(tickers)))
        async for raw in ws:
            for rec in process_ws_message(json.loads(raw)):
                on_record(rec)

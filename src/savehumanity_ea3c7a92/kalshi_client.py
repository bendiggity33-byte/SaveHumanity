"""Kalshi DEMO-only REST client.

Auth (docs.kalshi.com): sign timestamp_ms + METHOD + path-without-query
(path includes /trade-api/v2). Ed25519 signs directly; RSA-2048 uses
RSA-PSS/SHA-256 (MGF1-SHA256, salt len = digest len). Headers:
KALSHI-ACCESS-KEY / -TIMESTAMP / -SIGNATURE (base64).
Primary signer: `cryptography` if installed. Fallback: openssl CLI (Ed25519
verified locally; RSA-PSS via openssl is best-effort — CI installs cryptography).
Hard guard: production hosts are REFUSED. Order endpoint is V2:
POST /portfolio/events/orders (legacy /portfolio/orders was switched off in
2026 per public docs — flagged VERIFY_LIVE in docs/13 until a demo key runs it).
Default is DRY-RUN: no order is sent unless dry_run=False AND ENABLE_LIVE_DEMO=1
AND secrets are present AND host is demo.
"""
from __future__ import annotations
import base64, hashlib, json, os, subprocess, tempfile, time, urllib.request, urllib.error, uuid
from urllib.parse import urlparse
from .config import DEMO_READ_BASE, DEMO_REST_BASE, ALLOWED_HOSTS, LIVE_DEMO_TRADING

class KalshiError(RuntimeError): pass

def assert_demo_host(base_url: str):
    parsed = urlparse(base_url)
    host = parsed.hostname or ""
    if (parsed.scheme != "https" or host not in ALLOWED_HOSTS
            or parsed.username is not None or parsed.password is not None
            or parsed.query or parsed.fragment or parsed.port not in (None, 443)
            or parsed.path.rstrip("/") not in {"", "/trade-api/v2"}):
        raise KalshiError(f"REFUSED non-demo REST base {base_url!r}. Demo-only system; allowed={sorted(ALLOWED_HOSTS)}")
    return base_url.rstrip("/")


def _assert_role_base(base_url: str, hosts: set[str], role: str) -> str:
    value = assert_demo_host(base_url)
    if (urlparse(value).hostname or "") not in hosts:
        raise KalshiError(f"REFUSED non-{role} Kalshi demo base {value!r}")
    return value

def _sign_openssl(message: str, pem: str) -> bytes:
    with tempfile.NamedTemporaryFile("w", suffix=".pem", delete=False) as kf: kf.write(pem); kpath = kf.name
    with tempfile.NamedTemporaryFile("wb", suffix=".txt", delete=False) as mf: mf.write(message.encode()); mpath = mf.name
    try:
        probe = subprocess.run(["openssl","pkey","-in",kpath,"-text","-noout"], capture_output=True, text=True, timeout=15)
        text = (probe.stdout + probe.stderr).upper()
        if "ED25519" in text:
            cmd = ["openssl","pkeyutl","-sign","-inkey",kpath,"-rawin","-in",mpath]
        else:
            cmd = ["openssl","pkeyutl","-sign","-inkey",kpath,"-pkeyopt","digest:sha256",
                   "-pkeyopt","rsa_padding_mode:pss","-pkeyopt","rsa_pss_saltlen:32",
                   "-pkeyopt","rsa_mgf1_md:sha256","-in",mpath]
        r = subprocess.run(cmd, capture_output=True, timeout=15)
        if r.returncode != 0:
            raise KalshiError("openssl signing failed (RSA-PSS fallback may need cryptography): "+r.stderr.decode()[:300])
        return r.stdout
    finally:
        for p in (kpath, mpath):
            try: os.unlink(p)
            except OSError: pass

def sign_request(key_id: str, pem: str, method: str, path_without_query: str, timestamp_ms: int | None = None) -> dict:
    ts = str(timestamp_ms or int(time.time()*1000))
    message = f"{ts}{method.upper()}{path_without_query}"
    sig = None
    try:
        from cryptography.hazmat.primitives.serialization import load_pem_private_key
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        from cryptography.hazmat.primitives.asymmetric.padding import PSS, MGF1
        from cryptography.hazmat.primitives import hashes
        key = load_pem_private_key(pem.encode(), password=None)
        if isinstance(key, Ed25519PrivateKey):
            sig = key.sign(message.encode())
        else:  # RSA
            sig = key.sign(message.encode(), PSS(mgf=MGF1(hashes.SHA256()), salt_length=32), hashes.SHA256())
    except ImportError:
        sig = _sign_openssl(message, pem)
    return {"KALSHI-ACCESS-KEY": key_id, "KALSHI-ACCESS-TIMESTAMP": ts,
            "KALSHI-ACCESS-SIGNATURE": base64.b64encode(sig).decode()}

class KalshiDemoClient:
    def __init__(self, base_url: str = DEMO_REST_BASE, key_id: str | None = None,
                 private_pem: str | None = None, read_base_url: str = DEMO_READ_BASE):
        self.base = _assert_role_base(
            base_url, {"external-api.demo.kalshi.co", "demo-api.kalshi.co"}, "trade")
        self.read_base = _assert_role_base(
            read_base_url, {"external-api-read.demo.kalshi.co", "demo-api.kalshi.co"}, "read")
        self.key_id = key_id or os.environ.get("KALSHI_KEY_ID")
        pem = private_pem or os.environ.get("KALSHI_PRIVATE_KEY")
        self.pem = pem.replace("\\n", "\n") if pem else None  # Actions secret may be escaped
        self.authenticated = bool(self.key_id and self.pem)
    # ---- transport ----
    def _request(self, method: str, path: str, body: dict | None = None, auth: bool = False, timeout: float = 20) -> dict:
        is_get = method.upper() == "GET"
        base = self.read_base if is_get else self.base
        moved_fallback = False
        while True:
            url = base + path
            full = urlparse(url); sign_path = full.path  # excludes query by construction
            headers = {"Accept": "application/json", "Content-Type": "application/json"}
            if auth:
                if not self.authenticated:
                    raise KalshiError("No KALSHI_KEY_ID/KALSHI_PRIVATE_KEY configured (set GitHub Actions secrets). Read-only public calls still work.")
                headers.update(sign_request(self.key_id, self.pem, method, sign_path))
            data = json.dumps(body).encode() if body is not None else None
            req = urllib.request.Request(url, data=data, headers=headers, method=method.upper())
            try:
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    return json.loads(r.read().decode() or "{}")
            except urllib.error.HTTPError as e:
                detail = e.read().decode()[:500]
                if (is_get and e.code == 410 and not moved_fallback
                        and base != DEMO_READ_BASE and "read_endpoint_moved" in detail.lower()):
                    moved_fallback = True
                    base = DEMO_READ_BASE
                    continue
                raise KalshiError(f"HTTP {e.code} {method} {path}: {detail}") from e
            except Exception as e:  # connection failures are logged by caller, never fatal to whole run
                raise KalshiError(f"Connection failed {method} {path}: {e}") from e
    # ---- public reads (no auth) ----
    def exchange_status(self): return self._request("GET", "/exchange/status")
    def get_series(self, ticker): return self._request("GET", f"/series/{ticker}")
    def get_markets(self, series_ticker=None, status="open", limit=100, cursor=""):
        q = f"?limit={limit}" + (f"&series_ticker={series_ticker}" if series_ticker else "") + (f"&status={status}" if status else "") + (f"&cursor={cursor}" if cursor else "")
        return self._request("GET", "/markets"+q)
    def get_events(self, series_ticker=None, status="open", limit=100, cursor=""):
        q = f"?limit={limit}&with_nested_markets=true" + (f"&series_ticker={series_ticker}" if series_ticker else "") + (f"&status={status}" if status else "") + (f"&cursor={cursor}" if cursor else "")
        return self._request("GET", "/events"+q)
    def get_market(self, ticker): return self._request("GET", f"/markets/{ticker}")
    def get_orderbook(self, ticker): return self._request("GET", f"/markets/{ticker}/orderbook")
    def get_candlesticks(self, series, ticker, interval="one_minute", start=None, end=None):
        q = f"?interval={interval}" + (f"&start_ts={start}" if start else "") + (f"&end_ts={end}" if end else "")
        return self._request("GET", f"/series/{series}/markets/{ticker}/candlesticks"+q)
    # ---- authenticated READ-ONLY ----
    def auth_check(self) -> dict:
        """First-run check required by spec: read-only balance call only."""
        return self._request("GET", "/portfolio/balance", auth=True)
    def get_positions(self): return self._request("GET", "/portfolio/positions", auth=True)
    def get_orders(self, status="resting"): return self._request("GET", f"/portfolio/orders?status={status}", auth=True)
    # ---- order placement (demo, guarded) ----
    def place_order_v2(self, *, ticker: str, side: str, count: float, price_dollars: float,
                       client_order_id: str | None = None, time_in_force: str = "immediate_or_cancel",
                       dry_run: bool = True) -> dict:
        """idempotency: caller MUST supply stable client_order_id; we generate
        a deterministic UUIDv5 from ticker+side+price+count+date if not given,
        and the pipeline checks the local ledger for duplicates before calling."""
        if side not in ("yes", "no"): raise KalshiError("side must be yes|no")
        if not (0.01 <= price_dollars <= 0.99): raise KalshiError("price must be in [0.01,0.99]")
        cid = client_order_id or str(uuid.uuid5(uuid.NAMESPACE_URL, f"{ticker}|{side}|{count}|{price_dollars}|{time.strftime('%Y-%m-%d')}"))
        body = {"ticker": ticker, "side": side, "count": count, "price": round(price_dollars,4),
                "time_in_force": time_in_force, "client_order_id": cid,
                "self_trade_prevention_type": "cancel_taker"}
        if dry_run or not LIVE_DEMO_TRADING:
            return {"dry_run": True, "sent": False, "would_send": body,
                    "note": "Dry-run (default). Real demo send requires ENABLE_LIVE_DEMO=1 + secrets in CI."}
        if not self.authenticated:
            raise KalshiError("Live demo send refused: credentials missing.")
        resp = self._request("POST", "/portfolio/events/orders", body=body, auth=True)
        return {"dry_run": False, "sent": True, "request": body, "response": resp}

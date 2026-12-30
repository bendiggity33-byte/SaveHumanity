"""Kalshi DEMO API client (REST). Real-money trading is hard-disabled.

Auth (per Kalshi docs): sign ``timestamp_ms + METHOD + path`` with the API
key's private key; send headers KALSHI-ACCESS-KEY, KALSHI-ACCESS-TIMESTAMP,
KALSHI-ACCESS-SIGNATURE (base64). Supported key types auto-detected from the
PEM: Ed25519 (as specified for this project), RSA-PSS/SHA-256, ECDSA P-256.
Secrets come from env KALSHI_KEY_ID / KALSHI_PRIVATE_KEY (GitHub Actions
secrets) and are never logged.

Transport is injectable so the whole order path is unit-testable offline
with a mock; live mode degrades gracefully (structured errors, no crash)
when the demo hosts are unreachable.

Host routing (session sh5b82e809): since Kalshi's 2026-12-24 split, GETs
must use the dedicated demo READ host (external-api-read.demo.kalshi.co)
and writes the demo TRADING host; the old single-host client received
HTTP 410 read_endpoint_moved on every GET (demo cutoff 2026-12-28).
`_base_for_method` routes automatically; the shared demo host
(demo-api.kalshi.co) still accepts both.
"""
from __future__ import annotations

import base64
import json
import re
import time
import urllib.error
import urllib.request
from urllib.parse import urlparse

from .config import (ALLOW_REAL_MONEY, KALSHI_DEMO_BASE_URLS,
                     KALSHI_DEMO_READ_BASE_URLS, KALSHI_DEMO_TRADE_BASE_URLS)

# Demo host families after Kalshi's 2026-12-24 read/trade split (demo GETs
# on the trading host return HTTP 410 read_endpoint_moved since 2026-12-28;
# see config.py). The production read host (external-api-read.kalshi.com)
# is deliberately NOT allowlisted: this client is demo-only.
_DEMO_READ_HOSTS = {"external-api-read.demo.kalshi.co"}
_DEMO_TRADE_HOSTS = {"external-api.demo.kalshi.co"}
_DEMO_SHARED_HOSTS = {"demo-api.kalshi.co"}


def _assert_demo_base_url(base_url: str) -> str:
    """Return a normalized URL only when it is an exact demo API base.

    A substring check is not a security boundary: names such as
    ``demo-api.kalshi.co.evil.invalid`` contain ``demo`` but are not Kalshi.
    Compare the complete normalized URL and validate its parsed components so
    userinfo, query strings, non-HTTPS schemes and lookalike hosts fail closed.
    Accepts the read, trading, and shared demo bases (exact matches only).
    """
    if not isinstance(base_url, str) or not base_url.strip():
        raise KalshiError("Kalshi demo base URL is empty")
    normalized = base_url.strip().rstrip("/")
    try:
        parsed = urlparse(normalized)
        port = parsed.port
    except (TypeError, ValueError) as exc:
        raise KalshiError("invalid Kalshi demo base URL") from exc
    allowed = {item.rstrip("/") for item in KALSHI_DEMO_BASE_URLS}
    valid = (
        normalized in allowed
        and parsed.scheme == "https"
        and parsed.hostname in (_DEMO_READ_HOSTS | _DEMO_TRADE_HOSTS | _DEMO_SHARED_HOSTS)
        and parsed.path.rstrip("/") == "/trade-api/v2"
        and not parsed.query and not parsed.fragment
        and parsed.username is None and parsed.password is None
        and port in (None, 443)
    )
    if not valid:
        raise KalshiError("refusing non-allowlisted Kalshi URL; demo hosts only")
    return normalized


def _demo_base_pair(base_url: str) -> tuple[str, str]:
    """(read_base, trade_base) counterparts for an allowlisted demo base.

    Shared host -> itself for both. Read host -> trading default for writes.
    Trading host -> read default for reads. This preserves every existing
    caller's explicit-URL semantics while routing each method to a host
    Kalshi currently accepts (session sh5b82e809, 410 evidence at 0138910).
    """
    base = _assert_demo_base_url(base_url)
    host = urlparse(base).hostname
    if host in _DEMO_SHARED_HOSTS:
        return base, base
    if host in _DEMO_READ_HOSTS:
        return base, KALSHI_DEMO_TRADE_BASE_URLS[0]
    return KALSHI_DEMO_READ_BASE_URLS[0], base


class KalshiError(Exception):
    def __init__(self, message, status=None, payload=None):
        super().__init__(message)
        self.status = status
        self.payload = payload


class GeoRestrictedError(KalshiError):
    """HTTP 403 geo-restriction (e.g. demo sports markets from a Washington
    runner, Issue #110). Callers must circuit-break: log once per run and
    stop attempting orders instead of repeating a doomed 403 every signal."""


_GEO_MARKERS = ("not currently allowed", "trading is not currently allowed",
                "washington", "geo", "restricted region", "not available in your")


def is_geo_restriction(status, payload=None, message: str = "") -> bool:
    """True when an error is Kalshi's 403 geo/region block (#110)."""
    if status != 403:
        return False
    text = f"{message} {payload or ''}".lower()
    return any(m in text for m in _GEO_MARKERS)


# --- Tick-size handling (#111) -------------------------------------------
# Kalshi markets publish `price_ranges`: bands of [start, end] each with
# its own tick_size (tapered markets tick $0.001 below $0.10 / above $0.90
# and $0.01 in between). Sending an off-grid limit price (e.g. 0.5450 on a
# 1-cent market) is rejected with HTTP 400 invalid_price. We therefore
# carry prices as Decimal dollars end-to-end and snap to the band's tick
# BEFORE sending — never by rounding to integer cents.
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_UP  # noqa: E402


def _dec(v):
    try:
        return Decimal(str(v))
    except Exception:
        return None


def parse_price_ranges(raw) -> list[dict]:
    """Normalize a market's raw `price_ranges` (several wire shapes seen)
    into [{start: Decimal, end: Decimal, tick: Decimal}]. Returns [] when
    the market carries no usable ranges (caller falls back to 1c tick)."""
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except Exception:
            return []
    if not isinstance(raw, (list, tuple)):
        return []
    out = []
    for band in raw:
        if not isinstance(band, dict):
            continue
        start = _dec(band.get("start", band.get("price_min", band.get("min_price"))))
        end = _dec(band.get("end", band.get("price_max", band.get("max_price"))))
        tick = _dec(band.get("tick_size", band.get("tick", band.get("step"))))
        if start is None or end is None or tick is None or tick <= 0:
            continue
        out.append({"start": start, "end": end, "tick": tick})
    return out


def tick_for_price(price, price_ranges=None) -> Decimal:
    """Tick size for `price` given normalized (or raw) `price_ranges`;
    defaults to $0.01 when the market publishes no ranges."""
    p = _dec(price)
    if p is None:
        return Decimal("0.01")
    ranges = price_ranges if (price_ranges and isinstance(price_ranges[0], dict)
                              and "tick" in price_ranges[0]) else parse_price_ranges(price_ranges)
    for band in ranges:
        if band["start"] <= p <= band["end"]:
            return band["tick"]
    return Decimal("0.01")


def snap_to_tick(price, tick, mode: str = "nearest") -> Decimal:
    """Snap a dollar price to the nearest multiple of `tick` (Decimal-exact).
    mode: nearest (half-up) | ceil | floor. Result clamped to (0, 1)."""
    p, t = _dec(price), _dec(tick)
    if p is None or t is None or t <= 0:
        raise KalshiError(f"cannot snap price {price!r} to tick {tick!r}")
    rounding = {"nearest": ROUND_HALF_UP, "ceil": ROUND_CEILING, "floor": ROUND_FLOOR}[mode]
    snapped = (p / t).quantize(Decimal("1"), rounding=rounding) * t
    if snapped <= 0:
        snapped = t
    if snapped >= 1:
        snapped = Decimal(1) - t
    return snapped


class _NoDemoRedirect(urllib.request.HTTPRedirectHandler):
    """Do not let a demo endpoint redirect a request to another origin."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise KalshiError(f"refusing Kalshi redirect to {newurl}")


def normalize_pem(raw: str) -> str:
    """Repair the usual damage from pasting a PEM into a GitHub secret:
    literal ``\\n`` sequences, CRLF, wrapping quotes, the whole key on one line,
    or bare base64 DER without armor. Never logs the key material."""
    s = (raw or "").strip().strip('"').strip("'").strip()
    s = s.replace("\\r\\n", "\n").replace("\\n", "\n").replace("\r\n", "\n").replace("\r", "\n")
    m = re.search(r"-----BEGIN ([A-Z0-9 ]+)-----(.*?)-----END \1-----", s, re.S)
    if m:
        label, body = m.group(1), re.sub(r"[^A-Za-z0-9+/=]", "", m.group(2))
        lines = [body[i:i + 64] for i in range(0, len(body), 64)]
        return f"-----BEGIN {label}-----\n" + "\n".join(lines) + f"\n-----END {label}-----\n"
    body = re.sub(r"[^A-Za-z0-9+/=]", "", s)
    if not body:
        raise KalshiError("private key secret is empty after normalization")
    lines = [body[i:i + 64] for i in range(0, len(body), 64)]
    return "-----BEGIN PRIVATE KEY-----\n" + "\n".join(lines) + "\n-----END PRIVATE KEY-----\n"


def load_signer(private_key_pem: str):
    """Return sign(message_bytes)->base64str for Ed25519/RSA/ECDSA PEMs."""
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ed25519, padding, ec, rsa
    key = serialization.load_pem_private_key(normalize_pem(private_key_pem).encode(), password=None)
    if isinstance(key, ed25519.Ed25519PrivateKey):
        return lambda msg: base64.b64encode(key.sign(msg)).decode()
    if isinstance(key, rsa.RSAPrivateKey):
        return lambda msg: base64.b64encode(key.sign(
            msg, padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                             salt_length=padding.PSS.DIGEST_LENGTH),
            hashes.SHA256())).decode()
    if isinstance(key, ec.EllipticCurvePrivateKey):
        from cryptography.hazmat.primitives.asymmetric.utils import (
            decode_dss_signature)
        def _sign(msg):
            der = key.sign(msg, ec.ECDSA(hashes.SHA256()))
            r, s = decode_dss_signature(der)
            return base64.b64encode(r.to_bytes(32, "big") + s.to_bytes(32, "big")).decode()
        return _sign
    raise KalshiError(f"unsupported private key type: {type(key).__name__}")


class KalshiClient:
    def __init__(self, *, key_id=None, private_key_pem=None, base_url=None,
                 timeout_s: float = 15.0, transport=None, allow_live_trading=False,
                 read_base_url=None, trade_base_url=None):
        self.key_id = key_id
        # `base_url` keeps its historical meaning (the trading-family anchor
        # by default); read/trade counterparts are derived from it so GETs
        # route to the read host and writes to the trading host after
        # Kalshi's 2026-12-24 split. Explicit read/trade overrides win.
        self.base_url = _assert_demo_base_url(
            base_url or KALSHI_DEMO_TRADE_BASE_URLS[0])
        read_base, trade_base = _demo_base_pair(self.base_url)
        self.read_base_url = _assert_demo_base_url(
            read_base_url) if read_base_url else read_base
        self.trade_base_url = _assert_demo_base_url(
            trade_base_url) if trade_base_url else trade_base
        self.timeout_s = timeout_s
        self.transport = transport  # callable(method, url, headers, body_bytes)->(status, dict)
        self._signer = load_signer(private_key_pem) if private_key_pem else None
        self.allow_live_trading = allow_live_trading

    def _base_for_method(self, method: str) -> str:
        """Host for this request, revalidated on every call (mutation-safe):
        GET -> read host, every other method -> trading host."""
        _assert_demo_base_url(self.base_url)  # anchor must stay allowlisted
        base = self.read_base_url if method.upper() == "GET" else self.trade_base_url
        return _assert_demo_base_url(base)

    # -- low level -----------------------------------------------------
    def _sign_path(self, path: str) -> str:
        """Kalshi signs the FULL request path, including the API prefix
        (e.g. /trade-api/v2/portfolio/balance), without the query string.
        Signing only the endpoint-relative path yields 401 on every signed call."""
        from urllib.parse import urlparse
        prefix = urlparse(self.base_url).path.rstrip("/")  # "/trade-api/v2"
        clean = path.split("?", 1)[0]
        if prefix and not clean.startswith(prefix):
            clean = prefix + clean
        return clean

    def _headers(self, method: str, path: str) -> dict:
        h = {"Accept": "application/json", "Content-Type": "application/json"}
        if self.key_id and self._signer:
            ts = str(int(time.time() * 1000))
            msg = f"{ts}{method.upper()}{self._sign_path(path)}".encode()
            h["KALSHI-ACCESS-KEY"] = self.key_id
            h["KALSHI-ACCESS-TIMESTAMP"] = ts
            h["KALSHI-ACCESS-SIGNATURE"] = self._signer(msg)
        return h

    # Retry policy (session sh98297a21, after a live HTTP 429 on
    # GET /portfolio/balance in the canonical Actions cycle 2026-12-25):
    # idempotent GETs retry on 429/5xx with exponential backoff; POSTs are
    # NEVER retried automatically (duplicate-order risk) — callers retry
    # with the same deterministic client_order_id instead.
    _RETRY_STATUSES = (429, 500, 502, 503, 504)
    _MAX_GET_ATTEMPTS = 4
    _BACKOFF_BASE_S = 1.0

    def request(self, method: str, path: str, body: dict | None = None, signed: bool = True) -> dict:
        # Revalidate on every request, not only at construction/order time.
        # This also protects read-only calls after a caller mutates base_url.
        self.base_url = _assert_demo_base_url(self.base_url)
        attempts = self._MAX_GET_ATTEMPTS if method.upper() == "GET" else 1
        last_exc: Exception | None = None
        for attempt in range(attempts):
            try:
                return self._request_once(method, path, body, signed)
            except KalshiError as e:
                last_exc = e
                if attempt + 1 >= attempts or e.status not in self._RETRY_STATUSES:
                    raise
                time.sleep(self._BACKOFF_BASE_S * (2 ** attempt))
        raise last_exc  # unreachable; keeps type-checkers happy

    def _request_once(self, method: str, path: str, body: dict | None = None, signed: bool = True) -> dict:
        # Keep the demo boundary on each individual attempt as well as on the
        # public request method, including direct private-helper callers.
        # Route by method (2026-12-24 Kalshi split): GETs to the read host,
        # writes to the trading host. Signing covers only the path, so the
        # hostname switch cannot change signatures.
        request_base = self._base_for_method(method)
        url = f"{request_base}{path}"
        headers = self._headers(method, path) if signed else {"Accept": "application/json"}
        data = json.dumps(body).encode() if body is not None else None
        if self.transport is not None:
            status, payload = self.transport(method, url, headers, data)
            if status >= 400:
                if is_geo_restriction(status, payload):
                    raise GeoRestrictedError(f"HTTP {status} {method} {path} (geo-restricted)", status, payload)
                raise KalshiError(f"HTTP {status} {method} {path}", status, payload)
            return payload or {}
        req = urllib.request.Request(url, data=data, headers=headers, method=method.upper())
        try:
            opener = urllib.request.build_opener(_NoDemoRedirect())
            with opener.open(req, timeout=self.timeout_s) as resp:
                # A custom transport/server must not be able to turn an allowed
                # demo URL into a production/lookalike request through redirect.
                final = urlparse(resp.geturl())
                base = urlparse(request_base)
                if (final.scheme, final.netloc) != (base.scheme, base.netloc):
                    raise KalshiError("refusing non-demo response origin")
                raw = resp.read().decode()
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as e:
            body_txt = e.read().decode(errors="replace")[:500]
            raise KalshiError(f"HTTP {e.code} {method} {path}: {body_txt}", e.code) from e
        except Exception as e:  # network/TLS/DNS — caller logs + continues
            raise KalshiError(f"network failure {method} {path}: {e}") from e

    # -- endpoints (v2) -------------------------------------------------
    def exchange_status(self) -> dict:
        return self.request("GET", "/exchange/status", signed=False)

    def get_markets(self, *, status="open", limit=100, cursor=None, series_ticker=None,
                    event_ticker=None, mve_filter=None) -> dict:
        q = f"?limit={limit}&status={status}"
        if cursor:
            q += f"&cursor={cursor}"
        if series_ticker:
            q += f"&series_ticker={series_ticker}"
        if event_ticker:
            q += f"&event_ticker={event_ticker}"
        if mve_filter:  # "exclude" drops multivariate (combo/parlay) markets per Kalshi docs
            q += f"&mve_filter={mve_filter}"
        return self.request("GET", f"/markets{q}", signed=False)

    def get_market(self, ticker: str) -> dict:
        return self.request("GET", f"/markets/{ticker}", signed=False)

    def get_events(self, *, status="open", limit=100, cursor=None, series_ticker=None) -> dict:
        q = f"?limit={limit}&status={status}"
        if cursor:
            q += f"&cursor={cursor}"
        if series_ticker:
            q += f"&series_ticker={series_ticker}"
        return self.request("GET", f"/events{q}", signed=False)

    def get_balance(self) -> dict:
        """Read-only authentication check target."""
        return self.request("GET", "/portfolio/balance")

    def get_positions(self) -> dict:
        return self.request("GET", "/portfolio/positions")

    def get_orders(self, *, status="resting") -> dict:
        return self.request("GET", f"/portfolio/orders?status={status}")

    # CreateOrder V2 book-side mapping (verified against the official Kalshi
    # API docs, 2026-12-25 session sh98297a21): the legacy
    # POST /portfolio/orders endpoint (action/side/count/yes_price cents) was
    # REMOVED in June 2026. The canonical endpoint is
    # POST /portfolio/events/orders with a single bid/ask book:
    #   buy YES / sell NO  -> side="bid"   buy NO / sell YES -> side="ask"
    # price is ALWAYS in Yes terms as a dollar string; count is a
    # fixed-point string; time_in_force + self_trade_prevention_type required.
    _V2_SIDE = {("buy", "yes"): "bid", ("sell", "no"): "bid",
                ("buy", "no"): "ask", ("sell", "yes"): "ask"}

    def place_order(self, *, ticker: str, action: str, side: str, count: int,
                    yes_price_cents: int = None, client_order_id: str = None,
                    time_in_force: str = "good_till_canceled",
                    yes_price_dollars=None, price_ranges=None) -> dict:
        """Place a limit order via CreateOrder V2.

        Preferred price input is ``yes_price_dollars`` (Decimal dollars,
        YES terms): it is snapped to the market's tick grid
        (``price_ranges`` bands; 1c default) so sub-cent tapered markets
        work and off-grid prices like 0.5450 on a 1c market can never be
        sent (#111). Legacy ``yes_price_cents`` (1..99) still works.
        For NO-side exposure the caller converts to YES terms first
        (see exits.apply_exit). Returns ``{"order": {...}}`` normalized."""
        # Two-key gate (session sh322a3fd6, pinned by
        # tests/test_demo_safety_invariants__sh322a3fd6.py): an order may only
        # proceed when the project policy flag and the per-client opt-in AGREE.
        #   policy False + opt-in False -> allowed  (the normal demo path)
        #   policy True  + opt-in True  -> allowed  (both keys turned)
        #   policy True  + opt-in False -> refused  (the original gate)
        #   policy False + opt-in True  -> refused  (added: an opt-in can no
        #     longer outrun a project policy that forbids real money — the
        #     quadrant the pre-reconciliation form left silently open)
        # Read the module global, never a captured local, so tests can
        # monkeypatch ``savehumanity.kalshi_client.ALLOW_REAL_MONEY``.
        # The exact-host demo allowlist below remains the hard boundary either
        # way: no configuration reaches a production host from this client.
        if bool(ALLOW_REAL_MONEY) != bool(self.allow_live_trading):
            raise KalshiError(
                "real-money trading requires BOTH keys to agree: project policy "
                f"ALLOW_REAL_MONEY={ALLOW_REAL_MONEY!r} and per-client "
                f"allow_live_trading={self.allow_live_trading!r}; this client is "
                "demo-only")
        # Revalidate at the order boundary as well as construction time. This
        # protects callers that mutate a client or reuse it after configuration
        # changes; no order can be sent to a lookalike or production host.
        _assert_demo_base_url(self.base_url)
        if action not in ("buy", "sell") or side not in ("yes", "no"):
            raise KalshiError(f"invalid action/side: {action}/{side}")
        if yes_price_dollars is not None:
            tick = tick_for_price(yes_price_dollars, price_ranges)
            snapped = snap_to_tick(yes_price_dollars, tick)
            price_str = f"{snapped:.4f}"
            if count <= 0 or snapped <= 0 or snapped >= 1:
                raise KalshiError("invalid count/price for Kalshi contracts (dollars 0..1)")
        elif yes_price_cents is not None:
            # Issue #111: whole cents only. A float such as 54.5 would be sent as
            # "0.5450", which is off the grid for 1c markets (invalid_price).
            if isinstance(yes_price_cents, bool) or not isinstance(yes_price_cents, int):
                raise KalshiError("invalid price: yes_price_cents must be a whole-cent integer (#111)")
            if count <= 0 or not (1 <= yes_price_cents <= 99):
                raise KalshiError("invalid count/price for Kalshi contracts (cents 1..99)")
            price_str = f"{yes_price_cents / 100.0:.4f}"
        else:
            raise KalshiError("place_order needs yes_price_dollars (preferred) or yes_price_cents")
        tif = "good_till_canceled" if time_in_force == "good_till_cancelled" else time_in_force
        body = {"ticker": ticker, "side": self._V2_SIDE[(action, side)],
                "count": f"{int(count)}.00",
                "price": price_str,
                "time_in_force": tif,
                "self_trade_prevention_type": "taker_at_cross",
                "client_order_id": client_order_id}
        resp = self.request("POST", "/portfolio/events/orders", body=body)
        if isinstance(resp, dict) and "order" not in resp and resp.get("order_id"):
            resp = {"order": resp}  # V2 responses may be flat; normalize
        return resp

    def auth_check(self) -> dict:
        """First step of every live run: prove credentials WITHOUT trading."""
        bal = self.get_balance()
        return {"authenticated": True, "balance": bal}


# Legacy alias (session sh73ffd36c merge): older session modules
# (maxexec_c57367ad, fills_fee_check) import KalshiDemoClient from this
# module; the canonical client is KalshiClient with read/trade routing.
KalshiDemoClient = KalshiClient


class MockKalshiTransport:
    """Deterministic in-memory Kalshi demo for offline tests/pipeline.
    Enforces the same idempotency rule as the real API: a repeated
    client_order_id returns the original order instead of duplicating.

    ``immediate_fill=False`` (default) mimics a resting limit order: the
    order is accepted but NOTHING is filled (fill_count 0.00) — the honest
    offline analogue of a real resting Kalshi order. Tests that need a
    filled mock position pass ``immediate_fill=True`` (status executed,
    fill_count == count) instead of having production code pretend an
    accepted order filled (Priority-1 accounting rule)."""

    def __init__(self, markets=None, balance_cents=100_000, *, immediate_fill: bool = False):
        self.markets = markets or {}
        self.balance_cents = balance_cents
        self.immediate_fill = immediate_fill
        self.orders: dict[str, dict] = {}
        self.calls: list[tuple] = []

    def __call__(self, method, url, headers, body):
        self.calls.append((method, url, headers, body))
        path = url.split("/trade-api/v2", 1)[-1]
        if method == "GET" and path.startswith("/markets/"):
            t = path.split("/")[-1].split("?")[0]
            m = self.markets.get(t)
            return (200, {"market": m}) if m else (404, {"error": "not found"})
        if method == "GET" and path.startswith("/markets"):
            return 200, {"markets": list(self.markets.values()), "cursor": ""}
        if method == "GET" and path == "/portfolio/balance":
            return 200, {"balance": self.balance_cents, "updated_ts": int(time.time())}
        if method == "GET" and path.startswith("/portfolio/orders"):
            return 200, {"orders": list(self.orders.values())}
        if method == "POST" and path in ("/portfolio/orders", "/portfolio/events/orders"):
            payload = json.loads(body.decode())
            coid = payload.get("client_order_id")
            if coid in self.orders:
                return 200, {"order": self.orders[coid], "duplicate_prevented": True}
            order = {"order_id": f"mock-{len(self.orders)+1}", "status": "resting", **payload}
            if self.immediate_fill:
                order["status"] = "executed"
                order["fill_count"] = payload.get("count", "0.00")
                order["remaining_count"] = "0.00"
            else:
                order.setdefault("fill_count", "0.00")
            self.orders[coid] = order
            return 201, {"order": order}
        if method == "GET" and path == "/exchange/status":
            return 200, {"exchange_open": True, "mock": True}
        return 404, {"error": f"unmocked {method} {path}"}

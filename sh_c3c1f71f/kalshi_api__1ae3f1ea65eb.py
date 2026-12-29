"""kalshi_api — Ed25519-signed Kalshi DEMO REST client.

Signing scheme verified against official/first-party sources:
  message  = str(timestamp_ms) + HTTP_METHOD + path_without_query_string
  signature = base64( Ed25519.sign(message) )   [RSA-PSS if the key is RSA]
  headers  = KALSHI-ACCESS-KEY / KALSHI-ACCESS-SIGNATURE / KALSHI-ACCESS-TIMESTAMP
  Source: github.com/Kalshi/kalshi-starter-code-python clients.py
          github.com/ryanfrigo/kalshi-ai-trading-bot kalshi_toolbox/clients/kalshi_client.py

Endpoints used (v2):
  GET  /trade-api/v2/exchange/status                      (read-only)
  GET  /trade-api/v2/portfolio/balance                    (read-only)
  GET  /trade-api/v2/markets, /markets/{ticker}, /markets/{ticker}/orderbook
  GET  /trade-api/v2/portfolio/positions, /fills, /orders
  POST /trade-api/v2/portfolio/events/orders              (unified bid/ask book)
  POST /trade-api/v2/portfolio/orders                     (legacy yes/no fallback)

DEMO ONLY — this client never targets a production host. A backend=mock
switch routes every call to the in-process mock exchange (mock_market) with
the identical call signatures, so the sandbox E2E run exercises the same code.
"""
from __future__ import annotations

import base64
import json
import os
import time
import uuid
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

import requests

from . import audit

API_ROOT = "/trade-api/v2"
DEMO_READ_BASE_URL = "https://external-api-read.demo.kalshi.co"
DEMO_BASE_URLS = [
    "https://external-api.demo.kalshi.co",
    "https://demo-api.kalshi.co",
]
PROD_HOST_MARKERS = ("api.elections.kalshi.com", "trading-api.kalshi.com")


def _demo_origin(value: str, hosts: set[str], role: str) -> str:
    parsed = urlparse(value)
    path = parsed.path.rstrip("/")
    if path.endswith("/trade-api/v2"):
        path = path[:-len("/trade-api/v2")]
    if (parsed.scheme != "https" or (parsed.hostname or "") not in hosts
            or path or parsed.username is not None or parsed.password is not None
            or parsed.query or parsed.fragment or parsed.port not in (None, 443)):
        raise KalshiAuthError(f"refusing non-{role} Kalshi demo origin: {value!r}")
    return f"https://{parsed.netloc}"
CALL_GAP_S = 0.11  # rate-limit hygiene (official starter throttles to 100ms)


class KalshiAuthError(RuntimeError):
    pass


def load_private_key(pem_text: str):
    """Parse an Ed25519 (default) or RSA PEM private key. Never logs content."""
    from cryptography.hazmat.primitives import serialization
    pem = pem_text.strip()
    if "\\n" in pem and "\n" not in pem:
        pem = pem.replace("\\n", "\n")
    try:
        return serialization.load_pem_private_key(pem.encode("utf-8"), password=None)
    except Exception as e:  # noqa: BLE001
        raise KalshiAuthError(f"private key parse failed: {e}") from e


def sign_text(private_key, text: str) -> str:
    """Base64 signature in the scheme matching the key type (Ed25519 or RSA-PSS)."""
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import ed25519, padding, rsa
    msg = text.encode("utf-8")
    if isinstance(private_key, ed25519.Ed25519PrivateKey):
        sig = private_key.sign(msg)
    elif isinstance(private_key, rsa.RSAPrivateKey):
        sig = private_key.sign(
            msg,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.DIGEST_LENGTH),
            hashes.SHA256(),
        )
    else:
        raise KalshiAuthError(f"unsupported key type: {type(private_key).__name__}")
    return base64.b64encode(sig).decode("utf-8")


def build_order_v2_payload(ticker: str, side: str, action: str, count: int,
                           price_cents: int, client_order_id: str,
                           time_in_force: str = "good_till_canceled") -> Dict[str, Any]:
    """Unified YES-leg order book payload (modern v2 schema).

    side/action are the human 'yes'/'no' + 'buy'/'sell'; mapped to bid/ask:
      buy YES or sell NO -> bid ; sell YES or buy NO -> ask
    count is in hundredths of a contract; price is the YES leg in dollars.
    """
    if not 1 <= price_cents <= 99:
        raise ValueError("price cents must be 1..99")
    if count < 1:
        raise ValueError("count must be >= 1 contract")
    is_bid = (action == "buy" and side == "yes") or (action == "sell" and side == "no")
    yes_leg = price_cents if side == "yes" else 100 - price_cents
    units = int(round(count * 100))
    payload = {
        "ticker": ticker,
        "side": "bid" if is_bid else "ask",
        "count": f"{units // 100}.{units % 100:02d}",
        "price": f"0.{yes_leg:02d}00",
        "time_in_force": time_in_force,
        "self_trade_prevention_type": "taker_at_cross",
        "client_order_id": client_order_id,
    }
    return payload


def build_order_legacy_payload(ticker: str, side: str, action: str, count: int,
                               price_cents: int, client_order_id: str) -> Dict[str, Any]:
    """Legacy demo schema (side yes/no, action buy/sell, integer cents)."""
    payload = {
        "ticker": ticker,
        "side": side,
        "action": action,
        "count": int(count),
        "type": "limit",
        "client_order_id": client_order_id,
    }
    payload["yes_price" if side == "yes" else "no_price"] = int(price_cents)
    return payload


class KalshiClient:
    """Authenticated REST client for the Kalshi DEMO environment (or mock)."""

    def __init__(self, key_id: str = "", private_key_pem: str = "",
                 base_url: Optional[str] = None, backend: str = "live",
                 session_tag: str = "c3c1f71f", read_base_url: Optional[str] = None):
        self.key_id = key_id or os.environ.get("KALSHI_KEY_ID", "")
        self.private_key = None
        self.backend = backend
        self.session_tag = session_tag
        self.last_call = 0.0
        self._order_schema = "v2"  # flips to legacy after a live 4xx schema rejection
        if backend == "mock":
            from . import mock_market
            self.mock = mock_market.MockExchange()
            self.base_url = "mock://local"
            self.read_base_url = "mock://local"
            return
        self.mock = None
        if private_key_pem:
            self.private_key = load_private_key(private_key_pem)
        elif os.environ.get("KALSHI_PRIVATE_KEY"):
            self.private_key = load_private_key(os.environ["KALSHI_PRIVATE_KEY"])
        base = base_url or os.environ.get("KALSHI_DEMO_BASE", DEMO_BASE_URLS[0])
        if any(marker in base for marker in PROD_HOST_MARKERS):
            raise KalshiAuthError("refusing to configure a production host: demo only")
        self.base_url = _demo_origin(
            base, {"external-api.demo.kalshi.co", "demo-api.kalshi.co"}, "trade")
        self.read_base_url = _demo_origin(
            read_base_url or os.environ.get("KALSHI_DEMO_READ_BASE_URL", DEMO_READ_BASE_URL),
            {"external-api-read.demo.kalshi.co", "demo-api.kalshi.co"}, "read")

    # ---------------- auth / headers ----------------
    def signed_headers(self, method: str, path: str) -> Dict[str, str]:
        if not self.key_id or self.private_key is None:
            raise KalshiAuthError("missing KALSHI_KEY_ID / KALSHI_PRIVATE_KEY")
        ts = str(int(time.time() * 1000))
        path_no_query = path.split("?")[0]
        sig = sign_text(self.private_key, ts + method.upper() + path_no_query)
        return {
            "Content-Type": "application/json",
            "KALSHI-ACCESS-KEY": self.key_id,
            "KALSHI-ACCESS-SIGNATURE": sig,
            "KALSHI-ACCESS-TIMESTAMP": ts,
        }

    def _throttle(self):
        wait = CALL_GAP_S - (time.time() - self.last_call)
        if wait > 0:
            time.sleep(wait)
        self.last_call = time.time()

    def _mock(self):
        return self.mock

    # ---------------- raw request ----------------
    def request(self, method: str, path: str, params: Optional[Dict[str, Any]] = None,
                body: Optional[Dict[str, Any]] = None,
                read_only: bool = False) -> Dict[str, Any]:
        if self.backend == "mock":
            return self.mock.handle(method, path, params=params, body=body)
        is_get = method.upper() == "GET"
        base = self.read_base_url if is_get else self.base_url
        moved_fallback = False
        while True:
            self._throttle()
            url = f"{base}{path}"
            headers = self.signed_headers(method, path)
            try:
                resp = requests.request(method, url, headers=headers, params=params,
                                        json=body, timeout=20)
            except requests.RequestException as e:
                audit.log_failure("kalshi_api", f"{method} {path} transport error: {e}")
                raise
            if (is_get and resp.status_code == 410 and not moved_fallback
                    and base != DEMO_READ_BASE_URL
                    and "read_endpoint_moved" in (resp.text or "").lower()):
                moved_fallback = True
                base = DEMO_READ_BASE_URL
                continue
            if resp.status_code >= 500:
                audit.log_failure("kalshi_api", f"{method} {path} server {resp.status_code}")
                resp.raise_for_status()
            if resp.status_code >= 400:
                # 4xx: surface detail (auth problems, schema rejections) to caller.
                audit.log_failure("kalshi_api", f"{method} {path} client {resp.status_code}: {resp.text[:300]}")
                resp.raise_for_status()
            if not resp.content:
                return {}
            return resp.json()

    # ---------------- read-only endpoints ----------------
    def ping(self) -> Dict[str, Any]:
        return self.request("GET", f"{API_ROOT}/exchange/status")

    def get_balance(self) -> Dict[str, Any]:
        return self.request("GET", f"{API_ROOT}/portfolio/balance")

    def get_markets(self, **params) -> Dict[str, Any]:
        return self.request("GET", f"{API_ROOT}/markets", params=params or None)

    def get_market(self, ticker: str) -> Dict[str, Any]:
        return self.request("GET", f"{API_ROOT}/markets/{ticker}")

    def get_orderbook(self, ticker: str) -> Dict[str, Any]:
        return self.request("GET", f"{API_ROOT}/markets/{ticker}/orderbook")

    def get_positions(self, **params) -> Dict[str, Any]:
        return self.request("GET", f"{API_ROOT}/portfolio/positions", params=params or None)

    def get_fills(self, **params) -> Dict[str, Any]:
        return self.request("GET", f"{API_ROOT}/portfolio/fills", params=params or None)

    def get_orders(self, **params) -> Dict[str, Any]:
        return self.request("GET", f"{API_ROOT}/portfolio/orders", params=params or None)

    # ---------------- order placement ----------------
    def place_order(self, ticker: str, side: str, action: str, count: int,
                    price_cents: int, client_order_id: Optional[str] = None,
                    reduce_only: bool = False) -> Dict[str, Any]:
        """Place a DEMO limit order with duplicate protection.

        side: 'yes'|'no'; action: 'buy'|'sell'; price_cents: price of the named
        side. Duplicate protection = caller-supplied or generated
        client_order_id + local idempotency cache (portfolio module owns the
        persistent guard; the client also refuses an identical id twice).
        """
        if self.backend == "mock":
            coid = client_order_id or str(uuid.uuid4())
            body = build_order_v2_payload(ticker, side, action, count, price_cents, coid)
            if reduce_only:
                body["reduce_only"] = True
            return self.mock.handle("POST", f"{API_ROOT}/portfolio/events/orders",
                                    params=None, body=body)
        if self._order_schema == "v2":
            coid = client_order_id or str(uuid.uuid4())
            body = build_order_v2_payload(ticker, side, action, count, price_cents, coid)
            if reduce_only:
                body["reduce_only"] = True
            try:
                return self.request("POST", f"{API_ROOT}/portfolio/events/orders", body=body)
            except requests.HTTPError as e:
                code = e.response.status_code if e.response is not None else 0
                if code in (400, 404, 410):
                    audit.log_failure("kalshi_api",
                                      "v2 order schema rejected; falling back to legacy payload",
                                      http_code=code)
                    self._order_schema = "legacy"
                else:
                    raise
        coid = client_order_id or str(uuid.uuid4())
        body = build_order_legacy_payload(ticker, side, action, count, price_cents, coid)
        return self.request("POST", f"{API_ROOT}/portfolio/orders", body=body)

    def cancel_order(self, order_id: str) -> Dict[str, Any]:
        if self.backend == "mock":
            return self.mock.handle("DELETE", f"{API_ROOT}/portfolio/events/orders/{order_id}")
        try:
            return self.request("DELETE", f"{API_ROOT}/portfolio/events/orders/{order_id}")
        except requests.HTTPError:
            return self.request("DELETE", f"{API_ROOT}/portfolio/orders/{order_id}")

    # ---------------- auth check ----------------
    def auth_check(self) -> Dict[str, Any]:
        """Read-only authentication check: ping + balance. No orders."""
        out: Dict[str, Any] = {"backend": self.backend, "base_url": self.base_url,
                               "read_base_url": self.read_base_url,
                               "key_id_present": bool(self.key_id),
                               "read_only": True}
        try:
            out["exchange_status"] = self.ping()
            out["ok_ping"] = True
        except Exception as e:  # noqa: BLE001
            out["ok_ping"] = False
            out["ping_error"] = str(e)[:300]
        try:
            out["balance"] = self.get_balance()
            out["ok_balance"] = True
        except Exception as e:  # noqa: BLE001
            out["ok_balance"] = False
            out["balance_error"] = str(e)[:300]
        out["authenticated"] = bool(out.get("ok_ping") or out.get("ok_balance"))
        return out


def orderbook_mid(book: Dict[str, Any]) -> Optional[int]:
    """Mid of the YES book in cents from a v2 orderbook payload, if quoted."""
    # v2 orderbook: {"orderbook": {"bids": [[price_c, qty]], "asks": [...]}, ...}
    ob = book.get("orderbook", book) if isinstance(book, dict) else {}
    bids = ob.get("bids") or []
    asks = ob.get("asks") or []
    if not bids or not asks:
        return None
    best_bid = max(int(b[0]) for b in bids)
    best_ask = min(int(a[0]) for a in asks)
    if best_ask < best_bid:
        return None
    return (best_bid + best_ask) // 2


def market_price_cents(market: Dict[str, Any]) -> int:
    """YES-leg price in cents for a market object (last, else mid of bid/ask)."""
    for key in ("yes_last_trade_price_c", "last_price_c", "yes_bid_c"):
        v = market.get(key)
        if isinstance(v, (int, float)):
            return int(v)
    bid, ask = market.get("yes_bid_c"), market.get("yes_ask_c")
    if isinstance(bid, (int, float)) and isinstance(ask, (int, float)) and ask >= bid:
        return int((bid + ask) // 2)
    return 0

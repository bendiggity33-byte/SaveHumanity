"""Kalshi DEMO client. Ed25519 (direct) or RSA-PSS-SHA256 signing per docs:
message = timestamp_ms + METHOD + path_without_query; base64(signature).
GET -> read host, POST/DELETE -> trading host. Demo keys only work on demo.
Docs: https://docs.kalshi.com/getting_started/api_keys
      https://docs.kalshi.com/getting_started/api_environments
Never places an order unless explicitly called by pipeline after gates pass.
"""
from __future__ import annotations
import base64, hashlib, json, os, time, urllib.request, urllib.error
from pathlib import Path
from .config import KALSHI_DEMO_READ, KALSHI_DEMO_TRADE, assert_demo_url

def _load_key(pem_text: str):
    from cryptography.hazmat.primitives import serialization
    return serialization.load_pem_private_key(pem_text.encode(), password=None)

def _sign(key, timestamp_ms: str, method: str, path: str) -> str:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.asymmetric import padding
    from cryptography.hazmat.primitives import hashes
    msg = f"{timestamp_ms}{method}{path.split('?')[0]}".encode()
    if isinstance(key, Ed25519PrivateKey):
        sig = key.sign(msg)
    else:
        sig = key.sign(msg, padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                                        salt_length=padding.PSS.DIGEST_LENGTH), hashes.SHA256())
    return base64.b64encode(sig).decode()

class KalshiDemoClient:
    def __init__(self, key_id: str | None = None, private_key_pem: str | None = None,
                 read_host: str = KALSHI_DEMO_READ, trade_host: str = KALSHI_DEMO_TRADE, timeout: float = 20.0):
        assert_demo_url(read_host); assert_demo_url(trade_host)
        self.key_id = key_id or os.environ.get("KALSHI_KEY_ID", "")
        pem = private_key_pem or os.environ.get("KALSHI_PRIVATE_KEY", "")
        self._pem_path = os.environ.get("KALSHI_PRIVATE_KEY_PATH", "")
        if self._pem_path and Path(self._pem_path).exists():
            pem = Path(self._pem_path).read_text()
        self.read_host, self.trade_host, self.timeout = read_host, trade_host, timeout
        self._key = _load_key(pem) if pem and self.key_id else None
        self.last_error: str | None = None

    @property
    def configured(self) -> bool:
        return bool(self.key_id and self._key is not None)

    def _request(self, method: str, path: str, query: str = "", body: dict | None = None,
                 auth: bool = True) -> tuple[dict | None, dict]:
        host = self.read_host if method == "GET" else self.trade_host
        url = f"{host}{path}" + (f"?{query}" if query else "")
        ts = str(int(time.time() * 1000))
        headers = {"Accept": "application/json", "Content-Type": "application/json"}
        if auth:
            if not self.configured:
                self.last_error = "Kalshi demo credentials not configured (KALSHI_KEY_ID/KALSHI_PRIVATE_KEY)"
                return None, {"status": None, "error": self.last_error, "url": url, "ts_epoch": time.time()}
            headers.update({"KALSHI-ACCESS-KEY": self.key_id,
                            "KALSHI-ACCESS-TIMESTAMP": ts,
                            "KALSHI-ACCESS-SIGNATURE": _sign(self._key, ts, method, path)})
        data = json.dumps(body).encode() if body is not None else None
        meta = {"url": url, "status": None, "error": None, "ts_epoch": time.time(), "method": method, "path": path}
        try:
            req = urllib.request.Request(url, data=data, headers=headers, method=method)
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                meta["status"] = r.status
                return json.loads(r.read().decode("utf-8", "replace") or "{}"), meta
        except urllib.error.HTTPError as e:
            meta["status"] = e.code
            try: meta["error"] = e.read().decode("utf-8", "replace")[:500]
            except Exception: meta["error"] = f"HTTP {e.code}"
            self.last_error = meta["error"]
            return None, meta
        except Exception as e:
            meta["error"] = f"{type(e).__name__}: {e}"; self.last_error = meta["error"]
            return None, meta

    # --- public market data (no auth needed, but signed if configured) ---
    def list_series(self, category: str | None = None, limit: int = 100):
        q = f"limit={limit}" + (f"&category={category}" if category else "")
        return self._request("GET", "/series", q, auth=self.configured)
    def get_series(self, ticker: str):
        return self._request("GET", f"/series/{ticker}", auth=False)
    def list_events(self, series_ticker: str | None = None, status: str = "open", limit: int = 100):
        q = f"limit={limit}&status={status}" + (f"&series_ticker={series_ticker}" if series_ticker else "")
        return self._request("GET", "/events", q, auth=False)
    def list_markets(self, series_ticker: str | None = None, event_ticker: str | None = None,
                     status: str = "open", limit: int = 100):
        q = f"limit={limit}&status={status}"
        if series_ticker: q += f"&series_ticker={series_ticker}"
        if event_ticker: q += f"&event_ticker={event_ticker}"
        return self._request("GET", "/markets", q, auth=False)
    def get_market(self, ticker: str):
        return self._request("GET", f"/markets/{ticker}", auth=False)
    def get_orderbook(self, ticker: str):
        return self._request("GET", f"/markets/{ticker}/orderbook", auth=False)

    # --- authenticated reads (read-only check uses balance) ---
    def auth_check(self) -> tuple[bool, dict, dict]:
        data, meta = self._request("GET", "/portfolio/balance")
        return (data is not None), (data or {}), meta
    def get_balance(self): return self._request("GET", "/portfolio/balance")
    def get_positions(self): return self._request("GET", "/portfolio/positions")
    def list_orders(self, status: str = "resting"): return self._request("GET", "/portfolio/orders", f"status={status}")
    def list_fills(self): return self._request("GET", "/portfolio/fills")

    # --- trading (demo only; pipeline gates before calling) ---
    # V2 Create Order (verified 2026-12-25 against official docs + SDK):
    # POST /portfolio/events/orders, side bid=buy YES / ask=sell YES (= buy NO at 1-price),
    # price = YES price as dollar string, count = dollar-string contracts,
    # time_in_force + self_trade_prevention_type required, client_order_id idempotent.
    # Legacy POST /portfolio/orders was removed (HTTP 410) June 2026.
    # Sources: https://docs.kalshi.com/api-reference/orders/create-order-v2
    #            https://dev.to/casatrick/kalshi-api-410-gone-how-to-move-your-bot-to-v2-orders-1fj4
    def place_order(self, ticker: str, side: str, count: int, limit_price_cents: int,
                    client_order_id: str, order_path: str = "/portfolio/events/orders"):
        body = build_v2_order_body(ticker, side, count, limit_price_cents, client_order_id)
        return self._request("POST", order_path, "", body)

    def place_order_body(self, body: dict, order_path: str = "/portfolio/events/orders"):
        return self._request("POST", order_path, "", body)

    def cancel_order(self, order_id: str):
        return self._request("DELETE", f"/portfolio/events/orders/{order_id}")

def deterministic_client_order_id(ticker: str, side: str, reason_hash: str) -> str:
    """Idempotency: same signal+reason -> same id -> duplicate-safe retries."""
    return "sh2-" + hashlib.sha256(f"{ticker}|{side}|{reason_hash}".encode()).hexdigest()[:24]


def build_v2_order_body(ticker: str, side: str, count: int, limit_price_cents: int, client_order_id: str) -> dict:
    """Convert legacy (buy yes/no @ cents) intent to V2 body. Pure function — unit-tested.
    Buy YES 56c -> bid @ "0.5600"; Buy NO 40c -> ask @ "0.6000" (YES price = 1 - NO price)."""
    cents = max(1, min(99, int(limit_price_cents)))
    if side.lower() == "yes":
        return {"ticker": ticker, "side": "bid", "count": f"{int(count)}.00", "price": f"{cents/100:.4f}",
                "time_in_force": "good_till_canceled", "self_trade_prevention_type": "taker_at_cross",
                "client_order_id": client_order_id}
    yes_cents = 100 - cents
    return {"ticker": ticker, "side": "ask", "count": f"{int(count)}.00", "price": f"{yes_cents/100:.4f}",
            "time_in_force": "good_till_canceled", "self_trade_prevention_type": "taker_at_cross",
            "client_order_id": client_order_id}


def build_v2_exit_body(ticker: str, position_side: str, exit_price_cents: int, count: int, client_order_id: str) -> dict:
    """Exit a long position on the V2 single-book (YES-scale) endpoint.
    Long YES -> sell YES = ask @ yes_exit_price.
    Long NO (bought NO @ exit_price_cents) -> buy YES = bid @ (100 - exit_price_cents)."""
    cents = max(1, min(99, int(exit_price_cents)))
    if position_side.lower() == "yes":
        side, yes_cents = "ask", cents
    else:
        side, yes_cents = "bid", 100 - cents
    return {"ticker": ticker, "side": side, "count": f"{int(count)}.00", "price": f"{yes_cents/100:.4f}",
            "time_in_force": "immediate_or_cancel", "self_trade_prevention_type": "taker_at_cross",
            "client_order_id": client_order_id}

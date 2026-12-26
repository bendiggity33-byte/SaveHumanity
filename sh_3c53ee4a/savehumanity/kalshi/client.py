"""Kalshi DEMO REST client.

Verified behaviour (Kalshi docs + Nov 2026 V2 notes, retrieved 2026-12-25):
  * Demo REST https://external-api.demo.kalshi.co/trade-api/v2 (alt host
    https://demo-api.kalshi.co/trade-api/v2). Demo keys only work on demo.
  * Public endpoints (markets, orderbook) need no key.
  * Order WRITES use V2: POST /portfolio/events/orders — legacy
    POST /portfolio/orders now returns 410. V2 shape: side is the YES-leg
    book side ('bid' buys YES, 'ask' sells YES / buys NO at 1-price),
    price is a YES-scale dollar string (4dp), count a string,
    time_in_force and self_trade_prevention_type required,
    client_order_id is the server idempotency key.
    NEVER auto-retry order POSTs (a retry with a fresh id can double-fill);
    callers retry only by re-presenting the SAME client_order_id.
  * Reads stay on /portfolio/orders, /portfolio/balance, /portfolio/positions.

This client refuses any non-demo host at construction (config guard).
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

from ..config import Config, assert_demo_environment
from ..timeutil import epoch_ms


class KalshiError(RuntimeError):
    def __init__(self, message: str, status: int | None = None, body: str = ""):
        super().__init__(message)
        self.status = status
        self.body = body


def _new_id() -> str:
    return str(uuid.uuid4())


class KalshiDemoClient:
    def __init__(self, cfg: Config, *, private_key=None, transport=None):
        self.base = assert_demo_environment(cfg.kalshi_base_url)
        self.cfg = cfg
        self._key = private_key
        self._transport = transport  # callable(method,url,headers,body)->(status,bytes) for tests
        self.timeout = 20

    # -- low level ---------------------------------------------------------
    def _request(self, method: str, path: str, *, auth: bool, body: dict | None = None,
                 params: dict | None = None) -> dict:
        url = self.base + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        headers = {"Accept": "application/json", "Content-Type": "application/json"}
        if auth:
            if not self.cfg.has_credentials():
                raise KalshiError("No Kalshi demo credentials (KALSHI_KEY_ID/KALSHI_PRIVATE_KEY).")
            if self._key is None:
                from .signing import load_private_key
                self._key = load_private_key(self.cfg.private_key_pem)
            sign_path = "/trade-api/v2" + path  # full path from API root, no query
            headers.update(__import__("savehumanity.kalshi.signing", fromlist=["build_auth_headers"])
                           .build_auth_headers(self.cfg.key_id, self._key, method, sign_path, epoch_ms()))
        payload = json.dumps(body).encode("utf-8") if body is not None else None

        def _send_once():
            if self._transport is not None:
                return self._transport(method, url, headers, payload)
            req = urllib.request.Request(url, data=payload, headers=headers, method=method)
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    return resp.status, resp.read()
            except urllib.error.HTTPError as e:
                return e.code, e.read()
            except urllib.error.URLError as e:
                raise KalshiError(f"Network failure reaching Kalshi demo API: {e}") from e

        status, raw = _send_once()
        # Rate-limit backoff for idempotent GETs only (429 observed live on
        # GET /events, run 52013851236). POSTs are NEVER auto-retried above.
        _attempt = 0
        while status == 429 and method == "GET" and _attempt < 2:
            _attempt += 1
            time.sleep(2 * _attempt)
            status, raw = _send_once()
        text = raw.decode("utf-8", "replace") if isinstance(raw, (bytes, bytearray)) else str(raw)
        if status >= 400:
            raise KalshiError(f"Kalshi demo API {method} {path} -> HTTP {status}", status=status, body=text)
        return json.loads(text) if text.strip() else {}

    # -- public reads --------------------------------------------------------
    def list_markets(self, *, status: str = "open", category: str | None = None,
                     series_ticker: str | None = None, limit: int = 100, cursor: str | None = None) -> dict:
        params: dict = {"limit": limit}
        if status:
            params["status"] = status
        if category:
            params["category"] = category
        if series_ticker:
            params["series_ticker"] = series_ticker
        if cursor:
            params["cursor"] = cursor
        return self._request("GET", "/markets", auth=False, params=params)

    def get_market(self, ticker: str) -> dict:
        return self._request("GET", f"/markets/{urllib.parse.quote(ticker, safe='')}", auth=False)

    def get_orderbook(self, ticker: str, depth: int = 0) -> dict:
        return self._request("GET", f"/markets/{urllib.parse.quote(ticker, safe='')}/orderbook",
                             auth=False, params={"depth": depth} if depth else None)

    def list_events(self, *, status: str = "open", category: str | None = None,
                    limit: int = 100, cursor: str | None = None) -> dict:
        params: dict = {"limit": limit}
        if status:
            params["status"] = status
        if category:
            params["category"] = category
        if cursor:
            params["cursor"] = cursor
        return self._request("GET", "/events", auth=False, params=params)

    def get_event(self, event_ticker: str) -> dict:
        """Single event detail (includes nested markets + category/series)."""
        return self._request("GET", f"/events/{urllib.parse.quote(event_ticker, safe='')}", auth=False)

    # -- authenticated reads (auth check uses ONLY these) -------------------
    def get_balance(self) -> dict:
        return self._request("GET", "/portfolio/balance", auth=True)

    def get_positions(self) -> dict:
        return self._request("GET", "/portfolio/positions", auth=True)

    def list_orders(self, *, status: str | None = None, limit: int = 100) -> dict:
        params: dict = {"limit": limit}
        if status:
            params["status"] = status
        return self._request("GET", "/portfolio/orders", auth=True, params=params)

    # -- writes (V2) ---------------------------------------------------------
    @staticmethod
    def v2_body(*, ticker: str, outcome_side: str, action: str, price_dollars: float,
                count: float, client_order_id: str,
                time_in_force: str = "good_till_canceled",
                self_trade_prevention_type: str = "taker_at_cross") -> dict:
        """Map (buy YES / buy NO / sell YES / sell NO) onto the V2 YES-leg book.

        bid = buy YES (or sell NO); ask = sell YES (or buy NO).
        Price is ALWAYS the YES price: buy NO at p -> ask at (1-p).
        """
        outcome_side = outcome_side.lower()
        action = action.lower()
        long_yes = (action == "buy") == (outcome_side == "yes")
        side = "bid" if long_yes else "ask"
        yes_price = price_dollars if outcome_side == "yes" else 1.0 - price_dollars
        return {
            "ticker": ticker,
            "side": side,
            "count": f"{count:.2f}",
            "price": f"{yes_price:.4f}",
            "time_in_force": time_in_force,
            "self_trade_prevention_type": self_trade_prevention_type,
            "client_order_id": client_order_id,
        }

    def create_order_v2(self, *, ticker: str, outcome_side: str, action: str, price_dollars: float,
                        count: float, client_order_id: str | None = None, **kw) -> dict:
        """Place a V2 demo order. client_order_id defaults to a fresh UUID;
        callers managing idempotency MUST pass their own stable id."""
        body = self.v2_body(ticker=ticker, outcome_side=outcome_side, action=action,
                            price_dollars=price_dollars, count=count,
                            client_order_id=client_order_id or _new_id(), **kw)
        return self._request("POST", "/portfolio/events/orders", auth=True, body=body)

    def cancel_order_v2(self, order_id: str) -> dict:
        return self._request("DELETE", f"/portfolio/events/orders/{order_id}", auth=True)

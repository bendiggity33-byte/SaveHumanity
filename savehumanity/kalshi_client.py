"""Kalshi DEMO API client (REST + order placement, dry-run by default).

Verified against docs.kalshi.com on 2026-12-25:
  * Demo REST: https://external-api.demo.kalshi.co/trade-api/v2
               https://demo-api.kalshi.co/trade-api/v2
  * Demo WS:   wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2
  * Auth headers: KALSHI-ACCESS-KEY / -SIGNATURE / -TIMESTAMP (ms),
    signature over ``{ts}{METHOD}{path}`` (Ed25519 or RSA-PSS-SHA256).
  * Current order endpoint (V2 event markets):
      POST /portfolio/events/orders
      body: {ticker, client_order_id (required, idempotency),
             side: "bid"|"ask", count: "10", price: "0.6500" (dollars),
             time_in_force, self_trade_prevention_type}
    Legacy POST /portfolio/orders is deprecated (no earlier than 2026-05-06)
    per Kalshi docs, so this client uses V2 only. ``bid`` = buy YES at price;
    ``ask`` at price p = sell YES at p  ==  buy NO at (1-p).
  * Order POSTs are NEVER auto-retried. The caller must check the ledger for
    the client_order_id first; a 409 may mean the original order is in
    progress — wait and read it back instead of resubmitting.

Safety: demo hosts only (config.assert_demo_url), dry-run unless
KALSHI_DEMO_LIVE=1, read-only auth check is a separate explicit method.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse

from .config import KalshiConfig, assert_demo_url
from .signing import SigningUnavailable, auth_headers, load_private_key


class KalshiApiError(RuntimeError):
    def __init__(self, status: int, body: str, url: str = ""):
        super().__init__(f"Kalshi API HTTP {status} for {url}: {body[:500]}")
        self.status = status
        self.body = body


def _path_of(full_url: str) -> str:
    return urlparse(full_url).path


class KalshiDemoClient:
    def __init__(self, config: KalshiConfig | None = None, timeout_s: float = 20.0):
        self.config = config or KalshiConfig.from_env()
        assert_demo_url(self.config.rest_base)
        assert_demo_url(self.config.ws_url)
        self.timeout_s = timeout_s
        self._private_key = None

    # -- transport ---------------------------------------------------------
    def _request(self, method: str, path: str, params: dict | None = None,
                 json_body: dict | None = None, auth: bool = False) -> dict:
        url = self.config.rest_base.rstrip("/") + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        assert_demo_url(url)
        headers = {"Accept": "application/json"}
        if auth:
            if not self.config.has_credentials:
                raise SigningUnavailable(
                    "No KALSHI_KEY_ID / KALSHI_PRIVATE_KEY configured; "
                    "authenticated demo calls unavailable (continuing offline).")
            if self._private_key is None:
                self._private_key = load_private_key(self.config.private_key_pem)
            headers.update(auth_headers(self.config.key_id, self._private_key,
                                        method, _path_of(url)))
        data = json.dumps(json_body).encode("utf-8") if json_body is not None else None
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            raise KalshiApiError(e.code, body, url) from e

    # -- public (no auth needed) -------------------------------------------
    def get_markets(self, **params: Any) -> dict:
        return self._request("GET", "/markets", params=params or None)

    def get_market(self, ticker: str) -> dict:
        return self._request("GET", f"/markets/{urllib.parse.quote(ticker, safe='')}")

    def get_events(self, **params: Any) -> dict:
        return self._request("GET", "/events", params=params or None)

    def get_event(self, event_ticker: str) -> dict:
        return self._request("GET", f"/events/{urllib.parse.quote(event_ticker, safe='')}")

    def get_series(self, series_ticker: str) -> dict:
        return self._request("GET", f"/series/{urllib.parse.quote(series_ticker, safe='')}")

    # -- authenticated read-only -------------------------------------------
    def auth_check(self) -> dict:
        """Read-only authentication check — the FIRST call any run must make."""
        started = datetime.now(timezone.utc).isoformat()
        balance = self._request("GET", "/portfolio/balance", auth=True)
        try:
            positions = self._request("GET", "/portfolio/positions", auth=True)
        except KalshiApiError as e:  # balance proves auth; positions best-effort
            positions = {"error": str(e), "status": e.status}
        return {"checked_at": started, "balance": balance, "positions": positions,
                "authenticated": True}

    def get_balance(self) -> dict:
        return self._request("GET", "/portfolio/balance", auth=True)

    def get_positions(self) -> dict:
        return self._request("GET", "/portfolio/positions", auth=True)

    def get_orders(self, **params: Any) -> dict:
        return self._request("GET", "/portfolio/orders", params=params or None, auth=True)

    # -- orders (V2) ---------------------------------------------------------
    @staticmethod
    def build_order_body(ticker: str, client_order_id: str, intent: str,
                         price_dollars: float, count: int,
                         time_in_force: str = "good_till_canceled") -> dict:
        """Map economic intent to the V2 single-book shape.

        intent "buy_yes": bid at price.  intent "buy_no": sell YES at (1-price),
        i.e. side="ask", price=(1-original).  intent "sell_yes": ask at price.
        intent "sell_no": bid at (1-price).
        """
        p = round(float(price_dollars), 4)
        if intent == "buy_yes":
            side, px = "bid", p
        elif intent == "sell_yes":
            side, px = "ask", p
        elif intent == "buy_no":
            side, px = "ask", round(1 - p, 4)
        elif intent == "sell_no":
            side, px = "bid", round(1 - p, 4)
        else:
            raise ValueError(f"Unknown order intent: {intent!r}")
        return {
            "ticker": ticker,
            "client_order_id": client_order_id,
            "side": side,
            "count": str(int(count)),
            "price": f"{px:.4f}",
            "time_in_force": time_in_force,
            "self_trade_prevention_type": "taker_at_cross",
        }

    def place_order(self, body: dict, dry_run: bool | None = None) -> dict:
        """Submit a V2 order. Default: DRY RUN (builds + returns, never sends).

        Sending requires KALSHI_DEMO_LIVE=1 AND credentials; even then there
        is exactly ONE attempt — no retries (see module docstring).
        """
        if dry_run is None:
            dry_run = not self.config.live_demo
        if dry_run:
            return {"dry_run": True, "would_send": body,
                    "note": "KALSHI_DEMO_LIVE!=1 or dry_run requested; nothing sent.",
                    "ts": datetime.now(timezone.utc).isoformat(),
                    "ts_s": int(time.time())}
        if not self.config.has_credentials:
            raise SigningUnavailable("Refusing to send order without demo credentials.")
        # Single attempt. HTTP errors surface to the caller to be logged.
        return self._request("POST", "/portfolio/events/orders",
                             json_body=body, auth=True)

    def cancel_order(self, order_id: str) -> dict:
        """DELETE /portfolio/events/orders/{order_id} (V2). Demo-only."""
        if not self.config.live_demo:
            return {"dry_run": True, "would_cancel": order_id}
        return self._request(
            "DELETE", f"/portfolio/events/orders/{urllib.parse.quote(order_id, safe='')}",
            auth=True)

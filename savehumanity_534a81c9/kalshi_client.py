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
from decimal import Decimal, InvalidOperation
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse

from .config import (DEMO_READ_BASE, KalshiConfig, assert_demo_read_base,
                     assert_demo_trade_base, assert_demo_url)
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
        # Keep the configured mutation destination and the dedicated read
        # destination independent.  Role checks reject a read-only host for
        # writes (and a trading-only host for reads) before transport.
        self.trade_base = assert_demo_trade_base(self.config.rest_base)
        self.read_base = assert_demo_read_base(
            getattr(self.config, "read_rest_base", None) or DEMO_READ_BASE)
        assert_demo_url(self.config.ws_url)
        self.timeout_s = timeout_s
        self._private_key = None

    # -- transport ---------------------------------------------------------
    def _request(self, method: str, path: str, params: dict | None = None,
                 json_body: dict | None = None, auth: bool = False) -> dict:
        is_get = method.upper() == "GET"
        base = self.read_base if is_get else self.trade_base
        moved_fallback = False
        while True:
            url = base + path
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
                # _path_of(url) is the full /trade-api/v2 path and excludes
                # the query string, exactly as required by Kalshi.
                headers.update(auth_headers(self.config.key_id, self._private_key,
                                            method, _path_of(url)))
            data = json.dumps(json_body).encode("utf-8") if json_body is not None else None
            req = urllib.request.Request(url, data=data, headers=headers, method=method.upper())
            try:
                with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                body = e.read().decode("utf-8", "replace")
                # Migration fallback is deliberately GET-only.  It never
                # resubmits an order or any other mutation after an error.
                if (is_get and e.code == 410 and not moved_fallback
                        and base != DEMO_READ_BASE and "read_endpoint_moved" in body.lower()):
                    moved_fallback = True
                    base = DEMO_READ_BASE
                    continue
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

    def get_order(self, order_id: str, ticker: str | None = None) -> dict:
        """Read one order's current state (GET only; never resubmits it).

        The documented single-order endpoint takes the order ID in the path;
        ``ticker`` remains in the signature for caller context but is not sent
        as an undocumented query parameter.
        """
        return self._request("GET", f"/portfolio/orders/{urllib.parse.quote(str(order_id), safe='')}",
                             auth=True)

    def get_fills(self, order_id: str | None = None, limit: int = 100) -> dict:
        """Read fill records for reconciliation, with no order mutation."""
        params: dict[str, Any] = {"limit": max(1, min(int(limit), 1000))}
        if order_id:
            params["order_id"] = order_id
        return self._request("GET", "/portfolio/fills", params=params, auth=True)

    # -- orders (V2) ---------------------------------------------------------
    @staticmethod
    def snap_price(price_dollars: float, price_ranges: list[dict] | None = None) -> float:
        """Snap a price to the market's tradable grid (Kalshi price_ranges).

        Verified live 2026-12-25: game/prop markets rejected half-cent
        prices (HTTP 400 invalid_price) while whole-cent prices filled.
        Ranges look like [{start, end, step}...] in dollar strings; we pick
        the containing range (nearest range if outside all), round half-up
        to its step, and clamp inside [start, end] ∩ [0.0001, 0.9999].
        Without ranges we default to the centi grid (0.01) in [0.01, 0.99].
        """
        import math as _math
        if not price_ranges:
            snapped = _math.floor(price_dollars / 0.01 + 0.5) * 0.01
            return round(min(max(snapped, 0.01), 0.99), 4)
        best = None
        for r in price_ranges:
            try:
                lo, hi, step = float(r["start"]), float(r["end"]), float(r["step"])
            except Exception:
                continue
            if lo - 1e-9 <= price_dollars <= hi + 1e-9:
                best = (lo, hi, step)
                break
            if best is None:
                best = (lo, hi, step)
        if best is None:
            return round(min(max(price_dollars, 0.0001), 0.9999), 4)
        lo, hi, step = best
        # Grid offsets are relative to the range start, not zero.  Otherwise a
        # valid price such as 0.04 on start=0.01/step=0.03 can snap to an
        # off-grid 0.03, and the subsequent validation cannot be trusted.
        snapped = (lo + _math.floor((price_dollars - lo) / step + 0.5) * step
                   if step > 0 else price_dollars)
        if snapped < lo:
            snapped = lo
        if snapped > hi:
            snapped = lo + _math.floor((hi - lo) / step) * step if step > 0 else hi
        return round(min(max(snapped, 0.0001), hi, 0.9999), 4)

    @staticmethod
    def validate_price(price_dollars: float, price_ranges: list[dict] | None = None) -> dict:
        """Validate a price against the market's actual tradable grid.

        Unlike :meth:`snap_price`, this method never changes an invalid quote
        into a different order.  It returns ``valid=False`` with the proposed
        snapped value only as audit information.  With no market ranges the
        conservative default is the whole-cent grid in [0.01, 0.99].
        """
        try:
            price = Decimal(str(price_dollars))
        except (InvalidOperation, ValueError, TypeError):
            return {"valid": False, "reason": "price is not numeric",
                    "requested_price": str(price_dollars)}
        if not price.is_finite() or price <= 0 or price >= 1:
            return {"valid": False, "reason": "price must be finite and between 0 and 1",
                    "requested_price": str(price_dollars)}
        if price != price.quantize(Decimal("0.0001")):
            return {"valid": False, "reason": "price has more than four decimal places; order body would round it",
                    "requested_price": str(price_dollars)}
        ranges = []
        for item in price_ranges or []:
            try:
                lo = Decimal(str(item["start"]))
                hi = Decimal(str(item["end"]))
                step = Decimal(str(item["step"]))
            except (InvalidOperation, KeyError, TypeError, ValueError):
                continue
            if all(v.is_finite() for v in (lo, hi, step)) and step > 0 and lo <= hi:
                ranges.append((lo, hi, step))
        if not ranges:
            ranges = [(Decimal("0.01"), Decimal("0.99"), Decimal("0.01"))]
        containing = [(lo, hi, step) for lo, hi, step in ranges if lo <= price <= hi]
        if not containing:
            return {"valid": False, "requested_price": float(price),
                    "snapped_price": KalshiDemoClient.snap_price(float(price), price_ranges),
                    "reason": "price is outside every market price range"}
        for lo, hi, step in containing:
            offset = (price - lo) / step
            if abs(offset - offset.to_integral_value()) <= Decimal("0.000001"):
                return {"valid": True, "requested_price": float(price),
                        "grid_price": float(price), "range": {"start": str(lo), "end": str(hi),
                                                               "step": str(step)},
                        "reason": "price is on the market grid"}
        return {"valid": False, "requested_price": float(price),
                "snapped_price": KalshiDemoClient.snap_price(float(price), price_ranges),
                "reason": "price is not an allowed increment on the market grid"}

    @staticmethod
    def validate_order_body(body: dict, price_ranges: list[dict] | None = None) -> dict:
        """Validate the final YES-book price in an order body.

        This is especially important for ``buy_no``/``sell_no``: the economic
        NO price and the YES-book ask/bid price are complementary and can have
        different grid requirements.
        """
        try:
            raw = body.get("price")
        except AttributeError:
            return {"valid": False, "reason": "order body is not a mapping"}
        result = KalshiDemoClient.validate_price(raw, price_ranges)
        result["body_price"] = raw
        return result

    @staticmethod
    def build_order_body(ticker: str, client_order_id: str, intent: str,
                         price_dollars: float, count: int,
                         time_in_force: str = "good_till_canceled",
                         price_ranges: list[dict] | None = None) -> dict:
        """Map economic intent to the V2 single-book shape.

        intent "buy_yes": bid at price.  intent "buy_no": sell YES at (1-price),
        i.e. side="ask", price=(1-original).  intent "sell_yes": ask at price.
        intent "sell_no": bid at (1-price).
        """
        p = KalshiDemoClient.snap_price(round(float(price_dollars), 4), price_ranges)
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

    def place_order(self, body: dict, dry_run: bool | None = None,
                    price_ranges: list[dict] | None = None) -> dict:
        """Validate and submit a V2 order. Default: DRY RUN; nothing is sent.

        The final YES-book body is validated here as well as in the pipeline,
        so a direct caller cannot bypass the market grid.  Invalid bodies raise
        before transport and are never retried.  Sending requires
        KALSHI_DEMO_LIVE=1 AND credentials; there is exactly ONE attempt.
        """
        grid = self.validate_order_body(body, price_ranges)
        if not grid.get("valid"):
            raise ValueError("Refusing invalid order price: " + str(grid.get("reason")))
        if dry_run is None:
            dry_run = not self.config.live_demo
        if dry_run:
            return {"dry_run": True, "would_send": body,
                    "price_grid_validation": grid,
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

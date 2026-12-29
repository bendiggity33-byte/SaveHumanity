"""Kalshi DEMO REST client (stdlib urllib + dual Ed25519/RSA-PSS signing).

Hard guarantees:
- Demo hosts only (config.assert_demo_url); production hosts raise.
- place_order() requires an idempotency key; the caller-supplied ledger
  (store.py) is checked by the engine before any POST, and a stable
  client_order_id derived from that key is sent, so retries never duplicate.
- Read-only operations (balance/status/markets) need credentials only for
  signed endpoints; public market reads work unsigned where Kalshi allows.
Failure mode: raises KalshiError with status/body; callers log and continue
with other work (never crash the pipeline on one failed call).
"""
from __future__ import annotations

import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request

from .config import Settings, assert_demo_url
from .signing import Signer, kalshi_message


class KalshiError(RuntimeError):
    def __init__(self, message, status=None, body=""):
        super().__init__(message)
        self.status = status
        self.body = body


class KalshiDemoClient:
    def __init__(self, settings: Settings, timeout: float = 20.0):
        self.settings = settings
        self.base = assert_demo_url(settings.http_base)  # write/configured host
        self.read_base = assert_demo_url(getattr(
            settings, "read_http_base", "https://external-api-read.demo.kalshi.co"))
        self.timeout = timeout
        self._signer = None
        self._last_call = 0.0

    # -- auth -------------------------------------------------------------
    @property
    def signer(self) -> Signer:
        if self._signer is None:
            if not self.settings.has_credentials:
                raise KalshiError("KALSHI_KEY_ID / KALSHI_PRIVATE_KEY not set (env or Actions secrets)")
            self._signer = Signer(self.settings.kalshi_private_key)
        return self._signer

    def headers(self, method: str, path: str) -> dict:
        ts = str(int(time.time() * 1000))
        sig = self.signer.sign(kalshi_message(ts, method, path))
        return {
            "Content-Type": "application/json",
            "KALSHI-ACCESS-KEY": self.settings.kalshi_key_id,
            "KALSHI-ACCESS-SIGNATURE": sig,
            "KALSHI-ACCESS-TIMESTAMP": ts,
        }

    def _throttle(self):
        now = time.time()
        if now - self._last_call < 0.1:
            time.sleep(0.1 - (now - self._last_call))
        self._last_call = time.time()

    # -- transport --------------------------------------------------------
    def request(self, method: str, path: str, params=None, body=None, signed=True):
        method = method.upper()
        qs = ""
        if params:
            clean = {k: v for k, v in params.items() if v is not None}
            qs = "?" + urllib.parse.urlencode(clean)
        if method in {"GET", "HEAD"}:
            base = self.read_base
        elif method in {"POST", "PUT", "PATCH", "DELETE"}:
            # Never send a write to the dedicated read host, even if a caller
            # constructed Settings with an unusual read URL.
            if urllib.parse.urlparse(self.base).hostname == "external-api-read.demo.kalshi.co":
                raise KalshiError("refusing write request to Kalshi read host")
            base = self.base
        else:
            raise KalshiError(f"unsupported Kalshi HTTP method: {method}")
        url = base + path + qs
        data = json.dumps(body).encode() if body is not None else None
        headers = {"Accept": "application/json"}
        if signed:
            headers.update(self.headers(method, path))
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        self._throttle()
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return json.loads(resp.read().decode() or "{}")
        except urllib.error.HTTPError as e:
            body_text = e.read().decode(errors="replace")[:2000] if e.fp else ""
            raise KalshiError(f"{method} {path} -> HTTP {e.code}: {body_text}", status=e.code, body=body_text)
        except Exception as e:  # DNS/TLS/timeout in restricted sandboxes
            raise KalshiError(f"{method} {path} transport failure: {type(e).__name__}: {e}")

    # -- read-only --------------------------------------------------------
    def auth_check(self) -> dict:
        """Read-only authentication check (first run in Actions)."""
        status = self.request("GET", "/trade-api/v2/exchange/status")
        balance = self.request("GET", "/trade-api/v2/portfolio/balance")
        return {"exchange_status": status, "balance": balance,
                "key_type": self.signer.kind, "demo_base": self.read_base,
                "read_base": self.read_base, "write_base": self.base}

    def get_balance(self):
        return self.request("GET", "/trade-api/v2/portfolio/balance")

    def get_positions(self):
        return self.request("GET", "/trade-api/v2/portfolio/positions")

    def list_markets(self, series_ticker=None, status="open", limit=100, cursor=None):
        params = {"status": status, "limit": limit, "series_ticker": series_ticker, "cursor": cursor}
        return self.request("GET", "/trade-api/v2/markets", params=params, signed=False) \
            if not self.settings.has_credentials else \
            self.request("GET", "/trade-api/v2/markets", params=params)

    def get_market(self, ticker: str):
        return self.request("GET", f"/trade-api/v2/markets/{urllib.parse.quote(ticker)}", signed=False)

    def get_orderbook(self, ticker: str):
        return self.request("GET", f"/trade-api/v2/markets/{urllib.parse.quote(ticker)}/orderbook", signed=False)

    def get_market_trades(self, ticker: str, limit=100):
        return self.request("GET", "/trade-api/v2/markets/trades",
                            params={"ticker": ticker, "limit": limit}, signed=False)

    # -- demo execution ---------------------------------------------------
    @staticmethod
    def client_order_id(idempotency_key: str) -> str:
        return "sh-" + hashlib.sha256(idempotency_key.encode()).hexdigest()[:32]

    def place_order(self, *, ticker: str, side: str, action: str, count: float,
                    type_: str = "limit", yes_price_cents=None, no_price_cents=None,
                    idempotency_key: str) -> dict:
        """Place a DEMO order through the current CreateOrder V2 endpoint.

        The V2 API quotes every order on the YES scale.  A NO price is
        therefore converted to ``100 - no_price_cents`` before mapping the
        action/side to a bid or ask.  The deterministic idempotency key remains
        the duplicate-order boundary used by the engine ledger.
        """
        if side not in ("yes", "no") or action not in ("buy", "sell"):
            raise ValueError(f"bad side/action: {side}/{action}")
        if type_ != "limit":
            raise ValueError("only limit orders are supported")
        if side == "yes":
            if yes_price_cents is None:
                raise ValueError("yes_price_cents is required for YES orders")
            yes_cents = int(yes_price_cents)
        else:
            if no_price_cents is None:
                raise ValueError("no_price_cents is required for NO orders")
            yes_cents = 100 - int(no_price_cents)
        if not 1 <= yes_cents <= 99 or count <= 0:
            raise ValueError("invalid contract count or price")
        book_side = "bid" if ((action == "buy" and side == "yes")
                              or (action == "sell" and side == "no")) else "ask"
        body = {
            "ticker": ticker, "side": book_side,
            "count": f"{float(count):.2f}", "price": f"{yes_cents / 100:.4f}",
            "time_in_force": "good_till_canceled",
            "self_trade_prevention_type": "taker_at_cross",
            "client_order_id": self.client_order_id(idempotency_key),
        }
        return self.request("POST", "/trade-api/v2/portfolio/events/orders", body=body)

    def cancel_order(self, order_id: str):
        return self.request(
            "DELETE", f"/trade-api/v2/portfolio/events/orders/{urllib.parse.quote(order_id)}")

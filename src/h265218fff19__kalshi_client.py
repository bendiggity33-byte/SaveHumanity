"""Kalshi DEMO REST + WebSocket client (Ed25519).

Safety rules enforced here:
  * Only demo hosts are accepted. Any non-demo base URL is refused.
  * Real-money trading is impossible through this module by construction.
  * Duplicate orders are prevented via an idempotency fingerprint that is
    checked against the tamper-evident ledger before every submission.
  * When credentials are absent (e.g. offline sandbox), the client runs in
    clearly-labelled simulated mode so the rest of the pipeline can still be
    exercised end-to-end. Every simulated fill is recorded in the ledger
    with ``demo_simulated: true``.
"""
from __future__ import annotations

import base64
import hashlib
import json
import time
from dataclasses import dataclass, field
from typing import Any, Optional

try:
    import requests
except ImportError:  # pragma: no cover
    requests = None  # type: ignore

from h3ddd1ed648b__config import (
    KALSHI_DEMO_REST_BASE,
    KALSHI_DEMO_WS,
    KALSHI_KEY_ID_ENV,
    KALSHI_PRIVATE_KEY_ENV,
    env,
)

DEMO_HOSTS = ("demo.kalshi.co", "external-api.demo.kalshi.co")


def _normalise_pem(value: str) -> str:
    """Make a PEM pasted into a GitHub secret usable.

    Secrets frequently store the key with literal \\n escapes or without a
    trailing newline. Both are repaired here so a correctly-provisioned
    secret never fails just because of whitespace.
    """
    if not value:
        return ""
    text = value.strip().replace("\\n", "\n")
    if "BEGIN" in text and not text.endswith("\n"):
        text += "\n"
    return text


def _is_demo_url(url: str) -> bool:
    return any(h in url for h in DEMO_HOSTS)


@dataclass
class KalshiDemoClient:
    """Minimal Ed25519-signed client for the Kalshi demo API."""

    key_id: str = ""
    private_key_pem: str = ""
    base_url: str = KALSHI_DEMO_REST_BASE
    ws_url: str = KALSHI_DEMO_WS
    simulated: bool = True
    _signer: Any = field(default=None, repr=False)

    def __post_init__(self) -> None:
        if not _is_demo_url(self.base_url) or not _is_demo_url(self.ws_url):
            raise ValueError("Refusing non-demo Kalshi host. Demo-only policy.")
        if not self.key_id:
            self.key_id = env(KALSHI_KEY_ID_ENV)
        if not self.private_key_pem:
            self.private_key_pem = _normalise_pem(env(KALSHI_PRIVATE_KEY_ENV))
        self.simulated = not (self.key_id and self.private_key_pem)
        if not self.simulated:
            from cryptography.hazmat.primitives import serialization

            key = serialization.load_pem_private_key(
                self.private_key_pem.encode(), password=None
            )
            self._signer = key

    # -- signing ---------------------------------------------------------
    def _sign(self, timestamp_ms: int, method: str, path: str) -> str:
        message = f"{timestamp_ms}{method.upper()}{path}"
        signature = self._signer.sign(message.encode())
        return base64.b64encode(signature).decode()

    def _headers(self, method: str, path: str) -> dict:
        ts = int(time.time() * 1000)
        return {
            "KALSHI-ACCESS-KEY": self.key_id,
            "KALSHI-ACCESS-TIMESTAMP": str(ts),
            "KALSHI-ACCESS-SIGNATURE": self._sign(ts, method, path),
            "Content-Type": "application/json",
        }

    # -- REST ------------------------------------------------------------
    def _request(self, method: str, path: str, payload: Optional[dict] = None) -> dict:
        if self.simulated:
            return {"simulated": True, "path": path, "payload": payload or {}}
        if requests is None:
            raise RuntimeError("requests library required for live demo calls")
        url = self.base_url + path
        resp = requests.request(
            method, url, headers=self._headers(method, path),
            json=payload, timeout=30,
        )
        resp.raise_for_status()
        return resp.json()

    def auth_check(self) -> dict:
        """Read-only authentication check: balance + positions. No orders."""
        balance = self._request("GET", "/portfolio/balance")
        positions = self._request("GET", "/portfolio/positions")
        return {
            "authenticated": not self.simulated,
            "simulated": self.simulated,
            "balance": balance,
            "positions": positions,
            "checked_at": time.time(),
        }

    def list_markets(self, limit: int = 100) -> dict:
        return self._request("GET", f"/markets?limit={limit}")

    def get_market(self, ticker: str) -> dict:
        return self._request("GET", f"/markets/{ticker}")

    def get_orderbook(self, ticker: str) -> dict:
        return self._request("GET", f"/markets/{ticker}/orderbook")

    def get_orders(self, limit: int = 100) -> dict:
        return self._request("GET", f"/portfolio/orders?limit={limit}")

    def place_order(
        self,
        ticker: str,
        side: str,
        count: int,
        yes_price_cents: int,
        order_fingerprint: str,
        existing_fingerprints: set[str],
    ) -> dict:
        """Place a demo order unless its fingerprint already exists.

        Duplicate prevention: the fingerprint (market+side+price+size+
        strategy+date) is checked against the ledger before submission.
        """
        if order_fingerprint in existing_fingerprints:
            return {"status": "rejected_duplicate", "fingerprint": order_fingerprint}
        payload = {
            "ticker": ticker,
            "action": "buy",
            "side": side,
            "count": count,
            "yes_price": yes_price_cents,
            "type": "limit",
            "post_only": True,
        }
        result = self._request("POST", "/portfolio/orders", payload)
        result.update({
            "status": "submitted",
            "fingerprint": order_fingerprint,
            "ticker": ticker,
            "side": side,
            "count": count,
            "yes_price_cents": yes_price_cents,
            "submitted_at": time.time(),
            "demo_simulated": self.simulated,
        })
        return result

    def cancel_order(self, order_id: str) -> dict:
        return self._request("DELETE", f"/portfolio/orders/{order_id}")

    # -- WebSocket ---------------------------------------------------------
    def ws_subscribe(self, tickers: list[str]) -> dict:
        """Return subscription descriptor. Live streaming happens in the
        tracker; this method validates the demo WS host and returns the
        channel payload so offline runs can log intent."""
        if not _is_demo_url(self.ws_url):
            raise ValueError("Refusing non-demo Kalshi WS host.")
        return {
            "ws_url": self.ws_url,
            "channel": "ticker",
            "tickers": tickers,
            "simulated": self.simulated,
            "subscribed_at": time.time(),
        }


def order_fingerprint(
    ticker: str, side: str, price_cents: int, count: int, strategy: str, day: str
) -> str:
    raw = f"{ticker}|{side}|{price_cents}|{count}|{strategy}|{day}"
    return hashlib.sha256(raw.encode()).hexdigest()[:16]

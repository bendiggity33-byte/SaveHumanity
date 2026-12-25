"""Kalshi demo REST + WebSocket client with Ed25519 request signing.

Base URLs (demo environment only - never real money):
    REST:  https://external-api.demo.kalshi.co/trade-api/v2
    WS:    wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2

The signing scheme follows Kalshi's API documentation:
    * private key is an Ed25519 key, base64 (raw 32-byte seed / DER PKCS8)
    * each request carries: KALSHI-ACCESS-KEY, KALSHI-SIGNATURE, KALSHI-TIMESTAMP
    * signature = base64( ed25519_sign(
            timestamp + method + request_path_with_query, private_key ) )
    * RFC-3449 nonce header (KALSHI-NONCE) is accepted when supplied
"""

from __future__ import annotations

import base64
import hashlib
import json
import logging
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Iterable

LOG = logging.getLogger("kalshi.client")

DEFAULT_BASE_URL = "https://external-api.demo.kalshi.co/trade-api/v2"
DEFAULT_WS_URL = "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2"


# --------------------------------------------------------------------------
# Ed25519 key handling
# --------------------------------------------------------------------------
def _load_ed25519_key(private_key_b64: str):
    """Return a cryptography Ed25519 private key from a base64 payload.

    Accepts raw 32-byte seeds and PKCS8 DER blobs, both base64 encoded, which is
    what the Kalshi dashboard hands out.
    """
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import (
        Ed25519PrivateKey,
    )

    raw = base64.b64decode(private_key_b64)
    # PKCS8 DER
    if raw[:4] == b"0\x82" or raw[0] == 0x30:
        key = serialization.load_pem_private_key(
            _der_to_pem(raw), password=None
        )
        if not isinstance(key, Ed25519PrivateKey):
            raise ValueError("Kalshi private key must be Ed25519")
        return key
    if len(raw) == 32:
        return Ed25519PrivateKey.from_private_bytes(raw)
    raise ValueError(
        f"Unrecognized Ed25519 key payload ({len(raw)} bytes); expected a raw "
        "32-byte seed or a base64 PKCS8 DER key."
    )


def _der_to_pem(der: bytes) -> bytes:
    return b"-----BEGIN PRIVATE KEY-----\n" + _chunk(der) + b"-----END PRIVATE KEY-----\n"


def _chunk(blob: bytes, size: int = 64) -> bytes:
    return b"".join(
        blob[i : i + size] + b"\n" for i in range(0, len(blob), size)
    )


def sign_request(method: str, path_with_query: str, timestamp: str, key) -> str:
    """base64 Ed25519 signature over ``timestamp + method + path_with_query``."""
    message = f"{timestamp}{method}{path_with_query}".encode("utf-8")
    return base64.b64encode(key.sign(message)).decode("utf-8")


# --------------------------------------------------------------------------
# HTTP plumbing
# --------------------------------------------------------------------------
class KalshiAPIError(RuntimeError):
    def __init__(self, status: int, body: str, path: str):
        self.status = status
        self.body = body
        self.path = path
        super().__init__(f"Kalshi HTTP {status} on {path}: {body[:400]}")


@dataclass
class KalshiClient:
    """Thin, dependency-light REST client for the Kalshi demo API."""

    key_id: str = ""
    private_key_b64: str = ""
    base_url: str = DEFAULT_BASE_URL
    time_offset: float = field(default=0.0)
    opener: Any = None
    last_status: int = 0
    last_latency_ms: float = 0.0

    # -- construction ------------------------------------------------------
    @classmethod
    def from_env(cls, base_url: str | None = None) -> "KalshiClient":
        key_id = os.environ.get("KALSHI_KEY_ID", "")
        priv = os.environ.get("KALSHI_PRIVATE_KEY", "")
        if not key_id or not priv:
            LOG.warning(
                "KALSHI_KEY_ID / KALSHI_PRIVATE_KEY not set - client will run "
                "in UNSIGNED mode and can only hit unauthenticated endpoints."
            )
        return cls(
            key_id=key_id,
            private_key_b64=priv,
            base_url=base_url or os.environ.get(
                "KALSHI_BASE_URL", DEFAULT_BASE_URL
            ),
        )

    def _key(self):
        if not self.private_key_b64:
            return None
        return _load_ed25519_key(self.private_key_b64)

    # -- core request -----------------------------------------------------
    def request(
        self,
        method: str,
        path: str,
        params: dict | None = None,
        body: dict | None = None,
        timeout: float = 30.0,
    ) -> dict:
        url = self.base_url.rstrip("/") + path
        if params:
            clean = {k: v for k, v in params.items() if v is not None}
            if clean:
                url += "?" + urllib.parse.urlencode(clean)

        payload = None
        headers = {
            "Accept": "application/json",
            "User-Agent": "SaveHumanity-research/1.0 (demo account)",
        }
        if body is not None:
            payload = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"

        # signature covers only the path *with* query string, per Kalshi spec
        signed_path = urllib.parse.urlsplit(url).path
        if urllib.parse.urlsplit(url).query:
            signed_path += "?" + urllib.parse.urlsplit(url).query

        key = self._key()
        if key is not None:
            ts = str(int(time.time() + self.time_offset))
            headers["KALSHI-ACCESS-KEY"] = self.key_id
            headers["KALSHI-SIGNATURE"] = sign_request(
                method, signed_path, ts, key
            )
            headers["KALSHI-TIMESTAMP"] = ts

        t0 = time.perf_counter()
        req = urllib.request.Request(
            url, data=payload, headers=headers, method=method.upper()
        )
        try:
            with (self.opener or urllib.request.urlopen)(req, timeout=timeout) as r:
                raw = r.read().decode("utf-8") or "{}"
                self.last_status = r.status
        except urllib.error.HTTPError as exc:  # pragma: no cover - network path
            raw = exc.read().decode("utf-8", "replace")
            self.last_status = exc.code
            raise KalshiAPIError(exc.code, raw, signed_path) from exc
        except urllib.error.URLError as exc:
            self.last_status = 0
            raise KalshiAPIError(0, f"network error: {exc.reason}", signed_path) from exc
        finally:
            self.last_latency_ms = (time.perf_counter() - t0) * 1000.0

        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {"_raw": raw, "_status": self.last_status}

    # -- REST convenience -------------------------------------------------
    def get(self, path: str, params: dict | None = None) -> dict:
        return self.request("GET", path, params=params)

    def post(self, path: str, body: dict | None = None) -> dict:
        return self.request("POST", path, body=body or {})

    def delete(self, path: str, params: dict | None = None) -> dict:
        return self.request("DELETE", path, params=params)

    # -- read-only endpoints ----------------------------------------------
    def ping(self) -> dict:
        """Unauthenticated liveness probe against the demo API root."""
        return self.get("/")

    def auth_check(self) -> dict:
        """Read-only authentication check: whoami + demo balance snapshot."""
        out: dict[str, Any] = {"ok": False, "errors": []}
        try:
            who = self.get("/users/me")
            out["whoami"] = who
            out["ok"] = True
        except KalshiAPIError as exc:
            out["errors"].append(f"users/me: {exc}")
        try:
            bal = self.get("/portfolio/status", params={"currency": "USD"})
            out["portfolio"] = bal
        except KalshiAPIError as exc:
            out["errors"].append(f"portfolio/status: {exc}")
        return out

    # -- market data -------------------------------------------------------
    def events(self, status: str = "open", limit: int = 200, **kwargs) -> dict:
        params = {"status": status, "limit": limit, "with_nested_markets": "true"}
        params.update(kwargs)
        return self.get("/events", params=params)

    def event(self, event_ticker: str) -> dict:
        return self.get(f"/events/{event_ticker}", params={"with_nested_markets": "true"})

    def markets(self, event_ticker: str, **kwargs) -> dict:
        params = {"event_ticker": event_ticker, "limit": 200}
        params.update(kwargs)
        return self.get("/markets", params=params)

    def market(self, ticker: str) -> dict:
        return self.get(f"/markets/{ticker}")

    def market_orderbook(self, ticker: str, depth: int = 20) -> dict:
        return self.get(
            f"/markets/{ticker}/orderbook", params={"depth": depth}
        )

    def series(self, series_ticker: str, **kwargs) -> dict:
        return self.get(f"/series/{series_ticker}", params=kwargs)

    # -- trading (demo account only) ---------------------------------------
    def place_market_order(
        self,
        ticker: str,
        side: str,
        count: int,
        yes_price: int | None = None,
        no_price: int | None = None,
        type: str = "MARKET",
        **kwargs,
    ) -> dict:
        body = {
            "ticker": ticker,
            "side": side.upper(),
            "count": count,
            "type": type.upper(),
            "client_order_id": kwargs.pop(
                "client_order_id", f"sh-{int(time.time() * 1000)}"
            ),
        }
        if yes_price is not None:
            body["yes_price"] = int(yes_price)
        if no_price is not None:
            body["no_price"] = int(no_price)
        body.update(kwargs)
        return self.post("/portfolio/orders", body)

    def place_limit_order(
        self, ticker: str, side: str, count: int, price: int, **kwargs
    ) -> dict:
        return self.place_market_order(
            ticker, side, count, yes_price=price, type="LIMIT", **kwargs
        )

    def cancel_order(self, order_id: str) -> dict:
        return self.post(f"/portfolio/orders/cancel", {"order_id": order_id})

    def positions(self, **kwargs) -> dict:
        return self.get("/portfolio/positions", params=kwargs)

    def orders(self, status: str = "filled", **kwargs) -> dict:
        params = {"status": status, "limit": 200}
        params.update(kwargs)
        return self.get("/portfolio/orders", params=params)

    def payouts(self, **kwargs) -> dict:
        return self.get("/portfolio/payouts", params=kwargs)

    def ledger(self, **kwargs) -> dict:
        return self.get("/portfolio/ledger", params=kwargs)


def iter_events(client: KalshiClient, status: str = "open", page_limit: int = 200) -> Iterable[dict]:
    """Yield event dicts across the API's cursor pagination."""
    cursor: str | None = None
    while True:
        params: dict[str, Any] = {"status": status, "limit": page_limit,
                                  "with_nested_markets": "true"}
        if cursor:
            params["cursor"] = cursor
        data = client.events(status=status, **params)
        for ev in data.get("events", []):
            yield ev
        cursor = data.get("cursor")
        if not cursor:
            break


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

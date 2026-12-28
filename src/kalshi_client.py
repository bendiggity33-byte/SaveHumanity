"""Kalshi demo REST client with request signing (Ed25519 or RSA-PSS).

Base URLs (demo environment only - never real money):
    REST:  https://external-api.demo.kalshi.co/trade-api/v2
    WS:    wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2

Signing follows Kalshi's API-key documentation (docs.kalshi.com/getting_started/api_keys):
    * headers: KALSHI-ACCESS-KEY, KALSHI-ACCESS-SIGNATURE, KALSHI-ACCESS-TIMESTAMP (ms)
    * pre-sign text = timestamp_ms + METHOD + path, path WITHOUT the query string
    * Ed25519 keys sign the text directly; RSA keys use RSA-PSS with SHA-256
      (MGF1-SHA256, salt length = digest length)
    * the private key is a PEM block (PKCS#8 for Ed25519, PKCS#1 or PKCS#8 for RSA).
      The key may be passed as PEM text, or as base64 of the PEM text / DER.
"""

from __future__ import annotations

import base64
import hashlib
import json
import re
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
DEFAULT_READ_BASE_URL = "https://external-api-read.demo.kalshi.co/trade-api/v2"  # official: GET on demo
DEFAULT_WS_URL = "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2"


# --------------------------------------------------------------------------
# Key handling and signing
# --------------------------------------------------------------------------
def load_private_key(payload: str):
    """Return an Ed25519 or RSA private key from the secret payload.

    Accepts: PEM text (literal or with escaped ``\\n`` newlines), base64 of PEM text,
    base64 of PKCS#8/PKCS#1 DER, or a base64 raw 32-byte Ed25519 seed.
    """
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    text = (payload or "").strip()
    if not text:
        raise ValueError("empty private key payload")
    if "-----BEGIN" in text:
        pem = text.replace("\\n", "\n").encode("utf-8")
        return serialization.load_pem_private_key(pem, password=None)
    raw = base64.b64decode(text)
    if raw.lstrip().startswith(b"-----BEGIN"):
        return serialization.load_pem_private_key(raw, password=None)
    if len(raw) == 32:
        return Ed25519PrivateKey.from_private_bytes(raw)
    try:
        return serialization.load_der_private_key(raw, password=None)
    except ValueError as exc:
        raise ValueError(
            f"Unrecognized private key payload ({len(raw)} bytes): expected PEM, "
            "base64 PEM, base64 DER, or a 32-byte Ed25519 seed"
        ) from exc


def sign_request(method: str, path_no_query: str, timestamp_ms: str, key) -> str:
    """base64 signature over ``timestamp_ms + METHOD + path`` (path without query)."""
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import padding
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    message = f"{timestamp_ms}{method.upper()}{path_no_query}".encode("utf-8")
    if isinstance(key, Ed25519PrivateKey):
        signature = key.sign(message)
    else:
        signature = key.sign(
            message,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.DIGEST_LENGTH),
            hashes.SHA256(),
        )
    return base64.b64encode(signature).decode("utf-8")


# --------------------------------------------------------------------------
# HTTP plumbing
# --------------------------------------------------------------------------
class KalshiError(RuntimeError):
    """Client-side refusal (no request was sent)."""


_V2_BOOK_SIDE = {("buy", "yes"): "bid", ("sell", "no"): "bid",
                 ("buy", "no"): "ask", ("sell", "yes"): "ask"}
_CLIENT_ORDER_ID = re.compile(r"^[A-Za-z0-9_\-:+=/]{1,64}$")


def build_order_body(ticker: str, action: str, side: str, count: int,
                     yes_price_dollars, client_order_id: str,
                     time_in_force: str = "good_till_canceled") -> dict:
    """Pure, offline builder for CreateOrder V2 bodies (no network).

    Book side: buy YES / sell NO -> bid; buy NO / sell YES -> ask.
    Price is ALWAYS in YES terms, as a 4-decimal dollar string. Count is a string.
    Raises ValueError before anything is sent.
    """
    from decimal import Decimal, InvalidOperation
    if (action, side) not in _V2_BOOK_SIDE:
        raise ValueError(f"invalid action/side: {action}/{side}")
    if not isinstance(count, int) or isinstance(count, bool) or count <= 0:
        raise ValueError("count must be a positive whole number")
    try:
        price = Decimal(str(yes_price_dollars))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"invalid price: {yes_price_dollars!r}") from exc
    if not (Decimal("0") < price < Decimal("1")):
        raise ValueError("yes price must be strictly between 0 and 1 dollars")
    if not _CLIENT_ORDER_ID.match(client_order_id or ""):
        raise ValueError("client_order_id must be 1-64 chars from A-Z a-z 0-9 _ - : + = /")
    if time_in_force == "good_till_cancelled":
        time_in_force = "good_till_canceled"
    return {"ticker": ticker, "side": _V2_BOOK_SIDE[(action, side)],
            "count": f"{count}.00", "price": f"{price:.4f}",
            "time_in_force": time_in_force,
            "self_trade_prevention_type": "taker_at_cross",
            "client_order_id": client_order_id}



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
        return load_private_key(self.private_key_b64)

    # -- core request -----------------------------------------------------
    def request(
        self,
        method: str,
        path: str,
        params: dict | None = None,
        body: dict | None = None,
        timeout: float = 30.0,
    ) -> dict:
        base = self.base_url.rstrip("/")
        # Official servers list (docs.kalshi.com/openapi.yaml): GET goes to the read host; POST/PUT/DELETE to the trading host.
        if method.upper() == "GET" and base == DEFAULT_BASE_URL.rstrip("/"):
            base = DEFAULT_READ_BASE_URL.rstrip("/")
        url = base + path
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

        # Kalshi signs the path WITHOUT the query string (docs: API keys, "Using a API Key")
        parts = urllib.parse.urlsplit(url)
        signed_path = parts.path

        key = self._key()
        if key is not None:
            ts = str(int((time.time() + self.time_offset) * 1000))
            headers["KALSHI-ACCESS-KEY"] = self.key_id
            headers["KALSHI-ACCESS-SIGNATURE"] = sign_request(method, signed_path, ts, key)
            headers["KALSHI-ACCESS-TIMESTAMP"] = ts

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
        """Unauthenticated exchange status probe (GET /exchange/status, documented)."""
        return self.get("/exchange/status")

    def auth_check(self) -> dict:
        """Read-only authenticated check: GET /portfolio/balance (documented read endpoint)."""
        out: dict[str, Any] = {"ok": False, "errors": []}
        try:
            out["balance"] = self.get("/portfolio/balance")
            out["ok"] = True
        except KalshiAPIError as exc:
            out["errors"].append(f"portfolio/balance: {exc}")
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
    # Verified 2026-12-28 against docs.kalshi.com (quick_start_create_order.md,
    # order_direction.md, order_errors.md). Legacy POST /portfolio/orders is
    # not used: the canonical code on main records it as removed.
    def place_order(self, ticker: str, action: str, side: str, count: int,
                    yes_price_dollars, client_order_id: str,
                    time_in_force: str = "good_till_canceled") -> dict:
        """Create an order via POST /portfolio/events/orders (demo host only)."""
        return self.post("/portfolio/events/orders",
                         build_order_body(ticker, action, side, count,
                                          yes_price_dollars, client_order_id,
                                          time_in_force))

    def place_market_order(self, *args, **kwargs):
        """Removed. Kept only so old callers fail loudly instead of sending an unpriced order."""
        raise KalshiError("place_market_order is removed; use place_order with an explicit price")

    def place_limit_order(self, *args, **kwargs):
        """Removed. See place_market_order."""
        raise KalshiError("place_limit_order is removed; use place_order with an explicit price")

    def cancel_order(self, order_id: str) -> dict:
        """Cancel via DELETE /portfolio/events/orders/{order_id} (quick start, step 5)."""
        return self.delete(f"/portfolio/events/orders/{order_id}")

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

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
    KALSHI_DEMO_READ_BASE,
    KALSHI_DEMO_READ_REST_BASE,
    KALSHI_DEMO_REST_BASE,
    KALSHI_DEMO_WS,
    KALSHI_KEY_ID_ENV,
    KALSHI_PRIVATE_KEY_ENV,
    env,
)

DEMO_HOSTS = {
    "demo.kalshi.co", "external-api.demo.kalshi.co",
    "external-api-read.demo.kalshi.co", "demo-api.kalshi.co",
    "external-api-ws.demo.kalshi.co",
}
READ_HOSTS = {"external-api-read.demo.kalshi.co"}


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


def load_signer(key_material: str):
    """Load an Ed25519 private key from any of the formats people paste in.

    Accepts, in order:
      1. a PEM block (with or without a trailing newline, or with literal \\n),
      2. base64-encoded DER (PKCS8, PKCS1-style or raw),
      3. base64-encoded raw 32-byte Ed25519 seed (or 64-byte seed||pub).

    Raising here is the caller's signal to fall back to simulated mode.
    """
    import base64 as _b64

    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    text = (key_material or "").strip().strip('"').strip("'")
    if not text:
        raise ValueError("empty key material")
    text = text.replace("\\r\\n", "\n").replace("\\n", "\n").strip()

    if "BEGIN" in text:
        return serialization.load_pem_private_key(text.encode(), password=None)

    compact = "".join(text.split())
    der = None
    for decoder in (lambda v: _b64.b64decode(v, validate=True), lambda v: _b64.b64decode(v + "=" * (-len(v) % 4))):
        try:
            der = decoder(compact)
            break
        except Exception:
            continue
    if der is None:
        raise ValueError("key is neither PEM nor valid base64")
    try:
        return serialization.load_der_private_key(der, password=None)
    except Exception:
        if len(der) >= 32:
            return Ed25519PrivateKey.from_private_bytes(der[:32])
        raise ValueError(f"unrecognised key length: {len(der)} bytes")


def describe_key_material(key_material: str) -> dict:
    """Non-sensitive diagnostics about the key material (never the key itself)."""
    text = (key_material or "").strip()
    compact = "".join(text.split())
    return {
        "present": bool(text),
        "length": len(text),
        "contains_begin": "BEGIN" in text,
        "has_newlines": "\n" in text,
        "looks_base64": bool(compact) and all(c.isalnum() or c in "+/=" for c in compact),
        "compact_length": len(compact),
    }


def _is_demo_url(url: str) -> bool:
    from urllib.parse import urlsplit
    try:
        parsed = urlsplit(url)
        return (parsed.scheme in {"https", "wss"} and parsed.hostname in DEMO_HOSTS
                and parsed.username is None and parsed.password is None
                and not parsed.fragment and parsed.port in (None, 443))
    except (TypeError, ValueError):
        return False


@dataclass
class KalshiDemoClient:
    """Minimal Ed25519-signed client for the Kalshi demo API."""

    key_id: str = ""
    private_key_pem: str = ""
    base_url: str = KALSHI_DEMO_REST_BASE
    ws_url: str = KALSHI_DEMO_WS
    simulated: bool = True
    _signer: Any = field(default=None, repr=False)

    force_simulated: bool = False
    read_base_url: str = KALSHI_DEMO_READ_REST_BASE

    def __post_init__(self) -> None:
        if not _is_demo_url(self.base_url) or not _is_demo_url(self.ws_url) \
                or not _is_demo_url(self.read_base_url):
            raise ValueError("Refusing non-demo Kalshi host. Demo-only policy.")
        from urllib.parse import urlsplit
        trade_host = urlsplit(self.base_url).hostname
        read_host = urlsplit(self.read_base_url).hostname
        if trade_host not in {"external-api.demo.kalshi.co", "demo-api.kalshi.co"}:
            raise ValueError("Refusing the read-only host for mutations.")
        if read_host not in {"external-api-read.demo.kalshi.co", "demo-api.kalshi.co"}:
            raise ValueError("Refusing a trading-only host for REST reads.")
        if self.force_simulated:
            self.simulated = True
            return
        if not self.key_id:
            self.key_id = env(KALSHI_KEY_ID_ENV)
        if not self.private_key_pem:
            self.private_key_pem = _normalise_pem(env(KALSHI_PRIVATE_KEY_ENV))
        self.simulated = not (self.key_id and self.private_key_pem)
        if not self.simulated:
            self._signer = load_signer(self.private_key_pem)

    # -- signing ---------------------------------------------------------
    def _sign(self, timestamp_ms: int, method: str, path: str) -> str:
        message = f"{timestamp_ms}{method.upper()}{path}"
        signature = self._signer.sign(message.encode())
        return base64.b64encode(signature).decode()

    def _signing_path(self, path: str, base_url: str | None = None) -> str:
        """Sign the full API path, including /trade-api/v2 and excluding query."""
        from urllib.parse import urlsplit
        parts = urlsplit((base_url or self.base_url) + path.split("?", 1)[0])
        return parts.path

    def _headers(self, method: str, path: str, base_url: str | None = None) -> dict:
        ts = int(time.time() * 1000)
        return {
            "KALSHI-ACCESS-KEY": self.key_id,
            "KALSHI-ACCESS-TIMESTAMP": str(ts),
            "KALSHI-ACCESS-SIGNATURE": self._sign(ts, method, self._signing_path(path, base_url)),
            "Content-Type": "application/json",
        }

    # -- REST ------------------------------------------------------------
    @staticmethod
    def _request_base(base: str, is_get: bool) -> str:
        """Validate an exact demo URL and its read/write role."""
        from urllib.parse import urlsplit

        if not _is_demo_url(base):
            raise ValueError("refusing non-demo Kalshi host")
        host = urlsplit(base).hostname
        read_hosts = READ_HOSTS | {"demo-api.kalshi.co"}
        trade_hosts = {"external-api.demo.kalshi.co", "demo-api.kalshi.co"}
        if is_get:
            if host not in read_hosts:
                raise ValueError("refusing a trading-only host for REST reads")
        elif host not in trade_hosts:
            raise ValueError("refusing to send an order/write to the read-only Kalshi host")
        return base

    def _request(self, method: str, path: str, payload: Optional[dict] = None,
                 base_url: Optional[str] = None) -> dict:
        if self.simulated:
            return {"simulated": True, "path": path, "payload": payload or {}}
        is_get = method.upper() == "GET"
        if base_url is not None:
            requested = self._request_base(base_url, is_get=False) if not is_get else None
            if is_get:
                # A legacy trade anchor is translated to its read counterpart;
                # an explicit read/shared base remains exactly as requested.
                from urllib.parse import urlsplit
                host = urlsplit(base_url).hostname if _is_demo_url(base_url) else None
                if host in READ_HOSTS or host == "demo-api.kalshi.co":
                    requested = self._request_base(base_url, True)
                elif host == "external-api.demo.kalshi.co":
                    requested = self._request_base(self.read_base_url, True)
                else:
                    raise ValueError("refusing non-demo Kalshi host")
        else:
            requested = self.read_base_url if is_get else self.base_url
            requested = self._request_base(requested, is_get)
        if requests is None:
            raise RuntimeError("requests library required for live demo calls")
        base = requested
        moved_fallback = False
        last_exc: Exception | None = None
        # Preserve the client's established exponential-backoff policy.  The
        # 410 endpoint-migration fallback below remains GET-only; mutations
        # never switch to a read host.
        for attempt in range(4):
            url = base + path
            resp = requests.request(
                method, url, headers=self._headers(method, path, base),
                json=payload, timeout=30,
            )
            if (is_get and resp.status_code == 410 and not moved_fallback
                    and base != KALSHI_DEMO_READ_BASE
                    and "read_endpoint_moved" in (resp.text or "").lower()):
                moved_fallback = True
                base = self._request_base(KALSHI_DEMO_READ_BASE, True)
                continue
            if resp.status_code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(1.5 * (2 ** attempt))
                last_exc = requests.HTTPError(f"{resp.status_code} retried", response=resp)
                continue
            resp.raise_for_status()
            return resp.json()
        if last_exc:
            raise last_exc
        raise RuntimeError("request failed without response")

    def _request_safe(self, method: str, path: str, payload: Optional[dict] = None) -> dict:
        """_request that never raises; returns the error where it happened."""
        try:
            return {"ok": True, "data": self._request(method, path, payload)}
        except Exception as exc:  # HTTP status, DNS, TLS, timeout
            status = getattr(getattr(exc, "response", None), "status_code", None)
            body = None
            try:
                body = exc.response.text[:2000]  # type: ignore[union-attr]
            except Exception:
                body = None
            return {
                "ok": False,
                "error": f"{type(exc).__name__}: {exc}",
                "http_status": status,
                "response_body": body,
            }

    def auth_check(self) -> dict:
        """Read-only authentication check: balance + positions. No orders.

        Never raises: a failure is reported in the returned record so the
        pipeline can log the limitation and keep working.
        """
        if self.simulated:
            return {
                "authenticated": False,
                "simulated": True,
                "balance": {"simulated": True, "path": "/portfolio/balance", "payload": {}},
                "positions": {"simulated": True, "path": "/portfolio/positions", "payload": {}},
                "checked_at": time.time(),
            }
        balance = self._request_safe("GET", "/portfolio/balance")
        positions = self._request_safe("GET", "/portfolio/positions")
        authenticated = bool(balance.get("ok")) and bool(positions.get("ok"))
        return {
            "authenticated": authenticated,
            "simulated": False,
            "balance": balance,
            "positions": positions,
            "checked_at": time.time(),
        }

    def list_markets(self, limit: int = 100) -> dict:
        return self._request("GET", f"/markets?limit={limit}",
                             base_url=KALSHI_DEMO_READ_BASE)

    def get_market(self, ticker: str) -> dict:
        return self._request("GET", f"/markets/{ticker}",
                             base_url=KALSHI_DEMO_READ_BASE)

    def get_orderbook(self, ticker: str) -> dict:
        return self._request("GET", f"/markets/{ticker}/orderbook",
                             base_url=KALSHI_DEMO_READ_BASE)

    def get_orders(self, limit: int = 100) -> dict:
        return self._request("GET", f"/portfolio/orders?limit={limit}")

    def place_order(
        self,
        ticker: str,
        side: str,
        count: int,
        price_dollars: float,
        order_fingerprint: str,
        existing_fingerprints: set[str],
        *,
        time_in_force: str = "good_till_canceled",
        self_trade_prevention: str = "taker_at_cross",
    ) -> dict:
        """Place a DEMO order on the v2 create-order endpoint.

        Schema (discovered from the live demo API validation responses, see
        data/h7e0d2c9a441__source_probe.json):
            POST /portfolio/events/orders
            {ticker, side: "bid"|"ask", count: "<decimal string>",
             price: "<dollars string>", self_trade_prevention_type,
             time_in_force}

        `side` here is expressed the way a trader thinks about it
        ("yes"/"no"); "yes" maps to a bid for YES and "no" to an ask.
        Duplicate prevention: the fingerprint (market+side+price+size+
        strategy+date) is checked against the ledger before submission.
        """
        if order_fingerprint in existing_fingerprints:
            return {"status": "rejected_duplicate", "fingerprint": order_fingerprint, "ok": False}

        api_side = {"yes": "bid", "no": "ask", "bid": "bid", "ask": "ask"}.get(str(side).lower())
        if api_side is None:
            return {"status": "rejected_invalid_side", "side": side, "ok": False}
        if not 0.01 <= price_dollars <= 0.99:
            return {"status": "rejected_invalid_price", "price": price_dollars, "ok": False}

        payload = {
            "ticker": ticker,
            "side": api_side,
            "count": f"{int(count)}",
            "price": f"{price_dollars:.2f}",
            "time_in_force": time_in_force,
            "self_trade_prevention_type": self_trade_prevention,
            "client_order_id": order_fingerprint,
        }
        response = self._request_safe("POST", "/portfolio/events/orders", payload)
        if not response.get("ok"):
            return {
                "status": "rejected_api",
                "ok": False,
                "error": response.get("error"),
                "http_status": response.get("http_status"),
                "response_body": response.get("response_body"),
                "fingerprint": order_fingerprint,
                "ticker": ticker,
                "side": api_side,
                "count": int(count),
                "price_dollars": price_dollars,
                "demo_simulated": self.simulated,
                "submitted_at": time.time(),
            }
        data = response.get("data") or {}
        data.update({
            "status": "submitted",
            "ok": True,
            "fingerprint": order_fingerprint,
            "ticker": ticker,
            "side": api_side,
            "count": int(count),
            "price_dollars": price_dollars,
            "demo_simulated": self.simulated,
            "submitted_at": time.time(),
            "endpoint": "/portfolio/events/orders",
        })
        return data

    def cancel_order(self, order_id: str) -> dict:
        """Cancel via the v2 events/orders path, falling back to the v1 path."""
        for path in (f"/portfolio/events/orders/{order_id}", f"/portfolio/orders/{order_id}"):
            resp = self._request_safe("DELETE", path)
            if resp.get("ok"):
                return {"ok": True, "order_id": order_id, "path": path, "data": resp.get("data")}
        return {"ok": False, "order_id": order_id, "error": "cancel failed on v1 and v2 paths"}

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

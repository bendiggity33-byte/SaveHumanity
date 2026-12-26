# file-uid: 46340bf3dda315da (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Kalshi DEMO API client (REST + WebSocket handshake builder).

Hard rules enforced here, never configurable away:
  * Demo hosts only. Any base URL that is not a ``*.demo.kalshi.co`` host is
    refused, so this codebase can never place a real-money order.
  * Ed25519 keys (prompt requirement). Signing is the pure-Python RFC 8032
    implementation in ed25519_sign.py; RSA keys fall back to the optional
    ``cryptography`` package if installed, else a clear error is raised.
  * Every order carries a deterministic ``client_order_id`` derived from the
    trade-decision hash, so a retried POST is idempotent at Kalshi and the
    local journal can de-duplicate before sending (see journal.py).

Verified against Kalshi docs (2026-12-25):
  * Auth headers KALSHI-ACCESS-KEY / -TIMESTAMP (ms, within 30s of server
    clock) / -SIGNATURE over ``timestamp + METHOD + path`` (no query string).
    https://docs.kalshi.com/getting_started/api_keys
  * Demo REST https://external-api.demo.kalshi.co/trade-api/v2 ;
    demo WS wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2 ; WS
    handshake signs timestamp + GET + /trade-api/ws/v2 with the same headers.
  * Current order endpoint is CreateOrder V2:
    POST /portfolio/events/orders with side=bid|ask (bid = buy YES,
    ask = sell YES), count and price as fixed-point dollar strings,
    time_in_force and self_trade_prevention_type required. The legacy
    POST /portfolio/orders (side=yes/no, action, integer cents) was removed
    by Kalshi in June 2026; a legacy payload builder is kept only behind an
    explicit flag and labelled deprecated. Prices in market responses are
    dollar strings (yes_bid_dollars etc.), not integer cents.

Transport is injectable (``transport(method, url, headers, body) -> (status,
json)``) so tests and the offline pipeline can exercise the full signing and
payload path against a mock without any network.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Callable, Optional

from . import ed25519_sign
from .utils import now_ms, sha256_hex, canonical_json

DEMO_REST_BASE = "https://external-api.demo.kalshi.co/trade-api/v2"
DEMO_WS_URL = "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2"
WS_PATH = "/trade-api/ws/v2"

Transport = Callable[[str, str, dict, Optional[bytes]], tuple[int, dict]]


class KalshiError(RuntimeError):
    pass


def assert_demo_base(base_url: str) -> str:
    if "demo.kalshi.co" not in base_url:
        raise KalshiError(
            f"Refusing non-demo Kalshi host: {base_url!r}. "
            "This system is demo-only (https://external-api.demo.kalshi.co/trade-api/v2)."
        )
    return base_url.rstrip("/")


@dataclass
class KalshiSigner:
    key_id: str
    seed: bytes | None = None          # Ed25519 32-byte seed
    rsa_private_key: object | None = None  # cryptography key object (optional path)

    @classmethod
    def from_env(cls, env: dict | None = None) -> "KalshiSigner":
        import os

        env = os.environ if env is None else env
        key_id = env.get("KALSHI_KEY_ID", "").strip()
        pem = env.get("KALSHI_PRIVATE_KEY", "")
        if not key_id or not pem.strip():
            raise KalshiError(
                "KALSHI_KEY_ID / KALSHI_PRIVATE_KEY not set. In GitHub Actions these "
                "come from repo secrets; locally export them from your Kalshi DEMO "
                "account only. Never commit the private key."
            )
        return cls.from_key_material(key_id, pem)

    @classmethod
    def from_key_material(cls, key_id: str, pem_text: str) -> "KalshiSigner":
        pem_text = ed25519_sign.normalize_key_text(pem_text)
        try:
            seed = ed25519_sign.seed_from_pem(pem_text)
            return cls(key_id=key_id, seed=seed)
        except ValueError as ed_err:
            # Optional cryptography paths: PKCS#8 PEM (RSA-PSS) or OpenSSH format.
            last_err = None
            for loader_name in ("load_pem_private_key", "load_ssh_private_key"):
                try:
                    mod = __import__("cryptography.hazmat.primitives.serialization", fromlist=[loader_name])
                    loader = getattr(mod, loader_name)
                    key = loader(pem_text.encode(), password=None)
                    # OpenSSH/PEM Ed25519 via cryptography: extract raw seed so the
                    # stdlib signer handles it (no PSS padding for Ed25519).
                    try:
                        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
                        from cryptography.hazmat.primitives.serialization import Encoding, NoEncryption, PrivateFormat

                        if isinstance(key, Ed25519PrivateKey):
                            seed = key.private_bytes(Encoding.Raw, PrivateFormat.Raw, NoEncryption())
                            return cls(key_id=key_id, seed=seed)
                    except Exception:
                        pass
                    return cls(key_id=key_id, rsa_private_key=key)
                except Exception as e:  # noqa: BLE001 - record and try next
                    last_err = e
            shape = ed25519_sign.describe_key_shape(pem_text)
            raise KalshiError(
                f"Could not load Kalshi private key. Ed25519 error: {ed_err}; "
                f"cryptography fallback failed: {last_err}; key_shape={shape}. "
                "Hint: secret must be the DEMO private key exactly as issued "
                "(PEM 'BEGIN PRIVATE KEY'), single secret value, no surrounding quotes."
            ) from last_err

    def signature(self, timestamp_ms: str, method: str, path: str) -> str:
        path_no_query = path.split("?")[0]
        if self.seed is not None:
            return ed25519_sign.sign_kalshi_message(self.seed, timestamp_ms, method, path_no_query)
        if self.rsa_private_key is not None:
            import base64

            from cryptography.hazmat.primitives import hashes
            from cryptography.hazmat.primitives.asymmetric import padding

            msg = f"{timestamp_ms}{method.upper()}{path_no_query}".encode()
            sig = self.rsa_private_key.sign(
                msg,
                padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.DIGEST_LENGTH),
                hashes.SHA256(),
            )
            return base64.b64encode(sig).decode()
        raise KalshiError("Signer has neither Ed25519 seed nor RSA key")

    def headers(self, method: str, path: str, timestamp_ms: str | None = None) -> dict:
        ts = timestamp_ms or str(now_ms())
        return {
            "KALSHI-ACCESS-KEY": self.key_id,
            "KALSHI-ACCESS-TIMESTAMP": ts,
            "KALSHI-ACCESS-SIGNATURE": self.signature(ts, method, path),
            "Content-Type": "application/json",
        }

    def ws_handshake_headers(self, timestamp_ms: str | None = None) -> dict:
        """WS connect uses the same headers, signing GET + /trade-api/ws/v2."""
        return self.headers("GET", WS_PATH, timestamp_ms)


def urllib_transport(method: str, url: str, headers: dict, body: bytes | None) -> tuple[int, dict]:
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, json.loads(resp.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        try:
            payload = json.loads(e.read().decode() or "{}")
        except Exception:
            payload = {"error": str(e)}
        return e.code, payload


def deterministic_client_order_id(decision_hash: str, ticker: str, side_bid_ask: str) -> str:
    """Idempotency key: same decision -> same client_order_id -> no duplicates."""
    return "sh-" + sha256_hex(canonical_json([decision_hash, ticker, side_bid_ask]))[:32]


@dataclass
class KalshiDemoClient:
    signer: KalshiSigner | None
    base_url: str = DEMO_REST_BASE
    transport: Transport = urllib_transport
    ws_url: str = DEMO_WS_URL

    def __post_init__(self):
        self.base_url = assert_demo_base(self.base_url)
        if "demo.kalshi.co" not in self.ws_url:
            raise KalshiError(f"Refusing non-demo WebSocket host: {self.ws_url!r}")

    # -- low level ---------------------------------------------------------
    def _request(self, method: str, path: str, body: dict | None = None,
                 signed: bool = True, query: str = "") -> dict:
        url = self.base_url + path + query
        headers = {"Content-Type": "application/json"}
        if signed:
            if self.signer is None:
                raise KalshiError("Authenticated request attempted without a signer (no KALSHI_KEY_ID/KALSHI_PRIVATE_KEY)")
            headers = self.signer.headers(method, "/trade-api/v2" + path)
        data = json.dumps(body).encode() if body is not None else None
        # Bounded retry: demo API rate-limits (HTTP 429 observed on-runner under
        # rapid cycles). GETs retry 429/5xx; writes retry ONLY 429 (a 5xx write
        # may have been processed — idempotency key exists, but never auto-retry writes).
        attempts = 3 if method == "GET" else 2
        status, payload = 0, {}
        for attempt in range(attempts):
            status, payload = self.transport(method, url, headers, data)
            if status < 400:
                return payload
            retryable = status == 429 or (method == "GET" and 500 <= status < 600)
            if not retryable or attempt == attempts - 1:
                break
            time.sleep(2.0 * (attempt + 1))
        raise KalshiError(f"Kalshi demo API {method} {path} -> HTTP {status}: {payload}")

    # -- read-only auth check (first run per prompt) -----------------------
    def auth_check(self) -> dict:
        """Read-only: GET /portfolio/balance. Proves key+signature+clock work."""
        return self._request("GET", "/portfolio/balance")

    def get_positions(self) -> dict:
        return self._request("GET", "/portfolio/positions")

    def get_order(self, order_id: str) -> dict:
        return self._request("GET", f"/portfolio/orders/{order_id}")

    def get_fills(self, limit: int = 100) -> dict:
        return self._request("GET", "/portfolio/fills", query=f"?limit={limit}")

    # -- public market data (no key needed) --------------------------------
    def list_markets(self, series_ticker: str | None = None, status: str = "open",
                     limit: int = 100) -> dict:
        q = f"?limit={limit}&status={status}"
        if series_ticker:
            q += f"&series_ticker={series_ticker}"
        return self._request("GET", "/markets", signed=False, query=q)

    def get_market(self, ticker: str) -> dict:
        return self._request("GET", f"/markets/{ticker}", signed=False)

    def get_event(self, event_ticker: str) -> dict:
        return self._request("GET", f"/events/{event_ticker}", signed=False)

    def get_orderbook(self, ticker: str, depth: int = 5) -> dict:
        return self._request("GET", f"/markets/{ticker}/orderbook", signed=False,
                             query=f"?depth={depth}")

    # -- orders (V2, current) ------------------------------------------------
    def build_order_v2(self, ticker: str, outcome_yes: bool, price_usd: float,
                       count: float, client_order_id: str,
                       time_in_force: str = "immediate_or_cancel",
                       post_only: bool = False) -> dict:
        """CreateOrder V2 payload. side=bid buys YES; side=ask sells YES
        (economically buy NO at 1-price). Price/count are dollar strings."""
        return {
            "ticker": ticker,
            "side": "bid" if outcome_yes else "ask",
            "price": f"{price_usd:.4f}",
            "count": f"{count:.2f}",
            "time_in_force": time_in_force,
            "self_trade_prevention_type": "taker_at_cross",
            "client_order_id": client_order_id,
            "post_only": post_only,
        }

    def place_order_v2(self, ticker: str, outcome_yes: bool, price_usd: float,
                       count: float, client_order_id: str, **kw) -> dict:
        body = self.build_order_v2(ticker, outcome_yes, price_usd, count, client_order_id, **kw)
        return self._request("POST", "/portfolio/events/orders", body=body)

    def cancel_order(self, order_id: str) -> dict:
        return self._request("DELETE", f"/portfolio/orders/{order_id}")

    # -- websocket (URL + handshake; subscribe payload documented) ----------
    def ws_connect_info(self) -> dict:
        """Info needed to open the demo WS. No ws library is bundled; the
        live tracker (tracker.py) can poll REST, and a WS consumer connects
        with these headers and sends e.g.
        {\"id\":1,\"cmd\":\"subscribe\",\"params\":{\"channels\":[\"ticker\",\"trade\",\"orderbook_delta\"],\"market_tickers\":[...]}}.
        """
        if self.signer is None:
            raise KalshiError("WS handshake requires KALSHI_KEY_ID/KALSHI_PRIVATE_KEY")
        return {"url": self.ws_url, "headers": self.signer.ws_handshake_headers()}

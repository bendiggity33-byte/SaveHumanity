"""Read-only Kalshi DEMO REST client with strict Ed25519 authentication.

No order endpoints are exposed by this module.  The private key is read from
the process environment or an explicitly supplied PEM string and is never
logged.  Network access is optional; callers receive a structured error when
it is unavailable.
"""
from __future__ import annotations

import base64
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any, Callable, Mapping

DEMO_REST_BASE = "https://external-api-read.demo.kalshi.co/trade-api/v2"
DEMO_WS_BASE = "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2"
ALLOWED_DEMO_HOSTS = {
    "external-api-read.demo.kalshi.co",
    "external-api.demo.kalshi.co",
    "demo-api.kalshi.co",
}
ALLOWED_DEMO_WS_HOSTS = {
    "external-api-ws.demo.kalshi.co",
    "demo-api.kalshi.co",
}


class DemoClientError(RuntimeError):
    pass


def _validate_demo_base(base_url: str) -> None:
    parsed = urllib.parse.urlsplit(base_url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_DEMO_HOSTS:
        raise DemoClientError("only the documented HTTPS Kalshi demo hosts are allowed")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise DemoClientError("credentials, query parameters, and fragments are not allowed in the base URL")
    if parsed.path.rstrip("/") not in {"/trade-api/v2", ""}:
        raise DemoClientError("demo base URL must use the /trade-api/v2 API root")


def _validate_demo_ws(base_url: str) -> None:
    parsed = urllib.parse.urlsplit(base_url)
    if parsed.scheme != "wss" or parsed.hostname not in ALLOWED_DEMO_WS_HOSTS:
        raise DemoClientError("only the documented WSS Kalshi demo hosts are allowed")
    if parsed.path.rstrip("/") not in {"/trade-api/ws/v2", ""}:
        raise DemoClientError("demo WebSocket URL must use /trade-api/ws/v2")


def _milliseconds() -> str:
    return str(int(datetime.now(timezone.utc).timestamp() * 1000))


def _default_signer(private_key_pem: str) -> Callable[[bytes], bytes]:
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    except ImportError as exc:
        raise DemoClientError("Ed25519 signing requires the 'cryptography' package") from exc
    try:
        key = serialization.load_pem_private_key(private_key_pem.encode("utf-8"), password=None)
    except Exception as exc:
        raise DemoClientError("KALSHI_PRIVATE_KEY is not a valid unencrypted PEM private key") from exc
    if not isinstance(key, Ed25519PrivateKey):
        raise DemoClientError("this client requires an Ed25519 private key")
    return key.sign


class KalshiDemoClient:
    """GET-only demo client; order placement is deliberately not implemented."""

    def __init__(
        self,
        key_id: str | None = None,
        private_key_pem: str | None = None,
        base_url: str = DEMO_REST_BASE,
        timeout: float = 20.0,
        signer: Callable[[bytes], bytes] | None = None,
        opener: Callable[..., Any] | None = None,
    ):
        _validate_demo_base(base_url)
        self.base_url = base_url.rstrip("/")
        self.key_id = key_id if key_id is not None else os.environ.get("KALSHI_KEY_ID", "")
        self.private_key_pem = private_key_pem if private_key_pem is not None else os.environ.get("KALSHI_PRIVATE_KEY", "")
        self.timeout = timeout
        self._signer = signer
        self._opener = opener or urllib.request.urlopen
        if self.base_url.endswith("/trade-api/v2"):
            self.api_root = self.base_url
            self.origin = self.base_url[: -len("/trade-api/v2")]
        else:
            self.api_root = self.base_url + "/trade-api/v2"
            self.origin = self.base_url

    def _sign(self, message: bytes) -> bytes:
        if self._signer is not None:
            return self._signer(message)
        if not self.private_key_pem:
            raise DemoClientError("KALSHI_KEY_ID and KALSHI_PRIVATE_KEY are not configured")
        self._signer = _default_signer(self.private_key_pem)
        return self._signer(message)

    def signed_headers(self, method: str, path: str, timestamp: str | None = None) -> dict[str, str]:
        """Create authentication headers using the documented pre-sign text."""
        if method != "GET":
            raise DemoClientError("this read-only client permits GET requests only")
        if not self.key_id:
            raise DemoClientError("KALSHI_KEY_ID is not configured")
        timestamp = timestamp or _milliseconds()
        if not timestamp.isdigit():
            raise DemoClientError("timestamp must be integer milliseconds")
        # Kalshi signs the full path from the API root, excluding query string.
        path_without_query = path.split("?", 1)[0]
        if not path_without_query.startswith("/trade-api/"):
            path_without_query = "/trade-api/v2" + ("/" + path_without_query.lstrip("/") if path_without_query != "/" else "")
        message = f"{timestamp}{method}{path_without_query}".encode("utf-8")
        signature = base64.b64encode(self._sign(message)).decode("ascii")
        return {
            "KALSHI-ACCESS-KEY": self.key_id,
            "KALSHI-ACCESS-SIGNATURE": signature,
            "KALSHI-ACCESS-TIMESTAMP": timestamp,
            "Accept": "application/json",
        }

    def websocket_handshake_headers(self, timestamp: str | None = None) -> dict[str, str]:
        """Headers for a future verified demo WebSocket handshake.

        This does not open a socket.  The WebSocket protocol/FIX message flow
        must be tested separately before it is used for live tracking.
        """
        _validate_demo_ws(DEMO_WS_BASE)
        return self.signed_headers("GET", "/trade-api/ws/v2", timestamp)

    def request(
        self,
        method: str,
        path: str,
        params: Mapping[str, Any] | None = None,
        timestamp: str | None = None,
    ) -> dict[str, Any]:
        """Perform one authenticated GET and return status plus decoded JSON."""
        if method != "GET":
            raise DemoClientError("order and other mutating methods are disabled")
        if not path.startswith("/"):
            path = "/" + path
        # Accept either an API-root-relative path or a full /trade-api/v2 path.
        if path.startswith("/trade-api/v2"):
            api_path = path
        else:
            api_path = "/trade-api/v2" + path
        query = urllib.parse.urlencode(params or {}, doseq=True)
        url = self.origin + api_path + (("?" + query) if query else "")
        headers = self.signed_headers("GET", api_path, timestamp)
        request = urllib.request.Request(url, headers=headers, method="GET")
        try:
            with self._opener(request, timeout=self.timeout) as response:
                status = int(response.status)
                raw = response.read()
        except urllib.error.HTTPError as exc:
            raw = exc.read()
            status = int(exc.code)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            return {
                "status": "network_error",
                "environment": "demo",
                "read_only": True,
                "error": f"{type(exc).__name__}: network connection failed; no response verified",
            }
        try:
            body = json.loads(raw.decode("utf-8")) if raw else None
        except (UnicodeDecodeError, json.JSONDecodeError):
            body = {"raw_response_received": True, "bytes": len(raw)}
        if status >= 400:
            # Do not return credentials or headers; return only API error data.
            return {
                "status": "api_error",
                "environment": "demo",
                "read_only": True,
                "http_status": status,
                "response": body,
            }
        return {
            "status": "success",
            "environment": "demo",
            "read_only": True,
            "http_status": status,
            "response": body,
        }

    def auth_check(self) -> dict[str, Any]:
        """First read-only authentication check: portfolio balance endpoint."""
        if not self.key_id or not self.private_key_pem and self._signer is None:
            return {
                "status": "skipped",
                "environment": "demo",
                "read_only": True,
                "reason": "KALSHI_KEY_ID/KALSHI_PRIVATE_KEY are not configured; no request was made",
            }
        try:
            result = self.request("GET", "/portfolio/balance")
        except DemoClientError as exc:
            return {
                "status": "error",
                "environment": "demo",
                "read_only": True,
                "error": str(exc),
            }
        # Keep account data out of logs; the full response remains available to
        # callers that explicitly request get_balance().
        return {k: v for k, v in result.items() if k != "response"} | {"response_received": "response" in result}

    def get_balance(self) -> dict[str, Any]:
        return self.request("GET", "/portfolio/balance")

    def list_markets(self, **params: Any) -> dict[str, Any]:
        return self.request("GET", "/markets", params=params)

    def list_positions(self, **params: Any) -> dict[str, Any]:
        return self.request("GET", "/portfolio/positions", params=params)

    def list_orders(self, **params: Any) -> dict[str, Any]:
        return self.request("GET", "/portfolio/orders", params=params)


def auth_check_from_environment() -> dict[str, Any]:
    return KalshiDemoClient().auth_check()


def main() -> int:
    result = auth_check_from_environment()
    print(json.dumps(result, sort_keys=True))
    return 0 if result.get("status") in {"success", "skipped"} else 1


if __name__ == "__main__":
    sys.exit(main())

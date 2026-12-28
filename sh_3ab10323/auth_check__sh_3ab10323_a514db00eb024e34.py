"""Read-only Kalshi DEMO authentication check (Ed25519 only).

This module intentionally exposes no order, cancellation, or settlement method.
Credentials are read from KALSHI_KEY_ID and KALSHI_PRIVATE_KEY only when an
auth check is explicitly requested.  The default transport is HTTPS GET with
redirects disabled; tests can inject an in-process transport.
"""
from __future__ import annotations

import argparse
import base64
import json
import math
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable, Sequence
from urllib.parse import urlsplit


class AuthError(RuntimeError):
    """Sanitized authentication/configuration/transport failure."""


DEMO_BASE_URLS = frozenset({
    "https://external-api.demo.kalshi.co/trade-api/v2",
    "https://demo-api.kalshi.co/trade-api/v2",
})
DEMO_HOSTS = frozenset({"external-api.demo.kalshi.co", "demo-api.kalshi.co"})


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        try:
            parsed = urlsplit(newurl)
            origin = f"{parsed.scheme}://{parsed.hostname or 'unknown'}"
        except ValueError:
            origin = "unknown"
        # Never include the redirect URL: it can contain userinfo/query secrets.
        raise AuthError(f"refusing redirect to non-demo origin: {origin}")


def normalize_demo_base_url(value: str) -> str:
    """Allow exactly the two Kalshi DEMO API base URLs, never substrings."""
    if not isinstance(value, str):
        raise AuthError("demo base URL is invalid")
    normalized = value.strip().rstrip("/")
    try:
        parsed = urlsplit(normalized)
        port = parsed.port
    except (TypeError, ValueError) as exc:
        raise AuthError("demo base URL is invalid") from exc
    if (
        normalized not in DEMO_BASE_URLS
        or parsed.scheme != "https"
        or parsed.hostname not in DEMO_HOSTS
        or parsed.path.rstrip("/") != "/trade-api/v2"
        or parsed.query or parsed.fragment
        or parsed.username is not None or parsed.password is not None
        or port not in (None, 443)
    ):
        raise AuthError("refusing non-allowlisted Kalshi URL; DEMO hosts only")
    return normalized


def normalize_private_key(raw: str) -> str:
    """Normalize common PEM paste damage without ever returning key material."""
    if not isinstance(raw, str) or not raw.strip():
        raise AuthError("KALSHI_PRIVATE_KEY is empty")
    text = raw.strip().strip('"').strip("'")
    text = text.replace("\\r\\n", "\n").replace("\\n", "\n")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    match = re.search(r"-----BEGIN ([A-Z0-9 ]+)-----(.*?)-----END \1-----", text, re.S)
    if match:
        label, body = match.group(1), match.group(2)
        body = re.sub(r"[^A-Za-z0-9+/=]", "", body)
        lines = [body[i:i + 64] for i in range(0, len(body), 64)]
        return f"-----BEGIN {label}-----\n" + "\n".join(lines) + f"\n-----END {label}-----\n"
    # Accept bare base64 DER as a convenience for Actions secrets.
    body = re.sub(r"[^A-Za-z0-9+/=]", "", text)
    if not body:
        raise AuthError("KALSHI_PRIVATE_KEY could not be normalized")
    lines = [body[i:i + 64] for i in range(0, len(body), 64)]
    return "-----BEGIN PRIVATE KEY-----\n" + "\n".join(lines) + "\n-----END PRIVATE KEY-----\n"


def load_ed25519_signer(private_key_pem: str) -> Callable[[bytes], str]:
    """Load an Ed25519 private key and return base64 signature function."""
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric import ed25519
        key = serialization.load_pem_private_key(normalize_private_key(private_key_pem).encode(), password=None)
    except AuthError:
        raise
    except Exception as exc:
        # Do not include the exception text: malformed key parsers can echo
        # input in some versions.  Callers receive a safe configuration error.
        raise AuthError("KALSHI_PRIVATE_KEY is not a valid private key") from exc
    if not isinstance(key, ed25519.Ed25519PrivateKey):
        raise AuthError("this isolated check requires an Ed25519 private key")
    return lambda message: base64.b64encode(key.sign(message)).decode("ascii")


def signing_path(base_url: str, path: str) -> str:
    """Return the full API path signed by Kalshi, excluding query string."""
    prefix = urlsplit(base_url).path.rstrip("/")
    clean = path.split("?", 1)[0]
    if not clean.startswith("/"):
        raise AuthError("API path must be absolute")
    if prefix and not clean.startswith(prefix):
        clean = prefix + clean
    return clean


class ReadOnlyDemoAuth:
    """Minimal signed GET client; deliberately no trading methods."""

    def __init__(
        self,
        *,
        key_id: str | None = None,
        private_key_pem: str | None = None,
        base_url: str = "https://external-api.demo.kalshi.co/trade-api/v2",
        timeout_s: float = 15.0,
        transport: Callable[[str, str, dict, bytes | None], tuple[int, dict]] | None = None,
        timestamp_ms: int | None = None,
    ) -> None:
        self.base_url = normalize_demo_base_url(base_url)
        self.key_id = key_id if key_id is not None else os.environ.get("KALSHI_KEY_ID")
        private_key = private_key_pem if private_key_pem is not None else os.environ.get("KALSHI_PRIVATE_KEY")
        if not self.key_id or not private_key:
            raise AuthError("KALSHI_KEY_ID and KALSHI_PRIVATE_KEY are required for an auth check")
        self._signer = load_ed25519_signer(private_key)
        self.timeout_s = timeout_s
        self.transport = transport
        self.timestamp_ms = timestamp_ms

    def _headers(self, method: str, path: str) -> dict:
        timestamp = str(self.timestamp_ms if self.timestamp_ms is not None else int(time.time() * 1000))
        full_path = signing_path(self.base_url, path)
        message = f"{timestamp}{method.upper()}{full_path}".encode("utf-8")
        return {
            "Accept": "application/json",
            "KALSHI-ACCESS-KEY": self.key_id,
            "KALSHI-ACCESS-TIMESTAMP": timestamp,
            "KALSHI-ACCESS-SIGNATURE": self._signer(message),
        }

    def get_balance(self) -> dict:
        """Perform the sole permitted operation: signed GET balance."""
        method, path = "GET", "/portfolio/balance"
        url = self.base_url + path
        headers = self._headers(method, path)
        if self.transport is not None:
            try:
                status, payload = self.transport(method, url, headers, None)
            except Exception as exc:
                raise AuthError("Kalshi DEMO transport failed") from exc
            if status >= 400:
                raise AuthError(f"Kalshi DEMO auth returned HTTP {status}")
            if not isinstance(payload, dict):
                raise AuthError("Kalshi DEMO auth returned a non-object payload")
            return payload
        request = urllib.request.Request(url, headers=headers, method="GET")
        opener = urllib.request.build_opener(_NoRedirect())
        try:
            with opener.open(request, timeout=self.timeout_s) as response:
                final = urlsplit(response.geturl())
                original = urlsplit(url)
                if (final.scheme, final.netloc) != (original.scheme, original.netloc):
                    raise AuthError("refusing non-DEMO response origin")
                raw = response.read().decode("utf-8")
                payload = json.loads(raw) if raw else {}
        except urllib.error.HTTPError as exc:
            raise AuthError(f"Kalshi DEMO auth returned HTTP {exc.code}") from exc
        except AuthError:
            raise
        except Exception as exc:
            raise AuthError(f"Kalshi DEMO auth network/TLS failure: {type(exc).__name__}") from exc
        if not isinstance(payload, dict):
            raise AuthError("Kalshi DEMO auth returned a non-object payload")
        return payload

    def auth_check(self) -> dict:
        """Return sanitized status; never return credentials or raw headers."""
        balance = self.get_balance()
        safe_balance = {}
        for key in ("balance", "updated_ts"):
            value = balance.get(key)
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                if math.isfinite(value):
                    safe_balance[key] = value
        return {"authenticated": True, "mode": "KALSHI_DEMO", "balance": safe_balance,
                "method": "GET /portfolio/balance", "orders_attempted": 0}


def sanitized_failure(exc: Exception) -> dict:
    """Convert failures to safe structured output (no key or response body)."""
    # Only our explicitly sanitized AuthError messages are safe to expose.
    # Arbitrary transport/parser exceptions can contain upstream input.
    message = str(exc)[:500] if isinstance(exc, AuthError) else f"authentication check failed ({type(exc).__name__})"
    return {"authenticated": False, "mode": "KALSHI_DEMO",
            "error": message, "orders_attempted": 0}


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, help="Sanitized JSON output path")
    parser.add_argument("--base-url", default="https://external-api.demo.kalshi.co/trade-api/v2")
    parser.add_argument("--require-auth", action="store_true", help="Exit nonzero when auth cannot be verified")
    args = parser.parse_args(argv)
    try:
        result = ReadOnlyDemoAuth(base_url=args.base_url).auth_check()
        code = 0
    except Exception as exc:
        result = sanitized_failure(exc)
        code = 2 if args.require_auth else 0
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    # Print only the sanitized result, never environment variables or headers.
    print(json.dumps(result, sort_keys=True))
    return code


if __name__ == "__main__":
    raise SystemExit(main())

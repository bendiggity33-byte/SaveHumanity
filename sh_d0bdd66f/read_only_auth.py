"""Read-only Kalshi DEMO Ed25519 authentication probe for GitHub Actions.

This module intentionally has no order, cancel, position-update, or write API
path.  It never prints credentials, signatures, private keys, raw API bodies,
or balance values.  The only persisted fields are status, timestamps, safe
error codes, and boolean authentication evidence.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

EXCHANGE_URL = "https://external-api.demo.kalshi.co/trade-api/v2/exchange/status"
BALANCE_URL = "https://external-api-read.demo.kalshi.co/trade-api/v2/portfolio/balance"
ALLOWED_DEMO_HOSTS = {
    "external-api.demo.kalshi.co",
    "external-api-read.demo.kalshi.co",
    "demo-api.kalshi.co",
}
_SAFE_CODE = re.compile(r"^[A-Za-z0-9_.-]{1,80}$")


def assert_demo_url(url: str) -> str:
    """Allow only HTTPS Kalshi DEMO hosts and the v2 trade-api path."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or (parsed.hostname or "").lower() not in ALLOWED_DEMO_HOSTS:
        raise ValueError("only approved Kalshi DEMO HTTPS hosts are permitted")
    if parsed.path.rstrip("/") != "/trade-api/v2" and not parsed.path.startswith("/trade-api/v2/"):
        raise ValueError("only Kalshi DEMO /trade-api/v2 endpoints are permitted")
    if parsed.query or parsed.fragment or parsed.username or parsed.password:
        raise ValueError("URL credentials, queries, and fragments are not permitted")
    return url


def _pem_from_text(text: str) -> tuple[bytes, str]:
    """Return normalized PKCS#8 PEM and a non-sensitive format label."""
    text = text.strip().strip('"').strip("'")
    # GitHub secrets may contain literal backslash-n sequences as well as real
    # newlines.  Normalize both forms without ever logging the secret value.
    text = text.replace("\\r\\n", "\n").replace("\\n", "\n")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    match = re.search(r"-----BEGIN ([A-Z0-9 ]+)-----(.*?)-----END \1-----", text, re.S)
    if match:
        label = match.group(1)
        body = re.sub(r"\s+", "", match.group(2))
        try:
            base64.b64decode(body, validate=True)
        except (ValueError, TypeError) as exc:
            raise ValueError("invalid PEM base64 body") from exc
        lines = [body[i:i + 64] for i in range(0, len(body), 64)]
        normalized = (
            f"-----BEGIN {label}-----\n" + "\n".join(lines)
            + f"\n-----END {label}-----\n"
        )
        return normalized.encode("ascii"), "pem"

    # Some repositories store the PEM as one base64 string.  Decode only that
    # explicit representation, then require a PEM marker before accepting it.
    compact = re.sub(r"\s+", "", text)
    try:
        decoded = base64.b64decode(compact, validate=True).decode("ascii")
    except (ValueError, TypeError, UnicodeDecodeError) as exc:
        raise ValueError("unrecognized private key format") from exc
    if "-----BEGIN" not in decoded or "-----END" not in decoded:
        raise ValueError("base64 value is not a PEM private key")
    normalized, _ = _pem_from_text(decoded)
    return normalized, "base64_pem"


def key_secret_format(value: str | bytes) -> str:
    """Classify a secret without returning or logging any key material."""
    try:
        text = value.decode("ascii") if isinstance(value, bytes) else value
        _pem_from_text(text)
        # Re-run only the inexpensive outer classification for a precise label.
        normalized = text.strip().strip('"').strip("'")
        normalized = normalized.replace("\\r\\n", "\n").replace("\\n", "\n")
        normalized = normalized.replace("\r\n", "\n").replace("\r", "\n")
        return "pem" if "-----BEGIN" in normalized else "base64_pem"
    except (ValueError, TypeError, UnicodeDecodeError):
        return "unrecognized"


def normalize_pem(value: str | bytes) -> bytes:
    normalized, _ = _pem_from_text(
        value.decode("ascii") if isinstance(value, bytes) else value
    )
    return normalized


def load_ed25519_private_key(value: str | bytes) -> Ed25519PrivateKey:
    key = serialization.load_pem_private_key(normalize_pem(value), password=None)
    if not isinstance(key, Ed25519PrivateKey):
        raise TypeError("expected an Ed25519 private key")
    return key


def build_auth_headers(
    key_id: str,
    private_key: Ed25519PrivateKey,
    method: str,
    full_path: str,
    timestamp_ms: str,
) -> dict[str, str]:
    """Build Kalshi's three authentication headers without logging them."""
    if not timestamp_ms.isdigit():
        raise ValueError("timestamp must be integer milliseconds")
    path = full_path.split("?", 1)[0]
    if not path.startswith("/trade-api/v2/"):
        raise ValueError("invalid v2 signing path")
    presign = f"{timestamp_ms}{method.upper()}{path}".encode("utf-8")
    signature = base64.b64encode(private_key.sign(presign)).decode("ascii")
    return {
        "KALSHI-ACCESS-KEY": key_id,
        "KALSHI-ACCESS-TIMESTAMP": timestamp_ms,
        "KALSHI-ACCESS-SIGNATURE": signature,
    }


def _safe_error_code(payload: Any) -> str | None:
    """Extract only a bounded error code; never retain a raw response body."""
    if not isinstance(payload, dict):
        return None
    error = payload.get("error")
    candidates = [payload.get("code")]
    if isinstance(error, dict):
        candidates.append(error.get("code"))
    for value in candidates:
        if isinstance(value, str) and _SAFE_CODE.fullmatch(value):
            return value
    return None


def get_json(
    url: str,
    *,
    key_id: str | None = None,
    private_key: Ed25519PrivateKey | None = None,
) -> tuple[int | None, dict[str, Any] | None, str | None]:
    """Perform one GET and return only safe status/payload/error metadata."""
    assert_demo_url(url)
    parsed = urllib.parse.urlparse(url)
    headers = {"Accept": "application/json"}
    if key_id is not None or private_key is not None:
        if not key_id or private_key is None:
            return None, None, "credentials_incomplete"
        timestamp = str(int(time.time() * 1000))
        headers.update(build_auth_headers(key_id, private_key, "GET", parsed.path, timestamp))
    request = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            status = response.status
            raw = response.read(65536)
    except urllib.error.HTTPError as exc:
        status = exc.code
        try:
            payload = json.loads(exc.read(65536).decode("utf-8", errors="replace"))
        except (ValueError, UnicodeDecodeError):
            payload = None
        return status, None, _safe_error_code(payload) or "http_error"
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        # Exception text can contain request details; retain only its class.
        return None, None, "transport_" + type(exc).__name__
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return status, None, "invalid_json"
    if not isinstance(payload, dict):
        return status, None, "non_object_response"
    return status, payload, None


def _write_result(path: Path, result: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def run_auth(output: Path) -> int:
    result: dict[str, Any] = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "mode": "read_only",
        "read_only": True,
        "orders_placed": 0,
        "credentials_present": False,
        "key_type": "unverified",
        "key_secret_format": "unverified",
        "authenticated": False,
        "ok": False,
        "exchange_status_http": None,
        "exchange_status_ok": False,
        "balance_http": None,
        "balance_values_recorded": False,
        "read_only_endpoints": ["GET /exchange/status", "GET /portfolio/balance"],
        "error_codes": [],
    }
    key_id = os.environ.get("KALSHI_KEY_ID", "").strip()
    pem = os.environ.get("KALSHI_PRIVATE_KEY", "").strip()
    result["credentials_present"] = bool(key_id and pem)
    if not key_id or not pem:
        result["error_codes"].append("missing_secrets")
        _write_result(output, result)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 2

    result["key_secret_format"] = key_secret_format(pem)
    try:
        private_key = load_ed25519_private_key(pem)
        result["key_type"] = "ed25519"
    except Exception as exc:
        # Do not include exception text: it may contain key material or request data.
        result["error_codes"].append("private_key_parse_or_type_" + type(exc).__name__)
        _write_result(output, result)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 2

    status, payload, error = get_json(EXCHANGE_URL)
    result["exchange_status_http"] = status
    if error:
        result["error_codes"].append(error)
    if status == 200 and isinstance(payload, dict) and isinstance(payload.get("exchange_active"), bool):
        result["exchange_status_ok"] = True
        result["exchange_active"] = payload["exchange_active"]

    status, payload, error = get_json(BALANCE_URL, key_id=key_id, private_key=private_key)
    result["balance_http"] = status
    if error:
        result["error_codes"].append(error)
    if status == 200 and isinstance(payload, dict):
        # HTTP 200 is the authentication evidence; balance contents are never read
        # into the result or printed, even when the response includes them.
        result["authenticated"] = True
        result["ok"] = True
    else:
        result["error_codes"].append("balance_authentication_failed")

    # Deliberately do not copy balance, portfolio value, key ID, signature, or PEM.
    _write_result(output, result)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["ok"] else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        return run_auth(args.output)
    except Exception as exc:
        # Last-resort sanitized failure artifact; no traceback or raw exception.
        result = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "mode": "read_only", "read_only": True, "orders_placed": 0,
            "authenticated": False, "ok": False,
            "error_codes": ["fatal_" + type(exc).__name__],
            "balance_values_recorded": False,
        }
        _write_result(args.output, result)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 2


if __name__ == "__main__":
    sys.exit(main())

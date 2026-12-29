"""Read-only Kalshi DEMO Ed25519 authentication probe for GitHub Actions.

This module intentionally has no order, cancel, position-update, or write API
path.  It never prints credentials, signatures, private keys, raw API bodies,
or balance values.  The only persisted fields are status, timestamps, safe
error codes, and boolean authentication evidence.
"""
from __future__ import annotations

import argparse
import base64
import hmac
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


def _normalize_secret_text(value: str | bytes) -> str:
    """Normalize secret framing only; never return or log key material."""
    if isinstance(value, bytes):
        value = value.decode("ascii")
    if not isinstance(value, str):
        raise TypeError("private key secret must be text")
    text = value.strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in ("'", '"'):
        text = text[1:-1].strip()
    # Handle both a single and a double escaped backslash before each letter.
    # Constants avoid ambiguous source-level backslash escaping.
    double_n = "\\" * 2 + "n"
    single_n = "\\" + "n"
    double_rn = "\\" * 2 + "r" + "\\" * 2 + "n"
    single_rn = "\\" + "r" + "\\" + "n"
    for escaped in (double_rn, single_rn, double_n, single_n):
        text = text.replace(escaped, "\n")
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _pem_from_text(text: str) -> tuple[bytes, str]:
    """Return normalized PKCS#8 PEM and a non-sensitive format label."""
    text = _normalize_secret_text(text)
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
    """Classify a supported secret without returning or logging key material."""
    try:
        return _load_key_with_format(value)[1]
    except (ValueError, TypeError, UnicodeDecodeError):
        return "unrecognized"


def normalize_pem(value: str | bytes) -> bytes:
    normalized, _ = _pem_from_text(
        value.decode("ascii") if isinstance(value, bytes) else value
    )
    return normalized


def _ensure_ed25519(key: Any) -> Ed25519PrivateKey:
    if not isinstance(key, Ed25519PrivateKey):
        raise TypeError("expected an Ed25519 private key")
    return key


def _key_from_raw(raw: bytes) -> Ed25519PrivateKey:
    """Parse DER, an exact 32-byte seed, or verified 64-byte seed||pub."""
    try:
        key = serialization.load_der_private_key(raw, password=None)
    except Exception as der_error:
        if len(raw) == 32:
            return Ed25519PrivateKey.from_private_bytes(raw)
        if len(raw) == 64:
            key = Ed25519PrivateKey.from_private_bytes(raw[:32])
            public = key.public_key().public_bytes(
                serialization.Encoding.Raw, serialization.PublicFormat.Raw
            )
            if not hmac.compare_digest(public, raw[32:]):
                raise ValueError("seed and public key do not match") from der_error
            return key
        raise ValueError("unrecognized decoded private key format") from der_error
    return _ensure_ed25519(key)


def _load_pem_key(pem: bytes) -> Ed25519PrivateKey:
    try:
        key = serialization.load_pem_private_key(pem, password=None)
    except Exception:
        # Some secret managers preserve a valid base64 body but alter PEM
        # framing.  Parse the body as DER only after strict PEM normalization.
        match = re.search(
            rb"-----BEGIN [A-Z0-9 ]+-----(.*?)-----END [A-Z0-9 ]+-----",
            pem,
            re.S,
        )
        if not match:
            raise
        body = re.sub(rb"\s+", b"", match.group(1))
        key = serialization.load_der_private_key(
            base64.b64decode(body, validate=True), password=None
        )
    return _ensure_ed25519(key)


def _decode_base64_text(text: str) -> bytes:
    compact = re.sub(r"\s+", "", text)
    if not compact:
        raise ValueError("empty private key secret")
    try:
        return base64.b64decode(compact + "=" * (-len(compact) % 4), validate=True)
    except (ValueError, TypeError) as exc:
        raise ValueError("private key is not valid base64") from exc


def _load_key_with_format(value: str | bytes) -> tuple[Ed25519PrivateKey, str]:
    """Load only explicitly supported Ed25519 representations."""
    text = _normalize_secret_text(value)
    if "-----BEGIN" in text or "-----END" in text:
        pem, _ = _pem_from_text(text)
        return _load_pem_key(pem), "pem"

    compact = re.sub(r"\s+", "", text)
    hex_text = compact[2:] if compact.startswith(("0x", "0X")) else compact
    if hex_text and len(hex_text) % 2 == 0 and re.fullmatch(r"[0-9a-fA-F]+", hex_text):
        return _key_from_raw(bytes.fromhex(hex_text)), "hex"

    decoded = _decode_base64_text(compact)
    if b"-----BEGIN" in decoded or b"-----END" in decoded:
        decoded_text = decoded.decode("ascii")
        pem, _ = _pem_from_text(decoded_text)
        return _load_pem_key(pem), "base64_pem"

    # Also accept base64-of-hex only when the decoded text is unambiguously hex.
    try:
        decoded_text = decoded.decode("ascii")
    except UnicodeDecodeError:
        decoded_text = ""
    decoded_hex = decoded_text.strip()
    if decoded_hex.startswith(("0x", "0X")):
        decoded_hex = decoded_hex[2:]
    if decoded_hex and len(decoded_hex) % 2 == 0 and re.fullmatch(r"[0-9a-fA-F]+", decoded_hex):
        return _key_from_raw(bytes.fromhex(decoded_hex)), "base64_hex"

    key = _key_from_raw(decoded)
    if len(decoded) == 32:
        label = "base64_seed"
    elif len(decoded) == 64:
        label = "base64_seed_pub"
    else:
        label = "base64_der"
    return key, label


def load_ed25519_private_key(value: str | bytes) -> Ed25519PrivateKey:
    return _load_key_with_format(value)[0]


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

    try:
        private_key, result["key_secret_format"] = _load_key_with_format(pem)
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

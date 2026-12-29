"""Read-only Kalshi DEMO authentication check (safe first run).

Usage (locally or in GitHub Actions with secrets set)::

    KALSHI_KEY_ID=... KALSHI_PRIVATE_KEY='...' python -m savehumanity.auth_check

The check makes only GET requests.  A signed ``GET /portfolio/balance`` proves
authentication; an optional unsigned ``GET /exchange/status`` checks public
reachability.  No order, cancel, or account-mutation method is called.  Output
contains sanitized errors and non-sensitive response *keys* only; private keys,
key IDs, signatures, and balance values are never printed.

Exit codes: 0 = authenticated, 2 = credentials not configured (no request was
made), 1 = credentials were present but the API/authentication check failed.
The canonical pipeline has its own JSON summary and continues research when
authentication is unavailable.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

READ_ONLY_ENDPOINTS = ["GET /portfolio/balance", "GET /exchange/status"]


def _redact(text: str, secrets: tuple[str, ...] = ()) -> str:
    """Remove credentials and authentication material from an error string."""
    for secret in secrets:
        if secret:
            text = text.replace(secret, "[redacted]")
    text = re.sub(r"-----BEGIN [^-]+-----.*?-----END [^-]+-----", "[redacted]", text, flags=re.S)
    text = re.sub(r"KALSHI-ACCESS-(?:KEY|TIMESTAMP|SIGNATURE)[^\s,;]*", "[redacted]", text)
    text = re.sub(r"(?i)(private[_ -]?key|access[_ -]?key|signature)\s*[:=]\s*\S+",
                  r"\1=[redacted]", text)
    return text[:1000]


def _payload_keys(payload) -> list[str]:
    """Return schema keys without copying values or sensitive key names."""
    if not isinstance(payload, dict):
        return []
    sensitive = ("key", "secret", "token", "password", "signature", "private",
                 "credential")
    return sorted(str(k) for k in payload if not any(s in str(k).lower() for s in sensitive))


def probe(*, key_id: str | None = None, private_key_pem: str | None = None,
          client_factory=None) -> dict:
    """Run a sanitized read-only probe, returning a JSON-serializable dict."""
    key_id = key_id or ""
    private_key_pem = private_key_pem or ""
    secrets = (key_id, private_key_pem)
    result = {
        "ts_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "mode": "auth-check",
        "demo_only": True,
        "secrets_present": bool(key_id and private_key_pem),
        "authenticated": False,
        "exchange_status_ok": False,
        "balance_payload_keys": [],
        "error": "",
        "error_type": "",
        "http_status": None,
        "read_only_endpoints": READ_ONLY_ENDPOINTS,
        "orders_placed": 0,
    }
    if not key_id or not private_key_pem:
        result["error"] = "KALSHI_KEY_ID and KALSHI_PRIVATE_KEY are not configured; no request was made"
        return result
    try:
        # Import inside the guarded region so a missing signing backend still
        # produces a sanitized result instead of preventing artifact creation.
        if client_factory is None:
            from .kalshi_client import KalshiClient
            client_factory = KalshiClient
        client = client_factory(key_id=key_id, private_key_pem=private_key_pem)
        # Balance is the authentication proof.  Do not copy its values into
        # logs or artifacts; keys alone are sufficient for schema auditing.
        balance = client.get_balance()
        result["authenticated"] = True
        result["balance_payload_keys"] = _payload_keys(balance)
        try:
            status = client.exchange_status()
            result["exchange_status_ok"] = True
            result["exchange_status_payload_keys"] = _payload_keys(status)
        except Exception as exc:  # optional public status must not hide auth success
            result["exchange_status_error"] = _redact(f"{type(exc).__name__}: {exc}", secrets)
            result["exchange_status_http_status"] = getattr(exc, "status", None)
    except Exception as exc:
        result["error"] = _redact(f"{type(exc).__name__}: {exc}", secrets)
        result["error_type"] = type(exc).__name__
        result["http_status"] = getattr(exc, "status", None)
        payload = getattr(exc, "payload", None)
        if payload is not None:
            result["error_payload_keys"] = _payload_keys(payload)
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--output", help="optional sanitized JSON output path")
    args = parser.parse_args(argv)
    key_id = os.environ.get("KALSHI_KEY_ID")
    private_key_pem = os.environ.get("KALSHI_PRIVATE_KEY")
    try:
        result = probe(key_id=key_id, private_key_pem=private_key_pem)
    except Exception as exc:  # last-resort artifact guarantee; never expose secrets
        result = {
            "ts_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "mode": "auth-check", "demo_only": True,
            "secrets_present": bool(key_id and private_key_pem),
            "authenticated": False, "exchange_status_ok": False,
            "balance_payload_keys": [],
            "error": _redact(f"{type(exc).__name__}: {exc}", (key_id or "", private_key_pem or "")),
            "error_type": type(exc).__name__, "http_status": None,
            "read_only_endpoints": READ_ONLY_ENDPOINTS, "orders_placed": 0,
        }
    payload = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        path = Path(args.output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(payload, encoding="utf-8")
    print(payload, end="")
    if not result["secrets_present"]:
        return 2
    return 0 if result["authenticated"] else 1


if __name__ == "__main__":
    sys.exit(main())

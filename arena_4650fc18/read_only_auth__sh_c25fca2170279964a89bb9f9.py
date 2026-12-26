"""Read-only Kalshi DEMO authentication probe for the arena/4650fc18 workflow.

This script has no order, position, or account-mutation method.  It calls
GET /portfolio/balance first and optionally GET /exchange/status.  Only metadata
and sanitized errors are emitted; balance values, key IDs, signatures, and PEM
material are never written to the result artifact.
"""
from __future__ import annotations

import argparse
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
import sys

# Direct execution sets sys.path[0] to this file's directory.  Add the
# repository root as well so the canonical demo client can be imported from
# both local scripts and GitHub Actions checkouts.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def _redact(text: str, secrets: tuple[str, ...] = ()) -> str:
    """Remove credentials and common key/signature material from an error."""
    for secret in secrets:
        if secret:
            text = text.replace(secret, "[redacted]")
    text = re.sub(r"-----BEGIN [^-]+-----.*?-----END [^-]+-----", "[redacted]", text, flags=re.S)
    text = re.sub(r"KALSHI-ACCESS-(?:KEY|TIMESTAMP|SIGNATURE)[^\s,;]*", "[redacted]", text)
    text = re.sub(r"(?i)(private[_ -]?key|access[_ -]?key|signature)\s*[:=]\s*\S+", r"\1=[redacted]", text)
    return text[:500]


def probe(*, key_id: str | None = None, private_key_pem: str | None = None,
          client_factory=None) -> dict:
    secrets = (key_id or "", private_key_pem or "")
    result = {
        "ts_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "secrets_present": bool(key_id and private_key_pem),
        "authenticated": False,
        "exchange_status_ok": False,
        "balance_payload_keys": [],
        "error": "",
        "error_type": "",
        "http_status": None,
        "read_only_endpoints": ["GET /portfolio/balance", "GET /exchange/status"],
        "orders_placed": 0,
    }
    if not key_id or not private_key_pem:
        result["error"] = "KALSHI_KEY_ID and KALSHI_PRIVATE_KEY are not configured; no request was made"
        return result
    try:
        # Import inside the guarded region so even a missing signing backend
        # produces a sanitized result instead of preventing artifact creation.
        if client_factory is None:
            from savehumanity.kalshi_client import KalshiClient
            client_factory = KalshiClient
        client = client_factory(key_id=key_id, private_key_pem=private_key_pem)
        # Authentication is proved by the signed balance GET before any other
        # optional request.  No balance values are copied into the artifact.
        balance = client.get_balance()
        result["authenticated"] = True
        result["balance_payload_keys"] = sorted(balance.keys()) if isinstance(balance, dict) else []
        try:
            status = client.exchange_status()
            result["exchange_status_ok"] = True
            result["exchange_status_payload_keys"] = sorted(status.keys()) if isinstance(status, dict) else []
        except Exception as exc:  # optional public status must not hide auth success
            result["exchange_status_error"] = _redact(f"{type(exc).__name__}: {exc}", secrets)
            result["exchange_status_http_status"] = getattr(exc, "status", None)
    except Exception as exc:
        result["error"] = _redact(f"{type(exc).__name__}: {exc}", secrets)
        result["error_type"] = type(exc).__name__
        result["http_status"] = getattr(exc, "status", None)
        if isinstance(exc, Exception) and getattr(exc, "payload", None) is not None:
            payload = exc.payload
            result["error_payload_keys"] = sorted(payload.keys()) if isinstance(payload, dict) else []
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
            "secrets_present": bool(key_id and private_key_pem),
            "authenticated": False, "exchange_status_ok": False,
            "balance_payload_keys": [], "error": _redact(f"{type(exc).__name__}: {exc}", (key_id or "", private_key_pem or "")),
            "error_type": type(exc).__name__, "http_status": None,
            "read_only_endpoints": ["GET /portfolio/balance", "GET /exchange/status"],
            "orders_placed": 0,
        }
    payload = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        path = Path(args.output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(payload, encoding="utf-8")
    print(payload, end="")
    # Missing secrets are a documented offline result.  Present but rejected
    # credentials are a failure so the manual workflow cannot look green.
    return 2 if result["secrets_present"] and not result["authenticated"] else 0


if __name__ == "__main__":
    raise SystemExit(main())

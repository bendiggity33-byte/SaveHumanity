"""Read-only Kalshi demo authentication check (safe first run).

Usage (locally or in GitHub Actions with secrets set):
    KALSHI_KEY_ID=... KALSHI_PRIVATE_KEY='-----BEGIN PRIVATE KEY-----...' \\
        python3 -m savehumanity.auth_check

Makes ONLY GET balance + GET positions calls. No orders are ever placed by
this module. Exit code 0 = authenticated; 2 = no credentials; 1 = API/auth
error (details printed, nothing retried).
"""
from __future__ import annotations

import json
import os
import sys

from .config import KALSHI_DEMO_READ_BASE_URLS, KALSHI_DEMO_TRADE_BASE_URLS
from .kalshi_client import KalshiClient


def main() -> int:
    # Use the canonical client here as well as in pipeline.py.  This module is
    # invoked directly by several Actions workflows; keeping a second,
    # stale client API here would bypass the read/write endpoint migration.
    key_id = os.environ.get("KALSHI_KEY_ID", "").strip()
    pem = os.environ.get("KALSHI_PRIVATE_KEY", "")
    print(f"demo_read_base={KALSHI_DEMO_READ_BASE_URLS[0]}")
    print(f"demo_trade_base={KALSHI_DEMO_TRADE_BASE_URLS[0]}")
    print("demo_only=true")
    if pem:
        from .signing import pem_header
        print(f"key_pem_header={pem_header(pem)} "
              f"(framing only; never the key material)")
    if not key_id or not pem:
        print("RESULT: NO_CREDENTIALS — set KALSHI_KEY_ID and KALSHI_PRIVATE_KEY "
              "(GitHub Actions secrets). Read-only check cannot run; this is expected "
              "before secrets are configured and is NOT an error in the system design.")
        return 2
    try:
        client = KalshiClient(key_id=key_id, private_key_pem=pem,
                              base_url=os.environ.get("KALSHI_DEMO_BASE_URL"),
                              read_base_url=os.environ.get("KALSHI_DEMO_READ_BASE_URL"))
        result = client.auth_check()
        result["read_base"] = client.read_base_url
        result["trade_base"] = client.trade_base_url
    except Exception as exc:
        print(f"RESULT: AUTH_OR_API_ERROR — {type(exc).__name__}: {exc}")
        return 1
    print("RESULT: AUTHENTICATED (read-only check passed)")
    print(json.dumps(result, indent=2, default=str)[:4000])
    return 0


if __name__ == "__main__":
    sys.exit(main())

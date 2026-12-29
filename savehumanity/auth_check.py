"""Read-only Kalshi demo authentication check (safe first run).

Usage (locally or in GitHub Actions with secrets set):
    KALSHI_KEY_ID=... KALSHI_PRIVATE_KEY='-----BEGIN PRIVATE KEY-----...' \\
        python3 -m savehumanity.auth_check

Makes only GET calls: unsigned ``/exchange/status`` and signed
``/portfolio/balance``.  No orders are ever placed by this module.
Exit code 0 = authenticated; 2 = no credentials; 1 = API/auth error.

The canonical pipeline uses the same client and read-only authentication
path.  This standalone entry point deliberately avoids the obsolete
``KalshiConfig``/``KalshiDemoClient`` constructor API from older sessions.
"""
from __future__ import annotations

import json
import os
import sys

from .config import KALSHI_DEMO_READ_BASE_URLS, KALSHI_DEMO_TRADE_BASE_URLS
from .kalshi_client import KalshiClient


def main() -> int:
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
        client = KalshiClient(
            key_id=key_id,
            private_key_pem=pem,
            base_url=os.environ.get("KALSHI_DEMO_BASE_URL") or None,
            read_base_url=os.environ.get("KALSHI_DEMO_READ_BASE_URL") or None,
            trade_base_url=os.environ.get("KALSHI_DEMO_TRADE_BASE_URL") or None,
        )
        status = client.exchange_status()  # read host, unsigned
        result = client.auth_check()       # signed proof of authentication
        result["exchange_status"] = status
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

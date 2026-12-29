"""Read-only Kalshi DEMO authentication check (safe first run).

Usage (locally or in GitHub Actions with secrets set)::

    KALSHI_KEY_ID=... KALSHI_PRIVATE_KEY='-----BEGIN PRIVATE KEY-----...' \\
        python3 -m savehumanity.auth_check

This module makes ONLY GET exchange-status, balance, and positions calls.  No
order is constructed or sent.  Exit code 0 means authenticated; 2 means the
credentials are absent; 1 means client initialization or an API call failed.
The read and write hosts are printed for auditability, never the key material.
"""
from __future__ import annotations

import json
import os
import sys

from .config import KALSHI_DEMO_BASE_URLS, KALSHI_DEMO_READ_URLS
from .kalshi_client import KalshiClient


def main() -> int:
    print(f"demo_read_base={KALSHI_DEMO_READ_URLS[0]}")
    print(f"demo_write_base={KALSHI_DEMO_BASE_URLS[0]}")
    print("real_money_orders_enabled=false")
    print("orders_placed_by_this_check=false")

    key_id = os.environ.get("KALSHI_KEY_ID")
    private_key_pem = os.environ.get("KALSHI_PRIVATE_KEY")
    if not key_id or not private_key_pem:
        print("RESULT: NO_CREDENTIALS — set KALSHI_KEY_ID and KALSHI_PRIVATE_KEY "
              "(GitHub Actions secrets). This read-only check cannot run; "
              "this is expected before secrets are configured.")
        return 2

    try:
        client = KalshiClient(key_id=key_id, private_key_pem=private_key_pem)
        exchange_status = client.exchange_status()
        balance = client.get_balance()
        positions = client.get_positions()
    except Exception as exc:
        print(f"RESULT: AUTH_OR_API_ERROR — {type(exc).__name__}: {exc}")
        return 1

    result = {
        "authenticated": True,
        "exchange_status": exchange_status,
        "balance": balance,
        "positions": positions,
        "read_base": client.read_base_url,
        "write_base": client.base_url,
        "orders_placed": False,
    }
    print("RESULT: AUTHENTICATED (read-only check passed; GETs used the demo read host)")
    print(json.dumps(result, indent=2, default=str)[:4000])
    return 0


if __name__ == "__main__":
    sys.exit(main())

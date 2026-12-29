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
import sys

from .config import KalshiConfig
from .kalshi_client import KalshiDemoClient


def main() -> int:
    cfg = KalshiConfig.from_env()
    print(f"demo_trade_base={cfg.rest_base}")
    print(f"demo_read_base={cfg.read_rest_base}")
    print(f"demo_ws_url={cfg.ws_url}")
    print(f"live_demo_orders_enabled={cfg.live_demo}")
    if cfg.private_key_pem:
        from .signing import pem_header
        print(f"key_pem_header={pem_header(cfg.private_key_pem)} "
              f"(framing only; never the key material)")
    if not cfg.has_credentials:
        print("RESULT: NO_CREDENTIALS — set KALSHI_KEY_ID and KALSHI_PRIVATE_KEY "
              "(GitHub Actions secrets). Read-only check cannot run; this is expected "
              "before secrets are configured and is NOT an error in the system design.")
        return 2
    try:
        client = KalshiDemoClient(cfg)
        result = client.auth_check()
    except Exception as exc:
        print(f"RESULT: AUTH_OR_API_ERROR — {type(exc).__name__}: {exc}")
        return 1
    print("RESULT: AUTHENTICATED (read-only check passed)")
    print(json.dumps(result, indent=2, default=str)[:4000])
    return 0


if __name__ == "__main__":
    sys.exit(main())

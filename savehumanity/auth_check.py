"""Read-only Kalshi demo authentication check (safe first run).

Usage (locally or in GitHub Actions with secrets set):
    KALSHI_KEY_ID=... KALSHI_PRIVATE_KEY='-----BEGIN PRIVATE KEY-----...' \
        python3 -m savehumanity.auth_check

Makes ONLY GET calls: /exchange/status (read host) + signed
/portfolio/balance. No orders are ever placed by this module.
Exit code 0 = authenticated; 2 = no credentials; 1 = API/auth error.

Canonical path used by workflows is ``python -m savehumanity.pipeline
--mode auth-check``; this module is the lightweight standalone equivalent
(session sh73ffd36c rewrote it: it previously imported KalshiConfig /
KalshiDemoClient names that did not exist in the canonical modules, so the
standalone entry point crashed on import).
"""
from __future__ import annotations

import json
import os
import sys


def main() -> int:
    # Best-effort secret scrubbing: strip any accidentally-logged credential
    # before it can reach cycle.log / dashboard_data.json. Guarded so auth
    # check still runs if this module is absent. (session arena/59406df1)
    try:
        from .credentials__59406df1 import install_redaction
        install_redaction()
    except Exception:
        pass

    from .config import KALSHI_DEMO_READ_BASE_URLS, KALSHI_DEMO_TRADE_BASE_URLS
    key_id = os.environ.get("KALSHI_KEY_ID", "")
    pem = os.environ.get("KALSHI_PRIVATE_KEY", "")
    print(f"demo_trade_base={KALSHI_DEMO_TRADE_BASE_URLS[0]}")
    print(f"demo_read_base={KALSHI_DEMO_READ_BASE_URLS[0]}")
    print(f"has_key_id={bool(key_id)} has_private_key={bool(pem)}")
    if not key_id or not pem:
        print("RESULT: NO_CREDENTIALS — set KALSHI_KEY_ID and KALSHI_PRIVATE_KEY "
              "(GitHub Actions secrets). Read-only check cannot run; this is expected "
              "before secrets are configured and is NOT an error in the system design.")
        return 2
    try:
        from .kalshi_client import KalshiClient
        from .signing import pem_header
        print(f"key_pem_header={pem_header(pem)} (framing only; never the key material)")
        client = KalshiClient(key_id=key_id, private_key_pem=pem)
        status = client.exchange_status()          # read host, unsigned
        bal = client.get_balance()                 # signed proof of auth
        result = {"authenticated": True, "exchange_status": status, "balance": bal,
                  "trade_base": client.base_url, "read_base": client.read_base_url}
    except Exception as exc:
        print(f"RESULT: AUTH_OR_API_ERROR — {type(exc).__name__}: {exc}")
        return 1
    print("RESULT: AUTHENTICATED (read-only check passed)")
    print(json.dumps(result, indent=2, default=str)[:4000])
    return 0


if __name__ == "__main__":
    sys.exit(main())

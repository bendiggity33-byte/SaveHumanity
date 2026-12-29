"""Read-only Kalshi demo authentication check (safe first run).

Usage (locally or in GitHub Actions with secrets set):
    KALSHI_KEY_ID=... KALSHI_PRIVATE_KEY='-----BEGIN PRIVATE KEY-----...' \
        python3 -m savehumanity.auth_check

Makes ONLY two GET calls, both routed to the demo READ host by
``KalshiClient`` (the trading host refuses demo GETs since 2026-12-28):
unsigned ``GET /exchange/status`` reachable probe, then signed
``GET /portfolio/balance``. No orders are ever placed by this module.
Exit code 0 = authenticated; 2 = no credentials; 1 = API/auth error
(details printed, nothing retried beyond the client's GET backoff).

History: this module previously imported ``KalshiConfig`` /
``KalshiDemoClient`` names that do not exist in the canonical package, so
every workflow invoking it failed at import (tolerated with ``|| true``).
Fixed in session shf41d53bd (#294) to use the canonical ``KalshiClient``.
"""
from __future__ import annotations

import os
import sys

from .config import KALSHI_DEMO_BASE_URLS
from .kalshi_client import KalshiClient, KalshiError


def _configured_base_url() -> str:
    """Optional KALSHI_DEMO_BASE_URL override (any allow-listed demo host;
    KalshiClient derives the read host for these GETs). Default: read host."""
    return os.environ.get("KALSHI_DEMO_BASE_URL") or KALSHI_DEMO_BASE_URLS[0]


def main() -> int:
    key_id = os.environ.get("KALSHI_KEY_ID", "")
    pem = os.environ.get("KALSHI_PRIVATE_KEY", "")
    try:
        client = KalshiClient(key_id=key_id or None,
                              private_key_pem=pem or None,
                              base_url=_configured_base_url())
    except KalshiError as exc:
        print(f"RESULT: CONFIG_ERROR — {exc}")
        return 1
    print(f"demo_configured_base={client.base_url}")
    print(f"demo_read_base={client.read_base_url} (GETs)")
    print(f"demo_trading_base={client.trading_base_url} (writes; unused here)")
    if not (key_id and pem):
        print("RESULT: NO_CREDENTIALS — set KALSHI_KEY_ID and KALSHI_PRIVATE_KEY "
              "(GitHub Actions secrets). Read-only check cannot run; this is expected "
              "before secrets are configured and is NOT an error in the system design.")
        return 2
    try:
        status = client.exchange_status()
        print(f"exchange_status={status}")
        result = client.auth_check()  # signed GET /portfolio/balance only
    except KalshiError as exc:
        print(f"RESULT: AUTH_OR_API_ERROR — {type(exc).__name__}: {exc} "
              f"(status={getattr(exc, 'status', None)})")
        return 1
    except Exception as exc:  # unparseable key etc.: fail closed, never trade
        print(f"RESULT: AUTH_OR_API_ERROR — {type(exc).__name__}: {exc}")
        return 1
    print("RESULT: AUTHENTICATED (read-only check passed)")
    print(f"balance_keys={sorted(result.get('balance', {}).keys())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

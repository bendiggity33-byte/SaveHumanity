"""READ-ONLY Kalshi demo authentication check. Never places orders.

UID: auth_check__shd62a83eb3c927277
Run FIRST in the auth workflow with GitHub secrets KALSHI_KEY_ID /
KALSHI_PRIVATE_KEY. Writes a timestamped log; exits 0 on success, 2 if keys
are absent (so Actions shows the missing-secret failure clearly, and other
workflows continue independently).
"""
from __future__ import annotations
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kalshi_client__sh3540e5294dff36ee import KalshiDemoClient

def main():
    log = {"check": "kalshi_demo_readonly_auth", "demo_only": True,
           "base": os.environ.get("KALSHI_BASE", "(default demo)"),
           "read_base": os.environ.get("KALSHI_DEMO_READ_BASE_URL")
           or os.environ.get("KALSHI_READ_BASE", "https://external-api-read.demo.kalshi.co/trade-api/v2")}
    if not os.environ.get("KALSHI_KEY_ID") or not os.environ.get("KALSHI_PRIVATE_KEY"):
        log.update({"status": "SKIPPED_MISSING_SECRETS",
                    "detail": "Set KALSHI_KEY_ID and KALSHI_PRIVATE_KEY as GitHub Actions secrets (demo account, Ed25519 or RSA key)."})
        print(json.dumps(log, indent=2))
        return 2
    c = KalshiDemoClient()
    try:
        bal = c.get_balance()
        log.update({"status": "OK", "balance_response_keys": sorted(bal.keys()),
                    "balance_usd": bal.get("balance") or bal.get("balance_dollars"),
                    "note": "Read-only check only: GET /portfolio/balance. No orders were placed."})
        rc = 0
    except Exception as e:
        log.update({"status": "FAILED", "error": str(e)[:500],
                    "hint": "Check key type (Ed25519 vs RSA), that this is the DEMO account key, and clock sync for the timestamp signature."})
        rc = 1
    print(json.dumps(log, indent=2))
    os.makedirs("reports", exist_ok=True)
    with open("reports/kalshi_auth_check_latest.json", "w") as f: json.dump(log, f, indent=2)
    return rc

if __name__ == "__main__":
    raise SystemExit(main())

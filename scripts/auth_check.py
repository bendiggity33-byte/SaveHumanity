#!/usr/bin/env python3
"""Read-only Kalshi DEMO authentication check. FIRST step before any trading workflow.
Uses GET /portfolio/balance on the demo read host only. Exit 0 if (a) credentials configured and
balance responds OK, or (b) credentials absent (clearly reported — pipeline continues offline).
Exit 2 only when credentials ARE present but auth fails (real misconfiguration)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from savehumanity.kalshi_client import KalshiDemoClient

def main() -> int:
    cl = KalshiDemoClient()
    if not cl.configured:
        print(json.dumps({"configured": False, "ok": False,
            "detail": "KALSHI_KEY_ID / KALSHI_PRIVATE_KEY not set in this environment. "
                      "In GitHub Actions set repo secrets with those names (demo Ed25519 key). Continuing without demo orders."}))
        return 0
    ok, data, meta = cl.auth_check()
    print(json.dumps({"configured": True, "ok": ok, "balance_cents": data.get("balance") if ok else None,
                      "status": meta.get("status"), "error": meta.get("error"), "url": meta.get("url")}, indent=2))
    return 0 if ok else 2

if __name__ == "__main__": raise SystemExit(main())

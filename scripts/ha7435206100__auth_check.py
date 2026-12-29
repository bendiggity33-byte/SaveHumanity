#!/usr/bin/env python3
"""READ-ONLY Kalshi demo authentication check.

Runs first, before any trading, in every scheduled workflow. It never
places, amends or cancels an order. If credentials are missing it exits 0
with status=simulated so the rest of the pipeline still runs.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from h3ddd1ed648b__config import KALSHI_DEMO_READ_REST_BASE, data_path  # noqa: E402
from h265218fff19__kalshi_client import KalshiDemoClient  # noqa: E402


def main() -> int:
    key_id = os.environ.get("KALSHI_KEY_ID", "")
    pem = os.environ.get("KALSHI_PRIVATE_KEY", "")
    report = {
        # This script is GET-only.  Report the read destination rather than
        # the legacy mutation anchor; no key identifier or material is logged.
        "base_url": KALSHI_DEMO_READ_REST_BASE,
        "read_base": KALSHI_DEMO_READ_REST_BASE,
        "demo_only": True,
        "credentials_present": bool(key_id and pem),
        "key_material_logged": False,
    }
    try:
        client = KalshiDemoClient()
        report["base_url"] = client.read_base_url
        report["read_base"] = client.read_base_url
        report["write_base"] = client.base_url
    except Exception as exc:  # malformed key, non-demo host, etc.
        report.update({"authenticated": False, "simulated": True, "error": str(exc)})
        print(json.dumps(report, indent=2))
        return 0

    if client.simulated:
        report.update({
            "authenticated": False,
            "simulated": True,
            "message": "No credentials in this runtime; running in labelled simulated mode.",
        })
    else:
        check = client.auth_check()
        report.update({
            "authenticated": bool(check.get("authenticated")),
            "simulated": False,
            "balance_response_keys": sorted((check.get("balance") or {}).keys()),
            "positions_response_keys": sorted((check.get("positions") or {}).keys()),
        })
    from h3ddd1ed648b__config import DATA_DIR

    hist = DATA_DIR / "h5e0c1b8a742__auth_checks.json"
    prev = json.loads(hist.read_text()) if hist.exists() else {"checks": []}
    prev["checks"].append(report)
    prev["checks"] = prev["checks"][-200:]
    hist.write_text(json.dumps(prev, indent=2, default=str))
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

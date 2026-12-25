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

from h3ddd1ed648b__config import KALSHI_DEMO_REST_BASE, data_path  # noqa: E402
from h265218fff19__kalshi_client import KalshiDemoClient  # noqa: E402


def main() -> int:
    key_id = os.environ.get("KALSHI_KEY_ID", "")
    pem = os.environ.get("KALSHI_PRIVATE_KEY", "")
    report = {
        "base_url": KALSHI_DEMO_REST_BASE,
        "demo_only": True,
        "key_id_present": bool(key_id),
        "private_key_present": bool(pem),
        "key_id_suffix": key_id[-4:] if key_id else None,
    }
    try:
        client = KalshiDemoClient()
    except Exception as exc:  # malformed key, non-demo host, etc.
        report.update({"authenticated": False, "simulated": True, "error": str(exc)})
        print(json.dumps(report, indent=2))
        return 0

    if not client.simulated:
        try:
            from cryptography.hazmat.primitives import serialization

            serialization.load_pem_private_key(client.private_key_pem.encode(), password=None)
            report["private_key_parses"] = True
        except Exception as exc:
            report["private_key_parses"] = False
            report["private_key_error"] = f"{type(exc).__name__}: {exc}"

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

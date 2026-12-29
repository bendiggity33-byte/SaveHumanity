#!/usr/bin/env python3
"""READ-ONLY Kalshi DEMO authentication check using the canonical client.

This compatibility script preserves the historical JSON/history output while
routing through ``savehumanity.pipeline``.  The old ``src/h265...`` client used
the retired dedicated REST host for GETs; delegating here prevents that path
from bypassing the December 2026 read-host migration.  No orders are placed.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from savehumanity.config import KALSHI_DEMO_READ_BASE_URLS  # noqa: E402
from savehumanity.pipeline import run_pipeline  # noqa: E402


def main() -> int:
    key_id = os.environ.get("KALSHI_KEY_ID", "")
    pem = os.environ.get("KALSHI_PRIVATE_KEY", "")
    report = {
        "base_url": KALSHI_DEMO_READ_BASE_URLS[0],
        "demo_only": True,
        "key_id_present": bool(key_id),
        "private_key_present": bool(pem),
        "key_id_suffix": key_id[-4:] if key_id else None,
    }
    try:
        result = run_pipeline(mode="auth-check", db_path=ROOT / "data" / "savehumanity.db")
        authenticated = result.get("authenticated") is True
        report.update({
            "authenticated": authenticated,
            "simulated": not authenticated,
            "errors": result.get("errors") or ([] if authenticated else [result.get("error", "auth check failed")]),
            "balance_response_keys": sorted((result.get("balance") or {}).keys()),
            # The canonical auth check intentionally performs only balance;
            # retain the old field without claiming a positions request.
            "positions_response_keys": [],
        })
    except Exception as exc:  # malformed key, non-demo host, transport, etc.
        report.update({"authenticated": False, "simulated": True,
                       "error": f"{type(exc).__name__}: {exc}"})
    hist = ROOT / "data" / "h5e0c1b8a742__auth_checks.json"
    try:
        prev = json.loads(hist.read_text()) if hist.exists() else {"checks": []}
        prev["checks"].append(report)
        prev["checks"] = prev["checks"][-200:]
        hist.write_text(json.dumps(prev, indent=2, default=str) + "\n")
    except Exception as exc:
        report["history_error"] = f"{type(exc).__name__}: {exc}"
    print(json.dumps(report, indent=2, default=str))
    # Preserve the historical best-effort workflow behavior: a failed auth
    # check is reported, not converted into a fabricated successful trade run.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

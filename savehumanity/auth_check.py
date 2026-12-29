"""Compatibility entry point for the canonical READ-ONLY Kalshi DEMO check.

Historically this module imported classes from an older, removed client API.
It now delegates to the canonical pipeline so every caller gets the same
read/write host routing, Ed25519 signing, provenance logging, and demo-only
safety boundary.  It never places an order.

Usage (locally or in GitHub Actions with secrets set)::

    python -m savehumanity.auth_check

Exit code 0 means the signed read-only balance check succeeded.  Missing
credentials or an API/network failure returns non-zero and is logged; callers
that want best-effort research can continue after that status.
"""
from __future__ import annotations

import json

from .pipeline import run_pipeline


def main() -> int:
    result = run_pipeline(mode="auth-check")
    # The pipeline includes the balance payload for compatibility with older
    # callers.  It is account data, not a credential; do not print key material.
    print(json.dumps(result, indent=2, default=str))
    return 0 if result.get("authenticated") is True else 2


if __name__ == "__main__":
    raise SystemExit(main())

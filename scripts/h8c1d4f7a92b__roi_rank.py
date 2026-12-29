#!/usr/bin/env python3
"""One-command entry point for the simple ROI ranking (session arena/214a4f89).

Wraps :mod:`savehumanity.signal_roi` so the whole pipeline can be reproduced
without remembering module paths::

    python3 scripts/h8c1d4f7a92b__roi_rank.py              # write report + JSON
    python3 scripts/h8c1d4f7a92b__roi_rank.py --verify     # reproduce & compare
    python3 scripts/h8c1d4f7a92b__roi_rank.py --print      # markdown to stdout

Exit codes: 0 success, 1 reproduction mismatch, 2 usage/IO error.
Read-only on the canonical DB. No network, no credentials.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from savehumanity.signal_roi import main  # noqa: E402

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except FileNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2)

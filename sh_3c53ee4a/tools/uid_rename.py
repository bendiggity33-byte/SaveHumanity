"""Windows-safe unique-ID rename utility (session arena-3c53ee4a).

Usage:
  python tools/uid_rename.py --dry-run   # show what would be renamed
  python tools/uid_rename.py --apply     # rename generated artifacts in-place

Policy (see savehumanity/canonical.py): source files keep stable names
(imports/links must not break); every generated artifact and every file's
recorded identity uses <slug>__sh3c53ee4a-<sha256[:16]>.<ext>. This tool
renames files under reports/, data/runtime/, data/official/, data/injuries/
only — never source code, workflows, or site HTML.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

PACK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACK))
from savehumanity.canonical import uid_filename  # noqa: E402

TARGET_DIRS = ["reports", "data/runtime", "data/official", "data/injuries"]


def candidates() -> list[Path]:
    out = []
    for d in TARGET_DIRS:
        base = PACK / d
        if base.exists():
            out += [p for p in base.rglob("*") if p.is_file() and "__sh3c53ee4a-" not in p.name
                    and p.suffix != ".db"]
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    for p in candidates():
        new_name = uid_filename(p.stem, p.read_bytes(), p.suffix.lstrip("."))
        print(f"{p.relative_to(PACK)} -> {new_name}")
        if args.apply:
            p.rename(p.with_name(new_name))
    return 0


if __name__ == "__main__":
    sys.exit(main())

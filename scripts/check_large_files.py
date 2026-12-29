"""Fail when a NEW tracked file exceeds the size budget.

The repo carries large generated data (price history, the ledger DB) because
GitHub Actions cycles commit results back to the branch. That history is
already written and hash-pinned by frozen artifacts, so this guard does NOT
try to shrink it (that needs an owner-approved Git LFS / external-storage
migration with a history rewrite — see docs/REPO_MAP.md). It only stops the
tree getting worse: any tracked file over the budget that is not on the
legacy allowlist below fails CI.

    python3 scripts/check_large_files.py            # enforce (CI)
    python3 scripts/check_large_files.py --list     # show offenders + allowlist
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 10_000_000  # 10 MB per tracked file

# Tracked files already over budget when this guard landed (2026-12-29).
# data/savehumanity.db is tracked ON PURPOSE: it carries the tamper-evident
# ledger and price-time series between Actions runs (see .gitignore).
# Removing an entry requires actually shrinking/removing that file.
LEGACY_ALLOWLIST = {
    "data/sh8b3f2a9c_8753329b_time_price.jsonl",
    "state/price-series__sh-98fac96a54f6fae7.jsonl",
    "data/savehumanity.db",
    "docs/data/dashboard_latest.json",
    "docs/data/7ce5fec3d3f18b67__dashboard.json",
    "data/LEDGER.jsonl",
    "data/sh_c57367ad_trades.jsonl",
    "data/prices/price_time_snapshots.jsonl",
}


def tracked_files(root: Path = ROOT) -> list[Path]:
    try:
        out = subprocess.run(
            ["git", "ls-files"], cwd=root, capture_output=True, text=True,
            timeout=120, check=True,
        ).stdout
        return [root / line for line in out.splitlines() if line]
    except Exception as exc:  # pragma: no cover - exercised only w/o git
        raise SystemExit(f"check_large_files requires git: {exc}") from exc


def find_large(
    files: list[Path],
    root: Path = ROOT,
    allowlist: set[str] | None = None,
    max_bytes: int = MAX_BYTES,
) -> list[tuple[str, int]]:
    """(repo-relative path, size) for files over budget and not allowlisted."""
    allowlist = LEGACY_ALLOWLIST if allowlist is None else allowlist
    offenders: list[tuple[str, int]] = []
    for path in files:
        try:
            shown = path.relative_to(root).as_posix()
        except ValueError:
            shown = path.as_posix()
        if shown in allowlist:
            continue
        try:
            size = path.stat().st_size
        except OSError:
            continue
        if size > max_bytes:
            offenders.append((shown, size))
    return sorted(offenders)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    files = tracked_files()
    offenders = find_large(files)
    if "--list" in argv:
        for path in sorted(LEGACY_ALLOWLIST):
            p = ROOT / path
            size = p.stat().st_size if p.exists() else 0
            print(f"allowlisted (legacy): {size:>12,}  {path}")
        for shown, size in offenders:
            print(f"over budget:          {size:>12,}  {shown}")
    print(
        f"large-file scan: {len(files)} tracked files, "
        f"budget {MAX_BYTES:,} bytes, {len(offenders)} new offender(s)"
    )
    if offenders:
        print("FAIL: new tracked file(s) over budget. Store bulk data "
              "outside git (artefacts/LFS/external storage) — see "
              "docs/REPO_MAP.md. Do not raise the budget to silence this.")
        return 1
    print("OK: no new oversized tracked files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

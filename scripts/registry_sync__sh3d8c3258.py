#!/usr/bin/env python3
"""Sync ``file_registry.json`` entries for a path scope — without rewriting the world.

Session arena/3d8c3258-savehumanity. The registry integrity tests compare only
hand-maintained code (``savehumanity/``, ``src/``, ``scripts/``, ``tests/``,
``.github/``, ``config/``); runtime outputs under ``data/``, ``reports/`` and
``docs/`` are rewritten every few minutes by scheduled bots and are only
guaranteed at commit time. Before this script the only way to satisfy the tests
was ``write_registry(Path('.'))`` — a full 2,600-entry rewrite of an 800 KB file,
which means:

* every agent rewrote every drifted runtime path, so two agents' registry
  commits conflicted on ~200 unrelated lines each;
* the diff buried the reviewer's actual change;
* the file went stale again within 15 minutes anyway.

This script touches only the entries inside the requested scope, so a session
that edits three workflows commits three registry lines. Everything outside the
scope is preserved byte for byte.

Usage::

    python3 scripts/registry_sync__sh3d8c3258.py           # dry run
    python3 scripts/registry_sync__sh3d8c3258.py --apply
    python3 scripts/registry_sync__sh3d8c3258.py --check   # CI / pre-push gate
    python3 scripts/registry_sync__sh3d8c3258.py --apply --scope reports/

Exit codes: 0 in sync (or written), 1 drift with ``--check``, 3 registry unreadable.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Iterable, Sequence

REPO_ROOT = Path(__file__).resolve().parents[1]
REGISTRY = REPO_ROOT / "file_registry.json"
if str(REPO_ROOT) not in sys.path:                 # allow `python3 scripts/...`
    sys.path.insert(0, str(REPO_ROOT))

# Mirrors the scope the integrity tests enforce (see tests/h9c4e2a7b803__*).
DEFAULT_SCOPE: tuple[str, ...] = (
    "savehumanity/", "src/", "scripts/", "tests/", ".github/", "config/",
)
SKIP_DIRS = frozenset({".git", "__pycache__", ".pytest_cache", ".mypy_cache",
                       ".tox", ".venv", "node_modules", ".ruff_cache"})


def _record(path: Path, root: Path) -> dict:
    from savehumanity.ids import file_record          # repo module, imported lazily

    rel = path.relative_to(root).as_posix()
    rec = file_record(path, logical_name=rel)
    rec["path"] = rel
    return rec


def _in_scope(rel: str, scope: Iterable[str]) -> bool:
    return any(rel.startswith(prefix) for prefix in scope)


def current_scope_entries(scope: Sequence[str],
                          root: Path = REPO_ROOT) -> dict[str, dict]:
    """Registry-shaped records for every on-disk file inside ``scope``."""
    found: dict[str, dict] = {}
    for prefix in scope:
        base = root / prefix.rstrip("/")
        if not base.exists():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(root).as_posix()
            if set(path.relative_to(root).parts) & SKIP_DIRS:
                continue
            if path.name == "file_registry.json":
                continue
            if not _in_scope(rel, [prefix]):
                continue
            found[rel] = _record(path, root)
    return found


def plan(scope: Sequence[str] = DEFAULT_SCOPE,
         root: Path | None = None) -> dict:
    """Return {'added', 'updated', 'removed', 'registry', 'entries'}."""
    root = REPO_ROOT if root is None else root
    registry_path = root / "file_registry.json"
    data = json.loads(registry_path.read_text(encoding="utf-8"))
    existing = {rec["path"]: rec for rec in data["files"]}
    fresh = current_scope_entries(scope, root)

    added = sorted(p for p in fresh if p not in existing)
    updated = sorted(p for p in fresh
                     if p in existing and existing[p].get("sha256") != fresh[p]["sha256"])
    removed = sorted(p for p in existing
                     if _in_scope(p, scope) and p not in fresh)
    return {"added": added, "updated": updated, "removed": removed,
            "registry": data, "entries": fresh, "root": root}


def apply_plan(result: dict, registry_path: Path | None = None) -> dict:
    data = result["registry"]
    existing = {rec["path"]: rec for rec in data["files"]}
    for rel in result["removed"]:
        existing.pop(rel, None)
    existing.update(result["entries"])
    data["files"] = [existing[p] for p in sorted(existing)]
    data["count"] = len(data["files"])
    # Collisions are a whole-tree property; this scoped tool cannot see other
    # scopes, so an existing collision list is preserved rather than zeroed.
    dest = registry_path or Path(result["root"]) / "file_registry.json"
    dest.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return data


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--apply", action="store_true", help="write the registry")
    parser.add_argument("--check", action="store_true",
                        help="exit 1 if the scoped entries are stale")
    parser.add_argument("--scope", nargs="+", default=list(DEFAULT_SCOPE),
                        help=f"path prefixes (default: {' '.join(DEFAULT_SCOPE)})")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    try:
        result = plan(tuple(args.scope))
    except (OSError, json.JSONDecodeError, KeyError) as exc:
        print(f"registry_sync: cannot read registry: {exc}", file=sys.stderr)
        return 3

    added, updated, removed = result["added"], result["updated"], result["removed"]
    stale = bool(added or updated or removed)

    if args.json:
        print(json.dumps({"added": added, "updated": updated, "removed": removed},
                         indent=2))
    else:
        for rel in added:
            print(f"add     {rel}")
        for rel in updated:
            print(f"update  {rel}")
        for rel in removed:
            print(f"remove  {rel}")
        if not stale:
            print(f"registry in sync for scope: {' '.join(args.scope)}")
        else:
            print(f"\n{len(added)} added, {len(updated)} updated, "
                  f"{len(removed)} removed in scope {' '.join(args.scope)}")

    if args.check:
        return 1 if stale else 0
    if not args.apply:
        if stale and not args.json:
            print("dry run — re-run with --apply to write")
        return 0

    apply_plan(result)
    if not args.json:
        print("registry updated")
    return 0


if __name__ == "__main__":                                  # pragma: no cover
    raise SystemExit(main())

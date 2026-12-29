#!/usr/bin/env python3
"""Add a ``concurrency:`` group to workflow files that write without one.

Session arena/3d8c3258-savehumanity. The audit
(``scripts/repo_health__sh3d8c3258.py``) found workflows holding
``permissions: contents: write`` with no ``concurrency:`` block. Two such jobs
running at once push to ``main``, one loses the race, and the losing run either
fails or force-pushes over the other's artifacts. That is the mechanism behind
the repo's push-race incidents (#71, #297) — not a conspiracy, just arithmetic
with ~2,000 scheduled runs a day.

Why a script instead of a bulk edit: every workflow here belongs to a session
that may still be editing it. The integration owner runs this once, reviews the
diff, and commits it in a single change; a per-session agent should not silently
rewrite 21 other sessions' files.

The rewrite is deliberately dumb and safe:

* it only *appends* a top-level ``concurrency:`` block at end of file, which is
  valid YAML regardless of where the file's last job ended;
* it does nothing to a file that already has a top-level ``concurrency:``;
* it does nothing to a file without ``contents: write`` (read-only jobs cannot
  race on a push);
* ``--check`` exits 1 if any file still needs the block, for CI;
* ``--apply`` writes, ``--json`` prints a machine-readable plan.

Usage::

    python3 scripts/add_workflow_concurrency__sh3d8c3258.py            # dry run
    python3 scripts/add_workflow_concurrency__sh3d8c3258.py --apply
    python3 scripts/add_workflow_concurrency__sh3d8c3258.py --check    # CI gate
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path(__file__).resolve().parents[1]
WORKFLOW_DIR = REPO_ROOT / ".github" / "workflows"

WRITES = re.compile(r"^\s*contents:\s*write\b", re.M)
TOP_LEVEL_CONCURRENCY = re.compile(r"^concurrency:", re.M)
NAME_LINE = re.compile(r"^name:\s*(.+?)\s*$", re.M)


def group_name(path: Path, text: str) -> str:
    """A stable, filesystem-safe concurrency group derived from the filename.

    The filename is already unique per workflow, so it is the least surprising
    key: two runs of *this* workflow serialize, and runs of a different workflow
    are untouched.
    """
    stem = path.name
    lower = stem.lower()
    for suffix in (".yaml", ".yml"):
        if lower.endswith(suffix):
            stem = stem[: -len(suffix)]
            break
    slug = re.sub(r"[^A-Za-z0-9._-]+", "-", stem).strip("-").lower()
    return f"{slug or 'workflow'}-write"


def needs_block(path: Path, text: str) -> bool:
    return bool(WRITES.search(text)) and not TOP_LEVEL_CONCURRENCY.search(text)


def block_for(path: Path, text: str) -> str:
    name = group_name(path, text)
    return (
        "\n# --- added by scripts/add_workflow_concurrency__sh3d8c3258.py ---\n"
        "# This workflow can push (permissions: contents: write) and had no\n"
        "# concurrency group, so two runs could race on main. Serialize them.\n"
        "concurrency:\n"
        f"  group: {name}\n"
        "  cancel-in-progress: false\n"
    )


def patched_text(path: Path, text: str) -> str:
    """Return ``text`` with a concurrency block, or unchanged if not needed."""
    if not needs_block(path, text):
        return text
    if text and not text.endswith("\n"):
        text += "\n"
    return text + block_for(path, text)


def display(path: Path) -> str:
    """Repo-relative when possible, absolute otherwise (tests use temp dirs)."""
    try:
        return str(path.relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


def plan(workflow_dir: Path = WORKFLOW_DIR) -> list[dict]:
    items: list[dict] = []
    for path in sorted(workflow_dir.glob("*.y*ml")):
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:                              # pragma: no cover
            items.append({"path": display(path), "action": "unreadable",
                          "error": str(exc)})
            continue
        if needs_block(path, text):
            items.append({
                "path": display(path),
                "file": path,
                "action": "add",
                "group": group_name(path, text),
            })
        elif TOP_LEVEL_CONCURRENCY.search(text) and WRITES.search(text):
            items.append({"path": display(path), "file": path,
                          "action": "already-protected"})
    return items


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--apply", action="store_true", help="write the changes")
    parser.add_argument("--check", action="store_true",
                        help="exit 1 if any writing workflow lacks concurrency")
    parser.add_argument("--json", action="store_true", help="print the plan as JSON")
    parser.add_argument("--dir", default=str(WORKFLOW_DIR), help="workflow directory")
    args = parser.parse_args(argv)

    workflow_dir = Path(args.dir)
    if not workflow_dir.is_dir():
        print(f"no workflow directory at {workflow_dir}", file=sys.stderr)
        return 3

    items = plan(workflow_dir)
    todo = [i for i in items if i["action"] == "add"]

    if args.json:
        printable = [{k: v for k, v in i.items() if k != "file"} for i in todo]
        print(json.dumps({"todo": printable, "counts": {
            "add": len(todo),
            "already_protected": sum(1 for i in items if i["action"] == "already-protected"),
        }}, indent=2))
    else:
        for item in todo:
            print(f"add  concurrency group {item['group']!r} -> {item['path']}")
        print(f"\n{len(todo)} writing workflow(s) without concurrency; "
              f"{sum(1 for i in items if i['action'] == 'already-protected')} already protected")

    if args.check:
        return 1 if todo else 0

    if not args.apply:
        if not args.json:
            print("dry run — re-run with --apply to write")
        return 0

    for item in todo:
        path: Path = item["file"]
        path.write_text(patched_text(path, path.read_text(encoding="utf-8")),
                        encoding="utf-8")
    if not args.json:
        print(f"wrote {len(todo)} file(s)")
    return 0


if __name__ == "__main__":                                  # pragma: no cover
    raise SystemExit(main())

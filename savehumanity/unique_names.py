"""Unique, collision-proof, Windows-safe file identifiers.

Every *content* artifact produced by this project (reports, data files,
snapshots, PDFs) is named::

    <16-hex-sha256-prefix>__<sanitised-original-name>.<ext>

e.g. ``3f9a1c0e77b24d10__TRADE_ANALYSIS_REPORT.md``. The prefix is the first
16 hex chars of ``sha256("SaveHumanity:<relative-path>")`` — a truncated
hash in the spirit of the request, restricted to ``[0-9a-f]`` so it is safe
on Windows (no ``<>:"/\\|?*``, no trailing dots/spaces, no reserved names)
and it makes accidental collisions with parallel projects vanishingly
unlikely. Code entry-points that *must* keep stable names for the tools
that load them (``index.html`` for GitHub Pages, ``*.yml`` workflow files
discovered by GitHub Actions, ``__init__.py``, ``requirements.txt``) keep
conventional names; their UID + content hash are still recorded in the
central registry (``data/<uid>__FILE_REGISTRY.json``) so *every* file in
the repo has a unique identifier. ``rename_file()`` applies the scheme to
any single file on demand; see LIMITATIONS log for the rationale.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
_UNSAFE = re.compile(r"[^A-Za-z0-9._-]+")


def uid_for(rel_path: str) -> str:
    """Stable 16-hex identifier for a project-relative path."""
    normalised = rel_path.replace("\\", "/").lstrip("./")
    return hashlib.sha256(f"SaveHumanity:{normalised}".encode("utf-8")).hexdigest()[:16]


def sanitise(name: str) -> str:
    stem = _UNSAFE.sub("_", Path(name).stem).strip("._") or "artifact"
    suffix = Path(name).suffix.lower()
    if suffix and not re.fullmatch(r"\.[a-z0-9]{1,10}", suffix):
        suffix = ".txt"
    # Windows reserved device names: prefix protects leading stem.
    return f"{stem}{suffix}"


def unique_name(rel_path: str) -> str:
    """Windows-safe unique filename for *rel_path* (basename only)."""
    base = Path(rel_path).name
    return f"{uid_for(rel_path)}__{sanitise(base)}"


def content_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_registry(root: Path = PROJECT_ROOT,
                   exclude_dirs: frozenset[str] = frozenset({".git", "__pycache__", ".venv"})) -> dict:
    """Map every tracked-ish file to its UID, unique name and content hash."""
    entries = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if any(part in exclude_dirs for part in path.relative_to(root).parts):
            continue
        if rel.startswith(".git/"):
            continue
        entries.append({
            "path": rel,
            "uid": uid_for(rel),
            "unique_name": unique_name(rel),
            "sha256": content_sha256(path),
            "bytes": path.stat().st_size,
        })
    return {"project": "SaveHumanity", "scheme": "sha256(path)[:16]__sanitised-name",
            "file_count": len(entries), "files": entries}


def write_registry(root: Path = PROJECT_ROOT) -> Path:
    data_dir = root / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    registry = build_registry(root)
    out = data_dir / unique_name("data/FILE_REGISTRY.json")
    out.write_text(json.dumps(registry, indent=2) + "\n", encoding="utf-8")
    return out


def rename_file(path: Path, root: Path = PROJECT_ROOT) -> Path:
    """Rename *path* in place to its unique name; refuse if target exists."""
    rel = path.relative_to(root).as_posix() if path.is_relative_to(root) else path.as_posix()
    target = path.with_name(unique_name(rel))
    if target.exists():
        raise FileExistsError(f"Unique-name target already exists: {target}")
    path.rename(target)
    return target


if __name__ == "__main__":  # pragma: no cover - manual CLI
    action = sys.argv[1] if len(sys.argv) > 1 else "registry"
    if action == "registry":
        print(write_registry())
    elif action == "rename" and len(sys.argv) == 3:
        print(rename_file(Path(sys.argv[2])))
    else:
        print(__doc__)

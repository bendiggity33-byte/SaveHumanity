"""Unique, Windows-safe file naming + content addressing.

Convention for every *generated* artifact (data snapshots, exports, report
snapshots):

    <logical-slug>__sh-<first16hex-of-sha256(payload)>.<ext>

- ``sh-`` namespace + 16 hex chars (64 bits) of SHA-256 makes collisions with
  parallel projects / parallel agents practically impossible for this
  project's scale, while staying short.
- Windows safety is *validated*, not assumed: illegal characters
  ``< > : " / \\ | ? *``, trailing dots/spaces, reserved device names
  (CON, PRN, AUX, NUL, COM1..9, LPT1..9) and over-long paths are rejected.
- Source-code files keep importable module names (renaming .py files would
  break imports and GitHub links); instead every tracked file is registered
  in ``file_registry.json`` with its full SHA-256, so any file in the repo
  is content-addressed and collision-checked. ``scripts/rename_with_hash.py``
  performs a physical rename + registry update for artifacts that need it.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ILLEGAL_CHARS = set('<>:"/\\|?*')
RESERVED_STEMS = (
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{i}" for i in range(1, 10)}
    | {f"LPT{i}" for i in range(1, 10)}
)
MAX_PATH_CHARS = 240  # stay safely under Windows' 260-char path limit
MAX_STEM_CHARS = 100


def sha256_hex(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def slugify(text: str) -> str:
    s = re.sub(r"[^A-Za-z0-9._-]+", "-", text.strip()).strip("-._")
    return (s or "item")[:60]


def unique_filename(logical_name: str, payload: bytes, ext: str) -> str:
    """Return a Windows-safe, content-addressed filename for an artifact."""
    ext = ext.lower().lstrip(".")
    if not re.fullmatch(r"[a-z0-9]{1,10}", ext):
        raise ValueError(f"unsafe extension: {ext!r}")
    stem = f"{slugify(logical_name)}__sh-{sha256_hex(payload)[:16]}"
    name = f"{stem}.{ext}"
    validate_windows_safe(name)
    return name


def validate_windows_safe(filename: str) -> None:
    if not filename or filename != filename.strip():
        raise ValueError("filename empty or has leading/trailing whitespace")
    if filename.endswith(".") or filename.endswith(" "):
        raise ValueError("filename must not end with a dot or space (Windows)")
    bad = ILLEGAL_CHARS & set(filename)
    if bad:
        raise ValueError(f"filename contains Windows-illegal characters: {sorted(bad)}")
    stem = filename.split(".")[0].upper()
    if stem in RESERVED_STEMS:
        raise ValueError(f"filename stem {stem!r} is a reserved Windows device name")
    if len(filename) > MAX_STEM_CHARS + 12:
        raise ValueError("filename too long for safe Windows paths")
    if any(ord(c) < 32 for c in filename):
        raise ValueError("filename contains control characters")


def file_record(path: Path, logical_name: str | None = None) -> dict:
    """Registry entry for one tracked file (full SHA-256, size, unique id)."""
    payload = path.read_bytes()
    digest = sha256_hex(payload)
    return {
        "path": path.as_posix(),
        "logical_name": logical_name or path.name,
        "sha256": digest,
        "unique_id": f"sh-{digest[:16]}",
        "bytes": len(payload),
    }


def build_registry(root: Path, skip_dirs: frozenset[str] = frozenset({".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".tox", ".venv", ".arena-venv", "venv", "node_modules", ".ruff_cache"})) -> dict:
    """Walk the repo and register every file. Detects unique-id collisions."""
    entries: list[dict] = []
    seen: dict[str, tuple[str, str]] = {}  # unique_id -> (path, full sha256)
    collisions: list[dict] = []
    duplicates: list[dict] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel_parts = set(p.relative_to(root).parts)
        if rel_parts & skip_dirs:
            continue
        if p.name == "file_registry.json":
            continue
        rec = file_record(p, logical_name=p.relative_to(root).as_posix())
        # Repo-relative path ONLY. Absolute paths (/home/user/... in a dev
        # sandbox vs /home/runner/work/... in Actions) made every regeneration
        # conflict with every other agent's regeneration — the committed
        # registry once carried 281 unresolved conflict hunks. Relative paths
        # make regeneration deterministic across machines.
        rec["path"] = p.relative_to(root).as_posix()
        if rec["unique_id"] in seen and seen[rec["unique_id"]][0] != rec["path"]:
            prev_path, prev_sha = seen[rec["unique_id"]]
            if prev_sha == rec["sha256"]:
                # identical content (e.g. report + its content-addressed snapshot): intentional dedup
                duplicates.append({"unique_id": rec["unique_id"], "paths": [prev_path, rec["path"]]})
            else:
                collisions.append(
                    {"unique_id": rec["unique_id"], "paths": [prev_path, rec["path"]]}
                )
        seen[rec["unique_id"]] = (rec["path"], rec["sha256"])
        entries.append(rec)
    return {"files": entries, "count": len(entries), "collisions": collisions,
            "identical_content_duplicates": duplicates}


def write_registry(root: Path) -> dict:
    root.mkdir(parents=True, exist_ok=True)
    reg = build_registry(root)
    (root / "file_registry.json").write_text(
        json.dumps(reg, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return reg

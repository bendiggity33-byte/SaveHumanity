"""Windows-safe unique file identifiers.

Requirement: every file should carry an identifier making collision with
parallel projects nearly impossible, like a Bitcoin hash, while remaining
downloadable/accessible on Windows.

Scheme:  SH-<24 hex chars of SHA-256(project_salt + relative_path)>_<slug>.<ext>
- Hex + hyphen + underscore only: no Windows-forbidden chars (\\ / : * ? " < > |),
  no trailing dots/spaces, no reserved device names (CON, PRN, AUX, NUL...).
- 24 hex chars = 96 bits: collision probability negligible.
- Total name kept < 120 chars (Windows 255-char component limit, path limits).
Generated artifacts (reports, data snapshots, dashboard pages) are physically
renamed to this scheme. Source modules keep canonical importable names but are
registered in FILE_MANIFEST.json with their identifier (renaming .py files
would break imports/entrypoints); see docs in LIMITATIONS.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

PROJECT_SALT = "SaveHumanity|bendiggity33-byte|v1"
_RESERVED = {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {f"LPT{i}" for i in range(1, 10)}
_FORBIDDEN = set('\\/:*?"<>|')


def windows_safe(name: str) -> bool:
    if not name or len(name) > 200:
        return False
    if any(c in _FORBIDDEN or ord(c) < 32 for c in name):
        return False
    if name.endswith((".", " ")):
        return False
    stem = name.split(".")[0].upper()
    if stem in _RESERVED:
        return False
    return True


def slugify(text: str, max_len: int = 48) -> str:
    s = re.sub(r"[^A-Za-z0-9]+", "-", text.strip()).strip("-").lower()
    return (s[:max_len].rstrip("-") or "file")


def file_uid(relative_path: str) -> str:
    h = hashlib.sha256(f"{PROJECT_SALT}|{relative_path}".encode()).hexdigest()
    return f"SH-{h[:24]}"


def unique_name(original_name: str, relative_path: str) -> str:
    p = Path(original_name)
    ext = p.suffix.lower()
    stem = slugify(p.stem)
    if stem.upper() in _RESERVED:
        stem = f"file-{stem}"
    name = f"{file_uid(relative_path)}_{stem}{ext}"
    assert windows_safe(name), f"Not Windows-safe: {name}"
    return name


def build_manifest(root: Path) -> dict:
    entries = []
    skip_dirs = {".git", "__pycache__", ".arena"}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if any(part in skip_dirs for part in path.relative_to(root).parts):
            continue
        data = path.read_bytes()
        entries.append({
            "path": rel,
            "file_id": file_uid(rel),
            "unique_name": unique_name(path.name, rel),
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
            "windows_safe": windows_safe(unique_name(path.name, rel)),
        })
    ids = [e["file_id"] for e in entries]
    assert len(ids) == len(set(ids)), "UID collision!"
    return {"scheme": "SH-<sha256(salt|relpath)[:24]>_<slug>.<ext>",
            "salt": PROJECT_SALT, "count": len(entries), "entries": entries}

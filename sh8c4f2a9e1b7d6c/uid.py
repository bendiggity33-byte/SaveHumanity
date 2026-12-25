"""Unique, Windows-safe file identification scheme (SH-UID).

Every project file carries an identifier derived from
SHA-256(SALT + logical_path)[:16]. The same logical name in a parallel
project (different salt) yields a different identifier with overwhelming
probability, while the resulting names use only [a-z0-9_-] and avoid
Windows reserved device names, so files download/open cleanly on Windows.

Canonical form:  <slug>__sh-<16 hex>.<ext>
Python modules live inside the hash-named package directory
``sh8c4f2a9e1b7d6c`` so their full path is itself unique; each module
header still records its SH-UID for the manifest.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

SALT = "sh8c4f2a9e1b7d6c/SaveHumanity/dc1ff319/"
PROJECT_SLUG = "sh8c4f2a9e1b7d6c"
_WINDOWS_RESERVED = (
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{i}" for i in range(1, 10)}
    | {f"LPT{i}" for i in range(1, 10)}
)
_UNSAFE = re.compile(r"[^a-z0-9_.-]+")


def unique_id(logical_path: str) -> str:
    """16-hex SH-UID for a logical (repo-relative) path."""
    return hashlib.sha256((SALT + logical_path).encode("utf-8")).hexdigest()[:16]


def suffixed_name(logical_path: str) -> str:
    """e.g. 'data/sample_slate.json' -> 'sample_slate__sh-1a84ae9b292b1d13.json'"""
    p = Path(logical_path)
    return f"{p.stem}__sh-{unique_id(logical_path)}{p.suffix}"


def content_id(data: bytes) -> str:
    """Content-hash id (bitcoin-style): identical content -> identical id,
    any 1-bit change -> different id. Used by rename_to_content_hash."""
    return hashlib.sha256(data).hexdigest()[:16]


def is_windows_safe(filename: str) -> bool:
    if not filename or len(filename) > 120:
        return False
    if _UNSAFE.search(filename.lower()):
        return False
    stem = filename.split(".")[0]
    if stem.upper() in _WINDOWS_RESERVED:
        return False
    if filename.endswith((" ", ".")):
        return False
    return True


def slugify(text: str) -> str:
    s = _UNSAFE.sub("-", text.lower()).strip("-.")
    return re.sub(r"-+", "-", s) or "item"


def rename_to_content_hash(path: str | Path, *, dry_run: bool = True) -> Path:
    """Return (dry-run) or perform (dry_run=False) a rename to
    '<stem>__sh-<sha256(content)[:16]><ext>'. Collision requires a
    64-bit SHA-256 prefix collision; Windows-safe by construction."""
    p = Path(path)
    target = p.with_name(f"{p.stem}__sh-{content_id(p.read_bytes())}{p.suffix}")
    if not dry_run:
        p.rename(target)
    return target


def file_header_uid(repo_rel_path: str) -> str:
    return f"SH-UID:{unique_id(repo_rel_path)}  (scheme: sh8c4f2a9e1b7d6c/uid.py)"

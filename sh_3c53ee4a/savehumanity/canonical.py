"""Canonical JSON, SHA-256 hashing, and Windows-safe unique file identifiers.

UID naming convention (applies to every generated artifact in this pack):

    <slug>__sh3c53ee4a-<sha256[:16]>.<ext>

Example: trade-analysis__sh3c53ee4a-9f2ab41c07d3e651.md

Why this shape:
  * The sha256[:16] of the file *content* makes a collision with a file in a
    parallel project practically impossible (birthday bound ~2^32 files for
    a 64-bit prefix; full 256-bit hash is recorded in the manifest).
  * The "sh3c53ee4a" infix makes the owning session obvious.
  * ASCII letters/digits/underscore/hyphen/dot only, no trailing dot or
    space, no reserved Windows device names (CON, PRN, AUX, NUL, COM1-9,
    LPT1-9), total relative path kept far below MAX_PATH 260. Files are
    therefore downloadable and openable on Windows/macOS/Linux alike.
  * Source files (.py/.html/.yml) keep stable importable names; their
    content hashes are recorded in data/FILE_UID_MANIFEST.json so every
    file in the project still has a unique, verifiable identifier.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from typing import Any

from . import SESSION_ID

_SHORT = SESSION_ID.replace("arena-", "")  # e.g. "3c53ee4a"
_WINDOWS_RESERVED = (
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{i}" for i in range(1, 10)}
    | {f"LPT{i}" for i in range(1, 10)}
)
_ILLEGAL = set('<>:"/\\|?*')


def canonical_json(obj: Any) -> str:
    """Deterministic JSON: sorted keys, compact separators, ASCII-safe."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=str)


def sha256_hex(data: bytes | str) -> str:
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def sha256_obj(obj: Any) -> str:
    return sha256_hex(canonical_json(obj))


def slugify(text: str, max_len: int = 48) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^A-Za-z0-9]+", "-", text).strip("-._ ").lower()
    return (text[:max_len].rstrip("-") or "file")


def uid_filename(slug: str, content: bytes | str | Any, ext: str = "") -> str:
    """Build a Windows-safe, collision-resistant filename for content."""
    if isinstance(content, (bytes, str)):
        digest = sha256_hex(content)
    else:
        digest = sha256_obj(content)
    ext = ext.lstrip(".")
    name = f"{slugify(slug)}__sh{_SHORT}-{digest[:16]}"
    if ext:
        name += f".{slugify(ext, max_len=16)}"
    assert_windows_safe(name)
    return name


def assert_windows_safe(filename: str) -> None:
    stem = filename.split(".")[0]
    assert filename, "empty filename"
    assert len(filename) <= 120, f"filename too long for comfort: {filename!r}"
    assert not any(c in _ILLEGAL for c in filename), f"illegal Windows char in {filename!r}"
    assert not any(ord(c) < 32 for c in filename), f"control char in {filename!r}"
    assert filename == filename.strip(), f"leading/trailing space in {filename!r}"
    assert not filename.endswith("."), f"trailing dot in {filename!r}"
    assert stem.upper() not in _WINDOWS_RESERVED, f"reserved device name: {filename!r}"
    assert filename.encode("ascii", "ignore").decode("ascii") == filename, "non-ASCII in filename"


def content_id(obj: Any) -> str:
    """Full (unsqueezed) content identifier recorded in manifests/ledgers."""
    return sha256_obj(obj)

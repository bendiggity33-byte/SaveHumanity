"""Deterministic, Windows-safe unique file identifiers.

Requirement: every file in this project (and in parallel projects) must carry a
name that makes collisions "nearly impossible".  We generate an identifier from
SHA-256 over the file's *content* plus a project/scope tag, take a 22-char
base32-ish rendering (Crockford base32: 0-9 A-Z minus I, L, O, U), and prefix the
original human-readable stem.

Characters used: 0-9 A-H J-K M-N P-T V-Z  -> all safe on Windows (no
``: / \\ * ? " < > |`` and no trailing dots/spaces), case-insensitive-safe, and
URL friendly.

The same content + scope always yields the same id, so re-running the tool is
idempotent and two projects that ingest identical data will *still* differ
because the scope tag is part of the hash.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

_ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
_UNSAFE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_TRAILING = re.compile(r"[. ]+$")

DEFAULT_SCOPE = "savehumanity"


def _b32_encode(n: int, width: int = 22) -> str:
    """Encode an integer into a fixed-width Crockford base32 string."""
    if n == 0:
        n = 1
    chars = []
    while n:
        n, rem = divmod(n, 32)
        chars.append(_ALPHABET[rem])
    s = "".join(reversed(chars))
    return s.rjust(width, _ALPHABET[0])


def content_id(text: bytes | str, scope: str = DEFAULT_SCOPE, width: int = 22) -> str:
    """Return a stable, collision-resistant identifier for ``text``."""
    if isinstance(text, str):
        text = text.encode("utf-8")
    digest = hashlib.sha256(f"{scope}\x1f".encode("utf-8") + text).digest()
    # interpret the first 16 bytes as a big-endian integer
    value = int.from_bytes(digest[:16], "big")
    return _b32_encode(value, width=width)


def safe_stem(name: str) -> str:
    """Strip characters that are illegal/awkward in Windows filenames."""
    name = _UNSAFE.sub("-", name)
    name = _TRAILING.sub("", name)
    name = re.sub(r"\s+", "-", name).strip("-")
    return name or "file"


def unique_name(stem: str, text: bytes | str, scope: str = DEFAULT_SCOPE) -> str:
    """``<stem>__<id>.<ext>`` where id is derived from the file content."""
    stem = safe_stem(stem)
    return f"{stem}__{content_id(text, scope=scope)}"


def slug_for_file(path: Path, scope: str = DEFAULT_SCOPE) -> Path:
    """Rename ``path`` in place to its unique, content-addressed filename."""
    raw = path.read_bytes()
    target = path.with_name(unique_name(path.stem, raw, scope=scope) + path.suffix.lower())
    if target != path:
        path.rename(target)
    return target


def dedupe_tree(root: Path, scope: str = DEFAULT_SCOPE) -> list[Path]:
    """Rename every regular file under ``root`` to its unique identifier."""
    touched: list[Path] = []
    for p in sorted(root.rglob("*")):
        if p.is_file() and "__" not in p.stem:
            touched.append(slug_for_file(p, scope=scope))
    return touched

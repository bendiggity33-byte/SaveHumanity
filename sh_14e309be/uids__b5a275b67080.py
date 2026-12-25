"""uids — deterministic, Windows-safe unique file naming (session 14e309be).

Scheme (mirrors the repository-wide convention):

    <slug>__<sha256_12><ext>
    sha256_12 = sha256(f"{SALT}|{kind}|{slug}")[:12]

- salted with this session id, so files from parallel projects/agents cannot
  collide in name;
- ASCII-only, [a-z0-9-] in the slug, '__' separator, 12 lowercase hex;
- rejects Windows-reserved device names, trailing dots/spaces, overlong names;
- keeps total path length far below the 260-char MAX_PATH limit.

Platform-mandated exceptions (exact names required by tooling) are listed in
RESERVED_EXACT and must never be hash-suffixed.
"""
from __future__ import annotations

import hashlib
import os
import re

SALT = "arena-14e309be-savehumanity"

# Exact names tooling requires; documented exceptions to the hash rule.
RESERVED_EXACT = {"__init__.py", "__main__.py", "conftest.py", ".gitignore",
                  "requirements.txt"}

_WINDOWS_RESERVED = {
    "CON", "PRN", "AUX", "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}

_SLUG_CLEAN_RE = re.compile(r"[^a-z0-9-]+")
_UID_RE = re.compile(r"^(?P<slug>[a-z0-9][a-z0-9_-]*?)__(?P<hash>[0-9a-f]{12})$")

MAX_SLUG_LEN = 64
MAX_NAME_LEN = 96


def slugify(text: str) -> str:
    """Normalize arbitrary text into a Windows/URL-safe slug."""
    s = (text or "").strip().lower().replace("_", "-").replace(" ", "-")
    s = _SLUG_CLEAN_RE.sub("-", s)
    s = re.sub(r"-{2,}", "-", s).strip("-")
    return (s or "file")[:MAX_SLUG_LEN]


def compute_uid(kind: str, slug: str) -> str:
    """12-hex deterministic uid for (kind, slug), salted with the session id."""
    return hashlib.sha256(f"{SALT}|{kind}|{slug}".encode("utf-8")).hexdigest()[:12]


def check_windows_safe(filename: str) -> bool:
    """True if filename is Windows-download-safe (ASCII, length, reserved)."""
    if not filename or len(filename.encode("ascii", "strict")) != len(filename):
        return False
    if len(filename) > MAX_NAME_LEN:
        return False
    if filename != filename.strip() or filename.endswith((".", " ")):
        return False
    stem = filename.rsplit(".", 1)[0]
    if stem.upper() in _WINDOWS_RESERVED:
        return False
    if any(ord(c) < 32 for c in filename):
        return False
    return True


_NORMALIZED_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")


def unique_name(slug: str, ext: str, kind: str = "file") -> str:
    """Return '<slug>__<uid><ext>' — collision-resistant and Windows-safe.

    A slug that is already normalized (lowercase alphanumerics plus hyphens
    and underscores) is kept verbatim — underscore slugs are needed for
    pytest-importable module names; anything else is slugified.
    """
    if not ext.startswith(".") or not re.fullmatch(r"\.[A-Za-z0-9]{1,8}", ext):
        raise ValueError(f"bad extension: {ext!r}")
    s = slug.strip().lower().replace(" ", "-")
    if not _NORMALIZED_RE.match(s):
        s = slugify(s)
    if not s:
        raise ValueError("empty slug")
    name = f"{s}__{compute_uid(kind, s)}{ext}"
    if not check_windows_safe(name):
        raise ValueError(f"cannot make Windows-safe name from {slug!r}")
    return name


def is_hashed_name(filename: str) -> bool:
    """True if filename matches the <slug>__<12-hex><ext> convention.

    The slug may use the canonical hyphen form or the underscore form
    (pytest discovery requires underscores for test modules).
    """
    stem, _, ext = filename.rpartition(".")
    if not stem or not ext:
        return False
    m = _UID_RE.match(stem)
    if not m:
        return False
    norm = slugify(m.group("slug"))
    return m.group("slug") in (norm, norm.replace("-", "_"))


def verify_tree(root: str) -> tuple[bool, dict]:
    """Verify every file under root follows the naming convention.

    Platform-mandated exact names and dotfiles are allowed exceptions.
    Returns (ok, report) — report has counts and a violations list.
    """
    violations: list[str] = []
    total = hashed = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in
                       ("__pycache__", ".git", ".pytest_cache")]
        for fn in filenames:
            total += 1
            rel = os.path.relpath(os.path.join(dirpath, fn), root)
            if fn in RESERVED_EXACT or fn.startswith("."):
                continue
            if is_hashed_name(fn) and check_windows_safe(fn):
                hashed += 1
                continue
            violations.append(f"unhashed/unsafe file: {rel}")
    report = {"total": total, "hashed": hashed,
              "violations": violations, "ok": not violations}
    return report["ok"], report

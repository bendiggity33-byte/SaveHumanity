"""uids — deterministic, Windows-safe unique file naming.

Scheme (mirrors the build-time manifest used to create this repository tree):

    <slug>__<sha256_12><ext>
    sha256_12 = sha256(f"{SALT}|{kind}|{slug}")[:12]

- salted with this session id, so files from parallel projects/agents cannot
  collide in name;
- ASCII-only, [a-z0-9-] in the slug, '__' separator, 12 lowercase hex;
- rejects Windows-reserved device names, trailing dots/spaces, overlong names;
- keeps total path length far below the 260-char MAX_PATH limit.

Platform-mandated exceptions (exact names required by tooling) are listed in
RESERVED_EXACT and must never be hash-suffixed: __init__.py, __main__.py,
conftest.py, .gitignore.
"""
from __future__ import annotations

import hashlib
import re

SALT = "arena-c3c1f71f-savehumanity"

# Exact names tooling requires; documented exceptions to the hash rule.
RESERVED_EXACT = {"__init__.py", "__main__.py", "conftest.py", ".gitignore"}

# Windows reserved device names (with or without extension).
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


def unique_name(slug: str, ext: str, kind: str = "file") -> str:
    """Return '<slug>__<uid><ext>' — collision-resistant and Windows-safe.

    Raises ValueError for inputs that cannot be made Windows-safe.
    """
    if not ext.startswith(".") or not re.fullmatch(r"\.[A-Za-z0-9]{1,8}", ext):
        raise ValueError(f"bad extension: {ext!r}")
    s = slugify(slug)
    uid = compute_uid(kind, s)
    name = f"{s}__{uid}{ext.lower()}"
    return check_windows_safe(name)


def check_windows_safe(name: str) -> str:
    """Validate a filename against Windows portability rules; raise otherwise."""
    if not name or len(name) > MAX_NAME_LEN:
        raise ValueError(f"filename too long or empty: {name!r}")
    if not name.isascii():
        raise ValueError(f"non-ASCII filename: {name!r}")
    if name[-1] in ". " or name[0] in " .":
        raise ValueError(f"leading/trailing dot or space: {name!r}")
    if any(c in name for c in '<>:"/\\|?*%#&'):
        raise ValueError(f"forbidden character in: {name!r}")
    stem = name.split(".")[0]
    if stem.upper() in _WINDOWS_RESERVED:
        raise ValueError(f"Windows reserved name: {name!r}")
    return name


def parse_uid_name(name: str):
    """Return (slug, uid) for a hashed filename, else None."""
    stem = name.rsplit(".", 1)[0] if "." in name else name
    m = _UID_RE.match(stem)
    return (m.group("slug"), m.group("hash")) if m else None


def verify_tree(root):
    """Audit a directory tree: every file (except RESERVED_EXACT or dotfiles
    required by tooling) must carry a valid __<uid12> suffix.

    Returns (ok, report) where report lists violations and stats.
    """
    import pathlib
    root = pathlib.Path(root)
    violations, total, hashed = [], 0, 0
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root)
        if "__pycache__" in rel.parts:
            continue
        if any(part.startswith(".") and part not in (".github",) for part in rel.parts):
            continue  # .git internals etc.
        if p.name in RESERVED_EXACT:
            continue
        if rel.parts and rel.parts[0] == ".github":
            total += 1
            if parse_uid_name(p.name):
                hashed += 1
            else:
                violations.append(f"unhashed workflow: {rel}")
            continue
        total += 1
        if parse_uid_name(p.name):
            hashed += 1
        else:
            violations.append(f"unhashed file: {rel}")
    return (not violations), {"total": total, "hashed": hashed, "violations": violations}

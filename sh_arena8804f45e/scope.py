"""Which files belong to *this* session — the single source of ownership truth.

The repository is deliberately shared: `main` also carries several parallel
sessions (`savehumanity/`, `src/`, `sh_030118ca/`, `sh_c3c1f71f/`, their tests,
tools, reports and docs). Guards that police naming or credential hygiene must
never fail because of a file this session does not own, and this session's
manifest must not pretend to speak for the whole tree. So ownership is defined
once, here, and imported by:

  * `sh_arena8804f45e.naming.build_manifest`  (what goes in our manifest)
  * `tools/verify_links.py`                   (manifest + naming + secret checks)
  * `tests/test_no_secrets.py`                (credential guard)

Ownership rules (all checked by `tests/test_naming.py`):

  1. Path prefixes that only this session writes: the package directory, the
     `data/sh-arena8804f45e-*` artefacts, the `docs/sh_arena8804f45e_*` docs,
     this session's three root documents and its two workflows.
  2. `reports/h<16 hex>__{trade-analysis,price-time,state,dashboard}-*` — the
     hash-named artefacts produced by `naming.write_hashed`; every other file in
     the shared `reports/` directory belongs to another session.
  3. `tests/*.py` and `tools/*.py` are ours **iff** they reference this
     package by name. That rule is self-maintaining: whoever writes the test
     owns it, and another session's test never becomes ours by accident.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Iterator

SESSION = "arena/8804f45e"
SESSION_TAG = "sh_arena8804f45e"

OWNED_DIR_PREFIXES = (
    "sh_arena8804f45e/",
    "data/sh-arena8804f45e-",
    "docs/sh_arena8804f45e_",
)
OWNED_FILES = {
    "README_sh_arena8804f45e.md",
    "MASTER_LINKS_sh_arena8804f45e.md",
    "FILE_MANIFEST_sh_arena8804f45e.md",
    ".github/workflows/pipeline.yml",
    ".github/workflows/demo-auth-check.yml",
}
# Content ownership for shared directories.
OWNED_BY_CONTENT_DIRS = ("tests/", "tools/")
OWNED_EXTRA_FILES = ("tools/make_fixtures.py", "tools/__init__.py")

# reports/<hash>__<slug>-<date>.<ext> produced by naming.write_hashed
SESSION_ARTEFACT = re.compile(
    r"^h[0-9a-f]{16}__(?:trade-analysis|price-time|state|dashboard)-")
SKIP_PARTS = {".git", "__pycache__", ".pytest_cache", ".venv", "node_modules"}

# Deliberately built PEM markers (scanners, RFC 8032 vectors) hold no secret.
MARKER_FIXTURES = {
    "test_no_secrets.py",
    "test_signing.py",
    "test_ledger.py",
    "verify_links.py",
    "scope.py",
}

PRIVATE_KEY_MARKER = b"-----BEGIN " + b"PRIVATE KEY-----"
# A *real* key is a header, >=3 lines of base64 body and a footer. Prose that
# merely names the header is not a secret.
PRIVATE_KEY_BLOCK = re.compile(
    rb"-----BEGIN [A-Z ]*PRIVATE KEY-----\r?\n(?:[A-Za-z0-9+/=]{32,}\r?\n){3,}")


def owned(rel: str, root: str | Path = ".") -> bool:
    """True if repo-relative path `rel` belongs to this session."""
    rel = rel.replace("\\", "/")
    while rel.startswith("./"):
        rel = rel[2:]
    if rel in OWNED_FILES or rel in OWNED_EXTRA_FILES:
        return True
    if rel.startswith(OWNED_DIR_PREFIXES):
        return True
    if rel.startswith("reports/"):
        return bool(SESSION_ARTEFACT.match(rel.split("/", 1)[1]))
    if rel.startswith(OWNED_BY_CONTENT_DIRS):
        p = Path(root) / rel
        try:
            return SESSION_TAG in p.read_text(errors="ignore")
        except OSError:
            return False
    return False


def iter_owned(root: str | Path = ".") -> Iterator[Path]:
    """Yield every file this session owns, skipping VCS/cache directories."""
    root = Path(root)
    for p in sorted(root.rglob("*")):
        if p.is_dir() or any(s in p.parts for s in SKIP_PARTS):
            continue
        rel = str(p.relative_to(root))
        if owned(rel, root):
            yield p


# A header is only suspicious when a base64 body line starts right after it.
MARKER_WITH_BODY = re.compile(
    rb"-----BEGIN [A-Z ]*PRIVATE KEY-----\r?\n?[A-Za-z0-9+/=]{32,}")


def has_key_marker(name: str, data: bytes) -> bool:
    """Credential test used by both the guard test and `verify_links`.

    Fails on a complete PEM block, or on a header that is immediately followed
    by key-shaped base64 (a truncated paste still counts). Prose that merely
    names the header does not fail, and the scanner/RFC-8032 fixtures are
    exempt because they build the marker on purpose.
    """
    if PRIVATE_KEY_BLOCK.search(data):
        return True
    if name in MARKER_FIXTURES:
        return False
    return bool(MARKER_WITH_BODY.search(data))

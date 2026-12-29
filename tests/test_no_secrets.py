"""Guards: no credential material in this session's files; demo-only URLs only.

Ownership lives in `sh_arena8804f45e.scope` — the repository is shared with the
parallel sessions on `main`, and this session does not police their files
(docs/sh_arena8804f45e_LIMITATIONS.md §12.3).
"""
import re
from pathlib import Path

from sh_arena8804f45e import scope

ROOT = Path(__file__).resolve().parents[1]
TEXT_EXT = {".py", ".md", ".yml", ".yaml", ".json", ".txt", ".html", ".jsonl", ".out"}
# This file and the verifier spell out the production hosts they forbid; that
# deny-list is the guard, not a violation (same exemption the pre-merge guard had).
DENYLIST_FILES = {"test_no_secrets.py", "verify_links.py"}

# Vendor token formats: a hit anywhere in the tree is a real leak.
REPO_WIDE_PATTERNS = [
    re.compile(r"ghp_[A-Za-z0-9]{30,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{30,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
]
# Heuristic: an env var assigned a long literal. Other sessions document this
# line shape in their own docs/scripts (LIMITATIONS §12.3), so only this
# session's files are policed.
OWNED_PATTERNS = [
    re.compile(r"KALSHI_PRIVATE_KEY\s*=\s*['\"][^'\"]{20,}"),
]


def files():
    for p in ROOT.rglob("*"):
        if p.is_dir() or any(s in p.parts for s in scope.SKIP_PARTS):
            continue
        if p.suffix.lower() in TEXT_EXT or p.name == ".gitignore":
            yield p


def owned_files():
    for p in scope.iter_owned(ROOT):
        if p.suffix.lower() in TEXT_EXT or p.name in {".gitignore"}:
            yield p


def test_no_private_key_material_committed():
    """Own files: no marker at all. Whole tree: no complete PEM key block."""
    own_hits = [str(p.relative_to(ROOT)) for p in owned_files()
                if scope.has_key_marker(p.name, p.read_bytes())]
    block_hits = [str(p.relative_to(ROOT)) for p in files()
                  if scope.PRIVATE_KEY_BLOCK.search(p.read_bytes())]
    assert own_hits == [], f"private key material found in this session's files: {own_hits}"
    assert block_hits == [], f"complete PEM private key block committed: {block_hits}"


def test_no_token_patterns():
    hits = []
    for p in files():
        try:
            text = p.read_text(errors="ignore")
        except Exception:
            continue
        for pat in REPO_WIDE_PATTERNS:
            if pat.search(text):
                hits.append((str(p.relative_to(ROOT)), pat.pattern))
    assert hits == [], f"possible secrets: {hits}"


def test_no_credential_assignments_in_our_files():
    hits = []
    for p in owned_files():
        try:
            text = p.read_text(errors="ignore")
        except Exception:
            continue
        for pat in OWNED_PATTERNS:
            if pat.search(text):
                hits.append((str(p.relative_to(ROOT)), pat.pattern))
    assert hits == [], f"credential-like assignment: {hits}"


# Repo-wide: a KALSHI_PRIVATE_KEY / KALSHI_KEY_ID assigned a long literal
# outside test fixtures is a real leak risk, whichever session wrote the file.
# Placeholders ("..." in usage docstrings) and short fake test values are not
# key material; the value filter below requires a long, base64/PEM-shaped
# literal so documentation examples never trip it.
REPO_WIDE_ASSIGN = re.compile(
    r"(KALSHI_PRIVATE_KEY|KALSHI_KEY_ID)\s*=\s*['\"]([^'\"]{40,})['\"]")
# Files whose whole job is to exercise secret handling with fake values
# (repo-relative, so a same-named file elsewhere is never excused).
FIXTURE_FILES = {"tests/test_kalshi_secret_pem.py",
                 "tests/harness_fake_ws_tracker__sh33305c27.py",
                 "tests/test_signing.py", "tests/test_kalshi_signing_path.py"}


def _looks_like_key_material(value: str) -> bool:
    """True when the literal could be real key material (not a placeholder)."""
    if "..." in value:
        return False                       # usage-docstring placeholder
    body = "".join(value.split())          # PEM bodies may carry newlines
    return len(body) >= 40 and re.fullmatch(r"[A-Za-z0-9+/=]+", body) is not None


def test_no_hardcoded_credentials_repo_wide():
    hits = []
    for p in files():
        if p.suffix != ".py" or str(p.relative_to(ROOT)) in FIXTURE_FILES:
            continue
        try:
            text = p.read_text(errors="ignore")
        except Exception:
            continue
        for m in REPO_WIDE_ASSIGN.finditer(text):
            if _looks_like_key_material(m.group(2)):
                hits.append((str(p.relative_to(ROOT)), m.group(1)))
    assert hits == [], f"hardcoded credential literal: {hits}"


def test_key_material_filter_rejects_placeholders_only():
    """The filter must flag real-looking key bodies, not doc/fixture noise."""
    real = "MC4CAQAwBQYDK2VwBCIEI" + "A" * 60          # base64-shaped body
    assert _looks_like_key_material(real)
    assert not _looks_like_key_material("-----BEGIN PRIVATE KEY-----...")
    assert not _looks_like_key_material("not-a-key-at-all!!")
    assert not _looks_like_key_material("fake-key-id")


def test_no_production_kalshi_hosts_in_code():
    """Production hosts may appear ONLY inside the documented deny-list."""
    from sh_arena8804f45e.config import PROD_MARKERS
    allowed = set(PROD_MARKERS)
    bad = []
    for p in owned_files():
        if p.suffix != ".py" or p.name in DENYLIST_FILES:
            continue
        for line in p.read_text(errors="ignore").splitlines():
            if "demo" in line or "docs.kalshi.com" in line or "api-reference" in line:
                continue
            # only trading/API hosts matter: documentation hosts are not endpoints
            if not any(h in line for h in ("external-api.kalshi.com",
                                           "api.elections.kalshi.com",
                                           "trading-api.kalshi.com",
                                           "api.kalshi.com")):
                continue
            if any(m in line for m in allowed):
                continue
            bad.append((str(p.relative_to(ROOT)), line.strip()[:100]))
    assert bad == [], f"non-demo Kalshi hosts referenced: {bad}"

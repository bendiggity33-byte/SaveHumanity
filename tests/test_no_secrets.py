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
# Repo-wide assignment scan (added 2026-12-29): the owned-files pattern above
# only polices this session's files, but a pasted-literal-env assignment is a
# leak in ANY session's files. Documentation placeholders use the literal
# '-----BEGIN PRIVATE KEY-----...' — skipped because a real key body never
# contains '...' (dots are outside the base64 alphabet).
ASSIGNMENT_RE = re.compile(r"KALSHI_PRIVATE_KEY\s*=\s*['\"]([^'\"]{20,})['\"]")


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


def test_no_kalshi_key_literal_assignments_repo_wide():
    """Whole tree: no KALSHI_PRIVATE_KEY='...' literal assignment.

    Keys enter only via environment variables / GitHub Actions secrets
    (savehumanity/kalshi_client.py header). The sanctioned documentation
    placeholders ('-----BEGIN PRIVATE KEY-----...') are skipped via the
    '...' rule documented at ASSIGNMENT_RE.
    """
    hits = []
    for p in files():
        try:
            text = p.read_text(errors="ignore")
        except Exception:
            continue
        for m in ASSIGNMENT_RE.finditer(text):
            if "..." in m.group(1):
                continue
            hits.append(str(p.relative_to(ROOT)))
    assert hits == [], f"KALSHI_PRIVATE_KEY literal assignment committed: {sorted(set(hits))}"

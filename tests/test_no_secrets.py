"""Guards: no credential material anywhere in the tree; demo-only URLs only."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules"}
TEXT_EXT = {".py", ".md", ".yml", ".yaml", ".json", ".txt", ".html", ".jsonl", ".out"}

PRIVATE_KEY_MARKER = b"-----BEGIN " + b"PRIVATE KEY-----"
PATTERNS = [
    re.compile(r"ghp_[A-Za-z0-9]{30,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{30,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"KALSHI_PRIVATE_KEY\s*=\s*['\"][^'\"]{20,}"),
]


def files():
    for p in ROOT.rglob("*"):
        if p.is_dir() or any(s in p.parts for s in SKIP_DIRS):
            continue
        # the scanners and the RFC-8032 vector tests construct key *markers*
        # deliberately; they hold no real key material.
        if p.name in {"test_no_secrets.py", "test_signing.py", "test_ledger.py"}:
            continue
        if p.suffix.lower() in TEXT_EXT or p.name == ".gitignore":
            yield p


def test_no_private_key_material_committed():
    hits = [str(p.relative_to(ROOT)) for p in files() if PRIVATE_KEY_MARKER in p.read_bytes()]
    assert hits == [], f"private key material found in: {hits}"


def test_no_token_patterns():
    hits = []
    for p in files():
        try:
            text = p.read_text(errors="ignore")
        except Exception:
            continue
        for pat in PATTERNS:
            if pat.search(text):
                hits.append((str(p.relative_to(ROOT)), pat.pattern))
    assert hits == [], f"possible secrets: {hits}"


def test_no_production_kalshi_hosts_in_code():
    """Production hosts may appear ONLY inside the documented deny-list."""
    from sh_arena8804f45e.config import PROD_MARKERS
    allowed = set(PROD_MARKERS)
    bad = []
    for p in files():
        if p.suffix != ".py":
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

#!/usr/bin/env python3
"""Verify the repo carries no Kalshi secrets and never targets production hosts.

This is a *complementary* guardrail for the credential-scan hardening effort
(issue #358). It is dependency-free (stdlib only) so it runs locally, in a
pre-commit hook, or in any CI job without installing the project.

What it checks (all false-positive-averse):
  1. PEM *private-key blocks* whose body is real high-entropy base64
     (placeholder text such as ``secret-one`` inside a test fixture is NOT
     flagged — only genuine key material is).
  2. Any reference to a Kalshi **production** API host
     (``external-api.kalshi.com``, ``trading-api.kalshi.com``,
     ``api.kalshi.com``). The demo hosts (``*.demo.kalshi.co``) and the
     documentation site (``docs.kalshi.com``) are explicitly allowed.
  3. High-entropy assignments to secret-looking variables
     (``KALSHI_PRIVATE_KEY=…``, ``api_key=…``, ``secret=…``, ``token=…``,
     ``password=…``) — placeholders like ``"test"`` are skipped.

Paths that legitimately contain key *format* references (``docs/``, ``*.md``,
``tests/`` with in-memory generated keys) are still scanned but the high-entropy
test above keeps them from producing false positives.

Exit codes: 0 = clean, 1 = at least one real finding, 2 = usage/scan error.
"""
from __future__ import annotations

import argparse
import base64
import math
import os
import re
import sys
from pathlib import Path

# --- config ----------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent

# Production Kalshi API hosts. Anything matching these, used as an API base,
# would mean real money / real credentials could be targeted. Demo hosts and
# the docs site are NOT in this set.
PRODUCTION_API_HOSTS = [
    "external-api.kalshi.com",
    "external-api-read.kalshi.com",
    "trading-api.kalshi.com",
    "api.kalshi.com",
]
# Hosts that are explicitly fine to mention anywhere.
ALLOWED_HOSTS = {
    "demo-api.kalshi.co",
    "external-api.demo.kalshi.co",
    "external-api-read.demo.kalshi.co",
    "docs.kalshi.com",
    "kalshi.com",
}

# Files we never descend into.
SKIP_DIRS = {
    ".git", "node_modules", ".venv", "venv", ".arena", ".cache",
    "__pycache__", ".pytest_cache", "build", "dist",
}
# Extensions we actually scan (text-like only).
SCAN_SUFFIXES = {
    ".py", ".md", ".txt", ".json", ".yml", ".yaml", ".toml", ".env",
    ".cfg", ".ini", ".sh", ".js", ".ts", ".html", ".csv", ".cfg",
}

PEM_BLOCK = re.compile(
    r"-----BEGIN ((?:RSA |EC |OPENSSH |DSA |PGP )?)PRIVATE KEY-----"
    r"(?P<body>.*?)"
    r"-----END \1PRIVATE KEY-----",
    re.S | re.I,
)
PROD_HOST = re.compile(
    r"https?://(" + "|".join(re.escape(h) for h in PRODUCTION_API_HOSTS) + r")",
    re.I,
)
SECRET_ASSIGN = re.compile(
    r"""(?im)^\s*(
        KALSHI[_-]?PRIVATE[_-]?KEY |
        KALSHI[_-]?KEY[_-]?ID |
        API[_-]?KEY | SECRET | TOKEN | PASSWORD | PRIVATE[_-]?KEY
    )\s*[:=]\s*['"]?([A-Za-z0-9+/=_\-]{20,})['"]?""",
    re.VERBOSE,
)


def shannon_entropy(s: str) -> float:
    if not s:
        return 0.0
    freq = {}
    for ch in s:
        freq[ch] = freq.get(ch, 0) + 1
    n = len(s)
    return -sum((c / n) * math.log2(c / n) for c in freq.values())


def is_real_pem_block(text: str, path: str) -> list[str]:
    findings = []
    for m in PEM_BLOCK.finditer(text):
        body = m.group("body")
        # Keep only base64-alphabet chars to judge entropy of the payload.
        b64 = re.sub(r"[^A-Za-z0-9+/=]", "", body)
        if len(b64) < 80:
            # Too short to be a real key; almost certainly a fixture/placeholder.
            continue
        # Real private keys are high-entropy. Placeholder prose ("secret-one")
        # has low entropy and is skipped.
        if shannon_entropy(b64) < 3.5:
            continue
        # Sanity: try to decode the first 32 bytes as base64; if it is not
        # valid base64 it is not key material.
        try:
            base64.b64decode(b64[:64] + "==", validate=False)
        except Exception:
            continue
        findings.append(
            f"{path}:{text[:m.start()].count(chr(10)) + 1}: real private-key block "
            f"({len(b64)} base64 chars, entropy {shannon_entropy(b64):.2f})"
        )
    return findings


def is_entropy_secret(var: str, value: str) -> bool:
    v = value.strip().strip("'\"")
    if len(v) < 20:
        return False
    # Skip obvious placeholders / env-var refs / demo tickers.
    low = v.lower()
    if low in {"test", "test-key", "offline-test-key", "demo", "none", "null", ""}:
        return False
    if v.startswith("${") or v.startswith("$"):  # env interpolation
        return False
    if re.fullmatch(r"[A-Za-z0-9_]+", v) and "_" in v and shannon_entropy(v) < 3.0:
        return False  # looks like a constant name, not a secret
    return shannon_entropy(v) >= 3.5


def _is_test_path(rel: str) -> bool:
    p = Path(rel)
    return p.name.startswith("test_") or "tests" in p.parts or "_test" in p.name


def scan_file(path: Path) -> list[str]:
    findings: list[str] = []
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except Exception as exc:  # unreadable binary
        return [f"{path}: unreadable ({exc})"]
    try:
        rel = str(path.relative_to(ROOT))
    except ValueError:
        rel = str(path)

    findings += is_real_pem_block(text, rel)

    # Production hosts in test files are normally *negative* tests proving
    # such URLs are refused (e.g. tests/test_signing.py); only flag them in
    # non-test code/config where they could actually be contacted.
    if not _is_test_path(rel):
        for m in PROD_HOST.finditer(text):
            findings.append(f"{rel}:{text[:m.start()].count(chr(10)) + 1}: production Kalshi API host {m.group(1)}")

    for m in SECRET_ASSIGN.finditer(text):
        var, val = m.group(1), m.group(2)
        if var.upper() in {"KALSHI_KEY_ID", "KALSHI_KEY"} and len(val) < 40:
            # key ids are short public-ish identifiers; low risk
            if shannon_entropy(val) < 3.5:
                continue
        if is_entropy_secret(var, val):
            line = text[:m.start()].count(chr(10)) + 1
            findings.append(f"{rel}:{line}: high-entropy assignment to {var}")

    return findings


def iter_targets(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        # Never scan git internals even if walk slips.
        if ".git" in dirpath.split(os.sep):
            continue
        for fn in filenames:
            p = Path(dirpath) / fn
            if p.suffix.lower() in SCAN_SUFFIXES:
                yield p


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(ROOT), help="repo root to scan")
    ap.add_argument("--quiet", action="store_true", help="only print findings")
    args = ap.parse_args(argv)

    root = Path(args.root).resolve()
    all_findings: list[str] = []
    scanned = 0
    for p in iter_targets(root):
        scanned += 1
        all_findings += scan_file(p)

    if not args.quiet:
        print(f"Scanned {scanned} text files for Kalshi secrets / production hosts.")
    if all_findings:
        print("FINDINGS (repo is NOT clean):")
        for f in all_findings:
            print("  -", f)
        return 1
    if not args.quiet:
        print("PASS: no Kalshi secrets or production API hosts detected.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

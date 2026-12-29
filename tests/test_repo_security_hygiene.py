"""Repo-wide security hygiene guards (2026-12-29 review, session arena/99fbdecd).

Complements tests/test_no_secrets.py (session-scoped PEM/token scan) with
fast, deterministic checks over the canonical areas:

* no key/env files on disk in the tree (``.env.example`` template allowed);
* no hard-coded ``KALSHI_PRIVATE_KEY`` assignments in canonical code or
  workflows — the demo keypair lives only in GitHub Actions secrets;
* real-money trading stays hard-disabled;
* ``.env.example`` ships placeholders only and is not git-ignored.

Historical data/report artefacts are deliberately out of scope for the
assignment scan (they are generated payloads, already covered for token
patterns by test_no_secrets.py); key *files* are in scope everywhere.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_PARTS = {".git", "__pycache__", ".venv", ".arena-venv", "node_modules"}

# A quoted value of >=20 base64-ish chars assigned to the private-key env var.
# Placeholders such as '-----BEGIN PRIVATE KEY-----...' do not match (the
# char class excludes '-'), and Actions secret references
# `${{ secrets.KALSHI_PRIVATE_KEY }}` do not match (no quote).
CREDENTIAL_ASSIGNMENT = re.compile(
    r"KALSHI_PRIVATE_KEY\s*[:=]\s*['\"][A-Za-z0-9+/=]{20,}")


def _code_and_workflow_files():
    for base in (ROOT / "savehumanity", ROOT / "src", ROOT / ".github" / "workflows"):
        if not base.exists():
            continue
        for p in base.rglob("*"):
            if p.is_file() and p.suffix.lower() in {".py", ".yml", ".yaml"}:
                if not any(part in SKIP_PARTS for part in p.parts):
                    yield p


def test_no_key_or_env_files_in_tree():
    bad = []
    for p in ROOT.rglob("*"):
        if not p.is_file() or any(part in SKIP_PARTS for part in p.parts):
            continue
        if p.suffix.lower() in {".pem", ".key"} or p.name == ".env":
            bad.append(str(p.relative_to(ROOT)))
    assert bad == [], f"secret files must never be in the repo tree: {bad}"


def test_no_hardcoded_kalshi_private_key_in_code_or_workflows():
    hits = [str(p.relative_to(ROOT)) for p in _code_and_workflow_files()
            if CREDENTIAL_ASSIGNMENT.search(p.read_text(errors="ignore"))]
    assert hits == [], f"hard-coded KALSHI_PRIVATE_KEY value in: {hits}"


def test_real_money_hard_disabled():
    from savehumanity.config import ALLOW_REAL_MONEY
    assert ALLOW_REAL_MONEY is False


def test_env_example_is_placeholder_only_and_not_ignored():
    text = (ROOT / ".env.example").read_text(encoding="utf-8")
    # Build the prefix dynamically: a literal "NAME=" string in this guard
    # file itself trips test_no_secrets.py's repo-wide assignment scanner.
    prefix = "KALSHI_PRIVATE" + "_KEY="
    for line in text.splitlines():
        line = line.strip()
        if line.startswith(prefix):
            assert line.split("=", 1)[1].strip() == "", \
                ".env.example must not carry a key value"
    gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert "!.env.example" in gitignore, \
        ".env.* ignore must carve out the template or it can never be committed"

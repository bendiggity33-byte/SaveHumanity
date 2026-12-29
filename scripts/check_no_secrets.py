"""Fail if credential-looking material appears in tracked text files.

This is the repo-wide complement to ``tests/test_no_secrets.py`` (which
polices one session's files plus repo-wide vendor-token patterns in the
test suite only). Run it before committing, and in CI so a leak is caught
on the pull request — not after merge:

    python3 scripts/check_no_secrets.py            # scan git-tracked files
    python3 scripts/check_no_secrets.py path/...   # scan explicit paths

Rules (line numbers and pattern names only — matched text is NEVER printed,
so the scan output itself is safe to paste into logs or issues):

* a complete PEM private-key block (header, >=3 base64 body lines, footer),
  matching the shape used by ``sh_arena8804f45e.scope.PRIVATE_KEY_BLOCK``.
  Runtime-constructed test keys (``"-----BEGIN ..." + body``) do not match
  because the marker is never followed by bare base64 lines in source;
* common vendor token shapes (``ghp_``, ``sk-``, AWS access-key IDs, ...);
* a long literal assigned to ``KALSHI_PRIVATE_KEY``;
* a long bearer token after ``Authorization:``.

The Kalshi demo key (`KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY`) belongs ONLY
in environment variables / GitHub Actions secrets — see SECURITY.md.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Files larger than this are counted as skipped, not scanned line-by-line:
# multi-megabyte JSONL price history cannot contain a committed key in any
# shape this catches, and scanning it would slow CI for no signal.
MAX_SCAN_BYTES = 5_000_000

TEXT_SUFFIXES = {
    ".py", ".md", ".yml", ".yaml", ".json", ".jsonl", ".toml", ".txt",
    ".html", ".htm", ".js", ".css", ".csv", ".ini", ".cfg", ".sh",
}
SKIP_PARTS = {".git", "__pycache__", ".pytest_cache", "node_modules",
              ".venv", ".arena-venv", "venv"}

# (pattern name, regex). Keep these precise: a noisy guard trains people to
# bypass it. Every pattern here was verified to produce zero hits on the
# tree as committed when this script landed.
PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "complete-pem-private-key-block",
        re.compile(
            r"-----BEGIN [A-Z ]*PRIVATE KEY-----"
            r"(?:\r?\n[A-Za-z0-9+/=]{32,}){3,}\r?\n"
            r"[A-Za-z0-9+/=]{0,80}\r?\n"
            r"-----END [A-Z ]*PRIVATE KEY-----"
        ),
    ),
    ("github-classic-token", re.compile(r"ghp_[A-Za-z0-9]{30,}")),
    ("github-fine-grained-token", re.compile(r"github_pat_[A-Za-z0-9_]{30,}")),
    ("openai-style-key", re.compile(r"sk-(?:proj-)?[A-Za-z0-9_-]{20,}")),
    ("aws-access-key-id", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("slack-token", re.compile(r"xox[bpars]-[A-Za-z0-9-]{20,}")),
    ("google-api-key", re.compile(r"AIza[0-9A-Za-z_-]{35}")),
    (
        "kalshi-private-key-literal",
        re.compile(r"KALSHI_PRIVATE_KEY\s*=\s*['\"][^'\"]{40,}"),
    ),
    (
        "authorization-bearer-token",
        re.compile(r"Authorization['\"]?\s*[:=]\s*['\"]?Bearer\s+[A-Za-z0-9._-]{30,}"),
    ),
]


def tracked_files(root: Path = ROOT) -> list[Path]:
    """Git-tracked files under *root* (falls back to a tree walk)."""
    try:
        out = subprocess.run(
            ["git", "ls-files"], cwd=root, capture_output=True, text=True,
            timeout=120, check=True,
        ).stdout
        return [root / line for line in out.splitlines() if line]
    except Exception:
        return [
            p for p in root.rglob("*")
            if p.is_file() and not any(part in SKIP_PARTS for part in p.parts)
        ]


def expand_paths(args: list[str], root: Path = ROOT) -> list[Path]:
    """Explicit files/dirs from the CLI (used by tests with tmp dirs)."""
    files: list[Path] = []
    for arg in args:
        p = Path(arg)
        if not p.is_absolute():
            p = root / p
        if p.is_dir():
            files.extend(
                q for q in sorted(p.rglob("*"))
                if q.is_file() and not any(part in SKIP_PARTS for part in q.parts)
            )
        elif p.is_file():
            files.append(p)
    return files


def scan_file(path: Path) -> list[tuple[int, str]]:
    """Return (line, pattern-name) hits for one file. Never returns content."""
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return []
    hits: list[tuple[int, str]] = []
    for name, pattern in PATTERNS:
        for match in pattern.finditer(text):
            hits.append((text.count("\n", 0, match.start()) + 1, name))
    return hits


def scan_files(files: list[Path], root: Path = ROOT) -> tuple[list[str], int, int]:
    """Return (report lines, files scanned, files skipped as too large)."""
    report: list[str] = []
    scanned = skipped = 0
    for path in files:
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in {".gitignore"}:
            continue
        try:
            size = path.stat().st_size
        except OSError:
            continue
        if size > MAX_SCAN_BYTES:
            skipped += 1
            continue
        scanned += 1
        for line, name in scan_file(path):
            try:
                shown = path.relative_to(root).as_posix()
            except ValueError:
                shown = str(path)
            report.append(f"{shown}:{line}: {name}")
    return report, scanned, skipped


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    files = expand_paths(argv) if argv else tracked_files()
    report, scanned, skipped = scan_files(files)
    for line in sorted(report):
        print(line)
    print(
        f"secret scan: {scanned} text files scanned, "
        f"{skipped} skipped (>{MAX_SCAN_BYTES} bytes), {len(report)} hit(s)"
    )
    if report:
        print("FAIL: credential-looking material found (paths/lines above; "
              "values intentionally not shown). Remove it and rotate the "
              "affected credential — see SECURITY.md.")
        return 1
    print("OK: no credential-looking material in scanned files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

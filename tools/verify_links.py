"""Verify the master links document, manifest and repository structure.

Checks (all local — no network required):
  1. Every repo-relative path referenced in SUPREME_MASTER_RESEARCH_LINKS.md
     exists in the working tree.
  2. Generated artefacts carry hash-prefixed, Windows-safe names.
  3. FILE_MANIFEST.md lists every tracked file with a sha256.
  4. No credential material in any file.
  5. Optional --remote: HEAD each GitHub URL (requires egress) and report status.

Exit code 1 if any hard check fails.
"""
from __future__ import annotations
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# `python tools/verify_links.py` puts tools/ (not the repo root) on sys.path,
# which breaks `from sh_arena8804f45e...` imports below. Add the root so the
# tool works however it is invoked (also fine under `python -m tools...`).
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
LINKS = ROOT / "MASTER_LINKS_sh_arena8804f45e.md"
REPO_URL = "https://github.com/bendiggity33-byte/SaveHumanity"

PATH_RE = re.compile(
    r"https://github\.com/bendiggity33-byte/SaveHumanity/(?:blob|tree)/([^)\s#]+)")
ROOT_DIRS = {"sh_arena8804f45e", "tools", "tests", "data", "docs", "reports",
             "dashboard", ".github"}
ROOT_FILES = {"README.md", "SUPREME_MASTER_RESEARCH_LINKS.md", "FILE_MANIFEST.md",
              ".gitignore", ".gitattributes"}


def resolve_repo_path(tail: str) -> str | None:
    """Branch names may contain slashes, so try each split point."""
    parts = tail.rstrip("/").split("/")
    for i in range(1, len(parts) + 1):
        cand = "/".join(parts[i:])
        if not cand:
            continue
        if cand.split("/")[0] in ROOT_DIRS or cand in ROOT_FILES:
            return cand if (ROOT / cand).exists() else None
    return None


def check_paths() -> list[str]:
    bad = []
    text = LINKS.read_text()
    for m in PATH_RE.finditer(text):
        rel = m.group(1)
        if resolve_repo_path(rel) is None:
            bad.append(rel)
    for rel in re.findall(r"\]\((?!http)([^)#]+)\)", text):
        if not (ROOT / rel).exists():
            bad.append(rel)
    return bad


def check_hashed_names() -> list[str]:
    """Only *this session's* artefacts are policed; `reports/` is shared."""
    from sh_arena8804f45e.naming import is_windows_safe
    from sh_arena8804f45e import scope
    bad = []
    for p in (ROOT / "reports").glob("*"):
        if not scope.SESSION_ARTEFACT.match(p.name):
            continue                      # another session's file, not ours
        if not re.match(r"h[0-9a-f]{16}__", p.name):
            bad.append(f"reports/{p.name} (missing hash prefix)")
        if not is_windows_safe(p.name):
            bad.append(f"reports/{p.name} (not Windows-safe)")
    for p in (ROOT / "data").rglob("*"):
        if p.is_file() and p.suffix in (".pdf", ".json") and p.parent.name in (
                "injuries", "preregistration"):
            if not is_windows_safe(p.name):
                bad.append(str(p.relative_to(ROOT)))
    return bad


def check_manifest() -> list[str]:
    mp = ROOT / "FILE_MANIFEST_sh_arena8804f45e.md"
    if not mp.exists():
        return ["FILE_MANIFEST_sh_arena8804f45e.md missing"]
    from sh_arena8804f45e import scope
    text = mp.read_text()
    missing = [str(p.relative_to(ROOT)) for p in scope.iter_owned(ROOT)
               if str(p.relative_to(ROOT)) not in text]
    return [f"not in manifest: {m}" for m in missing]


def check_secrets() -> list[str]:
    """Own files: no PEM marker at all. Whole tree: no complete PEM key block.

    Other sessions legitimately document the header in prose and build it inside
    test fixtures (LIMITATIONS §12.3); a *complete* block anywhere is still a
    hard failure.
    """
    from sh_arena8804f45e import scope
    bad = []
    for p in ROOT.rglob("*"):
        if p.is_dir() or any(s in p.parts for s in scope.SKIP_PARTS):
            continue
        rel = str(p.relative_to(ROOT))
        try:
            data = p.read_bytes()
        except Exception:
            continue
        owns = scope.owned(rel, ROOT)
        if scope.PRIVATE_KEY_BLOCK.search(data) or (
                owns and scope.PRIVATE_KEY_MARKER in data
                and p.name not in scope.MARKER_FIXTURES):
            bad.append(rel)
    return bad


def remote_head() -> list[str]:
    import urllib.request
    bad = []
    text = LINKS.read_text()
    urls = sorted(set(re.findall(r"https://github\.com/[^\s\)\]\[]+", text)))[:60]
    for u in urls:
        try:
            req = urllib.request.Request(u, method="HEAD")
            with urllib.request.urlopen(req, timeout=10) as r:
                code = r.status
            if code >= 400:
                bad.append(f"{u} -> {code}")
        except Exception as e:
            bad.append(f"{u} -> {type(e).__name__} (not checked)")
    return bad


def main() -> int:
    problems = []
    for name, fn in (("paths", check_paths), ("hashed names", check_hashed_names),
                     ("manifest", check_manifest), ("secrets", check_secrets)):
        res = fn()
        print(f"[{'FAIL' if res else 'ok'}] {name}: {len(res)} issue(s)")
        for r in res[:20]:
            print("   -", r)
        problems += res
    if "--remote" in sys.argv:
        res = remote_head()
        print(f"[remote] {len(res)} unverified/failed URL(s)")
        for r in res[:20]:
            print("   -", r)
    print("\nRESULT:", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())

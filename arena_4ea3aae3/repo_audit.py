"""Read-only repository-health audit for SaveHumanity (session arena/4ea3aae3).

Stdlib-only, offline, deterministic. It answers the questions that keep
coming up in review ("how much clutter / duplication / risk is tracked in
git right now?") without touching a single tracked file:

* census of tracked files by top-level directory and extension;
* root-directory clutter (session logs, duplicate master-links, ...);
* GitHub Actions workflow census (total / scheduled / contents:write /
  duplicate display names) -- the push-race surface;
* tracked files over a size threshold (the intentional DB is allowlisted);
* test-like ``*.py`` files outside ``tests/`` (never collected by CI, since
  ``pytest.ini`` sets ``testpaths = tests``);
* duplicate basenames (same stem tracked in many trees);
* secret *shape* scan: tracked credential-looking filenames, and complete
  PEM private-key blocks (BEGIN + >=3 base64 body lines + END). It NEVER
  prints key material, values, or line contents -- file names and counts only.

Usage:
    python3 arena_4ea3aae3/repo_audit.py            # human summary
    python3 arena_4ea3aae3/repo_audit.py --json      # machine-readable
    python3 arena_4ea3aae3/repo_audit.py --strict    # exit 1 on hard findings

Hard findings under ``--strict`` (exit 1):
    tracked credential filenames, complete PEM blocks, or >N workflows
    with ``contents: write`` (default N=20, see --max-write-workflows).
Everything else is reported, not failed: this repo carries intentional
large artifacts (data/savehumanity.db) and legacy per-session trees that
only the integration agent may remove (see AGENT_COORDINATION.md).
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import subprocess
import sys
from pathlib import Path

SECRET_NAME_RE = re.compile(
    r"(^\.env($|\.)|\.pem$|\.key$|private[_-]?key|credentials\.json$|\.p12$|\.pfx$)",
    re.IGNORECASE,
)
BEGIN_RE = re.compile(r"-----BEGIN [^-]*PRIVATE KEY-----")
END_RE = re.compile(r"-----END [^-]*PRIVATE KEY-----")
B64_RE = re.compile(r"^[A-Za-z0-9+/=]{20,}$")
# Tracked on purpose (see .gitignore note): ledger + price-time series DB.
SIZE_ALLOWLIST = {"data/savehumanity.db"}
# Placeholder-only env template (values verified empty by
# tests/test_repo_security_hygiene.py); name matches SECRET_NAME_RE's .env.
# branch, so exempt precisely this file rather than weakening the pattern.
SECRET_NAME_EXEMPT = {".env.example"}
TEXT_SUFFIXES = {".py", ".md", ".yml", ".yaml", ".json", ".txt", ".html", ".toml", ".ini", ".cfg"}


def tracked_files(root: Path) -> list[str]:
    """Tracked paths via git; fall back to walk when .git is unavailable."""
    try:
        out = subprocess.run(
            ["git", "ls-files"], cwd=root, capture_output=True, text=True, timeout=120,
        )
        if out.returncode == 0 and out.stdout.strip():
            return sorted(out.stdout.splitlines())
    except (OSError, subprocess.SubprocessError):
        pass
    return sorted(
        str(p.relative_to(root))
        for p in root.rglob("*")
        if p.is_file() and ".git" not in p.parts
    )


def complete_pem_blocks(path: Path) -> int:
    """Count complete PEM private-key blocks WITHOUT ever returning content.

    A block counts only with a BEGIN line, >=3 base64-looking body lines
    (>=20 chars), and a matching END line. Code that merely *constructs*
    PEM strings (signing helpers) or test fixtures built from RFC seeds
    therefore scores 0 body lines / no END and is not flagged.
    """
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return 0
    blocks = 0
    body = 0
    in_block = False
    for line in lines:
        s = line.strip().strip("\"'`,")
        if BEGIN_RE.search(s):
            in_block, body = True, 0
            continue
        if in_block and END_RE.search(s):
            if body >= 3:
                blocks += 1
            in_block, body = False, 0
            continue
        if in_block and B64_RE.match(s):
            body += 1
    return blocks


def workflow_census(root: Path, files: list[str]) -> dict:
    workflows = [f for f in files if f.startswith(".github/workflows/") and f.endswith((".yml", ".yaml"))]
    names: collections.Counter[str] = collections.Counter()
    scheduled = push_main = write_perm = 0
    for rel in workflows:
        text = (root / rel).read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"^name:\s*(.+)$", text, re.M)
        if m:
            names[m.group(1).strip().strip("\"'")] += 1
        scheduled += int("schedule:" in text)
        push_main += int(bool(re.search(r"push:[\s\S]{0,300}?branches:[^\n]*main", text)))
        write_perm += int("contents: write" in text)
    return {
        "total": len(workflows),
        "scheduled": scheduled,
        "push_to_main": push_main,
        "contents_write": write_perm,
        "duplicate_names": {k: v for k, v in sorted(names.items()) if v > 1},
    }


def audit(root: Path, large_mb: float = 5.0) -> dict:
    root = root.resolve()
    files = tracked_files(root)
    by_top = collections.Counter(f.split("/")[0] for f in files)
    by_ext = collections.Counter(Path(f).suffix.lower() or "(none)" for f in files)
    root_files = [f for f in files if "/" not in f]
    stems: dict[str, list[str]] = collections.defaultdict(list)
    for f in files:
        stems[Path(f).stem].append(f)
    large = []
    for f in files:
        p = root / f
        try:
            size = p.stat().st_size
        except OSError:
            continue
        if size > large_mb * 1_000_000 and f not in SIZE_ALLOWLIST:
            large.append({"path": f, "bytes": size})
    pem_hits = []
    for f in files:
        if Path(f).suffix.lower() in TEXT_SUFFIXES:
            n = complete_pem_blocks(root / f)
            if n:
                pem_hits.append({"path": f, "blocks": n})
    return {
        "tracked_files": len(files),
        "by_top_dir": dict(by_top.most_common()),
        "by_extension_top": dict(by_ext.most_common(15)),
        "root_files": len(root_files),
        "root_session_logs": sum(1 for f in root_files if f.startswith("SESSION_LOG")),
        "root_supreme_master_links": sum(1 for f in root_files if f.startswith("SUPREME")),
        "duplicate_stems_over_3": len([1 for v in stems.values() if len(v) > 3]),
        "workflows": workflow_census(root, files),
        "large_tracked_over_threshold": sorted(large, key=lambda d: -d["bytes"]),
        "large_threshold_mb": large_mb,
        "test_like_py_outside_tests": sorted(
            f for f in files
            if f.endswith(".py") and "test_" in Path(f).name and not f.startswith("tests/")
        ),
        "secret_named_tracked_files": [
            f for f in files
            if Path(f).name not in SECRET_NAME_EXEMPT and SECRET_NAME_RE.search(Path(f).name)
        ],
        "complete_pem_blocks": pem_hits,
    }


def hard_findings(report: dict, max_write_workflows: int = 20) -> list[str]:
    problems = []
    if report["secret_named_tracked_files"]:
        problems.append(f"tracked credential-named files: {report['secret_named_tracked_files']}")
    if report["complete_pem_blocks"]:
        problems.append(f"complete PEM private-key blocks: {report['complete_pem_blocks']}")
    if report["workflows"]["contents_write"] > max_write_workflows:
        problems.append(
            f"{report['workflows']['contents_write']} workflows hold contents:write "
            f"(max {max_write_workflows}); see REVIEW.md workflow-consolidation plan"
        )
    return problems


def format_summary(report: dict) -> str:
    w = report["workflows"]
    lines = [
        "SaveHumanity repo-health audit (read-only)",
        f"  tracked files:              {report['tracked_files']}",
        f"  root files:                 {report['root_files']} "
        f"(SESSION_LOG*: {report['root_session_logs']}, SUPREME*: {report['root_supreme_master_links']})",
        f"  duplicate basenames (>3):   {report['duplicate_stems_over_3']}",
        f"  test-like .py outside tests/: {len(report['test_like_py_outside_tests'])} (never run by CI)",
        f"  workflows: {w['total']} total, {w['scheduled']} scheduled, "
        f"{w['push_to_main']} push-to-main, {w['contents_write']} contents:write"
        + (f", duplicate names: {w['duplicate_names']}" if w["duplicate_names"] else ""),
        f"  tracked >{report['large_threshold_mb']:.0f}MB (DB allowlisted): {len(report['large_tracked_over_threshold'])}",
    ]
    for entry in report["large_tracked_over_threshold"][:10]:
        lines.append(f"    {entry['bytes'] / 1e6:8.1f} MB  {entry['path']}")
    lines.append(f"  secret-named tracked files: {report['secret_named_tracked_files'] or 'none'}")
    lines.append(f"  complete PEM key blocks:    {report['complete_pem_blocks'] or 'none'}")
    lines.append("  top dirs: " + ", ".join(f"{k}:{v}" for k, v in list(report["by_top_dir"].items())[:8]))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=".", help="repo root (default: cwd)")
    ap.add_argument("--json", action="store_true", help="emit JSON instead of a summary")
    ap.add_argument("--strict", action="store_true", help="exit 1 on hard findings")
    ap.add_argument("--max-write-workflows", type=int, default=20)
    ap.add_argument("--large-mb", type=float, default=5.0)
    args = ap.parse_args(argv)
    report = audit(Path(args.root), large_mb=args.large_mb)
    print(json.dumps(report, indent=2, sort_keys=True) if args.json else format_summary(report))
    if args.strict:
        problems = hard_findings(report, args.max_write_workflows)
        for p in problems:
            print(f"HARD FINDING: {p}", file=sys.stderr)
        return 1 if problems else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

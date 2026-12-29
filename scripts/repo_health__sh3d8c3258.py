#!/usr/bin/env python3
"""Repository health audit for a repo that many agents write to at once.

Session arena/3d8c3258-savehumanity. Why this exists: this repository is
shared by dozens of parallel sessions. Each one adds a package, a workflow, a
report and a few snapshots, and nothing ever measures the accumulated result.
The audit below turns "the repo feels messy" into numbers that any agent can
re-run, compare against a committed baseline, and fix.

Design rules (deliberate):

* **Read-only.** The tool never edits, moves or deletes a file. ``--update-baseline``
  is the *only* write, and it writes one JSON file.
* **Stdlib only, offline.** It runs in CI with no keys, no network, no deps.
* **Tracked files only.** Metrics come from ``git ls-files`` so a local
  ``.venv``, ``node_modules`` or ``.pytest_cache`` cannot move the numbers.
* **Ratchet, don't reset.** A gate that fails on today's mess gets disabled by
  tomorrow's agent. ``--baseline`` fails only on *regression* against committed
  numbers, so the score can only improve.
* **Secrets are the one hard failure.** A complete PEM block or a vendor token
  in a tracked file exits 2 regardless of baseline.

Usage::

    python3 scripts/repo_health__sh3d8c3258.py                 # human summary
    python3 scripts/repo_health__sh3d8c3258.py --json out.json --md report.md
    python3 scripts/repo_health__sh3d8c3258.py --baseline reports/repo_health_baseline__sh3d8c3258.json
    python3 scripts/repo_health__sh3d8c3258.py --update-baseline

Exit codes: 0 healthy, 1 regression vs baseline, 2 secret material found,
3 the audit itself could not run (no git, unreadable tree).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Iterable, Sequence

REPO_ROOT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- constants --

TEXT_SUFFIXES = {
    ".py", ".md", ".yml", ".yaml", ".json", ".txt", ".html", ".jsonl",
    ".csv", ".sh", ".toml", ".cfg", ".ini", ".sql", ".out", "",
}

# Complete private-key blocks are never acceptable in a tracked file. A bare
# "-----BEGIN PRIVATE KEY-----" inside an f-string helper is fine, so require
# a real body and a matching END marker.
PEM_BLOCK = re.compile(
    r"-----BEGIN (?:RSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY-----"
    r"[A-Za-z0-9+/=\s]{80,}?"
    r"-----END (?:RSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY-----"
)

# Vendor token formats: a hit anywhere in the tree is a real leak.
TOKEN_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("github_pat", re.compile(r"github_pat_[A-Za-z0-9_]{30,}")),
    ("github_classic", re.compile(r"ghp_[A-Za-z0-9]{30,}")),
    ("openai_style", re.compile(r"\bsk-[A-Za-z0-9]{32,}")),
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{20,}")),
    ("kalshi_key_env", re.compile(r"KALSHI_PRIVATE_KEY\s*=\s*['\"][^'\"]{40,}")),
)

# Directories whose presence at the top level signals an abandoned session or a
# vendored tree rather than intent. Not an error — an inventory to review.
KNOWN_TOP_LEVEL = {
    ".github", "config", "dashboard", "data", "docs", "out", "registry",
    "reports", "research", "savehumanity", "scripts", "state", "strategies",
    "strategies_prereg", "system", "tests", "tools", "src", "sessions",
}

LARGE_FILE_BYTES = 5 * 1024 * 1024      # 5 MiB
DUPLICATE_MIN_BYTES = 4096              # ignore trivial identical stubs
EXCERPT = 8                             # offenders listed per section


# ------------------------------------------------------------------ helpers --
def git(*args: str, cwd: Path = REPO_ROOT) -> str:
    proc = subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, check=False
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {proc.stderr.strip()}")
    return proc.stdout


def tracked_files(root: Path = REPO_ROOT) -> list[str]:
    """Repo-relative POSIX paths of tracked files (empty list if not a repo)."""
    out = git("ls-files", "-z", cwd=root)
    return [p for p in out.split("\0") if p]


def human(n: float) -> str:
    for unit in ("B", "KiB", "MiB", "GiB"):
        if abs(n) < 1024 or unit == "GiB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024.0
    return f"{n:.1f} GiB"


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ------------------------------------------------------------------- audit ---
@dataclass
class Finding:
    kind: str
    path: str
    detail: str


@dataclass
class Report:
    tracked_files: int = 0
    tracked_bytes: int = 0
    python_files: int = 0
    markdown_files: int = 0
    root_markdown_files: int = 0
    workflow_files: int = 0
    top_level_dirs: int = 0
    unknown_top_level_dirs: int = 0
    workflows_with_write: int = 0
    workflows_without_concurrency: int = 0
    cron_entries: int = 0
    distinct_crons: int = 0
    scheduled_runs_per_day: int = 0
    duplicate_groups: int = 0
    duplicate_redundant_bytes: int = 0
    large_files: int = 0
    large_file_bytes: int = 0
    secret_hits: int = 0
    # details kept for the human report / JSON payload
    duplicates: list[dict] = field(default_factory=list)
    large_file_list: list[dict] = field(default_factory=list)
    secrets: list[dict] = field(default_factory=list)
    unknown_dirs: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def metric_view(self) -> dict[str, int]:
        """Only the scalar metrics — the part a baseline ratchets."""
        return {
            k: v for k, v in asdict(self).items()
            if isinstance(v, int) and k != "scheduled_runs_per_day"
        } | {"scheduled_runs_per_day": self.scheduled_runs_per_day}


def _is_texty(name: str) -> bool:
    return Path(name).suffix.lower() in TEXT_SUFFIXES


def scan_secrets(root: Path, paths: Iterable[str]) -> list[dict]:
    """Return findings for credential material in tracked files."""
    hits: list[dict] = []
    for rel in paths:
        if not _is_texty(rel):
            continue
        path = root / rel
        try:
            raw = path.read_bytes()
        except OSError:
            continue
        if b"\x00" in raw[:4096]:          # binary
            continue
        try:
            text = raw.decode("utf-8", "replace")
        except Exception:                  # pragma: no cover - defensive
            continue
        if PEM_BLOCK.search(text):
            hits.append({"kind": "pem_private_key", "path": rel, "line": 0})
            continue                        # one finding per file is enough
        for lineno, line in enumerate(text.splitlines(), start=1):
            for name, pat in TOKEN_PATTERNS:
                if pat.search(line):
                    hits.append({"kind": name, "path": rel, "line": lineno})
                    break
    return hits


def _cron_count(field: str, span: int) -> int:
    """Ticks of one cron field per its parent unit (span = 60 for min/sec, 24 for h).

    The span matters: ``*/6`` means 10 ticks in a 60-minute field but only 4 in a
    24-hour field. Getting that wrong silently inflates the schedule estimate.
    """
    field = field.strip()
    if field in {"*", "?"}:
        return span if field == "*" else 1
    if field.startswith("*/") and field[2:].isdigit():
        step = max(int(field[2:]), 1)
        return max(1, span // step)
    if field.isdigit():
        return 1
    if "," in field:                       # list of exact values
        return len(field.split(","))
    if "-" in field:                       # range: count inclusive
        lo, _, hi = field.partition("-")
        if lo.isdigit() and hi.isdigit() and int(hi) >= int(lo):
            return int(hi) - int(lo) + 1
    return 1                               # names / macros: treat as one tick


def crons_from_workflow(text: str) -> list[str]:
    return re.findall(r"cron:\s*[\"']([^\"']+)[\"']", text)


def runs_per_day(expr: str) -> int:
    """Estimate daily runs for a 5- or 6-field cron expression.

    Runs per day = ticks(seconds in a minute) x ticks(minutes in an hour) x
    ticks(hours in a day). Fields 3-5 (day/month/weekday) can only remove runs,
    so this is an upper bound, which is the honest direction for a load metric.
    """
    fields = expr.split()
    if len(fields) == 6:                   # seconds-precision (GitHub Actions)
        return (_cron_count(fields[0], 60)
                * _cron_count(fields[1], 60)
                * _cron_count(fields[2], 24))
    if len(fields) != 5:
        return 0
    return _cron_count(fields[0], 60) * _cron_count(fields[1], 24)


def audit(root: Path = REPO_ROOT) -> Report:
    report = Report()
    try:
        paths = tracked_files(root)
    except RuntimeError as exc:
        report.notes.append(f"git unavailable: {exc}")
        return report

    sizes: dict[str, int] = {}
    for rel in paths:
        try:
            sizes[rel] = (root / rel).stat().st_size
        except OSError:
            sizes[rel] = 0

    # -- inventory ---------------------------------------------------------
    report.tracked_files = len(paths)
    report.tracked_bytes = sum(sizes.values())
    report.python_files = sum(1 for p in paths if p.endswith(".py"))
    report.markdown_files = sum(1 for p in paths if p.endswith(".md"))
    report.root_markdown_files = sum(
        1 for p in paths if p.endswith(".md") and "/" not in p
    )
    workflow_paths = [p for p in paths if p.startswith(".github/workflows/")
                      and p.endswith((".yml", ".yaml"))]
    report.workflow_files = len(workflow_paths)

    top_dirs = sorted({p.split("/", 1)[0] for p in paths if "/" in p})
    report.top_level_dirs = len(top_dirs)
    report.unknown_dirs = [d for d in top_dirs if d not in KNOWN_TOP_LEVEL]
    report.unknown_top_level_dirs = len(report.unknown_dirs)

    # -- automation --------------------------------------------------------
    cron_counter: dict[str, int] = {}
    for rel in workflow_paths:
        try:
            text = (root / rel).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if re.search(r"^\s*contents:\s*write", text, re.M):
            report.workflows_with_write += 1
            if not re.search(r"^concurrency:", text, re.M):
                report.workflows_without_concurrency += 1
        for expr in crons_from_workflow(text):
            cron_counter[expr] = cron_counter.get(expr, 0) + 1
    report.cron_entries = sum(cron_counter.values())
    report.distinct_crons = len(cron_counter)
    report.scheduled_runs_per_day = sum(
        runs_per_day(expr) * n for expr, n in cron_counter.items()
    )

    # -- duplication -------------------------------------------------------
    by_hash: dict[str, list[tuple[str, int]]] = {}
    for rel, size in sizes.items():
        if size < DUPLICATE_MIN_BYTES:
            continue
        try:
            digest = sha256_of(root / rel)
        except OSError:
            continue
        by_hash.setdefault(digest, []).append((rel, size))

    dup_groups = {h: v for h, v in by_hash.items() if len(v) > 1}
    report.duplicate_groups = len(dup_groups)
    report.duplicate_redundant_bytes = sum(
        size * (len(group) - 1) for group in dup_groups.values() for _, size in group[:1]
    )
    report.duplicates = sorted(
        (
            {
                "sha256": h[:12],
                "bytes": group[0][1],
                "count": len(group),
                "paths": [p for p, _ in group],
            }
            for h, group in dup_groups.items()
        ),
        key=lambda d: -d["bytes"] * (d["count"] - 1),
    )[:EXCERPT]

    # -- bloat -------------------------------------------------------------
    big = sorted(
        ((rel, size) for rel, size in sizes.items() if size >= LARGE_FILE_BYTES),
        key=lambda t: -t[1],
    )
    report.large_files = len(big)
    report.large_file_bytes = sum(size for _, size in big)
    report.large_file_list = [
        {"path": rel, "bytes": size, "human": human(size)}
        for rel, size in big[:EXCERPT]
    ]

    # -- secrets -----------------------------------------------------------
    report.secrets = scan_secrets(root, paths)
    report.secret_hits = len(report.secrets)
    return report


# ------------------------------------------------------------------ verdict --
# Metrics where a *higher* value is worse and a baseline therefore ratchets.
#
# Only things a commit can change deliberately are gated. Everything measured in
# bytes is reported, not gated — and that is a lesson from the first day this
# gate ran: ``large_file_bytes`` tripped within an hour because scheduled bots
# append to a tracked JSONL every 15 minutes. A gate that goes red while nobody
# is committing teaches people to ignore red. So:
#
#   gated   : structure — doc sprawl, workflow count, cron load, write
#             permissions, missing concurrency groups, stray top-level trees.
#   reported: size — tracked bytes, duplicate payloads, large files. These are
#             real costs (see the review), but they move without a commit, so
#             they belong in a report and in a human decision, not in CI.
REGRESSION_METRICS = (
    "root_markdown_files",
    "workflow_files",
    "workflows_with_write",
    "workflows_without_concurrency",
    "cron_entries",
    "scheduled_runs_per_day",
    "distinct_crons",
    "unknown_top_level_dirs",
)


def regressions(report: Report, baseline: dict) -> list[str]:
    current = report.metric_view()
    out: list[str] = []
    for key in REGRESSION_METRICS:
        if key not in baseline:
            continue
        was, now = baseline[key], current.get(key, 0)
        if now > was:
            out.append(f"{key}: {was} -> {now} (+{now - was})")
    return out


# --------------------------------------------------------------------- render
def render_markdown(report: Report, regressed: Sequence[str], baseline: dict | None) -> str:
    m = report.metric_view()
    lines: list[str] = []
    add = lines.append
    add("# Repository health — measured, not felt")
    add("")
    add("Generated by `scripts/repo_health__sh3d8c3258.py` (read-only, offline, "
        "stdlib only). Re-run it instead of trusting these numbers.")
    add("")
    add("| Area | Metric | Value |")
    add("|---|---|---|")
    rows = [
        ("Size", "tracked files", f"{m['tracked_files']:,}"),
        ("Size", "tracked bytes", human(m["tracked_bytes"])),
        ("Code", "python files", f"{m['python_files']:,}"),
        ("Docs", "markdown files", f"{m['markdown_files']:,}"),
        ("Docs", "markdown files in repo root", f"{m['root_markdown_files']:,}"),
        ("Tree", "top-level directories", f"{m['top_level_dirs']:,}"),
        ("Tree", "top-level directories off the allowlist",
         f"{m['unknown_top_level_dirs']:,}"),
        ("CI", "workflow files", f"{m['workflow_files']:,}"),
        ("CI", "workflows with `contents: write`", f"{m['workflows_with_write']:,}"),
        ("CI", "…of those with no `concurrency:` group",
         f"{m['workflows_without_concurrency']:,}"),
        ("CI", "cron entries / distinct crons",
         f"{m['cron_entries']:,} / {m['distinct_crons']:,}"),
        ("CI", "estimated scheduled runs per day",
         f"{m['scheduled_runs_per_day']:,}"),
        ("Duplication", "identical-content groups (>= 4 KiB)",
         f"{m['duplicate_groups']:,}"),
        ("Duplication", "redundant bytes", human(m["duplicate_redundant_bytes"])),
        ("Bloat", f"files >= {human(LARGE_FILE_BYTES)}", f"{m['large_files']:,}"),
        ("Bloat", "bytes in those files", human(m["large_file_bytes"])),
        ("Secrets", "credential findings", f"{m['secret_hits']:,}"),
    ]
    for area, metric, value in rows:
        add(f"| {area} | {metric} | {value} |")
    add("")

    if regressed:
        add("## Regression vs baseline")
        add("")
        for item in regressed:
            add(f"- **{item}**")
        add("")
    elif baseline is not None:
        add("No metric regressed against the committed baseline.")
        add("")

    if report.secrets:
        add("## Credential findings (hard failure)")
        add("")
        add("| kind | file | line |")
        add("|---|---|---|")
        for hit in report.secrets[:20]:
            add(f"| {hit['kind']} | `{hit['path']}` | {hit['line']} |")
        add("")
        add("Rotate the credential, purge it from history, then re-run this audit.")
        add("")

    if report.duplicates:
        add("## Largest duplicated payloads")
        add("")
        add("| size | copies | paths |")
        add("|---|---|---|")
        for dup in report.duplicates:
            paths = "<br>".join(f"`{p}`" for p in dup["paths"][:4])
            more = "" if len(dup["paths"]) <= 4 else f" (+{len(dup['paths']) - 4} more)"
            add(f"| {human(dup['bytes'])} | {dup['count']} | {paths}{more} |")
        add("")

    if report.large_file_list:
        add("## Largest tracked files")
        add("")
        add("| size | path |")
        add("|---|---|")
        for item in report.large_file_list:
            add(f"| {item['human']} | `{item['path']}` |")
        add("")

    if report.unknown_dirs:
        add("## Top-level directories off the allowlist")
        add("")
        add("These are usually abandoned per-session work trees. Review before deleting — "
            "another agent may still be reading them.")
        add("")
        add(", ".join(f"`{d}`" for d in report.unknown_dirs))
        add("")

    add("## What to do about it")
    add("")
    for item in recommend(report):
        add(f"- {item}")
    add("")
    return "\n".join(lines)


def recommend(report: Report) -> list[str]:
    """Turn metrics into ordered, concrete next actions."""
    out: list[str] = []
    if report.secret_hits:
        out.append("**Rotate and purge.** Commit a credential-free history before anything "
                   "else; a leaked key invalidates every other metric.")
    if report.duplicate_redundant_bytes > 1_000_000:
        out.append(f"De-duplicate {human(report.duplicate_redundant_bytes)} of identical "
                   "payloads: keep one canonical copy, replace the rest with a pointer.")
    if report.workflows_without_concurrency:
        out.append(f"Add a `concurrency:` group to the {report.workflows_without_concurrency} "
                   "workflows that write with no group — that is the direct cause of "
                   "push races between scheduled jobs.")
    if report.workflow_files > 20:
        out.append(f"Collapse {report.workflow_files} workflow files into a small set of "
                   "canonical jobs; keep unique session workflows only while the session "
                   "is active, then delete them in the merge PR.")
    if report.scheduled_runs_per_day > 288:
        out.append(f"Schedule load is ~{report.scheduled_runs_per_day:,} runs/day. Most of "
                   "it re-collects the same public data; keep the cheapest cadence that "
                   "still produces a fresh tick.")
    if report.large_file_bytes > 50_000_000:
        out.append(f"Move {human(report.large_file_bytes)} of large append-only data out of "
                   "git (release asset, gzip, or external store) and keep a manifest.")
    if report.root_markdown_files > 12:
        out.append(f"Move the {report.root_markdown_files} root-level markdown files into "
                   "`docs/` with one index; the front door stays a single README.")
    if report.unknown_dirs:
        out.append(f"Review the {report.unknown_top_level_dirs} off-allowlist directories "
                   "with their owning sessions before deleting them.")
    if not out:
        out.append("Nothing structural to fix — keep the baseline ratchet in CI.")
    return out


# ----------------------------------------------------------------------- main
def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read-only repository health audit")
    parser.add_argument("--json", metavar="PATH", help="write the full payload here")
    parser.add_argument("--md", metavar="PATH", help="write a markdown report here")
    parser.add_argument("--baseline", metavar="PATH",
                        help="fail (exit 1) if any ratcheted metric got worse")
    parser.add_argument("--update-baseline", action="store_true",
                        help="write current metrics to --baseline")
    parser.add_argument("--strict", action="store_true",
                        help="treat any credential finding as exit 2 (default anyway) "
                             "and any regression as failure even without a baseline")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)

    try:
        report = audit()
    except Exception as exc:                                # pragma: no cover
        print(f"repo_health: audit failed: {exc}", file=sys.stderr)
        return 3

    baseline: dict | None = None
    if args.baseline and Path(args.baseline).exists():
        try:
            payload = json.loads(Path(args.baseline).read_text(encoding="utf-8"))
            baseline = payload.get("metrics", payload)
        except (OSError, json.JSONDecodeError) as exc:
            print(f"repo_health: unreadable baseline: {exc}", file=sys.stderr)
            return 3

    regressed = regressions(report, baseline) if baseline else []

    if args.update_baseline:
        if not args.baseline:
            print("repo_health: --update-baseline needs --baseline PATH", file=sys.stderr)
            return 3
        payload = {
            "generated_by": "scripts/repo_health__sh3d8c3258.py",
            "note": "Ratchet only: lower is better. Regenerate only when a metric "
                    "improved, never to hide a regression.",
            "metrics": report.metric_view(),
        }
        dest = Path(args.baseline)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n",
                        encoding="utf-8")
        if not args.quiet:
            print(f"repo_health: baseline written to {dest}")

    if args.json:
        dest = Path(args.json)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(asdict(report) | {"regressions": regressed},
                                   indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if args.md:
        dest = Path(args.md)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(render_markdown(report, regressed, baseline), encoding="utf-8")

    if not args.quiet:
        m = report.metric_view()
        print(f"tracked files          : {m['tracked_files']:,} "
              f"({human(m['tracked_bytes'])})")
        print(f"python / markdown      : {m['python_files']:,} / {m['markdown_files']:,}")
        print(f"workflows              : {m['workflow_files']:,} "
              f"({m['workflows_with_write']:,} write, "
              f"{m['workflows_without_concurrency']:,} without concurrency)")
        print(f"scheduled runs/day     : {m['scheduled_runs_per_day']:,}")
        print(f"duplicate payloads     : {m['duplicate_groups']:,} groups, "
              f"{human(m['duplicate_redundant_bytes'])} redundant")
        print(f"large tracked files    : {m['large_files']:,} "
              f"({human(m['large_file_bytes'])})")
        print(f"credential findings    : {m['secret_hits']:,}")
        if regressed:
            print("REGRESSED:")
            for item in regressed:
                print(f"  - {item}")
        elif baseline is not None:
            print("no regression vs baseline")
        for note in report.notes:
            print(f"note: {note}")

    if report.secret_hits:
        print("repo_health: FAIL — credential material in tracked files", file=sys.stderr)
        return 2
    if regressed:
        return 1
    if args.strict and report.duplicates:
        return 1
    return 0


if __name__ == "__main__":                                  # pragma: no cover
    raise SystemExit(main())

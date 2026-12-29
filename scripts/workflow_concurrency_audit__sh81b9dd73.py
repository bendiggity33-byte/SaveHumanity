#!/usr/bin/env python3
"""Read-only GitHub Actions concurrency / push-race audit (session sh_81b9dd73).

Reads ``.github/workflows/*.yml`` and reports, per workflow:
  * triggers and cron schedules, with an estimated scheduled runs/day;
  * whether the workflow writes to git (``git push`` in a run step, or
    ``contents: write`` permission);
  * whether it declares a ``concurrency`` group.

A scheduled workflow that pushes to git without a concurrency group can race
with other scheduled writers on the same branch (the failure mode behind
incident #182). This script only reads files. It makes no network calls, reads
no secrets, and never edits a workflow.

Usage:
    python scripts/workflow_concurrency_audit__sh81b9dd73.py \
        --workflows-dir .github/workflows --out-dir research/arena-81b9dd73-savehumanity
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    import yaml  # PyYAML, listed in requirements via transitive installs in CI
except ImportError:  # pragma: no cover - environment guard
    print("PyYAML is required: pip install pyyaml", file=sys.stderr)
    raise

SESSION = "sh_81b9dd73"


# ---------------------------------------------------------------- cron maths
def _expand_field(field: str, lo: int, hi: int) -> list[int]:
    """Expand one cron field into the sorted list of values it matches.

    Supports ``*``, ``*/n``, ``a``, ``a-b``, ``a-b/n`` and comma lists of these.
    Raises ValueError on anything else so bad cron strings surface loudly.
    """
    values: set[int] = set()
    for part in field.split(","):
        part = part.strip()
        if not part:
            raise ValueError(f"empty cron element in {field!r}")
        step = 1
        if "/" in part:
            part, step_s = part.split("/", 1)
            step = int(step_s)
            if step <= 0:
                raise ValueError(f"non-positive step in {field!r}")
        if part == "*":
            start, end = lo, hi
        elif "-" in part:
            a, b = part.split("-", 1)
            start, end = int(a), int(b)
        else:
            start = int(part)
            end = hi if step != 1 else start
        if not (lo <= start <= hi and lo <= end <= hi):
            raise ValueError(f"cron value out of range in {field!r}")
        values.update(range(start, end + 1, step))
    return sorted(values)


def cron_runs_per_day(expr: str) -> float:
    """Estimate how many times a 5-field cron expression fires per day.

    Minutes x hours give the daily firings. Day-of-month and day-of-week
    restrictions scale that by their share of the calendar (an estimate).
    """
    fields = expr.split()
    if len(fields) != 5:
        raise ValueError(f"expected 5 cron fields, got {len(fields)}: {expr!r}")
    minute, hour, dom, month, dow = fields
    per_day = len(_expand_field(minute, 0, 59)) * len(_expand_field(hour, 0, 23))
    if dom != "*":
        per_day *= len(_expand_field(dom, 1, 31)) / 30.44
    if month != "*":
        per_day *= len(_expand_field(month, 1, 12)) / 12.0
    if dow != "*":
        per_day *= len(_expand_field(dow, 0, 7)) / 7.0
    return round(per_day, 2)


# ------------------------------------------------------------- classification
def _triggers(on_block) -> list[str]:
    if on_block is None:
        return []
    if isinstance(on_block, str):
        return [on_block]
    if isinstance(on_block, list):
        return [str(x) for x in on_block]
    if isinstance(on_block, dict):
        return [str(k) for k in on_block.keys()]
    return []


def _schedules(on_block) -> list[str]:
    if not isinstance(on_block, dict):
        return []
    out = []
    for item in on_block.get("schedule") or []:
        if isinstance(item, dict) and item.get("cron"):
            out.append(str(item["cron"]))
    return out


def _run_texts(doc: dict) -> list[str]:
    texts = []
    for job in (doc.get("jobs") or {}).values():
        if not isinstance(job, dict):
            continue
        for step in job.get("steps") or []:
            if isinstance(step, dict) and isinstance(step.get("run"), str):
                texts.append(step["run"])
    return texts


def classify(path: Path, doc: dict) -> dict:
    """Return the audit record for one parsed workflow document."""
    on_block = doc.get(True, doc.get("on"))  # YAML 1.1 parses bare `on` as True
    triggers = _triggers(on_block)
    crons = _schedules(on_block)

    run_texts = _run_texts(doc)
    git_push_in_steps = any("git push" in t for t in run_texts)
    perms = doc.get("permissions")
    contents_write = (perms == "write-all") or (
        isinstance(perms, dict) and perms.get("contents") == "write"
    )
    writes_git = git_push_in_steps or contents_write
    has_concurrency = "concurrency" in doc

    runs_per_day = 0.0
    cron_errors = []
    for c in crons:
        try:
            runs_per_day += cron_runs_per_day(c)
        except ValueError as exc:
            cron_errors.append(str(exc))

    if crons and writes_git and not has_concurrency:
        risk = "HIGH"  # scheduled git writer with no serialisation
    elif crons and writes_git:
        risk = "LOW"
    elif writes_git and not crons:
        risk = "MEDIUM"  # manual or push-triggered writer
    else:
        risk = "NONE"

    return {
        "file": path.name,
        "name": doc.get("name") or path.stem,
        "triggers": triggers,
        "cron": crons,
        "est_scheduled_runs_per_day": round(runs_per_day, 2),
        "git_push_in_steps": git_push_in_steps,
        "contents_write": contents_write,
        "writes_git": writes_git,
        "has_concurrency": has_concurrency,
        "push_race_risk": risk,
        "cron_errors": cron_errors,
    }


def audit_dir(workflows_dir: Path) -> dict:
    records, parse_errors = [], []
    for path in sorted(workflows_dir.glob("*.yml")) + sorted(workflows_dir.glob("*.yaml")):
        try:
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (yaml.YAMLError, UnicodeDecodeError) as exc:
            parse_errors.append({"file": path.name, "error": str(exc).splitlines()[0][:200]})
            continue
        if not isinstance(doc, dict):
            parse_errors.append({"file": path.name, "error": "top level is not a mapping"})
            continue
        records.append(classify(path, doc))

    high = [r for r in records if r["push_race_risk"] == "HIGH"]
    summary = {
        "session": SESSION,
        "workflows_total": len(records) + len(parse_errors),
        "workflows_parsed": len(records),
        "parse_errors": len(parse_errors),
        "scheduled": sum(1 for r in records if r["cron"]),
        "scheduled_git_writers": sum(1 for r in records if r["cron"] and r["writes_git"]),
        "scheduled_git_writers_without_concurrency": len(high),
        "est_scheduled_runs_per_day_all": round(sum(r["est_scheduled_runs_per_day"] for r in records), 2),
        "est_runs_per_day_from_unserialised_writers": round(
            sum(r["est_scheduled_runs_per_day"] for r in high), 2
        ),
    }
    return {
        "summary": summary,
        "high_risk_files": sorted(r["file"] for r in high),
        "parse_errors": parse_errors,
        "records": records,
    }


def render_markdown(result: dict) -> str:
    s = result["summary"]
    lines = [
        f"# Workflow concurrency / push-race audit ({SESSION})",
        "",
        "Generated by `scripts/workflow_concurrency_audit__sh81b9dd73.py` from",
        "`.github/workflows/*.yml`. Read-only. No workflow was edited.",
        "",
        "## Summary",
        "",
        f"- Workflows: {s['workflows_total']} total, {s['workflows_parsed']} parsed, {s['parse_errors']} parse errors",
        f"- Scheduled: {s['scheduled']}; scheduled git writers: {s['scheduled_git_writers']}",
        f"- **Scheduled git writers with NO `concurrency` group: {s['scheduled_git_writers_without_concurrency']}**",
        f"- Estimated scheduled runs/day (all workflows): {s['est_scheduled_runs_per_day_all']}",
        f"- Estimated runs/day from unserialised writers: {s['est_runs_per_day_from_unserialised_writers']}",
        "",
        "Caveat: GitHub only fires `schedule` triggers from the default branch, so",
        "these counts describe what runs once merged to `main`. Runs/day is a",
        "calendar estimate from cron fields, not an observed run count.",
        "",
        "## High-risk files (scheduled + git push + no concurrency)",
        "",
    ]
    lines += [f"- `{f}`" for f in result["high_risk_files"]] or ["- none"]
    lines += ["", "## All workflows", "",
              "| File | Risk | Cron | Est runs/day | Writes git | Concurrency |",
              "|---|---|---|---|---|---|"]
    for r in result["records"]:
        cron = "<br>".join(f"`{c}`" for c in r["cron"]) or "-"
        lines.append(
            f"| `{r['file']}` | {r['push_race_risk']} | {cron} | "
            f"{r['est_scheduled_runs_per_day']} | {'yes' if r['writes_git'] else 'no'} | "
            f"{'yes' if r['has_concurrency'] else 'no'} |"
        )
    if result["parse_errors"]:
        lines += ["", "## Parse errors", ""]
        lines += [f"- `{e['file']}`: {e['error']}" for e in result["parse_errors"]]
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--workflows-dir", default=".github/workflows")
    ap.add_argument("--out-dir", default="")
    args = ap.parse_args(argv)

    result = audit_dir(Path(args.workflows_dir))
    print(json.dumps(result["summary"], indent=2))
    if args.out_dir:
        out = Path(args.out_dir)
        out.mkdir(parents=True, exist_ok=True)
        (out / f"WORKFLOW_CONCURRENCY_AUDIT_{SESSION}.json").write_text(
            json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        (out / f"WORKFLOW_CONCURRENCY_AUDIT_{SESSION}.md").write_text(
            render_markdown(result), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

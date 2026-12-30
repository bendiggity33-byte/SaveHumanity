"""Workflow consolidation guards (session arena/d814528d, Priority 5).

The repository reached 88 workflows with 52 scheduled and 60 writers, most of
them per-session duplicates of the same job, all racing on one SQLite database.
These tests make the consolidated state *stable*: a future agent cannot
quietly re-introduce parallel scheduled writers, an unguarded variable
interpolation, a silent failure path, or a destructive merge shortcut without
a red test that names the rule.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github" / "workflows"

CANONICAL_CYCLE = "4304657a8666b4e7__savehumanity_canonical_cycle__sh76c8e7e5.yml"
PRICE_ARCHIVE = "sh00c4a6f4__price_archive.yml"
ALLOWED_SCHEDULED = {CANONICAL_CYCLE, PRICE_ARCHIVE}


def _workflows() -> list[Path]:
    return sorted(WF.glob("*.yml"))


def _load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def _triggers(path: Path) -> dict:
    data = _load(path)
    on = data.get("on")
    if on is None:
        on = data.get(True)  # PyYAML parses bare `on:` as boolean True
    return on if isinstance(on, dict) else {}


# ---------------------------------------------------------------------------
# one scheduled writer
# ---------------------------------------------------------------------------
def test_only_the_canonical_jobs_are_scheduled():
    scheduled = {p.name for p in _workflows() if "schedule" in _triggers(p)}
    assert scheduled == ALLOWED_SCHEDULED, (
        "unexpected scheduled workflows: "
        f"{sorted(scheduled - ALLOWED_SCHEDULED)}; missing: "
        f"{sorted(ALLOWED_SCHEDULED - scheduled)}. Adding a schedule needs the "
        "consolidation register updated and a reason the canonical cycle cannot "
        "cover the job.")


def test_canonical_cycle_declares_the_shared_write_group():
    data = _load(WF / CANONICAL_CYCLE)
    assert data["concurrency"]["group"] == "savehumanity-write"
    assert data["concurrency"]["cancel-in-progress"] is False


def test_there_is_exactly_one_scheduled_database_writer():
    """Sanity: exactly one scheduled workflow commits the canonical DB."""
    writers = []
    for p in _workflows():
        if "schedule" not in _triggers(p):
            continue
        text = p.read_text()
        if "savehumanity.db" in text and "git push" in text:
            writers.append(p.name)
    assert writers == [CANONICAL_CYCLE], writers


# ---------------------------------------------------------------------------
# retired workflows stay runnable and documented
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("path", _workflows(), ids=lambda p: p.name)
def test_every_workflow_parses_and_has_jobs(path):
    data = _load(path)
    assert isinstance(data, dict), f"{path.name}: not a mapping"
    assert data.get("jobs"), f"{path.name}: no jobs"


@pytest.mark.parametrize("path", _workflows(), ids=lambda p: p.name)
def test_retired_workflows_are_not_scheduled_but_stay_dispatchable(path):
    if path.name in ALLOWED_SCHEDULED:
        return
    triggers = _triggers(path)
    assert "schedule" not in triggers, f"{path.name}: schedule must stay retired"
    # A workflow with no triggers at all would be dead weight nobody can run.
    assert triggers, f"{path.name}: no triggers at all — keep workflow_dispatch"


def _retired_manifest() -> list[str]:
    data = json.loads(
        (ROOT / "docs" / "workflow_consolidation__shd814528d.retired.json").read_text())
    return data["retired"]


def test_retired_manifest_covers_every_now_unscheduled_former_scheduled_workflow():
    manifest = set(_retired_manifest())
    # 88 total = 2 scheduled + 50 retired in P5 + 36 that were always dispatch-only.
    assert len(manifest) == 50, sorted(manifest)
    assert not (manifest & ALLOWED_SCHEDULED), manifest & ALLOWED_SCHEDULED
    for name in manifest:
        assert (WF / name).exists(), f"{name} listed as retired but missing"


def test_retired_workflows_are_dispatchable_and_carry_the_notice():
    problems = []
    for name in _retired_manifest():
        path = WF / name
        triggers = _triggers(path)
        if "schedule" in triggers:
            problems.append(f"{name}: schedule came back")
        if "workflow_dispatch" not in triggers:
            problems.append(f"{name}: lost workflow_dispatch")
        text = path.read_text()
        if "CONSOLIDATION (2026-12-30" not in text:
            problems.append(f"{name}: missing consolidation notice")
        elif CANONICAL_CYCLE not in text and PRICE_ARCHIVE not in text:
            problems.append(f"{name}: notice does not name a successor workflow")
    assert problems == [], problems


def test_register_lists_every_workflow():
    register = (ROOT / "docs" / "WORKFLOW_CONSOLIDATION__shd814528d.md").read_text()
    missing = [p.name for p in _workflows()
               if p.name not in ALLOWED_SCHEDULED and f"`{p.name}`" not in register]
    assert missing == [], f"register missing entries: {missing}"


# ---------------------------------------------------------------------------
# failure visibility
# ---------------------------------------------------------------------------
def test_no_ours_merge_shortcut_anywhere():
    """``git pull -X ours`` silently discards remote updates — never allowed."""
    offenders = [p.name for p in _workflows()
                 if re.search(r"git\s+pull[^#\n]*-X\s*ours", p.read_text())]
    assert offenders == [], offenders


def test_no_indiscriminate_git_add_all():
    """`git add -A` with no paths can commit unrelated agents' work."""
    offenders = []
    for p in _workflows():
        for line in p.read_text().splitlines():
            if re.search(r"git\s+add\s+(-A|--all)\s*$", line.strip()) or \
                    re.search(r"git\s+add\s+\.\s*$", line.strip()):
                offenders.append(f"{p.name}: {line.strip()}")
    assert offenders == [], offenders


def test_canonical_cycle_makes_pipeline_failure_visible():
    text = (WF / CANONICAL_CYCLE).read_text()
    # the exit code must be captured and acted on
    assert "pipeline_rc" in text
    assert "::error title=canonical pipeline failed::" in text
    assert "Fail the cycle if the pipeline or the ledger failed" in text
    # and the success-path swallow must not come back
    assert "pipeline reported errors; limitations logged in DB, continuing" not in text


def test_canonical_cycle_publishes_a_completion_report():
    text = (WF / CANONICAL_CYCLE).read_text()
    assert "CYCLE_COMPLETION.md" in text
    steps = [s.get("name", "") for s in _load(WF / CANONICAL_CYCLE)["jobs"]["cycle"]["steps"]]
    report_i = next(i for i, n in enumerate(steps) if "completion report" in n.lower())
    commit_i = next(i for i, n in enumerate(steps) if "Commit regenerated" in n)
    assert report_i < commit_i, "the completion report must be written BEFORE the commit step"


def test_canonical_cycle_checks_ledger_and_roi_before_publishing():
    text = (WF / CANONICAL_CYCLE).read_text()
    assert "verify_chain" in text
    assert "regenerate_derived_artifacts.sh" in text


def test_curated_variable_interpolation_never_on_a_command_line():
    """`${{ vars.X }}` interpolated into a `run:` line becomes a dangling flag."""
    offenders = []
    for p in _workflows():
        for line in p.read_text().splitlines():
            stripped = line.strip()
            if stripped.startswith("run:") and "${{ vars." in stripped:
                offenders.append(f"{p.name}: {stripped[:90]}")
    assert offenders == [], offenders

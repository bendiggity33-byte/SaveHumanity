"""Regression guards for the automation safety fixes (Priority 3, session
arena/d141beb3). They read the workflow YAML, so a future edit that re-opens
a race, re-masks a failing test, or makes a data-loss guard non-blocking
fails CI instead of passing silently."""
from __future__ import annotations

import glob
import re
from pathlib import Path

import pytest
import yaml

WF = Path(__file__).resolve().parents[1] / ".github" / "workflows"
WRITE_GROUP = "savehumanity-write"


def _load(path):
    return yaml.safe_load(path.read_text())


def _pushing_workflows():
    return sorted(p for p in WF.glob("*.yml") if "git push" in p.read_text())


@pytest.mark.parametrize("path", _pushing_workflows(), ids=lambda p: p.name)
def test_every_pushing_workflow_shares_the_write_lock(path):
    doc = _load(path)
    conc = doc.get("concurrency")
    assert conc, f"{path.name} pushes to git but declares no concurrency group"
    group = conc["group"] if isinstance(conc, dict) else conc
    assert group == WRITE_GROUP, f"{path.name} uses group {group!r}, not {WRITE_GROUP!r}"
    assert conc.get("cancel-in-progress") is False, \
        f"{path.name}: a running commit must never be cancelled mid-write"


def _all_run_blocks():
    for path in sorted(WF.glob("*.yml")):
        doc = _load(path)
        for job_name, job in (doc.get("jobs") or {}).items():
            for step in job.get("steps") or []:
                if "run" in step:
                    yield path.name, job_name, step.get("name", ""), step["run"], step


def test_no_pytest_pipeline_masks_its_exit_code():
    """`pytest ... | tail` returns tail's status; without pipefail a failing
    test cannot fail the step (found in canonical-cycle, arena d141beb3)."""
    offenders = []
    for fname, job, name, run, _step in _all_run_blocks():
        # only steps that INVOKE pytest (not steps that grep a pytest log file)
        if re.search(r"(?m)(?:-m\s+pytest\b|^\s*pytest\b)[^\n]*\|", run) and "pipefail" not in run:
            offenders.append(f"{fname}:{job}:{name}")
    assert not offenders, offenders


def test_critical_test_and_continuity_steps_are_blocking():
    blocking = {
        "h4f5a488e23a__daily_pipeline.yml": "Unit tests",
        "h2f9a7c3d15__roi_ranking.yml": "Did the last commit drop settlement rows?",
    }
    for fname, step_name in blocking.items():
        doc = _load(WF / fname)
        found = [s for job in doc["jobs"].values() for s in job.get("steps", [])
                 if str(s.get("name", "")).startswith(step_name)]
        assert found, f"{fname}: step {step_name!r} missing"
        for s in found:
            assert not s.get("continue-on-error"), f"{fname}: {step_name!r} must block"


def test_all_workflows_parse():
    for path in glob.glob(str(WF / "*.yml")):
        assert _load(Path(path)) is not None, path

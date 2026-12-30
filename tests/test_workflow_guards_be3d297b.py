"""Workflow guards (session be3d297b, Priority 3). Blocking: part of the full suite.

Two regressions this prevents:
1. Overlapping data writes. Every workflow that commits/pushes data must use the shared
   ``savehumanity-write`` concurrency group with ``cancel-in-progress: false``. Cancelling a
   running writer can leave a half-written DB/ledger commit; separate groups let writers race.
2. Silent test failures. A test command piped into a filter (``| tail``) returns the filter's
   exit code under the default ``bash -e`` shell, so a failing suite passes the step. Any step
   that pipes pytest must set ``pipefail``.
"""
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github" / "workflows"
SHARED = "savehumanity-write"


def _workflows():
    return sorted(WF.glob("*.yml"))


def _committing():
    return [p for p in _workflows() if re.search(r"git push", p.read_text(encoding="utf-8"))]


@pytest.mark.skipif(not WF.exists(), reason="no workflows directory")
def test_there_are_committing_workflows_to_guard():
    assert len(_committing()) >= 10


@pytest.mark.parametrize("path", _committing(), ids=lambda p: p.name)
def test_data_writers_share_one_non_cancelling_group(path):
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    conc = doc.get("concurrency") or {}
    assert conc.get("group") == SHARED, (
        f"{path.name} commits data but is not in the shared '{SHARED}' group; "
        "overlapping writers can corrupt the committed DB/ledger")
    assert conc.get("cancel-in-progress") is False, (
        f"{path.name}: cancel-in-progress must be false for a data writer "
        "(cancelling mid-commit can leave a partial write)")


@pytest.mark.parametrize("path", _workflows(), ids=lambda p: p.name)
def test_pytest_steps_cannot_mask_failures_behind_a_pipe(path):
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    for job in (doc.get("jobs") or {}).values():
        for step in job.get("steps") or []:
            run = str(step.get("run") or "")
            for line in run.splitlines():
                # only lines that INVOKE pytest (not greps over a pytest log file)
                if re.search(r"(?:-m\s+pytest|^\s*pytest)\b[^|]*\|", line):
                    assert "pipefail" in run, (
                        f"{path.name}: step '{step.get('name', '')}' pipes pytest through a filter "
                        "without 'set -o pipefail' — a failing suite would pass this step")

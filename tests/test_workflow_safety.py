"""Workflow safety invariants (audit Priority 7, session arena/c1b7be9a).

* No ours-strategy merge: ``git pull -X ours`` silently kept the local binary
  SQLite DB and dropped remote research updates; conflicts must now fail loud.
* Every workflow that pushes commits joins one non-cancelling concurrency group,
  so DB writers serialize instead of racing.
* Critical test steps can never be marked ``continue-on-error`` and a pytest
  pipeline must run under ``pipefail`` so its exit code is not masked by ``tail``.
"""
import re
from pathlib import Path

import pytest

yaml = pytest.importorskip("yaml")

WF_DIR = Path(__file__).resolve().parents[1] / ".github" / "workflows"
WORKFLOWS = sorted(WF_DIR.glob("*.yml"))


def _text(p):
    return p.read_text()


def _steps(doc):
    for job in (doc.get("jobs") or {}).values():
        for st in job.get("steps") or []:
            yield st


def test_every_workflow_parses():
    for p in WORKFLOWS:
        assert isinstance(yaml.safe_load(_text(p)), dict), p.name


def test_no_ours_strategy_merge_anywhere():
    offenders = [p.name for p in WORKFLOWS if "-X ours" in _text(p) or "-X theirs" in _text(p)]
    assert offenders == []


def test_committing_workflows_share_non_cancelling_group():
    pushers = [p for p in WORKFLOWS if "git push" in _text(p)]
    assert pushers, "expected committing workflows"
    for p in pushers:
        doc = yaml.safe_load(_text(p))
        conc = doc.get("concurrency")
        assert isinstance(conc, dict), f"{p.name}: no concurrency block"
        assert conc.get("group") == "savehumanity-db-writer", p.name
        assert conc.get("cancel-in-progress") is False, p.name


_PYTEST_RUN = re.compile(r"(python3?|\.arena-venv/bin/python)\s+-m\s+pytest")
# Explicitly informational legacy packs may keep continue-on-error; their names say so.
_INFORMATIONAL_OK = ("informational",)


def test_test_steps_are_never_continue_on_error():
    offenders = []
    for p in WORKFLOWS:
        for st in _steps(yaml.safe_load(_text(p))):
            run = str(st.get("run") or "")
            name = str(st.get("name") or "").lower()
            if _PYTEST_RUN.search(run) and st.get("continue-on-error") in (True, "true"):
                if not any(tag in name for tag in _INFORMATIONAL_OK):
                    offenders.append(f"{p.name}:{st.get('name')}")
    assert offenders == []


def test_piped_pytest_runs_under_pipefail():
    offenders = []
    for p in WORKFLOWS:
        for st in _steps(yaml.safe_load(_text(p))):
            run = str(st.get("run") or "")
            if _PYTEST_RUN.search(run) and "|" in run and "pipefail" not in run:
                offenders.append(f"{p.name}:{st.get('name')}")
    assert offenders == []

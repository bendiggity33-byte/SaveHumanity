"""Priority-3 workflow guards (session arena/3cc2740c, 2026-12-30).

Audit findings encoded here:
  * 24 of 61 contents:write workflows had NO concurrency group and 29 had
    unique per-workflow groups — scheduled writers could commit the shared
    SQLite DB / ledgers concurrently and silently lose each other's updates
    (non-fast-forward rejections after the loser committed locally);
  * canonical-cycle piped pytest into `tail` without pipefail — a red suite
    reported green;
  * pipeline.yml pushed artefacts with 4 retries then only WARNED — a run
    whose DB updates never landed still showed success;
  * one scheduled writer ran its unit tests under continue-on-error.

Contract pinned here: EVERY contents:write workflow shares the
`savehumanity-write` serialization group with cancel-in-progress: false;
no pytest step is masked by a pipe or continue-on-error (one documented
informational exception, a read-only audit workflow).
"""
import pathlib
import re

import pytest

WF = pathlib.Path(__file__).resolve().parents[1] / ".github" / "workflows"

# Deliberately informational: read-only audit whose legacy-suite step is
# documented in-file as non-blocking ("known registry mismatch"). It has
# contents: read and never writes. Everything else must block on tests.
MASKED_PYTEST_OK = {"arena-25d88863-read-only__sh-507ea24ad7bba85d.yml"}


def _is_writer(text: str) -> bool:
    return bool(re.search(r"^\s*contents:\s*write\b", text, re.M)
                or re.search(r"permissions:\s*\{[^}]*contents:\s*write\b", text))


def _workflow_files():
    return sorted(WF.glob("*.yml"))


def test_all_workflows_parse_as_yaml():
    yaml = pytest.importorskip("yaml")
    for p in _workflow_files():
        yaml.safe_load(p.read_text(encoding="utf-8"))


def test_every_writer_shares_serialization_group():
    writers = [p for p in _workflow_files() if _is_writer(p.read_text(encoding="utf-8"))]
    assert writers, "expected contents:write workflows to exist"
    offenders = []
    for p in writers:
        text = p.read_text(encoding="utf-8")
        m = re.search(r"^concurrency:\n((?:[ \t]+.*\n)+)", text, re.M)
        if not m:
            offenders.append(f"{p.name}: no top-level concurrency group")
            continue
        block = m.group(1)
        g = re.search(r"group:\s*(\S+)", block)
        c = re.search(r"cancel-in-progress:\s*(\S+)", block)
        if not g or g.group(1) != "savehumanity-write":
            offenders.append(f"{p.name}: group={g.group(1) if g else None}")
        elif not c or c.group(1) != "false":
            offenders.append(f"{p.name}: cancel-in-progress={c.group(1) if c else None}")
    assert not offenders, "writer serialization violations:\n" + "\n".join(offenders)


def test_no_pytest_masked_by_pipe_without_pipefail():
    offenders = []
    for p in _workflow_files():
        lines = p.read_text(encoding="utf-8").splitlines()
        run_block_has_pipefail = "pipefail" in "\n".join(lines)
        for line in lines:
            if "pytest" in line and re.search(r"\|\s*(tail|head)\b", line):
                if not run_block_has_pipefail:
                    offenders.append(f"{p.name}: {line.strip()}")
    assert not offenders, "pytest piped without pipefail:\n" + "\n".join(offenders)


def test_no_pytest_step_under_continue_on_error():
    yaml = pytest.importorskip("yaml")
    offenders = []
    for p in _workflow_files():
        if p.name in MASKED_PYTEST_OK:
            continue
        doc = yaml.safe_load(p.read_text(encoding="utf-8"))
        if not isinstance(doc, dict):
            continue
        for job in (doc.get("jobs") or {}).values():
            if not isinstance(job, dict):
                continue
            for step in job.get("steps") or []:
                if not isinstance(step, dict):
                    continue
                if "pytest" in str(step.get("run") or "") and \
                        step.get("continue-on-error") in (True, "true"):
                    offenders.append(f"{p.name}: step {step.get('name')!r}")
    assert not offenders, "masked pytest steps:\n" + "\n".join(offenders)


def test_pipeline_push_failure_is_loud():
    text = (WF / "pipeline.yml").read_text(encoding="utf-8")
    # The old warn-only terminator must be gone; failure must exit nonzero.
    assert "not pushed after 4 attempts\"\n" not in text.replace("::error::", "")
    assert "::warning::artefacts committed locally but not pushed" not in text
    assert "::error::" in text and "exit 1" in text

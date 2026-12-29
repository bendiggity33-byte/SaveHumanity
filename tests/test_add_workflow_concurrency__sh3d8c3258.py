"""Tests for the workflow-concurrency fixer (session arena/3d8c3258).

The fixer appends a top-level ``concurrency:`` block to workflows that can push
but have no group. The tests pin the three rules that make that safe: it only
touches writers, it is idempotent, and what it appends still parses as YAML
(skipped if PyYAML is absent — the repo's runtime deps stay stdlib).
"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "add_workflow_concurrency__sh3d8c3258.py"


def _load():
    spec = importlib.util.spec_from_file_location("wf_concurrency_sh3d8c3258", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


wf = _load()

WRITER = """\
name: writer
on:
  schedule:
    - cron: "*/15 * * * *"
permissions:
  contents: write
jobs:
  run:
    runs-on: ubuntu-latest
    steps:
      - run: echo hi
"""

READER = """\
name: reader
on: [workflow_dispatch]
permissions:
  contents: read
jobs:
  run:
    runs-on: ubuntu-latest
    steps:
      - run: echo hi
"""

GUARDED = WRITER + "concurrency:\n  group: already\n  cancel-in-progress: false\n"


def test_detects_writer_without_group():
    assert wf.needs_block(Path("a.yml"), WRITER) is True


def test_ignores_read_only_workflow():
    assert wf.needs_block(Path("a.yml"), READER) is False


def test_ignores_workflow_that_already_has_a_group():
    assert wf.needs_block(Path("a.yml"), GUARDED) is False


def test_group_name_is_filename_derived_and_safe():
    assert wf.group_name(Path("collect-prices.yml"), "") == "collect-prices-write"
    assert wf.group_name(Path("sh_3dcf8352 Run Tests.YML"), "") == \
        "sh_3dcf8352-run-tests-write"


def test_patch_is_idempotent():
    once = wf.patched_text(Path("a.yml"), WRITER)
    assert wf.needs_block(Path("a.yml"), once) is False
    assert wf.patched_text(Path("a.yml"), once) == once


def test_patch_keeps_original_body_and_adds_one_key():
    patched = wf.patched_text(Path("a.yml"), WRITER)
    assert patched.startswith(WRITER)
    assert patched.count("concurrency:") == 1
    assert "group: a-write" in patched


def test_appended_yaml_still_parses():
    yaml = pytest.importorskip("yaml")          # optional dependency
    parsed = yaml.safe_load(wf.patched_text(Path("a.yml"), WRITER))
    assert parsed["concurrency"] == {"group": "a-write", "cancel-in-progress": False}
    assert parsed["name"] == "writer"
    assert "jobs" in parsed


def test_plan_and_apply_on_a_temp_directory(tmp_path):
    wfdir = tmp_path / "workflows"
    wfdir.mkdir()
    (wfdir / "writer.yml").write_text(WRITER, encoding="utf-8")
    (wfdir / "reader.yml").write_text(READER, encoding="utf-8")
    (wfdir / "guarded.yml").write_text(GUARDED, encoding="utf-8")

    items = wf.plan(wfdir)
    actions = {Path(i["path"]).name: i["action"] for i in items}
    assert actions == {"writer.yml": "add",
                       "guarded.yml": "already-protected"}
    assert "reader.yml" not in actions

    # --check must fail while work remains, and pass after --apply.
    assert wf.main(["--dir", str(wfdir), "--check"]) == 1
    assert wf.main(["--dir", str(wfdir), "--apply"]) == 0
    assert wf.main(["--dir", str(wfdir), "--check"]) == 0
    assert "concurrency:" in (wfdir / "writer.yml").read_text(encoding="utf-8")
    assert "concurrency:" not in (wfdir / "reader.yml").read_text(encoding="utf-8")


def test_check_is_read_only(tmp_path):
    wfdir = tmp_path / "workflows"
    wfdir.mkdir()
    target = wfdir / "writer.yml"
    target.write_text(WRITER, encoding="utf-8")
    before = target.read_bytes()
    wf.main(["--dir", str(wfdir), "--check"])
    assert target.read_bytes() == before


def test_missing_directory_is_an_error():
    assert wf.main(["--dir", "/nonexistent-workflows", "--check"]) == 3


def test_script_runs_as_a_program():
    proc = subprocess.run([sys.executable, str(SCRIPT), "--json"], cwd=ROOT,
                          capture_output=True, text=True, check=False)
    assert proc.returncode == 0, proc.stderr
    assert '"counts"' in proc.stdout

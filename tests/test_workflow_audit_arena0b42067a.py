"""Workflow hygiene audit (arena/0b42067a, Priority 7).

Every ``contents: write`` workflow must be serialized under the single
canonical ``savehumanity-write`` concurrency group (concurrent writers
were racing commits of the binary SQLite DB), and none may use the
``git pull -X ours`` shortcut that silently discards remote updates.
"""
from pathlib import Path

from savehumanity.workflow_audit import CANONICAL_WRITE_GROUP, audit_workflows

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_repo_workflows_are_serialized_and_shortcut_free():
    audit = audit_workflows(REPO_ROOT)
    assert audit["ok"] is True, audit
    assert audit["write_workflows_without_canonical_group"] == []
    assert audit["ours_shortcut_files"] == []
    assert audit["contents_write"] >= 50  # the audit is really scanning


def test_audit_flags_unsafe_workflows(tmp_path):
    wf = tmp_path / ".github" / "workflows"
    wf.mkdir(parents=True)
    (wf / "bad.yml").write_text(
        "name: bad\non: [push]\npermissions:\n  contents: write\n"
        "jobs:\n  j:\n    runs-on: ubuntu-latest\n    steps:\n"
        "      - run: git pull --no-rebase --no-edit -X ours\n")
    (wf / "good.yml").write_text(
        "name: good\non: [push]\npermissions:\n  contents: write\n"
        f"concurrency:\n  group: {CANONICAL_WRITE_GROUP}\n"
        "  cancel-in-progress: false\n"
        "jobs:\n  j:\n    runs-on: ubuntu-latest\n    steps:\n"
        "      - run: echo ok\n")
    audit = audit_workflows(tmp_path)
    assert audit["ok"] is False
    assert audit["ours_shortcut_files"] == ["bad.yml"]
    flagged = {w["file"]: w["concurrency_group"]
               for w in audit["write_workflows_without_canonical_group"]}
    assert flagged == {"bad.yml": None}
    assert audit["total_workflows"] == 2
    assert audit["contents_write"] == 2

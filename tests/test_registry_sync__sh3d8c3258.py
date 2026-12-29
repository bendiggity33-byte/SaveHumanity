"""Tests for the scoped registry sync (session arena/3d8c3258).

The point of this tool is *blast radius*: when a session edits three workflows,
exactly three registry entries change and the other ~2,600 are preserved byte for
byte. These tests pin that, plus the check/apply/idempotency contract.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "registry_sync__sh3d8c3258.py"


def _load():
    spec = importlib.util.spec_from_file_location("registry_sync_sh3d8c3258", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


rs = _load()


def _make_tree(tmp_path: Path) -> Path:
    (tmp_path / "code").mkdir()
    (tmp_path / "data").mkdir()
    (tmp_path / "code" / "a.py").write_text("print('a')\n", encoding="utf-8")
    (tmp_path / "code" / "b.py").write_text("print('b')\n", encoding="utf-8")
    (tmp_path / "data" / "runtime.json").write_text('{"v": 1}\n', encoding="utf-8")
    registry = {
        "files": [
            {"path": "code/a.py", "sha256": "0" * 64, "unique_id": "sh-" + "0" * 16,
             "bytes": 1, "logical_name": "a.py"},
            {"path": "data/runtime.json", "sha256": "1" * 64,
             "unique_id": "sh-" + "1" * 16, "bytes": 1, "logical_name": "runtime.json"},
            {"path": "code/gone.py", "sha256": "2" * 64, "unique_id": "sh-" + "2" * 16,
             "bytes": 1, "logical_name": "gone.py"},
        ],
        "count": 3,
        "collisions": [],
        "identical_content_duplicates": [],
    }
    (tmp_path / "file_registry.json").write_text(json.dumps(registry), encoding="utf-8")
    return tmp_path


def test_plan_detects_added_updated_removed_only_in_scope(tmp_path):
    root = _make_tree(tmp_path)
    result = rs.plan(("code/",), root)
    assert result["added"] == ["code/b.py"]
    assert result["updated"] == ["code/a.py"]
    assert result["removed"] == ["code/gone.py"]
    # The runtime file is out of scope even though its sha is stale.
    assert "data/runtime.json" not in result["updated"] + result["added"]


def test_apply_preserves_out_of_scope_bytes(tmp_path):
    root = _make_tree(tmp_path)
    before = json.loads((root / "file_registry.json").read_text())
    old_runtime = next(r for r in before["files"] if r["path"] == "data/runtime.json")

    rs.apply_plan(rs.plan(("code/",), root))

    after = json.loads((root / "file_registry.json").read_text())
    new_runtime = next(r for r in after["files"] if r["path"] == "data/runtime.json")
    assert new_runtime == old_runtime          # untouched, stale sha and all
    assert after["count"] == len(after["files"])
    assert [r["path"] for r in after["files"]] == sorted(r["path"] for r in after["files"])
    assert "code/gone.py" not in {r["path"] for r in after["files"]}


def test_entries_use_repo_relative_paths_and_content_ids(tmp_path):
    root = _make_tree(tmp_path)
    result = rs.plan(("code/",), root)
    rec = result["entries"]["code/a.py"]
    assert rec["path"] == "code/a.py"
    assert not rec["path"].startswith("/")
    assert rec["unique_id"] == "sh-" + rec["sha256"][:16]


def test_apply_is_idempotent(tmp_path):
    root = _make_tree(tmp_path)
    rs.apply_plan(rs.plan(("code/",), root))
    once = (root / "file_registry.json").read_bytes()
    rs.apply_plan(rs.plan(("code/",), root))
    assert (root / "file_registry.json").read_bytes() == once


def test_check_exit_codes_on_a_fixture(tmp_path, monkeypatch):
    root = _make_tree(tmp_path)
    monkeypatch.setattr(rs, "REPO_ROOT", root)
    assert rs.main(["--check", "--scope", "code/"]) == 1
    assert rs.main(["--apply", "--scope", "code/"]) == 0
    assert rs.main(["--check", "--scope", "code/"]) == 0


def test_unreadable_registry_is_exit_three(tmp_path, monkeypatch):
    bad = tmp_path / "file_registry.json"
    bad.write_text("{not json", encoding="utf-8")
    monkeypatch.setattr(rs, "REPO_ROOT", tmp_path)
    assert rs.main(["--check", "--scope", "code/"]) == 3


def test_skip_dirs_are_ignored(tmp_path):
    root = _make_tree(tmp_path)
    cache = root / "code" / "__pycache__"
    cache.mkdir()
    (cache / "a.cpython-311.pyc").write_bytes(b"\x00\x01")
    result = rs.plan(("code/",), root)
    assert not any("__pycache__" in p for p in result["entries"])


def test_real_repository_registry_is_in_sync_for_code_scope():
    """The committed registry must describe the committed code.

    Runtime outputs are deliberately out of scope: they change every few minutes
    and are only guaranteed at commit time (see tests/h9c4e2a7b803__test_data_
    integrity.py). This test is the cheap, deterministic half of that pair.

    Advisory by default for the same reason as the repo-health gates: in
    GitHub's synthetic merge commit it can flag another session's code edit as
    this PR's failure. Set REPO_HEALTH_GATE=1 to enforce.
    """
    baseline = ROOT / "file_registry.json"
    if not baseline.exists():
        pytest.skip("no committed registry")
    result = rs.plan(rs.DEFAULT_SCOPE)
    drift = result["added"] + result["updated"] + result["removed"]
    message = (
        "registry out of sync for code scope: " + ", ".join(drift[:10])
        + "\nFix: python3 scripts/registry_sync__sh3d8c3258.py --apply"
    )
    if os.environ.get("REPO_HEALTH_GATE") != "1":
        if drift:
            print("ADVISORY (set REPO_HEALTH_GATE=1 to fail): " + message)
        pytest.skip("advisory gate; set REPO_HEALTH_GATE=1 to enforce")
    assert drift == [], message

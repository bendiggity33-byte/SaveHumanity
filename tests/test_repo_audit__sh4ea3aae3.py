"""Tests for the isolated repo-health audit (session arena/4ea3aae3).

Folder scope only: exercises arena_4ea3aae3/repo_audit.py against tmp trees
and (one smoke test) the real repo in read-only mode. No tracked shared
output (README, DB, registry, workflows) is read for mutation or asserted
on beyond existence-shape, so this file cannot collide with other agents.
"""
import json
from pathlib import Path

from arena_4ea3aae3.repo_audit import audit, complete_pem_blocks, hard_findings, main

ROOT = Path(__file__).resolve().parents[1]
FAKE_BODY = "\n".join(["A" * 64] * 4)  # synthetic shape only, not key material


def _write(p: Path, text: str) -> Path:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def test_complete_pem_block_detected_by_shape_only(tmp_path):
    f = _write(tmp_path / "k.txt",
               f"-----BEGIN PRIVATE KEY-----\n{FAKE_BODY}\n-----END PRIVATE KEY-----\n")
    assert complete_pem_blocks(f) == 1


def test_pem_construction_code_is_not_flagged(tmp_path):
    # signing.py-style code: header built in an f-string, body joined in code.
    f = _write(tmp_path / "signing.py",
               'hdr = "-----BEGIN PRIVATE KEY-----"\n'
               'body = "\\n".join(chunk[i:i+64] for i in range(0, len(chunk), 64))\n')
    assert complete_pem_blocks(f) == 0


def test_truncated_pem_is_not_a_complete_block(tmp_path):
    f = _write(tmp_path / "doc.md",
               f"-----BEGIN PRIVATE KEY-----\n{FAKE_BODY}\n(no footer in docs)\n")
    assert complete_pem_blocks(f) == 0


def test_audit_counts_workflows_and_tests_outside(tmp_path):
    _write(tmp_path / ".git" / "keep", "")  # marker so walk fallback stays put
    _write(tmp_path / ".github/workflows/a.yml",
           "name: a\non:\n  schedule:\n    - cron: '0 * * * *'\npermissions:\n  contents: write\n")
    _write(tmp_path / ".github/workflows/b.yml",
           "name: a\non:\n  push:\n    branches: [main]\n")
    _write(tmp_path / "tests/test_ok.py", "def test_x():\n    pass\n")
    _write(tmp_path / "other/test_hidden.py", "def test_y():\n    pass\n")
    _write(tmp_path / "big.bin", "x" * 6_000_000)
    report = audit(tmp_path, large_mb=5.0)
    assert report["workflows"]["total"] == 2
    assert report["workflows"]["scheduled"] == 1
    assert report["workflows"]["contents_write"] == 1
    assert report["workflows"]["duplicate_names"] == {"a": 2}
    assert report["test_like_py_outside_tests"] == ["other/test_hidden.py"]
    assert [d["path"] for d in report["large_tracked_over_threshold"]] == ["big.bin"]
    assert report["complete_pem_blocks"] == []


def test_hard_findings_flag_secret_names_and_write_workflows():
    report = {
        "secret_named_tracked_files": [".env"],
        "complete_pem_blocks": [],
        "workflows": {"contents_write": 99},
    }
    problems = hard_findings(report, max_write_workflows=20)
    assert len(problems) == 2
    assert hard_findings(
        {"secret_named_tracked_files": [], "complete_pem_blocks": [],
         "workflows": {"contents_write": 3}},
        max_write_workflows=20,
    ) == []


def test_real_repo_audit_is_readonly_and_secret_clean():
    """Smoke on the real tree: no tracked credential files / complete PEMs.

    Owner-confirmed live keys live only in GitHub Actions secrets; this
    guards regressing to committing key material. Values are never read
    beyond shape counting inside complete_pem_blocks.
    """
    report = audit(ROOT)
    assert report["tracked_files"] > 1000
    assert report["secret_named_tracked_files"] == []
    assert report["complete_pem_blocks"] == []
    assert main(["--root", str(ROOT)]) == 0


def test_cli_json_shape(capsys):
    assert main(["--root", str(ROOT), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["workflows"]["total"] >= 1

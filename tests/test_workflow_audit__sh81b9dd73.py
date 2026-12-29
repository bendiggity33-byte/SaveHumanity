"""Offline tests for scripts/workflow_concurrency_audit__sh81b9dd73.py (sh_81b9dd73)."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "workflow_concurrency_audit__sh81b9dd73.py"


@pytest.fixture(scope="module")
def audit():
    spec = importlib.util.spec_from_file_location("wca", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def test_cron_every_15_minutes_is_96_per_day(audit):
    assert audit.cron_runs_per_day("*/15 * * * *") == 96


def test_cron_every_5_minutes_is_288_per_day(audit):
    assert audit.cron_runs_per_day("*/5 * * * *") == 288


def test_cron_hourly_and_daily(audit):
    assert audit.cron_runs_per_day("23 * * * *") == 24
    assert audit.cron_runs_per_day("41 13 * * *") == 1


def test_cron_hour_list_and_minute_list(audit):
    # minutes {17}, hours {0,6,12,18} -> 4 per day
    assert audit.cron_runs_per_day("10 0,6,12,18 * * *") == 4


def test_cron_weekly_scales_by_day_of_week(audit):
    # 1 run per day on Mondays only -> 1/7 of a day
    assert audit.cron_runs_per_day("0 6 * * 1") == pytest.approx(1 / 7, abs=0.01)


def test_cron_rejects_malformed(audit):
    with pytest.raises(ValueError):
        audit.cron_runs_per_day("* * * *")
    with pytest.raises(ValueError):
        audit.cron_runs_per_day("99 * * * *")


def _doc(**overrides):
    base = {
        "name": "fixture",
        "on": {"schedule": [{"cron": "*/15 * * * *"}], "workflow_dispatch": None},
        "jobs": {"j": {"runs-on": "ubuntu-latest", "steps": [
            {"run": "python run.py && git add -A && git commit -m x && git push"}]}},
    }
    base.update(overrides)
    return base


def test_scheduled_pusher_without_concurrency_is_high(audit):
    rec = audit.classify(Path("a.yml"), _doc())
    assert rec["push_race_risk"] == "HIGH"
    assert rec["writes_git"] and not rec["has_concurrency"]
    assert rec["est_scheduled_runs_per_day"] == 96


def test_scheduled_pusher_with_concurrency_is_low(audit):
    rec = audit.classify(Path("a.yml"), _doc(concurrency={"group": "g"}))
    assert rec["push_race_risk"] == "LOW"


def test_scheduled_read_only_is_none(audit):
    doc = _doc(jobs={"j": {"steps": [{"run": "python check.py"}]}})
    rec = audit.classify(Path("a.yml"), doc)
    assert rec["push_race_risk"] == "NONE"
    assert not rec["writes_git"]


def test_contents_write_permission_counts_as_writer(audit):
    doc = _doc(jobs={"j": {"permissions": {"contents": "write"}, "steps": [{"run": "echo hi"}]}},
               permissions={"contents": "write"})
    rec = audit.classify(Path("a.yml"), doc)
    assert rec["contents_write"] and rec["writes_git"]


def test_push_triggered_writer_without_schedule_is_medium(audit):
    doc = _doc(on={"push": None})
    rec = audit.classify(Path("a.yml"), doc)
    assert rec["push_race_risk"] == "MEDIUM"
    assert rec["cron"] == []


def test_audit_dir_reports_parse_errors_and_summary(audit, tmp_path):
    (tmp_path / "good.yml").write_text(
        "name: good\non:\n  schedule:\n    - cron: '*/5 * * * *'\njobs:\n  j:\n    steps:\n"
        "      - run: git push origin HEAD\n", encoding="utf-8")
    (tmp_path / "bad.yml").write_text("name: [unclosed\n", encoding="utf-8")
    res = audit.audit_dir(tmp_path)
    assert res["summary"]["workflows_parsed"] == 1
    assert res["summary"]["parse_errors"] == 1
    assert res["high_risk_files"] == ["good.yml"]
    assert res["summary"]["est_runs_per_day_from_unserialised_writers"] == 288


def test_real_workflows_parse_without_errors(audit):
    wf = ROOT / ".github" / "workflows"
    res = audit.audit_dir(wf)
    assert res["summary"]["parse_errors"] == 0
    assert res["summary"]["workflows_parsed"] >= 80
    # the audit must find at least one unserialised scheduled writer (#71 premise)
    assert res["summary"]["scheduled_git_writers_without_concurrency"] >= 1


def test_main_writes_json_and_markdown(audit, tmp_path):
    out = tmp_path / "out"
    rc = audit.main(["--workflows-dir", str(ROOT / ".github" / "workflows"), "--out-dir", str(out)])
    assert rc == 0
    data = json.loads((out / "WORKFLOW_CONCURRENCY_AUDIT_sh_81b9dd73.json").read_text())
    assert data["summary"]["session"] == "sh_81b9dd73"
    md = (out / "WORKFLOW_CONCURRENCY_AUDIT_sh_81b9dd73.md").read_text()
    assert "Scheduled git writers with NO" in md

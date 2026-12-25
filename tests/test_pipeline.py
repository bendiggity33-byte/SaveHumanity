"""End-to-end: the pipeline runs unattended in a clean directory and produces
every promised artefact, with evidence classes kept apart."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def run_dir(tmp_path_factory):
    d = tmp_path_factory.mktemp("run")
    shutil.copytree(ROOT / "sh_arena8804f45e", d / "sh_arena8804f45e")
    shutil.copytree(ROOT / "tools", d / "tools")
    shutil.copytree(ROOT / "data" / "sample", d / "data" / "sample")
    env = {**os.environ, "KALSHI_KEY_ID": "", "KALSHI_PRIVATE_KEY": "",
           "KALSHI_PRIVATE_KEY_PATH": "", "PIPELINE_SEED": "42"}
    proc = subprocess.run([sys.executable, "-m", "sh_arena8804f45e.pipeline"],
                          cwd=d, capture_output=True, text=True, timeout=300, env=env)
    assert proc.returncode == 0, proc.stderr[-3000:]
    return d, proc


def test_reports_written(run_dir):
    d, _ = run_dir
    names = [p.name for p in (d / "reports").iterdir()]
    assert any(n.endswith("__trade-analysis-2026-12-25.md") for n in names)
    assert any(n.endswith("__price-time-2026-12-25.md") for n in names)
    assert any(n.endswith("__state-2026-12-25.json") for n in names)
    assert all(n.startswith("h") for n in names), names


def test_dashboard_and_links(run_dir):
    d, _ = run_dir
    assert (d / "sh_arena8804f45e" / "dashboard.html").exists()
    assert (d / "MASTER_LINKS_sh_arena8804f45e.md").exists()
    assert (d / "FILE_MANIFEST_sh_arena8804f45e.md").exists()
    links = (d / "MASTER_LINKS_sh_arena8804f45e.md").read_text()
    assert "SUPREME MASTER RESEARCH LINKS" in links
    assert "github.com/bendiggity33-byte/SaveHumanity" in links


def test_ledger_and_preregistration(run_dir):
    d, _ = run_dir
    led = (d / "data" / "sh-arena8804f45e-ledger.jsonl").read_text().strip().splitlines()
    assert len(led) >= 1
    kinds = {json.loads(line)["kind"] for line in led}
    assert kinds <= {"pick", "settlement", "trade", "adjustment", "manifest"}
    assert "pick" in kinds and "trade" in kinds
    assert (d / "data" / "sh-arena8804f45e-ledger.head.json").exists()
    prereg = list((d / "data" / "sh-arena8804f45e-preregistration").glob("prereg__*.json"))
    assert len(prereg) >= 5
    body = json.loads(prereg[0].read_text())
    for k in ("strategy_id", "signal", "thresholds", "universe", "settlement_rule",
              "frozen_at", "locked"):
        assert k in body


def test_state_keeps_evidence_classes_apart(run_dir):
    d, _ = run_dir
    state = json.loads(next((d / "reports").glob("*__state-*.json")).read_text())
    trades = state["trades"]
    kinds = {t["execution_status"] for t in trades}
    assert kinds <= {"demo_verified", "paper_unverified", "demo_failed",
                     "duplicate_blocked", "backtest_synthetic"}
    assert state["verified_trades"] == 0            # no credentials in this run
    assert state["unverified_trades"] >= 1
    assert state["mode"] in ("degraded", "live")
    assert state["gate_threshold"] == 0.75
    assert len(state["gate_definitions"]) == 10
    assert state["questions"] and state["flagged"] and state["limitations"]


def test_every_trade_has_reasoning_and_gates(run_dir):
    d, _ = run_dir
    state = json.loads(next((d / "reports").glob("*__state-*.json")).read_text())
    for t in state["trades"]:
        assert t["entry_reason"]
        assert 0 <= t["gates_passed"] <= t["gates_total"] <= 10
        assert t["side"] in ("yes", "no")
        assert 1 <= t["price_cents"] <= 99


def test_degraded_run_is_flagged_not_silent(run_dir):
    d, _ = run_dir
    state = json.loads(next((d / "reports").glob("*__state-*.json")).read_text())
    items = " ".join(f["item"] for f in state["flagged"])
    assert "Kalshi demo" in items or "Official-source refresh" in items
    conn_log = (d / "data" / "sh-arena8804f45e-connection-log.jsonl").read_text()
    assert "unavailable" in conn_log


def test_pipeline_is_idempotent(run_dir):
    d, _ = run_dir
    env = {**os.environ, "KALSHI_KEY_ID": "", "KALSHI_PRIVATE_KEY": "",
           "PIPELINE_SEED": "42"}
    before = sorted(p.name for p in (d / "reports").iterdir())
    proc = subprocess.run([sys.executable, "-m", "sh_arena8804f45e.pipeline"],
                          cwd=d, capture_output=True, text=True, timeout=300, env=env)
    assert proc.returncode == 0, proc.stderr[-2000:]
    after = sorted(p.name for p in (d / "reports").iterdir())
    assert len(before) == len(after)          # pruning keeps one artefact per report

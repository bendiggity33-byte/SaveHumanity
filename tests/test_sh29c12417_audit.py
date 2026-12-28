"""Tests for sh_29c12417 isolated deep execution audit engine."""

from pathlib import Path

from sh_29c12417.audit_engine import (
    WINDOWS_FORBIDDEN_RE,
    run_full_audit,
    windows_safe_unique_name,
    write_audit_artifacts,
)

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "savehumanity.db"


def test_windows_safe_unique_name():
    name = windows_safe_unique_name('bad:name<with>chars|?*', b"hello", "json")
    assert not WINDOWS_FORBIDDEN_RE.search(name)
    assert "__sh29c12417_" in name
    assert name.endswith(".json")


def test_run_full_audit_read_only():
    audit = run_full_audit(DB_PATH)
    assert audit["session_id"] == "sh_29c12417"
    assert audit["validation_gates"]["total_gate_evaluations"] >= 1930
    assert audit["validation_gates"]["unique_signals_evaluated"] >= 193
    assert len(audit["validation_gates"]["ablation"]) >= 10
    assert audit["trades_and_rankings"]["total_trades"] >= 10
    assert audit["time_price_microstructure"]["total_price_ticks"] >= 35618
    assert audit["tamper_evident_ledger"]["total_ledger_rows"] >= 656
    assert len(audit["research_questions"]) >= 1


def test_write_audit_artifacts(tmp_path: Path):
    audit = run_full_audit(DB_PATH)
    res = write_audit_artifacts(audit, tmp_path)
    out_file = Path(res["json_path"])
    assert out_file.exists()
    assert not WINDOWS_FORBIDDEN_RE.search(out_file.name)

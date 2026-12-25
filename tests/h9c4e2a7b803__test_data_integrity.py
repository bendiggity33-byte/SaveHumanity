"""Integrity guard for the committed data files.

Parallel sessions push to this repository, so generated artefacts can pick up
merge-conflict markers or get truncated. These tests fail loudly instead of
letting a broken ledger or dashboard payload ship.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DOCS = ROOT / "docs"

JSONL = {"h8bfe51cf408__trade_ledger.json", "hf9285d8a43b__backtest_ledger.json"}
# Real merge-conflict markers are LINE-ANCHORED (start of line). A bare
# substring search for "=======" false-positives on markdown table
# separators/decorative rules — session sh98297a21 found exactly that
# failure mode alongside genuinely conflicted committed snapshots, which
# were regenerated clean. Anchored checks catch the real thing strictly.
CONFLICT_MARKERS = ("<<<<<<<", ">>>>>>>")


def _has_conflict_marker(text: str) -> bool:
    for line in text.splitlines():
        if line.startswith(CONFLICT_MARKERS):
            return True
        stripped = line.strip()
        if len(stripped) >= 7 and set(stripped) == {"="}:
            return True
    return False


def test_no_conflict_markers_in_committed_artefacts():
    offenders = []
    for directory in (DATA, DOCS, ROOT / "reports", ROOT / "config"):
        for path in directory.rglob("*"):
            if not path.is_file() or path.suffix not in (".json", ".html", ".md", ".txt", ".yml"):
                continue
            text = path.read_text(errors="ignore")
            if _has_conflict_marker(text):
                offenders.append(str(path.relative_to(ROOT)))
    assert not offenders, f"conflict markers found in: {offenders}"


def test_every_data_json_parses():
    broken = []
    for path in DATA.glob("*.json"):
        if path.name in JSONL:
            continue
        try:
            json.loads(path.read_text())
        except Exception as exc:
            broken.append(f"{path.name}: {exc}")
    assert not broken, broken


def test_ledgers_are_valid_jsonl_with_hash_chains():
    for name in JSONL:
        path = DATA / name
        if not path.exists():
            continue
        lines = [line for line in path.read_text().splitlines() if line.strip()]
        assert lines, f"{name} is empty"
        for line in lines:
            record = json.loads(line)
            assert "hash" in record and "prev_hash" in record, f"{name}: unsealed record"


def test_dashboard_payload_parses_and_has_the_required_sections():
    payload_path = DOCS / "h4c1f9d2a7e6__dashboard_data.json"
    if not payload_path.exists():
        return
    payload = json.loads(payload_path.read_text())
    for key in ("projections", "bets", "ranked_trades", "questions", "flagged_for_review", "ledger"):
        assert key in payload, f"dashboard payload missing {key}"


def test_coordination_board_is_well_formed():
    board = json.loads((DATA / "h04781b50083__coordination_board.json").read_text())
    statuses = {"unclaimed", "in progress", "done", "needs review"}
    for task in board["tasks"]:
        assert task["status"] in statuses, task["id"]
        assert task["files_touched"], task["id"]


def test_main_never_ships_a_simulated_run_as_the_live_state():
    """A merged offline run once replaced verified live numbers with seed numbers."""
    import os

    # Enforce ONLY on an explicit main ref. The previous `None` allowance
    # made this fail in every local/PR run (session sh98297a21 fix).
    if os.environ.get("GITHUB_REF_NAME") != "main":
        return
    path = DATA / "h9b3c1a7e50d__run_summary.json"
    if not path.exists():
        return
    auth = json.loads(path.read_text()).get("auth_check") or {}
    assert not auth.get("simulated"), (
        "data/*__run_summary.json on main describes a simulated run - regenerate the "
        "artefacts with the scheduled cycle instead of committing a local run"
    )

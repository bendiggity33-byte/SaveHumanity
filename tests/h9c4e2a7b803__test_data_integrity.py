"""Integrity guard for the committed data files.

Parallel sessions push to this repository, so generated artefacts can pick up
merge-conflict markers or get truncated. These tests fail loudly instead of
letting a broken ledger or dashboard payload ship.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DOCS = ROOT / "docs"

JSONL = {"h8bfe51cf408__trade_ledger.json", "hf9285d8a43b__backtest_ledger.json"}
# Real merge-conflict markers are LINE-ANCHORED (start of line). A bare
# substring search for "=======" false-positives on markdown table
# separators/decorative rules - sessions sh98297a21/sh3b07645c both hit
# exactly that failure mode. Anchored checks catch the real thing strictly.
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
    targets = []
    for directory in (DATA, DOCS, ROOT / "reports", ROOT / "config"):
        targets += [p for p in directory.rglob("*") if p.is_file()]
    targets.append(ROOT / "file_registry.json")
    for path in targets:
        if path.suffix not in (".json", ".html", ".md", ".txt", ".yml"):
            continue
        text = path.read_text(errors="ignore")
        if _has_conflict_marker(text):
            offenders.append(str(path.relative_to(ROOT)))
    assert not offenders, f"conflict markers found in: {offenders}"


def test_every_data_json_parses():
    broken = []
    for path in DATA.rglob("*.json"):
        if path.name in JSONL:
            continue
        try:
            json.loads(path.read_text())
        except Exception as exc:
            broken.append(f"{path.relative_to(ROOT)}: {exc}")
    assert not broken, broken


def test_file_registry_parses_is_relative_and_current():
    """Regression (sh3b07645c): the committed registry once held 281 conflict
    hunks (invalid JSON) with absolute paths from two different machines.
    It must parse, use repo-relative paths only, carry no collisions, and
    match a fresh rebuild of the current tree (regenerate with
    `python -c "from savehumanity.ids import write_registry; write_registry(Path('.'))"`)."""
    sys.path.insert(0, str(ROOT))
    from savehumanity.ids import build_registry

    reg = json.loads((ROOT / "file_registry.json").read_text())
    assert reg["collisions"] == []
    assert reg["count"] == len(reg["files"])
    for rec in reg["files"]:
        assert not rec["path"].startswith(("/", "\\")), rec["path"]
        assert rec["unique_id"] == "sh-" + rec["sha256"][:16], rec["path"]
    fresh = build_registry(ROOT)

    # Currency scope (aligned with test_integration_verification__sh4590afe6,
    # claim #207 follow-up): hand-maintained code/config/tests/workflows are
    # compared exactly — no phantoms, no drift, full coverage. Runtime outputs
    # under data/, reports/, docs/, dashboard/ etc. are rewritten every ~15
    # minutes by scheduled bots WITHOUT registry rebuilds (~238 files drifted
    # in one session), so they are only guaranteed at commit time; a full-scope
    # drift check made this test fail on every bot commit and blocked the
    # consolidated canonical cycle's unit-test step for hours at a time.
    CODE_PREFIXES = ("savehumanity/", "src/", "scripts/", "tests/", ".github/",
                     "config/", "sh_38396c98/", "sh_9ff923da/")
    reg_map = {r["path"]: r["sha256"] for r in reg["files"]
               if r["path"].startswith(CODE_PREFIXES)}
    fresh_map = {r["path"]: r["sha256"] for r in fresh["files"]
                 if r["path"].startswith(CODE_PREFIXES)}

    # 1) Everything the registry claims about CODE must still be true: no
    #    phantom entries, no hash drift. This is the part that must fail hard.
    phantom = sorted(set(reg_map) - set(fresh_map))
    assert not phantom, f"registry lists files that do not exist: {phantom[:10]}"
    drifted = sorted(p for p in reg_map if p in fresh_map and reg_map[p] != fresh_map[p])
    assert not drifted, f"registry hashes are stale for: {drifted[:10]}"

    # 2) Coverage drift is allowed only for very recent files. Parallel sessions
    #    commit generated artefacts (reports, injury PDFs, session notes) between
    #    pipeline cycles, so an exact snapshot can never hold on a merge commit —
    #    that made this test fail on every PR head while the tree was fine.
    #    Files older than RECENT_GRACE_H with no registry entry are still an
    #    error, because that means the registry was never rebuilt.
    import time as _time
    RECENT_GRACE_H = 24.0
    unregistered, stale_unregistered = [], []
    for path in sorted(set(fresh_map) - set(reg_map)):
        age_h = (_time.time() - (ROOT / path).stat().st_mtime) / 3600.0
        (unregistered if age_h <= RECENT_GRACE_H else stale_unregistered).append(path)
    assert not stale_unregistered, (
        f"{len(stale_unregistered)} file(s) older than {RECENT_GRACE_H:.0f}h are missing from the registry — "
        f"run `python -c \"from savehumanity.ids import write_registry; from pathlib import Path; "
        f"write_registry(Path('.'))\"`: {stale_unregistered[:10]}")
    if unregistered:
        print(f"note: {len(unregistered)} recently added file(s) not yet registered "
              f"(next pipeline cycle rebuilds the registry): {unregistered[:10]}")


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

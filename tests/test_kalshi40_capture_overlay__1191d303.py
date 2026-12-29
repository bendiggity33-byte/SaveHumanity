"""Offline tests for non-destructive capture-run overlay (1191d303)."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path


MODULE_PATH = Path(__file__).parents[1] / "scripts" / "kalshi40_capture_overlay__1191d303.py"
SPEC = importlib.util.spec_from_file_location("kalshi40_capture_overlay_1191d303", MODULE_PATH)
overlay = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(overlay)


def _run(root: Path, run_id: str, generated_at: str, marker: str) -> dict:
    root.mkdir(parents=True, exist_ok=True)
    artifacts = {
        "raw": f"raw/capture_{run_id}.jsonl.gz",
        "markets": f"markets/markets_{run_id}.jsonl.gz",
        "events": f"events/events_{run_id}.jsonl.gz",
        "weather": f"weather/weather_{run_id}.jsonl.gz",
    }
    manifest = {
        "run_id": run_id,
        "generated_at": generated_at,
        "counts": {"markets": 1},
        "artifacts": artifacts,
    }
    for relative in artifacts.values():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((marker + ":" + relative).encode())
    (root / "manifests").mkdir(exist_ok=True)
    (root / "manifests" / f"manifest_{run_id}.json").write_text(json.dumps(manifest))
    (root / "latest_manifest.json").write_text(json.dumps(manifest))
    (root / "analysis.json").write_text(json.dumps({"run_id": run_id, "marker": marker}))
    (root / "report.md").write_text(marker)
    (root / "README.md").write_text("capture README")
    entry = {"run_id": run_id, "generated_at": generated_at,
             "counts": manifest["counts"], "artifacts": artifacts}
    (root / "index.json").write_text(json.dumps({"schema_version": 1, "session": "test", "runs": [entry]}))
    return manifest


def _index_runs(root: Path) -> list[str]:
    return [run["run_id"] for run in json.loads((root / "index.json").read_text())["runs"]]


def test_stale_source_preserves_destination_history_and_merges_index(tmp_path):
    destination = tmp_path / "destination"
    source = tmp_path / "source"
    _run(destination, "old-run", "2026-12-29T02:00:00Z", "old")
    _run(source, "new-run", "2026-12-29T03:00:00Z", "new")
    keep = destination / "events" / "unrelated-keep.jsonl.gz"
    keep.write_bytes(b"keep")

    result = overlay.overlay_capture_run(
        source_dir=source, destination_dir=destination,
        source_report=source / "report.md", destination_report=destination / "report.md")

    assert keep.read_bytes() == b"keep"
    assert (destination / "events" / "events_old-run.jsonl.gz").exists()
    assert (destination / "events" / "events_new-run.jsonl.gz").exists()
    assert set(_index_runs(destination)) == {"old-run", "new-run"}
    assert json.loads((destination / "latest_manifest.json").read_text())["run_id"] == "new-run"
    assert (destination / "report.md").read_text() == "new"
    assert result["destination_files_removed"] == 0


def test_newer_destination_remains_latest_without_losing_source_run(tmp_path):
    destination = tmp_path / "destination"
    source = tmp_path / "source"
    _run(source, "older-run", "2026-12-29T02:00:00Z", "older")
    _run(destination, "newer-run", "2026-12-29T03:00:00Z", "newer")

    result = overlay.overlay_capture_run(
        source_dir=source, destination_dir=destination,
        source_report=source / "report.md", destination_report=destination / "report.md")

    assert set(_index_runs(destination)) == {"older-run", "newer-run"}
    assert json.loads((destination / "latest_manifest.json").read_text())["run_id"] == "newer-run"
    assert json.loads((destination / "analysis.json").read_text())["marker"] == "newer"
    assert (destination / "report.md").read_text() == "newer"
    assert (destination / "raw" / "capture_older-run.jsonl.gz").exists()
    assert result["selected_run_id"] == "newer-run"
    assert result["destination_files_removed"] == 0

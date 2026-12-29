#!/usr/bin/env python3
"""Overlay one Kalshi capture run without deleting other durable runs.

The Actions workflow resets to the latest origin branch before calling this
script.  A dispatch can have started from an older ref, so copying an entire
stale capture directory would delete artifacts committed by another run.  This
script copies only the source run's files and merges the run indexes.

Stdlib only; no network, credentials, database, or order path is involved.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import tempfile
from pathlib import Path
from typing import Any


def _read_json(path: Path, default: Any = None) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _relative(value: str) -> Path:
    path = Path(value)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"unsafe artifact path: {value!r}")
    return path


def _copy_atomic(source: Path, destination: Path) -> None:
    if not source.is_file():
        raise FileNotFoundError(f"missing overlay input: {source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".overlay-", dir=destination.parent)
    try:
        with os.fdopen(fd, "wb") as output, source.open("rb") as input_file:
            shutil.copyfileobj(input_file, output)
        os.replace(temporary, destination)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _write_json(path: Path, value: Any) -> None:
    payload = (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".overlay-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as output:
            output.write(payload)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _index(path: Path) -> dict:
    value = _read_json(path, {"runs": []}) or {"runs": []}
    if not isinstance(value.get("runs"), list):
        raise ValueError(f"invalid capture index: {path}")
    return value


def _run_entry(manifest: dict) -> dict:
    return {
        "run_id": manifest["run_id"],
        "generated_at": manifest.get("generated_at"),
        "counts": manifest.get("counts") or {},
        "artifacts": manifest.get("artifacts") or {},
    }


def _artifacts_exist(run: dict, destination: Path) -> bool:
    artifacts = run.get("artifacts") or {}
    if not artifacts:
        return False
    try:
        return all((destination / _relative(str(relative))).is_file()
                   for relative in artifacts.values())
    except (TypeError, ValueError):
        return False


def _manifest_key(manifest: dict) -> tuple[str, str]:
    return (str(manifest.get("generated_at") or ""),
            str(manifest.get("run_id") or ""))


def overlay_capture_run(*, source_dir: str | Path, destination_dir: str | Path,
                        source_report: str | Path | None = None,
                        destination_report: str | Path | None = None) -> dict:
    """Merge one source run into destination and return an audit summary.

    Destination files are never removed.  The source run's raw/normalized
    artifacts and manifest are copied individually.  Index entries already in
    the destination are retained; older source entries are added only when
    their artifacts are present in the destination.  The newest manifest wins
    for the mutable latest/analysis/report files.
    """
    source = Path(source_dir)
    destination = Path(destination_dir)
    source_manifest = _read_json(source / "latest_manifest.json")
    if not isinstance(source_manifest, dict) or not source_manifest.get("run_id"):
        raise ValueError("source latest_manifest.json has no run_id")
    run_id = str(source_manifest["run_id"])
    if Path(run_id).name != run_id:
        raise ValueError("unsafe run_id")

    artifacts = source_manifest.get("artifacts") or {}
    if not isinstance(artifacts, dict) or not artifacts:
        raise ValueError("source manifest has no artifacts")
    relative_files = [f"manifests/manifest_{run_id}.json"]
    relative_files.extend(str(value) for value in artifacts.values())
    for relative in relative_files:
        _copy_atomic(source / _relative(relative), destination / _relative(relative))

    # A README is created only on the first run; never overwrite a newer one.
    if (source / "README.md").is_file() and not (destination / "README.md").exists():
        _copy_atomic(source / "README.md", destination / "README.md")

    source_index = _index(source / "index.json")
    destination_index = _index(destination / "index.json")
    runs: dict[str, dict] = {}
    for run in destination_index["runs"]:
        if isinstance(run, dict) and run.get("run_id"):
            runs[str(run["run_id"])] = run
    for run in source_index["runs"]:
        if not isinstance(run, dict) or not run.get("run_id"):
            continue
        candidate = str(run["run_id"])
        if candidate == run_id or (candidate not in runs and _artifacts_exist(run, destination)):
            runs[candidate] = run
    current = next((run for run in source_index["runs"]
                    if isinstance(run, dict) and str(run.get("run_id")) == run_id), None)
    runs[run_id] = current or _run_entry(source_manifest)
    ordered = sorted(runs.values(), key=lambda run: (
        str(run.get("generated_at") or ""), str(run.get("run_id") or "")))
    merged_index = {
        "schema_version": destination_index.get("schema_version", source_index.get("schema_version", 1)),
        "session": destination_index.get("session", source_index.get("session")),
        "runs": ordered,
    }
    _write_json(destination / "index.json", merged_index)

    destination_manifest = _read_json(destination / "latest_manifest.json")
    source_is_latest = (not isinstance(destination_manifest, dict)
                        or _manifest_key(source_manifest) >= _manifest_key(destination_manifest))
    if source_is_latest:
        _copy_atomic(source / "analysis.json", destination / "analysis.json")
        _copy_atomic(source / "latest_manifest.json", destination / "latest_manifest.json")
        if source_report is not None and destination_report is not None:
            _copy_atomic(Path(source_report), Path(destination_report))

    return {
        "source_run_id": run_id,
        "selected_run_id": (source_manifest if source_is_latest else destination_manifest)["run_id"],
        "index_runs": len(ordered),
        "copied_artifacts": len(relative_files),
        "destination_files_removed": 0,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", required=True)
    parser.add_argument("--destination-dir", required=True)
    parser.add_argument("--source-report")
    parser.add_argument("--destination-report")
    args = parser.parse_args(argv)
    result = overlay_capture_run(
        source_dir=args.source_dir, destination_dir=args.destination_dir,
        source_report=args.source_report, destination_report=args.destination_report)
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

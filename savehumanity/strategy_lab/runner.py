"""End-to-end read-only Strategy Lab experiment runner."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from ..config import Config, categorize_series
from ..ids import unique_filename
from . import EXECUTION_POLICY, __version__
from .backtest import replay_with_bootstrap
from .data import file_sha256, load_quotes, load_resolutions, signals_for_resolution
from .report import generate_suggestions, render_markdown, write_json, write_jsonl
from .specs import canonical_json, spec_sha256, v1_specs


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_ARCHIVE = ROOT / "data" / "sh8b3f2a9c_8753329b_time_price__full_archive__50f58bf3d28d.jsonl.gz"
DEFAULT_RESOLUTIONS = ROOT / "data" / "sh8b3f2a9c_74c494d2_resolutions.jsonl"


def _relative(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def _split_resolutions(resolutions: dict[str, Any], fraction: float = 0.70) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    ordered = sorted(resolutions.values(), key=lambda r: (r.detected_at, r.ticker))
    if not ordered:
        return {}, {}, {"rule": "no resolutions"}
    if len(ordered) == 1:
        # A one-market fixture is useful for mechanism tests; keep it in both
        # scopes but label the split as non-independent.
        return dict(resolutions), dict(resolutions), {"rule": "single-market fixture; scopes are not independent"}
    index = int(len(ordered) * fraction)
    index = max(1, min(len(ordered) - 1, index))
    development = {r.ticker: r for r in ordered[:index]}
    holdout = {r.ticker: r for r in ordered[index:]}
    info = {
        "rule": f"sort by resolution detected_at; first {fraction:.0%} development, remaining chronological holdout",
        "development_first_ts": ordered[0].detected_at,
        "development_last_ts": ordered[index - 1].detected_at,
        "holdout_first_ts": ordered[index].detected_at,
        "holdout_last_ts": ordered[-1].detected_at,
        "split_index": index,
    }
    return development, holdout, info


def _summary_result(result: dict[str, Any]) -> dict[str, Any]:
    metrics = dict(result["metrics"])
    # The full equity curve is reconstructible from the positions ledger; keep
    # the summary compact and avoid duplicate large artifacts.
    metrics.pop("equity_curve", None)
    failed_gate_counts: dict[str, int] = {}
    for evaluation in result["evaluations"]:
        for gate in evaluation["failed_gates"]:
            failed_gate_counts[gate] = failed_gate_counts.get(gate, 0) + 1
    return {
        "metrics": metrics,
        "evaluation_count": len(result["evaluations"]),
        "paper_entries": sum(1 for p in result["positions"] if p["status"] in {"open", "settled"}),
        "near_miss_count": len(result["near_misses"]),
        "failed_gate_counts": failed_gate_counts,
        "open_positions": result["open_positions"],
        "ledger_verify": result["ledger_verify"],
    }


def run_experiment(*, root: str | Path = ROOT, archive: str | Path | None = None,
                   resolutions_path: str | Path | None = None, write: bool = True,
                   bootstrap_iterations: int = 1000) -> dict[str, Any]:
    """Run the frozen grid on immutable inputs and optionally write artifacts.

    No credentials, network calls, or order endpoints are used.  The function
    is deterministic apart from the generated-at timestamp and output paths.
    """
    root = Path(root).resolve()
    archive = Path(archive) if archive is not None else DEFAULT_ARCHIVE
    resolutions_path = Path(resolutions_path) if resolutions_path is not None else DEFAULT_RESOLUTIONS
    archive = archive.resolve()
    resolutions_path = resolutions_path.resolve()
    resolutions, resolution_counters = load_resolutions(resolutions_path)
    quotes, quote_counters = load_quotes(archive, resolutions.keys())
    development, holdout, split_info = _split_resolutions(resolutions)
    all_resolutions = dict(resolutions)
    split_info.update({
        "resolved_markets": len(all_resolutions),
        "development_markets": len(development),
        "holdout_markets": len(holdout),
        "resolution_counters": resolution_counters,
    })
    specs = v1_specs()
    cfg = Config()
    # Build each spec's point-in-time candidates once, then replay the same
    # candidates on full/development/holdout ticker subsets.
    signals_by_spec: dict[str, dict[str, list[Any]]] = {}
    for spec in specs:
        by_ticker: dict[str, list[Any]] = {}
        for ticker, resolution in all_resolutions.items():
            category = categorize_series(ticker, cfg)
            signals = signals_for_resolution(spec, quotes.get(ticker, []), resolution, category)
            if signals:
                by_ticker[ticker] = signals
        signals_by_spec[spec.strategy_id] = by_ticker

    scopes = (("full", all_resolutions), ("development", development), ("holdout", holdout))
    runs: dict[str, dict[str, Any]] = {scope: {} for scope, _ in scopes}
    position_rows: list[dict[str, Any]] = []
    near_miss_rows: list[dict[str, Any]] = []
    for scope, subset in scopes:
        for spec in specs:
            # replay_with_bootstrap uses a fixed default of 1000.  Keep the
            # runner argument useful for fast synthetic tests without changing
            # the frozen statistical method for the published run.
            result = replay_with_bootstrap(spec, signals_by_spec[spec.strategy_id], subset, scope=scope)
            if bootstrap_iterations != 1000:
                from .backtest import bootstrap_metrics
                result["metrics"]["bootstrap"] = bootstrap_metrics(
                    result["positions"], iterations=bootstrap_iterations, seed=20261228)
            runs[scope][spec.strategy_id] = _summary_result(result)
            for position in result["positions"]:
                position_rows.append({"scope": scope, **position})
            for near in result["near_misses"]:
                near_miss_rows.append({"scope": scope, **near})

    archive_sha = file_sha256(archive)
    resolution_sha = file_sha256(resolutions_path)
    spec_records = []
    for spec in specs:
        spec_records.append({
            "strategy_id": spec.strategy_id,
            "payload_sha256": spec_sha256(spec),
            **spec.payload(),
        })
    identity = {
        "schema_version": "1.0",
        "strategy_lab_version": __version__,
        "archive_sha256": archive_sha,
        "resolutions_sha256": resolution_sha,
        "specs": [{"strategy_id": r["strategy_id"], "payload_sha256": r["payload_sha256"]} for r in spec_records],
        "split": split_info,
    }
    run_id = hashlib.sha256(canonical_json(identity).encode("utf-8")).hexdigest()[:16]
    generated_at = __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat().replace("+00:00", "Z")
    payload: dict[str, Any] = {
        "schema_version": "1.0",
        "strategy_lab_version": __version__,
        "run_id": run_id,
        "generated_at": generated_at,
        "execution_policy": EXECUTION_POLICY,
        "inputs": {
            "archive": {"path": _relative(archive, root), "sha256": archive_sha, "counters": quote_counters},
            "resolutions": {"path": _relative(resolutions_path, root), "sha256": resolution_sha,
                            "counters": resolution_counters},
        },
        "split": split_info,
        "specs": spec_records,
        "runs": runs,
        "reproduction_command": (
            f"python -m savehumanity.strategy_lab --root {root} --archive {_relative(archive, root)} "
            f"--resolutions {_relative(resolutions_path, root)}"
        ),
    }
    payload["suggestions"] = generate_suggestions(payload)
    if write:
        write_outputs(payload, root=root, position_rows=position_rows, near_miss_rows=near_miss_rows)
    return payload


def write_outputs(payload: dict[str, Any], *, root: str | Path,
                  position_rows: list[dict[str, Any]], near_miss_rows: list[dict[str, Any]]) -> dict[str, Any]:
    root = Path(root).resolve()
    run_id = payload["run_id"]
    data_dir = root / "data" / "strategy_lab"
    reports_dir = root / "reports"
    snapshots_dir = reports_dir / "snapshots"
    data_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)
    snapshots_dir.mkdir(parents=True, exist_ok=True)

    def rows_digest(rows: list[dict[str, Any]]) -> str:
        digest = hashlib.sha256()
        for row in rows:
            digest.update(canonical_json(row).encode("utf-8"))
            digest.update(b"\n")
        return digest.hexdigest()

    # Hash the actual ledgers, not merely the run id, so a rerun cannot
    # overwrite a different evidence set under the same content-addressed name.
    positions_name = unique_filename("strategy_lab_positions", rows_digest(position_rows).encode("utf-8"), "jsonl")
    near_name = unique_filename("strategy_lab_near_misses", rows_digest(near_miss_rows).encode("utf-8"), "jsonl")
    base_for_hash = {key: value for key, value in payload.items() if key != "outputs"}
    run_name = unique_filename("strategy_lab_run", canonical_json(base_for_hash).encode("utf-8"), "json")
    run_relative = f"data/strategy_lab/{run_name}"
    positions_relative = f"data/strategy_lab/{positions_name}"
    near_relative = f"data/strategy_lab/{near_name}"
    payload["outputs"] = {
        "run": run_relative,
        "positions": positions_relative,
        "near_misses": near_relative,
        "report": "reports/STRATEGY_LAB_LEADERBOARD.md",
        "checkpoint": "data/strategy_lab/checkpoint.json",
    }
    markdown = render_markdown(payload)
    snapshot_name = unique_filename("STRATEGY_LAB_LEADERBOARD", markdown.encode("utf-8"), "md")
    payload["outputs"]["report_snapshot"] = f"reports/snapshots/{snapshot_name}"

    # Write the positions and near-miss ledgers first, then the run payload and
    # human report.  Existing content-addressed files are never overwritten.
    for relative, rows in ((positions_relative, position_rows), (near_relative, near_miss_rows)):
        path = root / relative
        expected = "".join(json.dumps(row, sort_keys=True, allow_nan=False) + "\n" for row in rows)
        if path.exists():
            if path.read_text(encoding="utf-8") != expected:
                raise ValueError(f"content-addressed ledger collision: {path}")
        else:
            write_jsonl(path, rows)
    run_path = root / run_relative
    if run_path.exists() and json.loads(run_path.read_text(encoding="utf-8")) != payload:
        raise ValueError(f"content-addressed run collision: {run_path}")
    if not run_path.exists():
        write_json(run_path, payload)
    (reports_dir / "STRATEGY_LAB_LEADERBOARD.md").write_text(markdown, encoding="utf-8")
    snapshot_path = root / payload["outputs"]["report_snapshot"]
    if snapshot_path.exists() and snapshot_path.read_text(encoding="utf-8") != markdown:
        raise ValueError(f"content-addressed report collision: {snapshot_path}")
    snapshot_path.write_text(markdown, encoding="utf-8")
    checkpoint = {
        "run_id": run_id,
        "generated_at": payload["generated_at"],
        "status": "complete_read_only_paper",
        "execution_policy": EXECUTION_POLICY,
        "inputs": payload["inputs"],
        "split": payload["split"],
        "spec_sha256": {r["strategy_id"]: r["payload_sha256"] for r in payload["specs"]},
        "outputs": payload["outputs"],
        "counts": {
            "positions": len(position_rows),
            "near_misses": len(near_miss_rows),
            "specs": len(payload["specs"]),
        },
    }
    write_json(data_dir / "checkpoint.json", checkpoint)
    return payload

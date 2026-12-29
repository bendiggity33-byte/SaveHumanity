"""Pre-registered, read-only bootstrap uncertainty analysis for ROI evidence.

This module resamples existing settled *paper* position rows.  It does not
collect data, create synthetic outcomes, replay strategies, or place orders.
The preregistration file fixes the source hashes, seed, iterations, and groups
before the first execution; any mismatch fails closed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import shlex
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable

from .ids import unique_filename
from .roi_report import SCOPES, _display_path, _json_bytes, _jsonl_bytes, _resolve, _sha256, _write_content


SCHEMA = "roi.bootstrap.v1"
DEFAULT_PREREGISTRATION = "data/roi_bootstrap/preregistration.json"
DEFAULT_OUT_DIR = "data/roi_bootstrap"
DEFAULT_REPORT = "ROI_BOOTSTRAP.md"


def _valid_settled(row: dict[str, Any]) -> bool:
    return (str(row.get("status") or "").lower() == "settled"
            and row.get("outcome") in {"win", "loss"} and not row.get("audit_error"))


def _percentile(values: list[float], fraction: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    position = (len(ordered) - 1) * fraction
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    weight = position - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def _interval(values: list[float]) -> list[float | None]:
    return [_percentile(values, 0.025), _percentile(values, 0.975)]


def _mean(values: Iterable[float]) -> float | None:
    values = list(values)
    return sum(values) / len(values) if values else None


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if any(not isinstance(row, dict) for row in rows):
        raise ValueError(f"position ledger contains a non-object row: {path}")
    return rows


def _run_metric_index(payload: dict[str, Any]) -> dict[tuple[str, str, str], dict[str, Any]]:
    index: dict[tuple[str, str, str], dict[str, Any]] = {}
    for scope in SCOPES:
        for strategy_id, result in (payload.get("runs", {}).get(scope, {}) or {}).items():
            metrics = result.get("metrics") or {}
            index[(scope, str(strategy_id), "ALL")] = metrics
            for category in metrics.get("by_category", []) or []:
                if isinstance(category, dict):
                    index[(scope, str(strategy_id), str(category.get("category") or "Other"))] = category
    return index


def _crosscheck(observed: dict[str, Any], expected: dict[str, Any] | None) -> dict[str, Any]:
    if expected is None:
        return {"ok": False, "reason": "missing_run_metric", "ledger_minus_run": {}}
    differences = {}
    for field in ("settled", "cost_basis_usd", "pnl_usd", "wins", "losses",
                  "roi_on_settled_cost", "win_rate"):
        actual = observed.get(field)
        wanted = expected.get(field)
        differences[field] = None if actual is None or wanted is None else round(float(actual) - float(wanted), 9)
    return {
        "ok": all(value is not None and abs(value) <= (1e-8 if field in {"roi_on_settled_cost", "win_rate"} else 1e-5)
                  for field, value in differences.items()),
        "ledger_minus_run": differences,
    }


def bootstrap_rows(position_rows: list[dict[str, Any]], *, run_id: str, dataset: str,
                   source_sha256: str, preregistration_sha256: str,
                   iterations: int, seed: int,
                   run_metrics: dict[tuple[str, str, str], dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """Bootstrap each frozen group with an independent deterministic RNG stream."""
    if not isinstance(iterations, int) or iterations < 1:
        raise ValueError("iterations must be a positive integer")
    if not isinstance(seed, int):
        raise ValueError("seed must be an integer")
    grouped: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in position_rows:
        if not _valid_settled(row) or not row.get("ticker"):
            continue
        scope = str(row.get("scope") or "unknown")
        strategy = str(row.get("strategy_id") or "unknown")
        # Specific category and ALL are separate, explicitly overlapping views.
        for category in {str(row.get("category") or "Other"), "ALL"}:
            grouped[(scope, strategy, category)].append(row)

    output: list[dict[str, Any]] = []
    for (scope, strategy, category), group in sorted(grouped.items()):
        # Input ordering must not affect a seeded simulation.
        rows = sorted(group, key=lambda row: (float(row.get("settled_at") or 0.0),
                                               str(row.get("position_id") or ""), str(row["ticker"])))
        n = len(rows)
        group_seed = int.from_bytes(hashlib.sha256(
            f"{seed}|{run_id}|{scope}|{strategy}|{category}".encode("utf-8")).digest()[:8], "big")
        rng = random.Random(group_seed)
        roi_samples: list[float] = []
        pnl_samples: list[float] = []
        win_rate_samples: list[float] = []
        for _ in range(iterations):
            cost = 0.0
            pnl = 0.0
            wins = 0
            for _ in range(n):
                row = rows[rng.randrange(n)]
                cost += float(row.get("cost_basis_usd") or 0.0)
                pnl += float(row.get("pnl_usd") or 0.0)
                wins += int(row.get("outcome") == "win")
            if cost > 0:
                roi_samples.append(pnl / cost)
            pnl_samples.append(pnl)
            win_rate_samples.append(wins / n)
        observed_cost = sum(float(row.get("cost_basis_usd") or 0.0) for row in rows)
        observed_pnl = sum(float(row.get("pnl_usd") or 0.0) for row in rows)
        observed_wins = sum(1 for row in rows if row.get("outcome") == "win")
        observed = {
            "settled": n, "cost_basis_usd": round(observed_cost, 6), "pnl_usd": round(observed_pnl, 6),
            "wins": observed_wins, "losses": n - observed_wins,
            "roi_on_settled_cost": observed_pnl / observed_cost if observed_cost > 0 else None,
            "win_rate": observed_wins / n if n else None,
        }
        row = {
            "schema": SCHEMA, "run_id": run_id, "dataset": dataset,
            "source_run_sha256": source_sha256, "source_positions_sha256": None,
            "preregistration_sha256": preregistration_sha256,
            "scope": scope, "strategy_id": strategy, "category": category,
            "iterations": iterations, "seed": seed, "group_seed": group_seed,
            "n": n, "unique_tickers": len({str(row.get("ticker")) for row in rows}),
            "complement_assumed_positions": sum(1 for row in rows if row.get("complement_assumed")),
            "yes_only_positions": sum(1 for row in rows if not row.get("complement_assumed")),
            **observed,
            "bootstrap_mean_roi": _mean(roi_samples),
            "bootstrap_roi_ci95": _interval(roi_samples),
            "prob_roi_positive": sum(value > 0 for value in roi_samples) / len(roi_samples) if roi_samples else None,
            "bootstrap_mean_pnl_usd": _mean(pnl_samples),
            "bootstrap_pnl_ci95_usd": _interval(pnl_samples),
            "prob_pnl_positive": sum(value > 0 for value in pnl_samples) / len(pnl_samples) if pnl_samples else None,
            "bootstrap_win_rate_ci95": _interval(win_rate_samples),
            "prob_win_rate_above_0_5": sum(value > 0.5 for value in win_rate_samples) / len(win_rate_samples) if win_rate_samples else None,
            "evidence_strength": "provisional_n_lt_30" if n < 30 else "descriptive_n_ge_30",
            "bootstrap_status": "degenerate_n_lt_2" if n < 2 else ("provisional_n_lt_30" if n < 30 else "descriptive_n_ge_30"),
            "simulation_note": "nonparametric bootstrap of existing paper rows; not a new outcome, position, or live fill",
        }
        row["source_metric_crosscheck"] = _crosscheck(observed, (run_metrics or {}).get((scope, strategy, category)))
        output.append(row)
    return output


def build_payload(*, run_path: Path, position_path: Path, preregistration_path: Path,
                  root: Path) -> dict[str, Any]:
    run_payload = json.loads(run_path.read_text(encoding="utf-8"))
    preregistration = json.loads(preregistration_path.read_text(encoding="utf-8"))
    position_rows = _load_jsonl(position_path)
    run_sha = _sha256(run_path)
    positions_sha = _sha256(position_path)
    prereg_sha = _sha256(preregistration_path)
    run_id = str(run_payload.get("run_id") or run_path.stem)
    if preregistration.get("source_run_id") != run_id:
        raise ValueError("preregistration run_id does not match the supplied run")
    if preregistration.get("source_run_sha256") != run_sha:
        raise ValueError("preregistration run hash does not match the supplied run")
    if preregistration.get("source_positions_sha256") != positions_sha:
        raise ValueError("preregistration position hash does not match the supplied ledger")
    if preregistration.get("execution_policy") != "PAPER_RESEARCH_ONLY_NO_ORDERS":
        raise ValueError("preregistration must remain paper-only")
    dataset = "category4_expanded" if "category4" in set(position_path.parts) else position_path.parent.name
    rows = bootstrap_rows(
        position_rows, run_id=run_id, dataset=dataset, source_sha256=run_sha,
        preregistration_sha256=prereg_sha, iterations=preregistration["iterations"],
        seed=preregistration["seed"], run_metrics=_run_metric_index(run_payload))
    # Attach the actual ledger hash after row construction without changing any
    # sampled values; keeping it in every row makes exports independently auditable.
    for row in rows:
        row["source_positions_sha256"] = positions_sha
    mismatches = [{
        "scope": row["scope"], "strategy_id": row["strategy_id"], "category": row["category"],
        "differences": row["source_metric_crosscheck"]["ledger_minus_run"],
    } for row in rows if not row["source_metric_crosscheck"]["ok"]]
    return {
        "schema": SCHEMA,
        "generated_at": run_payload.get("generated_at"),
        "execution_policy": "PAPER_RESEARCH_ONLY_NO_ORDERS",
        "source": {
            "run_id": run_id, "dataset": dataset,
            "run_path": _display_path(run_path, root), "run_sha256": run_sha,
            "positions_path": _display_path(position_path, root), "positions_sha256": positions_sha,
            "position_rows": len(position_rows),
        },
        "preregistration": {
            "path": _display_path(preregistration_path, root), "sha256": prereg_sha,
            "config": preregistration,
        },
        "simulation": {
            "iterations": preregistration["iterations"], "seed": preregistration["seed"],
            "resampling_unit": preregistration["resampling_unit"],
            "outcome_policy": preregistration["outcome_policy"],
        },
        "verification": {
            "status": "ok" if rows and not mismatches else "review",
            "groups": len(rows), "source_metric_matches": len(rows) - len(mismatches),
            "mismatches": mismatches, "orders_placed": 0,
        },
        "rows": rows,
    }


def _fmt(value: Any, digits: int = 4) -> str:
    if value is None:
        return "n/a"
    return f"{value:.{digits}f}" if isinstance(value, (int, float)) else str(value)


def _pct(value: Any) -> str:
    return "n/a" if value is None else f"{100 * float(value):.1f}%"


def _ci(values: Any, digits: int = 4) -> str:
    if not isinstance(values, (list, tuple)) or len(values) != 2 or any(value is None for value in values):
        return "n/a"
    return f"{_fmt(values[0], digits)} to {_fmt(values[1], digits)}"


def _table(headers: list[str], rows: Iterable[Iterable[Any]]) -> list[str]:
    output = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    output.extend("| " + " | ".join(str(value if value is not None else "n/a").replace("|", "\\|") for value in row) + " |" for row in rows)
    return output


def render_report(payload: dict[str, Any], *, command: str, rows_path: str, run_path: str) -> str:
    rows = payload["rows"]
    holdout = sorted((row for row in rows if row["scope"] == "holdout" and row["category"] == "ALL"),
                     key=lambda row: (row["roi_on_settled_cost"] is None, -(row["roi_on_settled_cost"] or 0.0), row["strategy_id"]))
    lines = [
        "# ROI BOOTSTRAP — independent uncertainty simulation",
        "",
        "> **PAPER RESEARCH ONLY — NO ORDERS PLACED.** This is a pre-registered nonparametric bootstrap of existing settled paper rows. It does not create outcomes, positions, trades, or live evidence. `ALL` overlaps category rows and scopes overlap one another; never sum them.",
        "",
        f"- Source run: `{payload['source']['run_id']}` · dataset `{payload['source']['dataset']}`",
        f"- Preregistration SHA-256: `{payload['preregistration']['sha256']}`",
        f"- Iterations: **{payload['simulation']['iterations']}** · seed: **{payload['simulation']['seed']}**",
        f"- Verification: **{payload['verification']['status']}** · {payload['verification']['source_metric_matches']}/{payload['verification']['groups']} groups match source metrics · orders placed: **0**",
        "",
        "## Holdout ROI uncertainty — ALL categories",
        "",
    ]
    table = []
    for rank, row in enumerate(holdout[:15], 1):
        table.append([
            rank, row["strategy_id"], row["n"], _pct(row["roi_on_settled_cost"]),
            _pct(row["bootstrap_mean_roi"]), _ci(row["bootstrap_roi_ci95"], 3),
            _pct(row["prob_roi_positive"]), _pct(row["prob_pnl_positive"]),
            _pct(row["prob_win_rate_above_0_5"]), row["unique_tickers"], row["bootstrap_status"],
            "match" if row["source_metric_crosscheck"]["ok"] else "CHECK",
        ])
    if table:
        lines += _table(["Rank", "Strategy", "n", "Observed ROI", "Bootstrap mean ROI", "Bootstrap ROI 95% CI", "P(ROI > 0)", "P(PnL > 0)", "P(win rate > 50%)", "Tickers", "Evidence", "Source check"], table)
    else:
        lines.append("No settled holdout groups are available; no ROI claim is made.")
    lines += ["", "## Category drill-down (development, holdout, and overlapping full)", ""]
    category_rows = []
    for (scope, category) in sorted({(row["scope"], row["category"]) for row in rows if row["category"] != "ALL"}):
        group = [row for row in rows if row["scope"] == scope and row["category"] == category]
        group.sort(key=lambda row: (row["roi_on_settled_cost"] is None, -(row["roi_on_settled_cost"] or 0.0), row["strategy_id"]))
        row = group[0]
        category_rows.append([scope, category, row["strategy_id"], row["n"], _pct(row["roi_on_settled_cost"]),
                              _ci(row["bootstrap_roi_ci95"], 3), _pct(row["prob_roi_positive"]),
                              row["bootstrap_status"], "match" if row["source_metric_crosscheck"]["ok"] else "CHECK"])
    if category_rows:
        lines += _table(["Scope", "Category", "Highest observed-ROI strategy", "n", "Observed ROI", "Bootstrap ROI 95% CI", "P(ROI > 0)", "Evidence", "Source check"], category_rows)
    else:
        lines.append("No category-level settled groups are available.")
    lines += [
        "", "## Reproduce", "", "From the repository root:", "", "```bash", command, "```", "",
        f"- Machine-readable groups: `{rows_path}`", f"- Full payload: `{run_path}`", "",
        "## Limitations / review", "",
        "- Bootstrap resampling measures uncertainty conditional on the archived paper ledger; it does not create an independent out-of-sample event.",
        "- The bootstrap ROI and PnL columns use total resampled PnL and total resampled cost. The frozen leaderboard's `mean_pnl_per_contract` is instead the unweighted mean of position-level `pnl_usd / contracts`. Positive total PnL and a negative frozen mean can coexist when contract counts vary; they are different estimands, not contradictory evidence.",
        "- Small groups remain provisional even when a percentile interval is computed; `degenerate_n_lt_2` intervals/probabilities are not significance evidence. NO-side complement assumptions and approximate fees remain unchanged.",
        "- The source ledger is not a live DEMO fill ledger. See [ROI_LEADERBOARD.md](ROI_LEADERBOARD.md) and [trade analysis](reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md).",
        "",
    ]
    return "\n".join(lines)


def write_bootstrap(*, root: Path, run_path: Path, position_path: Path, preregistration_path: Path,
                    out_dir: Path, report_path: Path, snapshot_dir: Path,
                    reproduction_command: str = "") -> dict[str, Any]:
    payload = build_payload(run_path=run_path, position_path=position_path,
                            preregistration_path=preregistration_path, root=root)
    rows_bytes = _jsonl_bytes(payload["rows"])
    rows_path = _write_content(out_dir, "roi_bootstrap_rows", rows_bytes, "jsonl")
    rows_relative = _display_path(rows_path, root)
    payload["outputs"] = {"rows": rows_relative}
    full_bytes = _json_bytes(payload, indent=2)
    full_path = _write_content(out_dir, "roi_bootstrap", full_bytes, "json")
    full_relative = _display_path(full_path, root)
    command = reproduction_command or "python -m savehumanity.roi_bootstrap"
    report_bytes = render_report(payload, command=command, rows_path=rows_relative, run_path=full_relative).encode("utf-8")
    snapshot_path = _write_content(snapshot_dir, "ROI_BOOTSTRAP", report_bytes, "md")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_bytes(report_bytes)
    checkpoint = {
        "schema": "roi.bootstrap.checkpoint.v1", "generated_at": payload["generated_at"],
        "execution_policy": "PAPER_RESEARCH_ONLY_NO_ORDERS",
        "source": payload["source"], "preregistration": payload["preregistration"],
        "verification": payload["verification"],
        "outputs": {"rows": rows_relative, "run": full_relative,
                    "report": _display_path(report_path, root),
                    "report_snapshot": _display_path(snapshot_path, root)},
        "hashes": {"rows_sha256": hashlib.sha256(rows_bytes).hexdigest(),
                   "run_sha256": hashlib.sha256(full_bytes).hexdigest(),
                   "report_sha256": hashlib.sha256(report_bytes).hexdigest()},
        "counts": {"groups": len(payload["rows"]), "position_rows": payload["source"]["position_rows"],
                   "orders_placed": 0},
    }
    checkpoint_bytes = _json_bytes(checkpoint, indent=2)
    checkpoint_path = _write_content(out_dir, "roi_bootstrap_checkpoint", checkpoint_bytes, "json")
    (out_dir / "checkpoint.json").write_bytes(checkpoint_bytes)
    return {"run": full_relative, "rows": rows_relative, "report": _display_path(report_path, root),
            "report_snapshot": _display_path(snapshot_path, root),
            "checkpoint": _display_path(checkpoint_path, root), "group_count": len(payload["rows"]),
            "verification": payload["verification"]}


def _default_inputs(root: Path) -> tuple[Path, Path, Path]:
    roi_checkpoint = root / "data/roi/checkpoint.json"
    if not roi_checkpoint.is_file():
        raise FileNotFoundError("generate data/roi/checkpoint.json first or pass --run/--positions")
    roi = json.loads(roi_checkpoint.read_text(encoding="utf-8"))
    positions = roi.get("positions") or {}
    if not positions.get("path"):
        raise FileNotFoundError("ROI checkpoint has no position ledger")
    position_path = _resolve(root, positions["path"])
    run = next((source for source in roi.get("sources", []) if source.get("run_id") == positions.get("run_id")), None)
    if run is None:
        raise ValueError("ROI checkpoint position run is not present in sources")
    return _resolve(root, run["path"]), position_path, root / DEFAULT_PREREGISTRATION


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=".")
    parser.add_argument("--run", help="Strategy Lab run JSON (default: ROI checkpoint position run)")
    parser.add_argument("--positions", help="position-audit JSONL (default: ROI checkpoint ledger)")
    parser.add_argument("--preregistration", default=DEFAULT_PREREGISTRATION)
    parser.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    parser.add_argument("--report", default=DEFAULT_REPORT)
    parser.add_argument("--snapshot-dir", default="reports/snapshots")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    if args.run and args.positions:
        default_run = default_positions = None
    else:
        default_run, default_positions, _ = _default_inputs(root)
    run_path = _resolve(root, args.run) if args.run else default_run
    position_path = _resolve(root, args.positions) if args.positions else default_positions
    preregistration_path = _resolve(root, args.preregistration)
    out_dir = _resolve(root, args.out_dir)
    report_path = _resolve(root, args.report)
    snapshot_dir = _resolve(root, args.snapshot_dir)
    command_parts = ["python", "-m", "savehumanity.roi_bootstrap", "--run", _display_path(run_path, root),
                     "--positions", _display_path(position_path, root), "--preregistration", _display_path(preregistration_path, root),
                     "--out-dir", _display_path(out_dir, root), "--report", _display_path(report_path, root),
                     "--snapshot-dir", _display_path(snapshot_dir, root)]
    summary = write_bootstrap(root=root, run_path=run_path, position_path=position_path,
                              preregistration_path=preregistration_path, out_dir=out_dir,
                              report_path=report_path, snapshot_dir=snapshot_dir,
                              reproduction_command=shlex.join(command_parts))
    print(json.dumps(summary, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

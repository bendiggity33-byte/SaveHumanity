"""Reproducible, read-only ROI leaderboards for Strategy Lab run artifacts.

The module only reads JSON/JSONL evidence.  It never calls Kalshi, reads
credentials, or places orders.  ROI means historical paper PnL divided by
settled paper cost; it is not realized exchange or live-demo ROI.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import shlex
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable

from .ids import unique_filename


ROOT = Path(__file__).resolve().parents[1]
SCOPES = ("holdout", "development", "full")
METRIC_FIELDS = (
    "positions", "settled", "open", "wins", "losses", "pnl_usd",
    "cumulative_pnl_usd", "cost_basis_usd", "roi_on_settled_cost",
    "win_rate", "win_rate_wilson95", "mean_model_ev_per_contract",
    "mean_pnl_per_contract", "mean_pnl_per_contract_ci95_normal",
    "max_drawdown_usd", "max_drawdown_pct", "final_equity_usd", "profit_factor",
    "profit_factor_unbounded", "risk_reward_mean_win_over_mean_loss",
    "complement_assumed_positions", "yes_only_settled", "bootstrap",
    "yes_only_sensitivity",
)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _json_bytes(value: Any, *, indent: int | None = None) -> bytes:
    return (json.dumps(value, indent=indent, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def _jsonl_bytes(rows: Iterable[dict[str, Any]]) -> bytes:
    return "".join(
        json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
        for row in rows
    ).encode("utf-8")


def _write_content(directory: Path, logical_name: str, payload: bytes, ext: str) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / unique_filename(logical_name, payload, ext)
    if path.exists() and path.read_bytes() != payload:
        raise ValueError(f"content-addressed artifact collision: {path}")
    path.write_bytes(payload)
    return path


def _resolve(root: Path, value: str | Path) -> Path:
    path = Path(value)
    return path if path.is_absolute() else root / path


def _display_path(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def _dataset_for(path: Path) -> str:
    parts = set(path.parts)
    if "category4" in parts:
        return "category4_expanded"
    if "strategy_lab_v2" in parts:
        return "strategy_lab_v2_frozen"
    return path.parent.name or path.stem


def _checkpoint_run(root: Path, relative: str, *, replay: bool) -> Path | None:
    checkpoint_path = root / relative
    if not checkpoint_path.is_file():
        return None
    checkpoint = json.loads(checkpoint_path.read_text(encoding="utf-8"))
    if replay:
        reference = (checkpoint.get("replay", {}).get("outputs", {}) or {}).get("run")
    else:
        reference = (checkpoint.get("outputs", {}) or {}).get("run")
    if not reference:
        return None
    run_path = _resolve(root, reference)
    return run_path if run_path.is_file() else None


def discover_runs(root: Path) -> list[Path]:
    """Discover the expanded replay first, then the frozen v2 benchmark."""
    runs = []
    expanded = _checkpoint_run(root, "data/category4/replay/replay_checkpoint.json", replay=True)
    frozen = _checkpoint_run(root, "data/strategy_lab_v2/checkpoint.json", replay=False)
    for path in (expanded, frozen):
        if path is not None and path not in runs:
            runs.append(path)
    if not runs:
        raise FileNotFoundError("no Strategy Lab run found; pass --run explicitly")
    return runs


def discover_positions(root: Path, run_path: Path) -> Path | None:
    """Find the ledger referenced by the checkpoint for this exact run."""
    checkpoints = (
        ("data/category4/replay/replay_checkpoint.json", True),
        ("data/strategy_lab_v2/checkpoint.json", False),
    )
    for relative, replay in checkpoints:
        checkpoint_path = root / relative
        if not checkpoint_path.is_file() or run_path.resolve() != _checkpoint_run(root, relative, replay=replay):
            continue
        checkpoint = json.loads(checkpoint_path.read_text(encoding="utf-8"))
        outputs = (checkpoint.get("replay", {}) if replay else checkpoint).get("outputs", {}) or {}
        reference = outputs.get("positions")
        if reference:
            path = _resolve(root, reference)
            if path.is_file():
                return path
    # A caller may supply a run in a temporary/custom namespace.  Only use a
    # sibling ledger when its name unambiguously belongs to that replay.
    siblings = sorted(run_path.parent.glob("category4_position_audit__sh-*.jsonl"))
    return siblings[-1] if siblings else None


def load_source(path: Path, root: Path | None = None) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"Strategy Lab run does not exist: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or not isinstance(payload.get("runs"), dict) or not isinstance(payload.get("specs"), list):
        raise ValueError(f"invalid Strategy Lab run payload: {path}")
    return {
        "path": path,
        "relative_path": _display_path(path, root) if root is not None else path.as_posix(),
        "payload": payload,
        "sha256": _sha256(path),
        "dataset": _dataset_for(path),
        "run_id": str(payload.get("run_id") or path.stem),
    }


def _pass_rule(gate_count: int, fraction: float) -> dict[str, Any]:
    # Strategy Lab hard gates are mandatory.  For v2 this makes G4 exactly
    # 4/4 rather than allowing one hard gate to fail at a 75% threshold.
    required = max(4, math.ceil(gate_count * float(fraction) - 1e-12))
    return {
        "required_passed": required,
        "max_failed": max(0, gate_count - required),
        "rule": f"{required}/{gate_count}; {max(0, gate_count - required)} max failed",
    }


def _metric_row(source: dict[str, Any], spec: dict[str, Any], scope: str,
                result: dict[str, Any], metrics: dict[str, Any], category: str) -> dict[str, Any]:
    gates = list(spec.get("gate_names") or [])
    fraction = float(spec.get("min_gate_fraction") or 0.75)
    row = {
        "dataset": source["dataset"], "run_id": source["run_id"],
        "source_path": source["relative_path"], "source_sha256": source["sha256"],
        "source_generated_at": source["payload"].get("generated_at"),
        "execution_policy": source["payload"].get("execution_policy"),
        "scope": scope, "strategy_id": spec.get("strategy_id"),
        "spec_sha256": spec.get("payload_sha256"), "model": spec.get("model"),
        "category": category, "gate_count": len(gates), "gate_names": gates,
        "min_gate_fraction": fraction, **_pass_rule(len(gates), fraction),
    }
    for field in METRIC_FIELDS:
        row[field] = metrics.get(field)
    row["paper_entries"] = result.get("paper_entries")
    row["near_miss_count"] = result.get("near_miss_count")
    row["evaluation_count"] = result.get("evaluation_count")
    row["failed_gate_counts"] = result.get("failed_gate_counts") or {}
    row["ledger_verify"] = result.get("ledger_verify")
    row["open_positions"] = result.get("open_positions")
    signature = {key: row.get(key) for key in (
        "settled", "pnl_usd", "roi_on_settled_cost", "win_rate", "paper_entries")}
    row["metric_signature"] = hashlib.sha256(
        json.dumps(signature, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
    ).hexdigest()[:12]
    row["entry_exit"] = None
    row["rank"] = None
    settled = row.get("settled") or 0
    row["evidence_strength"] = (
        "no_settled_observations" if not settled else
        "provisional_n_lt_30" if settled < 30 else "descriptive_n_ge_30"
    )
    return row


def build_rows(sources: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for source in sources:
        payload = source["payload"]
        specs = {str(spec.get("strategy_id")): spec for spec in payload.get("specs", [])}
        for scope in SCOPES:
            scope_results = payload.get("runs", {}).get(scope, {}) or {}
            for strategy_id, result in scope_results.items():
                spec = specs.get(str(strategy_id), {"strategy_id": strategy_id})
                metrics = result.get("metrics") or {}
                rows.append(_metric_row(source, spec, scope, result, metrics, "ALL"))
                for category_metrics in metrics.get("by_category", []) or []:
                    if not isinstance(category_metrics, dict):
                        continue
                    category = str(category_metrics.get("category") or "Other")
                    rows.append(_metric_row(source, spec, scope, result, category_metrics, category))
    return rows


def _mean(values: Iterable[Any]) -> float | None:
    numbers = [float(value) for value in values if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))]
    return sum(numbers) / len(numbers) if numbers else None


def aggregate_positions(rows: list[dict[str, Any]]) -> dict[tuple[str, str, str], dict[str, Any]]:
    """Aggregate entry/exit evidence without changing the underlying ledger."""
    grouped: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        if not isinstance(row, dict):
            continue
        key = (str(row.get("scope") or "unknown"), str(row.get("strategy_id") or "unknown"),
               str(row.get("category") or "Other"))
        grouped[key].append(row)
    # Add an ALL rollup for each strategy/scope.  It overlaps category rows,
    # just like the Strategy Lab metrics and is labelled accordingly.
    all_grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for (scope, strategy, _category), group in grouped.items():
        all_grouped[(scope, strategy)].extend(group)
    for (scope, strategy), group in all_grouped.items():
        grouped[(scope, strategy, "ALL")] = group

    output: dict[tuple[str, str, str], dict[str, Any]] = {}
    for key, group in grouped.items():
        valid_settled = [row for row in group if _valid_settled(row)]
        invalid_settled = [row for row in group
                           if str(row.get("status") or "").lower() == "settled" and not _valid_settled(row)]
        entries = [row.get("entry_time_utc") for row in group if row.get("entry_time_utc")]
        exits = [row.get("settled_time_utc") for row in group if row.get("settled_time_utc")]
        durations = [float(row["settled_at"]) - float(row["entry_ts"]) for row in valid_settled
                     if isinstance(row.get("settled_at"), (int, float))
                     and isinstance(row.get("entry_ts"), (int, float))]
        examples = []
        for row in sorted(group, key=lambda item: (str(item.get("entry_time_utc") or ""), str(item.get("ticker") or "")))[:2]:
            examples.append({key: row.get(key) for key in (
                "ticker", "side", "entry_time_utc", "entry_price", "entry_bid", "entry_ask",
                "contracts", "settled_time_utc", "settlement_payout", "gross_price_move_usd",
                "pnl_usd", "complement_assumed", "audit_error")})
        cost = sum(float(row.get("cost_basis_usd") or 0.0) for row in valid_settled)
        pnl = sum(float(row.get("pnl_usd") or 0.0) for row in valid_settled)
        output[key] = {
            "scope": key[0], "strategy_id": key[1], "category": key[2],
            "rows": len(group), "settled": len(valid_settled),
            "open": sum(1 for row in group if str(row.get("status") or "").lower() != "settled"),
            "invalid_settled": len(invalid_settled),
            "wins": sum(1 for row in valid_settled if row.get("outcome") == "win"),
            "losses": sum(1 for row in valid_settled if row.get("outcome") == "loss"),
            "win_rate": (sum(1 for row in valid_settled if row.get("outcome") == "win") / len(valid_settled))
            if valid_settled else None,
            "cost_basis_usd": round(cost, 6), "pnl_usd": round(pnl, 6),
            "roi_on_settled_cost": pnl / cost if cost > 0 else None,
            "avg_entry_price": _mean(row.get("entry_price") for row in group),
            "min_entry_price": min((float(row["entry_price"]) for row in group
                                    if isinstance(row.get("entry_price"), (int, float))), default=None),
            "max_entry_price": max((float(row["entry_price"]) for row in group
                                    if isinstance(row.get("entry_price"), (int, float))), default=None),
            "avg_settlement_payout": _mean(row.get("settlement_payout") for row in valid_settled),
            "min_settlement_payout": min((float(row["settlement_payout"]) for row in valid_settled
                                          if isinstance(row.get("settlement_payout"), (int, float))), default=None),
            "max_settlement_payout": max((float(row["settlement_payout"]) for row in valid_settled
                                          if isinstance(row.get("settlement_payout"), (int, float))), default=None),
            "avg_gross_price_move_usd": _mean(row.get("gross_price_move_usd") for row in valid_settled),
            "max_abs_gross_price_move_usd": max((abs(float(row["gross_price_move_usd"])) for row in valid_settled
                                                   if isinstance(row.get("gross_price_move_usd"), (int, float))), default=None),
            "avg_entry_to_exit_hours": _mean(duration / 3600.0 for duration in durations),
            "first_entry_utc": min(entries) if entries else None,
            "last_exit_utc": max(exits) if exits else None,
            "complement_assumed": sum(1 for row in group if row.get("complement_assumed")),
            "examples": examples,
        }
    return output


def _valid_settled(row: dict[str, Any]) -> bool:
    return (str(row.get("status") or "").lower() == "settled"
            and row.get("outcome") in {"win", "loss"} and not row.get("audit_error"))


def paired_event_comparisons(position_rows: list[dict[str, Any]], *, dataset: str,
                             run_id: str) -> list[dict[str, Any]]:
    """Compare strategies on identical settled tickers, never different events.

    A strategy can have different entry prices, contract counts, and signals on
    a shared ticker; those differences remain visible in the comparison.  The
    comparison is deliberately scoped to one run, scope, and category.
    """
    events: dict[tuple[str, str, str, str], dict[str, Any]] = {}

    def add_event(row: dict[str, Any], category: str) -> None:
        key = (str(row.get("scope") or "unknown"), str(row.get("strategy_id") or "unknown"),
               category, str(row["ticker"]))
        if key not in events:
            events[key] = {
                "scope": key[0], "strategy_id": key[1], "category": key[2], "ticker": key[3],
                "cost_basis_usd": 0.0, "pnl_usd": 0.0, "contracts": 0.0,
                "wins": 0, "losses": 0, "position_count": 0,
            }
        event = events[key]
        event["cost_basis_usd"] += float(row.get("cost_basis_usd") or 0.0)
        event["pnl_usd"] += float(row.get("pnl_usd") or 0.0)
        event["contracts"] += float(row.get("contracts") or 0.0)
        event["wins"] += int(row.get("outcome") == "win")
        event["losses"] += int(row.get("outcome") == "loss")
        event["position_count"] += 1

    for row in position_rows:
        if not _valid_settled(row) or not row.get("ticker"):
            continue
        # Keep both the specific category and an overlapping ALL rollup.  The
        # latter is what the headline leaderboard uses.
        add_event(row, str(row.get("category") or "Other"))
        add_event(row, "ALL")

    grouped: dict[tuple[str, str, str], dict[str, dict[str, Any]]] = defaultdict(dict)
    for (scope, strategy, category, ticker), event in events.items():
        grouped[(scope, category, strategy)][ticker] = event

    def summarize(events_by_ticker: dict[str, dict[str, Any]], tickers: list[str]) -> dict[str, Any]:
        selected = [events_by_ticker[ticker] for ticker in tickers]
        cost = sum(event["cost_basis_usd"] for event in selected)
        pnl = sum(event["pnl_usd"] for event in selected)
        contracts = sum(event["contracts"] for event in selected)
        wins = sum(event["wins"] for event in selected)
        return {
            "settled": len(selected), "cost_basis_usd": round(cost, 6), "pnl_usd": round(pnl, 6),
            "contracts": round(contracts, 6), "wins": wins, "losses": len(selected) - wins,
            "roi_on_settled_cost": pnl / cost if cost > 0 else None,
            "win_rate": wins / len(selected) if selected else None,
            "mean_pnl_per_contract": pnl / contracts if contracts > 0 else None,
        }

    output: list[dict[str, Any]] = []
    for scope, category in sorted({(key[0], key[1]) for key in grouped}):
        # Strategy lists are sorted to make pair ordering deterministic.
        strategy_names = sorted(strategy for (group_scope, group_category, strategy) in grouped
                                if group_scope == scope and group_category == category)
        for strategy_a, strategy_b in itertools.combinations(strategy_names, 2):
            events_a = grouped[(scope, category, strategy_a)]
            events_b = grouped[(scope, category, strategy_b)]
            common = sorted(set(events_a) & set(events_b))
            if not common:
                continue
            a = summarize(events_a, common)
            b = summarize(events_b, common)
            output.append({
                "dataset": dataset, "run_id": run_id, "scope": scope, "category": category,
                "strategy_a": strategy_a, "strategy_b": strategy_b,
                "match_basis": "same ticker, scope, category, and settled outcome universe",
                "matched_events": len(common), "matched_ticker_sha256": hashlib.sha256(
                    "\n".join(common).encode("utf-8")).hexdigest(),
                "matched_ticker_examples": common[:5],
                "a": a, "b": b,
                "roi_difference_a_minus_b": (a["roi_on_settled_cost"] - b["roi_on_settled_cost"])
                if a["roi_on_settled_cost"] is not None and b["roi_on_settled_cost"] is not None else None,
                "pnl_difference_a_minus_b": round(a["pnl_usd"] - b["pnl_usd"], 6),
            })
    output.sort(key=lambda row: (row["scope"], row["category"], row["strategy_a"], row["strategy_b"]))
    return output


def attach_entry_exit(rows: list[dict[str, Any]], aggregates: dict[tuple[str, str, str], dict[str, Any]],
                      dataset: str, run_id: str) -> None:
    for row in rows:
        if row.get("dataset") != dataset or row.get("run_id") != run_id:
            continue
        key = (row["scope"], row["strategy_id"], row["category"])
        evidence = aggregates.get(key)
        if evidence is not None:
            evidence = dict(evidence)
            differences = {}
            for field in ("settled", "cost_basis_usd", "pnl_usd", "wins", "losses",
                          "roi_on_settled_cost", "win_rate"):
                expected = row.get(field)
                actual = evidence.get(field)
                differences[field] = None if expected is None or actual is None else round(float(actual) - float(expected), 9)
            evidence["metric_crosscheck"] = {
                "ok": all(value is not None and abs(value) <= (0.00000001 if field in {"roi_on_settled_cost", "win_rate"} else 0.00001)
                          for field, value in differences.items()),
                "ledger_minus_run": differences,
            }
        row["entry_exit"] = evidence


def rank_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[tuple[str, str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[(row["dataset"], row["run_id"], row["scope"], row["category"])].append(row)
    for group in groups.values():
        eligible = [row for row in group if (row.get("settled") or 0) > 0 and row.get("roi_on_settled_cost") is not None]
        eligible.sort(key=lambda row: (-float(row["roi_on_settled_cost"]), -int(row["settled"] or 0),
                                       -float(row.get("pnl_usd") or 0.0), str(row["strategy_id"])))
        for rank, row in enumerate(eligible, 1):
            row["rank"] = rank
    return rows


def build_leaderboard(sources: list[dict[str, Any]], position_rows: list[dict[str, Any]] | None = None,
                      position_source: dict[str, Any] | None = None, *, generated_at: str | None = None) -> dict[str, Any]:
    rows = rank_rows(build_rows(sources))
    position_metadata = None
    paired_comparisons: list[dict[str, Any]] = []
    if position_rows is not None and position_source is not None:
        matching_sources = [source for source in sources
                            if source["run_id"] == position_source["run_id"]
                            and source["dataset"] == position_source["dataset"]]
        if len(matching_sources) != 1:
            raise ValueError("position ledger must match exactly one supplied run and dataset")
        aggregates = aggregate_positions(position_rows)
        attach_entry_exit(rows, aggregates, position_source["dataset"], position_source["run_id"])
        paired_comparisons = paired_event_comparisons(
            position_rows, dataset=position_source["dataset"], run_id=position_source["run_id"])
        position_metadata = {
            "path": position_source["relative_path"], "sha256": position_source["sha256"],
            "dataset": position_source["dataset"], "run_id": position_source["run_id"],
            "rows": len(position_rows),
        }
    linked_rows = [row for row in rows if row.get("entry_exit") is not None]
    crosschecked = [row for row in linked_rows if row["entry_exit"].get("metric_crosscheck")]
    mismatches = [{
        "run_id": row["run_id"], "scope": row["scope"], "category": row["category"],
        "strategy_id": row["strategy_id"],
        "differences": row["entry_exit"]["metric_crosscheck"]["ledger_minus_run"],
    } for row in crosschecked if not row["entry_exit"]["metric_crosscheck"]["ok"]]
    verification = {
        "status": ("not_run" if position_rows is None else
                   "ok" if position_rows and not mismatches and len(crosschecked) == len(linked_rows) else "review"),
        "position_rows": len(position_rows) if position_rows is not None else 0,
        "ledger_linked_metric_rows": len(linked_rows),
        "crosschecked_metric_rows": len(crosschecked),
        "crosscheck_mismatches": mismatches,
        "all_linked_crosschecks_ok": (bool(position_rows) and not mismatches
                                      and len(crosschecked) == len(linked_rows)),
        "paired_comparison_rows": len(paired_comparisons),
        "formula_fields": ["settled", "cost_basis_usd", "pnl_usd", "wins", "losses",
                           "roi_on_settled_cost", "win_rate"],
    }
    evidence_timestamps = [str(source["payload"].get("generated_at")) for source in sources
                           if source["payload"].get("generated_at")]
    # Default to the evidence timestamp, not wall-clock time, so identical
    # inputs and arguments produce byte-identical durable artifacts.
    deterministic_timestamp = max(evidence_timestamps) if evidence_timestamps else "1970-01-01T00:00:00Z"
    return {
        "schema": "roi.leaderboard.v1",
        "generated_at": generated_at or deterministic_timestamp,
        "generated_at_basis": "explicit --generated-at" if generated_at else "latest source evidence timestamp",
        "execution_policy": "PAPER_RESEARCH_ONLY_NO_ORDERS",
        "ranking": {
            "primary_scope": "holdout", "metric": "roi_on_settled_cost",
            "direction": "descending", "minimum_settled_for_rank": 1,
            "provisional_threshold": 30, "rows_overlap": True,
            "note": "Rank within each run/scope/category. Do not sum overlapping scopes, models, or categories.",
        },
        "sources": [{
            "dataset": source["dataset"], "run_id": source["run_id"],
            "path": source["relative_path"], "sha256": source["sha256"],
            "generated_at": source["payload"].get("generated_at"),
            "resolved_markets": source["payload"].get("split", {}).get("resolved_markets"),
            "development_markets": source["payload"].get("split", {}).get("development_markets"),
            "holdout_markets": source["payload"].get("split", {}).get("holdout_markets"),
            "archive_sha256": source["payload"].get("inputs", {}).get("archive", {}).get("sha256"),
            "resolutions_sha256": source["payload"].get("inputs", {}).get("resolutions", {}).get("sha256"),
        } for source in sources],
        "positions": position_metadata,
        "paired_comparisons": paired_comparisons,
        "verification": verification,
        "rows": rows,
    }


def _fmt(value: Any, digits: int = 4) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value)


def _pct(value: Any, digits: int = 1) -> str:
    return "n/a" if value is None else f"{100 * float(value):.{digits}f}%"


def _ci(value: Any) -> str:
    if not isinstance(value, (list, tuple)) or len(value) != 2 or any(item is None for item in value):
        return "n/a"
    return f"{_pct(value[0])}–{_pct(value[1])}"


def _money_ci(value: Any) -> str:
    if not isinstance(value, (list, tuple)) or len(value) != 2 or any(item is None for item in value):
        return "n/a"
    return f"{_fmt(value[0], 4)} to {_fmt(value[1], 4)}"


def _md(value: Any) -> str:
    return str(value if value is not None else "n/a").replace("|", "\\|").replace("\n", " ")


def _table(headers: list[str], rows: Iterable[Iterable[Any]]) -> list[str]:
    output = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    output.extend("| " + " | ".join(_md(value) for value in row) + " |" for row in rows)
    return output


def _overall_rows(leaderboard: dict[str, Any], source: dict[str, Any]) -> list[dict[str, Any]]:
    return sorted((row for row in leaderboard["rows"]
                   if row["dataset"] == source["dataset"] and row["run_id"] == source["run_id"]
                   and row["scope"] == "holdout" and row["category"] == "ALL" and row.get("rank") is not None),
                  key=lambda row: row["rank"])


def _development_roi(leaderboard: dict[str, Any], source: dict[str, Any], strategy_id: str,
                     category: str = "ALL") -> Any:
    row = next((row for row in leaderboard["rows"] if row["dataset"] == source["dataset"]
                and row["run_id"] == source["run_id"]
                and row["scope"] == "development" and row["category"] == category
                and row["strategy_id"] == strategy_id), None)
    return row.get("roi_on_settled_cost") if row else None


def render_report(leaderboard: dict[str, Any], *, top_n: int = 15,
                  reproduction_command: str = "python -m savehumanity.roi_report",
                  rows_path: str = "", run_path: str = "") -> str:
    sources = leaderboard["sources"]
    lines = [
        "# ROI LEADERBOARD — Kalshi DEMO paper research",
        "",
        "> **PAPER RESEARCH ONLY — NO ORDERS PLACED.** ROI below is historical paper PnL / settled paper cost, not realized exchange ROI, live-demo ROI, or a recommendation to trade. NO-side entries use the labelled implied-NO complement assumption; fees are approximate. Small samples are provisional. Rows overlap across scopes, models, and categories—never sum them.",
        "",
        f"Evidence timestamp: `{leaderboard.get('generated_at')}` · basis: `{leaderboard.get('generated_at_basis')}` · schema `{leaderboard.get('schema')}` · ranking: holdout ROI descending, then settled n.",
        "",
        "## Run provenance",
        "",
    ]
    lines += _table(
        ["Dataset", "Run", "Markets", "Development", "Holdout", "Resolution SHA-256"],
        ([source["dataset"], source["run_id"], source.get("resolved_markets") or 0,
          source.get("development_markets") or 0, source.get("holdout_markets") or 0,
          str(source.get("resolutions_sha256") or "n/a")[:16]] for source in sources),
    )
    lines += ["", "Input audit (paths are repository-relative; full hashes are also in JSON):", ""]
    for source in sources:
        lines.append(f"- `{source['dataset']}`: `{source['path']}` · run SHA-256 `{source['sha256']}` · "
                     f"archive SHA-256 `{source.get('archive_sha256') or 'n/a'}` · "
                     f"resolutions SHA-256 `{source.get('resolutions_sha256') or 'n/a'}` · "
                     f"evidence timestamp `{source.get('generated_at') or 'n/a'}`.")
    if any(source["dataset"] == "category4_expanded" for source in sources):
        lines.append("- Category 4 retrieval/verification details: [CATEGORY4_RESEARCH.md](reports/category4/CATEGORY4_RESEARCH.md); strict resolution evidence is in the cited JSONL artifact.")
    if any(source["dataset"] == "strategy_lab_v2_frozen" for source in sources):
        lines.append("- Frozen v2 specifications and run details: [STRATEGY_LAB_V2_LEADERBOARD.md](reports/STRATEGY_LAB_V2_LEADERBOARD.md); specifications remain under `strategies_prereg/strategy_lab_v2/`.")
    lines += ["", "- Live DEMO evidence is not inferred from these historical runs; see [trade analysis](reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md) for the separate DEMO ledger/report.", ""]
    verification = leaderboard.get("verification") or {}
    mismatch_count = len(verification.get("crosscheck_mismatches") or [])
    lines += ["", f"Ledger verification: **{verification.get('status', 'not_run')}**; "
              f"{verification.get('ledger_linked_metric_rows', 0)} linked metric rows, "
              f"{mismatch_count} mismatches; "
              f"{verification.get('paired_comparison_rows', 0)} matched-event pair rows.", "",
              "## Best signals by holdout ROI", ""]
    for source in sources:
        overall = _overall_rows(leaderboard, source)
        lines += [f"### {source['dataset']} · `{source['run_id']}`", ""]
        table_rows = []
        for row in overall[:top_n]:
            table_rows.append([
                row["rank"], row["strategy_id"], row["model"], f"{row['gate_count']} @ {row['min_gate_fraction']:.2f}",
                row["settled"], _fmt(row["pnl_usd"], 4), _pct(row["roi_on_settled_cost"]),
                _pct(row["win_rate"]), _ci(row["win_rate_wilson95"]), _fmt(row["max_drawdown_usd"], 4),
                _fmt(row["risk_reward_mean_win_over_mean_loss"], 3), _pct(_development_roi(leaderboard, source, row["strategy_id"])),
                row["evidence_strength"],
            ])
        if table_rows:
            lines += _table(["Rank", "Strategy", "Model", "Gates", "n", "PnL $", "ROI", "Win rate", "Wilson 95", "Max DD $", "Risk/reward", "Dev ROI", "Evidence"], table_rows)
        else:
            lines.append("No settled holdout observations; ROI is n/a, not zero.")
        lines.append("")

    lines += ["## EV and statistical significance — holdout", "",
              "Mean EV is the frozen model estimate at entry. The frozen `mean_pnl_per_contract` field is the **unweighted mean of each settled position's net PnL divided by that position's contract count**; it is not total PnL divided by total contracts. Normal intervals are descriptive approximations, and a bootstrap result is shown only when the source run actually retained one. Neither is proof of a tradable edge.", "",
              "**PnL weighting review:** positive total `pnl_usd` and a negative frozen mean PnL/contract can coexist when contract counts differ. The contract-weighted ratio is `sum(pnl_usd) / sum(contracts)`, whereas the frozen field averages `pnl_usd / contracts` across positions. This is a weighting distinction, not a hidden loss or evidence of a tradable edge.", ""]
    for source in sources:
        lines += [f"### {source['dataset']} · `{source['run_id']}`", ""]
        significance_rows = []
        bootstrap_rows = []
        for row in _overall_rows(leaderboard, source)[:top_n]:
            bootstrap = row.get("bootstrap") or {}
            significance_rows.append([
                row["strategy_id"], row["settled"], _fmt(row["mean_model_ev_per_contract"], 4),
                _fmt(row["mean_pnl_per_contract"], 4), _money_ci(row["mean_pnl_per_contract_ci95_normal"]),
                row["complement_assumed_positions"], row["yes_only_settled"],
            ])
            bootstrap_rows.append([
                row["strategy_id"], bootstrap.get("iterations"),
                _money_ci(bootstrap.get("mean_pnl_per_contract_ci95")),
                _pct(bootstrap.get("positive_mean_probability")),
            ])
        if significance_rows:
            lines += _table(["Strategy", "n", "Mean EV $/contract", "Frozen mean position PnL $/contract", "Normal 95% CI $/contract", "NO complement n", "YES-only n"], significance_rows)
            lines += ["", "Bootstrap details (n/a means the source run did not retain a bootstrap estimate):", ""]
            lines += _table(["Strategy", "Iterations", "Frozen bootstrap mean-position-PnL 95% CI $/contract", "P(mean position PnL > 0)"], bootstrap_rows)
        else:
            lines.append("No settled holdout observations; EV and significance are n/a.")
        lines.append("")

    lines += ["## Best category/configuration rows — development and holdout", ""]
    for source in sources:
        source_rows = [row for row in leaderboard["rows"] if row["dataset"] == source["dataset"]
                       and row["run_id"] == source["run_id"]]
        categories = sorted({row["category"] for row in source_rows if row["category"] != "ALL"})
        lines += [f"### {source['dataset']}", ""]
        category_rows = []
        for category in categories:
            holdout = [row for row in source_rows if row["scope"] == "holdout" and row["category"] == category
                       and row.get("rank") is not None]
            development = [row for row in source_rows if row["scope"] == "development" and row["category"] == category
                           and row.get("rank") is not None]
            holdout.sort(key=lambda row: row["rank"])
            development.sort(key=lambda row: row["rank"])
            hold = holdout[0] if holdout else None
            dev = development[0] if development else None
            category_rows.append([
                category,
                hold["strategy_id"] if hold else "no settled holdout", hold["settled"] if hold else 0,
                _pct(hold["roi_on_settled_cost"]) if hold else "n/a",
                _fmt(hold["pnl_usd"], 4) if hold else "n/a",
                dev["strategy_id"] if dev else "no settled development",
                dev["settled"] if dev else 0, _pct(dev["roi_on_settled_cost"]) if dev else "n/a",
                f"H G{hold['gate_count']} / D G{dev['gate_count']}" if hold and dev else
                (f"H G{hold['gate_count']}" if hold else (f"D G{dev['gate_count']}" if dev else "n/a")),
            ])
        if category_rows:
            lines += _table(["Category", "Best holdout strategy", "H n", "H ROI", "H PnL $", "Best development strategy", "D n", "D ROI", "Gate counts"], category_rows)
        else:
            lines.append("No category breakdown is present in this run; use the ALL rows above.")
        lines.append("")

    lines += ["## Validation-gate count comparison — holdout settled n / ROI", ""]
    for source in sources:
        source_rows = [row for row in leaderboard["rows"] if row["dataset"] == source["dataset"]
                       and row["run_id"] == source["run_id"]
                       and row["scope"] == "holdout" and row["category"] == "ALL"]
        models = sorted({row["model"] for row in source_rows})
        gate_counts = sorted({row["gate_count"] for row in source_rows})
        lines += [f"### {source['dataset']}", ""]
        pivot = []
        for model in models:
            cells = [model]
            for gate_count in gate_counts:
                row = next((item for item in source_rows if item["model"] == model and item["gate_count"] == gate_count), None)
                cells.append(f"{row['settled'] or 0} / {_pct(row['roi_on_settled_cost'])}" if row else "n/a")
            pivot.append(cells)
        lines += _table(["Model"] + [f"G{count}" for count in gate_counts], pivot)
        if source_rows:
            rules = sorted({(row["gate_count"], row["required_passed"], row["max_failed"]) for row in source_rows})
            lines += ["", "Effective pass rules: " + "; ".join(f"G{count}: {required}/{count}, max failed {failed}" for count, required, failed in rules) + "."]
        lines.append("")

    lines += ["## Identical-event strategy comparisons", "",
              "When a position ledger is available, pairs are compared on the same settled ticker within the same run, scope, and category. Entry prices and contract counts can differ; the ticker-match hash and examples are retained in JSON. Aggregate rows alone are not presented as matched-event evidence.", ""]
    for source in sources:
        lines += [f"### {source['dataset']} · `{source['run_id']}`", ""]
        position_meta = leaderboard.get("positions") or {}
        if position_meta.get("run_id") != source["run_id"]:
            lines.append("No exact event-level position ledger was supplied for this run; matched-ticker comparisons are not inferred from aggregate ROI.")
            lines.append("")
            continue
        overall = _overall_rows(leaderboard, source)
        baseline = overall[0] if overall else None
        paired_rows = []
        if baseline:
            for other in overall[1:10]:
                candidates = [comparison for comparison in leaderboard.get("paired_comparisons", [])
                              if comparison["dataset"] == source["dataset"]
                              and comparison["run_id"] == source["run_id"] and comparison["scope"] == "holdout"
                              and comparison["category"] == "ALL"
                              and {comparison["strategy_a"], comparison["strategy_b"]} == {baseline["strategy_id"], other["strategy_id"]}]
                if not candidates:
                    continue
                comparison = candidates[0]
                if comparison["strategy_a"] == other["strategy_id"]:
                    a, b = comparison["a"], comparison["b"]
                else:
                    a, b = comparison["b"], comparison["a"]
                delta = comparison["roi_difference_a_minus_b"]
                if comparison["strategy_a"] != other["strategy_id"] and delta is not None:
                    delta = -delta
                paired_rows.append([
                    other["strategy_id"], baseline["strategy_id"], comparison["matched_events"],
                    _pct(a["roi_on_settled_cost"]), _pct(b["roi_on_settled_cost"]),
                    _pct(delta),
                    _fmt(a["pnl_usd"], 4), _fmt(b["pnl_usd"], 4),
                    _pct(a["win_rate"]), _pct(b["win_rate"]),
                ])
        if paired_rows:
            lines += _table(["Strategy A", "Strategy B (ROI leader)", "Matched events", "A ROI", "B ROI", "Δ ROI A−B", "A PnL $", "B PnL $", "A win rate", "B win rate"], paired_rows)
        else:
            lines.append("No shared settled tickers were available for the leading strategies; no paired ROI claim is made.")
        lines.append("")

    lines += ["## Entry / exit evidence", ""]
    position_meta = leaderboard.get("positions") or {}
    primary = next((source for source in sources if position_meta.get("run_id") == source["run_id"]),
                   sources[0] if sources else None)
    if primary and leaderboard.get("positions"):
        evidence_rows = []
        for row in _overall_rows(leaderboard, primary)[:10]:
            evidence = row.get("entry_exit")
            if not evidence:
                continue
            crosscheck = evidence.get("metric_crosscheck") or {}
            evidence_rows.append([
                row["strategy_id"], row["category"], evidence["settled"], _fmt(evidence["avg_entry_price"], 4),
                f"{_fmt(evidence['min_entry_price'], 3)}–{_fmt(evidence['max_entry_price'], 3)}",
                _fmt(evidence["avg_settlement_payout"], 4), _fmt(evidence["avg_gross_price_move_usd"], 4),
                _fmt(evidence["max_abs_gross_price_move_usd"], 4), _fmt(evidence["avg_entry_to_exit_hours"], 3),
                evidence["first_entry_utc"], evidence["last_exit_utc"],
                "match" if crosscheck.get("ok") else "CHECK", evidence["complement_assumed"],
            ])
        if evidence_rows:
            lines += _table(["Strategy", "Category", "Settled", "Avg entry", "Entry range", "Avg payout", "Avg move $/contract", "Max abs move", "Avg hold h", "First entry UTC", "Last exit UTC", "Metric check", "NO complement"], evidence_rows)
            lines += ["", "Prices and payouts are per contract; `entry_bid`/`entry_ask` in the JSON examples are the archived YES book even for an implied-NO entry. `Metric check` compares ledger settled n, wins/losses, cost, PnL, ROI, and win rate with the run metrics.", ""]
        else:
            lines.append("Position ledger was supplied, but no matching entry/exit rows were found.")
    else:
        lines.append("Position ledger not supplied for the primary run; entry/exit aggregates are not inferred.")
    lines += [
        "",
        "## Reproduce",
        "",
        "Run from the repository root:",
        "",
        "```bash",
        reproduction_command,
        "```",
        "",
        f"- Full machine-readable rows: `{rows_path or 'data/roi/roi_leaderboard_rows__*.jsonl'}`",
        f"- Full run leaderboard JSON: `{run_path or 'data/roi/roi_leaderboard__*.json'}`",
        "- Independent pre-registered uncertainty simulation: [ROI_BOOTSTRAP.md](ROI_BOOTSTRAP.md) · `python -m savehumanity.roi_bootstrap`",
        "- The generator reads only the cited run JSON and optional position JSONL; it makes no network requests.",
        "",
        "## Limitations / review",
        "",
        "- `n/a` means no settled observations or no defined ROI; it is not a zero-ROI result.",
        "- Wilson intervals describe win rate, not ROI. Bootstrap/mean-PnL intervals are retained in the JSON rows.",
        "- Exchange-verified settlements are not independent physical/index cross-checks. Archived quotes and paper fills do not prove live execution quality.",
        "- Freshness is limited to the cited artifact timestamps; this generator performs no real-time collection or authentication check.",
        "- The chronological holdout is small in the frozen benchmark; expanded replay results remain historical paper evidence and require out-of-sample/live validation before execution.",
        "",
    ]
    return "\n".join(lines)


def write_leaderboard(*, root: Path, run_paths: list[Path], position_path: Path | None,
                      out_dir: Path, report_path: Path, snapshot_dir: Path,
                      top_n: int = 15, reproduction_command: str = "",
                      generated_at: str | None = None) -> dict[str, Any]:
    sources = [load_source(path, root) for path in run_paths]
    position_rows = None
    position_source = None
    if position_path is not None:
        if not position_path.is_file():
            raise FileNotFoundError(f"position ledger does not exist: {position_path}")
        position_rows = [json.loads(line) for line in position_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        if any(not isinstance(row, dict) for row in position_rows):
            raise ValueError(f"position ledger contains a non-object row: {position_path}")
        position_dataset = _dataset_for(position_path)
        matching_sources = [source for source in sources if source["dataset"] == position_dataset]
        if len(matching_sources) != 1:
            raise ValueError("position ledger dataset must match exactly one supplied run; pass runs separately")
        position_source = {
            "path": position_path, "relative_path": _display_path(position_path, root),
            "sha256": _sha256(position_path), "dataset": position_dataset,
            "run_id": matching_sources[0]["run_id"],
        }
    leaderboard = build_leaderboard(sources, position_rows, position_source, generated_at=generated_at)
    rows_bytes = _jsonl_bytes(leaderboard["rows"])
    rows_path = _write_content(out_dir, "roi_leaderboard_rows", rows_bytes, "jsonl")
    rows_relative = _display_path(rows_path, root)
    leaderboard["outputs"] = {"rows": rows_relative}
    full_bytes = _json_bytes(leaderboard, indent=2)
    full_path = _write_content(out_dir, "roi_leaderboard", full_bytes, "json")
    full_relative = _display_path(full_path, root)
    command = reproduction_command or "python -m savehumanity.roi_report"
    report_bytes = render_report(leaderboard, top_n=top_n, reproduction_command=command,
                                 rows_path=rows_relative, run_path=full_relative).encode("utf-8")
    snapshot_path = _write_content(snapshot_dir, "ROI_LEADERBOARD", report_bytes, "md")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_bytes(report_bytes)
    checkpoint = {
        "schema": "roi.checkpoint.v1", "generated_at": leaderboard["generated_at"],
        "execution_policy": "PAPER_RESEARCH_ONLY_NO_ORDERS",
        "sources": leaderboard["sources"], "positions": leaderboard.get("positions"),
        "verification": leaderboard.get("verification"),
        "outputs": {"rows": rows_relative, "run": full_relative,
                    "report": _display_path(report_path, root),
                    "report_snapshot": _display_path(snapshot_path, root)},
        "hashes": {"rows_sha256": hashlib.sha256(rows_bytes).hexdigest(),
                   "run_sha256": hashlib.sha256(full_bytes).hexdigest(),
                   "report_sha256": hashlib.sha256(report_bytes).hexdigest()},
        "counts": {"sources": len(sources), "rows": len(leaderboard["rows"]),
                   "paired_comparisons": len(leaderboard.get("paired_comparisons") or []),
                   "position_rows": len(position_rows) if position_rows is not None else 0},
    }
    checkpoint_bytes = _json_bytes(checkpoint, indent=2)
    checkpoint_path = _write_content(out_dir, "roi_checkpoint", checkpoint_bytes, "json")
    (out_dir / "checkpoint.json").write_bytes(checkpoint_bytes)
    return {
        "run": full_relative, "rows": rows_relative,
        "report": _display_path(report_path, root), "report_snapshot": _display_path(snapshot_path, root),
        "checkpoint": _display_path(checkpoint_path, root), "row_count": len(leaderboard["rows"]),
        "top": _overall_rows(leaderboard, sources[0])[0] if sources and _overall_rows(leaderboard, sources[0]) else None,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=".", help="repository root")
    parser.add_argument("--run", action="append", help="Strategy Lab run JSON; repeat to compare runs")
    parser.add_argument("--positions", help="optional position-audit JSONL for entry/exit aggregates")
    parser.add_argument("--out-dir", default="data/roi")
    parser.add_argument("--report", default="ROI_LEADERBOARD.md")
    parser.add_argument("--snapshot-dir", default="reports/snapshots")
    parser.add_argument("--top", type=int, default=15, help="maximum overall rows per run in Markdown")
    parser.add_argument("--generated-at", help="optional report timestamp; default is the latest source evidence timestamp")
    args = parser.parse_args(argv)
    if args.top < 1:
        parser.error("--top must be positive")
    root = Path(args.root).resolve()
    run_paths = [_resolve(root, value) for value in args.run] if args.run else discover_runs(root)
    if args.positions:
        position_path = _resolve(root, args.positions)
    else:
        position_path = None
        for candidate in run_paths:
            position_path = discover_positions(root, candidate)
            if position_path is not None:
                break
    out_dir = _resolve(root, args.out_dir)
    report_path = _resolve(root, args.report)
    snapshot_dir = _resolve(root, args.snapshot_dir)
    command_parts = ["python", "-m", "savehumanity.roi_report"]
    for path in run_paths:
        command_parts += ["--run", _display_path(path, root)]
    if position_path is not None:
        command_parts += ["--positions", _display_path(position_path, root)]
    command_parts += ["--out-dir", _display_path(out_dir, root), "--report", _display_path(report_path, root),
                      "--snapshot-dir", _display_path(snapshot_dir, root), "--top", str(args.top)]
    if args.generated_at:
        command_parts += ["--generated-at", args.generated_at]
    summary = write_leaderboard(root=root, run_paths=run_paths, position_path=position_path,
                                out_dir=out_dir, report_path=report_path, snapshot_dir=snapshot_dir,
                                top_n=args.top, reproduction_command=shlex.join(command_parts),
                                generated_at=args.generated_at)
    printable = dict(summary)
    printable.pop("top", None)
    print(json.dumps(printable, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Point-in-time probability calibration research for verified DEMO resolutions.

This module is deliberately read-only with respect to exchange data.  It uses
only quotes strictly before a resolution observation timestamp and never uses
the outcome to construct a probability.  Market and model probabilities are
compared on identical tickers in chronological development/holdout scopes.
No orders, credentials, network calls, or canonical database writes are made.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from ..config import Config, categorize_series
from ..ids import unique_filename
from .data import file_sha256, load_quotes, load_resolutions, make_signals, build_features
from .specs import StrategySpec, canonical_json, spec_sha256, v1_specs


MODEL_SPEC_IDS = {
    "momentum_short": "SL-MOMENTUM-SHORT-FULL10-V1",
    "momentum_blend": "SL-MOMENTUM-BLEND-FULL10-V1",
    "reversion_short": "SL-REVERSION-SHORT-FULL10-V1",
    "reversion_blend": "SL-REVERSION-BLEND-FULL10-V1",
}
BASELINE_MODEL = "market_baseline"
CALIBRATION_POLICY = "PAPER_RESEARCH_ONLY_NO_ORDERS"


def _specs_by_id() -> dict[str, StrategySpec]:
    return {spec.strategy_id: spec for spec in v1_specs()}


def _split_index(count: int) -> int:
    if count < 2:
        return count
    return max(1, min(count - 1, int(count * 0.70)))


def _losses(p: float, y: int) -> tuple[float, float]:
    p = min(max(float(p), 1e-12), 1.0 - 1e-12)
    return (p - y) ** 2, -(y * math.log(p) + (1 - y) * math.log(1 - p))


def _metric_row(rows: list[dict[str, Any]]) -> dict[str, Any]:
    if not rows:
        return {"n": 0, "brier": None, "log_loss": None, "accuracy": None,
                "mean_predicted": None, "mean_outcome": None, "bias": None, "ece": None}
    briers: list[float] = []
    losses: list[float] = []
    correct: list[int] = []
    bins: dict[int, list[tuple[float, int]]] = defaultdict(list)
    for row in rows:
        p = float(row["model_p_yes"])
        y = int(row["outcome_yes"])
        brier, loss = _losses(p, y)
        briers.append(brier)
        losses.append(loss)
        correct.append(int((p >= 0.5) == bool(y)))
        # Fixed, pre-registered bins; the right edge is included in the last bin.
        index = min(9, max(0, int(p * 10)))
        bins[index].append((p, y))
    ece = 0.0
    for values in bins.values():
        weight = len(values) / len(rows)
        ece += weight * abs(statistics.fmean(p for p, _ in values)
                            - statistics.fmean(y for _, y in values))
    mean_p = statistics.fmean(float(row["model_p_yes"]) for row in rows)
    mean_y = statistics.fmean(int(row["outcome_yes"]) for row in rows)
    return {
        "n": len(rows), "brier": statistics.fmean(briers),
        "log_loss": statistics.fmean(losses),
        "accuracy": statistics.fmean(correct),
        "mean_predicted": mean_p, "mean_outcome": mean_y,
        "bias": mean_p - mean_y, "ece": ece,
    }


def summarize_observations(observations: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in observations:
        grouped[(str(row["model"]), str(row["scope"]))].append(row)
    output = []
    for (model, scope), rows in sorted(grouped.items()):
        output.append({"model": model, "scope": scope, **_metric_row(rows)})
    return output


def paired_bootstrap(baseline: list[dict[str, Any]], model: list[dict[str, Any]],
                     iterations: int = 1000, seed: int = 20261228) -> dict[str, Any]:
    """Paired ticker bootstrap; negative loss deltas favor the model."""
    base_by_ticker = {row["ticker"]: row for row in baseline}
    model_by_ticker = {row["ticker"]: row for row in model}
    tickers = sorted(set(base_by_ticker) & set(model_by_ticker))
    if not tickers or iterations <= 0:
        return {"n_paired": len(tickers), "iterations": iterations,
                "log_loss_delta": None, "brier_delta": None,
                "prob_log_loss_improves": None, "prob_brier_improves": None}
    base_losses: dict[str, tuple[float, float]] = {}
    model_losses: dict[str, tuple[float, float]] = {}
    for ticker in tickers:
        b = base_by_ticker[ticker]
        m = model_by_ticker[ticker]
        base_losses[ticker] = _losses(float(b["model_p_yes"]), int(b["outcome_yes"]))
        model_losses[ticker] = _losses(float(m["model_p_yes"]), int(m["outcome_yes"]))
    rng = random.Random(seed)
    log_deltas: list[float] = []
    brier_deltas: list[float] = []
    for _ in range(iterations):
        sampled = [rng.choice(tickers) for _ in tickers]
        log_deltas.append(statistics.fmean(
            model_losses[t][1] - base_losses[t][1] for t in sampled))
        brier_deltas.append(statistics.fmean(
            model_losses[t][0] - base_losses[t][0] for t in sampled))
    return {
        "n_paired": len(tickers), "iterations": iterations, "seed": seed,
        "log_loss_delta": statistics.fmean(model_losses[t][1] - base_losses[t][1] for t in tickers),
        "brier_delta": statistics.fmean(model_losses[t][0] - base_losses[t][0] for t in tickers),
        "prob_log_loss_improves": sum(delta < 0 for delta in log_deltas) / iterations,
        "prob_brier_improves": sum(delta < 0 for delta in brier_deltas) / iterations,
    }


def build_observations(*, archive: str | Path, resolutions_path: str | Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    resolutions, resolution_counters = load_resolutions(resolutions_path)
    quotes, quote_counters = load_quotes(archive, resolutions.keys())
    ordered = sorted(resolutions.values(), key=lambda row: (row.detected_at, row.ticker))
    index = _split_index(len(ordered))
    specs = _specs_by_id()
    market_spec = specs["SL-MARKET-FULL10-V1"]
    cfg = Config()
    observations: list[dict[str, Any]] = []
    missing_model_quotes = 0
    single_market_fixture = len(ordered) == 1
    for position, resolution in enumerate(ordered):
        eligible = [quote for quote in quotes.get(resolution.ticker, [])
                    if quote.ts < resolution.detected_at]
        if not eligible:
            continue
        quote = eligible[-1]
        scope = ("holdout" if single_market_fixture
                 else "development" if position < index else "holdout")
        outcome = int(resolution.result == "yes")
        category = categorize_series(resolution.ticker, cfg)
        common = {
            "ticker": resolution.ticker, "quote_ts": quote.ts,
            "resolution_ts": resolution.detected_at, "outcome_yes": outcome,
            "result": resolution.result, "category": category, "scope": scope,
            "bid": quote.bid, "ask": quote.ask, "mid": quote.mid,
            "quote_source": quote.source,
            "resolution_verified_at": (resolution.raw or {}).get("verification", {}).get("verified_at"),
            "resolution_source_url": (resolution.raw or {}).get("verification", {}).get("source_url"),
        }
        observations.append({**common, "model": BASELINE_MODEL,
                             "spec_id": market_spec.strategy_id,
                             "spec_sha256": spec_sha256(market_spec),
                             "model_p_yes": quote.mid})
        for model, spec_id in MODEL_SPEC_IDS.items():
            spec = specs[spec_id]
            features = build_features(eligible, spec)
            if not features:
                missing_model_quotes += 1
                continue
            signals = make_signals(spec, features[-1], resolution, category)
            yes = next((signal for signal in signals if signal.side == "yes"), None)
            if yes is None:
                missing_model_quotes += 1
                continue
            observations.append({**common, "model": model, "spec_id": spec_id,
                                 "spec_sha256": spec_sha256(spec),
                                 "model_p_yes": yes.model_prob_yes})
    split = {
        "rule": ("single-market fixture; holdout only and scopes are not independent"
                 if single_market_fixture else
                 "chronological by resolution detected_at; first 70% development, remaining holdout"),
        "resolved_markets": len(ordered),
        "development_markets": 0 if single_market_fixture else min(index, len(ordered)),
        "holdout_markets": len(ordered) if single_market_fixture else max(0, len(ordered) - index),
        "split_index": index, "missing_model_quote_observations": missing_model_quotes,
    }
    metadata = {
        "archive": {"path": str(archive), "sha256": file_sha256(Path(archive)), "counters": quote_counters},
        "resolutions": {"path": str(resolutions_path), "sha256": file_sha256(Path(resolutions_path)),
                        "counters": resolution_counters},
        "split": split,
    }
    return observations, metadata


def run_calibration(*, root: str | Path, archive: str | Path,
                    resolutions_path: str | Path, write: bool = True,
                    bootstrap_iterations: int = 1000) -> dict[str, Any]:
    root = Path(root).resolve()
    observations, metadata = build_observations(archive=archive, resolutions_path=resolutions_path)
    for key in ("archive", "resolutions"):
        try:
            metadata[key]["path"] = Path(metadata[key]["path"]).resolve().relative_to(root).as_posix()
        except ValueError:
            metadata[key]["path"] = str(Path(metadata[key]["path"]).resolve())
    summary = summarize_observations(observations)
    comparisons = []
    for model in MODEL_SPEC_IDS:
        baseline = [row for row in observations if row["scope"] == "holdout" and row["model"] == BASELINE_MODEL]
        model_rows = [row for row in observations if row["scope"] == "holdout" and row["model"] == model]
        comparisons.append({"model": model, "scope": "holdout",
                            **paired_bootstrap(baseline, model_rows, iterations=bootstrap_iterations)})
    payload = {
        "schema_version": "1.0", "execution_policy": CALIBRATION_POLICY,
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "inputs": metadata, "observations": observations, "summary": summary,
        "paired_holdout_comparisons": comparisons,
        "method": "latest valid quote strictly before resolution; fixed probability bins; paired ticker bootstrap",
        "limitations": "Archived DEMO quotes and small chronological samples; not live fills or realized ROI.",
    }
    if write:
        payload["outputs"] = write_calibration_outputs(payload, root=root)
    return payload


def _rows_digest(rows: list[dict[str, Any]]) -> str:
    digest = hashlib.sha256()
    for row in rows:
        digest.update(canonical_json(row).encode("utf-8"))
        digest.update(b"\n")
    return digest.hexdigest()


def write_calibration_outputs(payload: dict[str, Any], *, root: str | Path) -> dict[str, str]:
    root = Path(root).resolve()
    data_dir = root / "data" / "strategy_lab"
    reports_dir = root / "reports"
    snapshots_dir = reports_dir / "snapshots"
    data_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)
    snapshots_dir.mkdir(parents=True, exist_ok=True)
    observation_name = unique_filename("strategy_lab_calibration_observations",
                                       _rows_digest(payload["observations"]).encode(), "jsonl")
    summary_payload = {k: v for k, v in payload.items() if k not in {"observations", "outputs"}}
    summary_name = unique_filename("strategy_lab_calibration_summary",
                                   canonical_json(summary_payload).encode(), "json")
    markdown = render_calibration_markdown(payload)
    snapshot_name = unique_filename("STRATEGY_LAB_CALIBRATION", markdown.encode(), "md")

    def write_once(path: Path, expected: str) -> None:
        if path.exists():
            if path.read_text(encoding="utf-8") != expected:
                raise ValueError(f"content-addressed calibration collision: {path}")
        else:
            path.write_text(expected, encoding="utf-8")

    observation_text = "".join(json.dumps(row, sort_keys=True, allow_nan=False) + "\n"
                               for row in payload["observations"])
    write_once(data_dir / observation_name, observation_text)
    write_once(data_dir / summary_name,
               json.dumps(summary_payload, indent=2, sort_keys=True, allow_nan=False) + "\n")
    write_once(reports_dir / "STRATEGY_LAB_CALIBRATION.md", markdown)
    write_once(snapshots_dir / snapshot_name, markdown)
    return {
        "observations": f"data/strategy_lab/{observation_name}",
        "summary": f"data/strategy_lab/{summary_name}",
        "report": "reports/STRATEGY_LAB_CALIBRATION.md",
        "report_snapshot": f"reports/snapshots/{snapshot_name}",
    }


def _pct(value: float | None) -> str:
    return "n/a" if value is None else f"{value:.4f}"


def render_calibration_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# STRATEGY LAB — POINT-IN-TIME PROBABILITY CALIBRATION",
        "",
        f"_Run generated {payload['generated_at']} · {payload['execution_policy']}_",
        "",
        "> **PAPER RESEARCH ONLY — NO ORDERS PLACED.** These metrics use archived Kalshi DEMO quotes and verified resolutions. They are not live fills, realized ROI, or proof of future profitability. Model probabilities are constructed only from quotes strictly before the resolution observation timestamp.",
        "",
        "## Scope and provenance",
        "",
        f"- Resolved markets: **{payload['inputs']['split']['resolved_markets']}**; development **{payload['inputs']['split']['development_markets']}**, holdout **{payload['inputs']['split']['holdout_markets']}**",
        f"- Archive SHA-256: `{payload['inputs']['archive']['sha256']}`",
        f"- Resolutions SHA-256: `{payload['inputs']['resolutions']['sha256']}`",
        f"- Method: {payload['method']}",
        "",
        "## Calibration metrics",
        "",
        "Brier and log loss are lower-is-better. Bias is mean predicted probability minus mean outcome. ECE uses fixed 0.1 bins.",
        "",
        "| Model | Scope | n | Brier | Log loss | Accuracy | Bias | ECE |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in payload["summary"]:
        lines.append(f"| {row['model']} | {row['scope']} | {row['n']} | {_pct(row['brier'])} | {_pct(row['log_loss'])} | {_pct(row['accuracy'])} | {_pct(row['bias'])} | {_pct(row['ece'])} |")
    lines += ["", "## Paired holdout comparisons", "",
              "Negative deltas favor the model. Bootstrap intervals are not claimed; probabilities are seeded paired-ticker bootstrap diagnostics.", "",
              "| Model | Paired n | Log-loss delta | Brier delta | P(log loss improves) | P(Brier improves) |",
              "|---|---:|---:|---:|---:|---:|"]
    for row in payload["paired_holdout_comparisons"]:
        lines.append(f"| {row['model']} | {row['n_paired']} | {_pct(row['log_loss_delta'])} | {_pct(row['brier_delta'])} | {_pct(row['prob_log_loss_improves'])} | {_pct(row['prob_brier_improves'])} |")
    lines += ["", "## Limitations", "", payload["limitations"], "",
              "The holdout is chronological and small. Do not select a live strategy from calibration alone; require independent out-of-sample and authorized DEMO reconciliation.", ""]
    return "\n".join(lines)

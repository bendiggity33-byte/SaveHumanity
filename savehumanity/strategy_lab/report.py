"""Markdown and durable artifact output for Strategy Lab runs."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

from .data import iso_utc
from ..ids import unique_filename


def _pct(value: float | None) -> str:
    return "n/a" if value is None else f"{100 * value:.1f}%"


def _num(value: float | None, digits: int = 2) -> str:
    return "n/a" if value is None else f"{value:.{digits}f}"


def _table(headers: list[str], rows: Iterable[Iterable[Any]]) -> list[str]:
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    lines.extend("| " + " | ".join(str(value) for value in row) + " |" for row in rows)
    return lines


def render_markdown(payload: dict[str, Any]) -> str:
    inputs = payload["inputs"]
    split = payload["split"]
    lines = [
        "# STRATEGY LAB — VALIDATION-GATE & ROI LEADERBOARD",
        "",
        f"_Run {payload['run_id']} · generated {payload['generated_at']} · schema {payload['schema_version']}_",
        "",
        "> **PAPER RESEARCH ONLY — NO ORDERS PLACED.** These are historical counterfactuals on archived Kalshi DEMO quotes and finalized YES/NO resolutions. They are not realized exchange ROI, not live fills, and not a recommendation to trade. NO-side entries use the explicitly labelled implied-NO complement assumption. Fees are approximate and must be verified against each series before any future demo execution.",
        "",
        "## Checkpoint & provenance",
        "",
        f"- Archive: `{inputs['archive']['path']}` · SHA-256 `{inputs['archive']['sha256']}`",
        f"- Resolutions: `{inputs['resolutions']['path']}` · SHA-256 `{inputs['resolutions']['sha256']}`",
        f"- Resolved markets: **{split['resolved_markets']}**; development **{split['development_markets']}**, chronological holdout **{split['holdout_markets']}**",
        f"- Split rule: {split['rule']}",
        f"- Execution policy: `{payload['execution_policy']}`",
        f"- Positions ledger: `{payload['outputs']['positions']}`",
        f"- Near-miss ledger: `{payload['outputs']['near_misses']}`",
        "",
        "Every specification is frozen by content hash in `strategies_prereg/strategy_lab_v1/`. The full input, spec, split, and output hashes are in the run JSON; the latest checkpoint is `data/strategy_lab/checkpoint.json`.",
        "",
        "## Data-quality controls applied",
        "",
        *_table(["Control", "Result"], [
            ["Archive rows scanned", inputs["archive"]["counters"]["rows"]],
            ["Selected rows for resolved tickers", inputs["archive"]["counters"]["selected_rows"]],
            ["Empty/crossed/missing books excluded", inputs["archive"]["counters"]["invalid_or_empty_book"]],
            ["Ambiguous same-timestamp quotes excluded", inputs["archive"]["counters"]["ambiguous_same_timestamp"]],
            ["Resolution rows accepted", split["resolved_markets"]],
            ["Entries strictly before resolution observation", "enforced by signal construction and ENTRY_TIMING"],
            ["Empty-book $0.00 / $0.50 pseudo-prices", "excluded"],
        ]),
        "",
        "## Permanent strategy leaderboard",
        "",
        "Ranked by **holdout ROI on settled paper cost**, then holdout sample size. Development and full-period results are shown for audit; small samples are explicitly provisional. `n/a` means no settled observations, not zero ROI.",
        "",
    ]
    spec_by_id = {s["strategy_id"]: s for s in payload["specs"]}
    # Rank numerically; `n/a` rows sort last and are not treated as zero ROI.
    rows = []
    for spec_id, full in payload["runs"]["full"].items():
        dev = payload["runs"]["development"][spec_id]["metrics"]
        hold = payload["runs"]["holdout"][spec_id]["metrics"]
        spec = spec_by_id[spec_id]
        rows.append((hold["roi_on_settled_cost"] is None, -(hold["roi_on_settled_cost"] or 0.0), [
            spec_id, spec["model"], f"{len(spec['gate_names'])} @ {spec['min_gate_fraction']:.2f}",
            f"{dev['settled']} / {_pct(dev['roi_on_settled_cost'])}",
            f"{hold['settled']} / {_pct(hold['roi_on_settled_cost'])}",
            _pct(hold["win_rate"]), _num(hold["pnl_usd"]), _pct(hold["max_drawdown_pct"]),
            _num(hold["mean_pnl_per_contract"], 4), "yes" if hold["settled"] >= 30 else "provisional",
        ]))
    lines += _table(["Strategy", "Model", "Gates @ threshold", "Dev n / ROI", "Holdout n / ROI", "Holdout win rate", "Holdout PnL $", "Max DD", "Mean net $/contract", "Reliable?"], [r[2] for r in sorted(rows, key=lambda r: (r[0], r[1]))])
    lines += [
        "",
        "### Gate-count / configuration view",
        "",
        "The grid intentionally includes permissive HARD4 and CORE6 policies as baselines. A high ROI in those configurations is not evidence that removing safety gates is safe; compare the same model family and holdout sample first.",
        "",
    ]
    config_rows = []
    for spec in payload["specs"]:
        hold = payload["runs"]["holdout"][spec["strategy_id"]]["metrics"]
        config_rows.append([spec["strategy_id"], len(spec["gate_names"]), spec["min_gate_fraction"],
                            hold["settled"], _pct(hold["roi_on_settled_cost"]), _pct(hold["win_rate"]),
                            hold["positions"], hold["open"]])
    lines += _table(["Configuration", "Gate count", "Threshold", "Holdout settled", "Holdout ROI", "Win rate", "Positions", "Open"], config_rows)
    lines += [
        "",
        "## Statistical readout",
        "",
        "Win-rate intervals are Wilson 95% intervals. Mean net PnL/contract intervals use a normal approximation; the run JSON also contains a seeded position-bootstrap interval and probability of a positive bootstrap mean. These are descriptive diagnostics, especially with fewer than 30 settled positions.",
        "",
    ]
    stat_rows = []
    for spec in payload["specs"]:
        hold = payload["runs"]["holdout"][spec["strategy_id"]]["metrics"]
        boot = hold["bootstrap"]
        stat_rows.append([spec["strategy_id"], hold["settled"], _pct(hold["win_rate"]),
                          hold["win_rate_wilson95"], _num(hold["mean_pnl_per_contract"], 4),
                          hold["mean_pnl_per_contract_ci95_normal"],
                          _pct(boot.get("positive_mean_probability"))])
    lines += _table(["Strategy", "n", "Win rate", "Wilson 95%", "Mean net $/ctr", "Normal 95% CI", "Bootstrap P(mean>0)"], stat_rows)
    lines += [
        "",
        "## Performance by market category (holdout)",
        "",
        "Rows are strategy-category counterfactuals and overlap across competing strategies; do not sum them into a portfolio PnL.",
        "",
    ]
    category_rows = []
    for spec in payload["specs"]:
        result = payload["runs"]["holdout"][spec["strategy_id"]]
        for row in result["metrics"]["by_category"]:
            category_rows.append([spec["strategy_id"], row["category"], row["settled"],
                                  _pct(row["roi_on_settled_cost"]), _num(row["pnl_usd"]), _pct(row["win_rate"])])
    category_rows.sort(key=lambda row: (row[2] == 0, -(row[2]), row[0], row[1]))
    lines += _table(["Strategy", "Category", "Settled", "ROI", "PnL $", "Win rate"], category_rows[:100])
    if len(category_rows) > 100:
        lines.append(f"_Showing first 100 of {len(category_rows)} strategy-category rows; full data is in the run JSON._")
    lines += [
        "",
        "## Rejected opportunities and gate diagnostics",
        "",
        "Near-miss rows passed the three static hard quote/provenance/timing checks but failed RISK_LIMITS or a soft gate. They are retained separately from accepted paper entries. Full gate values can be regenerated from the frozen specs and immutable inputs.",
        "",
    ]
    rejection_rows = []
    for spec in payload["specs"]:
        result = payload["runs"]["holdout"][spec["strategy_id"]]
        failures = result.get("failed_gate_counts", {})
        rejection_rows.append([spec["strategy_id"], result["evaluation_count"], result["paper_entries"],
                               result["near_miss_count"], failures])
    lines += _table(["Strategy", "Candidates", "Paper entries", "Near misses", "Failed-gate counts (holdout)"], rejection_rows)
    lines += [
        "",
        "## SUGGESTIONS & IMPROVEMENTS",
        "",
    ]
    suggestions = payload.get("suggestions", [])
    if suggestions:
        lines.extend(f"- **{s['id']}** — {s['title']}: {s['evidence']} Proposed action: {s['action']}" for s in suggestions)
    else:
        lines.append("- Collect more chronological holdout resolutions before changing any threshold.")
    lines += [
        "",
        "## Lessons and unresolved questions",
        "",
        "- The holdout is chronological by resolution observation time; it is not a random sample and may contain different market mixes.",
        "- A paper entry is not a fill. Ask/bid execution, implied-NO pricing, fees, geo eligibility, and actual demo settlement remain unverified until an authorized demo run reconciles exchange orders.",
        "- No full-game Monte Carlo or injury model is claimed by this laboratory. It tests price-only hypotheses and complements the existing full-game simulation pipeline.",
        "- Do not select a live strategy from the best holdout row alone. Require adequate settled sample size, stable development/holdout direction, acceptable drawdown, and a new frozen version for any subsequent change.",
        "",
        "## Reproduce",
        "",
        "```bash",
        payload["reproduction_command"],
        "```",
        "",
    ]
    return "\n".join(lines)


def generate_suggestions(payload: dict[str, Any]) -> list[dict[str, str]]:
    suggestions: list[dict[str, str]] = []
    hold = payload["runs"]["holdout"]
    total_settled = sum(row["metrics"]["settled"] for row in hold.values())
    if total_settled < 100:
        suggestions.append({
            "id": "SL-S01",
            "title": "Prioritize resolved-market coverage over threshold tuning",
            "evidence": f"Only {total_settled} strategy-level holdout settlements across the grid; rankings are noise-dominated.",
            "action": "Collect more timestamped quotes and finalized resolutions; keep v1 frozen and rerun the identical grid.",
        })
    suggestions.append({
        "id": "SL-S02",
        "title": "Verify implied-NO and fee assumptions before any demo execution",
        "evidence": "NO entries use 1-YES-bid and fees use the approximate price*(1-price) model.",
        "action": "Run a read-only demo reconciliation and compare actual NO ask/fill/fee fields; retain YES-only sensitivity until verified.",
    })
    suggestions.append({
        "id": "SL-S03",
        "title": "Preserve unsuccessful configurations",
        "evidence": "HARD4/CORE6 and strict/full-gate policies are intentionally retained in the leaderboard.",
        "action": "Do not delete losing rows; use their failure counts to design a new v2 pre-registration.",
    })
    return suggestions


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")

"""Markdown and JSON rendering for the session-isolated integrity audit."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from savehumanity.ids import validate_windows_safe


def _escape(value) -> str:
    if value is None:
        return "—"
    return str(value).replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def _table(headers: list[str], rows: list[list]) -> str:
    if not rows:
        return "_No rows._\n"
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out.extend("| " + " | ".join(_escape(v) for v in row) + " |" for row in rows)
    return "\n".join(out) + "\n"


def _money(value) -> str:
    return "—" if value is None else f"{float(value):.2f}"


def _pct(value) -> str:
    return "—" if value is None else f"{float(value):.2f}%"


def _num(value, digits: int = 4) -> str:
    return "—" if value is None else f"{float(value):.{digits}f}"


def render_markdown(result: dict) -> str:
    counts = result["counts"]
    checks = result["checks"]
    severity_order = {"high": 0, "medium": 1, "info": 2}
    ordered = sorted(checks, key=lambda c: (severity_order.get(c["severity"], 3), c["code"]))
    lines = [
        "# READ-ONLY EXECUTION & RESEARCH INTEGRITY AUDIT\n\n",
        f"**Session:** `{result['session_id']}`\n",
        f"**Generated:** {result['generated_at']}\n",
        f"**Audit schema:** `{result['audit_schema']}`\n\n",
        "> **READ ONLY / FLAGGED FOR REVIEW.** The audit function placed no orders and made no API calls. "
        "It did not change the source database. A separate unsigned connectivity probe is logged in the session limitations. "
        "A local `resting` record is not proof of a fill, and this report is not a live portfolio statement.\n\n",
    ]
    source = result.get("source") or {}
    lines.append("## Source and scope\n\n")
    lines.append(_table(["Property", "Value"], [
        ["Source path", source.get("path") or "in-memory/test connection"],
        ["Source SHA-256", source.get("sha256") or "not supplied"],
        ["SQLite query_only", bool(source.get("read_only_connection"))],
        ["Games / markets", f"{counts['games']} / {counts['markets']}"],
        ["Signals / gate rows", f"{counts['signals']} / {counts['validation_gates']}"],
        ["Trades / open order records", f"{counts['trades']} / {counts['open_order_records']}"],
        ["Realized non-synthetic trades", counts["realized_non_synthetic_trades"]],
    ]))
    lines.append("\n## Verdict and check matrix\n\n")
    lines.append("**FLAGGED FOR REVIEW — not a clean verification.** High-severity items require exchange, official-source, or owner review. Clean checks are retained so the audit is reproducible.\n\n")
    lines.append(_table(["Check", "Severity", "Status", "Count", "Impact"], [[
        c["code"], c["severity"], c["status"], c["count"], c["impact"]
    ] for c in ordered]))
    lines.append("\n## Priority findings and recommended actions\n\n")
    flagged = [c for c in ordered if c["count"] and c["severity"] != "info"]
    if flagged:
        lines.append(_table(["Code", "Severity", "Count", "Recommended action"], [[
            c["code"], c["severity"], c["count"], c["recommended_action"]
        ] for c in flagged]))
    else:
        lines.append("No high/medium findings in this snapshot.\n")
    lines.append("\n## Execution evidence — every stored trade\n\n")
    lines.append("`resting` and other unconfirmed open statuses are shown as **unconfirmed fill evidence**, not as confirmed positions. Entry and exit reasoning is copied from the stored audit trail without editing it.\n\n")
    trade_rows = []
    for t in result["trade_evidence"]:
        trade_rows.append([
            t.get("id"), t.get("ticker"), t.get("status"), t.get("fill_evidence"),
            t.get("event_date"), t.get("close_time"), t.get("contracts"), t.get("price_usd"),
            t.get("units"), t.get("pnl_usd"), ", ".join(t.get("audit_flags") or []) or "none",
            t.get("entry_reason") or "—", t.get("exit_reason") or "—",
        ])
    lines.append(_table(["#", "Ticker", "Local status", "Fill evidence", "Event date", "Close time", "Contracts", "Entry $", "Units", "PnL $", "Audit flags", "Entry reasoning", "Exit reasoning"], trade_rows))
    lines.append("\n### Recorded but unconfirmed notional\n\n")
    lines.append(f"The local open-order records contain **${counts['recorded_unconfirmed_notional_usd']:.2f}** of requested notional across {counts['unconfirmed_open_records']} unconfirmed record(s). This is not confirmed exchange exposure and must not be treated as filled PnL or risk without reconciliation.\n\n")

    lines.append("\n## Gate, staking, and pre-registration audit\n\n")
    lines.append(_table(["Metric", "Value"], [
        ["BET signals", counts["bet_signals"]],
        ["Signals with incomplete gate structure", next((c["count"] for c in checks if c["code"] == "GATE_STRUCTURE"), 0)],
        ["Decision/gate inconsistencies", next((c["count"] for c in checks if c["code"] == "GATE_DECISION_CONSISTENCY"), 0)],
        ["v2 staking violations", next((c["count"] for c in checks if c["code"] == "V2_STAKING_VIOLATION"), 0)],
        ["Legacy integer-stake signals to segment", counts["legacy_stake_signals"]],
        ["Pre-registration hash mismatches", next((c["count"] for c in checks if c["code"] == "PREREGISTRATION_HASH_MISMATCH"), 0)],
        ["Pre-registration row timestamp findings", next((c["count"] for c in checks if c["code"] == "PREREGISTRATION_ROW_TIMESTAMP"), 0)],
        ["Pre-bet freeze evidence findings", next((c["count"] for c in checks if c["code"] == "PREREGISTRATION_FIRST_FREEZE"), 0)],
    ]))
    lines.append("\nThe current visible `preregistrations.frozen_at` can be overwritten by later identical runs. The audit therefore checks the earliest surviving `preregistration` ledger event separately; a row timestamp after a trade is a review finding, not automatically proof of a freeze-after-bet violation.\n\n")

    lines.append("\n## Suggestions and changes for owner review\n\n")
    lines.append("These are **proposed, not applied** changes. Requested scopes are handed to the designated owners; this isolated session did not edit canonical pipeline, registry, dashboard, or shared report files.\n\n")
    lines.append(_table(["ID", "Priority", "Status", "Proposed change", "Requested owner scope", "Validation required"], [[
        s["id"], s["priority"], s["status"], s["change"], s["requested_owner_scope"], s["validation"]
    ] for s in result.get("suggestions", [])]))

    lines.append("\n## Simulation and evaluation coverage\n\n")
    lines.append(_table(["Metric", "Value"], [
        ["Signals without a game simulation row", counts["signals_without_simulation"]],
        ["BET signals without simulation evidence", counts["bet_signals_without_simulation"]],
        ["Traded signals without simulation evidence", counts["traded_signals_without_simulation"]],
        ["Repeated signal business-key groups", counts["duplicate_signal_groups"]],
        ["Signals table has run_id", counts["signal_has_run_id"]],
    ]))
    lines.append("\nRepeated evaluations are retained as history. They are **not** automatically duplicate orders; the missing run identifier is the actual ambiguity. Simulation coverage is especially important for the traded market-slate strategy because its signal-strength report must show estimator disagreement rather than only a blended probability.\n\n")
    if result["duplicate_signal_groups"]:
        lines.append("### Repeated evaluation groups (first 25)\n\n")
        lines.append(_table(["Game", "Ticker", "Strategy", "Side", "Evaluations", "Signal IDs", "First", "Last"], [[
            g["game_id"], g["ticker"], g["strategy_id"], g.get("side"), g["evaluations"],
            ", ".join(str(x) for x in g["signal_ids"][:12]), g["first_ts"], g["last_ts"]
        ] for g in result["duplicate_signal_groups"][:25]]))
        lines.append("\n")

    lines.append("\n## Rankings — descriptive, not proof of profitability\n\n")
    rankings = result["rankings"]
    lines.append(f"> {rankings['warning']}\n\n")
    lines.append("### Best realized non-synthetic trades\n\n")
    lines.append(_table(["Trade", "Ticker", "Category", "Status", "Outcome", "Entry cost $", "Realized PnL $", "ROI on entry cost", "Small sample?"], [[
        r["trade_id"], r["ticker"], r["category"], r["status"], r["outcome"] or "— (early exit)",
        _money(r["entry_cost_usd"]), _money(r["realized_pnl_usd"]), _pct(r["roi_on_entry_cost_pct"]),
        "yes" if r["small_sample"] else "no"
    ] for r in rankings["trades"]]))
    lines.append("\n### Event-type ranking\n\n")
    lines.append(_table(["Event type", "Realized", "Settled", "Wins", "Exited", "Win rate (settled)", "PnL $", "ROI on entry cost", "Reliable (n>=5)?"], [[
        r["category"], r["realized_trades"], r["settled_trades"], r["wins"], r["exited_early"],
        _pct(r["win_rate_settled"] * 100 if r["win_rate_settled"] is not None else None),
        _money(r["realized_pnl_usd"]), _pct(r["roi_on_entry_cost_pct"]),
        "yes" if r["reliable"] else "NO — small n"
    ] for r in rankings["event_types"]]))
    lines.append("\nEarly exits have realized cash PnL but no settlement outcome; they are not counted as settlement wins. ROI uses entry cost and does not claim to be net of unknown fees.\n\n")
    lines.append("### Signal-selection ranking (not profit ranking)\n\n")
    lines.append(_table(["Signal", "Ticker", "Strategy", "Model p", "Price $", "EV $/contract", "Units", "Gates", "Simulation supported?"], [[
        s["signal_id"], s["ticker"], s["strategy_id"], _num(s["model_prob"]), _num(s["price_usd"], 2),
        _num(s["ev_per_contract"]), _num(s["units"], 2), f"{s['gates_passed']}/10",
        "yes" if s["simulation_supported"] else "NO"
    ] for s in result["signal_rankings"]]))

    lines.append("\n## Gate-failure rankings (learning diagnostics)\n\n")
    lines.append("Failures identify data or strategy weaknesses to investigate; they are not a reason to weaken validation gates. Samples below 20 are flagged as unreliable.\n\n")
    lines.append(_table(["Strategy", "Gate", "Signals", "Failed", "BET blocked", "Pass rate", "Reliable (n>=20)?"], [[
        r["strategy_id"], r["gate_name"], r["signals"], r["failed"], r["bet_blocked"],
        _pct(r["pass_rate"] * 100 if r["pass_rate"] is not None else None),
        "yes" if r["reliable_sample"] else "NO"
    ] for r in result.get("gate_failure_rankings", [])[:20]]))
    lines.append("\n### Event-type signal-selection diagnostics\n\n")
    lines.append(_table(["Event type", "Signals", "Median gates", "Mean EV $/contract", "BET signals", "Without simulation", "Interpretation"], [[
        r["category"], r["signals"], r["median_gates_passed"], _num(r["mean_ev_per_contract"], 6),
        r["bet_signals"], r["without_simulation"], r["note"]
    ] for r in result.get("event_signal_rankings", [])]))
    correlation = result.get("correlation_status") or {}
    lines.append(f"\n**Correlation status:** {correlation.get('status')} ({correlation.get('realized_non_synthetic_trades')} realized non-synthetic trade(s)). {correlation.get('note')}\n\n")

    lines.append("\n## Freshness and time-price evidence coverage\n\n")
    lines.append(_table(["Metric", "Value"], [
        ["Latest stored market retrieval", counts["latest_market_retrieved_at"]],
        ["Market age (hours)", counts["market_age_hours"]],
        ["Latest stored price tick", counts["latest_price_tick"]],
        ["Price tick age (hours)", counts["price_tick_age_hours"]],
        ["Traded tickers with <2 usable time-price observations", next((c["count"] for c in checks if c["code"] == "TRADED_TICK_COVERAGE"), 0)],
    ]))
    tick_coverage = next((c for c in checks if c["code"] == "TRADED_TICK_COVERAGE"), None)
    if tick_coverage and tick_coverage["items"]:
        lines.append("\n### Traded-ticker observation coverage\n\n")
        lines.append(_table(["Ticker", "Raw rows", "Two-sided rows", "Usable time-price rows", "Latest raw tick", "Latest usable tick"], [[
            item["ticker"], item.get("tick_count"), item.get("two_sided_tick_count"),
            item.get("usable_time_price_tick_count"), item.get("latest_tick"), item.get("latest_usable_tick")
        ] for item in tick_coverage["items"]]))
    lines.append("\nA stale snapshot cannot support a current price, exit, or live performance claim. Time-price research requires usable two-sided observations with timestamps and seconds-to-close; pseudo/dead-book prices must be excluded from that analysis.\n\n")

    lines.append("\n## Questions to answer to significantly improve performance\n\n")
    for index, question in enumerate(result["open_questions"], 1):
        lines.append(f"{index}. {question}\n")
    lines.append("\n## Limitations and Flagged for Review\n\n")
    for limitation in result["limitations"]:
        lines.append(f"- {limitation}\n")
    lines.append("\n### Evidence links\n\n")
    for link in result["evidence_links"]:
        lines.append(f"- [{link['label']}]({link['url']})\n")
    lines.append("\n---\n\nMachine-readable evidence, including every finding item and every trade reason, is in the sibling JSON artifact.\n")
    return "".join(lines)


def render_json(result: dict) -> str:
    return json.dumps(result, indent=2, sort_keys=True, default=str) + "\n"


def write_artifacts(result: dict, out_dir: str | Path) -> dict[str, str]:
    """Write content-addressed, Windows-safe session artifacts only."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    markdown = render_markdown(result)
    machine = render_json(result)
    digest = hashlib.sha256((markdown + machine).encode("utf-8")).hexdigest()[:16]
    stem = f"INTEGRITY_AUDIT__sh-60be4fd6__{digest}"
    md_path = out / f"{stem}.md"
    json_path = out / f"{stem}.json"
    validate_windows_safe(md_path.name)
    validate_windows_safe(json_path.name)
    md_path.write_text(markdown, encoding="utf-8")
    json_path.write_text(machine, encoding="utf-8")
    return {"markdown": str(md_path), "json": str(json_path), "sha256_16": digest}


__all__ = ["render_markdown", "render_json", "write_artifacts"]

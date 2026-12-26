"""Render and run the isolated offline research audit.

No network client is imported here.  The CLI is deliberately an evidence
 reporter: it can write Markdown/JSON reports but cannot place a Kalshi order.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from typing import Any, Iterable, Mapping

from .evidence__sh_a257281c_e4f3a3c0bb2e52f7 import (
    file_metadata, iter_sqlite_table, load_and_audit, read_jsonl,
)
from .statistics__sh_a257281c_b475efaa8d69d0c6 import (
    summarize_price_ticks, weather_event_study,
)


def _json_default(value: Any) -> Any:
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    return str(value)


def _md(value: Any, *, limit: int | None = None) -> str:
    if value is None or value == "":
        text = "—"
    elif isinstance(value, bool):
        text = "yes" if value else "no"
    elif isinstance(value, (list, tuple, set)):
        text = ", ".join(str(v) for v in value)
    elif isinstance(value, dict):
        text = json.dumps(value, sort_keys=True, default=_json_default)
    else:
        text = str(value)
    text = text.replace("\\", "\\\\").replace("|", "\\|").replace("\r", " ").replace("\n", " ")
    if limit is not None and len(text) > limit:
        text = text[: max(0, limit - 1)] + "…"
    return text


def _table(headers: list[str], rows: Iterable[Iterable[Any]], *, empty: str = "_No rows._") -> str:
    rows = list(rows)
    if not rows:
        return empty + "\n"
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    lines.extend("| " + " | ".join(_md(value) for value in row) + " |" for row in rows)
    return "\n".join(lines) + "\n"


def _excerpt(value: Any, limit: int | None) -> Any:
    if value is None or limit is None:
        return value
    text = str(value).replace("\r", " ").replace("\n", " ")
    return text if len(text) <= limit else text[: max(0, limit - 1)] + "…"


def _wide_row(row: Iterable[Any]) -> str:
    return "| " + " | ".join(_md(value) for value in row) + " |\n"


def _pct(value: Any) -> str:
    return "—" if value is None else f"{float(value):.2%}"


def _money(value: Any) -> str:
    return "—" if value is None else f"${float(value):,.4f}"


def _flag_codes(record: Mapping[str, Any]) -> str:
    return ", ".join(flag["code"] for flag in record.get("flags", [])) or "none"


def _source_table(audit: Mapping[str, Any]) -> str:
    rows = []
    for source in audit.get("sources", []):
        rows.append([source.get("path"), source.get("bytes", "—"),
                     source.get("sha256", "unavailable"), source.get("error", "read")])
    if audit.get("source_errors"):
        rows.append(["parse/read errors", len(audit["source_errors"]),
                     "see JSON source_errors", "flagged; records retained where possible"])
    return _table(["Source", "Bytes", "SHA-256 / status", "Read result"], rows)


def _summary_table(audit: Mapping[str, Any]) -> str:
    s = audit["summary"]
    realized = audit["realized_performance"]
    synthetic = audit["synthetic_history"]
    rows = [
        ["Evidence records", s["records"]],
        ["Accepted/placed records (including flagged)", s["accepted_or_placed"]],
        ["Projection/rejection records", s["rejected_or_projection"]],
        ["Synthetic records (excluded from realized)", s["synthetic_records"]],
        ["Synthetic projections (not settled history)", s.get("synthetic_projection_records", 0)],
        ["Verified-order records", s["verified_order_records"]],
        ["Realized demo-eligible trades", s["realized_demo_eligible"]],
        ["Verified open demo records (not realized)", s.get("open_demo_records", 0)],
        ["Flagged/unverified non-synthetic trades", s["flagged_or_unverified_trades"]],
        ["Settlements without verified order", s["settlements_without_verified_order"]],
        ["One-unit cap flags", s["unit_cap_violations"]],
        ["Duplicate client-order IDs", s["duplicate_client_order_ids"]],
        ["Duplicate normalized record IDs", s.get("duplicate_record_ids", 0)],
        ["Sub-cent price reviews", s["sub_cent_price_reviews"]],
        ["Invalid contract counts", s.get("invalid_contract_counts", 0)],
        ["Missing prices", s.get("missing_prices", 0)],
        ["Missing unit evidence", s.get("missing_unit_evidence", 0)],
        ["Missing reasoning records", s.get("missing_reasoning", 0)],
        ["Parse/read errors", s["parse_errors"]],
        ["Realized PnL (eligible only)", _money(realized["pnl_usd"])],
        ["Realized ROI (eligible only)", _pct(realized["roi"])],
        ["Synthetic-history PnL (NOT performance)", _money(synthetic["pnl_usd"])],
        ["Synthetic-history ROI (NOT performance)", _pct(synthetic["roi"])],
    ]
    return _table(["Metric", "Value"], rows)


def _ranking_tables(audit: Mapping[str, Any]) -> str:
    lines = ["## Best performing trades and event types\n\n",
             "Only `realized_demo` records appear here. Synthetic history, dry runs, unverified orders, non-demo records, and critical integrity flags are excluded.\n\n"]
    ranked = audit.get("ranked_trades_best_first", [])
    lines.append(_table(
        ["Rank", "Record", "Ticker", "Event type", "Strategy", "Side", "Contracts", "Entry $", "Units", "PnL $", "ROI"],
        [[index, r["record_id"], r["ticker"], r["event_family"], r["strategy_id"], r["side"],
          r["contracts"], r["price_usd"], r["units"], r["pnl_usd"], _pct(r["roi"])]
         for index, r in enumerate(ranked, 1)],
        empty="_No eligible realized demo trades. This is a data-quality result, not a zero-ROI strategy result._\n",
    ))
    lines.append("\n### Event-type ranking\n\n")
    lines.append(_table(
        ["Event type", "n", "Wins", "Losses", "PnL $", "Stake $", "ROI", "Win rate", "Wilson 95%", "Sample flag"],
        [[r["event_family"], r["n"], r["wins"], r["losses"], r["pnl_usd"], r["stake_usd"],
          _pct(r["roi"]), _pct(r["win_rate"]),
          _pct(r["win_rate_wilson_95"][0]) + "–" + _pct(r["win_rate_wilson_95"][1]) if r["win_rate_wilson_95"] else "—",
          "n>=30" if r["reliable_sample"] else "small n; provisional"]
         for r in audit.get("event_type_ranking", [])],
        empty="_No event-type ranking until eligible settled records exist._\n",
    ))
    lines.append("\n### Strategy ranking\n\n")
    lines.append(_table(
        ["Strategy", "n", "PnL $", "ROI", "Win rate", "Sample flag"],
        [[r["strategy_id"], r["n"], r["pnl_usd"], _pct(r["roi"]), _pct(r["win_rate"]),
          "n>=30" if r["reliable_sample"] else "small n; provisional"]
         for r in audit.get("strategy_ranking", [])],
        empty="_No strategy ranking until eligible settled records exist._\n",
    ))
    lines.append("\n### Synthetic history — deliberately not a performance ranking\n\n")
    synthetic = audit["synthetic_history"]
    lines.append(_table(["n", "PnL $", "ROI", "Win rate", "Interpretation"],
                        [[synthetic["n"], synthetic["pnl_usd"], _pct(synthetic["roi"]),
                          _pct(synthetic["win_rate"]), "Fixture history only; excluded from every realized metric"]],
                        empty="_No synthetic settled history in this input._\n"))
    return "".join(lines)


def _trade_tables(audit: Mapping[str, Any], *, compact: bool = False) -> str:
    records = audit.get("records", [])
    trades = [r for r in records if r.get("is_trade")]
    projections = [r for r in records if not r.get("is_trade")]
    lines = ["## Every accepted or placed record — reasoning and audit flags\n\n"]
    rows = []
    for r in trades:
        rows.append([
            r["record_id"], r["ticker"], r["performance_bucket"], r["decision"], r["side"],
            r["price_usd"], r["units"], r["contracts"], r["verified_order_id"] or "missing",
            r["settled"], r["pnl_usd"], _pct(r.get("roi")), _flag_codes(r),
            _excerpt(r.get("entry_reasoning"), None if not compact else 500),
            _excerpt(r.get("exit_reasoning"), None if not compact else 500),
        ])
    if rows:
        headers = ["Record", "Ticker", "Bucket", "Decision", "Side", "Price $", "Units", "Contracts",
                   "Verified order", "Settled", "PnL $", "ROI", "Flags", "Entry reasoning", "Exit reasoning"]
        lines.append("| " + " | ".join(headers) + " |\n")
        lines.append("|" + "|".join("---" for _ in headers) + "|\n")
        lines.extend(_wide_row(row) for row in rows)
        lines.append("\n")
    else:
        lines.append("_No accepted/placed records._\n")
    lines.append("\n## Every projection or rejection — gate reasons\n\n")
    projection_rows = []
    for r in projections:
        gates = r.get("gates", [])
        failed = [g["name"] for g in gates if not g["passed"]]
        projection_rows.append([
            r["record_id"], r["ticker"], r["decision"], r["event_family"], r["strategy_id"],
            r["gate_pass_fraction"], ", ".join(failed) or "none",
            _excerpt("; ".join(g.get("reasoning", "") for g in gates), 500 if compact else None),
        ])
    if projection_rows:
        headers = ["Record", "Ticker", "Decision", "Event type", "Strategy", "Gate fraction", "Failed gates", "Gate reasoning"]
        lines.append("| " + " | ".join(headers) + " |\n")
        lines.append("|" + "|".join("---" for _ in headers) + "|\n")
        lines.extend(_wide_row(row) for row in projection_rows)
        lines.append("\n")
    else:
        lines.append("_No projection/rejection records._\n")
    lines.append("\nFull, untruncated normalized reasoning and order evidence are retained in the companion JSON report.\n")
    return "".join(lines)


def _flagged_table(audit: Mapping[str, Any]) -> str:
    rows = []
    for r in audit.get("records", []):
        if r.get("synthetic") or not r.get("flags"):
            continue
        rows.append([r["record_id"], r["ticker"], r["performance_bucket"],
                     "; ".join(f["code"] + ": " + f["reason"] for f in r["flags"])])
    lines = ["## Flagged for Review\n\n",
             "These records remain as audit evidence. They are not silently repaired or deleted, and critical flags exclude them from realized performance.\n\n"]
    lines.append(_table(["Record", "Ticker", "Bucket", "Flags and reason"], rows,
                        empty="_No non-synthetic flags in this input._\n"))
    return "".join(lines)


def _gate_table(audit: Mapping[str, Any]) -> str:
    analysis = audit.get("gate_analysis", {})
    lines = ["## Validation-gate analysis\n\n",
             "Gate names are reported as found. The audit does not silently merge taxonomies such as `G01…G10`, `FRESHNESS…RISK_LIMITS`, and other parallel implementations.\n\n"]
    lines.append(_table(["Gate name (as recorded)", "Evaluations", "Passed", "Pass rate"],
                        [[g["gate_name"], g["evaluations"], g["passed"], _pct(g["pass_rate"])]
                         for g in analysis.get("by_gate", [])],
                        empty="_No gate rows in the supplied evidence._\n"))
    lines.append("\nGate pass-fraction versus win correlation (eligible realized records only): **"
                 + ("not estimable" if analysis.get("gate_pass_vs_win_correlation") is None else str(analysis["gate_pass_vs_win_correlation"]))
                 + "**. A correlation is not causal evidence.\n")
    return "".join(lines)


def _price_time_table(price_time: Mapping[str, Any] | None) -> str:
    lines = ["## Price as a function of time\n\n"]
    if not price_time:
        lines.append("_No tick input supplied. Supply `--ticks` or `--db-ticks`; no prices were fabricated._\n")
        return "".join(lines)
    lines.append(f"Analyzed {price_time['analyzed_ticks']} ticks in {price_time['series_count']} `(ticker, source)` series; "
                 f"excluded {price_time['excluded_synthetic_ticks']} synthetic ticks. Mixed-source tickers: "
                 f"{', '.join(_md(ticker) for ticker in price_time['mixed_source_tickers']) or 'none'}.\n\n")
    series = list(price_time.get("series", []))
    # Keep the Markdown manageable while retaining all series in JSON.
    series.sort(key=lambda r: (not r["sufficient_sample"], -(r["n"]), r["ticker"], r["source"]))
    if len(series) > 50:
        lines.append(f"Showing the first 50 of {len(series)} series; the JSON contains all series.\n\n")
        series = series[:50]
    lines.append(_table(
        ["Ticker", "Source", "n", "Duration s", "First → last $", "Corr(elapsed, price)", "Slope $/hour", "≥$0.10 jumps", "Duplicate timestamps"],
        [[r["ticker"], r["source"], r["n"], round(r["duration_seconds"], 3),
          f"{r['first_price']:.4f} → {r['last_price']:.4f}",
          "—" if r["correlation_elapsed_price"] is None else round(r["correlation_elapsed_price"], 4),
          "—" if r["slope_usd_per_hour"] is None else round(r["slope_usd_per_hour"], 8),
          r["jump_count"], r["duplicate_timestamp_count"]] for r in series],
        empty="_No valid ticks._\n",
    ))
    lines.append("\nCorrelation and slope are descriptive only. Series below the minimum tick count are not ranked; mixed-source series are never concatenated.\n")
    return "".join(lines)


def _weather_table(weather: Mapping[str, Any] | None) -> str:
    lines = ["## Weather forecast-revision event study\n\n"]
    if not weather:
        lines.append("_No weather revision/tick input supplied._\n")
        return "".join(lines)
    lines.append(_table(
        ["Ticker", "Revisions", "Paired revisions", "Forecast/price correlation", "Δprice per forecast unit", "Mean lag s", "Actual errors", "Mean actual−forecast"],
        [[r["ticker"], r["revision_count"], r["paired_revision_count"],
          "—" if r["forecast_price_correlation"] is None else round(r["forecast_price_correlation"], 4),
          "—" if r["price_delta_per_forecast_unit"] is None else round(r["price_delta_per_forecast_unit"], 6),
          "—" if r["mean_revision_lag_seconds"] is None else round(r["mean_revision_lag_seconds"], 2),
          r["actual_error_count"],
          "—" if r["mean_actual_minus_forecast"] is None else round(r["mean_actual_minus_forecast"], 4)]
         for r in weather.get("series", [])],
        empty="_No usable weather revision pairs._\n",
    ))
    lines.append("\nThis is an observational event study, not proof that forecasts caused price moves. Actuals and revisions require provenance review before trading use.\n")
    return "".join(lines)


def _limitations_and_suggestions(audit: Mapping[str, Any]) -> str:
    s = audit["summary"]
    lines = ["## Connected-tool limitations and manual review\n\n",
             "- This run is **offline and read-only**: no Kalshi REST/WebSocket request, authentication check, order, or real-money operation was performed.\n",
             "- SQLite inputs are opened with `mode=ro`; JSONL inputs are never rewritten. Source hashes are listed above for reproducibility.\n",
             f"- {s['parse_errors']} parse/read error(s) were logged. Records that could be parsed were retained; malformed rows were not invented.\n",
             "- A demo label or a recorded demo gate is not a live exchange reconciliation. Exchange-side order/status verification remains a separate Actions/manual task.\n",
             "- Price-grid validation requires market-specific tick metadata. Sub-cent and off-grid records are flagged for review, not silently declared valid or invalid.\n",
             "- The one-unit check uses recorded units and, when supplied, an explicit bankroll/unit assumption. It does not reconcile the live demo bankroll.\n",
             "- Synthetic classification uses structured labels/provenance, not narrative explanations. Review any disputed label before using the report for strategy decisions.\n",
             "- GitHub Issues/Projects and other connected apps were not used to mutate shared outputs by this isolated pack.\n\n",
             "## Suggestions and changes (proposed only)\n\n"]
    suggestions = []
    if s["settlements_without_verified_order"]:
        suggestions.append(f"Reconcile {s['settlements_without_verified_order']} settlement record(s) against exchange order IDs before including them in performance.")
    if s["unit_cap_violations"]:
        suggestions.append(f"Review {s['unit_cap_violations']} one-unit/stake flag(s); do not tune thresholds until the sizing defect is understood.")
    if s["duplicate_client_order_ids"]:
        suggestions.append(f"Investigate {s['duplicate_client_order_ids']} duplicated client-order ID group(s); preserve idempotency and avoid duplicate POSTs.")
    if s.get("duplicate_record_ids"):
        suggestions.append(f"Reconcile {s['duplicate_record_ids']} duplicate normalized record ID group(s) before using performance aggregates.")
    if s["realized_demo_eligible"] < 30:
        suggestions.append("Collect a larger verified demo sample before promoting, pruning, or scaling a strategy; current rankings are provisional.")
    if not suggestions:
        suggestions.append("No automatic change is justified by this evidence alone; retain the current pre-registrations and collect out-of-sample results.")
    for suggestion in suggestions:
        lines.append(f"- **PROPOSED:** {suggestion} No threshold or production setting was changed by this report.\n")
    lines.append("\n## Questions to answer next\n\n")
    for question in audit.get("open_questions", []):
        lines.append(f"1. {question}\n")
    return "".join(lines)


def render_report(audit: Mapping[str, Any], *, price_time: Mapping[str, Any] | None = None,
                  weather: Mapping[str, Any] | None = None, generated_at: str | None = None,
                  compact: bool = False) -> str:
    """Render the main trade-analysis & strategy-research report."""
    stamp = generated_at or datetime.now(timezone.utc).isoformat()
    lines = [
        "# TRADE ANALYSIS & STRATEGY RESEARCH — isolated offline audit\n\n",
        f"Generated: `{stamp}`  \nSchema: `{audit.get('schema_version', 'unknown')}`  \n",
        "> **Safety:** Kalshi DEMO only. This report places no orders and uses no credentials. Synthetic history is never included in realized PnL, ROI, win rate, correlations, or rankings.\n\n",
        "## Provenance and reproducibility\n\n",
        _source_table(audit), "\n",
        "## Portfolio and evidence summary\n\n",
        _summary_table(audit), "\n",
        _ranking_tables(audit), "\n",
        _trade_tables(audit, compact=compact), "\n",
        _flagged_table(audit), "\n",
        _gate_table(audit), "\n",
        _price_time_table(price_time), "\n",
        _weather_table(weather), "\n",
        _limitations_and_suggestions(audit),
    ]
    return "".join(lines)


def _read_optional_jsonl(path: str | None) -> tuple[list[dict], list[dict]]:
    return read_jsonl(path) if path else ([], [])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", help="hash-chain JSONL evidence (read only)")
    parser.add_argument("--db", help="SQLite evidence database (opened mode=ro)")
    parser.add_argument("--direct", help="optional JSONL direct trade/evaluation records")
    parser.add_argument("--ticks", help="optional JSONL price ticks")
    parser.add_argument("--db-ticks", action="store_true", help="stream price_ticks from --db (memory intensive)")
    parser.add_argument("--weather-revisions", help="optional JSONL weather revisions")
    parser.add_argument("--weather-actuals", help="optional JSONL weather actuals")
    parser.add_argument("--db-weather", action="store_true", help="also stream weather_revisions/weather_actuals from --db")
    parser.add_argument("--unit-usd", type=float, default=None, help="optional explicit dollars per one unit")
    parser.add_argument("--max-units", type=float, default=1.0)
    parser.add_argument("--min-ticks", type=int, default=5)
    parser.add_argument("--output", required=True, help="Markdown report path")
    parser.add_argument("--json-output", help="optional full normalized JSON report path")
    parser.add_argument("--generated-at", help="override timestamp for reproducible tests/artifacts")
    parser.add_argument("--compact", action="store_true", help="truncate wide Markdown reasoning; JSON remains complete")
    args = parser.parse_args(argv)
    if not 0 < args.max_units <= 1.0:
        parser.error("--max-units must be >0 and <=1.0; the audit cannot weaken the one-unit policy")

    audit = load_and_audit(ledger_path=args.ledger, db_path=args.db, direct_path=args.direct,
                           unit_usd=args.unit_usd, max_units=args.max_units)
    tick_records, tick_errors = _read_optional_jsonl(args.ticks)
    if args.db_ticks:
        if not args.db:
            parser.error("--db-ticks requires --db")
        tick_records.extend(iter_sqlite_table(args.db, "price_ticks"))
    price_time = summarize_price_ticks(tick_records, min_ticks=max(1, args.min_ticks)) if (args.ticks or args.db_ticks) else None
    revision_records, revision_errors = _read_optional_jsonl(args.weather_revisions)
    actual_records, actual_errors = _read_optional_jsonl(args.weather_actuals)
    if args.db_weather:
        if not args.db:
            parser.error("--db-weather requires --db")
        revision_records.extend(iter_sqlite_table(args.db, "weather_revisions"))
        actual_records.extend(iter_sqlite_table(args.db, "weather_actuals"))
    weather = None
    if args.weather_revisions or args.weather_actuals or args.db_weather:
        weather = weather_event_study(revision_records, tick_records, actual_records)
    for path in (args.ticks, args.weather_revisions, args.weather_actuals):
        if path:
            audit.setdefault("sources", []).append(file_metadata(path))
    extra_errors = tick_errors + revision_errors + actual_errors
    if extra_errors:
        audit.setdefault("source_errors", []).extend(extra_errors)
        audit["summary"]["parse_errors"] = len(audit["source_errors"])
    report = render_report(audit, price_time=price_time, weather=weather,
                           generated_at=args.generated_at, compact=args.compact)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(report, encoding="utf-8")
    if args.json_output:
        json_output = Path(args.json_output)
        json_output.parent.mkdir(parents=True, exist_ok=True)
        payload = dict(audit)
        payload["price_time"] = price_time
        payload["weather"] = weather
        json_output.write_text(json.dumps(payload, indent=2, sort_keys=True, default=_json_default) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(output), "summary": audit["summary"],
                      "realized_demo_eligible": audit["summary"]["realized_demo_eligible"]}, sort_keys=True))
    return 0


if __name__ == "__main__":  # pragma: no cover - exercised through __main__
    raise SystemExit(main())

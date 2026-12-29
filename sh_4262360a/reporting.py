"""Markdown and JSON artifact generation for the walk-forward harness."""
from __future__ import annotations

import json
import math
import re
import statistics
from pathlib import Path
from typing import Any, Iterable

from .analytics import time_price_summary, weather_event_study
from .walkforward import Ledger, rank_event_types, rank_trades, sha256_text


def _cell(value: Any) -> str:
    if value is None:
        return "—"
    if isinstance(value, float):
        return format(value, ".6g") if math.isfinite(value) else str(value)
    if isinstance(value, (list, tuple, set)):
        value = ", ".join(str(v) for v in value)
    text = str(value).replace("|", "\\|").replace("\n", " ").replace("\r", " ")
    return text if len(text) <= 500 else text[:497] + "…"


def md_table(headers: list[str], rows: Iterable[Iterable[Any]]) -> str:
    rows = list(rows)
    if not rows:
        return "_No rows._\n"
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    lines.extend("| " + " | ".join(_cell(value) for value in row) + " |" for row in rows)
    return "\n".join(lines) + "\n"


def _header(title: str, result: dict[str, Any]) -> str:
    return (
        f"# {title}\n\n"
        "> **PAPER-ONLY WALK-FORWARD RESEARCH — NO ORDERS PLACED.**\n"
        "> Synthetic fixtures are mechanism tests only. Archived Kalshi DEMO quotes are not official "
        "statistics or verified fills; official-final paper settlements are reported separately. "
        "Verified-demo performance is zero in this harness because it places no orders.\n\n"
        f"Strategy: `{result['strategy']['strategy_id']}`\n"
        f"Pre-registration SHA-256: `{result['strategy']['payload_sha256']}`\n"
        f"Execution policy: **{result['execution_policy']}**\n"
        f"Ledger verification: **{result['ledger_verify']}**\n\n"
    )


def _performance_table(result: dict[str, Any]) -> str:
    p = result["performance"]
    rows: list[list[Any]] = []
    by_class = p.get("by_evidence_class", {})
    counts = p.get("evidence_class_counts", {})
    classes = sorted(by_class) or ["synthetic_fixture"]
    for evidence_class in classes:
        values = by_class.get(evidence_class, {})
        label = ("Paper / Kalshi DEMO archive + official final"
                 if evidence_class == "kalshi_demo_archive" else
                 "Paper / synthetic fixture" if evidence_class == "synthetic_fixture" else
                 f"Paper / {evidence_class}")
        rows.extend([
            [label, "Evaluations", values.get("evaluations", p["evaluations"] if len(classes) == 1 else 0)],
            [label, "Paper trades", values.get("paper_trades", p["paper_trades"] if len(classes) == 1 else 0)],
            [label, "Settled paper trades", values.get("settled_paper_trades", p["settled_paper_trades"] if len(classes) == 1 else 0)],
            [label, "Cost basis (USD)", round(values.get("cost_basis_usd", p["cost_basis_usd"] if len(classes) == 1 else 0), 4)],
            [label, "Paper PnL (USD)", round(values.get("paper_pnl_usd", p["paper_pnl_usd"] if len(classes) == 1 else 0), 4)],
            [label, "Paper ROI (%)", _rounded(values.get("paper_roi_pct", p["paper_roi_pct"] if len(classes) == 1 else None))],
        ])
    official_rows = sum(
        1 for r in result["records"]
        if r["market_conditions"].get("settlement_evidence_class") == "official_verified")
    rows.extend([
        ["Evidence accounting", "Paper records (execution class)",
         counts.get("paper", p["evaluations"] if result["mode"] == "paper" else 0)],
        ["Evidence accounting", "Synthetic-fixture market rows",
         counts.get("synthetic_fixture", p["evaluations"] if classes == ["synthetic_fixture"] else 0)],
        ["Evidence accounting", "Archived-demo market rows",
         counts.get("kalshi_demo_archive", p["evaluations"] if classes == ["kalshi_demo_archive"] else 0)],
        ["Evidence accounting", "Official-final settlement rows",
         counts.get("official_verified", official_rows)],
        ["Paper / all classes", "Open paper trades", p["open_paper_trades"]],
        ["Paper / all classes", "Rejected evaluations", p["rejected"]],
        ["Official final feed", "Settled paper records using official outcomes",
         sum(1 for r in result["records"] if r["decision"] == "BET" and r["outcome"] in ("win", "loss")
             and r["market_conditions"].get("settlement_evidence_class") == "official_verified")],
        ["Verified Kalshi demo", "Verified demo trades", p["verified_demo_trades"]],
        ["Verified Kalshi demo", "Verified demo PnL / ROI", "N/A — no demo order or fill in this harness"],
    ])
    return md_table(["Evidence class", "Metric", "Value"], rows)


def _rounded(value: Any) -> Any:
    return round(value, 4) if isinstance(value, (int, float)) else value


def _gate_rows(record: dict[str, Any]) -> list[list[Any]]:
    return [[g["gate_name"], "PASS" if g["passed"] else "FAIL", g.get("value"), g.get("detail")]
            for g in record["gates"]]


def render_trade_report(result: dict[str, Any]) -> str:
    records = result["records"]
    lines = [_header("TRADE ANALYSIS & STRATEGY RESEARCH", result)]
    lines.append("## 1. Portfolio performance — evidence classes kept separate\n\n")
    lines.append(_performance_table(result))
    lines.append("\n### Calibration (prior events only)\n\n")
    c = result["calibration"]
    lines.append(md_table(["Metric", "Value"], [
        ["Prior prediction rows", c["n"]], ["Model log-loss", _rounded(c["model_logloss"])],
        ["Market log-loss", _rounded(c["market_logloss"])],
        ["Model weight", _rounded(c["w_model"])], ["Market weight", _rounded(c["w_market"])],
        ["Calibrated for live anchoring?", c["calibrated"]],
    ]))
    lines.append("\n## 2. Every paper trade — entry, exit, market conditions, and gates\n\n")
    trades = [r for r in records if r["decision"] == "BET"]
    if not trades:
        lines.append("No paper trades were accepted. Rejected evaluations are retained below; this is a valid fail-closed result.\n")
    for trade in trades:
        lines.append(f"\n### Trade {trade['evaluation_id']} — {trade['game_id']} ({trade['side'].upper()})\n\n")
        lines.append(f"- **Entry reasoning:** {trade['entry_reason']}\n")
        lines.append(f"- **Exit / settlement reasoning:** {trade['exit_reason']}\n")
        lines.append(f"- **Market conditions:** {trade['market_conditions']}\n")
        lines.append(f"- **Price / model / EV:** ${trade['price_usd']:.4f} / {trade['model_prob']:.4f} / ${trade['ev_per_contract']:.4f} per contract\n")
        lines.append(f"- **Size:** {trade['units']} unit(s), {trade['contracts']} contract(s), stake ${trade['stake_usd']:.4f}\n")
        lines.append(f"- **Outcome / PnL / ROI:** {trade['outcome']} / {trade['pnl_usd']} / {trade['roi_pct']}\n")
        lines.append(f"- **Pick hash / published before tip:** `{trade['pick_sha256']}` / {trade['published_before_tip']}\n")
        lines.append("- **Concerns:** " + (", ".join(trade["concerns"]) or "none recorded") + "\n\n")
        lines.append(md_table(["Gate", "Status", "Value", "Reason"], _gate_rows(trade)))
    lines.append("\n## 3. Every evaluation — accepted, rejected, and not executed\n\n")
    lines.append(md_table(
        ["ID", "Game", "League", "Side", "Price $", "Model p", "EV $", "Units", "Decision", "Gates", "Failed gates", "Concerns"],
        [[r["evaluation_id"], r["game_id"], r["league"], r["side"], r["price_usd"],
          round(r["model_prob"], 4), round(r["ev_per_contract"], 4), r["units"], r["decision"],
          f"{r['gates_passed']}/{r['gates_total']} ({r['gate_pass_fraction']:.1%})",
          r["failed_gates"], r["concerns"]] for r in records]))
    lines.append("\n### Rejection reasoning and concerns\n\n")
    rejected = [r for r in records if r["decision"] == "REJECT"]
    if rejected:
        for r in rejected:
            lines.append(f"- **{r['game_id']} ({r['ticker']})**: {r['entry_reason']}\n"
                         f"  Concerns: {', '.join(r['concerns']) or 'none'}; no position, no PnL.\n")
    else:
        lines.append("No rejected evaluations in this run.\n")
    lines.append("\n## 4. Signal strength and estimator disagreement\n\n")
    lines.append(md_table(
        ["Game", "Estimator A", "Estimator B", "Disagreement (headline)", "Blend", "Market home", "Final home", "MC stderr"],
        [[r["game_id"], round(r["estimator_a_home_win"], 4), round(r["estimator_b_home_win"], 4),
          round(r["disagreement"], 4), round(r["blend_home_prob"], 4), round(r["market_home_prob"], 4),
          round(r["final_home_prob"], 4), "see gate SAMPLE_MC"] for r in records]))
    lines.append("\nDisagreement is the headline confidence signal; the blend and market-anchored probability sit underneath it. "
                 "A high pass count never overrides a failed hard gate.\n")
    lines.append("\n## 5. Correlations and research diagnostics\n\n")
    settled = [r for r in records if r["decision"] == "BET" and r["outcome"] in ("win", "loss")]
    if len(settled) >= 3:
        xs = [r["disagreement"] for r in settled]
        ys = [r["pnl_usd"] or 0 for r in settled]
        mx, my = statistics.fmean(xs), statistics.fmean(ys)
        den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
        corr = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den if den else None
        lines.append(f"Pearson correlation(disagreement, paper PnL), n={len(settled)}: **{corr}**\n")
    else:
        lines.append("Insufficient settled paper trades for a correlation estimate; no correlation is claimed.\n")
    lines.append("\n## 6. Daily parlays / player props\n\n")
    lines.append("No verified player game-log feed was supplied to this harness, so no 9-of-last-10 parlay is priced or published. "
                 "The canonical pipeline's parlay module remains a separate claimed scope. This is an explicit data gap, not a zero-probability parlay.\n")
    return "".join(lines)


def render_rankings(result: dict[str, Any]) -> str:
    lines = [_header("RANKINGS — BEST TRADES & EVENT TYPES", result)]
    lines.append("## Best performing paper trades (realized PnL)\n\n")
    lines.append(md_table(["Trade", "Game", "Event type", "Side", "Entry $", "Outcome", "PnL $", "ROI %"],
                          [[r["evaluation_id"], r["game_id"], r["event_type"], r["side"], r["price_usd"],
                            r["outcome"], r["pnl_usd"], r["roi_pct"]] for r in rank_trades(result["records"])]))
    lines.append("\n## Best performing event types (paper only; small-n flagged)\n\n")
    rows = []
    for event_type, values in rank_event_types(result["records"]):
        rows.append([event_type, values["n"], values["wins"], round(values["pnl_usd"], 4),
                     _rounded(values["roi_pct"]), "yes" if values["reliable"] else "NO — n<5"])
    lines.append(md_table(["Event type", "Trades", "Wins", "PnL $", "ROI %", "Reliable?"], rows))
    lines.append("\nRejected counterfactuals and unverified demo labels are excluded from these rankings.\n")
    return "".join(lines)


def render_weather_report(result: dict[str, Any], revisions: list[dict[str, Any]],
                          ticks: list[dict[str, Any]], actuals: list[dict[str, Any]]) -> str:
    study = weather_event_study(revisions, ticks, actuals)
    lines = [_header("WEATHER MARKET RESEARCH", result)]
    lines.append("> The supplied weather rows are synthetic fixtures. They demonstrate the event-study calculation only; "
                 "they are not NWS observations or Kalshi weather quotes.\n\n")
    lines.append(md_table(["Metric", "Value"], [
        ["Revisions", study["n_revisions"]], ["Paired revision/price events", study["n_paired_events"]],
        ["Beta: Δprice per forecast unit", study["beta_price_per_forecast_unit"]],
        ["Correlation(Δforecast, Δprice)", study["correlation"]],
        ["Latest actual vs nearest forecast", study["latest_actual_vs_forecast"]],
    ]))
    lines.append("\n## Per-ticker revision response\n\n")
    lines.append(md_table(["Ticker", "Paired events", "Beta", "Correlation"],
                          [[row.get("ticker"), row.get("n"), row.get("beta"), row.get("correlation")]
                           for row in study["by_ticker"]]))
    lines.append("\n## Actual vs prior forecast\n\n")
    lines.append(md_table(["Ticker", "Actual ts", "Actual", "Forecast ts", "Forecast", "Absolute error", "Status"],
                          [[row.get("ticker"), row.get("actual_ts"), row.get("actual_value"),
                            row.get("forecast_ts"), row.get("forecast_value"), row.get("absolute_error"),
                            row.get("status")] for row in study["actual_comparisons"]]))
    lines.append("\n## Revision event windows\n\n")
    lines.append(md_table(["Ticker", "Revision ts", "Forecast", "Δforecast", "Price before", "Price after", "Δprice", "Response seconds"],
                          [[e.get("ticker"), e.get("ts"), e.get("forecast_value"), e.get("delta_forecast"),
                            e.get("price_before"), e.get("price_after"), e.get("delta_price"), e.get("response_seconds")]
                           for e in study["events"]]))
    lines.append("\nInterpretation: a positive beta or a lagged response is only a candidate research pattern. "
                 "Forecast revisions, actual weather, and unexpected events must be joined to verified timestamps before any trading inference.\n")
    return "".join(lines)


def render_price_time_report(result: dict[str, Any], ticks: list[dict[str, Any]]) -> str:
    summary = time_price_summary(ticks)
    lines = [_header("PRICE × TIME RESEARCH", result)]
    lines.append("> Synthetic price series only. News links are copied only when present on a tick; no causal news attribution is invented.\n\n")
    lines.append(md_table(["Metric", "Value"], [
        ["Ticks", summary.get("n")], ["First price $", summary.get("first_price")],
        ["Last price $", summary.get("last_price")], ["Slope $ / second", summary.get("slope_usd_per_second")],
        ["Correlation(time, price)", summary.get("correlation_time_price")],
    ]))
    lines.append("\n## Per-ticker time-price series\n\n")
    lines.append(md_table(["Ticker", "Ticks", "First $", "Last $", "Slope $ / second", "Correlation"],
                          [[row.get("ticker"), row.get("n"), row.get("first_price"), row.get("last_price"),
                            row.get("slope_usd_per_second"), row.get("correlation_time_price")]
                           for row in summary.get("series", [])]))
    lines.append("\n## Sharp moves ≥ $0.10 (same ticker only)\n\n")
    lines.append(md_table(["Ticker", "From $", "To $", "Δ $", "Seconds between", "News status", "News URLs"],
                          [[m.get("ticker"), m.get("from_price"), m.get("to_price"), m.get("delta_usd"),
                            m.get("seconds_between"), m.get("news_status"), m.get("news_urls")]
                           for m in summary.get("sharp_moves", [])]))
    lines.append("\nThe time-price series is stored with epoch seconds and seconds-to-close where available. "
                 "A sharp move is an alert for review, not proof that news caused it.\n")
    return "".join(lines)


def render_daily_slate(result: dict[str, Any]) -> str:
    """Daily projection and paper-bet surfaces, with USD and epoch seconds."""
    lines = [_header("DAILY SLATE — PROJECTIONS vs PAPER BETS", result)]
    records = result["records"]
    dates = sorted({r["date"] for r in records})
    lines.append("## Daily summary\n\n")
    summary_rows = []
    for date in dates:
        day = [r for r in records if r["date"] == date]
        summary_rows.append([
            date, len(day), sum(r["decision"] == "BET" for r in day),
            sum(r["decision"] == "REJECT" for r in day),
            sum(r["decision"] == "ELIGIBLE_NOT_EXECUTED" for r in day),
            round(sum(r["planned_units"] for r in day if r["decision"] == "BET"), 4),
        ])
    lines.append(md_table(
        ["Date", "Evaluations", "Paper bets", "Rejected", "Eligible not executed", "Paper units"],
        summary_rows,
    ))
    lines.append("\n## Projection / evaluation surface (not orders)\n\n")
    lines.append(md_table(
        ["Date", "Game", "League", "Side", "Price USD", "Model p", "EV USD/contract",
         "Published UTC", "Event start UTC", "Seconds to close", "Decision", "Failed gates"],
        [[r["date"], r["game_id"], r["league"], r["side"], r["price_usd"],
          round(r["model_prob"], 6), round(r["ev_per_contract"], 6),
          r["published_at"], r["event_start"], r["seconds_to_close_at_evaluation"],
          r["decision"], r["failed_gates"]] for r in records],
    ))
    lines.append("\n## Paper bet surface (synthetic unless explicitly official-input paper)\n\n")
    bets = [r for r in records if r["decision"] == "BET"]
    lines.append(md_table(
        ["Game", "Side", "Entry USD", "Units", "Contracts", "Stake USD", "Outcome", "PnL USD", "ROI %", "Evidence"],
        [[r["game_id"], r["side"], r["price_usd"], r["units"], r["contracts"], r["stake_usd"],
          r["outcome"], r["pnl_usd"], r["roi_pct"], r["execution_class"]] for r in bets],
    ))
    lines.append("\nVerified Kalshi demo surface: **0 trades, no PnL, no order IDs**. "
                 "Projection rows are research evaluations, not authorization to place orders.\n")
    return "".join(lines)


def render_suggestions(result: dict[str, Any]) -> str:
    lines = [_header("SUGGESTIONS & CHANGE LOG", result)]
    lines.append("Frozen strategy specs are never edited in place. A changed threshold requires a new strategy_id and a new pre-registration hash.\n\n")
    lines.append(md_table(["Suggestion", "Rationale", "Status", "Experiment result"],
                          [[s["title"], s["rationale"], s["status"], s["experiment_result"]]
                           for s in result["suggestions"]]))
    lines.append("\n## Implemented in this harness\n\n")
    for item in [
        "Chronological walk-forward evaluation with prior-only market-anchor calibration.",
        "Two estimators with disagreement as the headline confidence signal and pinned home-win-rate HCA.",
        "Ten gates per event, ≥75% threshold, provenance/risk hard vetoes, and full rejection reasoning.",
        "Standardized 1-unit confidence tiers with a hard one-unit cap and contract-notional check.",
        "Pre-registration hashes, pre-outcome pick hashes, tamper-evident ledger verification, and idempotency keys.",
        "Separate paper/synthetic and verified-demo performance surfaces; no order-sending code path.",
        "Rankings, open questions, weather event study, price-time analysis, and manual-review limitations.",
    ]:
        lines.append(f"- {item}\n")
    return "".join(lines)


def render_questions(result: dict[str, Any]) -> str:
    p = result["performance"]
    lines = [_header("OPEN QUESTIONS — ANSWER THESE TO IMPROVE PERFORMANCE", result)]
    questions = [
        "Does estimator disagreement predict out-of-sample calibration error as settled history grows?",
        "Does the market-anchored blend beat model-only and market-only log-loss on held-out games?",
        "Which gate blocks the most positive-EV evaluations, and is the cause missing data or a genuinely thin edge?",
        "Is the pinned home-win-rate HCA stable when re-estimated from official finals?",
        "Do injury revisions and unexpected weather produce measurable price responses at verified timestamps?",
        "Are rest, back-to-back, three-in-four, and travel coefficients calibrated out of sample?",
        "Does joint parlay pricing with measured rho beat the naive product on settled parlays?",
        "Do prices converge to fundamental probabilities as seconds-to-close approaches zero?",
        "Are 9-of-last-10 player results persistent after multiple-testing correction?",
        "Do actual Kalshi fees match the approximate 7% fee assumption on demo fills?",
        "Can an authenticated read-only demo check and a verified fill be obtained in GitHub Actions without exposing secrets?",
    ]
    for i, question in enumerate(questions, 1):
        lines.append(f"{i}. **{question}**\n")
    lines.append(f"\nCurrent paper sample: {p['settled_paper_trades']} settled trades; live threshold tuning remains prohibited until a sufficiently large, official out-of-sample sample exists.\n")
    return "".join(lines)


def render_limitations(result: dict[str, Any]) -> str:
    lines = [_header("LIMITATIONS & FLAGGED FOR MANUAL REVIEW", result)]
    lines.append("These items do not block offline research. They block any claim of verified live performance.\n\n")
    evidence_classes = sorted({r["market_conditions"]["evidence_class"] for r in result["records"]})
    if evidence_classes == ["kalshi_demo_archive"]:
        provenance = "Archived Kalshi DEMO quotes are paired with official finals; they are not verified fills. Missing stats and unknown injuries fail closed."
        provenance_next = "Supply verified pre-game stats/injury snapshots before any future paper comparison; never relabel demo quotes as fills."
    elif evidence_classes == ["synthetic_fixture"]:
        provenance = "All walk-forward observations are synthetic fixtures with seed-fixture URLs."
        provenance_next = "Replace only with official, hashed, timestamped inputs; never relabel fixtures as official."
    else:
        provenance = "Mixed or unclassified evidence classes: " + ", ".join(evidence_classes or ["none"])
        provenance_next = "Audit each evidence class independently before reuse."
    lines.append(md_table(["Area", "Limitation / irregularity", "Required review or next step"], [
        ["Execution", "This session placed no Kalshi demo order and has no verified demo fill; no authentication check was performed.", "Use a separately authorized read-only workflow if needed; this offline harness sends no orders."],
        ["Provenance", provenance, provenance_next],
        ["Authentication", "This offline replay performs no authentication or live collection.", "Do not print or commit private keys; keep any future authorized check separate."],
        ["Calibration", "Margin SDs, Pythagorean exponents, fatigue, injury replacement, and fee rate are assumptions.", "Re-estimate on official out-of-sample data before live use."],
        ["Coverage", "NBA/NFL/NCAA universes are declared, but this harness does not fetch official NFL/NCAA feeds. Crypto, elections, politics, tech/science, mentions, economics, commodities, finance, companies, perps, invest, and culture markets are not ingested here.", "Wire verified official feeds through the claimed data-ingestion scope; no probability or trade is claimed for uncovered categories."],
        ["Weather/news", "Fixture revisions and price moves have no verified news attribution.", "Join NWS actuals/forecast revisions and official news links before causal claims."],
        ["Parlays", "No verified player game logs were supplied, so 9-of-10 parlays are not priced.", "Add official player game logs and measured rho before publication."],
        ["Canonical code", "Other agents own canonical gates/client/pipeline files; this session did not modify them.", "See issue #89 and handoffs for import/registry issues requiring integration review."],
        ["Small samples", "Paper ROI and rankings are descriptive, not statistically reliable live evidence.", "Require held-out samples and pre-registration before promotion or pruning."],
    ]))
    lines.append("\n## Flagged for Review\n\n")
    lines.append("- Stored historical artifacts may contain mixed synthetic, paper, simulated, and demo labels; they must be audited independently before reuse.\n"
                 "- No claim is made that a historical order ID is a current verified fill.\n"
                 "- The repository-wide generated registry and canonical import issues are integration handoffs, not silently repaired here.\n")
    return "".join(lines)


def build_reports(result: dict[str, Any], ticks: list[dict[str, Any]] | None = None,
                  weather_revisions: list[dict[str, Any]] | None = None,
                  weather_actuals: list[dict[str, Any]] | None = None) -> dict[str, str]:
    ticks = ticks or []
    weather_revisions = weather_revisions or []
    weather_actuals = weather_actuals or []
    return {
        "TRADE_ANALYSIS_STRATEGY_RESEARCH": render_trade_report(result),
        "RANKINGS": render_rankings(result),
        "WEATHER_RESEARCH": render_weather_report(result, weather_revisions, ticks, weather_actuals),
        "PRICE_TIME_RESEARCH": render_price_time_report(result, ticks),
        "DAILY_SLATE": render_daily_slate(result),
        "SUGGESTIONS_AND_CHANGES": render_suggestions(result),
        "OPEN_QUESTIONS": render_questions(result),
        "LIMITATIONS": render_limitations(result),
    }


def _result_dict(result: dict[str, Any]) -> dict[str, Any]:
    ledger = result.get("ledger")
    return {
        "mode": result["mode"], "strategy": result["strategy"],
        "records": result["records"], "performance": result["performance"],
        "calibration": result["calibration"],
        "calibration_basis": result.get("calibration_basis"),
        "synthetic_calibration_diagnostic": result.get("synthetic_calibration_diagnostic"),
        "demo_archive_calibration_diagnostic": result.get("demo_archive_calibration_diagnostic"),
        "prediction_history": result["prediction_history"],
        "suggestions": result["suggestions"], "execution_policy": result["execution_policy"],
        "ledger_verify": result["ledger_verify"],
        "ledger_entries": ledger.entries if isinstance(ledger, Ledger) else [],
        "generated_at": result.get("generated_at"),
        "generated_at_basis": result.get("generated_at_basis"),
        "data_through": result.get("data_through"),
    }


def write_artifacts(result: dict[str, Any], out_dir: str | Path, *,
                    ticks: list[dict[str, Any]] | None = None,
                    weather_revisions: list[dict[str, Any]] | None = None,
                    weather_actuals: list[dict[str, Any]] | None = None) -> dict[str, str]:
    """Write content-addressed, Windows-safe artifacts and return their paths."""
    directory = Path(out_dir)
    directory.mkdir(parents=True, exist_ok=True)
    written: dict[str, str] = {}
    for logical, text in build_reports(result, ticks, weather_revisions, weather_actuals).items():
        digest = sha256_text(text)
        filename = f"{logical}__sh-{digest[:16]}.md"
        if not re.fullmatch(r"[A-Za-z0-9._-]+", filename) or len(filename) > 120:
            raise ValueError(f"unsafe generated filename: {filename}")
        path = directory / filename
        path.write_text(text, encoding="utf-8")
        written[logical] = str(path)
    payload = json.dumps(_result_dict(result), indent=2, sort_keys=True, default=str) + "\n"
    digest = sha256_text(payload)
    path = directory / f"walkforward_results__sh-{digest[:16]}.json"
    path.write_text(payload, encoding="utf-8")
    written["walkforward_results"] = str(path)
    return written

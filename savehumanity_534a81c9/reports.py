"""Report + dashboard generation.

Outputs (all content artifacts use unique Windows-safe names):
  * reports/<uid>__TRADE_ANALYSIS_STRATEGY_RESEARCH.md  — THE main report:
    every trade with entry/exit reasoning, rejections with reasons, market
    conditions, profitability/ROI, correlations, lessons, weather emphasis,
    signal strength, limitations.
  * reports/<uid>__DAILY_SLATE_PRICE_TIME_REPORT.md — player props + full-game
    markets with price in USD and time in epoch seconds (+ISO).
  * reports/<uid>__WEATHER_MARKET_STUDY.md
  * reports/<uid>__LIMITATIONS_AND_FLAGGED_FOR_REVIEW.md
  * docs/data/<uid>__dashboard.json — consumed by docs/index.html. The
    dashboard SPLITS 'projection' (safe to publish now) from 'bet' (gated)
    surfaces and never mixes them; the trade-analysis surface is primary.
  * SUPREME_MASTER_RESEARCH_LINKS.md (repo root) — generated last, links
    verified against files that exist on disk.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .unique_names import build_registry, unique_name

REPO = "bendiggity33-byte/SaveHumanity"


def _table(headers: list[str], rows: list[list[Any]]) -> str:
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        cells = [str(c).replace("\n", " ").replace("|", "\\|") for c in r]
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def _fmt(v, nd=3):
    if v is None:
        return "n/a"
    if isinstance(v, float):
        return f"{v:.{nd}f}"
    return str(v)


def _uid_path(directory: Path, logical_name: str, rel: str) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    return directory / unique_name(rel)


# ---------------------------------------------------------------------------
# Main trade analysis report
# ---------------------------------------------------------------------------
def render_trade_analysis(ctx: dict) -> str:
    a = ctx["analysis"]
    records = ctx["records"]
    lines: list[str] = []
    lines.append("# TRADE ANALYSIS & STRATEGY RESEARCH REPORT")
    lines.append("")
    lines.append(f"- Generated: {ctx['generated_at']}")
    lines.append(f"- Run mode: **{ctx['mode']}**  ({ctx['mode_note']})")
    lines.append(f"- Ledger entries: {ctx['ledger_verify']['entries']} · "
                 f"tip hash `{ctx['ledger_verify']['tip_hash'][:16]}…` · "
                 f"chain verification: **{'OK' if ctx['ledger_verify']['ok'] else 'FAILED — see problems'}**")
    lines.append(f"- Evaluations: {a['total_evaluations']} · trades (gate-passing): {a['trades_placed']} · "
                 f"rejections: {a['rejections']} · realized settled: {a['settled']} · "
                 f"audit-only settled excluded: {a.get('settled_audit_excluded', 0)} · "
                 f"synthetic fixtures: {a.get('synthetic_fixtures', 0)}")
    lines.append(f"- Performance basis: {a.get('performance_basis', 'verified settlement only')}")
    lines.append("")
    lines.append("> **How to read this report.** Every evaluated opportunity appears below — "
                 "accepted (gates passed ≥75%) and rejected — with the full gate table as reasoning. "
                 "Projections (model probabilities) and Bets (gated decisions) are reported in separate "
                 "sections and are never mixed. Unrealised rows are labelled; nothing here is presented "
                 "as settled unless a verified final exists.")
    lines.append("")
    lines.append("## 1. Strategy ranking (measured performance)")
    lines.append("")
    if a["strategy_ranking"]:
        lines.append(_table(
            ["Strategy", "Evals", "Settled", "Win rate", "Stake $", "PnL $", "ROI", "Mean EV"],
            [[s["strategy_id"], s["n"], s["settled"], _fmt(s["win_rate"], 2),
              _fmt(s["stake"], 2), _fmt(s["pnl"], 2), _fmt(s["roi"], 3), _fmt(s["mean_ev"], 4)]
             for s in a["strategy_ranking"]]))
    else:
        lines.append("_No evaluations yet._")
    lines.append("")
    lines.append("## 2. Event-type ranking (measured performance)")
    lines.append("")
    if a["event_type_ranking"]:
        lines.append(_table(
            ["Event family", "Evals", "Settled", "Win rate", "PnL $", "ROI"],
            [[s["event_family"], s["n"], s["settled"], _fmt(s["win_rate"], 2),
              _fmt(s["pnl"], 2), _fmt(s["roi"], 3)] for s in a["event_type_ranking"]]))
    else:
        lines.append("_No evaluations yet._")
    lines.append("")
    lines.append("## 3. Best trades (settled, ranked by ROI)")
    lines.append("")
    if a["ranked_trades_best_first"]:
        lines.append(_table(
            ["Event", "Strategy", "Side", "Price $", "Contracts", "Model P", "Outcome YES?", "PnL $", "ROI"],
            [[t["event_label"], t["strategy_id"], t["side"], _fmt(t["price_dollars"], 2),
              t["contracts"], _fmt(t["model_prob"]), str(t["outcome_yes"]),
              _fmt(t["pnl_dollars"], 2), _fmt(t["roi"], 3)]
             for t in a["ranked_trades_best_first"][:15]]))
    else:
        lines.append("_No settled trades yet — rankings activate after verified settlement._")
    lines.append("")
    lines.append("## 4. Signal strength, calibration & correlations")
    lines.append("")
    calib = a.get("calibration", {})
    lines.append(f"- Calibration: n={calib.get('n', 0)}, mean predicted={_fmt(calib.get('mean_predicted'))}, "
                 f"mean outcome={_fmt(calib.get('mean_outcome'))}, mean error={_fmt(calib.get('mean_error'))}, "
                 f"log-loss={_fmt(calib.get('log_loss'), 4)}")
    lines.append(f"- Pearson(gate pass-fraction, win) = {_fmt(a.get('gate_pass_vs_win_correlation'), 3)} — "
                 f"{a.get('gate_analysis_note', '')}")
    lines.append(f"- Pearson(predicted EV, realised PnL/contract) = {_fmt(a.get('ev_vs_realised_correlation'), 3)}")
    lines.append("- Signal strength per strategy is the ROI/win-rate table above **discounted by settled n**; "
                 "with small samples all rankings are provisional (see Limitations).")
    lines.append("")
    lines.append("## 5. Every evaluation — entry reasoning, exit reasoning, rejections")
    lines.append("")
    lines.append("Entry rule for every row: trade only if ≥75% of applicable gates pass and G10 "
                 "(demo-only / no-duplicate / daily-risk) passes unconditionally. Exit rule: binary "
                 "contracts are held to settlement; early exit only via a recorded counter-signal "
                 "(estimator disagreement flips beyond threshold before start, or injury news "
                 "invalidates the pre-registered signal) — exits are logged as new evaluations.")
    lines.append("")
    for i, r in enumerate(records, 1):
        lines.append(f"### 5.{i} {r.get('event_label', '?')} — **{r.get('decision')}**")
        lines.append("")
        lines.append(f"- Strategy: `{r.get('strategy_id')}` · Family: {r.get('event_family')} · "
                     f"Side: {r.get('side')} · Ticker: `{r.get('ticker')}`")
        lines.append(f"- Model P: {_fmt(r.get('model_prob'))} · Market P: {_fmt(r.get('market_prob'))} · "
                     f"Edge: {_fmt(r.get('edge'))} · EV/contract: ${_fmt(r.get('ev_per_contract'), 4)} · "
                     f"Price: ${_fmt(r.get('price_dollars'), 2)} · Units: {_fmt(r.get('units'))} · "
                     f"Contracts: {r.get('contracts')}")
        if r.get("estimator_disagreement") is not None:
            lines.append(f"- Estimator disagreement (headline confidence): {_fmt(r.get('estimator_disagreement'))} "
                         f"· tier: {r.get('confidence_tier')}")
        if r.get("gates"):
            lines.append(_table(["Gate", "Name", "Status", "Value", "Threshold", "Reasoning"],
                                [[g["gate_id"], g["name"], g["status"], str(g["value"])[:60],
                                  str(g["threshold"]), g["reasoning"]] for g in r["gates"]]))
        lines.append(f"- Pass fraction: {_fmt(r.get('gate_pass_fraction'), 2)} "
                     f"({r.get('passed_gates')}/{r.get('applicable_gates')} applicable)")
        pnl = r.get("pnl") or {}
        if pnl.get("settled") and r.get("settlement_eligible") is False:
            lines.append(f"- **Audit only — excluded from realized performance:** outcome_yes={r.get('outcome_yes')}, "
                         f"historical PnL ${pnl.get('pnl_dollars')}; {r.get('settlement_status', 'invalid settlement')}. "
                         f"Reason: {(r.get('settlement_audit') or {}).get('reason', 'order/fill evidence missing')}.")
        elif pnl.get("settled"):
            lines.append(f"- **Settled (realized):** outcome_yes={r.get('outcome_yes')}, PnL ${pnl.get('pnl_dollars')}, "
                         f"ROI {_fmt(pnl.get('roi'), 3)} (fees estimated ${pnl.get('fees_estimate')}).")
        elif r.get("settlement_status") == "BLOCKED":
            lines.append(f"- Settled: **blocked** — {r.get('settlement_block_reason', 'order/fill evidence missing')}.")
        else:
            lines.append("- Settled: **pending** (no verified final/resolution matched yet).")
        if r.get("order_status"):
            lines.append(f"- Order: {r['order_status']} (client_order_id `{r.get('client_order_id')}`)")
        lines.append("")
    lines.append("## 6. Weather markets — forecast vs actual vs price (deep dive)")
    lines.append("")
    lines.append(ctx.get("weather_markdown", "_Weather study not run in this cycle._"))
    lines.append("")
    lines.append("## 7. Price-vs-time & live-event tracking")
    lines.append("")
    lines.append(ctx.get("tracking_markdown", "_No tracking series in this cycle._"))
    lines.append("")
    lines.append("## 8. Lessons learned (accumulated, evidence-based)")
    lines.append("")
    for lesson in ctx.get("lessons", []):
        lines.append(f"- {lesson}")
    lines.append("")
    lines.append("## 9. Suggestions & implemented changes (self-improvement log)")
    lines.append("")
    for s in ctx.get("suggestions", []):
        lines.append(f"- **{s['id']} [{s['status']}] {s['title']}** — Evidence: {s['evidence']} "
                     f"Action: {s['proposed_action']}")
    lines.append("")
    lines.append("## 10. Open questions to answer (performance research agenda)")
    lines.append("")
    for q in ctx.get("questions", []):
        lines.append(f"- {q}")
    lines.append("")
    lines.append("## 11. Limitations & flagged-for-review")
    lines.append("")
    for lim in ctx.get("limitations", []):
        lines.append(f"- {lim}")
    lines.append("")
    lines.append("_Full limitation detail: LIMITATIONS_AND_FLAGGED_FOR_REVIEW report + dashboard 'Limitations' surface._")
    lines.append("")
    return "\n".join(lines)


def render_daily_slate(ctx: dict) -> str:
    lines = [f"# DAILY SLATE — PRICE (USD) & TIME (SECONDS) REPORT",
             "",
             f"- Generated: {ctx['generated_at']} · Mode: **{ctx['mode']}**",
             f"- Epoch seconds are shown alongside ISO-8601 UTC for every price observation.",
             ""]
    lines.append("## Full-game markets + model projections")
    lines.append("")
    rows = []
    for g in ctx.get("projections", []):
        mkt = g.get("market") or {}
        rows.append([g.get("event_label"), _fmt(g.get("p_home_a")), _fmt(g.get("p_home_b")),
                     _fmt(g.get("disagreement")), _fmt(mkt.get("p_home")), _fmt(mkt.get("price_dollars"), 2),
                     mkt.get("ts_s"), mkt.get("ts")])
    lines.append(_table(["Event", "P_A home", "P_B home", "|A−B|", "Market P home", "Price $", "ts_s (epoch)", "Time (UTC)"], rows))
    lines.append("")
    lines.append("## Player props (last-10 clear counts drive the 9/10 parlay builder)")
    lines.append("")
    rows = []
    for p in ctx.get("props", []):
        rows.append([p.get("player"), p.get("stat"), p.get("line"), p.get("clears_last_10"),
                     _fmt(p.get("sim_p_over")), _fmt(p.get("market_price"), 2), p.get("ts_s"), p.get("ts")])
    lines.append(_table(["Player", "Stat", "Line", "Clears (last 10)", "Sim P(over)", "Market $", "ts_s", "Time (UTC)"], rows))
    lines.append("")
    lines.append("## Daily parlays (9-of-10 legs; copula price printed next to naive product)")
    lines.append("")
    for par in ctx.get("parlays", []):
        lines.append(f"- Legs: {par.get('n_legs')} · P(all hit, copula rho) = {_fmt(par.get('p_copula_adjacent'))} · "
                     f"P naive product = {_fmt(par.get('p_naive_product_all_hit'))}")
        for leg in par.get("legs", []):
            lines.append(f"  - {leg['player']} {leg['stat']} > {leg['line']} "
                         f"(cleared {leg['clears_last_10']}/10, sim P={_fmt(leg.get('sim_p_over'))})")
    lines.append("")
    return "\n".join(lines)


def render_weather(ctx: dict) -> str:
    lines = ["# WEATHER MARKET STUDY — FORECASTS, ACTUALS & CONTRACT PRICES",
             "",
             f"- Generated: {ctx['generated_at']} · Mode: **{ctx['mode']}**",
             "",
             ctx.get("weather_markdown", "_No weather study data in this cycle._"),
             "",
             "## Method",
             "- Forecasts: NWS api.weather.gov point forecasts (Tier A, provenance per fetch).",
             "- Actuals: settlement-station observation per the contract's `rules_primary` (read before trading).",
             "- Prices: Kalshi demo price-time ticks from the tracker (epoch seconds).",
             "- Tests: revision-delta vs next-tick price move; forecast-error distribution vs market-implied; "
             "jump/reversion behaviour around unexpected actuals.",
             ""]
    return "\n".join(lines)


def render_limitations(ctx: dict) -> str:
    lines = ["# LIMITATIONS LOG & FLAGGED-FOR-REVIEW",
             "",
             f"- Generated: {ctx['generated_at']}",
             "",
             "Anything unverified is listed here, never silently dropped. Items do not block the "
             "dashboard/report publication; they block *trading claims* until resolved.",
             ""]
    lines.append("## Limitations of connected tools / environment")
    for item in ctx.get("limitations", []):
        lines.append(f"- {item}")
    lines.append("")
    lines.append("## Flagged for manual review")
    for item in ctx.get("flagged", []):
        lines.append(f"- {item}")
    lines.append("")
    return "\n".join(lines)


def write_reports(ctx: dict, root: Path) -> dict[str, Path]:
    reports_dir = Path(root) / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    files = {
        "trade_analysis": ("TRADE_ANALYSIS_STRATEGY_RESEARCH.md", render_trade_analysis(ctx)),
        "daily_slate": ("DAILY_SLATE_PRICE_TIME_REPORT.md", render_daily_slate(ctx)),
        "weather": ("WEATHER_MARKET_STUDY.md", render_weather(ctx)),
        "limitations": ("LIMITATIONS_AND_FLAGGED_FOR_REVIEW.md", render_limitations(ctx)),
    }
    out: dict[str, Path] = {}
    for key, (name, text) in files.items():
        path = reports_dir / unique_name(f"reports/{name}")
        path.write_text(text, encoding="utf-8")
        out[key] = path
    return out


# ---------------------------------------------------------------------------
# Dashboard JSON (docs/index.html renders: projection vs bet — never mixed)
# ---------------------------------------------------------------------------
def write_dashboard_json(ctx: dict, root: Path) -> Path:
    data_dir = Path(root) / "docs" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_at": ctx["generated_at"],
        "mode": ctx["mode"],
        "mode_note": ctx["mode_note"],
        "overview": {
            "evaluations": ctx["analysis"]["total_evaluations"],
            "trades_placed_gated": ctx["analysis"]["trades_placed"],
            "rejections": ctx["analysis"]["rejections"],
            "settled": ctx["analysis"]["settled"],
            "ledger_ok": ctx["ledger_verify"]["ok"],
            "ledger_tip": ctx["ledger_verify"]["tip_hash"],
        },
        "trade_analysis": {
            "strategy_ranking": ctx["analysis"]["strategy_ranking"],
            "event_type_ranking": ctx["analysis"]["event_type_ranking"],
            "best_trades": ctx["analysis"]["ranked_trades_best_first"],
            "calibration": ctx["analysis"].get("calibration", {}),
            "gate_win_correlation": ctx["analysis"].get("gate_pass_vs_win_correlation"),
            "records": ctx["records"],
        },
        "projection_surface": ctx.get("projections", []),
        "bet_surface_gated_only": [r for r in ctx["records"] if r.get("decision") == "TRADE"],
        "injuries": ctx.get("injuries", {}),
        "parlays": ctx.get("parlays", []),
        "props": ctx.get("props", []),
        "weather": {**ctx.get("weather", {}), "markdown": ctx.get("weather_markdown", "")},
        "tracking": ctx.get("tracking", {}),
        "portfolio": ctx.get("portfolio", {"status": "unavailable"}),
        "ledger": ctx["ledger_verify"],
        "suggestions": ctx.get("suggestions", []),
        "questions": ctx.get("questions", []),
        "limitations": ctx.get("limitations", []),
        "flagged": ctx.get("flagged", []),
        "strategies": ctx.get("strategies", []),
    }
    path = data_dir / unique_name("docs/data/dashboard.json")
    text = json.dumps(payload, indent=2, default=str) + "\n"
    path.write_text(text, encoding="utf-8")
    # Stable loader alias: docs/index.html must fetch a predictable URL on
    # GitHub Pages. The uniquely-named file above remains the artifact of
    # record (registered in FILE_REGISTRY); this copy is byte-identical.
    (data_dir / "dashboard_latest.json").write_text(text, encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# SUPREME MASTER RESEARCH LINKS
# ---------------------------------------------------------------------------
def write_master_links(root: Path, branch: str = "main") -> Path:
    root = Path(root)
    registry = build_registry(root)
    by_path = {f["path"]: f for f in registry["files"]}

    def link(rel: str, label: str | None = None) -> str:
        label = label or rel
        if rel not in by_path:
            return f"- [ ] {label} — **MISSING** (flagged)"
        return (f"- [x] [{label}](https://github.com/{REPO}/blob/{branch}/{rel}) "
                f"· uid `{by_path[rel]['uid']}` · unique name `{by_path[rel]['unique_name']}`")

    def section(title: str, rels: list[str]) -> list[str]:
        out = [f"## {title}", ""]
        for r in rels:
            out += [link(r)]
        out.append("")
        return out

    files = by_path.keys()
    def pick(*preds):
        return sorted(p for p in files if any(pr(p) for pr in preds))

    lines = ["# SUPREME MASTER RESEARCH LINKS",
             "",
             f"Central index for **SaveHumanity** — every repository file, report, dataset, workflow "
             f"and dashboard resource, with unique identifiers. Generated {datetime.now(timezone.utc).isoformat()} "
             f"by `savehumanity/reports.py:write_master_links`. Links are verified against files present "
             f"on disk at generation time; missing targets are flagged, never faked.",
             "",
             "> Naming: content artifacts carry `<sha256-16>__<name>` Windows-safe unique names; "
             "code/entry-points keep tool-required stable names (see `savehumanity/unique_names.py`). "
             "Demo-only trading: no real-money orders are ever placed by this system.",
             ""]
    lines += section("Master documents & guides", [
        "README.md", "SUPREME_MASTER_RESEARCH_LINKS.md",
        "docs/USER_GUIDE_HYPOTHESIS_AND_SCIENTIFIC_METHOD.md",
        "docs/HOW_TO_USE_THIS_SYSTEM.md",
        "docs/UNIT_BETTING_AND_GATES.md",
        "docs/LIMITATIONS_AND_REVIEW_LOG.md",
    ])
    lines += section("Main reports (regenerated each pipeline run)", pick(
        lambda p: p.startswith("reports/") and p.endswith(".md")))
    lines += section("Dashboard (GitHub Pages)", pick(
        lambda p: p.startswith("docs/index.html") or p.startswith("docs/data/") or p == "docs/.nojekyll"))
    lines += section("Source code", pick(lambda p: p.startswith("savehumanity/") and p.endswith(".py")))
    lines += section("Tests", pick(lambda p: p.startswith("tests/")))
    lines += section("Strategy pre-registrations (frozen)", pick(
        lambda p: p.startswith("strategies_prereg/")))
    lines += section("Data (registry, arena table, feeds, sample fixtures)", pick(
        lambda p: p.startswith("data/")))
    lines += section("GitHub Actions workflows", pick(lambda p: p.startswith(".github/workflows/")))
    lines += section("Scripts & configuration", pick(
        lambda p: p.startswith("scripts/") or p in ("requirements.txt", ".gitignore")))
    lines.append("## Project coordination (GitHub Issues / Projects)")
    lines.append("")
    lines.append(f"- Repository: https://github.com/{REPO}")
    lines.append(f"- Issues: https://github.com/{REPO}/issues — task board mirror; claim tasks by "
                 "commenting session ID + file scope (see docs/LIMITATIONS_AND_REVIEW_LOG.md §coordination).")
    lines.append(f"- Projects: https://github.com/{REPO}/projects — central board (status: unclaimed / "
                 "in progress / done / needs review). If the board is not provisioned yet, "
                 "the coordination table in the limitations doc is the fallback of record.")
    lines.append("")
    lines.append("## External verified sources")
    lines.append("")
    lines.append("- Kalshi API docs: https://docs.kalshi.com · Demo REST: https://external-api.demo.kalshi.co/trade-api/v2")
    lines.append("- Kalshi demo WebSocket: wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2")
    lines.append("- NBA official injury reports: https://official.nba.com (PDFs; URL rotates — set NBA_INJURY_PDF_URL)")
    lines.append("- NWS: https://api.weather.gov · ESPN public API: https://site.api.espn.com (Tier B)")
    lines.append("")
    out = root / "SUPREME_MASTER_RESEARCH_LINKS.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    return out

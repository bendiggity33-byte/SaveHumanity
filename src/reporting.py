"""Report generation: TRADE ANALYSIS & STRATEGY RESEARCH + supporting tables.

Produces markdown reports with:

* a ranked table of the best-performing trades (by ROI / EV),
* a ranked table of performance by event/market type,
* per-trade reasoning (entry/exit, why taken or rejected, concerns),
* correlation and ROI analysis,
* a weather-market investigation section,
* a list of questions whose answers would significantly improve performance,
* a suggestions section for review,
* a limitations-of-connected-tools section for manual review.
"""

from __future__ import annotations

import json
import math
from dataclasses import asdict
from pathlib import Path
from typing import Any

from src.ledger import Ledger

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
REPORTS.mkdir(parents=True, exist_ok=True)


def _fmt(v, nd=4) -> str:
    if v is None:
        return "-"
    if isinstance(v, float):
        return f"{v:.{nd}f}"
    return str(v)


def ranked_trades(trades: list[dict]) -> list[dict]:
    """Rank trades by ROI (settled first) then by EV (unsettled)."""
    settled = [t for t in trades if t.get("state") == "settled" and t.get("roi") is not None]
    rest = [t for t in trades if t.get("state") != "settled"]
    settled.sort(key=lambda t: t.get("roi", -9), reverse=True)
    rest.sort(key=lambda t: abs(t.get("metadata") and _ev(t) or 0), reverse=True)
    return settled + rest


def _ev(t: dict) -> float:
    try:
        md = json.loads(t.get("metadata") or "{}")
        return float(md.get("ev", 0.0))
    except (json.JSONDecodeError, ValueError, TypeError):
        return 0.0


def rank_by_event_type(trades: list[dict]) -> list[dict]:
    """Aggregate performance by event/market type."""
    agg: dict[str, dict] = {}
    for t in trades:
        cat = t.get("event_title") or t.get("event_ticker") or "Unknown"
        a = agg.setdefault(cat, {"event_type": cat, "n": 0, "units": 0.0,
                                  "roi_sum": 0.0, "ev_sum": 0.0, "wins": 0,
                                  "settled": 0})
        a["n"] += 1
        a["units"] += float(t.get("units") or 0)
        a["ev_sum"] += _ev(t)
        if t.get("state") == "settled":
            a["settled"] += 1
            roi = t.get("roi")
            if roi is not None:
                a["roi_sum"] += float(roi)
                if float(roi) > 0:
                    a["wins"] += 1
    rows = []
    for a in agg.values():
        a["avg_roi"] = a["roi_sum"] / a["settled"] if a["settled"] else None
        a["avg_ev"] = a["ev_sum"] / a["n"]
        a["win_rate"] = a["wins"] / a["settled"] if a["settled"] else None
        rows.append(a)
    rows.sort(key=lambda r: (r["avg_roi"] or -9, r["avg_ev"]), reverse=True)
    return rows


def correlation_analysis(trades: list[dict]) -> list[dict]:
    """Compute correlation between signal strength and realised outcome."""
    pairs: list[tuple[float, float]] = []
    for t in trades:
        if t.get("state") != "settled" or t.get("roi") is None:
            continue
        try:
            md = json.loads(t.get("metadata") or "{}")
            ev = float(md.get("ev", 0.0))
        except (json.JSONDecodeError, ValueError, TypeError):
            continue
        roi = float(t.get("roi") or 0.0)
        pairs.append((ev, roi))
    if len(pairs) < 2:
        return []
    n = len(pairs)
    mx = sum(p[0] for p in pairs) / n
    my = sum(p[1] for p in pairs) / n
    cov = sum((p[0] - mx) * (p[1] - my) for p in pairs)
    vx = sum((p[0] - mx) ** 2 for p in pairs)
    vy = sum((p[1] - my) ** 2 for p in pairs)
    if vx <= 0 or vy <= 0:
        return []
    rho = cov / math.sqrt(vx * vy)
    return [{
        "n": n,
        "rho_ev_vs_roi": round(rho, 4),
        "mean_ev": round(mx, 4),
        "mean_roi": round(my, 4),
        "interpretation": (
            "Positive rho: higher-EV picks realised better ROI - the model is "
            "calibrated. Negative rho: the edge is not converting; revisit gates."
        ),
    }]


def questions_to_improve(trades: list[dict]) -> list[str]:
    """Questions whose answers would significantly improve performance."""
    q = [
        "Does the disagreement between the two estimators predict direction, or only calibration?",
        "Are hard gates (edge/EV/agreement) too tight, rejecting profitable edges?",
        "Is the measured rho for parlays stable out-of-sample, or does it drift by sport?",
        "Does rest/back-to-back/3-in-4 scheduling add measurable edge beyond base rates?",
        "Are player-prop projections better served by per-possession rates than per-game averages?",
        "Does the market-anchored prior (closing line) add edge, or does it lag the model?",
        "Is the 1-unit fractional-Kelly sizing leaving value on the table for high-confidence edges?",
        "Do weather-related markets move with forecast revisions more than with actual conditions?",
        "Is the luck z-score correctly identifying teams whose results are noise-driven?",
        "Are injury-report revisions a leading indicator for in-game prop lines?",
    ]
    # surface data-driven refinements
    settled = [t for t in trades if t.get("state") == "settled"]
    if settled:
        q.append(
            f"Of {len(settled)} settled trades, what is the break-even edge, and "
            "do we exceed it on a per-sport basis?"
        )
    return q


def suggestions_section() -> list[str]:
    return [
        "Replace the blended headline with the raw estimator disagreement as the "
        "primary confidence signal, blend underneath (already implemented).",
        "Price parlays with the measured rho and print the naive product beside it "
        "(already implemented in simulator.parlay_price).",
        "Pin home-court advantage to the measured home-win rate rather than fitting "
        "it freely (already implemented via LEAGUE home_win_rate).",
        "Refuse to publish a strategy that leans on a team outside the luck noise band "
        "(z-score gate already implemented).",
        "Add travel distance from a sourced arena-coordinate table to the rest/schedule "
        "factors (needs a coordinate source; see limitations).",
        "Settle the sealed ledger from official finals as each game day ends and keep "
        "the settlement stamp visible (settlement workflow in ledger.settle).",
    ]


def limitations_section() -> list[dict]:
    return [
        {
            "tool": "Kalshi REST/WS (demo)",
            "limitation": (
                "Sandbox bash has no direct egress to external-api.demo.kalshi.co; "
                "reads are served from the verified cache and writes require the "
                "KALSHI_KEY_ID/KALSHI_PRIVATE_KEY secrets in GitHub Actions."
            ),
            "mitigation": "CacheTransport for reads; HttpTransport in CI with secrets.",
            "status": "workaround in place",
        },
        {
            "tool": "Sports-reference (NCAA)",
            "limitation": (
                "Generic NCAA stats index pages returned fetch errors; only "
                "team-specific schedule pages were retrievable. Sample size for "
                "NCAA snapshots is therefore limited to the fetched schedules."
            ),
            "mitigation": "Expand per-team schedule collection; add official NCAA "
                          "stats endpoints when reachable.",
            "status": "partial - logged for review",
        },
        {
            "tool": "Arena fetch_page",
            "limitation": "Large Kalshi event dumps exceed single-response size; "
                          "snapshots are captured at limited depth.",
            "mitigation": "Paginate with cursors in CI; cache each page.",
            "status": "workaround in place",
        },
        {
            "tool": "Injury reports",
            "limitation": "No official injury PDF source is connected; injury counts "
                          "default to zero in snapshots.",
            "mitigation": "Connect an official injury feed; store PDFs with "
                          "timestamps and diff consecutive reports.",
            "status": "not connected - logged for review",
        },
    ]


def weather_investigation() -> dict:
    """Framework for investigating weather-market price dynamics."""
    return {
        "objective": (
            "Determine how forecasts, actual conditions, forecast revisions and "
            "unexpected events influence Kalshi weather contract prices."
        ),
        "method": [
            "Record price_yes and timestamp for each weather market on every poll.",
            "Log forecast revisions (source + timestamp) as external events.",
            "Detect price jumps >= $0.10 and attach the nearest news link.",
            "Regress price changes on forecast revisions vs. realised conditions.",
            "Compute lead/lag: does price move before or after the revision?",
        ],
        "metrics": ["price-vs-time series", "jump frequency", "revision lead time",
                    "forecast-error correlation", "jump-news attribution rate"],
        "current_status": "Price-point recording implemented; forecast-revision feed pending.",
    }


def generate_report(ledger: Ledger, decisions: list[dict], path: Path | None = None) -> Path:
    trades = ledger.queries()["trades"]
    ranked = ranked_trades(trades)
    by_type = rank_by_event_type(trades)
    corr = correlation_analysis(trades)
    integrity = ledger.integrity_report()

    lines: list[str] = []
    lines.append("# TRADE ANALYSIS & STRATEGY RESEARCH REPORT")
    lines.append("")
    lines.append("_Auto-generated by the SaveHumanity research pipeline. Every trade, "
                 "rejection, price and reasoning is recorded in the tamper-evident ledger._")
    lines.append("")
    lines.append("## 1. Ledger Integrity")
    lines.append("")
    lines.append(f"- Records: **{integrity.get('records', 0)}**")
    lines.append(f"- Chain valid: **{integrity.get('valid')}**")
    if integrity.get("broken_at"):
        lines.append(f"- ⚠ Broken at seq: {integrity['broken_at']}")
    lines.append("")

    lines.append("## 2. Ranked Best-Performing Trades")
    lines.append("")
    lines.append("| Rank | Market | Side | Entry | Exit | Units | ROI | EV | Gates | State |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for i, t in enumerate(ranked[:30], 1):
        lines.append(
            f"| {i} | {t.get('market_ticker','-')} | {t.get('side','-')} | "
            f"{_fmt(t.get('entry_price'),2)} | {_fmt(t.get('exit_price'),2)} | "
            f"{_fmt(t.get('units'),2)} | {_fmt(t.get('roi'),3)} | {_fmt(_ev(t))} | "
            f"{t.get('gates_passed','-')}/{t.get('gates_total','-')} | {t.get('state','-')} |"
        )
    lines.append("")

    lines.append("## 3. Performance by Event Type")
    lines.append("")
    lines.append("| Rank | Event Type | Trades | Avg EV | Settled | Avg ROI | Win Rate |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- |")
    for i, r in enumerate(by_type, 1):
        lines.append(
            f"| {i} | {r['event_type']} | {r['n']} | {_fmt(r['avg_ev'])} | "
            f"{r['settled']} | {_fmt(r['avg_roi'],3)} | {_fmt(r['win_rate'],2)} |"
        )
    lines.append("")

    lines.append("## 4. Correlation & ROI Analysis")
    lines.append("")
    if corr:
        c = corr[0]
        lines.append(f"- Sample (settled trades): **{c['n']}**")
        lines.append(f"- ρ (EV vs realised ROI): **{c['rho_ev_vs_roi']}**")
        lines.append(f"- Mean EV: **{c['mean_ev']}**, Mean ROI: **{c['mean_roi']}**")
        lines.append(f"- Interpretation: {c['interpretation']}")
    else:
        lines.append("- No settled trades yet; correlation cannot be computed.")
    lines.append("")

    lines.append("## 5. Per-Trade Reasoning")
    lines.append("")
    for t in ranked[:20]:
        lines.append(f"### {t.get('market_ticker')} — {t.get('side')} ({t.get('state')})")
        lines.append("")
        lines.append(f"- **Reasoning:** {t.get('reasoning','-')}")
        lines.append(f"- **Strategy:** {t.get('strategy','-')} | "
                     f"**Gates:** {t.get('gates_passed','-')}/{t.get('gates_total','-')} | "
                     f"**EV:** {_fmt(_ev(t))}")
        lines.append(f"- **Settle rule:** {t.get('settle_rule','-')}")
        lines.append("")

    lines.append("## 6. Weather-Market Investigation")
    lines.append("")
    w = weather_investigation()
    lines.append(f"**Objective:** {w['objective']}")
    lines.append("")
    lines.append("**Method:**")
    for m in w["method"]:
        lines.append(f"- {m}")
    lines.append("")
    lines.append(f"**Status:** {w['current_status']}")
    lines.append("")

    lines.append("## 7. Questions to Answer to Improve Performance")
    lines.append("")
    for i, q in enumerate(questions_to_improve(trades), 1):
        lines.append(f"{i}. {q}")
    lines.append("")

    lines.append("## 8. Suggestions (for review)")
    lines.append("")
    for s in suggestions_section():
        lines.append(f"- {s}")
    lines.append("")

    lines.append("## 9. Limitations of Connected Tools (for manual review)")
    lines.append("")
    for lim in limitations_section():
        lines.append(f"### {lim['tool']}")
        lines.append(f"- **Limitation:** {lim['limitation']}")
        lines.append(f"- **Mitigation:** {lim['mitigation']}")
        lines.append(f"- **Status:** {lim['status']}")
        lines.append("")

    path = path or (REPORTS / "TRADE_ANALYSIS_AND_STRATEGY_RESEARCH.md")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


if __name__ == "__main__":
    led = Ledger()
    p = generate_report(led, [])
    print("report written to", p)

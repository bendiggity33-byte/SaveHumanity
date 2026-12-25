"""Report + dashboard + master-links generation.

The TRADE ANALYSIS & STRATEGY RESEARCH report is the main deliverable:
every trade with entry/exit reasoning, accept/reject reasons, rankings by
event type, calibration, correlations, weather investigation, lessons and
the standing performance questions. Dashboard splits PROJECTION (safe to
publish now) from BET (gated) surfaces — never mixed.
"""
from __future__ import annotations

import html
import json
import time
from pathlib import Path

from .analytics import calibration, group_stats, lessons, rank_trades, standing_questions
from .config import REPO_ROOT
from .naming import unique_name
from .tracking import sharp_move_cards


def _table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(x).replace("|", "\\|") for x in r) + " |")
    return "\n".join(out)


def _evaluations():
    p = REPO_ROOT / "data" / "evaluations.jsonl"
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]


def build_report(store, settings=None, out_path: Path | None = None) -> Path:
    trades = store.all_trades()
    placed = [t for t in trades if t["status"] == "placed"]
    paper = [t for t in trades if t["status"] == "paper"]
    by_event = group_stats(trades, "event_type")
    by_sport = group_stats(trades, "sport")
    by_strategy = group_stats(trades, "strategy")
    calib = calibration(trades)
    ranks = rank_trades(trades)
    evals = [e for e in _evaluations() if e.get("kind") == "matchup_evaluation"]
    rejected = [e for e in evals if not e.get("gates", {}).get("allowed")]
    ledger_v = store.ledger_verify()
    moves = sharp_move_cards(store)
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    L = []
    L.append("# TRADE ANALYSIS & STRATEGY RESEARCH REPORT")
    L.append("")
    L.append(f"_Generated {now} UTC by `python -m savehumanity.cli report`. "
             f"Demo/paper accounting only — real-money trading is hard-disabled in code._")
    L.append("")
    L.append("## 0. Executive summary (read first)")
    L.append("")
    L.append(f"- Trades recorded: **{len(trades)}** ({len(placed)} placed on Kalshi demo, {len(paper)} paper-simulated). "
             "Paper trades exist ONLY where demo execution was unavailable in the run environment; they are never relabeled as placed.")
    L.append(f"- Settled: {sum(1 for t in trades if t.get('outcome'))}. Ledger verification: **{'OK' if ledger_v['ok'] else 'FAILED'}** "
             f"({ledger_v.get('rows', 0)} entries, head `{ledger_v.get('head', '')[:16]}…`).")
    L.append(f"- Gate policy: trade allowed iff **≥75% of 10 validation gates pass** (8/10 integer gates). "
             f"Candidates evaluated: {len(evals)}; rejected by gates: {len(rejected)} (each rejection logged with reasoning in `data/evaluations.jsonl`).")
    L.append("- Headline confidence signal is **estimator disagreement** (|A−B|); the blended probability is printed underneath it everywhere.")
    L.append("")
    L.append("## 1. Rankings — performance by event type")
    L.append("")
    L.append(_table(["Event type", "Settled n", "Stake ¢", "P&L ¢", "ROI", "Win rate"],
                    [[k, v["n"], f"{v['stake_cents']:.0f}", f"{v['pnl_cents']:+.0f}", f"{v['roi']:+.1%}", f"{v['win_rate']:.0%}"]
                     for k, v in by_event.items()] or [["_(no settled trades yet)_", "", "", "", "", ""]]))
    L.append("")
    L.append("## 2. Rankings — performance by sport / strategy")
    L.append("")
    L.append(_table(["Sport", "n", "P&L ¢", "ROI", "Win rate"],
                    [[k, v["n"], f"{v['pnl_cents']:+.0f}", f"{v['roi']:+.1%}", f"{v['win_rate']:.0%}"] for k, v in by_sport.items()]))
    L.append("")
    L.append(_table(["Strategy", "n", "P&L ¢", "ROI", "Win rate"],
                    [[k, v["n"], f"{v['pnl_cents']:+.0f}", f"{v['roi']:+.1%}", f"{v['win_rate']:.0%}"] for k, v in by_strategy.items()]))
    L.append("")
    L.append("## 3. Best and worst trades (simple ranking tables)")
    L.append("")
    L.append("### Best ROI")
    L.append("")
    L.append(_table(["#", "Ticker", "Strategy", "Price ¢", "ROI", "P&L ¢", "Outcome"],
                    [[i + 1, t["ticker"], t["strategy"], f"{t['price_cents']:.0f}", f"{(t.get('roi') or 0):+.1%}",
                      f"{t.get('pnl_cents') or 0:+.0f}", t["outcome"]] for i, t in enumerate(ranks["best_roi"])] or [["—", "no settled trades", "", "", "", "", ""]]))
    L.append("")
    L.append("### Worst ROI")
    L.append("")
    L.append(_table(["#", "Ticker", "Strategy", "Price ¢", "ROI", "P&L ¢", "Outcome"],
                    [[i + 1, t["ticker"], t["strategy"], f"{t['price_cents']:.0f}", f"{(t.get('roi') or 0):+.1%}",
                      f"{t.get('pnl_cents') or 0:+.0f}", t["outcome"]] for i, t in enumerate(ranks["worst_roi"])] or [["—", "no settled trades", "", "", "", "", ""]]))
    L.append("")
    L.append("## 4. Every trade — detailed reasoning (entry, exit, market conditions)")
    L.append("")
    if not trades:
        L.append("_No trades recorded yet. Run `python -m savehumanity.cli run-demo` (paper) or, with "
                 "`KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY` set in GitHub Actions secrets, `… evaluate --execute` (demo)._")
    for t in trades:
        L.append(f"### Trade #{t['id']} — {t['ticker']} ({t['status']})")
        L.append("")
        L.append(f"- Placed: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t['ts']))} UTC "
                 f"(ts_ms={t['ts_ms']}) · Strategy: `{t['strategy']}` · Event type: `{t['event_type']}` · Sport: {t.get('sport')}")
        L.append(f"- Side/action: {t['side']}/{t['action']} @ **{t['price_cents']:.0f}¢** × {t['count']} contracts "
                 f"= {t['units']} units (1u = 1% bankroll)")
        L.append(f"- Model prob: {t.get('model_prob')} · Market prob: {t.get('market_prob')} · Edge: {t.get('edge')} · "
                 f"Estimator A: {t.get('estimator_a')} · B: {t.get('estimator_b')} · **Disagreement: {t.get('disagreement')}**")
        try:
            g = json.loads(t["gates_json"]) if isinstance(t["gates_json"], str) else t["gates_json"]
            L.append(f"- Gates: {g.get('passed')}/{g.get('total')} passed — " +
                     ", ".join(f"{x['gate']}:{'PASS' if x['pass'] else 'FAIL'} ({x['reasoning']})" for x in g.get("gates", [])))
        except Exception:
            pass
        L.append(f"- **Entry reasoning:** {t['reasoning']}")
        L.append(f"- **Exit/settlement reasoning:** {t.get('exit_reasoning') or '— not settled yet —'}")
        if t.get("outcome"):
            L.append(f"- **Outcome:** {t['outcome']} · P&L {t['pnl_cents']:+.0f}¢ · ROI {(t.get('roi') or 0):+.1%}")
        L.append("")
    L.append("## 5. Rejected candidates — why we did NOT take the position")
    L.append("")
    if not rejected:
        L.append("_None rejected in this run window (see `data/evaluations.jsonl` for the full log)._")
    for e in rejected[-25:]:
        gates = e.get("gates", {})
        fails = [g for g in gates.get("gates", []) if not g.get("pass")]
        L.append(f"- **{e.get('ticker')}** {e.get('away')} @ {e.get('home')} — side `{e.get('side_team')}`: "
                 f"{gates.get('passed')}/{gates.get('total')} gates. Failed: " +
                 "; ".join(f"{g['gate']} — {g['reasoning']}" for g in fails) +
                 f" | Edge {e.get('edge')} EV {e.get('ev_cents')}¢ disagreement {e.get('disagreement')}")
    L.append("")
    L.append("## 6. Calibration (model prob vs realized rate)")
    L.append("")
    L.append(_table(["Prob bucket", "n", "Mean predicted", "Actual win rate"],
                    [[b["bucket"], b["n"], b["mean_prob"], b["actual_rate"]] for b in calib] or [["—", "no settled trades", "", ""]]))
    L.append("")
    L.append("## 7. Correlations & lessons learned")
    L.append("")
    for x in lessons(trades):
        L.append(f"- {x}")
    L.append("- Correlation-adjusted parlay pricing (measured rho vs naive product) is implemented in `savehumanity/parlays.py`; "
             "parlay candidates and both prices are printed by `cli parlays`. Legs that fail the 9-of-10 clear-rate rule never enter.")
    L.append("- Weather markets: forecast revisions and observed actuals are joined to price ticks by "
             "`savehumanity/weather.py` (`weather_price_impact`); see §8.")
    L.append("")
    L.append("## 8. Weather markets investigation")
    L.append("")
    L.append("Method: for each tracked city/market we store NWS forecast snapshots (issue time, forecast high by period), "
             "compute revision Δ/°F per hour (`forecast_revisions`), join the revision timestamps to Kalshi yes-price ticks, "
             "and after the fact compare against NWS observed highs. The strategy `STRAT-WX-KXHIGH-001` only enters on "
             "stable forecasts (revision < 1.5°F/h) with EV ≥ 3¢. Results accumulate in `data/weather_snapshots.jsonl` "
             "when the live-tracking workflow runs; in this sandbox the NWS/Kalshi hosts are unreachable (logged in "
             "`LIMITATIONS_AND_FLAGGED_REVIEW.md`), so no weather trades are claimed here.")
    L.append("")
    L.append("## 9. Sharp price moves (≥ $0.10) — news investigation links")
    L.append("")
    if moves:
        for m in moves[:25]:
            L.append(f"- `{m['ticker']}` {m['from_price']} → {m['to_price']} (Δ {m['move']:+.2f}) between "
                     f"{time.strftime('%H:%M:%SZ', time.gmtime(m['from_ts']))} and {time.strftime('%H:%M:%SZ', time.gmtime(m['to_ts']))} UTC. "
                     f"[News search]({m['news_search']}) — verify catalyst in primary sources.")
    else:
        L.append("_No sharp moves recorded yet (needs live tick collection; see `cli track --seconds N`)._")
    L.append("")
    L.append("## 10. Questions that would most increase performance (standing list)")
    L.append("")
    for i, q in enumerate(standing_questions(trades, by_event, by_sport, calib), 1):
        L.append(f"{i}. {q}")
    L.append("")
    L.append("## 11. Limitations, verification & audit")
    L.append("")
    L.append("- See `LIMITATIONS_AND_FLAGGED_REVIEW.md` for connector limits and the flagged-for-review list.")
    L.append(f"- Ledger entries: {ledger_v.get('rows', 0)}; chain {'VERIFIED' if ledger_v['ok'] else 'BROKEN at seq ' + str(ledger_v.get('at_seq'))}.")
    L.append("- Settlement uses verified finals only; unsettled trades stay open with their reasoning intact.")
    L.append("")
    out_path = out_path or (REPO_ROOT / "reports" / unique_name("TRADE_ANALYSIS_AND_STRATEGY_RESEARCH.md",
                                                                "reports/TRADE_ANALYSIS_AND_STRATEGY_RESEARCH.md"))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(L) + "\n")
    return out_path


# --------------------------------------------------------------------------
# Dashboard (static; GitHub Pages). PROJECTION and BET surfaces separated.
# --------------------------------------------------------------------------
_CSS = """
body{font-family:system-ui,Segoe UI,Roboto,sans-serif;margin:0;background:#0f1419;color:#e6edf3}
header{background:#161b22;padding:18px 24px;border-bottom:1px solid #30363d}
h1{margin:0;font-size:22px} h2{margin-top:28px;border-bottom:1px solid #30363d;padding-bottom:6px}
main{max-width:1100px;margin:auto;padding:20px 24px 60px}
table{border-collapse:collapse;width:100%;margin:12px 0} th,td{border:1px solid #30363d;padding:6px 8px;text-align:left;font-size:14px}
th{background:#1c2330} .card{background:#161b22;border:1px solid #30363d;border-radius:8px;padding:14px 18px;margin:14px 0}
.badge{display:inline-block;padding:2px 8px;border-radius:10px;background:#238636;color:#fff;font-size:12px}
.badge.paper{background:#9e6a03} .badge.fail{background:#da3633} .warn{background:#3d2e00;border:1px solid #9e6a03;border-radius:8px;padding:10px 14px}
code{background:#1c2330;padding:1px 5px;border-radius:4px} a{color:#58a6ff}
small{color:#8b949e}
""".strip()


def build_dashboard(store, docs_dir: Path | None = None) -> Path:
    docs_dir = docs_dir or (REPO_ROOT / "docs")
    docs_dir.mkdir(parents=True, exist_ok=True)
    trades = store.all_trades()
    evals = [e for e in _evaluations() if e.get("kind") == "matchup_evaluation"]
    ledger_v = store.ledger_verify()
    injuries = store.injury_reports()
    by_event = group_stats(trades, "event_type")
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    inj_banner = ""
    if injuries:
        last = injuries[-1]
        inj_banner = (f'<div class="warn">Injury report (latest): <b>{html.escape(last["team"])}</b> — '
                      f'revision time {html.escape(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(last["report_ts"])))} UTC · '
                      f'retrieved {html.escape(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(last["fetched_at"])))} UTC · '
                      f'sha256 <code>{html.escape((last.get("sha256") or "")[:16])}…</code></div>')
    else:
        inj_banner = '<div class="warn">No injury reports stored yet — run <code>cli refresh-feeds</code>. '
        inj_banner += "Injury revision/retrieval times will appear here.</div>"

    def rows_evals(es):
        out = []
        for e in es:
            out.append(f"<tr><td>{html.escape(str(e.get('game_date','')))}</td>"
                       f"<td>{html.escape(str(e.get('away')))} @ {html.escape(str(e.get('home')))}</td>"
                       f"<td>{html.escape(str(e.get('side_team')))}</td>"
                       f"<td>{e.get('estimator_a'):.3f} / {e.get('estimator_b'):.3f} → <b>{e.get('disagreement'):.3f}</b></td>"
                       f"<td>{e.get('final_prob'):.3f}</td><td>{e.get('price_cents'):.0f}¢</td>"
                       f"<td>{html.escape(str(e.get('confidence_tier','')))}</td>"
                       f"<td>{e.get('gates',{}).get('passed')}/{e.get('gates',{}).get('total')}</td></tr>")
        return "".join(out) or "<tr><td colspan=8><i>None yet</i></td></tr>"

    def rows_trades(ts):
        out = []
        for t in ts:
            badge = '<span class="badge">PLACED · DEMO</span>' if t["status"] == "placed" else \
                    ('<span class="badge paper">PAPER</span>' if t["status"] == "paper" else f'<span class="badge fail">{html.escape(t["status"])}</span>')
            out.append(f"<tr><td>#{t['id']}</td><td>{html.escape(t['ticker'])}</td><td>{badge}</td>"
                       f"<td>{t['price_cents']:.0f}¢ × {t['count']}</td><td>{t['units']}u</td>"
                       f"<td>{html.escape(t.get('outcome') or 'open')}</td><td>{html.escape(t['reasoning'][:220])}…</td></tr>")
        return "".join(out) or "<tr><td colspan=7><i>None yet</i></td></tr>"

    rank_rows = "".join(
        f"<tr><td>{html.escape(k)}</td><td>{v['n']}</td><td>{v['pnl_cents']:+.0f}¢</td><td>{v['roi']:+.1%}</td><td>{v['win_rate']:.0%}</td></tr>"
        for k, v in by_event.items()) or "<tr><td colspan=5><i>No settled trades yet</i></td></tr>"

    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SaveHumanity — Research &amp; Trading System</title><style>{_CSS}</style></head><body>
<header><h1>SaveHumanity — Self-Improving Research &amp; Trading System</h1>
<small>Generated {now} UTC · DEMO/PAPER ONLY · Ledger chain: {'<b>VERIFIED</b>' if ledger_v['ok'] else '<b>BROKEN</b>'} ({ledger_v.get('rows',0)} entries) ·
Threshold: trades only at ≥75% gates (8/10) · Headline = estimator disagreement</small></header>
<main>
{inj_banner}
<h2>🎯 Projection surface — safe to publish now (no bets implied)</h2>
<div class="card"><p>Two independent estimators per game. <b>Disagreement |A−B| is the headline</b>; the blend sits underneath.
Home advantage is pinned to the measured home-win rate. Luck z-scores guard against leaning on noise.</p>
<table><tr><th>Date</th><th>Matchup</th><th>Side</th><th>A / B → disagree</th><th>Final prob</th><th>Price</th><th>Confidence</th><th>Gates</th></tr>
{rows_evals(evals[-30:])}</table></div>

<h2>🔒 Bet surface — gated (≥75% gates passed, 1-unit confidence sizing)</h2>
<div class="card"><p>Only candidates passing ≥8/10 gates appear here. Paper rows are simulation accounting when demo
execution was unavailable — never relabeled as placed.</p>
<table><tr><th>#</th><th>Ticker</th><th>Status</th><th>Price × count</th><th>Units</th><th>Outcome</th><th>Reasoning (excerpt)</th></tr>
{rows_trades(trades[-30:])}</table></div>

<h2>🏆 Rankings by event type</h2>
<table><tr><th>Event type</th><th>Settled n</th><th>P&amp;L</th><th>ROI</th><th>Win rate</th></tr>{rank_rows}</table>

<h2>📋 Governance</h2>
<div class="card"><ul>
<li>Strategy pre-registrations (frozen before first bet): <code>data/strategies/*_PREREGISTRATION.json</code></li>
<li>Tamper-evident pick ledger: hashes published before tip, verified after settlement (chain status above).</li>
<li>Full trade-by-trade reasoning: <code>reports/TRADE_ANALYSIS_AND_STRATEGY_RESEARCH.md</code> (unique-id filename, see master links).</li>
<li>Limitations &amp; flagged-for-review: <code>LIMITATIONS_AND_FLAGGED_REVIEW.md</code></li>
<li>Master index of everything: <code>SUPREME_MASTER_RESEARCH_LINKS.md</code></li>
<li>Suggestions &amp; change log: <code>SUGGESTIONS_AND_CHANGES.md</code></li>
</ul></div>
<small>Projections are research estimates, not financial advice. Demo account only; no real-money orders are possible in this codebase (production hosts are hard-rejected).</small>
</main></body></html>"""
    (docs_dir / "index.html").write_text(page)
    return docs_dir / "index.html"


def build_master_links(repo_url="https://github.com/bendiggity33-byte/SaveHumanity",
                       branch="arena/d6aa0ec7-savehumanity", out_path: Path | None = None) -> Path:
    from .naming import file_uid
    root = REPO_ROOT
    skip = {".git", "__pycache__"}
    files = []
    for p in sorted(root.rglob("*")):
        if p.is_file() and not any(part in skip for part in p.relative_to(root).parts):
            if p.name == "SUPREME_MASTER_RESEARCH_LINKS.md":
                continue
            files.append(p.relative_to(root).as_posix())
    import urllib.parse as up
    L = ["# SUPREME MASTER RESEARCH LINKS", "",
         "_Single entry point to every resource in this project. "
         "Each file carries a unique Windows-safe identifier `SH-<24hex>` (see `savehumanity/naming.py`); "
         "full hashes live in `FILE_MANIFEST.json`._", "",
         f"- Repository: [{repo_url}]({repo_url})",
         f"- Working branch: `{branch}` — [tree]({repo_url}/tree/{up.quote(branch)})",
         f"- Issues / coordination board: [{repo_url}/issues]({repo_url}/issues) (claim issue #1 + board issue)",
         f"- Actions: [{repo_url}/actions]({repo_url}/actions)",
         f"- Dashboard (Pages, when enabled): https://bendiggity33-byte.github.io/SaveHumanity/",
         "", "## Every file (click through)", ""]
    for rel in files:
        url = f"{repo_url}/blob/{up.quote(branch)}/{up.quote(rel)}"
        L.append(f"- `{file_uid(rel)}` [{rel}]({url})")
    L += ["", "## Key entry points", "",
          "- `README.md` — start here",
          "- `reports/` — TRADE ANALYSIS & STRATEGY RESEARCH (unique-id filename above)",
          "- `docs/index.html` — dashboard (projection vs bet surfaces)",
          "- `data/strategies/` — frozen pre-registrations",
          "- `data/savehumanity.sqlite3` — trades / ticks / finals / injuries / ledger (regenerated by workflows)",
          "- `.github/workflows/` — auth-check, daily slate, live tracking, tests, pages",
          "", "_Regenerate: `python -m savehumanity.cli report && python -m savehumanity.cli dashboard && python -m savehumanity.cli master-links`_",
          ""]
    out_path = out_path or (root / "SUPREME_MASTER_RESEARCH_LINKS.md")
    out_path.write_text("\n".join(L))
    return out_path

# file-uid: d41d2626966100d7 (over content excluding this line; see FILE_IDENTIFIERS.json)
"""TRADE ANALYSIS & STRATEGY RESEARCH report generator.

The report is the main focus surface (per requirements): every trade with
entry/exit reasoning, accepted AND rejected opportunities, market conditions,
profitability, ROI, correlations, weather section, lessons, limitations, and
the ranked tables. File names carry a content UID (stem.<sha256-16>.md).
"""
from __future__ import annotations

import json
from pathlib import Path

from .self_improve import event_type_ranking, strategy_scorecard, generate_suggestions
from .utils import now_iso, pearson, uid_for_content


def _fmt_gate_table(gates: list[dict]) -> str:
    lines = ["| Gate | Status | Value | Threshold | Reasoning |", "|---|---|---|---|---|"]
    for g in gates:
        lines.append(f"| {g.get('gate')} | {g.get('status')} | {g.get('value')} | {g.get('threshold')} | {g.get('reasoning')} |")
    return "\n".join(lines)


def _table(headers: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for r in rows:
        lines.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(lines) if rows else "_No rows._"


def open_questions(ctx: dict) -> list[str]:
    q = [
        "Does the blended model beat the Kalshi closing line out-of-sample (log-loss)? If not, which estimator/input is dragging?",
        "What is ROI net of Kalshi fees (~2c/contract at standard rates) — gross ROI in this report overstates edge by roughly that amount per contract?",
        "How much of the edge is closing-line value (price at entry vs close) vs final outcome luck? (Requires recording closing prices per event.)",
        "Are 9-of-10 prop clearers persistent skill or hot-streak noise? Test: next-10 hit rate of 9-of-10 cohorts out-of-sample.",
        "Does measured rho for parlays stay stable across weeks, or does the naive product beat copula pricing net of leg correlation spikes in blowouts?",
        "For weather: what is the median minutes between a >=2F forecast revision and the contract repricing >=$0.05? (Needs revision-stamped forecast feed.)",
        "For >=$0.10 jumps: what share are news-explained within 15 minutes (links attached) vs unexplained/overreaction?",
        "Which gates block eventual winners most often? (GateHealth table below; tune thresholds only via new pre-registration versions.)",
        "Injury handling: does the minutes-redistribution model over/understate teammate prop moves when a star is Out (compare projected vs actual usage)?",
        "Rest/travel: is the 1.8pt back-to-back penalty calibrated per league, or should NBA/NCAAM differ?",
        "Luck band: are strategies refusing to lean on |z|>2 teams losing value on genuinely strong teams mid-season?",
        "Sample sizes per league (NFL/NCAAF props history is thin): minimum n before each strategy's thresholds can be trusted?",
        "Correlation between simultaneous positions (same game/team exposure): is the 4%-of-bankroll exposure cap binding in practice?",
        "Demo-vs-live behaviour: do Kalshi demo books have enough volume for G05 liquidity to pass honestly, or is paper trading inflating fill assumptions?",
    ]
    bt = ctx.get("backtest") or {}
    if bt.get("beats_market_logloss") is False:
        q.insert(0, f"URGENT: walk-forward model log-loss ({bt.get('logloss_model')}) is WORSE than market ({bt.get('logloss_market')}). What specifically regresses? Calibration buckets below show where.")
    if not (ctx.get("settled") or []):
        q.append("No settled trades yet in this journal: which upcoming events will provide the first settlement-grade evidence, and are their pre-tip ledger hashes published?")
    return q


def build_report(*, decisions: list[dict], settled: list[dict], backtest: dict | None = None,
                 parlays: list[dict] | None = None, jumps: list[dict] | None = None,
                 weather_analyses: list[dict] | None = None, price_time: list[dict] | None = None,
                 prop_markets: list[dict] | None = None, weather_outcomes: list[dict] | None = None,
                 provenance: dict | None = None, ledger_status: dict | None = None,
                 out_dir: str | Path, generated_at: str | None = None) -> Path:
    generated_at = generated_at or now_iso()
    cards = strategy_scorecard(decisions, settled)
    ranking = event_type_ranking(settled)
    # correlations
    corr_edge_win = corr_price_win = None
    if len(settled) >= 3:
        wins = {s["id"]: (1 if s.get("outcome") == "WIN" else 0) for s in settled}
        by_id = {d["id"]: d for d in decisions}
        xs, xw, ps = [], [], []
        for s in settled:
            d = by_id.get(s["id"], s)
            if d.get("edge") is not None:
                xs.append(float(d["edge"])); xw.append(wins[s["id"]]); ps.append(float(s.get("order_price") or d.get("market_price_usd") or 0))
        if len(xs) >= 3:
            corr_edge_win = round(pearson(xs, xw), 4)
            corr_price_win = round(pearson(ps, xw), 4)
    suggestions = generate_suggestions(cards, backtest_summary=backtest or {})

    L = []
    L.append("# TRADE ANALYSIS & STRATEGY RESEARCH REPORT")
    L.append("")
    L.append(f"- Generated: `{generated_at}`")
    L.append(f"- Provenance: `{json.dumps(provenance or {}, sort_keys=True)}`")
    L.append(f"- Ledger: `{json.dumps(ledger_status or {}, sort_keys=True)}`")
    L.append("- Mode note: trades are labelled PAPER / DEMO_API / MOCK in every row. Paper fills assume the quoted price; they are not evidence of executable edge.")
    L.append("")
    L.append("## 1. Executive summary")
    placed = [d for d in decisions if str(d.get("decision", "")).startswith("PLACED")]
    rejected = [d for d in decisions if d.get("decision") in ("REJECTED", "CONSIDERED_NO_TRADE")]
    L.append(f"- Decisions recorded: {len(decisions)} ({len(placed)} placed, {len(rejected)} rejected/considered).")
    L.append(f"- Settled trades: {len(settled)}; total realised PnL (gross of fees): ${sum(float(s.get('pnl_usd') or 0) for s in settled):.2f}.")
    if backtest:
        L.append(f"- Walk-forward backtest: n={backtest.get('n')}, model log-loss {backtest.get('logloss_model')}, market log-loss {backtest.get('logloss_market')}, beats market: {backtest.get('beats_market_logloss')}, gross ROI {backtest.get('roi_buy_model_side_gross')}.")
    if corr_edge_win is not None:
        L.append(f"- Correlation(entry edge, win) = {corr_edge_win}; correlation(entry price, win) = {corr_price_win}.")
    L.append("")
    L.append("## 2. Strategy scorecard (self-improvement input)")
    rows = [[c["strategy_id"], c["n_settled"], c["win_rate"], c["roi"], c["mean_edge_at_entry"], c["pnl_usd"]] for c in cards.values()]
    L.append(_table(["Strategy", "Settled", "Win rate", "ROI", "Mean entry edge", "PnL $"], rows))
    L.append("")
    L.append("### Suggestions generated this cycle (see docs/SUGGESTIONS_AND_CHANGES.md)")
    for s in suggestions:
        L.append(f"- **{s['id']}** [{s['action']}] {s['strategy']}: {s['evidence']} Expected: {s['expected_effect']} Test: {s['test']}")
    L.append("")
    L.append("## 3. Ranking — best performing event types")
    L.append(_table(["Event type", "n", "Win rate", "ROI", "PnL $"],
                    [[r["event_type"], r["n"], r["win_rate"], r["roi"], round(r["pnl_usd"], 2)] for r in ranking]))
    L.append("")
    L.append("## 4. Ranking — best placed trades (settled)")
    best = sorted(settled, key=lambda s: -(float(s.get("pnl_usd") or 0)))
    L.append(_table(["#", "Event", "Selection", "Strategy", "Price", "Contracts", "Units", "Outcome", "PnL $"],
                    [[i + 1, s.get("event_key"), s.get("selection"), s.get("strategy_id"),
                      s.get("order_price") or s.get("market_price_usd"), s.get("order_count") or s.get("contracts"),
                      s.get("units"), s.get("outcome"), s.get("pnl_usd")] for i, s in enumerate(best)]))
    L.append("")
    L.append("## 5. Every trade & opportunity — reasoning (entries, exits, rejections)")
    for d in decisions:
        L.append(f"### Decision #{d.get('id')} — {d.get('event_key')} [{d.get('decision')}]")
        L.append(f"- Strategy `{d.get('strategy_id')}` | League/category: {d.get('league')}/{d.get('category')} | Ticker: `{d.get('market_ticker')}`")
        L.append(f"- Selection: {d.get('selection')} | Model prob: {d.get('model_prob')} | Market price (USD): {d.get('market_price_usd')} | Edge: {d.get('edge')} | EV/contract: {d.get('ev_per_contract')}")
        L.append(f"- Gates: {d.get('gates_passed')}/{d.get('gates_total')} passed ({d.get('gate_pass_fraction')}); required >=75% with no hard fail. Hard failures: {d.get('hard_fail')}")
        L.append(f"- Sizing (1-unit system): {d.get('units')} units, {d.get('contracts')} contracts, unit ${d.get('unit_usd')}")
        L.append(f"- Reasoning: {d.get('reasoning')}")
        L.append(f"- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.")
        L.append("")
        L.append(_fmt_gate_table(d.get("gate_results") or []))
        L.append("")
    if not decisions:
        L.append("_No decisions recorded yet._")
    L.append("## 6. Daily parlays (9-of-10 legs; measured-rho price vs naive product)")
    _parlays_shown = 0
    for p in (parlays or []):
        pr = p.get("pricing", {})
        if not pr.get("legs"):
            continue
        _parlays_shown += 1
        L.append(f"- Event `{p.get('event_key')}`: legs={pr.get('leg_count')}, naive fair {pr.get('fair_price_usd_naive')} vs measured-rho copula fair {pr.get('fair_price_usd_copula')} (rho={pr.get('rho_used')}, uplift x{pr.get('rho_price_uplift_vs_naive')}). Legs: " +
                 ", ".join(f"{l.get('player')} > {l.get('line')}" for l in (pr.get("legs") or [])))
    if not _parlays_shown:
        L.append("- _No qualifying 9-of-10 parlays this cycle._")
    L.append("")
    L.append("## 7. Today's player props — every listed market (price USD + retrieval time)")
    if prop_markets:
        L.append(f"- {len(prop_markets)} Kalshi NBA prop listings matched to today's slate games, retrieved {generated_at}. "
                 "UNPRICED: per-player season/career stat inputs are not yet wired into the live slate (limitation L17), so no model probability is shown — prices below are the market's own YES price at retrieval.")
        rows = []
        for pm in sorted(prop_markets, key=lambda x: (x.get("date", ""), x.get("away_code", ""), x.get("home_code", ""), x.get("series", ""), x.get("player_code", ""), x.get("strike") or 0)):
            price = pm.get("yes_price_usd")
            rows.append([f"{pm.get('away_code')}@{pm.get('home_code')} {pm.get('date')}", pm.get("ticker"),
                         f"{pm.get('player_code')} (#{pm.get('jersey')}, {pm.get('team')})", pm.get("stat"),
                         f"{pm.get('strike'):g}+" if isinstance(pm.get("strike"), (int, float)) else str(pm.get("strike")),
                         f"${price:.2f}" if isinstance(price, (int, float)) else "no bid"])
        L.append(_table(["Game", "Ticker", "Player (jersey, team)", "Stat", "Line (YES if >=)", "YES price USD"], rows))
    else:
        L.append("- _No Kalshi prop listings matched today's games this cycle (see prop_diag in provenance)._")
    L.append("")
    L.append("## 8. Weather markets — forecasts, revisions, actuals")
    for w in (weather_analyses or []):
        L.append(f"- `{w.get('ticker')}` ({w.get('series')}, {w.get('station')}): model YES prob {w.get('model_prob')}, market {w.get('market_price_usd')}, decision {w.get('decision')}. Revision analysis: {json.dumps(w.get('revision_price_analysis', {}), sort_keys=True)}")
    if not weather_analyses:
        L.append("- _No weather markets evaluated this cycle._")
    L.append("- Settlement caution: settle only from the source named in live market rules (currently The Weather Company); NWS CLI station values are cross-checks.")
    if weather_outcomes:
        import math as _math
        def _ll(key_p, key_y):
            vals = []
            for o in weather_outcomes:
                p = o.get(key_p); y = o.get(key_y)
                if isinstance(p, (int, float)) and y in ("yes", "no"):
                    pp = min(0.99, max(0.01, float(p)))
                    vals.append(-_math.log(pp) if y == "yes" else -_math.log(1 - pp))
            return round(sum(vals) / len(vals), 4) if vals else None
        L.append(f"- Settled weather outcomes recorded: {len(weather_outcomes)} (model log-loss {_ll('model_prob', 'result')} vs market log-loss {_ll('market_price_usd', 'result')}; public Kalshi results).")
        surprising = [o for o in weather_outcomes if isinstance(o.get("model_prob"), (int, float))
                      and ((o["result"] == "yes" and o["model_prob"] < 0.2) or (o["result"] == "no" and o["model_prob"] > 0.8))]
        for o in surprising[:10]:
            L.append(f"  - SURPRISE `{o.get('ticker')}` settled {str(o.get('result')).upper()} vs model prob {o.get('model_prob')} (market ${o.get('market_price_usd')}) — forecast bust or price miss to investigate.")
    else:
        L.append("- _No settled weather outcomes recorded yet (polls public results for past evaluated tickers each cycle)._")
    L.append("")
    L.append("## 9. Price as a function of time — jumps >= $0.10 and news attribution")
    for j in (jumps or []):
        L.append(f"- `{j['ticker']}` {j['from_ts']} -> {j['to_ts']}: ${j['from_price_usd']} -> ${j['to_price_usd']} ({j['change_usd']:+.2f} USD in {j['window_seconds']}s). News: {j['news_links']['google_news']} | GDELT: {j['news_links']['gdelt_doc_api']}")
    if not jumps:
        L.append("- _No >=$0.10 jumps detected in tracked ticks this cycle._")
    for pt in (price_time or []):
        if pt.get("status") == "INSUFFICIENT_TICKS":
            L.append(f"- `{pt.get('ticker')}` ticks={pt.get('ticker_ticks')} (insufficient for price-time stats yet; archive accumulating)")
            continue
        L.append(f"- `{pt.get('ticker')}` ticks={pt.get('ticker_ticks')} span={pt.get('span_seconds')}s corr(price,time)={pt.get('corr_price_vs_time')} range=${pt.get('range_usd')} maxDD=${pt.get('max_drawdown_usd')} velocity median=${pt.get('velocity_usd_per_min_median')}/min p95=${pt.get('velocity_usd_per_min_p95')}/min.")
    L.append("")
    L.append("## 10. Lessons learned")
    L.append("- Paper/mock fills do not validate executable liquidity (G05) or fees; promote paper-positive strategies only after demo-API fills confirm prices.")
    L.append("- Estimator disagreement predicts variance better than either estimator: contested events get minimum size or no trade.")
    L.append("- Pre-tip ledger hashes + frozen pre-registrations make post-hoc rationalisation detectable; keep both immutable.")
    L.append("")
    L.append("## 11. Limitations (summary — full log in docs/LIMITATIONS_AND_FLAGGED_REVIEW.md)")
    L.append("- Sandbox egress (github/pypi only) blocks live Kalshi/NBA calls locally; GitHub Actions with secrets performs live collection and the read-only auth check.")
    L.append("- Bundled sample fixtures validate code paths end-to-end but are NOT official data; the BET dashboard surface stays empty on sample data.")
    L.append("")
    L.append("## 12. Open questions to answer next (ranked by expected performance impact)")
    for i, qtxt in enumerate(open_questions({"backtest": backtest, "settled": settled}), 1):
        L.append(f"{i}. {qtxt}")
    L.append("")
    L.append(f"_Report content hash (sha256-16): {uid_for_content(chr(10).join(L))}_")
    content = "\n".join(L) + "\n"
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    uid = uid_for_content(content)
    path = out_dir / f"TRADE_ANALYSIS_AND_STRATEGY_RESEARCH.{uid}.md"
    path.write_text(content, encoding="utf-8")
    for old in out_dir.glob("TRADE_ANALYSIS_AND_STRATEGY_RESEARCH.*.md"):
        if old != path:
            old.unlink()  # keep only the latest UID report in-repo; git history retains prior
    (out_dir / "LATEST.txt").write_text(path.name + "\n", encoding="utf-8")
    return path

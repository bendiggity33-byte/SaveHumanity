# SH-UID:unique_id('sh8c4f2a9e1b7d6c/reports.py')
"""Generates the TRADE ANALYSIS & STRATEGY RESEARCH report: every trade
with entry/exit reasoning, accepted AND rejected candidates with gate
evidence, market conditions, ROI, correlations, ranked tables, weather
deep-dive, open questions, limitations, and improvement suggestions.
This report is the main focus of the dashboard."""
from __future__ import annotations

from collections import defaultdict


def _md_table(headers: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


def trade_roi(trades: list[dict]) -> dict:
    settled = [t for t in trades if t.get("outcome") is not None and t.get("pnl_demo_usd") is not None]
    staked = sum(t["contracts"] * t["price"] for t in settled)
    pnl = sum(t["pnl_demo_usd"] for t in settled)
    return {
        "n_trades": len(trades), "n_settled": len(settled),
        "demo_staked_settled": round(staked, 2), "demo_pnl": round(pnl, 2),
        "roi_settled": round(pnl / staked, 4) if staked else None,
        "hit_rate": round(sum(1 for t in settled if t["outcome"] == 1) / len(settled), 3) if settled else None,
    }


def rank_trades(trades: list[dict]) -> list[dict]:
    settled = [t for t in trades if t.get("pnl_demo_usd") is not None]
    return sorted(settled, key=lambda t: t["pnl_demo_usd"], reverse=True)


def rank_event_types(evals: list[dict]) -> list[dict]:
    agg: dict[str, dict] = defaultdict(lambda: {"n": 0, "edge_sum": 0.0, "allowed": 0})
    for e in evals:
        a = agg[e["league"]]
        a["n"] += 1; a["edge_sum"] += e["edge"]; a["allowed"] += 1 if e["trade_allowed"] else 0
    return sorted(
        ({"event_type": k, **v, "avg_edge": round(v["edge_sum"] / v["n"], 4)} for k, v in agg.items()),
        key=lambda d: d["avg_edge"], reverse=True)


QUESTIONS = [
    "Does the 75% gate threshold maximise out-of-sample log-loss vs 70%? (revisit only via a NEW pre-registration)",
    "Which single gate adds/removes the most EV when ablated on settled picks?",
    "Is estimator disagreement or blended probability the better confidence predictor once n>=100 settled?",
    "Measured home-court: does the pinned HCA drift by league (NBA/NFL/NCAA) enough to need per-league pinning?",
    "Travel cap: is 2,500 km the right boolean, or should travel enter as a continuous points adjustment only?",
    "Injury revision latency: how many cents of edge decay per hour between injury-report revision and tip?",
    "Parlay rho: does copula pricing beat naive-product pricing out-of-sample at measured rho>=0.3?",
    "Weather: what lag (minutes) separates an NWS forecast revision from the Kalshi weather price response?",
    "Price-time: is the >=$0.10 jump detector catching news or microstructure noise? (manual review of flagged links)",
    "Staking: does the 0.5-2.0 unit confidence map beat flat 1-unit on ROI per unit risked?",
    "Luck band: do teams outside |z|>1.5 revert at the Pythagorean rate the gate assumes?",
    "Kalshi demo vs real liquidity: do demo spreads mislead gate 10 (fee/liquidity model needed before any real-money discussion — demo only here)?",
]


def build_report(cycle, *, ledger_ok: str, weather: dict | None,
                 jumps: list[dict], series_summary: list[dict],
                 resolutions: list[dict], auth: dict, ingest: dict | None,
                 exit_reviews: list[dict] | None = None, time_price: list[dict] | None = None) -> str:
    roi = trade_roi(cycle.trades)
    ranked = rank_trades(cycle.trades)
    by_type = rank_event_types(cycle.game_evals)
    L = []
    L.append("# TRADE ANALYSIS & STRATEGY RESEARCH REPORT")
    L.append("")
    L.append(f"_Generated {cycle.generated_at} by the autonomous cycle (engine.run_cycle). "
             f"Data provenance: **{cycle.sample_label}**. Kalshi DEMO only — no real-money orders._")
    L.append("")
    L.append("## 1. Headline result")
    L.append("")
    L.append(f"- Candidates evaluated: **{len(cycle.game_evals)}** games, **{len(cycle.prop_evals)}** player props.")
    L.append(f"- Demo trades placed/attempted: **{len(cycle.trades)}** (settled: {roi['n_settled']}; "
             f"demo P&L ${roi['demo_pnl']}; ROI on settled stake: {roi['roi_settled']}; hit rate: {roi['hit_rate']}).")
    L.append(f"- Kalshi demo auth check (read-only, always first): {auth}")
    L.append(f"- Tamper-evident ledger: {ledger_ok}")
    L.append("")
    L.append("## 2. Ranked tables")
    L.append("")
    L.append("### 2a. Best-performing settled trades (demo $)")
    L.append("")
    if ranked:
        L.append(_md_table(["rank", "ticker", "price", "units", "outcome", "P&L demo $", "gate fraction"],
                           [[i + 1, t["ticker"], t["price"], t["units"], t["outcome"], t["pnl_demo_usd"], t["gate_fraction"]] for i, t in enumerate(ranked)]))
    else:
        L.append("_No settled demo trades yet in this cycle — rankings populate after official finals settle picks (see §7)._")
    L.append("")
    L.append("### 2b. Event types ranked by average model edge")
    L.append("")
    L.append(_md_table(["event_type", "n", "avg_edge", "trades_allowed"],
                       [[d["event_type"], d["n"], d["avg_edge"], d["allowed"]] for d in by_type]))
    L.append("")
    L.append("## 3. Every candidate: reasoning for entry, exit, and rejection")
    L.append("")
    for e in cycle.game_evals:
        verdict_word = "TRADE PLACED (demo)" if e["trade_allowed"] else "NO TRADE"
        L.append(f"### {e['matchup']} ({e['league']}, tip {e['tip_time']}) — {verdict_word}")
        L.append("")
        L.append(f"- **HEADLINE confidence signal — estimator disagreement: {e['disagreement_HEADLINE']}** "
                 f"(A team-rating p={e['p_a_team_rating']}, B player-minutes p={e['p_b_player_minutes']}).")
        L.append(f"- Blend (published underneath, never the headline): p={e['p_blend_beneath']}; "
                 f"market-anchored prior: p={e['p_market_anchored']}; market price: {e['market_price']}; "
                 f"edge {e['edge']:+}; EV per 1 unit: ${e['ev_per_1_unit_demo_usd']} demo.")
        if e.get("totals"):
            tt = e["totals"]
            L.append(f"- **Totals market:** line {tt['total_line']} vs model total {tt['model_total_mean']} "
                     f"-> P(over)={tt['p_over']} vs market over-price {tt['market_over_price']} (edge {tt['edge_over']:+}). "
                     f"Entry still gated by the 10-gate verdict below (totals shown for signal research).")
        if e.get("spread"):
            ss = e["spread"]
            L.append(f"- **Spread market:** home line {ss['spread_line']:+} vs anchored margin {ss['anchored_margin_mean']} "
                     f"-> P(home cover)={ss['p_home_cover']} vs market {ss['market_cover_price']} (edge {ss['edge_cover']:+}).")
        L.append(f"- Luck z-scores: home {e['luck_home_z']}, away {e['luck_away_z']} "
                 f"(gate refuses |z|>1.5). Rest home {e['rest_home']} / away {e['rest_away']}.")
        L.append(f"- Gate verdict: {e['gate_summary']} · stake {e['stake_units']} units ({e['stake_tier']}), "
                 f"confidence {e['confidence']}, full-Kelly (reporting only) {e['kelly_fraction_reporting_only']}.")
        L.append("")
        L.append(_md_table(["gate", "passed", "evidence"],
                           [[g["gate"], g["passed"], g["evidence"]] for g in e["gates"]]))
        L.append("")
        if not e["trade_allowed"]:
            failed = [g["gate"] for g in e["gates"] if not g["passed"]]
            L.append(f"**Why no position:** {len(failed)} gate(s) not passed ({', '.join(failed)}) and/or "
                     f"gate fraction below the pre-registered threshold. Concern logged for strategy testing; "
                     f"this candidate remains in the rejection log so threshold ablation can be measured.")
            L.append("")
    L.append("## 4. Placed demo trades — entry/exit reasoning")
    L.append("")
    if cycle.trades:
        for t in cycle.trades:
            L.append(f"- **{t['ticker']}** entry: {t['reasoning_entry']} Exit rule: {t['reasoning_exit_rule']} "
                     f"Pick hash (published pre-tip): `{t['pick_hash'][:16]}...` "
                     f"client_order_id `{t['client_order_id']}` order_result={t['order_result']}")
    else:
        L.append("_None this cycle — either no candidate cleared >=75% of gates with positive EV, or data was sample-only and provenance gate correctly refused._")
    L.append("")
    L.append("### Exit review (informational flags; v1 rule = hold to settlement)")
    L.append("")
    if exit_reviews:
        for r in exit_reviews:
            L.append(f"- **{r['ticker']}** ({r['side']}): entry {r['entry_price']} -> latest backed-side {r['latest_backed_price']} "
                     f"({r['move_cents']:+}c). {r['flag']}. {r['reasoning']}")
    else:
        L.append("_No open position has moved >=10c for/against since entry in the tracked series._")
    L.append("")
    L.append("## 5. Player props & the 9-of-10 daily parlay")
    L.append("")
    L.append(_md_table(["player", "team", "line", "status", "adj_mean", "p_over_analytic", "p_over_MC", "cleared_last_10"],
                       [[p["player"], p["team"], p["line"], p["status"], p["adj_mean"], p["p_over_analytic"], p["p_over_mc"], p["cleared_last_10"]] for p in cycle.prop_evals]))
    L.append("")
    ranked_props = sorted(cycle.prop_evals, key=lambda p: -(p.get("p_over_analytic") or 0))[:8]
    if ranked_props:
        L.append("**Prop signal ranking (model P(over), descending; sample props carry no market prices so no edge column):**")
        L.append("")
        L.append(_md_table(["rank", "player", "line", "status", "p_over", "cleared_last_10"],
                           [[i + 1, p["player"], p["line"], p["status"], p["p_over_analytic"], p["cleared_last_10"]] for i, p in enumerate(ranked_props)]))
        L.append("")
    if cycle.parlay:
        pr = cycle.parlay
        L.append(f"9-of-10 parlay candidates: {pr['candidates']}")
        L.append(f"**Priced with measured rho={pr['rho_measured']}: copula P(all hit)={pr['p_all_hit_copula']} "
                 f"vs naive product={pr['p_all_hit_naive']}** (correlation adjustment {pr['correlation_adjustment']}). "
                 f"Both prices printed — the price is never withheld.")
        L.append("")
    L.append("## 6. Weather markets deep-dive")
    L.append("")
    if weather:
        L.append(f"- Mean model-minus-price gap: **{weather['mean_model_minus_price_gap']}** "
                 f"(positive => market underprices the forecast-implied probability).")
        L.append(f"- Correlation(forecast revision, price move): **{weather['corr_forecast_revision_vs_price_move']}**")
        L.append(f"- Forecast errors (actual − forecast): {weather['forecast_errors_actual_minus_forecast']}")
        L.append(f"- Lesson: {weather['lesson']}")
        if weather.get("lag_backtest"):
            L.append("")
            L.append("Revision-lag backtest (mean model-edge still available after the lag):")
            L.append("")
            L.append(_md_table(["lag_minutes", "n_revisions", "mean_edge_capture", "note"],
                               [[d["lag_minutes"], d["n_revisions"], d["mean_edge_capture"], d["note"]] for d in weather["lag_backtest"]]))
            L.append("")
        L.append("- Mechanism: NWS forecast revisions move the true probability immediately; "
                 "the contract price adjusts with a lag and around threshold round-numbers. "
                 "Unexpected weather (heat bursts, storm tracks) creates the largest gaps — "
                 "the tracker flags the resulting >=$0.10 jumps in §8.")
    else:
        L.append("_No weather series in this cycle._")
    L.append("")
    L.append("## 7. Settlement & resolutions")
    L.append("")
    if cycle.settlements:
        for s in cycle.settlements:
            L.append(f"- {s['ticker']}: outcome_yes={s['outcome']}, P&L ${s['pnl_demo_usd']} demo, "
                     f"settled from official finals, ledger `{s['settlement_ledger_hash'][:16]}...` at {s['settled_at']}")
    else:
        L.append("- No picks settled this cycle (settlement occurs only after verified official finals; sample results are labelled and never silently treated as live).")
    for line in resolutions:
        L.append(f"- {line}")
    L.append("")
    L.append("## 8. Price-as-a-function-of-time & sharp jumps (>= $0.10)")
    L.append("")
    if series_summary:
        L.append(_md_table(["ticker", "obs", "span_sec", "first_c", "last_c", "min_c", "max_c"],
                           [[s["ticker"], s["observations"], s["span_seconds"], s["first_cents"], s["last_cents"], s["min_cents"], s["max_cents"]] for s in series_summary]))
        L.append("")
    if time_price:
        L.append("Time–price relationship by ticker (drift / microstructure / realised vol):")
        L.append("")
        L.append(_md_table(["ticker", "group", "span_h", "corr(price,time)", "lag1_autocorr", "vol_c/sqrt(h)", "structure"],
                           [[d["ticker"], d["group"], d["span_hours"], d["corr_price_vs_time"], d["lag1_autocorr_changes"], d["realized_vol_cents_per_sqrt_hour"], d["structure"]] for d in time_price]))
        L.append("")
    if jumps:
        for j in jumps:
            L.append(f"- **{j['ticker']} {j['from_cents']}c -> {j['to_cents']}c ({j['delta_cents']:+}c)** "
                     f"between epoch {j['from_epoch']} and {j['to_epoch']}. Candidate-cause search: {j['candidate_cause_search']} "
                     f"(open, verify timestamp, then cite — currently UNVERIFIED).")
    else:
        L.append("- No >=$0.10 jumps detected in the tracked series this cycle.")
    L.append("")
    L.append("## 9. Correlations & lessons learned")
    L.append("")
    L.append("- Estimator disagreement vs outcome is logged per pick (calibration.json) so the "
             "log-loss weighting can replace the provisional 50/50 blend after 30 settled picks.")
    L.append("- Rest/travel and injury-minutes effects are applied identically in both estimators' "
             "inputs where structural, but the estimators remain independent in their probability path "
             "(ratings vs bottom-up player production) — that independence is what makes disagreement meaningful.")
    L.append("- Rejected candidates are retained with full gate evidence: threshold ablation "
             "(70% vs 75%) is measured on this rejection log, never by editing history.")
    L.append("")
    L.append("## 10. Ingest / freshness log")
    L.append("")
    if ingest:
        for name, s in ingest.get("sources", {}).items():
            L.append(f"- {name}: {'OK' if s['ok'] else 'FAILED — ' + str(s.get('error'))} ({s['url']})")
        L.append(f"- Any live source succeeded: {ingest.get('any_live')} "
                 f"(sandbox restricts egress to github/pypi; GitHub Actions performs live refresh).")
    else:
        L.append("- Live ingest not attempted this run (offline/sample mode).")
    L.append("")
    L.append("## 11. Questions to answer to significantly increase performance")
    L.append("")
    for i, q in enumerate(QUESTIONS, 1):
        L.append(f"{i}. {q}")
    L.append("")
    L.append("## 12. Limitations (manual-review log)")
    L.append("")
    L.append("See `reports/limitations-log__sh-673245992b17c949.md` — every connector/tool limitation, "
             "workaround attempted, and residual risk is logged there and mirrored in §10 above.")
    L.append("")
    L.append("## 13. Suggestions & implemented changes")
    L.append("")
    L.append("See `reports/suggestions__sh-00991142a8fd2b69.md` — each suggestion carries a test "
             "plan and its accept/remove decision with evidence.")
    L.append("")
    return "\n".join(L) + "\n"


def gate_ablation_markdown(evals: list[dict], trades: list[dict]) -> str:
    """Gate ablation on logged history: per-gate pass/win association and
    counterfactual ROI at alternative pass thresholds. Small-n results are
    labelled as such; threshold changes still require a NEW pre-registration."""
    settled = [t for t in trades if t.get("outcome") is not None and t.get("pnl_demo_usd") is not None]
    L = ["# Gate Ablation Report", "",
         f"_Generated from {len(evals)} persisted candidate evaluations and {len(settled)} settled trades. "
         "Counterfactuals only — live thresholds change solely via a new pre-registration._", ""]
    L.append("## Counterfactual ROI by gate-pass threshold (settled trades only)")
    L.append("")
    rows = []
    for thr in (0.70, 0.75, 0.80, 0.90, 1.00):
        sub = [t for t in settled if t.get("gate_fraction", 0) >= thr]
        staked = sum(t["contracts"] * t["price"] for t in sub)
        pnl = sum(t["pnl_demo_usd"] for t in sub)
        rows.append([f"{thr:.0%}", len(sub), round(pnl, 2), (round(pnl / staked, 4) if staked else "—")])
    L.append(_md_table(["threshold", "n_settled", "demo_P&L", "ROI"], rows))
    L.append("")
    L.append("## Per-gate association with wins (settled trades)")
    L.append("")
    gate_names = []
    for t in settled:
        for g in t.get("gates", []):
            if g["gate"] not in gate_names:
                gate_names.append(g["gate"])
    grows = []
    for name in gate_names:
        pw = pl = fw = fl = 0
        for t in settled:
            g = next((x for x in t.get("gates", []) if x["gate"] == name), None)
            if g is None:
                continue
            win = t["outcome"] == 1
            if g["passed"] and win: pw += 1
            elif g["passed"]: pl += 1
            elif win: fw += 1
            else: fl += 1
        grows.append([name, pw, pl, fw, fl])
    L.append(_md_table(["gate", "pass&win", "pass&loss", "fail&win", "fail&loss"], grows))
    L.append("")
    cand = {}
    for e in evals:
        cand[e["game_id"]] = e  # latest evaluation per game wins
    L.append(f"Candidates persisted: {len(cand)} unique games; "
             f"allowed at 75%: {sum(1 for e in cand.values() if e.get('trade_allowed'))}.")
    if len(settled) < 100:
        L.append("")
        L.append(f"**Small-n warning:** only {len(settled)} settled trades (<100). "
                 "Ablation conclusions are provisional; do not change thresholds on this evidence.")
    # out-of-sample log-loss: market vs A vs B vs blend vs anchored (home perspective)
    from .core import log_loss as _ll
    def _home_p(t, kind):
        if t.get("est_a_p_home") is None:
            return None
        a, b = t["est_a_p_home"], t["est_b_p_home"]
        if kind == "A": return a
        if kind == "B": return b
        if kind == "blend": return 0.5 * (a + b)
        if kind == "anchored": return t["anchored_p"] if t.get("side", "yes") == "yes" else 1 - t["anchored_p"]
        if kind == "market": return t["price"] if t.get("side", "yes") == "yes" else 1 - t["price"]
        return None
    ll_rows = []
    for kind in ("market", "A_team_rating", "B_player_minutes", "blend", "anchored"):
        key = {"A_team_rating": "A", "B_player_minutes": "B"}.get(kind, kind)
        vals = []
        for t in settled:
            p = _home_p(t, key)
            if p is not None:
                y = t["outcome"] if t.get("side", "yes") == "yes" else 1 - t["outcome"]
                vals.append(_ll(p, y))
        ll_rows.append([kind, len(vals), (round(sum(vals) / len(vals), 4) if vals else "—")])
    L.append("")
    L.append("## Out-of-sample log-loss by probability source (settled picks, home perspective)")
    L.append("")
    L.append(_md_table(["source", "n", "mean_log_loss (lower=better)"], ll_rows))
    L.append("")
    # log-loss by league (latest records carry league; older = unknown)
    from collections import defaultdict as _dd
    by_league: dict = _dd(list)
    for t in settled:
        p = _home_p(t, "anchored")
        if p is not None:
            y = t["outcome"] if t.get("side", "yes") == "yes" else 1 - t["outcome"]
            by_league[t.get("league") or "unknown"].append(_ll(p, y))
    if by_league:
        L.append("")
        L.append("## Anchored log-loss by league (settled picks)")
        L.append("")
        L.append(_md_table(["league", "n", "mean_log_loss"],
                           [[k, len(v), round(sum(v) / len(v), 4)] for k, v in sorted(by_league.items())]))
    clvs = [t["clv_cents"] for t in settled if t.get("clv_cents") is not None]
    if clvs:
        L.append("")
        L.append(f"Mean closing-line value: {sum(clvs)/len(clvs):+.2f}c over {len(clvs)} settled picks "
                 "(positive = took a better price than the close).")
    return "\n".join(L) + "\n"

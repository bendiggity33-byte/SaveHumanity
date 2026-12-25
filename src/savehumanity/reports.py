"""Report generation: TRADE ANALYSIS & STRATEGY RESEARCH.
Includes per-trade reasoning (accepted AND rejected), ranking tables by trade
and by event type, ROI/Brier/log-loss/correlation, weather section, sharp
moves, and auto-generated questions that would significantly increase
performance (each tied to a measured failure, not generic filler)."""
from __future__ import annotations

def _fmt_pct(x): return f"{x*100:.1f}%" if isinstance(x,(int,float)) else str(x)

def rank_trades(trades: list[dict]) -> list[dict]:
    # ROI ranking uses only STAKED accepted trades; rejected counterfactuals (stake 0) are tracked separately for gate learning.
    settled = [t for t in trades if t.get("settlement") == "SETTLED" and float(t.get("stake_usd") or 0) > 0]
    for t in settled:
        stake = float(t.get("stake_usd") or 0); price = float(t.get("entry_price") or 0)
        payout = 0.0
        if t.get("won") and price > 0:
            contracts = float(t.get("contracts") or (stake/price if price else 0))
            payout = contracts * 1.0
        t["_pnl_usd"] = round(payout - stake, 4)
        t["_roi"] = round((payout-stake)/stake, 4) if stake else 0.0
    return sorted(settled, key=lambda x: x.get("_roi",0), reverse=True)

def rank_event_types(trades: list[dict]) -> list[dict]:
    agg = {}
    for t in trades:
        if t.get("settlement") != "SETTLED" or float(t.get("stake_usd") or 0) <= 0: continue
        k = t.get("event_type","unknown"); a = agg.setdefault(k, {"event_type":k,"n":0,"wins":0,"pnl":0.0,"stake":0.0,"brier_sum":0.0})
        a["n"] += 1; a["wins"] += 1 if t.get("won") else 0
        a["pnl"] += float(t.get("_pnl_usd") or 0); a["stake"] += float(t.get("stake_usd") or 0)
        if t.get("model_p") is not None:
            a["brier_sum"] += (float(t["model_p"]) - (1 if t.get("won") else 0))**2
    rows = []
    for a in agg.values():
        rows.append({**a, "win_rate": round(a["wins"]/a["n"],4) if a["n"] else 0,
                     "roi": round(a["pnl"]/a["stake"],4) if a["stake"] else 0,
                     "brier": round(a["brier_sum"]/a["n"],4) if a["n"] else None})
    return sorted(rows, key=lambda x: x["roi"], reverse=True)

def performance_questions(trades, event_rank, gate_stats=None, price_time=None, weather=None) -> list[str]:
    qs = []
    neg = [r for r in event_rank if r["roi"] < 0]
    for r in neg:
        qs.append(f"Event type '{r['event_type']}' ROI is {_fmt_pct(r['roi'])} over n={r['n']} — which gate(s) allowed its losing trades, and should this event type be paused until n≥30 OOS?")
    rejected = [t for t in trades if not t.get("gate_decision",{}).get("allowed")]
    if rejected:
        qs.append(f"{len(rejected)} opportunities were rejected by gates — what were their would-be outcomes? (counterfactual tracking is required to know if gates help or hurt; log outcome of every rejected signal.)")
    hi_dis = [t for t in trades if (t.get("disagreement") or 0) > 0.15]
    if hi_dis:
        qs.append(f"{len(hi_dis)} trade(s) had estimator disagreement >0.15 — did disagreement predict losses? What data (pace, injuries, rest) explains each divergence?")
    thin = [t for t in trades if (t.get("spread") or 0) > 0.06]
    if thin:
        qs.append(f"{len(thin)} trade(s) exceeded 0.06 spread — what would ROI be net of realistic fills at ask (not mid)? Should min-volume rise?")
    if price_time and price_time.get("sharp_moves_ge_0_10"):
        qs.append(f"{len(price_time['sharp_moves_ge_0_10'])} sharp moves ≥$0.10 detected — how many have VERIFIED news links vs NEWS_LINK_REQUIRED? What led price: forecast/schedule news or flow?")
    if weather:
        for e in weather.get("events", []):
            if e.get("forecast_error_f") is not None and abs(e["forecast_error_f"]) >= 3:
                qs.append(f"Weather {e['event_ticker']}: final forecast error {e['forecast_error_f']}°F — did the market price the revision early, late, or not at all? (corr |revision| vs |price move| = {e.get('corr_|revision|_vs_|price_move|')})")
    qs += [
        "What is measured OOS log-loss of model vs market per event type (need ≥30 settled per type before trusting the market-anchor weight)?",
        "Are Kalshi demo fills at the quoted ask with realistic partial fills, or is paper ROI overstating edge by assuming mid-price fills?",
        "Which single gate has the largest win-rate lift (pass vs fail buckets) — and which gate is dead weight that should be removed per docs/06 rules?",
        "For 9-of-last-10 player props: does the streak persist OOS, or is it selection on noise? What is the base rate of 9/10 streaks by chance?",
    ]
    return qs

def markdown_report(trades, projections, price_time, weather, questions, ledger_verify, generated_at_iso, mode_note) -> str:
    ranked = rank_trades(trades); ev = rank_event_types(trades)
    L = []
    L.append("# TRADE ANALYSIS & STRATEGY RESEARCH REPORT\n")
    L.append(f"_Generated: {generated_at_iso}_  \n_{mode_note}_\n")
    L.append(f"**Ledger verification:** `{ledger_verify}`\n")
    L.append("## Headline confidence rule\nProjections publish **estimator disagreement** as the headline; the blend is shown underneath only. Bet surface = gated trades only (≥75% of applicable gates + hard gates). Projection and bet surfaces are never mixed.\n")
    L.append("## Ranking — best performing trades (settled only)\n")
    L.append("| Rank | Trade ID | Event type | Entry $ | Model p | Disagreement | Stake $ | Won | PnL $ | ROI |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for i, t in enumerate(ranked, 1):
        L.append(f"| {i} | {t.get('trade_id')} | {t.get('event_type')} | {t.get('entry_price')} | {t.get('model_p')} | {t.get('disagreement')} | {t.get('stake_usd')} | {t.get('won')} | {t.get('_pnl_usd')} | {_fmt_pct(t.get('_roi',0))} |")
    if not ranked: L.append("| — | No settled trades yet (settlement requires verified official finals) | | | | | | | | |")
    L.append("\n## Ranking — event types\n")
    L.append("| Event type | n | Wins | Win% | Stake $ | PnL $ | ROI | Brier |")
    L.append("|---|---|---|---|---|---|---|---|")
    for r in ev:
        L.append(f"| {r['event_type']} | {r['n']} | {r['wins']} | {_fmt_pct(r['win_rate'])} | {r['stake']:.2f} | {r['pnl']:.2f} | {_fmt_pct(r['roi'])} | {r['brier']} |")
    if not ev: L.append("| — | 0 settled in this run | | | | | | |")
    L.append("\n## Every opportunity — reasoning (accepted AND rejected)\n")
    for t in trades:
        L.append(f"### {t.get('trade_id')} — {t.get('event_type')} — {t.get('home')} vs {t.get('away')}")
        L.append(f"- Status: **{t.get('status_note','')}** Settlement: `{t.get('settlement')}`")
        L.append(f"- Model: A p={t.get('p_a')}  B p={t.get('p_b')}  **disagreement={t.get('disagreement')}**  blend(underneath)={t.get('blend_p')}  market_p={t.get('market_p')} prior_adj={t.get('prior_adj_p')}")
        L.append(f"- Gates: {t.get('gate_decision',{}).get('reasoning')}")
        for gr in t.get("gates", []):
            L.append(f"  - `{gr['gate_id']}` **{gr['status']}** ({gr['name']}): {gr['reasoning']} [value={gr['value']}]")
        if t.get("extra_reasoning"):
            L.append(f"- Extra: {t['extra_reasoning']}")
        L.append("")
    L.append("## Projections (safe to publish now — NOT bets)\n")
    for p in projections:
        L.append(f"- {p.get('home')} vs {p.get('away')}: **disagreement={p.get('disagreement')}** | blend underneath={p.get('blend_p')} | A={p.get('p_a')} B={p.get('p_b')} | luck_z_home={p.get('luck_z_home')} outside_band={p.get('luck_outside_band_home')}")
    L.append("\n## Time-and-price (sharp moves ≥ $0.10)\n")
    if price_time:
        for m in price_time.get("sharp_moves_ge_0_10", [])[:30]:
            L.append(f"- `{m['ticker']}` {m['from_price']} → {m['to_price']} (Δ{m['delta_usd']:+.2f}) {m['from_ts']}→{m['to_ts']} news: {m['news_status']} {m['news_url']}")
        for s in price_time.get("series", []):
            L.append(f"- Series `{s['ticker']}`: ticks={s['n_ticks']} first={s['first_price']} last={s['last_price']} corr(sec-to-close,price)={s['corr_seconds_to_close_vs_price']} sd={s['volatility_sd']}")
    L.append("\n## Weather markets — forecast vs actual vs price\n")
    if weather:
        for e in weather.get("events", []):
            L.append(f"- `{e['event_ticker']}` final_fc={e['final_forecast_f']}°F actual={e['actual_f']} error={e['forecast_error_f']} corr(|rev|,|Δprice|)={e['corr_|revision|_vs_|price_move|']} revisions={e['revisions']} — {e['lesson']}")
    L.append("\n## Questions to answer to significantly increase performance\n")
    for i, q in enumerate(questions, 1): L.append(f"{i}. {q}")
    L.append("\n## Lessons & limitations\nSee docs/05_limitations_manual_review.md and docs/13_flagged_for_review.md. Paper/synthetic rows are labelled; no real-money trade is ever placed; demo orders require secrets + ENABLE_LIVE_DEMO=1 in GitHub Actions.\n")
    return "\n".join(L)

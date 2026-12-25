"""Reporting + self-improvement loop (logical: reporting.py).

Generates the TRADE ANALYSIS & STRATEGY RESEARCH report (main focus),
rankings, open questions, suggestions/changes, time-price study, daily
parlays, and weather research note. Self-improvement: settled-trade ROI /
log-loss by strategy & event type feeds SUGGESTIONS; strategies with
negative settled ROI over >=10 trades are flagged QUARANTINE-RECOMMENDED
(removal candidate), positive ones PROMOTE-RECOMMENDED. Nothing is silently
deleted — changes are logged for human/agent review.
"""
from __future__ import annotations
import math, statistics
from datetime import datetime, timezone
from pathlib import Path
try:
    from . import sh8b3f2a9c_0b133c93_config as cfg
    from . import sh8b3f2a9c_904d1cbe_strategies as strat
except ImportError:
    import sh8b3f2a9c_0b133c93_config as cfg
    import sh8b3f2a9c_904d1cbe_strategies as strat

def _corr(xs, ys):
    if len(xs) < 3: return None
    try: return round(statistics.correlation(xs, ys), 3)
    except Exception: return None

def summarize_trades(trades: list[dict]) -> dict:
    settled = [t for t in trades if t.get("outcome") in ("won", "lost")]
    placed = [t for t in trades if t.get("status") == "placed_demo_or_paper"]
    by_strategy, by_league = {}, {}
    for t in settled:
        for k, d in (("strategy", by_strategy), ("league", by_league)):
            key = t.get(k, "?")
            r = d.setdefault(key, {"n": 0, "wins": 0, "pnl": 0.0, "stake": 0.0})
            r["n"] += 1; r["wins"] += 1 if t["outcome"] == "won" else 0
            r["pnl"] += t.get("pnl_usd") or 0.0; r["stake"] += t.get("risk_usd") or 0.0
    for d in (by_strategy, by_league):
        for v in d.values():
            v["win_rate"] = round(v["wins"]/v["n"], 3) if v["n"] else None
            v["roi"] = round(v["pnl"]/v["stake"], 4) if v["stake"] else None
    total_pnl = sum(t.get("pnl_usd") or 0 for t in settled)
    total_stake = sum(t.get("risk_usd") or 0 for t in settled)
    return {"n_placed": len(placed), "n_settled": len(settled), "n_rejected": sum(1 for t in trades if t.get("status")=="rejected_no_trade"),
            "total_pnl_usd": round(total_pnl, 2), "total_stake_usd": round(total_stake, 2),
            "overall_roi": round(total_pnl/total_stake, 4) if total_stake else None,
            "by_strategy": by_strategy, "by_league": by_league,
            "corr_pmodel_outcome": _corr([t["p_model"] for t in settled], [1 if t["outcome"]=="won" else 0 for t in settled]) if settled else None}

def suggestions(summary: dict, candidates: list[dict]) -> list[dict]:
    out = []
    for strat_id, r in summary["by_strategy"].items():
        if r["n"] >= 10 and (r["roi"] or 0) < 0:
            out.append({"id": f"SUG-{strat_id}-quarantine", "action": "QUARANTINE-RECOMMENDED (remove low performer)",
                        "evidence": f"{strat_id}: n={r['n']} ROI={r['roi']}", "status": "proposed — requires settled n>=10; not auto-applied"})
        elif r["n"] >= 10 and (r["roi"] or 0) > 0:
            out.append({"id": f"SUG-{strat_id}-promote", "action": "PROMOTE-RECOMMENDED (scale within 1-unit caps)",
                        "evidence": f"{strat_id}: n={r['n']} ROI={r['roi']}", "status": "proposed"})
    dis = [c.get("disagreement_headline") for c in candidates if c.get("disagreement_headline") is not None]
    if dis and statistics.mean(dis) > 0.12:
        out.append({"id": "SUG-disagreement", "action": "Investigate estimator disagreement drivers (rest/injury/market prior weight)",
                    "evidence": f"mean disagreement {statistics.mean(dis):.3f} across candidates", "status": "proposed"})
    if summary["n_settled"] < 20:
        out.append({"id": "SUG-collect-settlements", "action": "Collect more settled trades before tuning thresholds (avoid overfitting thin samples)",
                    "evidence": f"settled n={summary['n_settled']}", "status": "active"})
    out.append({"id": "SUG-oos-logloss-weight", "action": "Re-estimate market-prior weight w from out-of-sample log-loss weekly; publish w and both log-losses",
                "evidence": "G09/market-prior design", "status": "active"})
    return out

OPEN_QUESTIONS = [
    ("Q1", "Does estimator disagreement predict losses out-of-sample? (headline confidence validation)",
     "Settled trades: regress outcome on disagreement bucket; report log-loss by bucket weekly."),
    ("Q2", "What is measured rho for same-game player-prop parlays vs assumed 0.30?",
     "Joint hit rates from settled prop legs in same game; replace default rho with measured."),
    ("Q3", "How much do 1-hour >=$0.10 sharp moves predict settlement vs merely reflect news?",
     "Time-price series + sourced news timestamps around sharp moves; event-study around move time."),
    ("Q4", "Does pinning home-court to measured home-win rate beat free-fitted home edge OOS?",
     "Compare log-loss of pinned vs free edge on rolling settled history."),
    ("Q5", "Do injuries swing same-game win probability within games as scenario model predicts?",
     "In-game win prob before/after injury announcements (injury-time vs price-time alignment)."),
    ("Q6", "Weather: do forecast REVISIONS move Kalshi prices more than forecast levels?",
     "Align NWS forecast issuance/revision timestamps with candlestick price changes."),
    ("Q7", "Is quarter-Kelly x10 capped at 3 units well calibrated vs flat 1 unit?",
     "Compare ROI/drawdown of flat-1u vs scaled sizing on settled paper trades."),
    ("Q8", "Which event types (NBA/NFL/NCAAF/NCAAM/NCAAW/weather/crypto/...) have positive OOS log-loss edge?",
     "Rankings table by event type; retire/quarantine persistent negative buckets."),
    ("Q9", "Does the market-anchored prior (w by OOS log-loss) beat model-only and market-only?",
     "Three-way log-loss race on settled trades."),
    ("Q10", "Are luck-z outliers (|z|>2) mean-reverting enough to fade, or info?",
     "Forward ROI of bets for/against high-|z| teams."),
]

def _md_table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for r in rows:
        lines.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(lines)

def calibration_tables(trades: list[dict]) -> dict:
    """Reliability buckets (predicted p vs observed frequency) and
    disagreement-bucket performance (Q1) from SETTLED trades only."""
    settled = [t for t in (trades or []) if t.get("outcome") in ("won", "lost") and t.get("p_model") is not None]
    def _ll(p, y):
        p = min(max(p, 1e-9), 1 - 1e-9)
        return -(y * math.log(p) + (1 - y) * math.log(1 - p))
    reliability = []
    for i in range(10):
        lo, hi = i / 10, (i + 1) / 10
        rows = [t for t in settled if lo <= t["p_model"] < hi or (i == 9 and t["p_model"] >= 0.9)]
        if rows:
            reliability.append({"bucket": f"{lo:.1f}-{hi:.1f}", "n": len(rows),
                                "mean_p": round(sum(t["p_model"] for t in rows) / len(rows), 3),
                                "observed_freq": round(sum(1 for t in rows if t["outcome"] == "won") / len(rows), 3)})
    disagreement = {}
    for label, fn in (("LOW (<0.05)", lambda d: d < 0.05),
                      ("MEDIUM (0.05-0.12)", lambda d: 0.05 <= d <= 0.12),
                      ("HIGH (>0.12)", lambda d: d > 0.12)):
        rows = [t for t in settled if t.get("disagreement_headline") is not None and fn(t["disagreement_headline"])]
        if rows:
            disagreement[label] = {"n": len(rows),
                                   "win_rate": round(sum(1 for t in rows if t["outcome"] == "won") / len(rows), 3),
                                   "mean_logloss": round(sum(_ll(t["p_model"], 1 if t["outcome"] == "won" else 0) for t in rows) / len(rows), 3)}
    return {"n_settled": len(settled), "reliability": reliability, "disagreement_buckets": disagreement}

def build_reports(*, candidates, trades, summary, parlays, sharp_moves, luck_tables,
                  collection_log, ledger_status, injury_banner, settlement_stamp,
                  docs_dir: Path, generated_at=None):
    docs_dir = Path(docs_dir); docs_dir.mkdir(parents=True, exist_ok=True)
    generated_at = generated_at or datetime.now(timezone.utc).isoformat()
    sug = suggestions(summary, candidates)
    def w(name, text):
        (docs_dir / name).write_text(text, encoding="utf-8"); return name

    # --- main trade analysis report ---
    L = []
    L.append("# TRADE ANALYSIS & STRATEGY RESEARCH REPORT\n")
    L.append(f"_Generated {generated_at}. Demo/paper only — no real-money trades. "
             f"Ledger chain: {'OK' if ledger_status.get('ok') else 'BROKEN'} "
             f"(n={ledger_status.get('n')}, head={str(ledger_status.get('head'))[:16]}…). "
             f"Settlement stamp: {settlement_stamp}_")
    L.append("\n## Injury report banner\n")
    L.append(f"- Revision/retrieval: {injury_banner}")
    L.append("\n## Portfolio performance (Kalshi demo account tracking)\n")
    L.append(f"- Placed (demo/paper): {summary['n_placed']} · Settled: {summary['n_settled']} · Rejected candidates: {summary['n_rejected']}")
    L.append(f"- Settled PnL: ${summary['total_pnl_usd']} on ${summary['total_stake_usd']} staked · ROI: {summary['overall_roi']}")
    L.append(f"- Correlation(model p, outcome) on settled: {summary['corr_pmodel_outcome']}")
    L.append("\n### Performance by strategy\n")
    L.append(_md_table(["Strategy", "n", "win%", "PnL $", "ROI"], 
                       [[k, v["n"], v["win_rate"], round(v["pnl"],2), v["roi"]] for k, v in summary["by_strategy"].items()] or [["—", "no settled trades yet", "", "", ""]]))
    L.append("\n### Performance by league / event type\n")
    L.append(_md_table(["Event type", "n", "win%", "PnL $", "ROI"],
                       [[k, v["n"], v["win_rate"], round(v["pnl"],2), v["roi"]] for k, v in summary["by_league"].items()] or [["—", "no settled trades yet", "", "", ""]]))
    cal = calibration_tables(trades)
    L.append("\n## Calibration & disagreement performance (settled trades only — Q1)\n")
    if cal["n_settled"]:
        L.append("### Reliability: predicted p vs observed frequency\n")
        L.append(_md_table(["Bucket", "n", "Mean p", "Observed freq"],
                           [[b["bucket"], b["n"], b["mean_p"], b["observed_freq"]] for b in cal["reliability"]]))
        L.append("\n### Outcome by estimator-disagreement bucket (headline confidence validation)\n")
        L.append(_md_table(["Disagreement", "n", "Win rate", "Mean log-loss"],
                           [[k, v["n"], v["win_rate"], v["mean_logloss"]] for k, v in cal["disagreement_buckets"].items()]
                           or [["—", "no settled trades carry disagreement yet (stored on new placements)", "", ""]]))
    else:
        L.append(f"_No settled trades yet (n=0) — calibration tables activate automatically as settlements accrue. Disagreement is now stored on every placed trade record for this analysis._")
    L.append("\n## Estimator disagreement = headline confidence (blend underneath)\n")
    L.append(_md_table(["Event", "Elo p(home)", "Stats p(home)", "DISAGREEMENT (headline)", "Blend p(home)", "Market $", "Confidence"],
                       [[c["event"], c.get("p_home_elo"), c.get("p_home_stats"), c.get("disagreement_headline"), c.get("p_model_final"), c.get("price"), c.get("confidence")] for c in candidates] or [["—"]*7]))
    L.append("\n## Every candidate: reasoning for entry, exit, and rejection\n")
    for c in candidates:
        L.append(f"### {c.get('event')} — {c.get('ticker')} ({c.get('strategy')})")
        L.append(f"- Gates: {c['gates']['summary']} · failed: {c['gates']['failed_gates']}")
        for g in c["gates"]["gates"]:
            L.append(f"  - {g['id']} {g['gate']}: {'PASS' if g['passed'] else 'FAIL'} value={g['value']} evidence={g['evidence']} threshold={g['threshold']}")
        L.append(f"- Sizing (1-unit system): {c.get('sizing_1unit')}")
        L.append(f"- Entry reasoning: {c.get('reasoning_entry') or 'n/a'}")
        L.append(f"- Rejection reasoning: {c.get('reasoning_rejected') or 'n/a'}")
        L.append(f"- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).")
        L.append(f"- Rest/travel home: {c.get('rest_home')} · away: {c.get('rest_away')}")
        L.append(f"- Injury adjustment: {c.get('injury_adjustment')}")
        for sc in c.get("injury_scenarios", []) or []:
            L.append(f"- Injury scenario ({sc.get('player')}, {sc.get('status')}, impact {sc.get('impact_pts')} pts): "
                     f"p_home if OUT = {round(sc.get('p_home_if_starter_out') or 0, 4)} (swing {round(sc.get('win_prob_swing') or 0, 4)}); "
                     f"teammate prop-mean multiplier {sc.get('prop_mean_multiplier_teammates')}")
    L.append("\n## Placed trades (full detail)\n")
    if trades:
        L.append(_md_table(["Time (s-precise UTC)", "Ticker", "Side", "Price $", "Contracts", "Units", "Model p", "EV $", "Outcome", "PnL $", "ROI"],
                           [[t.get("timestamp_utc"), t.get("ticker"), t.get("side"), t.get("price"), t.get("contracts"), t.get("units"), t.get("p_model"), t.get("ev_per_contract"), t.get("outcome"), t.get("pnl_usd"), t.get("roi")] for t in trades]))
        for t in trades:
            L.append(f"\n- **{t.get('ticker')}**: entry — {t.get('entry_reasoning','')}\n  exit — {t.get('exit_reasoning') or t.get('exit_reasoning_planned','')} {t.get('final_score','')}")
    else:
        L.append("_No trades placed this run (see rejected candidates above — rejection is a logged decision, not a gap)._")
    L.append("\n## Best-performing trades ranking\n")
    ranked = sorted([t for t in trades if t.get("pnl_usd") is not None], key=lambda t: t["pnl_usd"], reverse=True)
    L.append(_md_table(["Rank", "Ticker", "Event type", "PnL $", "ROI", "Outcome"],
                       [[i+1, t.get("ticker"), t.get("league"), t.get("pnl_usd"), t.get("roi"), t.get("outcome")] for i, t in enumerate(ranked)] or [["—", "no settled trades yet", "", "", "", ""]]))
    L.append("\n## Parlay pricing: correlated (rho) vs naive product\n")
    for p in parlays:
        L.append(f"- {p.get('name')}: legs={p.get('legs')} rho={p.get('pricing',{}).get('rho')} "
                 f"correlated p={p.get('pricing',{}).get('p_correlated')} (fair ${p.get('pricing',{}).get('fair_price_correlated')}) "
                 f"vs naive product p={p.get('pricing',{}).get('p_naive_product')} — correlated price printed, never withheld.")
    L.append("\n## Sharp moves (>= $0.10) & possible news links\n")
    if sharp_moves:
        for m in sharp_moves:
            L.append(f"- {m.get('ticker')}: ${m.get('from_price')} → ${m.get('to_price')} ({m.get('change')}) "
                     f"[{m.get('from_ts')}..{m.get('to_ts')}] news search: {m.get('news_search_url')}")
    else:
        L.append("- No >=$0.10 moves detected in collected candlestick windows this run (see TIME_PRICE report).")
    L.append("\n## Luck z-scores (refuse to lean on teams outside noise band)\n")
    for league, tab in (luck_tables or {}).items():
        rows = [[t, v.get("n"), v.get("wins"), round(v.get("exp_wins",0),2), round(v.get("luck_z",0),2), v.get("outside_noise_band")] for t, v in sorted(tab.items())]
        L.append(f"### {league}\n" + _md_table(["Team", "n", "W", "ExpW", "luck z", "|z|>2?"], rows))
    L.append("\n## Lessons learned & strategy testing\n")
    L.append("- Gates that most often block: see failed-gate counts in candidates above; G03/G09 block early runs by design (fixture data / no settled history) — that is the system working, not failing.")
    L.append("- Out-of-sample discipline: thresholds may only change via a NEW pre-registration version (hash-freeze), never mid-sample tweaks.")
    L.append("- Weather markets get special attention in WEATHER_MARKET_RESEARCH (forecast vs actual vs revision).")
    L.append("\n## Collection log (provenance + failures — work continued past each failure)\n")
    for c in collection_log:
        L.append(f"- {c.get('label')}: ok={c.get('ok')} at {c.get('retrieved_at')} {c.get('source_url','')} {c.get('error','')}".strip())
    w("sh8b3f2a9c_c145c342_TRADE_ANALYSIS_STRATEGY_RESEARCH.md", "\n".join(L) + "\n")

    # rankings doc
    R = ["# RANKINGS — best trades & event types\n",
         _md_table(["Rank", "Ticker", "Event type", "PnL $", "ROI"], [[i+1, t.get("ticker"), t.get("league"), t.get("pnl_usd"), t.get("roi")] for i, t in enumerate(ranked)] or [["—", "no settled trades yet", "", "", ""]]),
         "\n## By strategy\n", _md_table(["Strategy", "n", "win%", "ROI"], [[k, v["n"], v["win_rate"], v["roi"]] for k, v in summary["by_strategy"].items()] or [["—", "no settled", "", ""]]),
         "\n## By event type / league\n", _md_table(["Event type", "n", "win%", "ROI"], [[k, v["n"], v["win_rate"], v["roi"]] for k, v in summary["by_league"].items()] or [["—", "no settled", "", ""]])]
    w("sh8b3f2a9c_7dcfd105_RANKINGS.md", "\n".join(R) + "\n")

    Q = ["# OPEN QUESTIONS — answering these significantly increases performance\n"]
    for qid, q, how in OPEN_QUESTIONS:
        Q.append(f"## {qid}: {q}\n- How to answer: {how}\n- Status: open (tracked each run in TRADE ANALYSIS report).")
    w("sh8b3f2a9c_12725925_OPEN_QUESTIONS.md", "\n".join(Q) + "\n")

    S = ["# SUGGESTIONS & CHANGES LOG (self-improvement)\n",
         "_Removal of low performers and promotion of high performers are PROPOSED here with evidence; applied only via new pre-registration versions._\n"]
    for s in sug:
        S.append(f"## {s['id']}: {s['action']}\n- Evidence: {s['evidence']}\n- Status: {s['status']}")
    S.append("\n## Change log\n- 2026-12-25: initial system (two estimators, disagreement headline, 10 gates @75%, 1-unit sizing, hash-chained ledger, copula parlay pricing, projection/bet dashboard split).")
    S.append("- 2026-12-25 phase-2: Kalshi WS client (signed handshake, ticker/trade/orderbook/lifecycle); lightweight live poll with once-only resolution tracking until yes/no; results backfill/history file; official 3-page NBA stats re-cut parser feeding estimator B; sourced OSM arena coordinates; demo portfolio snapshots; daily slate report (price USD + epoch seconds); time-price analytics (autocorrelation, realized vol, drawdown). Evidence: unit tests + local pipeline run; live WS/stats verification pending first Actions run with secrets (see LIMITATIONS).")
    w("sh8b3f2a9c_396e9e52_SUGGESTIONS_AND_CHANGES.md", "\n".join(S) + "\n")
    return {"suggestions": sug}

PROP_KEYWORDS = ("points", "rebounds", "assists", "passing", "rushing", "receiving",
                 "yards", "touchdown", "threes", "steals", "blocks", "sacks", "receptions")

def build_daily_slate_report(*, games, markets, prop_rows, team_inputs, collection_log,
                             docs_dir: Path, retrieved_epoch=None, generated_at=None, standings=None):
    """Daily slate: ESPN schedule/games + Kalshi full-game and prop-like markets
    with price USD and observation time in epoch seconds. Coverage limits are
    stated in the doc (series discovery + keyword filter), never implied complete."""
    from datetime import datetime, timezone
    docs_dir = Path(docs_dir); docs_dir.mkdir(parents=True, exist_ok=True)
    generated_at = generated_at or datetime.now(timezone.utc).isoformat()
    retrieved_epoch = retrieved_epoch if retrieved_epoch is not None else int(datetime.now(timezone.utc).timestamp())
    L = [f"# DAILY SLATE REPORT — {generated_at[:10]}\n",
         f"_Generated {generated_at}. Market observations at epoch seconds "
         f"{retrieved_epoch} (Kalshi demo public poll). Prices in USD._\n"]
    L.append("## ESPN schedule / games (official-scoreboard adapter; source per game)\n")
    L.append(_md_table(["League", "Date", "Start UTC", "Game", "Status", "Venue", "Source"],
                       [[g.get("league"), g.get("date"), g.get("start_utc") or g.get("date"), f"{g.get('away')} @ {g.get('home')}",
                         g.get("status"), g.get("venue"), g.get("source_url", "")] for g in (games or [])]
                       or [["—", "no games collected this run (see collection log below)", "", "", "", "", ""]]))
    def _mrow(m):
        return [m.get("ticker"), m.get("title"), m.get("status"),
                m.get("yes_bid_dollars"), m.get("yes_ask_dollars"), m.get("last_price_dollars"),
                m.get("volume_24h_fp"), retrieved_epoch]
    L.append("\n## Kalshi full-game / event markets (demo public poll)\n")
    L.append(_md_table(["Ticker", "Title", "Status", "Yes bid $", "Yes ask $", "Last $", "Vol 24h", "Obs epoch s"],
                       [_mrow(m) for m in (markets or [])] or [["—", "no markets collected (egress/secrets; Actions collects live)", "", "", "", "", "", retrieved_epoch]]))
    prop_markets = [m for m in (markets or []) if any(k in (m.get("title") or "").lower() or k in (m.get("ticker") or "").lower() for k in PROP_KEYWORDS)]
    L.append("\n## Kalshi player-prop-like markets (keyword filter — discovery, not exhaustive)\n")
    L.append(_md_table(["Ticker", "Title", "Yes bid $", "Yes ask $", "Last $", "Obs epoch s"],
                       [[m.get("ticker"), m.get("title"), m.get("yes_bid_dollars"), m.get("yes_ask_dollars"), m.get("last_price_dollars"), retrieved_epoch] for m in prop_markets]
                       or [["—", "none matched keyword filter this poll", "", "", "", retrieved_epoch]]))
    L.append("\n## Audited player-prop simulations (Normal vs empirical last-10)\n")
    L.append(_md_table(["Player", "Prop", "Line", "P(over) Normal", "P(over) last-10", "Cleared 9/10?", "Synthetic fixture?"],
                       [[p.get("player"), p.get("prop"), p.get("line"), p.get("p_over_normal"), p.get("p_over_empirical_last10"),
                         p.get("cleared_9_of_last_10"), p.get("synthetic")] for p in (prop_rows or [])]
                       or [["—", "no prop inputs this run (live player logs pending; see LIMITATIONS)", "", "", "", "", ""]]))
    L.append("\n## Official team-stat re-cut (traditional / opponent / advanced)\n")
    L.append(_md_table(["Team", "GP", "PF/game", "PA/game", "Base diff", "Pace", "OffRtg", "DefRtg", "Rating diff", "diff_recut (model input)"],
                       [[t.get("team"), t.get("gp"), t.get("pf_game"), t.get("pa_game"), t.get("base_diff"), t.get("pace"),
                         t.get("off_rtg"), t.get("def_rtg"), t.get("rating_diff"), t.get("diff_recut")] for t in (team_inputs or [])]
                       or [["—", "stats pages unreachable this run (403s logged below); estimator B falls back to results pf/pa", "", "", "", "", "", "", "", ""]]))
    L.append("\n## Standings snapshot (ESPN standings adapter)\n")
    for league, rows in (standings or {}).items():
        L.append(f"### {league}\n" + _md_table(["Team", "W", "L", "Win%"],
                   [[r.get("team"), r.get("wins"), r.get("losses"), r.get("win_pct")] for r in rows]
                   or [["—", "no records parsed this run (see log)", "", ""]]))
    if not standings:
        L.append("_No standings collected this run (egress-bound locally; Actions refreshes per slate)._")
    L.append("\n## Collection log\n")
    for c in collection_log or []:
        L.append(f"- {c.get('label')}: ok={c.get('ok')} at {c.get('retrieved_at')} {c.get('source_url','')} {c.get('error','')}".strip())
    path = docs_dir / "sh8b3f2a9c_4850f9b7_DAILY_SLATE_REPORT.md"
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
    return path

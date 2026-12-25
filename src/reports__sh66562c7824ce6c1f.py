"""Report generation: TRADE ANALYSIS & STRATEGY RESEARCH (main focus),
daily player-prop report (price USD + time seconds), rankings, open questions.

UID: reports__sh66562c7824ce6c1f
Honesty rule: paper/dry-run records are labelled PAPER; only records with an
exchange order_id are labelled EXECUTED_DEMO. No record is upgraded silently.
"""
from __future__ import annotations
from self_improve__sh15ba10da3dc3101c import roi_by_group, gate_performance, walk_forward_gate_threshold

def _md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows: out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)

def ranked_trade_tables(trades):
    by_event = roi_by_group(trades, "event_type")
    ev_rows = [[k, v["n"], v["win_rate"], v["roi"], v["profit_usd"]] for k, v in by_event.items()]
    settled = [t for t in trades if t.get("won") is not None]
    def troi(t):
        stake = (t.get("contracts") or 0) * (t.get("price") or 0)
        payout = (t.get("contracts") or 0) * 1.0 if t.get("won") else 0.0
        return ((payout-stake)/stake) if stake else 0.0
    best = sorted(settled, key=lambda t: -troi(t))[:10]
    best_rows = [[t.get("ticker"), t.get("event_type"), t.get("price"), troi(t), "WIN" if t.get("won") else "LOSS"] for t in best]
    worst_rows = [[t.get("ticker"), t.get("event_type"), t.get("price"), round(troi(t),4), "WIN" if t.get("won") else "LOSS"]
                  for t in sorted(settled, key=lambda t: troi(t))[:10]]
    return {"by_event_type": _md_table(["Event type","n","Win rate","ROI","Profit USD"], ev_rows),
            "best_trades": _md_table(["Ticker","Type","Entry USD","ROI","Result"], best_rows),
            "worst_trades": _md_table(["Ticker","Type","Entry USD","ROI","Result"], worst_rows),
            "by_event": by_event}

def open_questions(trades, gate_stats):
    qs = [
        "Does estimator disagreement predict losses better than gate pass-rate alone? (needs >=100 settled demo trades)",
        "What is the measured rho between same-game player-prop legs, and does copula pricing beat naive-product pricing OOS?",
        "How many seconds after an NWS forecast revision does the Kalshi weather price reach its new level (reaction latency)?",
        "Is the 75% gate threshold optimal OOS, or does walk-forward evidence favour 70%/80%?",
        "Does pinning HCA to the measured home-win rate beat freely-fitted HCA out-of-sample (log-loss)?",
        "How large is the weather forecast-error sd by city/season, and does calibrating it improve weather-contract log-loss vs market?",
        "Do back-to-back / 3-in-4 / travel-distance adjustments improve estimator B log-loss, or are they already in the market price?",
        "Which injury-status changes (OUT->DOUBTFUL etc.) move prices >=$0.10, and how fast?",
        "For NFL/NCAAF, does player-prop empirical hit-rate (last-10) beat the normal-model probability OOS?",
        "Are sharp >=$0.10 jumps followed by reversal or continuation in the next hour? (price-time momentum vs overreaction)",
    ]
    # data-driven additions
    for gid, s in (gate_stats or {}).items():
        if s.get("pass_n", 0) < 30:
            qs.append(f"{gid}: only n={s.get('pass_n')} PASS observations — precision estimate is unreliable; collect more demo data before trusting it.")
    return qs

def trade_analysis_report(trades, rejected, generated_at, limitations_ref="docs/limitations_and_flagged_review__sh511671696d86147b.md"):
    tables = ranked_trade_tables(trades)
    gp = gate_performance(trades)
    qs = open_questions(trades, gp)
    n_exec = sum(1 for t in trades if t.get("execution") == "EXECUTED_DEMO")
    n_paper = len(trades) - n_exec
    L = []
    L.append("# TRADE ANALYSIS & STRATEGY RESEARCH REPORT")
    L.append(f"\nGenerated: {generated_at}  |  Trades in audit log: {len(trades)} (EXECUTED_DEMO={n_exec}, PAPER/dry-run={n_paper})  |  Rejected/no-trade evaluations: {len(rejected)}")
    L.append("\n> DEMO ONLY. Paper records are simulations, never presented as executed trades. Limitations & unverified items: " + limitations_ref)
    L.append("\n## 1. Rankings — best/worst trades and event types (simple tables)")
    L.append("\n### Roi by event type\n" + tables["by_event_type"])
    L.append("\n### Best settled trades by ROI\n" + tables["best_trades"])
    L.append("\n### Worst settled trades by ROI\n" + tables["worst_trades"])
    L.append("\n## 2. Validation-gate performance (out-of-sample)")
    L.append(_md_table(["Gate","PASS n","PASS precision","FAIL n","FAIL win rate","Lift"],
        [[gid, s["pass_n"], s["pass_precision"], s["fail_n"],
          (round(s["fail_wins"]/s["fail_n"],4) if s["fail_n"] else None),
          round((s["pass_precision"] or 0)-(s["fail_wins"]/s["fail_n"] if s["fail_n"] else 0),4)] for gid, s in sorted(gp.items())] or [["—","0","—","0","—","No settled trades yet"]]))
    wf = walk_forward_gate_threshold(trades)
    L.append(f"\nWalk-forward threshold check: `{wf}`")
    L.append("\n## 3. Every trade — reasoning (entries, exits, accept/reject)")
    if not trades and not rejected:
        L.append("\n_No evaluations recorded yet in this run. The pipeline writes one audit record per evaluated opportunity (accepted OR rejected) to data/processed/audit_log__*.jsonl._")
    for i, t in enumerate(trades):
        L.append(f"\n### Trade {i+1}: {t.get('ticker')} ({t.get('event_type')}) — {t.get('execution','PAPER')}")
        for k in ("side","price","p_a","p_b","disagreement","blended_p","market_p","units","contracts",
                  "gate_pass_rate","threshold","won","roi","event_start","signal_key","client_order_id","order_id"):
            if k in t: L.append(f"- **{k}**: {t[k]}")
        L.append(f"- **Reasoning**: {t.get('reasoning','—')}")
        if t.get("gates"):
            L.append("- **Gates**: " + "; ".join(f"{g['id']}={g['status']}" for g in t["gates"]))
        if t.get("exit_reasoning"): L.append(f"- **Exit reasoning**: {t['exit_reasoning']}")
    L.append("\n## 4. Rejected opportunities — why we did NOT trade (kept for strategy testing)")
    for i, r in enumerate(rejected[:50]):
        L.append(f"\n{i+1}. **{r.get('ticker')}** ({r.get('event_type')}) price={r.get('price')} — {r.get('reasoning','—')}")
        if r.get("gates"): L.append("   Gates: " + "; ".join(f"{g['id']}={g['status']}" for g in r["gates"]))
    if len(rejected) > 50: L.append(f"\n_…and {len(rejected)-50} more rejected evaluations in the audit log._")
    L.append("\n## 5. Correlations & lessons learned")
    L.append("- Gate lift table (§2) is the primary correlation evidence: gates with PASS precision barely above FAIL win-rate add no information and are flagged by the self-improvement engine.")
    L.append("- Estimator disagreement vs outcome, rest/travel vs margin residual, and weather-revision latency are tracked in the price-time archive; see open questions.")
    L.append("\n## 6. Questions to answer to significantly increase performance")
    for q in qs: L.append(f"- {q}")
    L.append("\n## 7. Limitations")
    L.append(f"- See {limitations_ref} (tool limits, unverified endpoints/fees, demo-liquidity caveats). Flagged items do not block publication but block *staking* confidence until resolved.")
    return "\n".join(L) + "\n"

def daily_props_report(props_rows, generated_at):
    """props_rows: [{league, player, team, prop, line, model_p_over, market_price_usd (or None),
    seconds_since_open, event_start}] — price in USD and time in seconds are mandatory columns."""
    L = [f"# DAILY PLAYER PROPS & FULL-GAME MARKETS — {generated_at}",
         "\nPrice = USD per contract (Kalshi demo where available; `—` = no tradable demo price yet). Time = seconds since market open (or since creation) at retrieval.",
         "\n" + _md_table(["League","Player / Market","Prop / Line","Model P(over/win)","Market price USD","Seconds since open","Event start"],
             [[r.get("league"), r.get("player") or r.get("market"), r.get("prop","—"),
               r.get("model_p_over"), (r.get("market_price_usd") if r.get("market_price_usd") not in (None,0,0.0) else "—"),
               r.get("seconds_since_open"), r.get("event_start","—")] for r in props_rows] or [["—","No rows","—","—","—","—","—"]])]
    return "\n".join(L) + "\n"

def parlay_report(parlays):
    L = ["# DAILY PARLAYS — players clearing the line in 9+ of last 10 games",
         "\nEach parlay shows BOTH the naive independence product and the measured-rho Gaussian-copula fair price."]
    for p in parlays:
        legs = "; ".join(f"{l['label']} (p={l['p_hit']:.3f})" for l in p["legs"])
        L.append(f"\n- Legs: {legs}\n  - rho={p['rho']} ({p['rho_source']}) | naive product={p['naive_product_p']} | **copula fair p={p['correlated_p']}** | adjustment={p['correlation_adjustment']}")
    return "\n".join(L) + "\n"

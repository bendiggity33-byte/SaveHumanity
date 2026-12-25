"""TRADE ANALYSIS & STRATEGY RESEARCH report builder.

One report per cycle (and a daily rollup): every placed demo trade AND every
rejected consideration with full gate reasoning, entry/exit logic, market
conditions, profitability/ROI, correlations, lessons, ranking tables (best
trades overall + by event type), weather-lane findings, self-improvement
suggestions, an auto-generated questions list, and the limitations summary.
Numbers come only from the run state/ledger - nothing is invented here.
"""
import collections


def _roi(trade):
    if trade.get("status") != "settled" or not trade.get("entry_price_usd"):
        return None
    cost = trade["contracts"] * trade["entry_price_usd"]
    payout = trade["contracts"] * trade.get("payout_per_contract_usd", 0.0)
    return round((payout - cost) / cost, 4) if cost else None


def ranking_tables(trades):
    settled = [t for t in trades if t.get("status") == "settled"]
    for t in settled:
        t["_roi"] = _roi(t)
    best = sorted([t for t in settled if t["_roi"] is not None], key=lambda x: -x["_roi"])
    by_type = collections.defaultdict(list)
    for t in settled:
        if t.get("_roi") is not None:
            by_type[t.get("event_type", "?")].append(t["_roi"])
    type_rows = sorted(
        ((k, len(v), round(sum(v) / len(v), 4)) for k, v in by_type.items()),
        key=lambda r: -r[2])
    return best, type_rows


def generate_questions(state) -> list[str]:
    q = []
    trades, gates = state.get("trades", []), state.get("gate_stats", {})
    settled = [t for t in trades if t.get("status") == "settled"]
    if len(settled) < 20:
        q.append(f"Only {len(settled)} settled trades - collect >=20 settled, independent signals "
                 "before trusting any ROI ranking (current rankings are directional only).")
    for gate, stats in sorted(gates.items(), key=lambda kv: -(kv[1].get("fail", 0))):
        if stats.get("fail", 0) >= 3:
            q.append(f"Gate {gate} failed {stats['fail']}x (passed {stats.get('pass',0)}x): is the "
                     f"threshold calibrated, or is the signal structurally blocked by this gate?")
    dis = [t for t in settled if t.get("disagreement") is not None]
    if dis:
        hi = [t for t in dis if t["disagreement"] > 0.12]
        q.append(f"{len(hi)} settled trades had estimator disagreement >0.12: did the high-disagreement "
                 "cohort underperform? If yes, tighten G3; if no, revisit the ceiling.")
    q.append("Is the measured home-win rate per league drifting from the pinned prior? "
             "Recompute HA from the trailing 2 seasons each month.")
    q.append("What share of >=$0.10 jumps had an identifiable news cause within 1h? "
             "Unattributed jumps may indicate stale quotes - check spread/liquidity at jump time.")
    q.append("Weather lane: does contract price react to forecast REVISIONS more than to the "
             "forecast level? That decides whether revision velocity belongs in the signal.")
    q.append("Perp/forex-style lanes: what is the half-life of the price-vs-time trend edge? "
             "Set the holding/exit rule from the measured half-life, not a fixed window.")
    q.append("Correlation check: are same-game legs (props parlays) rho-adjusted enough? "
             "Compare realized parlay hit rate vs rho-adjusted price monthly.")
    return q


def build_report(state) -> str:
    trades = state.get("trades", [])
    best, type_rows = ranking_tables(trades)
    L = [f"# TRADE ANALYSIS & STRATEGY RESEARCH REPORT — {state.get('generated_at','')}",
         "", f"**Mode:** Kalshi DEMO only. **Run id:** `{state.get('run_id','')}`  ",
         f"**Data provenance:** {state.get('provenance_note','')}  ",
         f"**Trades placed (verified, demo):** {sum(1 for t in trades if t.get('status')=='placed')} · "
         f"**settled:** {sum(1 for t in trades if t.get('status')=='settled')} · "
         f"**considered & rejected/blocked:** {state.get('rejections',0)}", "",
         "## Ranking — best performing settled trades", "",
         "| rank | ticker/event | type | entry | contracts | payout/contract | ROI | disagreement |",
         "|---:|---|---|---:|---:|---:|---:|---:|"]
    for i, t in enumerate(best[:15], 1):
        L.append(f"| {i} | {t.get('event')} | {t.get('event_type')} | ${t.get('entry_price_usd')} | "
                 f"{t.get('contracts')} | ${t.get('payout_per_contract_usd')} | {t.get('_roi'):+.2%} | {t.get('disagreement')} |")
    if not best:
        L.append("| — | no settled trades yet | — | — | — | — | — | — |")
    L += ["", "## Ranking — by event type (mean ROI)", "",
          "| event type | settled n | mean ROI |", "|---|---:|---:|"]
    for k, n, r in type_rows:
        L.append(f"| {k} | {n} | {r:+.2%} |")
    if not type_rows:
        L.append("| — | 0 | — |")
    L += ["", "## Every trade & consideration (entry/exit reasoning)", ""]
    for t in trades:
        L += [f"### {t.get('event')} — `{t.get('status')}`",
              f"- **Entry reasoning:** {t.get('entry_reasoning','')}",
              f"- **Exit/settlement:** {t.get('exit_reasoning','not settled yet')}",
              f"- **Gates:** {t.get('gate_summary','')}  ",
              f"- **Sizing:** {t.get('sizing','')}  ",
              f"- **Market conditions at entry:** {t.get('market_conditions','')}  ",
              f"- **Client order id:** `{t.get('client_order_id','')}` · **Order id:** `{t.get('order_id','—')}`", ""]
    L += ["## Validation-gate statistics", "",
          "| gate | pass | fail | na |", "|---|---:|---:|---:|"]
    for g, s in sorted(state.get("gate_stats", {}).items()):
        L.append(f"| {g} | {s.get('pass',0)} | {s.get('fail',0)} | {s.get('na',0)} |")
    L += ["", "## Weather lane", "", state.get("weather_summary", "No weather analysis this cycle."), "",
          "## Price-as-function-of-time & >=$0.10 jump alerts", ""]
    for a in state.get("jump_alerts", [])[-20:]:
        L.append(f"- `{a['ticker']}` ${a['prev_price_usd']} → ${a['new_price_usd']} "
                 f"(Δ {a['delta_usd']:+.2f}) links: {a.get('news_links') or 'none found (logged)'}")
    if not state.get("jump_alerts"):
        L.append("- No >=$0.10 jumps detected this cycle.")
    L += ["", "## Daily player-prop parlay (9-of-10 rule)", "", state.get("parlay_summary", "No parlay legs qualified / logs unavailable this cycle (reason logged)."), "",
          "## Self-improvement suggestions & changes", ""]
    for s in state.get("suggestions", []):
        L.append(f"- {s}")
    if not state.get("suggestions"):
        L.append("- No strategy change warranted yet (insufficient settled sample).")
    L += ["", "## Questions to answer to significantly increase performance", ""]
    for i, qtxt in enumerate(generate_questions(state), 1):
        L.append(f"{i}. {qtxt}")
    L += ["", "## Limitations (manual review)", "", state.get("limitations_summary", "See LIMITATIONS log in repo root."), "",
          "## Lessons learned (auto)", ""]
    for lesson in state.get("lessons", []) or ["No settled lesson yet; lessons are written only from verified settlements."]:
        L.append(f"- {lesson}")
    return "\n".join(L) + "\n"

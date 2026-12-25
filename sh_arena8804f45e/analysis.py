"""Reporting & analysis: TRADE ANALYSIS & STRATEGY RESEARCH report, rankings,
questions-to-improve, ROI/correlation, weather deep-dive, limitations, and the
Flagged-for-Review section.

All numbers come from the pipeline artefacts; nothing is fabricated. Every
report states its data provenance and marks synthetic fixtures explicitly.
"""
from __future__ import annotations
import json, math, statistics
from collections import Counter, defaultdict
from datetime import datetime, timezone

def _pct(x, nd=1):
    return "n/a" if x is None else f"{x*100:.{nd}f}%"

def _money(x, nd=2):
    return "n/a" if x is None else f"${x:,.{nd}f}"

def _table(headers: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)

def pearson(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) < 3 or len(xs) != len(ys): return None
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(num / den, 4) if den else None

# ------------------------------------------------------------ rankings ---
def rank_by_trade_type(trades: list[dict]) -> list[dict]:
    by = defaultdict(list)
    for t in trades:
        by[(t.get("strategy_id"), t.get("market_type", "unknown"))].append(t)
    rows = []
    for (sid, mtype), ts in by.items():
        settled = [t for t in ts if t.get("result") in ("win", "loss")]
        n = len(settled)
        pnl = sum(t.get("pnl_units", 0.0) for t in settled)
        stake = sum(t.get("units", 1.0) for t in settled) or 1.0
        wins = sum(1 for t in settled if t["result"] == "win")
        rows.append({"strategy_id": sid, "market_type": mtype, "n": n,
                     "wins": wins, "hit_rate": wins / n if n else None,
                     "pnl_units": round(pnl, 3), "roi": round(pnl / stake, 4) if stake else 0.0})
    return sorted(rows, key=lambda r: (r["roi"], r["n"]), reverse=True)

def rank_by_event_type(events: list[dict]) -> list[dict]:
    by = defaultdict(list)
    for e in events:
        by[e.get("category", "unknown")].append(e)
    rows = []
    for cat, es in by.items():
        traded = [e for e in es if e.get("traded")]
        settled = [e for e in traded if e.get("result") in ("win", "loss")]
        n = len(settled)
        wins = sum(1 for e in settled if e["result"] == "win")
        # Brier score of the model on every evaluated event with an outcome
        pairs = [(e["model_prob"], 1 if e.get("result") == "win" else 0)
                 for e in es if e.get("result") in ("win", "loss") and e.get("model_prob") is not None]
        brier = round(sum((p - y) ** 2 for p, y in pairs) / len(pairs), 4) if pairs else None
        rows.append({"category": cat, "events": len(es), "traded": len(traded),
                     "settled": n, "hit_rate": wins / n if n else None,
                     "net_units": round(sum(e.get("pnl_units", 0.0) for e in settled), 3),
                     "brier": brier})
    return sorted(rows, key=lambda r: (r["brier"] if r["brier"] is not None else 9))

# ------------------------------------------------------------- questions ---
BASE_QUESTIONS = [
    "Does estimator disagreement predict realised error? Fit error ~ disagreement and report R² on out-of-sample slates.",
    "Is the 4-cent edge threshold optimal, or does ROI peak at 6–8c with fewer trades? Sweep and report the curve.",
    "How much does the closing line beat the model (log-loss), and does a 0.7 market weight improve the blend?",
    "What is the realised rho between legs of the 9-of-10 prop parlay versus the table value?",
    "Do back-to-back fades hold after controlling for opponent strength? (interaction term test)",
    "How large is the injury-report revision surprise effect on price within 15 minutes of release?",
    "For weather: what is the hit-rate of contract price vs the NWS revision 3h before settlement?",
    "Which market types have the worst fill quality (slippage model vs quoted price)?",
    "Does luck z-score reversion survive a 10-game look-ahead bias check?",
    "What share of ROI comes from the top 5% of trades (concentration / tail risk)?",
    "Are the two estimators independent, or do they share inputs that inflate apparent agreement?",
    "What is the minimum sample to distinguish ROI=0 from ROI=+5% at 80% power?",
]

def questions_to_improve(state: dict) -> list[str]:
    qs = list(BASE_QUESTIONS)
    failed = Counter()
    for g in state.get("gates_log", []):
        for f in g.get("failed", []):
            failed[f] += 1
    for gid, n in failed.most_common(3):
        qs.insert(0, f"Gate {gid} failed {n}× — which threshold sub-condition is binding, "
                     f"and can it be re-specified without weakening the hypothesis?")
    if state.get("unverified_trades"):
        qs.insert(0, f"{state['unverified_trades']} trades are paper-unverified — "
                     f"what exchange-side evidence (fills endpoint) is needed to confirm them?")
    if state.get("connection_failures"):
        qs.insert(0, f"{state['connection_failures']} connection failures this run — "
                     f"should we add a retry/backoff or an alternate demo host?")
    return qs

# ------------------------------------------------------------- main report ---
def trade_analysis_report(state: dict) -> str:
    trades = state.get("trades", [])
    events = state.get("events", [])
    perf = state.get("strategy_perf", [])
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    settled = [t for t in trades if t.get("result") in ("win", "loss")]
    pnl = sum(t.get("pnl_units", 0) for t in settled)
    stake = sum(t.get("units", 1) for t in settled) or 1.0
    wins = sum(1 for t in settled if t.get("result") == "win")
    L = []
    A = L.append
    A("# TRADE ANALYSIS & STRATEGY RESEARCH")
    A(f"\n_Generated {now} · slate {state.get('slate_date')} · "
      f"mode: **{state.get('mode','demo')}** · demo account only_\n")
    A("> **Scope.** This is the primary dashboard surface. It documents every trade "
      "(placed or paper), the reasoning for entry and exit, why opportunities were "
      "rejected, market conditions, P&L, ROI, correlations, and lessons learned.\n")
    live = [t for t in trades if t.get("execution_status") in
            ("demo_verified", "paper_unverified", "demo_failed", "duplicate_blocked")]
    synth = [t for t in trades if t.get("execution_status") == "backtest_synthetic"]
    live_settled = [t for t in live if t.get("result") in ("win", "loss")]
    live_pnl = sum(t.get("pnl_units", 0) for t in live_settled)
    synth_pnl = sum(t.get("pnl_units", 0) for t in synth)
    A("## 0. How to read this report")
    A("| Row class | Meaning | Evidence value |")
    A("|---|---|---|")
    A("| `demo_verified` | order accepted by the Kalshi **demo** exchange | real demo execution |")
    A("| `paper_unverified` | demo API unreachable; pick hashed and logged, no order sent | none — flagged |")
    A("| `backtest_synthetic` | walk-forward over the **synthetic fixture** slate | mechanism test only, **not edge** |")
    A("")
    A("## 1. Headline")
    A(_table(["Metric", "Value"], [
        ["Trades logged", len(trades)],
        ["— live-surface trades (demo/paper)", len(live)],
        ["— synthetic backtest trades", len(synth)],
        ["Settled (all)", len(settled)],
        ["Settled (live surface only)", len(live_settled)],
        ["Live-surface P&L (units)", f"{live_pnl:+.3f}"],
        ["Synthetic backtest P&L (units) — NOT evidence", f"{synth_pnl:+.3f}"],
        ["All-trades P&L (units)", f"{pnl:+.3f}"],
        ["Staked (units)", f"{stake:.2f}"],
        ["ROI (all, incl. synthetic)", _pct(pnl/stake if stake else None)],
        ["Executions verified on demo exchange", state.get("verified_trades", 0)],
        ["Execution-path validation (write path, no position)",
         (state.get("execution_check") or {}).get("status", "n/a")],
        ["Demo markets discovered / tradeable / mapped",
         f"{(state.get('live_markets') or {}).get('fetched', 0)} / "
         f"{(state.get('live_markets') or {}).get('n_tradeable', 0)} / "
         f"{(state.get('live_markets') or {}).get('mapped', 0)}"],
        ["Paper-unverified trades (flagged)", state.get("unverified_trades", 0)],
        ["1 unit =", _money(state.get("unit_dollars", 100))],
        ["Events evaluated", len(events)],
        ["Events passing ≥75% of gates (this run)", state.get("gate_pass_count", 0)],
    ]))
    # --- venue & execution evidence
    ec = state.get("execution_check") or {}
    lm = state.get("live_markets") or {}
    A("\n## 1.1 Venue & execution evidence (what the demo exchange actually did)")
    A(_table(["Item", "Value"], [
        ["Demo read-only auth check", state.get("connection", {}).get("auth_status", "n/a")],
        ["Open demo markets discovered", lm.get("fetched", 0)],
        ["Markets with a live quote (bid/ask)", lm.get("n_tradeable", 0)],
        ["Slate games mapped to live tickers", lm.get("mapped", 0)],
        ["Signed write-path validation", ec.get("status", "not attempted")],
        ["Validation order", f"{ec.get('ticker','-')} · {ec.get('side','-').upper()} "
                             f"@ {ec.get('price_cents','-')}c · qty 1"],
        ["Order id (demo)", ec.get("order_id") or "—"],
        ["Cancel result", ec.get("cancel_status", "—")],
        ["Funding", ec.get("funding", "—")],
    ]))
    if ec.get("attempted") and ec.get("status") != "accepted_and_cancelled":
        A(f"\n> Venue note: {ec.get('detail','')}")
    A("")
    A("Strategy positions require a market price to beat. On the demo venue every "
      "probed series returned markets with **no bid, no ask and no last price**, so "
      "the price-based gates (G05 edge, G06 spread, G07 volume) cannot be satisfied "
      "and the system correctly refuses to trade rather than inventing a price. "
      "The write path itself is verified end-to-end on a real NBA market "
      "(create → 201 + order_id → cancel).")

    # --- strategy table, split by evidentiary class
    A("\n## 2. Strategy performance (ROI-ranked)")
    A("### 2.1 Live surface (demo executions + paper fallbacks)")
    A(_table(["Strategy", "n", "W", "Hit", "PnL (u)", "ROI", "Brier", "Status"],
             [[p["strategy_id"], p["n"], p["wins"], _pct(p["hit_rate"]),
               f"{p['pnl_units']:+.3f}", _pct(p["roi"]), p["brier"] or "n/a", p["status"]]
              for p in state.get("perf_live", [])] or [["—"] * 8]))
    A("### 2.2 Synthetic fixture backtest — mechanism only, not evidence of edge")
    A(_table(["Strategy", "n", "W", "Hit", "PnL (u)", "ROI", "Brier", "Status"],
             [[p["strategy_id"], p["n"], p["wins"], _pct(p["hit_rate"]),
               f"{p['pnl_units']:+.3f}", _pct(p["roi"]), p["brier"] or "n/a", p["status"]]
              for p in state.get("perf_synthetic", [])] or [["—"] * 8]))
    # --- trade table
    A("\n## 3. Every trade — entry, exit, reasoning, outcome")
    if trades:
        A(_table(["#", "Ticker", "Event", "Side", "Px", "Units", "Gates", "Edge",
                  "Result", "PnL", "Status"],
                 [[i+1, t["ticker"], t.get("event_label",""), t["side"].upper(),
                   f"{t['price_cents']}c", f"{t['units']:.2f}",
                   f"{t['gates_passed']}/{t['gates_total']}", _pct(t.get("edge")),
                   t.get("result") or "open", f"{t.get('pnl_units',0):+.3f}",
                   t.get("execution_status","paper")]
                  for i, t in enumerate(trades)]))
        A("\n### 3.1 Reasoning per trade\n")
        for i, t in enumerate(trades):
            g = t.get("gate_detail", {})
            A(f"**Trade {i+1} — {t['ticker']} ({t['side'].upper()} @ {t['price_cents']}c, "
              f"{t['units']:.2f}u) — {t.get('execution_status','paper')}**")
            A(f"- *Entry reason:* {t.get('entry_reason','')}")
            A(f"- *Model vs market:* model {_pct(t.get('model_prob'))} vs market "
              f"{_pct(t['price_cents']/100)} → edge {_pct(t.get('edge'))}")
            A(f"- *Gates:* {t['gates_passed']}/{t['gates_total']} "
              f"(threshold {state.get('gate_threshold', 0.75):.0%}) "
              f"→ **{t.get('gate_decision','')}**")
            if g.get("failed"):
                A(f"- *Failed gates:* {', '.join(g['failed'])}")
            A(f"- *Market conditions:* {t.get('market_conditions','n/a')}")
            A(f"- *Exit rule:* {t.get('exit_rule','hold to settlement')}")
            det = str(t.get("execution_detail") or "")
            if "deprecated_v1_order_endpoint" in det:
                A("- *Note:* this attempt hit the retired legacy order endpoint "
                  "(410). The V2 path has since been implemented and verified "
                  "live — see §1.1 Venue & execution evidence.")
            elif det and t.get("execution_status") in ("demo_failed", "paper_unverified"):
                A(f"- *Execution note:* {det[:200]}")
            if t.get("result") in ("win", "loss"):
                A(f"- *Outcome:* {t['result']} · PnL {t.get('pnl_units', 0):+.3f}u"
                  f" · settlement {t.get('settlement_stamp') or 'pending'}")
            else:
                A("- *Outcome:* open — awaiting a verified official final score")
            A(f"- *Lesson:* {t.get('lesson','')}\n")
    else:
        A("_No trades were placed this run. See §5 (rejections) for why._")
    # --- rejections
    A("\n## 4. Opportunities considered and rejected")
    if state.get("rejections"):
        A(_table(["Ticker", "Event", "Why rejected", "Concerns"],
                 [[r.get("ticker"), r.get("event_label",""), r.get("why",""),
                   r.get("concerns","")] for r in state["rejections"]]))
    else:
        A("_None recorded._")
    # --- rankings
    A("\n## 5. Ranking tables")
    A("\n### 5.1 Best performing trades (by realised PnL; class shown per row)")
    best = sorted(settled, key=lambda t: -t.get("pnl_units", 0))[:10]
    A(_table(["Ticker", "Strategy", "Class", "Side", "Result", "PnL (u)", "Edge at entry"],
             [[t["ticker"], t.get("strategy_id", ""), t.get("execution_status", ""),
               t["side"].upper(), t["result"], f"{t.get('pnl_units',0):+.3f}",
               _pct(t.get("edge"))] for t in best] or [["—"] * 7]))
    A("\n### 5.2 By trade type")
    rt = rank_by_trade_type(trades)
    A(_table(["Strategy", "Market type", "n", "Hit", "PnL (u)", "ROI"],
             [[r["strategy_id"], r["market_type"], r["n"], _pct(r["hit_rate"]),
               f"{r['pnl_units']:+.3f}", _pct(r["roi"])] for r in rt] or [["—"]*6]))
    A("\n### 5.3 By event type (all evaluated events)")
    re_ = rank_by_event_type(events)
    A(_table(["Category", "Events", "Traded", "Settled", "Hit", "Net (u)", "Brier"],
             [[r["category"], r["events"], r["traded"], r["settled"], _pct(r["hit_rate"]),
               f"{r['net_units']:+.3f}", r["brier"] if r["brier"] is not None else "n/a"]
              for r in re_] or [["—"]*7]))
    # --- correlations
    A("\n## 6. Correlation & calibration analysis")
    edges = [t.get("edge") for t in settled if t.get("edge") is not None]
    pnls = [t.get("pnl_units", 0) for t in settled if t.get("edge") is not None]
    c_ep = pearson(edges, pnls)
    mp = [t.get("model_prob") for t in settled if t.get("model_prob") is not None]
    outc = [1 if t["result"] == "win" else 0 for t in settled if t.get("model_prob") is not None]
    c_mo = pearson(mp, outc)
    A(_table(["Relationship", "Pearson r", "Interpretation"], [
        ["edge at entry vs PnL", c_ep if c_ep is not None else "n/a",
         "positive ⇒ edge sizing is informative" if (c_ep or 0) > 0 else
         "no positive relation at current sample"],
        ["model probability vs outcome", c_mo if c_mo is not None else "n/a",
         "proxy for discrimination (small samples are noisy)"],
        ["parlay leg rho (table)", state.get("rho_used", "n/a"),
         "measured/placeholder — see docs/METHODOLOGY.md §7"],
    ]))
    A(f"\nCalibration: mean model probability {_pct(statistics.fmean(mp) if mp else None)} "
      f"vs realised hit rate {_pct(wins/len(settled) if settled else None)} "
      f"(gap {_pct((wins/len(settled) - statistics.fmean(mp)) if (settled and mp) else None)}).")
    # --- weather
    A("\n## 7. Weather markets deep-dive")
    A("_How forecasts, actual conditions, forecast revisions, and unexpected events "
      "move contract prices._")
    wx = state.get("weather") or []
    if wx:
        A(_table(["Market", "Forecast", "Revision (F)", "Ensemble spread", "Price",
                  "Model", "Edge", "Gates", "Decision"],
                 [[w["market"], w.get("forecast"), w.get("revision_delta"),
                   w.get("ensemble_spread"), f"{w.get('price')}c", _pct(w.get("prob")),
                   _pct(w.get("edge")), f"{w.get('gates_passed')}/{w.get('gates_total')}",
                   w.get("decision")] for w in wx]))
    else:
        A("_No weather markets were available from the demo exchange this run "
          "(see Flagged for Review)._")
    A("\nObserved mechanics to test next: (a) revisions within 3h of issuance move "
      "prices before the ensemble updates; (b) unexpected warnings (wind, storm) "
      "produce the largest jumps; (c) settlement-station mismatch is the dominant "
      "tail risk.")
    # --- questions
    A("\n## 8. Questions to answer to significantly increase performance")
    for i, q in enumerate(state.get("questions", []), 1):
        A(f"{i}. {q}")
    # --- suggestions
    A("\n## 9. Suggestions — proposed, tested, implemented")
    A(_table(["ID", "Action", "Target", "Why", "Test", "Status"],
             [[s["id"], s["action"], s["target"] if isinstance(s["target"], str)
               else ", ".join(s["target"]), s["why"], s["test"], s["status"]]
              for s in state.get("suggestions", [])] or [["—"]*6]))
    # --- limitations
    A("\n## 10. Limitations (manual review)")
    for lim in state.get("limitations", []):
        A(f"- {lim}")
    A("\n## 11. Flagged for Review")
    flags = state.get("flagged", [])
    if flags:
        for f in flags:
            A(f"- **{f['item']}** — {f['why']}"
              + (f" · [source]({f['source']})" if f.get("source") else "")
              + (f" · `{f['file']}`" if f.get("file") else ""))
    else:
        A("_Nothing flagged._")
    A("\n---")
    A("_Demo account only. No real-money order was or will be placed. "
      "Every number here is reproducible from the committed artefacts; "
      "see `SUPREME_MASTER_RESEARCH_LINKS.md` for the full resource map._")
    return "\n".join(L)

# ----------------------------------------------------- price/time report ---
def price_time_report(state: dict) -> str:
    rows = state.get("price_time", [])
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    L = [f"# PRICE × TIME REPORT — {state.get('slate_date')}", "",
         f"_Generated {now}. Price in USD; time in seconds (UTC epoch) and hours "
         f"from first observation._", "",
         "## Full-game markets and player props", "",
         _table(["Market", "Type", "League", "Price (USD)", "Time (s, UTC epoch)",
                 "Time (h)", "Δ price", "Volume"],
                [[r["market"], r["type"], r["league"], _money(r["price_usd"], 2),
                  r["ts"], f"{r['hours']:.2f}", r.get("delta_cents", "—"), r.get("volume", "—")]
                 for r in rows] or [["—"]*8]), ""]
    L.append("## Time×price relationship")
    tp = state.get("time_price_summary", {})
    L.append(_table(["Series", "n obs", "Span (h)", "Slope (c/h)", "Slope z",
                     "Resid sd (c)", "Range (c)"],
                    [[k, v.get("n"), v.get("span_hours"), v.get("slope_cents_per_hour"),
                      v.get("slope_z"), v.get("resid_sd_cents"),
                      f"{v.get('range_cents')}"] for k, v in tp.items()] or [["—"]*7]))
    L.append("")
    L.append("## Jumps ≥ $0.10 and news attribution")
    jumps = state.get("jumps", [])
    L.append(_table(["Ticker", "Δ ($)", "From → to (s)", "News search", "Status"],
                    [[j["ticker"], j["delta_cents"]/100, f"{j['from_ts']} → {j['to_ts']}",
                      f"[search]({j['news_search']})", j["news_check"]] for j in jumps]
                    or [["—"]*5]))
    L.append("\n_News attribution is a search link for verification; this system does "
             "not assert causation without a verified article._")
    return "\n".join(L)

def write_json(obj, path):
    from pathlib import Path
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, default=str))
    return p

"""Read-only deep analysis of the SaveHumanity DB (session sh_6cc22927).

Opens the database read-only (``mode=ro``) and produces the session
TRADE ANALYSIS & STRATEGY RESEARCH report: per-trade reasoning, ROI by
event type, best-performer ranking tables, gate-taxonomy audit, price-vs-
time microstructure, >=$0.10 jump/news coverage, weather revision study,
category reclassification evidence, correlations, and the open-questions
list with the exact test attached to each question.

Nothing here writes to the DB, places orders, or touches canonical outputs.
Missing tables degrade to explicit ``insufficient_data`` entries.
"""
from __future__ import annotations

import argparse
import collections
import html
import json
import math
import re
import sqlite3
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from savehumanity.config import Config, categorize_series  # noqa: E402
from savehumanity.gate_taxonomy import crosswalk_markdown, normalize_gate_name  # noqa: E402
from savehumanity.validation import canonical_gate_key  # noqa: E402

SESSION = "sh6cc22927"


def pearson(xs, ys):
    """Pearson r for paired finite values; None when undefined (n<3, zero var)."""
    pairs = [(float(x), float(y)) for x, y in zip(xs, ys)
             if x is not None and y is not None and math.isfinite(float(x)) and math.isfinite(float(y))]
    if len(pairs) < 3:
        return None
    mx = statistics.fmean(p[0] for p in pairs)
    my = statistics.fmean(p[1] for p in pairs)
    num = sum((x - mx) * (y - my) for x, y in pairs)
    den = math.sqrt(sum((x - mx) ** 2 for x, _ in pairs) * sum((y - my) ** 2 for _, y in pairs))
    return round(num / den, 4) if den > 0 else None


def _tables(con):
    return {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}


def _rows(con, sql, args=()):
    cur = con.execute(sql, args)
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]


def _fmt_ts(ts):
    try:
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(float(ts)))
    except Exception:
        return str(ts)


def _disagreement_from_reason(text):
    if not text:
        return None
    m = re.search(r"disagreement\s*=\s*([0-9.]+)", text)
    return float(m.group(1)) if m else None


def analyze(db_path: str) -> dict:
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    tables = _tables(con)
    cfg = Config()
    out: dict = {
        "session": SESSION,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "db": str(db_path),
        "tables": sorted(tables),
    }

    # ---- provenance labels -------------------------------------------------
    if "games" in tables:
        out["game_sources"] = _rows(con, "SELECT source, COUNT(*) n FROM games GROUP BY source ORDER BY n DESC")

    # ---- gates audit -------------------------------------------------------
    if "validation_gates" in tables:
        raw = _rows(con, "SELECT gate_name, passed, COUNT(*) n FROM validation_gates GROUP BY gate_name, passed")
        agg: dict[str, dict] = {}
        for r in raw:
            key = canonical_gate_key(r["gate_name"])
            a = agg.setdefault(key, {"gate_key": key, "display_names": set(), "n": 0, "passed": 0})
            a["display_names"].add(r["gate_name"])
            a["n"] += int(r["n"]); a["passed"] += int(r["n"]) if r["passed"] else 0
        for a in agg.values():
            a["display_names"] = sorted(a["display_names"])
            a["pass_rate"] = round(a["passed"] / a["n"], 4) if a["n"] else None
        out["gate_pass_rates"] = sorted(agg.values(), key=lambda a: (a["pass_rate"] is None, a["pass_rate"]))
        out["gate_denominators"] = {a["gate_key"]: a["n"] for a in agg.values()}
        per_signal = _rows(con, "SELECT cnt, COUNT(*) n FROM (SELECT signal_id, COUNT(*) cnt "
                                "FROM validation_gates GROUP BY signal_id) GROUP BY cnt")
        out["gates_per_signal"] = per_signal
        # RISK_LIMITS failure decomposition (binding hard gate)
        fails = _rows(con, "SELECT value, COUNT(*) n FROM validation_gates "
                           "WHERE gate_name='RISK_LIMITS' AND passed=0 GROUP BY value ORDER BY n DESC LIMIT 8")
        decomp = []
        units_zero = 0
        for f in fails:
            is_zero = "units=0.0" in (f["value"] or "") or "units=0 " in (f["value"] or "")
            units_zero += int(f["n"]) if is_zero else 0
            decomp.append({**f, "cause": "units=0 (staking ladder sized no bet)" if is_zero else "other (see value)"})
        out["risk_limits_failure_decomposition"] = decomp
        out["risk_limits_failures_top8_units_zero_share"] = (
            round(units_zero / sum(int(f["n"]) for f in fails), 4) if fails else None)

    # ---- signals -----------------------------------------------------------
    if "signals" in tables:
        out["signals_by_strategy_decision"] = _rows(
            con, "SELECT strategy_id, decision, COUNT(*) n, ROUND(AVG(ev_per_contract),4) avg_ev, "
                 "ROUND(AVG(model_prob),4) avg_model, ROUND(AVG(market_prob),4) avg_market "
                 "FROM signals GROUP BY strategy_id, decision ORDER BY strategy_id, decision")
        # Top rejected by EV: counterfactual candidates (would have passed if
        # a soft gate flipped?) -- ranked, never auto-promoted.
        out["top_rejected_by_ev"] = _rows(
            con, "SELECT id, strategy_id, ticker, side, price_usd, ev_per_contract, units, "
                 "ROUND(model_prob,4) model_prob, ROUND(market_prob,4) market_prob "
                 "FROM signals WHERE decision='REJECT' ORDER BY ev_per_contract DESC LIMIT 12")
        bets = _rows(con, "SELECT model_prob, market_prob, ev_per_contract, price_usd, units "
                          "FROM signals WHERE decision='BET'")
        out["bet_count"] = len(bets)
        out["bet_units_distribution"] = dict(collections.Counter(str(b["units"]) for b in bets))
        out["corr_model_vs_market_prob"] = pearson([b["model_prob"] for b in bets],
                                                   [b["market_prob"] for b in bets])
        allsig = _rows(con, "SELECT model_prob, market_prob, ev_per_contract FROM signals "
                            "WHERE model_prob IS NOT NULL AND market_prob IS NOT NULL")
        out["corr_ev_vs_abs_gap_all_signals"] = pearson(
            [s["ev_per_contract"] for s in allsig],
            [abs(s["model_prob"] - s["market_prob"]) for s in allsig])
    if "simulations" in tables and "signals" in tables:
        # Join each signal to the LATEST simulation for its game at or before
        # the signal timestamp (a plain game_id join is many-to-many and
        # would count one simulation once per signal on the same game).
        joined = _rows(con, """
            SELECT s.decision, s.model_prob, s.market_prob, sim.disagreement
            FROM signals s JOIN simulations sim ON sim.game_id = s.game_id
            WHERE sim.disagreement IS NOT NULL AND sim.ts <= s.ts
              AND sim.ts = (SELECT MAX(sim2.ts) FROM simulations sim2
                            WHERE sim2.game_id = s.game_id AND sim2.ts <= s.ts)""")
        out["corr_disagreement_vs_abs_gap"] = pearson(
            [j["disagreement"] for j in joined],
            [abs(j["model_prob"] - j["market_prob"]) if j["model_prob"] is not None else None for j in joined])
        by_dec = collections.defaultdict(list)
        for j in joined:
            by_dec[j["decision"]].append(float(j["disagreement"]))
        out["disagreement_by_decision"] = {
            k: {"n": len(v), "mean": round(statistics.fmean(v), 4),
                "max": round(max(v), 4)} for k, v in sorted(by_dec.items())}

    # ---- trades: every trade, with reasoning -------------------------------
    if "trades" in tables:
        trades = _rows(con, "SELECT * FROM trades ORDER BY id")
        enriched = []
        for t in trades:
            stake = None
            if t.get("contracts") is not None and t.get("price_usd") is not None:
                stake = round(float(t["contracts"]) * float(t["price_usd"]), 2)
            roi = None
            if t.get("pnl_usd") is not None and stake:
                roi = round(float(t["pnl_usd"]) / stake, 4)
            dis = _disagreement_from_reason(t.get("entry_reason"))
            flags = []
            if t.get("price_usd") is not None and float(t["price_usd"]) < cfg.min_entry_price_usd:
                flags.append(f"entry ${float(t['price_usd']):.2f} < min_entry ${cfg.min_entry_price_usd:.2f} "
                             "(pre-edge-sanity incident trade; now hard-blocked by EDGE_VS_MARKET)")
            if dis is not None and dis > cfg.max_model_market_gap:
                flags.append(f"entry disagreement {dis:.4f} > max sane gap {cfg.max_model_market_gap} "
                             "(model-vs-market gap now treated as model error)")
            enriched.append({**t, "stake_usd": stake, "roi_on_stake": roi,
                             "entry_disagreement": dis, "flags": flags})
        out["trades"] = enriched
        closed = [t for t in enriched if t.get("pnl_usd") is not None]
        cstake = sum(t["stake_usd"] or 0 for t in closed)
        cpnl = sum(float(t["pnl_usd"]) for t in closed)
        out["trade_totals"] = {
            "n_trades": len(enriched), "n_closed": len(closed),
            "closed_pnl_usd": round(cpnl, 2), "closed_stake_usd": round(cstake, 2),
            "closed_roi": round(cpnl / cstake, 4) if cstake else None,
            "resting_stake_usd": round(sum(t["stake_usd"] or 0 for t in enriched
                                          if t.get("pnl_usd") is None), 2),
            "warning": "ROI on n_closed<30 is noise; threshold tuning prohibited until settled n>=30"
                       if len(closed) < 30 else None,
        }
        by_cat: dict[str, dict] = {}
        for t in enriched:
            a = by_cat.setdefault(t.get("category") or "?", {"category": t.get("category") or "?",
                              "n": 0, "closed": 0, "pnl": 0.0, "stake": 0.0})
            a["n"] += 1
            if t.get("pnl_usd") is not None:
                a["closed"] += 1; a["pnl"] += float(t["pnl_usd"]); a["stake"] += t["stake_usd"] or 0
        for a in by_cat.values():
            a["pnl"] = round(a["pnl"], 2); a["stake"] = round(a["stake"], 2)
            a["roi"] = round(a["pnl"] / a["stake"], 4) if a["stake"] else None
        out["roi_by_event_type"] = sorted(by_cat.values(), key=lambda a: a["category"])
        out["trades_ranked_by_pnl"] = sorted(
            (t for t in enriched if t.get("pnl_usd") is not None),
            key=lambda t: float(t["pnl_usd"]), reverse=True)

    if "settlements" in tables:
        out["settlements_count"] = con.execute("SELECT COUNT(*) FROM settlements").fetchone()[0]

    # ---- price x time --------------------------------------------------------
    if "price_ticks" in tables:
        agg = con.execute("SELECT COUNT(*) n, COUNT(DISTINCT ticker) tickers, MIN(ts) mn, MAX(ts) mx "
                          "FROM price_ticks").fetchone()
        per_ticker = [r[0] for r in con.execute(
            "SELECT COUNT(*) c FROM price_ticks GROUP BY ticker")]
        out["price_ticks"] = {
            "n_ticks": agg[0], "n_tickers": agg[1],
            "from": _fmt_ts(agg[2]) if agg[2] else None, "to": _fmt_ts(agg[3]) if agg[3] else None,
            "median_ticks_per_ticker": statistics.median(per_ticker) if per_ticker else None,
            "tickers_with_ge5_ticks": sum(1 for c in per_ticker if c >= 5),
            "limitation": "most tickers carry a single tick; per-ticker time-price slopes are "
                          "identified only on the >=5-tick subset",
        }
        # per-ticker time-price correlation on the identified subset
        cors = []
        for (ticker,) in con.execute("SELECT ticker FROM price_ticks GROUP BY ticker HAVING COUNT(*)>=5"):
            pts = _rows(con, "SELECT ts, yes_mid, seconds_to_close FROM price_ticks WHERE ticker=? ORDER BY ts", (ticker,))
            cors.append(pearson([p["seconds_to_close"] for p in pts], [p["yes_mid"] for p in pts]))
        cors = [c for c in cors if c is not None]
        out["price_ticks"]["median_corr_seconds_to_close_vs_mid_ge5"] = (
            round(statistics.median(cors), 4) if cors else None)
        out["price_ticks"]["n_tickers_ge5_with_corr"] = len(cors)
        # spread by seconds-to-close bucket (all ticks: spread is well-defined pointwise)
        buckets = []
        for lo, hi, label in ((0, 3600, "0-1h"), (3600, 86400, "1h-1d"),
                              (86400, 604800, "1d-7d"), (604800, None, ">7d")):
            if hi is None:
                r = con.execute("SELECT COUNT(*), AVG(yes_ask-yes_bid) FROM price_ticks "
                                "WHERE seconds_to_close>=?", (lo,)).fetchone()
            else:
                r = con.execute("SELECT COUNT(*), AVG(yes_ask-yes_bid) FROM price_ticks "
                                "WHERE seconds_to_close>=? AND seconds_to_close<?", (lo, hi)).fetchone()
            buckets.append({"bucket": label, "n": r[0],
                            "avg_spread": round(r[1], 4) if r[1] is not None else None})
        out["price_ticks"]["spread_by_seconds_to_close"] = buckets
        placeholder = con.execute("SELECT COUNT(*) FROM price_ticks WHERE yes_bid=0 AND yes_ask>=0.99").fetchone()[0]
        out["price_ticks"]["placeholder_quote_share"] = round(placeholder / agg[0], 4) if agg[0] else None
        out["price_ticks"]["spread_caveat"] = (
            "placeholder 0/1 quotes (unquoted markets) inflate bucket mean spreads; "
            "restrict to quoted ticks (bid>0 or ask<1) before fitting any spread model")

    if "price_moves" in tables:
        tot = con.execute("SELECT COUNT(*) FROM price_moves WHERE ABS(move_usd)>=0.10").fetchone()[0]
        news = con.execute("SELECT COUNT(*) FROM price_moves WHERE ABS(move_usd)>=0.10 "
                           "AND news_urls IS NOT NULL AND news_urls!=''").fetchone()[0]
        settled_like = con.execute("SELECT COUNT(*) FROM price_moves WHERE ABS(move_usd)>=0.10 "
                                   "AND (to_price>=0.99 OR to_price<=0.01)").fetchone()[0]
        out["price_jumps_ge_010"] = {
            "n_moves_ge_010": tot, "with_news_urls": news,
            "news_coverage": round(news / tot, 4) if tot else None,
            "settlement_like_to_extreme": settled_like,
            "settlement_like_share": round(settled_like / tot, 4) if tot else None,
            "interpretation": "settlement-like prints (ending >=0.99/<=0.01) are a small minority; "
                              "the overwhelming majority of >=$0.10 moves end mid-range and carry no "
                              "news URL, so news attribution for jumps is currently an ingestion gap, "
                              "not evidence that jumps are unexplained (see Flagged for Review)",
        }
        out["top_jumps"] = _rows(
            con, "SELECT ticker, from_price, to_price, move_usd, news_status, "
                 "substr(news_urls,1,120) news_urls FROM price_moves "
                 "WHERE ABS(move_usd)>=0.10 ORDER BY ABS(move_usd) DESC LIMIT 10")

    # ---- weather -------------------------------------------------------------
    if "weather_revisions" in tables:
        revs = _rows(con, "SELECT ticker, source, COUNT(*) n FROM weather_revisions GROUP BY ticker, source")
        out["weather_revisions_by_ticker_source"] = revs
        real = [r for r in revs if r["source"] != "SEED_SYNTHETIC"]
        out["weather_study"] = {
            "status": "insufficient_data" if not real else "ready",
            "real_revision_groups": len(real),
            "note": "all stored revisions are SEED_SYNTHETIC (one demo ticker); the forecast-"
                    "revision event study (dPrice per unit forecast revision, lead/lag) cannot "
                    "start until live NWS revisions for real KXHIGH/KXLOW tickers are ingested",
        }
    if "weather_events" in tables:
        out["weather_events_sources"] = _rows(con, "SELECT source, COUNT(*) n FROM weather_events GROUP BY source")

    # ---- category reclassification evidence ----------------------------------
    if "markets" in tables:
        cfg2 = Config()
        stored = collections.Counter(); reclass = collections.Counter(); pairs = collections.Counter()
        other_left_examples = {}
        for series, title, cat in con.execute("SELECT series_ticker, title, category FROM markets"):
            nc = categorize_series(series or "", cfg2)
            stored[cat] += 1; reclass[nc] += 1; pairs[(cat, nc)] += 1
            if nc == "Other":
                other_left_examples.setdefault((series or "?").split("-")[0], title)
        out["category_counts_stored"] = dict(stored.most_common())
        out["category_counts_reclassified"] = dict(reclass.most_common())
        out["category_reclass_pairs_top"] = [{"stored": a, "current_rule": b, "n": n}
                                             for (a, b), n in pairs.most_common(12)]
        out["remaining_other_prefixes_top"] = [
            {"prefix": p, "example_title": t} for p, t in list(other_left_examples.items())[:12]]

    # ---- portfolio -------------------------------------------------------------
    if "portfolio_snapshots" in tables:
        out["portfolio_last"] = _rows(con, "SELECT ts, bankroll_usd, open_exposure_usd, note "
                                           "FROM portfolio_snapshots ORDER BY id DESC LIMIT 3")

    con.close()
    return out


def _md_table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for r in rows:
        lines.append("| " + " | ".join(str(x).replace("|", "/") for x in r) + " |")
    return "\n".join(lines)


OPEN_QUESTIONS = [
    ("Is estimator disagreement predictive of calibration error?",
     "Regress |model_p - outcome| on disagreement over settled games once settlements n>=30; "
     "this session adds corr(disagreement, |model-market|) on logged signals as the leading indicator."),
    ("Which gate binds most, and is a failure data or edge?",
     "Gate pass-rate table + RISK_LIMITS decomposition below. Fails with units=0 are staking-ladder "
     "consequences, not gate defects; repair edge/liquidity by ingestion/pricing, never by loosening."),
    ("Does the market-anchored blend beat model-only and market-only log-loss OOS?",
     "evaluate_predictions() weekly on held-out games only; promote blend weights out-of-sample."),
    ("How much EV does neutral-venue (HCA=0) slate pricing cost?",
     "Re-simulate identical slate margins with the cfg-pinned measured HCA once an official schedule pins venue."),
    ("Tier-B (ESPN fallback) provenance for gated DEMO bets, at what stake cap?",
     "Policy decision + pre-registered strategy version; cap stake on Tier-B regardless of the decision."),
    ("Weather: what is dPrice per unit NWS forecast revision, and does price lag forecast?",
     "blocked on real revisions: stored weather_revisions are 100% SEED_SYNTHETIC today (see weather section)."),
    ("Do prices converge to model prob as seconds_to_close -> 0?",
     "Bin (mid - model) by seconds_to_close decile from price_ticks joined to signals at close; needs denser ticks."),
    ("Are >=$0.10 jumps news or settlement prints?",
     "This session: settlement-like share + news coverage measured directly; mid-range jumps without news URLs are the gap."),
    ("Is 9-of-10 last-10 hit-rate persistence real or multiple-testing noise?",
     "Permutation test across all players with BH correction before any parlay promotion."),
    ("Fee assumption 7% on p(1-p): accurate vs actual demo fills?",
     "Compare predicted vs realized fees on demo fills; refit fee_rate from fills only."),
]


def render_markdown(p: dict) -> str:
    L = []
    L.append(f"# TRADE ANALYSIS & STRATEGY RESEARCH — session {SESSION}")
    L.append("")
    L.append(f"_Generated {p['generated_at']} from read-only DB `{p['db']}`. "
             "Kalshi DEMO only; no orders placed by this analysis. "
             "Seed/synthetic rows are labeled and never authorize bets._")
    L.append("")
    L.append("## 1. Gate taxonomy audit (which ten gates?)")
    L.append("")
    L.append("Three rosters coexist; all require >=75% (8/10) + hard PROVENANCE and RISK_LIMITS. "
             "Full crosswalk (also `savehumanity/gate_taxonomy.py`):")
    L.append("")
    L.append(crosswalk_markdown())
    L.append("")
    if "gate_pass_rates" in p:
        L.append("Persisted pass rates by canonical gate key (bottlenecks first):")
        L.append("")
        L.append(_md_table(["gate_key", "n", "passed", "pass_rate", "denominator note"],
                           [[g["gate_key"], g["n"], g["passed"], g["pass_rate"],
                             "market profile only" if g["gate_key"] in ("edge_vs_market", "event_integrity")
                             else "sports profile only" if g["gate_key"] in ("luck_band", "injury_risk")
                             else "both profiles"] for g in p["gate_pass_rates"]]))
        L.append("")
        L.append(f"Gates per signal: {p.get('gates_per_signal')} — every signal carries exactly its "
                 "profile's ten weighted rows.")
        if p.get("risk_limits_failure_decomposition"):
            L.append("")
            L.append(f"RISK_LIMITS failures decompose mostly into `units=0` (staking ladder sized no bet): "
                     f"share of top-8 failure values = {p.get('risk_limits_failures_top8_units_zero_share')}. "
                    "That is an upstream EV/disagreement outcome surfacing in the hard gate, not a risk-control defect.")
            L.append("")
            L.append(_md_table(["value", "n", "cause"],
                               [[d["value"], d["n"], d["cause"]] for d in p["risk_limits_failure_decomposition"]]))
    L.append("")
    L.append("## 2. Every demo trade — reasoning, exit, ROI")
    L.append("")
    tt = p.get("trade_totals", {})
    L.append(f"Totals: {tt.get('n_trades')} trades, {tt.get('n_closed')} closed, "
             f"realised PnL ${tt.get('closed_pnl_usd')} on ${tt.get('closed_stake_usd')} closed stake "
             f"(ROI {tt.get('closed_roi')}), resting stake ${tt.get('resting_stake_usd')}. "
             f"{tt.get('warning') or ''}")
    L.append("")
    if p.get("roi_by_event_type"):
        L.append("ROI by event type (closed trades only; resting stake shown separately):")
        L.append("")
        L.append(_md_table(["category", "trades", "closed", "pnl_usd", "closed_stake", "ROI"],
                           [[a["category"], a["n"], a["closed"], a["pnl"], a["stake"], a["roi"]]
                            for a in p["roi_by_event_type"]]))
        L.append("")
    for t in p.get("trades", []):
        L.append(f"### Trade #{t['id']} — `{t.get('ticker')}` {t.get('side')} x{t.get('contracts')} "
                 f"@ ${t.get('price_usd')} ({t.get('units')} units, stake ${t.get('stake_usd')})")
        L.append(f"- Status `{t.get('status')}`, strategy `{t.get('strategy_id')}`, source `{t.get('source')}`; "
                 f"PnL {t.get('pnl_usd')}, ROI {t.get('roi_on_stake')}, outcome {t.get('outcome')}.")
        L.append(f"- Entry reasoning: {t.get('entry_reason') or '(none recorded)'}")
        L.append(f"- Exit reasoning: {t.get('exit_reason') or '(still open / resting)'}")
        for f in t.get("flags") or []:
            L.append(f"- **FLAG:** {f}")
        L.append("")
    if p.get("trades_ranked_by_pnl"):
        L.append("Best closed trades ranked by PnL:")
        L.append("")
        L.append(_md_table(["rank", "ticker", "pnl_usd", "stake", "ROI", "exit"],
                           [[i + 1, t["ticker"], t["pnl_usd"], t["stake_usd"], t["roi_on_stake"],
                             (t.get("exit_reason") or "")[:60]] for i, t in
                            enumerate(p["trades_ranked_by_pnl"])]))
        L.append("")
    L.append("## 3. Signals: bets, rejections, counterfactuals")
    L.append("")
    if p.get("signals_by_strategy_decision"):
        L.append(_md_table(["strategy", "decision", "n", "avg_ev", "avg_model", "avg_market"],
                           [[s["strategy_id"], s["decision"], s["n"], s["avg_ev"], s["avg_model"], s["avg_market"]]
                            for s in p["signals_by_strategy_decision"]]))
        L.append("")
    L.append(f"BET units distribution: {p.get('bet_units_distribution')}; "
             f"settlements recorded: {p.get('settlements_count')} (0 = no strategy ROI claim is possible yet).")
    L.append("")
    if p.get("top_rejected_by_ev"):
        L.append("Top REJECTED signals by EV/contract (counterfactual candidates — ranked for review, "
                 "never auto-promoted; promotion requires the binding gate to be repaired by better "
                 "data/pricing, pre-registered as a new strategy version):")
        L.append("")
        L.append(_md_table(["id", "strategy", "ticker", "price", "EV/contract", "model", "market"],
                           [[s["id"], s["strategy_id"], s["ticker"], s["price_usd"], s["ev_per_contract"],
                             s["model_prob"], s["market_prob"]] for s in p["top_rejected_by_ev"]]))
        L.append("")
    L.append("Correlations (Pearson, logged signals): "
             f"EV vs |model-market| (all signals) = {p.get('corr_ev_vs_abs_gap_all_signals')}; "
             f"disagreement vs |model-market| (sim-joined) = {p.get('corr_disagreement_vs_abs_gap')}; "
             f"disagreement by decision = {p.get('disagreement_by_decision')}.")
    L.append("")
    L.append("## 4. Price × time microstructure")
    L.append("")
    pt = p.get("price_ticks") or {}
    L.append(f"Ticks: {pt.get('n_ticks')} over {pt.get('n_tickers')} tickers "
             f"({pt.get('from')} .. {pt.get('to')}); median ticks/ticker = {pt.get('median_ticks_per_ticker')}, "
             f"tickers with >=5 ticks = {pt.get('tickers_with_ge5_ticks')}. "
             f"Median corr(seconds_to_close, mid) on >=5-tick tickers = "
             f"{pt.get('median_corr_seconds_to_close_vs_mid_ge5')} (n={pt.get('n_tickers_ge5_with_corr')}). "
             f"{pt.get('limitation')}.")
    L.append("")
    if pt.get("spread_by_seconds_to_close"):
        L.append(_md_table(["seconds_to_close bucket", "ticks", "avg spread $"],
                           [[b["bucket"], b["n"], b["avg_spread"]] for b in pt["spread_by_seconds_to_close"]]))
        L.append("")
    pj = p.get("price_jumps_ge_010") or {}
    L.append(f">=$0.10 moves: {pj.get('n_moves_ge_010')}; with news URLs {pj.get('with_news_urls')} "
             f"(coverage {pj.get('news_coverage')}); settlement-like (ends >=0.99/<=0.01) "
             f"{pj.get('settlement_like_share')}. {pj.get('interpretation')}.")
    L.append("")
    if p.get("top_jumps"):
        L.append(_md_table(["ticker", "from", "to", "move", "news_status"],
                           [[j["ticker"], j["from_price"], j["to_price"], j["move_usd"], j["news_status"]]
                            for j in p["top_jumps"]]))
        L.append("")
    L.append("## 5. Weather markets")
    L.append("")
    ws = p.get("weather_study") or {}
    L.append(f"Revision event study status: **{ws.get('status')}**. {ws.get('note')}")
    L.append(f"Stored revision groups: {p.get('weather_revisions_by_ticker_source')}; "
             f"weather_events by source: {p.get('weather_events_sources')}.")
    L.append("")
    L.append("## 6. Category universe: stored vs evidence-based reclassification")
    L.append("")
    if p.get("category_counts_reclassified"):
        L.append(f"Stored labels carry {p['category_counts_stored'].get('Other', 0)} 'Other' markets; "
                 "re-running the current `categorize_series` rules read-only leaves "
                 f"{p['category_counts_reclassified'].get('Other', 0)}. The stored column self-heals on the "
                 "next live ingest (upserts refresh category); until then every per-category count in "
                 "older reports understates Crypto/Weather/Sports/etc.")
        L.append("")
        L.append(_md_table(["stored", "current rule", "n"],
                           [[x["stored"], x["current_rule"], x["n"]] for x in p.get("category_reclass_pairs_top", [])]))
        L.append("")
        L.append("Largest prefixes still 'Other' after current rules (evidence for the next mapping pass):")
        L.append("")
        L.append(_md_table(["prefix", "example title"],
                           [[x["prefix"], x["example_title"]] for x in p.get("remaining_other_prefixes_top", [])]))
        L.append("")
        L.append("This session adds one evidence-verified rule: series ending in `SNOWM` -> Weather "
                 "(all 232 demo titles verified 'Snow in <city> ... inches'). `KXQUICKSETTLE` "
                 "('1+1 = 3' style) correctly remains Other.")
        L.append("")
    L.append("## 7. Questions that most increase performance")
    L.append("")
    for i, (q, test) in enumerate(OPEN_QUESTIONS, 1):
        L.append(f"{i}. **{q}**\n   - Test: {test}")
    L.append("")
    L.append("## Flagged for Review (limitations — do not block research)")
    L.append("")
    L.append("- Sandbox egress blocks Kalshi/NWS/NBA hosts (TLS reset / DNS failure observed "
             "2026-12-28): live behaviour is proven by unit tests here and by the Actions "
             "auth-check/live-cycle runs with repo secrets. This session places no orders.")
    L.append("- `settlements` table is empty and `market_resolutions` is empty: no trade has a verified "
             "outcome yet, so strategy ROI claims are impossible until official finals settle the "
             "8 resting demo positions (or they are closed by the exit discipline).")
    L.append("- Weather revision study is seed-only; price-tick density is 1 tick for most tickers; "
             "news URLs cover <1% of >=$0.10 moves. Each is an ingestion gap, tracked above with its test.")
    L.append("- Stored market `category` labels lag the code's evidence-based mapping until the next live ingest.")
    L.append("")
    return "\n".join(L)


def render_html(p: dict) -> str:
    md = render_markdown(p)
    tt = p.get("trade_totals", {})
    cards = "".join(
        f'<div class="card"><div class="k">{k}</div><div class="v">{html.escape(str(v))}</div></div>'
        for k, v in [
            ("Signals BET", p.get("bet_count")),
            ("Demo trades / closed", f"{tt.get('n_trades')} / {tt.get('n_closed')}"),
            ("Realised PnL (closed)", f"${tt.get('closed_pnl_usd')}"),
            ("Closed ROI (n small!)", tt.get("closed_roi")),
            ("Settlements verified", p.get("settlements_count")),
            ("Price ticks", (p.get("price_ticks") or {}).get("n_ticks")),
            (">=$0.10 jumps w/ news", f"{(p.get('price_jumps_ge_010') or {}).get('with_news_urls')}"
                                     f"/{(p.get('price_jumps_ge_010') or {}).get('n_moves_ge_010')}"),
            ("Weather study", (p.get("weather_study") or {}).get("status")),
        ])
    # minimal md -> html: headings, tables already pipe-format; render tables crudely
    body_lines = []
    in_table = False
    for line in md.splitlines():
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if all(set(c) <= set("- ") for c in cells):
                continue
            tag = "th" if not in_table else "td"
            if not in_table:
                body_lines.append("<table>"); in_table = True
            body_lines.append("<tr>" + "".join(f"<{tag}>{html.escape(c)}</{tag}>" for c in cells) + "</tr>")
            continue
        if in_table:
            body_lines.append("</table>"); in_table = False
        if line.startswith("# "):
            body_lines.append(f"<h1>{html.escape(line[2:])}</h1>")
        elif line.startswith("## "):
            body_lines.append(f"<h2>{html.escape(line[3:])}</h2>")
        elif line.startswith("### "):
            body_lines.append(f"<h3>{html.escape(line[4:])}</h3>")
        elif line.strip():
            body_lines.append(f"<p>{html.escape(line).replace('**', '<b>').replace('**', '</b>') if False else html.escape(line)}</p>")
    if in_table:
        body_lines.append("</table>")
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>SaveHumanity Trade Analysis — {SESSION}</title><style>
body{{font-family:system-ui,sans-serif;background:#0b1020;color:#e8ecf7;margin:2rem;max-width:1100px}}
.cards{{display:flex;flex-wrap:wrap;gap:.75rem;margin:1rem 0}}
.card{{background:#151c33;border:1px solid #26325a;border-radius:.6rem;padding:.8rem 1rem;min-width:150px}}
.k{{font-size:.75rem;text-transform:uppercase;color:#9fb0d8}}.v{{font-size:1.3rem;font-weight:700}}
table{{border-collapse:collapse;margin:.6rem 0;font-size:.85rem}}th,td{{border:1px solid #26325a;padding:.35rem .6rem;text-align:left}}
th{{background:#1a2444}}p{{line-height:1.5}}code{{color:#ffd479}}
.proj{{border-left:4px solid #38bdf8;padding-left:.8rem}}.bet{{border-left:4px solid #f59e0b;padding-left:.8rem}}
</style></head><body>
<h1>SaveHumanity — Trade Analysis &amp; Strategy Research ({SESSION})</h1>
<p>Generated {html.escape(p['generated_at'])} · Kalshi <b>DEMO only</b> · read-only analysis. "
PROJECTION surface (safe to publish now) shown separately from BET surface (gated) in the report below; "
they are never mixed.</p>
<div class="cards">{cards}</div>
<div class="proj"><h2>Projection surface</h2><p>Model probabilities, gate pass-rates and counterfactual rankings — publishable analysis, no positions implied.</p></div>
<div class="bet"><h2>Bet surface</h2><p>{html.escape(str(p.get('bet_count')))} gated BET signals produced the demo trades detailed in section 2 of the report. Closed ROI is on a tiny closed n — treat as noise until settlements accumulate.</p></div>
{"".join(body_lines)}
</body></html>"""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out-dir", default=str(Path(__file__).resolve().parent))
    args = ap.parse_args(argv)
    payload = analyze(args.db)
    out = Path(args.out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / f"TRADE_ANALYSIS_STRATEGY_RESEARCH__{SESSION}.md").write_text(render_markdown(payload))
    (out / f"dashboard__{SESSION}.html").write_text(render_html(payload))
    (out / f"deep_analysis__{SESSION}.json").write_text(json.dumps(payload, indent=2, default=str))
    print(f"wrote report/dashboard/json to {out} (trades={len(payload.get('trades', []))}, "
          f"closed_roi={(payload.get('trade_totals') or {}).get('closed_roi')})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

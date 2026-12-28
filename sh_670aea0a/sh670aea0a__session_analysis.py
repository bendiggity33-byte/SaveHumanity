"""Session arena/670aea0a integrated analysis engine (read-only).

Reuses the canonical ``savehumanity`` package (gates taxonomy, staking v2,
exits v3, estimators, ledger verification, rho measurement) and reads the
committed canonical DB ``data/savehumanity.db`` strictly read-only. It never
writes the DB, never places orders, and labels every figure with its
provenance (kalshi_demo / SEED_SYNTHETIC / SAMPLE). Seed rows are never
presented as live evidence: surfaces that depend on them are marked
``projection`` only, never ``bet``.

Outputs (into ``sh_670aea0a/``):
  sh670aea0a__payload.json                                machine-readable
  sh670aea0a__TRADE_ANALYSIS_AND_STRATEGY_RESEARCH.md     main report
  sh670aea0a__DAILY_SLATE_PRICE_TIME.md                   slate/props/parlays
  sh670aea0a__dashboard.html                              presentable dashboard

Run:  python sh_670aea0a/sh670aea0a__session_analysis.py [--db data/savehumanity.db]
"""
from __future__ import annotations

import argparse
import copy
import html
import json
import math
import sqlite3
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from savehumanity.config import Config                      # noqa: E402
from savehumanity.estimators import norm_cdf, norm_ppf      # noqa: E402
from savehumanity.exits import evaluate_exit                # noqa: E402
from savehumanity.ledger import verify_chain                # noqa: E402
from savehumanity.simulation import rho_between_legs        # noqa: E402
from savehumanity.staking import confidence_tier_units      # noqa: E402

SESSION = "arena/670aea0a-savehumanity"
PRICE_FLOOR_USD = 0.10     # A1 edge-sanity guard (see limitations A1/A3)
MAX_EDGE_GAP = 0.20        # A1: |model - price| cap on the bet surface


# ---------------------------------------------------------------- utilities
def pearson(xs, ys):
    pairs = [(float(x), float(y)) for x, y in zip(xs, ys)
             if x is not None and y is not None]
    if len(pairs) < 3:
        return None
    xs_ = [p[0] for p in pairs]
    ys_ = [p[1] for p in pairs]
    if statistics.pstdev(xs_) == 0 or statistics.pstdev(ys_) == 0:
        return None
    mx, my = statistics.fmean(xs_), statistics.fmean(ys_)
    num = sum((x - mx) * (y - my) for x, y in pairs)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs_) * sum((y - my) ** 2 for y in ys_))
    return round(num / den, 4) if den > 0 else None


def _f(x, default=None):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def _parse_close(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def _table(conn, name):
    r = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)).fetchone()
    return r is not None


def _iso(ts):
    if ts is None:
        return None
    return datetime.fromtimestamp(float(ts), tz=timezone.utc).isoformat()


def copula_joint(p1, p2, rho):
    """P(both legs clear) under a Gaussian copula with correlation rho."""
    if rho is None or rho == 0 or not (-0.99 < rho < 0.99):
        return p1 * p2
    z1 = norm_ppf(min(max(p1, 1e-9), 1 - 1e-9))
    z2 = norm_ppf(min(max(p2, 1e-9), 1 - 1e-9))
    sd = math.sqrt(1.0 - rho * rho)
    lo, hi, n = -8.0, z1, 400
    if hi <= lo:
        return p1 * p2
    h = (hi - lo) / n
    total = 0.0
    for i in range(n + 1):
        x = lo + i * h
        w = 0.5 if i in (0, n) else 1.0
        total += w * math.exp(-x * x / 2.0) / math.sqrt(2.0 * math.pi) \
            * norm_cdf((z2 - rho * x) / sd)
    return max(0.0, min(1.0, total * h))


# ---------------------------------------------------------------- collectors
def gate_ablation(conn):
    rows = conn.execute(
        "SELECT s.id, s.decision, s.ev_per_contract, s.model_prob, s.price_usd,"
        " s.strategy_id, g.gate_name, g.passed, g.value"
        " FROM signals s JOIN validation_gates g ON g.signal_id=s.id").fetchall()
    by_sig = defaultdict(list)
    bet_by_sig = {}
    for r in rows:
        by_sig[r["id"]].append(r)
        bet_by_sig[r["id"]] = 1 if r["decision"] == "BET" else 0
    gates = defaultdict(lambda: {"n": 0, "pass": 0, "pass_bet": [], "pass_rej": [],
                                 "ev_pass": [], "ev_fail": []})
    for r in rows:
        g = gates[r["gate_name"]]
        g["n"] += 1
        is_bet = r["decision"] == "BET"
        if r["passed"]:
            g["pass"] += 1
            (g["pass_bet"] if is_bet else g["pass_rej"]).append(1)
            if r["ev_per_contract"] is not None:
                g["ev_pass"].append(float(r["ev_per_contract"]))
        else:
            (g["pass_bet"] if is_bet else g["pass_rej"]).append(0)
            if r["ev_per_contract"] is not None:
                g["ev_fail"].append(float(r["ev_per_contract"]))
    out = []
    for name, g in sorted(gates.items()):
        out.append({
            "gate": name, "n": g["n"],
            "pass_rate": round(g["pass"] / g["n"], 4) if g["n"] else None,
            "pass_rate_among_bets": round(statistics.fmean(g["pass_bet"]), 4) if g["pass_bet"] else None,
            "pass_rate_among_rejects": round(statistics.fmean(g["pass_rej"]), 4) if g["pass_rej"] else None,
            "mean_ev_when_pass": round(statistics.fmean(g["ev_pass"]), 4) if g["ev_pass"] else None,
            "mean_ev_when_fail": round(statistics.fmean(g["ev_fail"]), 4) if g["ev_fail"] else None,
        })
    passed_counts = Counter(sum(1 for r in rs if r["passed"]) for rs in by_sig.values())
    n_bet = sum(bet_by_sig.values())
    n_ge8 = sum(1 for rs in by_sig.values() if sum(1 for r in rs if r["passed"]) >= 8)
    return {
        "gates": out,
        "signals_n": len(by_sig),
        "bets_n": n_bet,
        "signals_ge_8_of_10_n": n_ge8,
        "hard_gate_blocked_ge8_n": n_ge8 - n_bet,
        "passed_count_distribution": {str(k): passed_counts[k] for k in sorted(passed_counts)},
        "mean_gates_passed": round(statistics.fmean(
            [sum(1 for r in rs if r["passed"]) for rs in by_sig.values()]), 3) if by_sig else None,
        "constant_gates": [o["gate"] for o in out if o["pass_rate"] in (0.0, 1.0)],
        "note": ("Discrimination here is against the system's own BET/REJECT decision and EV, "
                 "not against settled outcomes (no live settlement labels exist in the DB). "
                 "A gate that always passes carries no information; a gate whose pass set "
                 "equals the BET set is a proxy for execution-readiness, not edge."),
    }


def _gate_map(conn, signal_id):
    return {r["gate_name"]: {"passed": bool(r["passed"]), "value": r["value"],
                             "detail": r["detail"]}
            for r in conn.execute(
                "SELECT gate_name, passed, value, detail FROM validation_gates"
                " WHERE signal_id=? ORDER BY id", (signal_id,))}


def trade_analysis(conn):
    trades = []
    for t in conn.execute("SELECT * FROM trades ORDER BY id"):
        sig = None
        gates = {}
        if t["signal_id"] is not None:
            s = conn.execute("SELECT * FROM signals WHERE id=?",
                             (t["signal_id"],)).fetchone()
            sig = dict(s) if s else None
            gates = _gate_map(conn, t["signal_id"])
        stake = (t["contracts"] or 0) * (t["price_usd"] or 0)
        pnl = t["pnl_usd"]
        flags = []
        if (t["price_usd"] or 1) < PRICE_FLOOR_USD:
            flags.append(f"penny entry ${t['price_usd']:.2f} < ${PRICE_FLOOR_USD:.2f} floor (A1 guard would block today)")
        disagree = _f((gates.get("AGREEMENT") or {}).get("value"))
        if sig and sig["price_usd"] is not None and sig["model_prob"] is not None:
            gap = abs(float(sig["model_prob"]) - float(sig["price_usd"]))
            if gap > MAX_EDGE_GAP:
                flags.append(f"edge gap {gap:.3f} > {MAX_EDGE_GAP} cap (A1 guard would block today)")
        if disagree is not None and disagree > 0.15:
            flags.append(f"estimator disagreement {disagree:.3f} > 0.15 at entry (AGREEMENT gate failed yet bet placed)")
        hold_s = None
        if t["placed_at"] and t["settled_at"]:
            hold_s = round(float(t["settled_at"]) - float(t["placed_at"]), 1)
        trades.append({
            "id": t["id"], "ticker": t["ticker"], "side": t["side"],
            "contracts": t["contracts"], "price_usd": t["price_usd"],
            "units": t["units"], "strategy_id": t["strategy_id"],
            "league": t["league"], "category": t["category"], "status": t["status"],
            "stake_usd": round(stake, 4),
            "pnl_usd": pnl,
            "roi_on_stake": round(pnl / stake, 4) if (pnl is not None and stake > 0) else None,
            "placed_at": _iso(t["placed_at"]), "settled_at": _iso(t["settled_at"]),
            "hold_seconds": hold_s, "outcome": t["outcome"],
            "source": t["source"],
            "entry_reason": t["entry_reason"], "exit_reason": t["exit_reason"],
            "signal": (None if sig is None else {
                "id": sig["id"], "model_prob": sig["model_prob"],
                "market_prob": sig["market_prob"], "price_usd": sig["price_usd"],
                "ev_per_contract": sig["ev_per_contract"], "decision": sig["decision"],
                "decision_reason": sig["decision_reason"]}),
            "gates": gates,
            "gates_passed": sum(1 for g in gates.values() if g["passed"]),
            "gates_total": len(gates),
            "flags": flags,
        })
    closed = [t for t in trades if t["pnl_usd"] is not None]
    ranked = sorted(trades, key=lambda t: (t["pnl_usd"] if t["pnl_usd"] is not None else -1e18),
                    reverse=True)
    return {
        "trades": trades,
        "ranked_by_pnl_desc": [t["id"] for t in ranked],
        "n_total": len(trades),
        "n_closed_with_pnl": len(closed),
        "n_resting": sum(1 for t in trades if t["status"] == "resting"),
        "realized_pnl_usd": round(sum(t["pnl_usd"] for t in closed), 4),
        "closed_wins": sum(1 for t in closed if t["pnl_usd"] > 0),
        "closed_losses": sum(1 for t in closed if t["pnl_usd"] < 0),
        "resting_exposure_usd": round(sum(t["stake_usd"] for t in trades
                                          if t["status"] == "resting"), 4),
        "note": ("Canonical DB only. The legacy src/ tree portfolio (16 settled, -$0.98) is a "
                 "separate system of record and is NOT blended into these figures."),
    }


def event_rankings(conn):
    def agg(group_expr, label):
        q = (f"SELECT {group_expr} AS grp, count(*) n,"
             " sum(CASE WHEN s.decision='BET' THEN 1 ELSE 0 END) bets,"
             " avg(s.ev_per_contract) avg_ev, avg(s.model_prob) avg_p"
             f" FROM signals s LEFT JOIN games g ON g.game_id=s.game_id"
             f" GROUP BY grp ORDER BY avg_ev DESC")
        return [{"group": r["grp"] or "unknown", "signals": r["n"], "bets": r["bets"] or 0,
                 "bet_rate": round((r["bets"] or 0) / r["n"], 4) if r["n"] else None,
                 "avg_ev": round(r["avg_ev"], 4) if r["avg_ev"] is not None else None,
                 "avg_model_prob": round(r["avg_p"], 4) if r["avg_p"] is not None else None,
                 "label": label}
                for r in conn.execute(q)]
    by_strategy = agg("s.strategy_id", "strategy")
    by_league = agg("coalesce(g.league,'no-game-row')", "league")
    by_trade_league = []
    for r in conn.execute(
            "SELECT league, count(*) n, sum(pnl_usd) pnl,"
            " sum(CASE WHEN pnl_usd>0 THEN 1 ELSE 0 END) wins"
            " FROM trades GROUP BY league"):
        by_trade_league.append({"league": r["league"], "trades": r["n"],
                                "realized_pnl_usd": r["pnl"] and round(r["pnl"], 4),
                                "wins_with_pnl": r["wins"] or 0})
    return {"by_strategy_ranked_by_avg_ev": by_strategy,
            "by_league_ranked_by_avg_ev": by_league,
            "trades_by_league": by_trade_league}


def staking_standardization(conn, cfg):
    """Re-price every historical signal under the v2 1-unit ladder + A1 guards."""
    sim_dis = {}
    if _table(conn, "simulations"):
        for r in conn.execute(
                "SELECT game_id, disagreement FROM simulations ORDER BY id DESC"):
            sim_dis.setdefault(r["game_id"], _f(r["disagreement"]))
    rows, tier_hist, guarded_hist = [], Counter(), Counter()
    unit_mismatch = 0
    for s in conn.execute("SELECT * FROM signals ORDER BY id"):
        gates = _gate_map(conn, s["id"])
        disagree = _f((gates.get("AGREEMENT") or {}).get("value"))
        if disagree is None:
            disagree = sim_dis.get(s["game_id"])
        if disagree is None:
            disagree = 0.5  # conservative: unknown disagreement de-stakes to Low at best
        price = s["price_usd"] if s["price_usd"] is not None else s["market_prob"]
        tier = confidence_tier_units(p_final=float(s["model_prob"] or 0.5),
                                     price_usd=float(price or 0.5),
                                     disagreement=float(disagree), cfg=cfg)
        gap = abs(float(s["model_prob"] or 0) - float(price or 0))
        guard_block = (price is not None and float(price) < PRICE_FLOOR_USD) or gap > MAX_EDGE_GAP
        guarded_units = 0.0 if guard_block else tier["units"]
        tier_hist[tier["tier"]] += 1
        guarded_hist["blocked_by_A1_guard" if guard_block else tier["tier"]] += 1
        if s["units"] is not None and abs(float(s["units"]) - float(tier["units"])) > 1e-9:
            unit_mismatch += 1
        rows.append({"signal_id": s["id"], "decision": s["decision"],
                     "strategy_id": s["strategy_id"], "ticker": s["ticker"],
                     "model_prob": s["model_prob"], "price_usd": price,
                     "disagreement": round(float(disagree), 4),
                     "stored_units": s["units"],
                     "standardized_tier": tier["tier"], "standardized_units": tier["units"],
                     "guarded_units": guarded_units, "guard_block": bool(guard_block),
                     "ev_usd": tier.get("ev_usd"), "kelly_crosscheck": tier.get("kelly")})
    bets = [r for r in rows if r["decision"] == "BET"]
    return {
        "rule": ("1 unit = 1% bankroll (Config.unit_usd). High 1.00u if disagreement<=0.03 "
                 "and EV>=$0.05; Medium 0.50u if disagreement<=0.08 and EV>=$0.02; Low 0.25u "
                 "if EV>0; else 0. Kelly is a cross-check only (cap 1.00u). "
                 f"A1 guard overlay: price floor ${PRICE_FLOOR_USD:.2f} and |model-price| "
                 f"<= {MAX_EDGE_GAP} required on the bet surface."),
        "signals_n": len(rows),
        "tier_histogram_all_signals": dict(tier_hist),
        "tier_histogram_guarded_all_signals": dict(guarded_hist),
        "tier_histogram_bets_only": dict(Counter(r["standardized_tier"] for r in bets)),
        "bets_blocked_by_A1_guard_n": sum(1 for r in bets if r["guard_block"]),
        "stored_vs_standardized_unit_mismatches_n": unit_mismatch,
        "standardized_units_bets_sum": round(sum(r["standardized_units"] for r in bets), 2),
        "guarded_units_bets_sum": round(sum(r["guarded_units"] for r in bets), 2),
        "rows": rows,
        "note": ("Historical signals 1-88 used the legacy v1 integer ladder; Bets from signal 81 "
                 "onward already used v2 tiers for the market-slate strategy. Re-pricing them "
                 "uniformly here is the standardization the brief asks for, not a rewrite of history."),
    }


def exit_counterfactual(conn, cfg):
    """Replay canonical ticks through exits.evaluate_exit (v3 vs penny-guard-off v2)."""
    cfg_v2 = copy.deepcopy(cfg)
    cfg_v2.exit_hard_stop_min_adverse_usd = 0.0
    out = []
    for t in conn.execute("SELECT * FROM trades ORDER BY id"):
        sig = conn.execute("SELECT model_prob FROM signals WHERE id=?",
                           (t["signal_id"],)).fetchone() if t["signal_id"] else None
        p_now = float(sig[0]) if sig and sig["model_prob"] is not None else None
        ticks = conn.execute(
            "SELECT ts, yes_mid FROM price_ticks WHERE ticker=? AND ts>=?"
            " AND source='kalshi_demo' ORDER BY ts LIMIT 5000",
            (t["ticker"], t["placed_at"] or 0)).fetchall()
        def replay(c):
            for ts, mid in ticks:
                if mid is None:
                    continue
                held = float(mid) if (t["side"] or "yes").lower() == "yes" else 1.0 - float(mid)
                d = evaluate_exit(entry_price=float(t["price_usd"] or 0),
                                  current_price=held, model_prob_now=p_now, cfg=c)
                if d["action"] == "EXIT":
                    pnl = (held - float(t["price_usd"] or 0)) * (t["contracts"] or 0)
                    return {"first_exit_ts": _iso(ts), "rule": d["rule"],
                            "held_price": held, "pnl_at_exit_usd": round(pnl, 4)}
            return {"first_exit_ts": None, "rule": "HOLD_THROUGH_TICKS",
                    "held_price": None, "pnl_at_exit_usd": None}
        v3, v2 = replay(cfg), replay(cfg_v2)
        out.append({"trade_id": t["id"], "ticker": t["ticker"],
                    "entry_price": t["price_usd"], "actual_status": t["status"],
                    "actual_pnl_usd": t["pnl_usd"], "actual_exit_reason": t["exit_reason"],
                    "ticks_replayed": len(ticks),
                    "model_prob_frozen_at_entry": p_now,
                    "v3_penny_guard": v3, "v2_no_penny_guard": v2,
                    "guard_changes_outcome": v3["rule"] != v2["rule"]})
    return {"trades": out,
            "n_guard_changes_first_exit": sum(1 for r in out if r["guard_changes_outcome"]),
            "note": ("Model prob frozen at entry signal (historical intraday model probs are not "
                     "stored); tick replay is therefore a price-rule counterfactual, labelled as such.")}


def time_price_study(conn):
    buckets = [("(<=1h)", lambda s: s <= 3600), ("1h-6h", lambda s: 3600 < s <= 21600),
               ("6h-24h", lambda s: 21600 < s <= 86400),
               ("1d-7d", lambda s: 86400 < s <= 604800), (">7d", lambda s: s > 604800),
               ("negative(past close)", lambda s: s < 0)]
    agg = {name: {"n_ticks": 0, "abs_dmid": [], "spreads": []} for name, _ in buckets}
    prev_by_ticker, pairs_x, pairs_y = {}, [], []
    last_dmid = {}
    n_ticks = 0
    ts_min = ts_max = None
    weather_tickers_with_ticks = set()
    weather_cat = set()
    if _table(conn, "markets"):
        weather_cat = {r[0] for r in conn.execute(
            "SELECT ticker FROM markets WHERE category='Weather'")}
    tickers_seen = set()
    for r in conn.execute(
            "SELECT ticker, ts, seconds_to_close, yes_mid, yes_bid, yes_ask"
            " FROM price_ticks WHERE source='kalshi_demo' ORDER BY ticker, ts"):
        ticker, ts, stc, mid, bid, ask = (r["ticker"], r["ts"], r["seconds_to_close"],
                                          r["yes_mid"], r["yes_bid"], r["yes_ask"])
        tickers_seen.add(ticker)
        n_ticks += 1
        ts_min = ts if ts_min is None else min(ts_min, ts)
        ts_max = ts if ts_max is None else max(ts_max, ts)
        if ticker in weather_cat:
            weather_tickers_with_ticks.add(ticker)
        if stc is None:
            continue
        bname = "negative(past close)" if stc < 0 else next(n for n, f in buckets[:5] if f(stc))
        agg[bname]["n_ticks"] += 1
        if bid is not None and ask is not None:
            agg[bname]["spreads"].append(float(ask) - float(bid))
        if ticker in prev_by_ticker and mid is not None and prev_by_ticker[ticker] is not None:
            d = float(mid) - float(prev_by_ticker[ticker])
            agg[bname]["abs_dmid"].append(abs(d))
            if ticker in last_dmid:
                pairs_x.append(last_dmid[ticker]); pairs_y.append(d)
            last_dmid[ticker] = d
        prev_by_ticker[ticker] = mid
    bucket_rows = []
    for name, _ in buckets:
        a = agg[name]
        bucket_rows.append({
            "seconds_to_close_bucket": name, "n_ticks": a["n_ticks"],
            "mean_abs_mid_change_usd": round(statistics.fmean(a["abs_dmid"]), 5) if a["abs_dmid"] else None,
            "median_abs_mid_change_usd": round(statistics.median(a["abs_dmid"]), 5) if a["abs_dmid"] else None,
            "mean_spread_usd": round(statistics.fmean(a["spreads"]), 5) if a["spreads"] else None})
    moves = []
    if _table(conn, "price_moves"):
        for r in conn.execute(
                "SELECT ticker, ts, from_price, to_price, move_usd, news_urls, news_status"
                " FROM price_moves ORDER BY abs(move_usd) DESC LIMIT 15"):
            moves.append({"ticker": r["ticker"], "ts": _iso(r["ts"]),
                          "from": r["from_price"], "to": r["to_price"],
                          "move_usd": r["move_usd"], "news_urls": r["news_urls"],
                          "news_status": r["news_status"]})
        n_moves = conn.execute("SELECT count(*) FROM price_moves").fetchone()[0]
        n_news = conn.execute(
            "SELECT count(*) FROM price_moves WHERE news_urls IS NOT NULL AND news_urls<>''").fetchone()[0]
    else:
        n_moves = n_news = 0
    return {
        "source": "price_ticks WHERE source='kalshi_demo'",
        "n_ticks": n_ticks, "n_tickers": len(tickers_seen),
        "ts_min": _iso(ts_min), "ts_max": _iso(ts_max),
        "buckets": bucket_rows,
        "lag1_autocorr_of_mid_changes": pearson(pairs_x, pairs_y),
        "autocorr_pairs_n": len(pairs_x),
        "price_moves_n": n_moves, "moves_with_news_urls_n": n_news,
        "top_abs_moves": moves,
        "weather_tickers_with_ticks_n": len(weather_tickers_with_ticks),
        "note": ("Tick spacing is poll-driven (Actions cron), not exchange trades; "
                 "mean |delta mid| therefore mixes true price discovery with sampling density. "
                 "Negative seconds_to_close rows are clock/close_time defects, counted not hidden."),
    }


def weather_study(conn):
    events = [dict(r) for r in conn.execute("SELECT * FROM weather_events ORDER BY id")] \
        if _table(conn, "weather_events") else []
    revisions = [dict(r) for r in conn.execute(
        "SELECT * FROM weather_revisions ORDER BY ts")] if _table(conn, "weather_revisions") else []
    seen, deduped = set(), []
    for r in revisions:
        k = (r["ticker"], r["ts"], r["forecast_value"])
        if k not in seen:
            seen.add(k); deduped.append(r)
    by_ticker = defaultdict(list)
    for r in deduped:
        by_ticker[r["ticker"]].append(r)
    windows, fc_deltas, px_deltas = [], [], []
    for ticker, revs in by_ticker.items():
        for a, b in zip(revs, revs[1:]):
            fc_deltas.append(float(b["forecast_value"]) - float(a["forecast_value"]))
            before = after = None
            if _table(conn, "price_ticks"):
                before = conn.execute(
                    "SELECT yes_mid FROM price_ticks WHERE ticker=? AND ts<=? ORDER BY ts DESC LIMIT 1",
                    (ticker, a["ts"])).fetchone()
                after = conn.execute(
                    "SELECT yes_mid FROM price_ticks WHERE ticker=? AND ts>=? AND ts<=?"
                    " ORDER BY ts LIMIT 1", (ticker, b["ts"], b["ts"] + 900)).fetchone()
            if before and after and before[0] is not None and after[0] is not None:
                px_deltas.append(float(after[0]) - float(before[0]))
            windows.append({"ticker": ticker, "t0": _iso(a["ts"]), "t1": _iso(b["ts"]),
                            "forecast_from": a["forecast_value"], "forecast_to": b["forecast_value"],
                            "source": a.get("source")})
    real_weather = {"markets_n": 0, "series_prefixes": []}
    if _table(conn, "markets"):
        rows = conn.execute("SELECT ticker FROM markets WHERE category='Weather'").fetchall()
        real_weather["markets_n"] = len(rows)
        prefixes = Counter(r[0].split("-")[0] for r in rows)
        real_weather["series_prefixes"] = [{"series": k, "markets": v}
                                           for k, v in prefixes.most_common(10)]
    return {
        "seed_events_rows": len(events),
        "seed_events_distinct_tickers": sorted({e["ticker"] for e in events}),
        "seed_revision_rows": len(revisions),
        "seed_revision_rows_after_exact_dedupe": len(deduped),
        "seed_revision_windows": windows,
        "seed_forecast_deltas": [round(x, 3) for x in fc_deltas],
        "seed_price_deltas_in_900s_windows": [round(x, 4) for x in px_deltas],
        "seed_corr_forecast_delta_vs_price_delta": pearson(fc_deltas[:len(px_deltas)], px_deltas)
        if len(px_deltas) >= 3 else None,
        "real_weather_markets": real_weather,
        "live_revision_rows_for_real_tickers": 0,
        "verdict": ("Seed demo only: revisions exist solely for the synthetic KXHIGH-SEED-DEMO "
                    "ticker (duplicated rows, 6 seed ticks) so beta/correlation are not "
                    "estimable live. Real Weather markets (120) have ticks but zero forecast "
                    "revisions in the DB — the ticker->station mapping needed to join NWS "
                    "forecasts does not exist yet and was not invented. See open question Q4."),
    }


def prop_prob(player, line):
    mu = 0.5 * (float(player["season_ppg"] or 0) + float(player["career_ppg"] or 0))
    sd = float(player["season_sd"] or 0) or max(0.32 * mu, 1.0)
    return 1.0 - norm_cdf((float(line) - mu) / sd), round(mu, 3), round(sd, 3)


def daily_slate_and_props(conn, sample_logs_path=None):
    asof_row = conn.execute("SELECT max(ts) FROM price_ticks").fetchone() \
        if _table(conn, "price_ticks") else (None,)
    asof = float(asof_row[0]) if asof_row and asof_row[0] is not None else None
    asof_date = datetime.fromtimestamp(asof, tz=timezone.utc).date().isoformat() if asof else None
    sim_dis = {}
    if _table(conn, "simulations"):
        for r in conn.execute("SELECT game_id, disagreement, blended_home_win"
                              " FROM simulations ORDER BY id DESC"):
            sim_dis.setdefault(r["game_id"], {"disagreement": _f(r["disagreement"]),
                                              "blended_home_win": _f(r["blended_home_win"])})
    # disagreement fallback: latest AGREEMENT gate value per game (market-slate games
    # have no simulations rows; their headline disagreement lives in the gate value)
    gate_dis = {}
    if _table(conn, "validation_gates") and _table(conn, "signals"):
        for r in conn.execute(
                "SELECT s.game_id, g.value FROM signals s"
                " JOIN validation_gates g ON g.signal_id=s.id"
                " WHERE g.gate_name='AGREEMENT' ORDER BY s.id DESC"):
            gate_dis.setdefault(r["game_id"], _f(r["value"]))
    slate = []
    games = conn.execute(
        "SELECT * FROM games WHERE status='scheduled' ORDER BY date, game_id").fetchall() \
        if _table(conn, "games") else []
    for g in games:
        mkts = []
        linked_other_n = 0
        if _table(conn, "markets"):
            linked_other_n = conn.execute(
                "SELECT count(*) FROM markets WHERE game_id=?"
                " AND coalesce(market_kind,'')<>'moneyline'", (g["game_id"],)).fetchone()[0]
            for m in conn.execute(
                    "SELECT ticker, market_kind, side_team, yes_bid, yes_ask, yes_mid,"
                    " close_time, line FROM markets WHERE game_id=?"
                    " AND market_kind='moneyline'", (g["game_id"],)):
                close_ts = _parse_close(m["close_time"])
                mkts.append({"ticker": m["ticker"], "kind": m["market_kind"],
                             "side_team": m["side_team"], "yes_bid": m["yes_bid"],
                             "yes_ask": m["yes_ask"], "yes_mid": m["yes_mid"],
                             "line": m["line"], "close_time": m["close_time"],
                             "seconds_to_close_at_snapshot":
                             round(close_ts - asof, 1) if (close_ts and asof) else None})
        sim_entry = sim_dis.get(g["game_id"])
        if sim_entry is None and g["game_id"] in gate_dis:
            sim_entry = {"disagreement": gate_dis[g["game_id"]],
                         "blended_home_win": None,
                         "source": "latest AGREEMENT gate value"}
        slate.append({"game_id": g["game_id"], "date": g["date"], "league": g["league"],
                      "away_team": g["away_team"], "home_team": g["home_team"],
                      "status": g["status"], "source": g["source"],
                      "linked_non_moneyline_markets_n": linked_other_n,
                      "sim": sim_entry,
                      "surface": "projection_only" if g["source"] == "SEED_SYNTHETIC"
                      else "projection",
                      "markets": mkts})
    players = [dict(r) for r in conn.execute("SELECT * FROM players ORDER BY league, team, name")] \
        if _table(conn, "players") else []
    prop_markets = []
    if _table(conn, "markets"):
        for m in conn.execute(
                "SELECT ticker, title, category, yes_mid, yes_bid, yes_ask, line, side_team,"
                " close_time FROM markets WHERE market_kind='player_prop'"):
            close_ts = _parse_close(m["close_time"])
            prop_markets.append({"ticker": m["ticker"], "title": m["title"],
                                 "category": m["category"], "line": m["line"],
                                 "side_team": m["side_team"], "yes_bid": m["yes_bid"],
                                 "yes_ask": m["yes_ask"], "yes_mid": m["yes_mid"],
                                 "seconds_to_close_at_snapshot":
                                 round(close_ts - asof, 1) if (close_ts and asof) else None})
    legs = []
    for p in players:
        try:
            counts = json.loads(p.get("last10_over_counts") or "{}")
        except (TypeError, json.JSONDecodeError):
            counts = {}
        for key, cnt in counts.items():
            if cnt is None:
                continue
            try:
                line = float(str(key).rsplit("_", 1)[-1])
            except ValueError:
                continue
            p_over, mu, sd = prop_prob(p, line)
            legs.append({"player_id": p["player_id"], "name": p["name"], "team": p["team"],
                         "league": p["league"], "stat_line_key": key, "line": line,
                         "last10_over_count": int(cnt),
                         "empirical_clear_rate": round(cnt / 10.0, 3),
                         "beta_shrunk_prob": round((cnt + 1) / 12.0, 4),
                         "normal_model_prob": round(p_over, 4),
                         "blend_mu": mu, "sd": sd, "source": p["source"]})
    legs_sorted = sorted(legs, key=lambda x: (-x["last10_over_count"], -x["normal_model_prob"]))
    nine_of_ten = [x for x in legs_sorted if x["last10_over_count"] >= 9]
    rho_demo = {"measured_rho": None, "pairs": []}
    if sample_logs_path and Path(sample_logs_path).exists():
        sample = json.loads(Path(sample_logs_path).read_text())
        by_name = {p["name"]: p for p in sample.get("players", [])}
        names = list(by_name)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = by_name[names[i]], by_name[names[j]]
                pairs = [(1 if x > a["line"] else 0, 1 if y > b["line"] else 0)
                         for x, y in zip(a["last10"], b["last10"])]
                rho_demo["pairs"].append({"a": names[i], "b": names[j],
                                          "rho": rho_between_legs(pairs)})
        vals = [p["rho"] for p in rho_demo["pairs"] if p["rho"] is not None]
        rho_demo["measured_rho"] = round(statistics.fmean(vals), 4) if vals else None
        rho_demo["note"] = ("SAMPLE synthetic paired logs only — this measures the *method*, "
                            "not a live rho. Live rho requires player_game_stats rows (n=0).")
    parlay = None
    if len(nine_of_ten) >= 2:
        used_teams, chosen = set(), []
        for leg in nine_of_ten:
            if leg["team"] in used_teams:
                continue
            chosen.append(leg); used_teams.add(leg["team"])
            if len(chosen) == 2:
                break
        if len(chosen) == 2:
            p1 = chosen[0]["beta_shrunk_prob"]; p2 = chosen[1]["beta_shrunk_prob"]
            naive = p1 * p2
            parlay = {
                "legs": chosen,
                "naive_independence_prob": round(naive, 4),
                "copula_prob_rho_0.30_ASSUMED_not_measured": round(copula_joint(p1, p2, 0.30), 4),
                "copula_prob_rho_measured_sample": (
                    round(copula_joint(p1, p2, rho_demo["measured_rho"]), 4)
                    if rho_demo["measured_rho"] is not None else None),
                "fair_price_usd_naive": round(naive, 4),
                "source_label": ("SEED_SYNTHETIC players — DEMONSTRATION ONLY, do not bet. "
                                 "Live legs require verified player game logs (currently absent)."),
            }
    return {
        "snapshot_asof_ts": asof, "snapshot_asof_iso": _iso(asof),
        "snapshot_date": asof_date,
        "games_scheduled_n": len(slate),
        "slate": slate,
        "prop_markets": prop_markets,
        "players_n": len(players),
        "players_sources": dict(Counter(p["source"] for p in players)),
        "nine_of_ten_legs": nine_of_ten,
        "all_last10_legs_ranked": legs_sorted,
        "rho_measurement_demo": rho_demo,
        "daily_parlay_demo": parlay,
        "note": ("Price USD is the YES ask/mid stored at snapshot time; seconds are to the "
                 "market close_time from the same snapshot timestamp (reproducible, not live)."),
    }


def calibration_seed_only(conn):
    if not _table(conn, "games"):
        return {"n": 0}
    rows = []
    for s in conn.execute(
            "SELECT s.game_id, s.model_prob, s.market_prob, g.home_score, g.away_score,"
            " g.verified, g.source FROM signals s JOIN games g ON g.game_id=s.game_id"
            " WHERE g.status='final' AND g.home_score IS NOT NULL"):
        y = 1.0 if float(s["home_score"]) > float(s["away_score"]) else 0.0
        rows.append({"game_id": s["game_id"], "home_win": y,
                     "model_prob": s["model_prob"], "market_prob": s["market_prob"],
                     "verified": s["verified"], "source": s["source"]})
    def brier_ll(key):
        vals = [r for r in rows if r[key] is not None]
        if not vals:
            return None, None, 0
        b = statistics.fmean([(float(r[key]) - r["home_win"]) ** 2 for r in vals])
        ll = statistics.fmean([-(r["home_win"] * math.log(max(float(r[key]), 1e-9))
                                 + (1 - r["home_win"]) * math.log(max(1 - float(r[key]), 1e-9)))
                               for r in vals])
        return round(b, 4), round(ll, 4), len(vals)
    mb, ml, mn = brier_ll("model_prob")
    kb, kl, kn = brier_ll("market_prob")
    return {"n_final_game_signals": len(rows), "rows": rows[:20],
            "model_brier": mb, "model_logloss": ml, "model_n": mn,
            "market_brier": kb, "market_logloss": kl, "market_n": kn,
            "label": ("SEED_SYNTHETIC finals, verified=0 — method demo only. "
                      "No live calibration claim is possible until verified finals exist.")}


def correlations(conn, cfg):
    sig = [dict(r) for r in conn.execute("SELECT * FROM signals ORDER BY id")] \
        if _table(conn, "signals") else []
    passed, evs, bets, gaps, models = [], [], [], [], []
    by_sig_gates = defaultdict(int)
    if _table(conn, "validation_gates"):
        for r in conn.execute("SELECT signal_id, sum(passed) FROM validation_gates GROUP BY signal_id"):
            by_sig_gates[r[0]] = r[1] or 0
    for s in sig:
        passed.append(by_sig_gates.get(s["id"], 0))
        evs.append(s["ev_per_contract"])
        bets.append(1 if s["decision"] == "BET" else 0)
        models.append(s["model_prob"])
        gaps.append(abs(float(s["model_prob"] or 0) - float(s["price_usd"] or 0))
                    if s["model_prob"] is not None and s["price_usd"] is not None else None)
    px, sx = [], []
    if _table(conn, "price_ticks"):
        for r in conn.execute(
                "SELECT yes_mid, seconds_to_close FROM price_ticks"
                " WHERE source='kalshi_demo' AND yes_mid IS NOT NULL"
                " AND seconds_to_close IS NOT NULL AND seconds_to_close>=0"
                " ORDER BY id LIMIT 20000"):
            px.append(float(r["yes_mid"])); sx.append(float(r["seconds_to_close"]))
    return {
        "signals_n": len(sig),
        "corr_gates_passed_vs_ev": pearson(passed, evs),
        "corr_gates_passed_vs_is_bet": pearson(passed, bets),
        "corr_model_prob_vs_ev": pearson(models, evs),
        "corr_abs_edge_gap_vs_ev": pearson(gaps, evs),
        "corr_price_vs_seconds_to_close_ticks": pearson(px, sx),
        "ticks_sample_n": len(px),
        "note": ("Pearson on stored rows. Gates-vs-BET correlation is mechanically high "
                 "(the decision is computed from the gates) and is reported only to expose "
                 "that circularity — it is not skill evidence. Price-vs-time across unlike "
                 "contracts mostly reflects contract mix, hence the bucketed study above."),
    }


OPEN_QUESTIONS = [
    ("Q1", "Why are 8 of 10 canonical demo orders still `resting` — geo-block (L18), limit "
           "price never crossed, or no order-status sync? Which are actually filled?",
     "Read-only demo order-status sync from Actions egress; reconcile client_order_id -> "
     "Kalshi order id -> status/fill price. Expected gain: HIGH — resting exposure is "
     "currently unknowable, so realized performance is misstated arbitrarily."),
    ("Q2", "What is live calibration (model vs market log-loss) once verified finals exist?",
     "games.verified=0 for every row and market_resolutions/settlements are empty. Land the "
     "official per-game result feed (one row/game, quarter scores) and settle from it; then "
     "re-run calibration against verified rows. Gain: HIGH — every threshold (0.75 gate pass, "
     "EV>=0.03, tiers) is currently untuned to live outcomes."),
    ("Q3", "Do player props have any live edge without player_game_stats (currently 0 rows)?",
     "All 4 prop markets and all 60 players are SEED_SYNTHETIC. Need official game logs "
     "(stats.nba.com Tier-A or ESPN box scores) with provenance hashes before any prop bet. Gain: HIGH."),
    ("Q4", "How do NWS forecast revisions move real Kalshi weather prices?",
     "No ticker->station table exists and revisions exist only for a seed ticker. Build the "
     "verified mapping (station codes parsed from KXHIGH* tickers, checked against NWS "
     "gridpoints), store revisions with payload hashes, then event-study +-900s windows. Gain: HIGH for weather universe."),
    ("Q5", "Why does legacy-tree Estimator B repeat 0.6378, and who owns retiring the legacy tree?",
     "12 sims: B values {0.6378 x2, 0.6898, 0.5988, ...}; B blends the market prior by design "
     "and falls back when Elo rows are missing. Canonical Estimator B is player-rotation based "
     "and independent. Gain: MEDIUM — two systems of record invite blended misreads."),
    ("Q6", "Should estimator disagreement >0.15 hard-block (it currently only de-stakes to Low)?",
     "The only -$1.25 closed trade entered with disagreement 0.52 at 9/10 gates. Ablation: "
     "count BETs with AGREEMENT fail (see payload) and their forward outcomes once Q2 lands. Gain: MEDIUM-HIGH."),
    ("Q7", "Does the A1 price-floor/gap-cap guard (price>=$0.10, gap<=0.20) remove edge or remove noise?",
     "Guarded re-pricing in this payload: bets_blocked_by_A1_guard_n. Answer OOS after Q1/Q2. Gain: MEDIUM."),
    ("Q8", "Is fee_rate=0.07 on price*(1-price) the actual Kalshi fee schedule?",
     "Legacy demo positions recorded real fees_paid (e.g. $1.59 on one event). Reconcile "
     "assumed vs paid fees per trade from read-only demo fills. Gain: MEDIUM — EV sign flips near threshold."),
    ("Q9", "Why do 4,242 price moves have zero news URLs, and what explains >=$0.10 jumps?",
     "news_status is NO_NEWS_FOUND throughout. Either the news lookup never ran in the "
     "collect path or it cannot resolve; jumps without attribution cannot be traded on. Gain: MEDIUM."),
    ("Q10", "Why are there negative seconds_to_close ticks (min -14,674s)?",
     "Close-time parsing or clock skew in the collector. Fix at ingestion (reject/clamp with "
     "a limitations row) or every time-to-close bucket is contaminated. Gain: LOW-MEDIUM, cheap."),
    ("Q11", "Why does the suggestions table contain 13 identical 'collect more OOS games' rows?",
     "Suggestion generation is not deduped by title+status; the OOS counter it cites stayed 0 "
     "because no settlement labels exist (Q2). Dedupe + wire the counter to verified finals. Gain: LOW."),
    ("Q12", "Should RISK_LIMITS be split? It passes for only 42/193 signals and bundles auth, "
           "daily cap, duplicates and execution-readiness into one binary gate.",
     "A bundled gate hides *why* 78% fail. Split into AUTH_READY / DAILY_CAP / DUPLICATE_GUARD "
     "sub-rows (still 10 weighted gates by pre-registered amendment). Gain: MEDIUM — better ablation."),
    ("Q13", "What are the measured per-league home-win rates pinning HCA, outside fallback constants?",
     "FALLBACK_HOME_WIN_RATE values are league approximations flagged in limitations. Recompute "
     "from official results (traditional+opponent+advanced pages) per league/season. Gain: MEDIUM."),
    ("Q14", "How large is the injury win-probability swing really? Simulations show inj_swing~0 "
           "because only 20 injury rows / 2 players are stored.",
     "Ingest the full official injury PDFs daily, diff consecutive reports, and re-run the "
     "game-flow trajectory. Gain: MEDIUM for NBA/NCAABB slates."),
    ("Q15", "Why do NHL/MLB/Soccer/Esports/Crypto markets (thousands of rows) sit outside the "
           "declared universes, and should categories be pruned at ingestion?",
     "Category drift inflates tick storage (the 100MB DB incident) and mix-contaminates "
     "time-price stats. Enforce category allowlist at collect time. Gain: LOW-MEDIUM, saves "
     "the single-writer bot from re-hitting file-size limits."),
    ("Q16", "Why are retained ticks too sparse around exits to replay exit rules (trade #1: "
           "1 post-entry tick)?",
     "The collector polls on cron and dedupes/prunes; the $0.02->$0.01 print that triggered "
     "the real exit is gone. Retain all ticks for tickers with open positions (or event-time "
     "snapshots at exit evaluation) so exit rules can be counterfactually tested. Gain: MEDIUM — "
     "exit discipline is currently unfalsifiable from stored data."),
]


def build_open_questions(ablation, staking, trades_info):
    return [{"id": qid, "question": q, "how_to_answer": how}
            for qid, q, how in OPEN_QUESTIONS]


def build_payload(db_path, sample_logs_path=None):
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    cfg = Config()
    try:
        ledger = verify_chain(conn)
    except Exception as e:
        ledger = {"ok": False, "reason": f"verify raised {type(e).__name__}: {e}"}
    counts = {}
    for t in ("signals", "validation_gates", "trades", "games", "markets",
              "price_ticks", "price_moves", "simulations", "players",
              "team_stats", "injuries", "weather_events", "weather_revisions",
              "preregistrations", "ledger", "suggestions", "settlements",
              "market_resolutions", "player_game_stats"):
        if _table(conn, t):
            counts[t] = conn.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
    ablation = gate_ablation(conn)
    trades_info = trade_analysis(conn)
    staking = staking_standardization(conn, cfg)
    payload = {
        "session": SESSION,
        "generated_from_db": str(db_path),
        "db_read_only": True,
        "ledger_verification": ledger,
        "table_counts": counts,
        "config": {"bankroll_usd": cfg.bankroll_usd, "unit_usd": cfg.unit_usd,
                   "max_units_per_trade": cfg.max_units_per_trade,
                   "min_gate_fraction": cfg.min_gate_fraction,
                   "fee_rate": cfg.fee_rate,
                   "min_ev_per_contract_usd": cfg.min_ev_per_contract_usd},
        "gate_ablation": ablation,
        "trades": trades_info,
        "event_rankings": event_rankings(conn),
        "staking_standardization": staking,
        "exit_counterfactual": exit_counterfactual(conn, cfg),
        "time_price": time_price_study(conn),
        "weather": weather_study(conn),
        "daily_slate": daily_slate_and_props(conn, sample_logs_path),
        "calibration": calibration_seed_only(conn),
        "correlations": correlations(conn, cfg),
        "open_questions": build_open_questions(ablation, staking, trades_info),
        "surfaces": {
            "projection": ("Safe to publish now: slate, disagreement headline, seed/demo "
                           "simulations, price-time and weather studies. Labelled PROJECTION."),
            "bet": ("Gated surface only: signals passing >=8/10 weighted gates incl. hard "
                    "gates, standardized 1-unit tiers, A1 guards, demo-only execution. "
                    "Nothing in this payload places or implies a live order from this sandbox."),
        },
    }
    conn.close()
    return payload


# ---------------------------------------------------------------- rendering
def _md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)


def _fmt(x, nd=4):
    return "n/a" if x is None else (f"{x:.{nd}f}" if isinstance(x, float) else str(x))


def render_trade_report(p):
    cfg, tr = p["config"], p["trades"]
    L = []
    L.append("# TRADE ANALYSIS & STRATEGY RESEARCH — session sh670aea0a (2026-12-28)")
    L.append("")
    L.append(f"**Provenance.** Source DB `{p['generated_from_db']}` opened **read-only**; "
             f"ledger verification: `{p['ledger_verification']}`. Table counts: "
             + ", ".join(f"{k}={v}" for k, v in sorted(p["table_counts"].items())) + ".")
    L.append("")
    L.append("This sandbox cannot reach Kalshi/ESPN/weather hosts (TLS reset; only github.com + "
             "package registries resolve — see LIMITATIONS_AND_FLAGGED_REVIEW__sh670aea0a.md L1). "
             "The read-only demo auth check therefore ran with **no credentials present** and correctly "
             "returned `authenticated:false` without attempting any order. All live-data figures below "
             "come from the committed DB snapshot (collected by Actions runners); seed/synthetic rows "
             "are labelled and never counted as live evidence.")
    L.append("")
    L.append("## 1. Headline numbers")
    L.append("")
    L.append(_md_table(["Metric", "Value"], [
        ["Signals evaluated (canonical DB)", p["gate_ablation"]["signals_n"]],
        ["Gates per signal", "10 (weighted profile) — threshold >=75% = 8/10, hard gates must pass"],
        ["BET signals", p["gate_ablation"]["bets_n"]],
        ["Signals >=8/10 (incl. hard-blocked)", p["gate_ablation"]["signals_ge_8_of_10_n"]],
        ["Trades placed (demo, canonical)", tr["n_total"]],
        ["Closed with realized PnL", f"{tr['n_closed_with_pnl']} (wins {tr['closed_wins']}, losses {tr['closed_losses']})"],
        ["Realized PnL (closed)", f"${tr['realized_pnl_usd']:+.2f}"],
        ["Resting (unfilled) trades", f"{tr['n_resting']} — exposure ${tr['resting_exposure_usd']:.2f} at entry prices"],
        ["1 unit", f"${cfg['unit_usd']:.2f} = 1% of ${cfg['bankroll_usd']:.0f} demo bankroll; max 1.00 unit/event"]]))
    L.append("")
    L.append("## 2. Ranked trades (best → worst by realized PnL)")
    L.append("")
    rows = []
    for tid in tr["ranked_by_pnl_desc"]:
        t = next(x for x in tr["trades"] if x["id"] == tid)
        rows.append([t["id"], t["ticker"], t["league"], t["status"], t["contracts"],
                     _fmt(t["price_usd"], 2), _fmt(t["stake_usd"], 2), _fmt(t["pnl_usd"], 2),
                     _fmt(t["roi_on_stake"], 3), f"{t['gates_passed']}/{t['gates_total']}", t["hold_seconds"]])
    L.append(_md_table(["#", "Ticker", "League", "Status", "Contracts", "Entry $", "Stake $",
                        "PnL $", "ROI", "Gates", "Hold s"], rows))
    L.append("")
    L.append("Resting trades sort last (no PnL) — that is a data gap, not a ranking. ROI is "
             "undefined until fills/settlements are synced (Q1/Q2).")
    L.append("")
    L.append("### 2.1 Every trade: entry & exit reasoning (verbatim)")
    for t in tr["trades"]:
        L.append("")
        L.append(f"#### Trade #{t['id']} — `{t['ticker']}` ({t['status']}, {t['gates_passed']}/{t['gates_total']} gates)")
        L.append(f"- Size: {t['contracts']} contracts @ ${t['price_usd']:.2f} = ${t['stake_usd']:.2f} "
                 f"({t['units']} unit(s)); strategy `{t['strategy_id']}`; source `{t['source']}`.")
        if t["flags"]:
            L.append("- **Flags (this session):** " + "; ".join(t["flags"]) + ".")
        L.append(f"- **Entry:** {t['entry_reason']}")
        L.append(f"- **Exit:** {t['exit_reason'] or '— (still open/resting; no exit evaluated to a fill)'}")
        sig = t["signal"] or {}
        gl = ", ".join(f"{n}={'PASS' if g['passed'] else 'FAIL'}({g['value']})"
                       for n, g in t["gates"].items())
        L.append(f"- **Signal #{sig.get('id')} gates:** {gl}")
    L.append("")
    L.append("### 2.2 Lessons from the two closed trades")
    L.append("- **Trade #1 (-$1.25):** bought 125 contracts at $0.02 (penny price, model-vs-ask gap "
             "0.24, disagreement 0.52 — AGREEMENT failed) and was hard-stopped at $0.01. The $0.01 "
             "adverse move was one cent of noise; realized exit lost more than the move (spread/fees "
             "on 125 contracts). Fixes already in canonical config: v3 penny guard (hard stop needs "
             ">=$0.05 adverse) and A1 price floor/gap cap on the bet surface. §6 replays the guard "
             "on stored ticks.")
    L.append("- **Trade #2 (+$0.66):** exited THESIS_INVALIDATED at $0.50 vs $0.39 entry because "
             "frozen-model EV turned negative — yet the exit *banked* a gain. Lesson: "
             "thesis-invalidation exits are correct discipline even when profitable; do not "
             "hindsight-relabel them as mistakes. The profitable exit while EV<0 is the system working.")
    L.append("")
    L.append("## 3. Ranked event types / strategies / leagues")
    L.append("")
    L.append("### 3.1 Strategies ranked by mean EV per signal")
    L.append(_md_table(["Strategy", "Signals", "Bets", "Bet rate", "Avg EV $", "Avg model p"],
        [[r["group"], r["signals"], r["bets"], _fmt(r["bet_rate"], 3), _fmt(r["avg_ev"]), _fmt(r["avg_model_prob"])]
         for r in p["event_rankings"]["by_strategy_ranked_by_avg_ev"]]))
    L.append("")
    L.append("### 3.2 Leagues ranked by mean EV per signal (game-linked signals)")
    L.append(_md_table(["League", "Signals", "Bets", "Bet rate", "Avg EV $"],
        [[r["group"], r["signals"], r["bets"], _fmt(r["bet_rate"], 3), _fmt(r["avg_ev"])]
         for r in p["event_rankings"]["by_league_ranked_by_avg_ev"]]))
    L.append("")
    L.append(_md_table(["League (trades)", "Trades", "Realized PnL $", "Wins w/ PnL"],
        [[r["league"], r["trades"], _fmt(r["realized_pnl_usd"], 2), r["wins_with_pnl"]]
         for r in p["event_rankings"]["trades_by_league"]]))
    L.append("")
    L.append("All canonical trades are NBA market-slate; league ranking by realized PnL is therefore "
             "a single-row table until other leagues pass provenance live. Mid-table EV ranks "
             "reflect seed-game signals — seed rows are not performance evidence.")
    L.append("")
    L.append("## 4. Validation-gate ablation (10 gates, >=8/10 + hard gates to bet)")
    L.append("")
    L.append(_md_table(["Gate", "n", "Pass rate", "Pass|BET", "Pass|REJECT", "Mean EV|pass", "Mean EV|fail"],
        [[g["gate"], g["n"], _fmt(g["pass_rate"], 3), _fmt(g["pass_rate_among_bets"], 3),
          _fmt(g["pass_rate_among_rejects"], 3), _fmt(g["mean_ev_when_pass"]), _fmt(g["mean_ev_when_fail"])]
         for g in p["gate_ablation"]["gates"]]))
    L.append("")
    L.append(f"Signals reaching >=8/10: {p['gate_ablation']['signals_ge_8_of_10_n']}; of those, "
             f"{p['gate_ablation']['hard_gate_blocked_ge8_n']} were blocked by hard gates "
             f"(PROVENANCE/RISK_LIMITS) and never became bets. Constant (zero-information) gates: "
             f"{', '.join(p['gate_ablation']['constant_gates']) or 'none'}. Mean gates passed: "
             f"{p['gate_ablation']['mean_gates_passed']}. " + p["gate_ablation"]["note"])
    L.append("")
    L.append("Rejected-signal reasoning is stored per signal (`decision_reason` + all 10 gate rows). "
             "Every signal re-priced under the standardized ladder is in "
             "`sh670aea0a__payload.json` → `staking_standardization.rows`.")
    L.append("")
    L.append("## 5. Standardized 1-unit confidence betting (per event)")
    st = p["staking_standardization"]
    L.append(st["rule"])
    L.append("")
    L.append(_md_table(["Population", "Tier histogram (units)"], [
        ["All signals", json.dumps(st["tier_histogram_all_signals"])],
        ["All signals + A1 guard", json.dumps(st["tier_histogram_guarded_all_signals"])],
        ["BET signals only", json.dumps(st["tier_histogram_bets_only"])]]))
    L.append("")
    L.append(f"- Stored-vs-standardized unit mismatches (legacy ladder era): {st['stored_vs_standardized_unit_mismatches_n']} signals.")
    L.append(f"- BETs the A1 guard would block today: {st['bets_blocked_by_A1_guard_n']} (penny price or gap>{MAX_EDGE_GAP}).")
    L.append(f"- Exposure if all historical BETs were re-tiered: {st['standardized_units_bets_sum']} units unguarded → "
             f"{st['guarded_units_bets_sum']} units guarded (at ${cfg['unit_usd']:.2f}/unit).")
    L.append("- Every historical canonical BET tiers **Low (0.25u)** because estimator disagreement "
             "at entry was 0.17–0.52 — the ladder is doing its job: disagreement de-stakes "
             "automatically. No signal in the DB earns High/Medium today; that is the honest "
             "confidence statement, and the dashboard headline is disagreement, not the blend.")
    L.append("")
    L.append("## 6. Exit-rule counterfactual (penny guard tested on stored ticks)")
    ex = p["exit_counterfactual"]
    L.append(_md_table(["#", "Ticker", "Entry $", "Ticks", "v3 (guard) first exit",
                        "v2 (no guard) first exit", "Guard changes?", "Actual PnL $"],
        [[r["trade_id"], r["ticker"], _fmt(r["entry_price"], 2), r["ticks_replayed"],
          f"{r['v3_penny_guard']['rule']} @ {_fmt(r['v3_penny_guard']['held_price'], 2)}",
          f"{r['v2_no_penny_guard']['rule']} @ {_fmt(r['v2_no_penny_guard']['held_price'], 2)}",
          "YES" if r["guard_changes_outcome"] else "no", _fmt(r["actual_pnl_usd"], 2)]
         for r in ex["trades"]]))
    L.append("")
    L.append(f"Guard changes the first-exit decision for {ex['n_guard_changes_first_exit']} trade(s). " + ex["note"])
    L.append("")
    L.append("## 7. Correlations")
    co = p["correlations"]
    L.append(_md_table(["Pair", "Pearson r", "n"], [
        ["Gates passed vs EV/contract", co["corr_gates_passed_vs_ev"], co["signals_n"]],
        ["Gates passed vs is-BET (circular by construction)", co["corr_gates_passed_vs_is_bet"], co["signals_n"]],
        ["Model prob vs EV", co["corr_model_prob_vs_ev"], co["signals_n"]],
        ["|Model-price| gap vs EV", co["corr_abs_edge_gap_vs_ev"], co["signals_n"]],
        ["Tick price vs seconds-to-close", co["corr_price_vs_seconds_to_close_ticks"], co["ticks_sample_n"]]]))
    L.append("")
    L.append(co["note"])
    L.append("")
    L.append("## 8. Calibration (seed finals only — method demo)")
    cal = p["calibration"]
    L.append(f"n={cal.get('model_n')} SEED final-game signals. Model Brier/log-loss: "
             f"{cal.get('model_brier')}/{cal.get('model_logloss')}; market: "
             f"{cal.get('market_brier')}/{cal.get('market_logloss')}. {cal.get('label')}")
    L.append("")
    w, tp, ds = p["weather"], p["time_price"], p["daily_slate"]
    L.append("## 9. Weather, time×price, slate, parlays (summaries)")
    L.append(f"- **Weather:** {w['verdict']}")
    L.append(f"- **Time×price:** {tp['n_ticks']} kalshi_demo ticks / {tp['n_tickers']} tickers "
             f"({tp['ts_min']} → {tp['ts_max']}); lag-1 autocorr of mid changes r={tp['lag1_autocorr_of_mid_changes']} "
             f"(n={tp['autocorr_pairs_n']}); {tp['price_moves_n']} moves >=$0.10 recorded, "
             f"{tp['moves_with_news_urls_n']} with news URLs.")
    L.append(f"- **Slate snapshot:** {ds['games_scheduled_n']} scheduled games at {ds['snapshot_asof_iso']}; "
             f"{len(ds['nine_of_ten_legs'])} nine-of-ten prop legs (all SEED_SYNTHETIC — demonstration only). "
             "Full price-USD × seconds tables: `sh670aea0a__DAILY_SLATE_PRICE_TIME.md`.")
    L.append("")
    L.append("## 10. Questions that would most increase performance (ranked)")
    for q in p["open_questions"]:
        L.append(f"{q['id']}. **{q['question']}**\n   - How to answer: {q['how_to_answer']}")
    L.append("")
    L.append("## 11. Suggestions tested here → implemented / rejected")
    L.append("- **IMPLEMENTED (this session):** A1-guarded 1-unit re-pricing of every signal (§5, "
             "payload rows) — penny/gap bets visibly separated from tiered bets; v3 penny-guard "
             "counterfactual test (§6) — replay inconclusive on sparse retained ticks, guard "
             "retained on recorded-arithmetic evidence (Q16); file-registry repair (2 missing "
             "script entries) restoring a green suite; projection/bet surface split in the dashboard "
             "(disagreement headline, blend beneath).")
    L.append("- **TESTED, NOT YET ADOPTED (needs Q1/Q2 data):** hard-blocking disagreement>0.15 (Q6) "
             "and splitting RISK_LIMITS (Q12) — both change frozen pre-registrations, so they are "
             "drafted as amendments (`sh670aea0a__preregistration_amendment.md`), not silently edited in.")
    L.append("- **REJECTED as evidence:** seed calibration (§8), sample-log measured rho, and "
             "legacy-tree portfolio blending — each labelled demo/method-only above.")
    L.append("")
    L.append("## 12. Reproduce")
    L.append("```bash\npython sh_670aea0a/sh670aea0a__session_analysis.py --db data/savehumanity.db\n```")
    L.append("")
    L.append(f"Generated by `{SESSION}`; companion payload: `sh670aea0a__payload.json`. "
             "No real-money orders. Kalshi demo only.")
    return "\n".join(L) + "\n"


def render_slate_report(p):
    ds, tp = p["daily_slate"], p["time_price"]
    L = ["# Daily slate — price (USD) × time (seconds) — sh670aea0a (2026-12-28)", ""]
    L.append(f"Snapshot as-of: **{ds['snapshot_asof_iso']}** (max `price_ticks.ts` in the committed "
             "DB; reproducible snapshot, not a live quote). Seconds = market `close_time` − snapshot "
             "time. This file is the **PROJECTION** surface; nothing here is a bet recommendation "
             "without the 10-gate evaluation in the main report.")
    L.append("")
    L.append("## Full-game markets by scheduled game")
    L.append("")
    rows = []
    for g in ds["slate"]:
        sim = g["sim"] or {}
        for m in g["markets"]:
            rows.append([g["date"], g["league"], f"{g['away_team']} @ {g['home_team']}",
                         m["ticker"], m["kind"] or "—", m["side_team"] or "—",
                         _fmt(m["yes_bid"], 2), _fmt(m["yes_ask"], 2), _fmt(m["yes_mid"], 2),
                         m["seconds_to_close_at_snapshot"],
                         _fmt(sim.get("disagreement")) if sim else "n/a", g["source"]])
    if not rows:
        rows = [["(no game-linked markets in snapshot)"] + [""] * 11]
    L.append(_md_table(["Date", "League", "Game", "Ticker", "Kind", "Side", "Yes bid $",
                        "Yes ask $", "Yes mid $", "Sec to close", "Disagreement", "Game source"], rows))
    L.append("")
    L.append("## Player props on the board (explicit prop markets)")
    L.append("")
    rows = [[m["ticker"], m["title"], _fmt(m["line"], 1), _fmt(m["yes_bid"], 2),
             _fmt(m["yes_ask"], 2), _fmt(m["yes_mid"], 2), m["seconds_to_close_at_snapshot"]]
            for m in ds["prop_markets"]]
    L.append(_md_table(["Ticker", "Prop", "Line", "Bid $", "Ask $", "Mid $", "Sec to close"],
                       rows or [["(none)"] * 7]))
    L.append("")
    L.append(f"## Players clearing their line in 9+ of last 10 games (n={len(ds['nine_of_ten_legs'])})")
    L.append("")
    L.append(f"Player sources in DB: {json.dumps(ds['players_sources'])} — **seed/synthetic; "
             "demonstration legs, not betting information** until official logs land (Q3).")
    L.append("")
    rows = [[x["name"], x["team"], x["league"], x["stat_line_key"], x["last10_over_count"],
             _fmt(x["empirical_clear_rate"], 2), _fmt(x["beta_shrunk_prob"]), _fmt(x["normal_model_prob"])]
            for x in ds["nine_of_ten_legs"]]
    L.append(_md_table(["Player", "Team", "League", "Line key", "Last-10 over", "Empirical",
                        "Beta-shrunk p", "Normal p (season+career)"], rows or [["(none)"] * 8]))
    L.append("")
    par = ds["daily_parlay_demo"]
    L.append("## Daily parlay (9-of-10 legs) — naive product beside rho pricing")
    L.append("")
    if par:
        L.append(_md_table(["Leg", "Line", "Last-10", "p used"],
            [[x["name"], x["stat_line_key"], x["last10_over_count"], _fmt(x["beta_shrunk_prob"])]
             for x in par["legs"]]))
        L.append("")
        L.append(f"- Naive independence joint: **{par['naive_independence_prob']}** (fair price ${par['fair_price_usd_naive']:.2f}).")
        L.append(f"- Gaussian-copula joint at rho=0.30 (**assumed**, sensitivity only): **{par['copula_prob_rho_0.30_ASSUMED_not_measured']}**.")
        L.append(f"- Gaussian-copula joint at measured rho from SAMPLE paired logs: **{par['copula_prob_rho_measured_sample']}** "
                 f"(rho={ds['rho_measurement_demo']['measured_rho']}; synthetic method demo).")
        L.append(f"- {par['source_label']}")
    else:
        L.append("No two nine-of-ten legs from different teams in current data; no parlay priced.")
    L.append("")
    L.append("Measured-rho method (canonical `rho_between_legs`, Pearson on binary clear indicators) "
             f"runs on the labelled SAMPLE paired logs in the payload ({len(ds['rho_measurement_demo']['pairs'])} pairs). "
             "Live measurement needs `player_game_stats` rows — currently zero.")
    L.append("")
    L.append("## Price as a function of time (seconds to close)")
    L.append("")
    L.append(_md_table(["Seconds-to-close bucket", "Ticks", "Mean |Δmid| $", "Median |Δmid| $", "Mean spread $"],
        [[b["seconds_to_close_bucket"], b["n_ticks"], _fmt(b["mean_abs_mid_change_usd"], 5),
          _fmt(b["median_abs_mid_change_usd"], 5), _fmt(b["mean_spread_usd"], 5)] for b in tp["buckets"]]))
    L.append("")
    L.append(f"Lag-1 autocorrelation of mid changes: r={tp['lag1_autocorr_of_mid_changes']} "
             f"(n={tp['autocorr_pairs_n']} consecutive tick pairs). Moves >=$0.10: {tp['price_moves_n']} "
             f"recorded, {tp['moves_with_news_urls_n']} with news URLs (Q9).")
    L.append("")
    L.append("### Largest recorded moves")
    L.append(_md_table(["Ticker", "Move $", "From → To", "News status"],
        [[m["ticker"], _fmt(m["move_usd"], 3), f"{m['from']} → {m['to']}", m["news_status"]]
         for m in tp["top_abs_moves"][:10]]))
    L.append("")
    return "\n".join(L) + "\n"


def render_dashboard(p):
    e = html.escape
    tr, ab, st = p["trades"], p["gate_ablation"], p["staking_standardization"]
    ds, tp, w = p["daily_slate"], p["time_price"], p["weather"]
    kpis = [("Signals", ab["signals_n"]), ("BETs", ab["bets_n"]),
            ("Demo trades", tr["n_total"]), ("Closed PnL", f"${tr['realized_pnl_usd']:+.2f}"),
            ("Resting", tr["n_resting"]),
            ("Ledger OK", "YES" if p["ledger_verification"].get("ok") else "NO")]
    kpi_html = "".join(f'<div class="kpi"><b>{e(str(v))}</b><span>{e(k)}</span></div>'
                       for k, v in kpis)
    def tbl(headers, rws, cls=""):
        head = "".join(f"<th>{e(h)}</th>" for h in headers)
        body = "".join("<tr>" + "".join(f"<td>{e(str(x))}</td>" for x in r) + "</tr>" for r in rws)
        return f'<table class="{cls}"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'
    trade_rows = []
    for tid in tr["ranked_by_pnl_desc"]:
        t = next(x for x in tr["trades"] if x["id"] == tid)
        trade_rows.append([t["id"], t["ticker"], t["status"], t["contracts"],
                           _fmt(t["price_usd"], 2), _fmt(t["stake_usd"], 2),
                           _fmt(t["pnl_usd"], 2), _fmt(t["roi_on_stake"], 3),
                           f"{t['gates_passed']}/{t['gates_total']}"])
    gate_rows = [[g["gate"], g["n"], _fmt(g["pass_rate"], 3), _fmt(g["pass_rate_among_bets"], 3),
                  _fmt(g["mean_ev_when_pass"]), _fmt(g["mean_ev_when_fail"])] for g in ab["gates"]]
    slate_rows = []
    for g in ds["slate"][:12]:
        sim = g["sim"] or {}
        slate_rows.append([g["date"], g["league"], f"{g['away_team']} @ {g['home_team']}",
                           _fmt(sim.get("disagreement")) if sim else "n/a",
                           _fmt(sim.get("blended_home_win")) if sim else "n/a", g["source"]])
    # slate disagreement may be absent for market-slate games; enrich with AGREEMENT gate values
    bucket_rows = [[b["seconds_to_close_bucket"], b["n_ticks"],
                    _fmt(b["mean_abs_mid_change_usd"], 5), _fmt(b["mean_spread_usd"], 5)]
                   for b in tp["buckets"]]
    q_html = "".join(f"<li><b>{e(q['id'])}.</b> {e(q['question'])}<br><small>{e(q['how_to_answer'])}</small></li>"
                     for q in p["open_questions"])
    max_ticks = max((b["n_ticks"] for b in tp["buckets"]), default=1) or 1
    bars = "".join(
        f'<div class="bar-row"><span>{e(b["seconds_to_close_bucket"])}</span>'
        f'<div class="bar" style="width:{max(1, round(100*b["n_ticks"]/max_ticks))}%"></div>'
        f'<em>{b["n_ticks"]}</em></div>' for b in tp["buckets"])
    css = ("body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:0;"
           "background:#0b1220;color:#e6edf3}header{padding:24px 28px;background:#111c33;"
           "border-bottom:3px solid #2f81f7}h1{margin:0 0 6px;font-size:24px}"
           ".sub{color:#9db4d0;font-size:13px}main{padding:20px 28px 40px;max-width:1180px;margin:auto}"
           ".kpis{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;margin:16px 0}"
           ".kpi{background:#16233c;border:1px solid #26395e;border-radius:10px;padding:12px}"
           ".kpi b{display:block;font-size:20px}.kpi span{color:#9db4d0;font-size:12px}"
           "section{background:#101a2e;border:1px solid #26395e;border-radius:12px;padding:16px 18px;margin:16px 0}"
           "h2{margin:2px 0 10px;font-size:18px}.tag{font-size:11px;padding:2px 8px;border-radius:99px;"
           "vertical-align:middle}.proj{background:#1f6feb}.bet{background:#238636}"
           "table{border-collapse:collapse;width:100%;font-size:12.5px}th,td{padding:6px 8px;"
           "border-bottom:1px solid #26395e;text-align:left}th{color:#9db4d0}"
           ".bar-row{display:flex;align-items:center;gap:10px;margin:6px 0;font-size:12px}"
           ".bar-row span{width:170px}.bar{height:14px;background:#2f81f7;border-radius:4px}"
           "small{color:#9db4d0}li{margin:8px 0}footer{color:#9db4d0;font-size:12px;padding:0 28px 28px}"
           "code{background:#0b1220;padding:1px 5px;border-radius:4px}"
           "@media(max-width:760px){.kpis{grid-template-columns:repeat(2,1fr)}}")
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SaveHumanity — Trade Analysis &amp; Strategy Research (sh670aea0a)</title><style>{css}</style></head>
<body><header><h1>SaveHumanity — self-improving research &amp; trading system</h1>
<div class="sub">Session arena/670aea0a · 2026-12-28 · Kalshi <b>DEMO only</b> · snapshot {e(str(ds['snapshot_asof_iso']))} · ledger {e(json.dumps(p['ledger_verification']))}</div>
<div class="kpis">{kpi_html}</div></header><main>
<section><h2>How to read this page <span class="tag proj">PROJECTION</span> vs <span class="tag bet">BET</span></h2>
<p><b>Projection</b> is safe to publish now: slate, dual-estimator <b>disagreement headline</b> (blend underneath, never the headline), price×time and weather studies. <b>Bet</b> is gated: only signals passing ≥8/10 weighted gates including hard gates, sized by the standardized 1-unit ladder, may appear there. The two surfaces are never mixed.</p>
<h3>Projection — upcoming slate (disagreement first)</h3>
{tbl(["Date","League","Game","Disagreement |A-B|","Blend home p (beneath)","Source"], slate_rows)}
<p><small>Seed-synthetic games are labelled in Source and are projection-only by construction. Market-slate games without stored simulations show n/a here; their per-signal disagreement is in the payload staking rows.</small></p></section>
<section><h2>Bet surface — every canonical demo trade, ranked <span class="tag bet">GATED</span></h2>
{tbl(["#","Ticker","Status","Contracts","Entry $","Stake $","PnL $","ROI","Gates"], trade_rows)}
<p>Full entry/exit reasoning for every trade: <code>sh670aea0a__TRADE_ANALYSIS_AND_STRATEGY_RESEARCH.md</code> §2.1. Resting = unfilled (Q1).</p></section>
<section><h2>Validation gates — ablation (10 per event, ≥75% to bet)</h2>
{tbl(["Gate","n","Pass rate","Pass|BET","Mean EV|pass","Mean EV|fail"], gate_rows)}
<p><small>Constant gates: {e(', '.join(ab['constant_gates']) or 'none')}. {e(ab['note'])}</small></p></section>
<section><h2>Standardized 1-unit staking</h2>
<p>1 unit = ${e(str(p['config']['unit_usd']))} (1% bankroll), max 1.00/event. Tiers: High 1.00u / Medium 0.50u / Low 0.25u by disagreement + after-fee EV; Kelly cross-check only. All-signals histogram: <code>{e(json.dumps(st['tier_histogram_all_signals']))}</code>; with A1 penny/gap guard: <code>{e(json.dumps(st['tier_histogram_guarded_all_signals']))}</code>.</p></section>
<section><h2>Price as a function of time (seconds to close)</h2>{bars}
{tbl(["Bucket","Ticks","Mean |Δmid| $","Mean spread $"], bucket_rows)}
<p><small>{tp['n_ticks']} demo ticks · lag-1 autocorr r={e(str(tp['lag1_autocorr_of_mid_changes']))} · {tp['price_moves_n']} ≥$0.10 moves, {tp['moves_with_news_urls_n']} with news URLs.</small></p></section>
<section><h2>Weather markets</h2><p>{e(w['verdict'])}</p></section>
<section><h2>Questions that would most increase performance</h2><ol>{q_html}</ol></section>
</main><footer>Generated read-only from <code>data/savehumanity.db</code> by <code>sh_670aea0a/sh670aea0a__session_analysis.py</code>. No real-money orders; no credentials in this sandbox (read-only auth check logs <code>authenticated:false</code> by design). Seed/sample figures are labelled demo-only.</footer>
</body></html>
"""


def main(argv=None):
    ap = argparse.ArgumentParser(description="sh670aea0a session analysis (read-only)")
    ap.add_argument("--db", default=str(ROOT / "data" / "savehumanity.db"))
    ap.add_argument("--sample-logs",
                    default=str(ROOT / "data" / "sample_player_logs__sh-84eb2b0337ee94c1.json"))
    ap.add_argument("--out-dir", default=str(Path(__file__).resolve().parent))
    args = ap.parse_args(argv)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    payload = build_payload(args.db, args.sample_logs)
    (out / "sh670aea0a__payload.json").write_text(
        json.dumps(payload, indent=1, default=str), encoding="utf-8")
    (out / "sh670aea0a__TRADE_ANALYSIS_AND_STRATEGY_RESEARCH.md").write_text(
        render_trade_report(payload), encoding="utf-8")
    (out / "sh670aea0a__DAILY_SLATE_PRICE_TIME.md").write_text(
        render_slate_report(payload), encoding="utf-8")
    (out / "sh670aea0a__dashboard.html").write_text(
        render_dashboard(payload), encoding="utf-8")
    print(json.dumps({"session": SESSION, "db": args.db,
                      "signals": payload["gate_ablation"]["signals_n"],
                      "bets": payload["gate_ablation"]["bets_n"],
                      "trades": payload["trades"]["n_total"],
                      "ledger_ok": payload["ledger_verification"].get("ok"),
                      "out_dir": str(out)}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

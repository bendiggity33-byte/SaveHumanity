"""Session arena/ff24f1a9 (Issue #261) — time x price, weather-revision,
gate-ablation and 1-unit staking audit on the canonical DB (read-only predates
backfill except category field), plus today's-slate builder.

Pure-stdlib, deterministic, no network, no orders. DEMO research only.
Every number is labelled: SETTLED (verified outcome), MARK (last tradable
tick, unsettled), SEED (synthetic provenance), or LIVE-SNAPSHOT (public
Kalshi demo GET transcribed with retrieval time).
"""
from __future__ import annotations

import json
import math
import sqlite3
from collections import Counter, defaultdict
from datetime import datetime, timezone

SESSION = "arena/ff24f1a9-savehumanity"
NAMESPACE = "sh_ff24f1a9"
MOVE_ALERT_USD = 0.10          # spec: flag jumps >= $0.10 either direction
PLACEHOLDER_SPREAD = 0.20      # spread above this = illiquid placeholder quote


# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------
def parse_iso(s):
    if not s:
        return None
    try:
        t = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def iso(ts):
    return datetime.fromtimestamp(float(ts), timezone.utc).isoformat() if ts else None


def is_tradable(bid, ask):
    """Tradable quote: both sides inside (0,1) and spread sane.

    Demo ingest contains many 0.00/1.00 and 0.01/1.00 placeholder quotes whose
    midpoint (~0.5) is an artefact, not a price. Counting them as ticks
    manufactures fake jumps (see time-price report: price_moves funnel).
    """
    if bid is None or ask is None:
        return False
    try:
        bid, ask = float(bid), float(ask)
    except (TypeError, ValueError):
        return False
    return 0.0 < bid <= ask < 1.0 and (ask - bid) <= PLACEHOLDER_SPREAD


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def pstdev(xs):
    xs = [x for x in xs if x is not None]
    if len(xs) < 2:
        return None
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / len(xs))


def autocorr_lag1(xs):
    xs = [float(x) for x in xs if x is not None]
    if len(xs) < 4:
        return None
    a, b = xs[:-1], xs[1:]
    ma, mb = mean(a), mean(b)
    sa, sb = pstdev(a), pstdev(b)
    if not sa or not sb:
        return None
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (len(a) * sa * sb)


def ols_beta(xs, ys):
    """Slope ys~xs with n>=3, returns (beta, n, r or None)."""
    pairs = [(float(x), float(y)) for x, y in zip(xs, ys) if x is not None and y is not None]
    if len(pairs) < 3:
        return None, len(pairs), None
    mx, my = mean([p[0] for p in pairs]), mean([p[1] for p in pairs])
    sxx = sum((p[0] - mx) ** 2 for p in pairs)
    if sxx <= 0:
        return None, len(pairs), None
    sxy = sum((p[0] - mx) * (p[1] - my) for p in pairs)
    beta = sxy / sxx
    sx = math.sqrt(sxx)
    sy = math.sqrt(sum((p[1] - my) ** 2 for p in pairs))
    r = (sxy / (sx * sy)) if sx and sy else None
    return beta, len(pairs), r


# --------------------------------------------------------------------------
# category backfill (title-verified categorizer already in config.py)
# --------------------------------------------------------------------------
def plan_category_backfill(conn, cfg):
    """Rows whose stored category != categorize_series(series), with the
    title evidence sample per (series -> new category). Pure read."""
    from savehumanity.config import categorize_series
    plan, evidence = [], {}
    for ticker, series, cat, title in conn.execute(
            "SELECT ticker, series_ticker, category, title FROM markets"):
        new = categorize_series(series or ticker, cfg)
        if new != cat:
            plan.append({"ticker": ticker, "series_ticker": series,
                         "from": cat, "to": new})
            key = (series, new)
            if key not in evidence and len(evidence.get(key, [])) < 2:
                evidence.setdefault(key, []).append(title or "")
    return plan, evidence


def apply_category_backfill(conn, cfg):
    plan, evidence = plan_category_backfill(conn, cfg)
    with conn:  # one transaction; rollback on any error
        conn.executemany("UPDATE markets SET category=? WHERE ticker=?",
                         [(p["to"], p["ticker"]) for p in plan])
    remaining_other = conn.execute(
        "SELECT COUNT(*) FROM markets WHERE category='Other'").fetchone()[0]
    return {"updated": len(plan), "by_series": Counter(
                (p["series_ticker"], p["from"], p["to"]) for p in plan),
            "evidence_titles": {f"{k[0]}->{k[1]}": v for k, v in evidence.items()},
            "remaining_other": remaining_other}


# --------------------------------------------------------------------------
# time x price
# --------------------------------------------------------------------------
def ticker_series_stats(ticks):
    """ticks: iterable of dicts {ts, yes_mid, seconds_to_close, tradable}."""
    rows = sorted(ticks, key=lambda r: r["ts"])
    trad = [r for r in rows if r.get("tradable")]
    diffs = [trad[i + 1]["yes_mid"] - trad[i]["yes_mid"] for i in range(len(trad) - 1)]
    span = (trad[-1]["ts"] - trad[0]["ts"]) if len(trad) >= 2 else 0.0
    vol = None
    if len(diffs) >= 3 and span > 0:
        # realized vol scaled to $ per sqrt(hour) of tick-to-tick mid changes
        vol = pstdev(diffs) * math.sqrt(3600.0 / max(span / max(len(diffs), 1), 1e-9))
    return {
        "n_ticks": len(rows), "n_tradable": len(trad),
        "tradable_share": round(len(trad) / len(rows), 4) if rows else 0.0,
        "span_s": round(span, 1) if span else 0.0,
        "first_mid": trad[0]["yes_mid"] if trad else None,
        "last_mid": trad[-1]["yes_mid"] if trad else None,
        "net_move": round(trad[-1]["yes_mid"] - trad[0]["yes_mid"], 4) if len(trad) >= 2 else None,
        "max_abs_step": round(max(abs(d) for d in diffs), 4) if diffs else None,
        "vol_per_sqrt_h": round(vol, 4) if vol is not None else None,
        "autocorr_lag1_dmid": (round(autocorr_lag1(diffs), 4)
                               if autocorr_lag1(diffs) is not None else None),
        "last_ts": trad[-1]["ts"] if trad else None,
        "last_seconds_to_close": trad[-1].get("seconds_to_close") if trad else None,
    }


def convergence_bins(ticks, bounds=(3600, 6 * 3600, 24 * 3600, 3 * 24 * 3600)):
    """Mean |mid-0.5| and mean |step| by seconds_to_close bucket (tradable)."""
    labels = [f"<{bounds[0]}s", f"{bounds[0]}-{bounds[1]}s", f"{bounds[1]}-{bounds[2]}s",
              f"{bounds[2]}-{bounds[3]}s", f">{bounds[3]}s"]
    buckets = defaultdict(list)
    prev = {}
    for r in sorted((t for t in ticks if t.get("tradable")), key=lambda x: (x["ticker"], x["ts"])):
        s = r.get("seconds_to_close")
        if s is None:
            continue
        idx = next((i for i, b in enumerate(bounds) if s < b), len(bounds))
        buckets[labels[idx]].append(abs(r["yes_mid"] - 0.5))
        if r["ticker"] in prev:
            buckets[labels[idx] + "|step|"].append(abs(r["yes_mid"] - prev[r["ticker"]]))
        prev[r["ticker"]] = r["yes_mid"]
    out = []
    for lab in labels:
        vals = buckets.get(lab, [])
        steps = buckets.get(lab + "|step|", [])
        out.append({"bucket_s_to_close": lab, "n": len(vals),
                    "mean_abs_mid_minus_0.5": round(mean(vals), 4) if vals else None,
                    "mean_abs_step": round(mean(steps), 4) if steps else None})
    return out


def time_price_study(conn, min_tradable=5, top_n=15):
    rows = conn.execute(
        "SELECT ticker, ts, seconds_to_close, yes_bid, yes_ask, yes_mid "
        "FROM price_ticks ORDER BY ticker, ts").fetchall()
    by_ticker = defaultdict(list)
    all_ticks = []
    for ticker, ts, stc, bid, ask, mid in rows:
        t = {"ticker": ticker, "ts": ts, "seconds_to_close": stc,
             "yes_mid": mid, "tradable": is_tradable(bid, ask)}
        by_ticker[ticker].append(t)
        all_ticks.append(t)
    stats = {tk: ticker_series_stats(v) for tk, v in by_ticker.items()}
    rich = {tk: s for tk, s in stats.items() if s["n_tradable"] >= min_tradable}
    cats = {}
    for ticker, cat in conn.execute("SELECT ticker, category FROM markets"):
        cats[ticker] = cat
    by_cat = defaultdict(list)
    for tk, s in rich.items():
        by_cat[cats.get(tk, "Other")].append(s)

    def agg(group):
        return {"tickers": len(group),
                "median_tradable_share": _med([g["tradable_share"] for g in group]),
                "median_vol_per_sqrt_h": _med([g["vol_per_sqrt_h"] for g in group
                                               if g["vol_per_sqrt_h"] is not None]),
                "median_autocorr": _med([g["autocorr_lag1_dmid"] for g in group
                                         if g["autocorr_lag1_dmid"] is not None]),
                "tickers_with_ge_0.10_step": sum(1 for g in group
                                                 if (g["max_abs_step"] or 0) >= MOVE_ALERT_USD)}

    jumps = conn.execute(
        "SELECT COUNT(*) total, SUM(CASE WHEN abs(move_usd)>=0.10 THEN 1 ELSE 0 END) ge10, "
        "SUM(CASE WHEN news_status='NO_NEWS_FOUND' THEN 1 ELSE 0 END) no_news "
        "FROM price_moves").fetchone()
    total_ticks = len(all_ticks)
    tradable_ticks = sum(1 for t in all_ticks if t["tradable"])
    top_vol = sorted(((s["vol_per_sqrt_h"], tk, s) for tk, s in rich.items()
                      if s["vol_per_sqrt_h"] is not None), reverse=True)[:top_n]
    return {
        "ticks_total": total_ticks, "ticks_tradable": tradable_ticks,
        "tradable_share_overall": round(tradable_ticks / total_ticks, 4) if total_ticks else 0,
        "tickers_total": len(by_ticker), "tickers_rich_tradable": len(rich),
        "window": {"first_ts": iso(min(t["ts"] for t in all_ticks)) if all_ticks else None,
                   "last_ts": iso(max(t["ts"] for t in all_ticks)) if all_ticks else None},
        "by_category": {k: agg(v) for k, v in sorted(by_cat.items(), key=lambda kv: -len(kv[1]))},
        "convergence": convergence_bins(all_ticks),
        "price_moves": {"total": jumps[0] or 0, "ge_0.10": jumps[1] or 0,
                        "no_news_found": jumps[2] or 0},
        "top_volatility": [{"ticker": tk, "category": cats.get(tk, "Other"),
                            "vol_per_sqrt_h": v, **{k: s[k] for k in
                            ("n_tradable", "span_s", "net_move", "max_abs_step",
                             "autocorr_lag1_dmid", "last_seconds_to_close")}}
                           for v, tk, s in top_vol],
    }


def _med(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    n = len(xs)
    return round(xs[n // 2] if n % 2 else 0.5 * (xs[n // 2 - 1] + xs[n // 2]), 4)


# --------------------------------------------------------------------------
# weather forecast revisions -> price (event study, lag scan)
# --------------------------------------------------------------------------
def weather_revision_study(conn, windows_s=(900, 3600)):
    events = [dict(r) for r in conn.execute(
        "SELECT ticker, station, event_date, threshold_value, threshold_unit, source "
        "FROM weather_events ORDER BY ticker, station")]
    revs_by_ticker = defaultdict(list)
    for r in conn.execute("SELECT ticker, ts, forecast_value, source FROM weather_revisions ORDER BY ticker, ts"):
        revs_by_ticker[r[0]].append({"ts": r[1], "forecast": r[2], "source": r[3]})
    ticks_by_ticker = defaultdict(list)
    for r in conn.execute(
            "SELECT ticker, ts, yes_bid, yes_ask, yes_mid FROM price_ticks ORDER BY ticker, ts"):
        if is_tradable(r[2], r[3]):
            ticks_by_ticker[r[0]].append({"ts": r[1], "mid": r[4]})

    studies = []
    for ticker, revs in sorted(revs_by_ticker.items()):
        if len(revs) < 2:
            continue
        steps = []
        for a, b in zip(revs, revs[1:]):
            df = b["forecast"] - a["forecast"]
            if df == 0:
                continue
            row = {"ts": b["ts"], "d_forecast": round(df, 3), "source": b["source"]}
            for w in windows_s:
                before = [t["mid"] for t in ticks_by_ticker.get(ticker, [])
                          if b["ts"] - w <= t["ts"] < b["ts"]]
                after = [t["mid"] for t in ticks_by_ticker.get(ticker, [])
                         if b["ts"] <= t["ts"] < b["ts"] + w]
                row[f"d_price_{w}s"] = (round(mean(after) - mean(before), 4)
                                        if before and after else None)
            steps.append(row)
        study = {"ticker": ticker, "n_revisions": len(revs),
                 "sources": sorted({r["source"] for r in revs}), "steps": steps}
        for w in windows_s:
            beta, n, r = ols_beta([s["d_forecast"] for s in steps],
                                  [s[f"d_price_{w}s"] for s in steps])
            study[f"beta_per_unit_for_{w}s"] = round(beta, 4) if beta is not None else None
            study[f"n_{w}s"] = n
            study[f"corr_{w}s"] = round(r, 4) if r is not None else None
        studies.append(study)
    actuals = conn.execute("SELECT COUNT(*) FROM weather_actuals").fetchone()[0]
    markets_weather = conn.execute(
        "SELECT COUNT(*) FROM markets WHERE category='Weather'").fetchone()[0]
    return {"events": events, "n_events": len(events), "n_actuals": actuals,
            "weather_markets_in_db": markets_weather, "studies": studies,
            "verdict": ("SEED-ONLY provenance: every weather revision on file is "
                        "SEED_SYNTHETIC; betas below describe the seed generator, "
                        "not NWS->Kalshi transmission. Real study needs live NWS "
                        "forecast+actual ingestion (flagged, not faked)."
                        if studies and all(s["sources"] == ["SEED_SYNTHETIC"] for s in studies)
                        else "mixed/real provenance — see per-study sources")}


# --------------------------------------------------------------------------
# gate ablation + counterfactual + hard-gate audit (>=75% / 8-of-10 rule)
# --------------------------------------------------------------------------
def gate_ablation(conn):
    from savehumanity.validation import canonical_gate_key, EXECUTION_PROFILE_GATES
    gates_by_signal = defaultdict(dict)   # signal_id -> {gate_key: passed}
    for sid, name, passed in conn.execute(
            "SELECT signal_id, gate_name, passed FROM validation_gates"):
        gates_by_signal[sid][canonical_gate_key(name)] = bool(passed)
    signals = [dict(r) for r in conn.execute(
        "SELECT id, strategy_id, decision, ticker, game_id FROM signals")]
    funnel = Counter()
    blocker = Counter()          # sole failed non-hard gate blocking an 8/10 pass
    sole_blocker_near_miss = Counter()
    hard_violations = []
    per_strategy = defaultdict(lambda: {"n": 0, "bets": 0, "passed_hist": Counter()})
    for s in signals:
        g = gates_by_signal.get(s["id"], {})
        profile = None
        for pname, roster in EXECUTION_PROFILE_GATES.items():
            if set(roster) == set(g.keys()):
                profile = pname
                break
        if profile is None and len(g) >= 10:
            # legacy/other roster: count over distinct canonical keys present
            profile = "other_roster_len_%d" % len(g)
        npass = sum(1 for v in g.values() if v)
        funnel[npass] += 1
        ps = per_strategy[s["strategy_id"]]
        ps["n"] += 1
        ps["bets"] += 1 if s["decision"] == "BET" else 0
        ps["passed_hist"][npass] += 1
        failed = [k for k, v in g.items() if not v]
        # Margin counterfactual: a 7/10 REJECT needs exactly one more pass to
        # reach the 8/10 bar. Count every failed gate on such signals (a gate
        # can only be 'the blocker' jointly with data fixes for the others).
        if s["decision"] != "BET" and npass == 7 and len(g) == 10:
            for k in failed:
                sole_blocker_near_miss["would_pass_if_%s_passed" % k] += 1
        if s["decision"] != "BET" and npass >= 8 and len(failed) == 1:
            sole_blocker_near_miss["ge8_rejected_single_failure_%s" % failed[0]] += 1
        if s["decision"] == "BET":
            for hard in ("provenance", "risk_limits"):
                if g.get(hard) is False:
                    hard_violations.append({"signal_id": s["id"], "ticker": s["ticker"],
                                            "strategy_id": s["strategy_id"],
                                            "hard_gate_failed": hard})
            if "market-slate" in (s["strategy_id"] or "") and g.get("agreement") is False:
                # AGREEMENT became slate-hard AFTER the 2026-12-26 incident
                # (trade #1: 9/10 pass, disagreement 0.52). Historical BETs
                # failing it today were legal under the then-current slate
                # hard set; flag as post-hoc-hard, not as live violations.
                hard_violations.append({"signal_id": s["id"], "ticker": s["ticker"],
                                        "strategy_id": s["strategy_id"],
                                        "hard_gate_failed": "agreement(slate-hard, post_incident)",
                                        "kind": "post_hoc_hard"})
            if npass < 8:
                hard_violations.append({"signal_id": s["id"], "ticker": s["ticker"],
                                        "strategy_id": s["strategy_id"],
                                        "hard_gate_failed": "below_8_of_10_but_BET"})
        for k in failed:
            blocker[k] += 1
    return {
        "signals_total": len(signals),
        "profiles_seen": sorted({("sports" if s["id"] in gates_by_signal and
                                   set(gates_by_signal[s["id"]]) == set(EXECUTION_PROFILE_GATES["sports"])
                                   else "market_slate" if s["id"] in gates_by_signal and
                                   set(gates_by_signal[s["id"]]) == set(EXECUTION_PROFILE_GATES["market_slate"])
                                   else "other") for s in signals}),
        "funnel_passed_count": dict(sorted(funnel.items())),
        "gate_failure_counts": dict(blocker.most_common()),
        "sole_blocker_near_misses": dict(sole_blocker_near_miss.most_common()),
        "hard_gate_violations_among_bets": hard_violations,
        "always_hard_violations": [v for v in hard_violations if v.get("kind") != "post_hoc_hard"],
        "post_hoc_slate_agreement_flags": [v for v in hard_violations if v.get("kind") == "post_hoc_hard"],
        "per_strategy": {k: {"n": v["n"], "bets": v["bets"],
                             "passed_hist": dict(sorted(v["passed_hist"].items()))}
                         for k, v in sorted(per_strategy.items())},
        "interpretation": ("Ablation = counterfactual only. Loosening a gate "
                           "requires a NEW pre-registered strategy version; "
                           "never edit thresholds to make historical rejects pass."),
    }


# --------------------------------------------------------------------------
# 1-unit confidence staking audit on signals (MARK, explicitly not settled)
# --------------------------------------------------------------------------
def staking_audit(conn, unit_usd=None, max_contracts=500):
    if unit_usd is None:
        from savehumanity.config import Config
        unit_usd = Config().unit_usd
    last_tick = {}
    for ticker, ts, bid, ask, mid in conn.execute(
            "SELECT ticker, ts, yes_bid, yes_ask, yes_mid FROM price_ticks "
            "WHERE yes_bid>0 AND yes_ask<1 AND yes_ask-yes_bid<=0.20 ORDER BY ts"):
        last_tick[ticker] = (ts, mid)   # ordered -> last tradable wins
    trades = {r[1]: dict(r) for r in conn.execute(
        "SELECT id, ticker, side, price_usd, units, status, outcome, pnl_usd, "
        "contracts, strategy_id FROM trades")}
    rows, tier_counts = [], Counter()
    bet_signals = conn.execute(
        "SELECT id, ticker, side, model_prob, price_usd, ev_per_contract, units, "
        "strategy_id, decision FROM signals WHERE decision='BET'").fetchall()
    for sid, ticker, side, p, price, ev, units, strat, _d in bet_signals:
        tier_counts[strat.split("-")[-1] if False else float(units or 0)] += 1
        mult = 1.0
        if (side or "yes").lower() == "no" and price is not None:
            price = 1.0 - float(price)
        lt = last_tick.get(ticker)
        stake = float(units or 0) * unit_usd
        contracts = int(stake // price) if price and price > 0 else 0
        contracts = min(contracts, max_contracts)
        mark_pnl = round(contracts * (lt[1] - price) * mult, 4) if lt and contracts else None
        t = trades.get(ticker)
        rows.append({"signal_id": sid, "ticker": ticker, "strategy_id": strat,
                     "model_prob": p, "entry_price": price, "ev_per_contract": ev,
                     "units": units, "tier_units": float(units or 0),
                     "hypothetical_contracts": contracts,
                     "mark_last_mid": lt[1] if lt else None,
                     "mark_last_ts": iso(lt[0]) if lt else None,
                     "mark_pnl_usd_unsettled": mark_pnl,
                     "placed_trade_id": t["id"] if t else None,
                     "placed_status": t["status"] if t else None,
                     "realized_pnl_usd": t["pnl_usd"] if t else None})
    settled = conn.execute("SELECT COUNT(*) FROM settlements").fetchone()[0]
    return {"unit_usd": unit_usd, "n_bet_signals": len(rows),
            "settlements_in_db": settled,
            "disclaimer": "MARK pnl is last-tradable-tick minus entry, fees excluded, "
                          "NOT settlement. Zero settlements on file: staking "
                          "performance is unproven until verified finals resolve.",
            "rows": sorted(rows, key=lambda r: r["signal_id"])}


# --------------------------------------------------------------------------
# today's slate: full-game + props, price USD + seconds-to-close
# --------------------------------------------------------------------------
def build_slate(conn, day_start="2026-12-28", day_end="2026-12-30"):
    rows = [dict(r) for r in conn.execute(
        "SELECT ticker, event_ticker, series_ticker, title, category, yes_bid, "
        "yes_ask, yes_mid, last_price, open_interest, volume, close_time, retrieved_at "
        "FROM markets WHERE close_time>=? AND close_time<? "
        "AND category IN ('NBA','NFL','NCAA Football',\"NCAA Men's Basketball\","
        "\"NCAA Women's Basketball\") ORDER BY category, close_time, ticker",
        (day_start, day_end))]
    out = []
    for r in rows:
        close_dt = parse_iso(r["close_time"])
        retr = r["retrieved_at"]
        stc = round((close_dt - datetime.fromtimestamp(retr, timezone.utc)).total_seconds()) \
            if close_dt and retr else None
        title = r["title"] or ""
        kind = "full-game" if title.lower().endswith(" wins") else (
            "prop/other" if (":" in title or "+" in title) else "other")
        out.append({**r, "kind": kind, "seconds_to_close_at_ingest": stc,
                    "tradable_quote": is_tradable(r["yes_bid"], r["yes_ask"]),
                    "spread_usd": (round(r["yes_ask"] - r["yes_bid"], 4)
                                   if r["yes_ask"] is not None and r["yes_bid"] is not None else None)})
    full = [r for r in out if r["kind"] == "full-game"]
    props = [r for r in out if r["kind"] == "prop/other"]
    tradable_full = [r for r in full if r["tradable_quote"]]
    return {"window": [day_start, day_end], "n_markets": len(out),
            "n_full_game": len(full), "n_full_game_tradable": len(tradable_full),
            "n_prop_like": len(props),
            "by_category": dict(Counter(r["category"] for r in out)),
            "full_game_tradable": tradable_full[:200],
            "full_game_placeholder_sample": [r for r in full if not r["tradable_quote"]][:10],
            "props_sample": props[:30],
            "player_game_stats_rows": conn.execute(
                "SELECT COUNT(*) FROM player_game_stats").fetchone()[0],
            "note_9of10": "9-of-10 parlay legs require per-player game logs; "
                          "player_game_stats rows on file decide availability."}


# --------------------------------------------------------------------------
# trade rankings (realized only) + open questions
# --------------------------------------------------------------------------
def trade_rankings(conn):
    trades = [dict(r) for r in conn.execute(
        "SELECT t.id, t.ticker, t.side, t.contracts, t.price_usd, t.units, t.category, "
        "t.strategy_id, t.status, t.outcome, t.pnl_usd, t.placed_at, t.settled_at "
        "FROM trades t ORDER BY t.id")]
    realized = [t for t in trades if t["pnl_usd"] is not None]
    ranked = sorted(realized, key=lambda t: -(t["pnl_usd"] or 0))
    by_cat = {}
    for t in trades:
        b = by_cat.setdefault(t["category"] or "?", {"trades": 0, "realized": 0,
                                                     "pnl": 0.0, "wins_settled": 0})
        b["trades"] += 1
        if t["pnl_usd"] is not None:
            b["realized"] += 1
            b["pnl"] += t["pnl_usd"]
            if t["status"] == "settled" and t["outcome"] == t["side"]:
                b["wins_settled"] += 1
    for b in by_cat.values():
        b["pnl"] = round(b["pnl"], 4)
        b["reliable_n_ge_5"] = b["realized"] >= 5
    return {"trades_total": len(trades), "realized_n": len(realized),
            "ranked_realized": ranked, "by_category": by_cat,
            "open_trades": [t for t in trades if t["pnl_usd"] is None]}


def open_questions(ctx):
    """ctx: assembled payload; questions tied to the exact instrumented test."""
    tp, abl, stake, slate = ctx["time_price"], ctx["gate_ablation"], ctx["staking"], ctx["slate"]
    return [
        {"q": "Does estimator disagreement predict calibration error once settlements exist?",
         "test": "Regress |model_p - outcome| on disagreement over SETTLED trades only; today settled n=%d, so NO threshold change is licensed yet." % stake["settlements_in_db"]},
        {"q": "What share of >=$0.10 'jumps' are placeholder-quote artefacts vs real moves?",
         "test": "price_moves=%d flagged, %d with NO_NEWS_FOUND; tradable-tick share overall=%.3f. Re-run jump detection on tradable ticks only and compare counts (time_price_study)." % (tp["price_moves"]["total"], tp["price_moves"]["no_news_found"], tp["tradable_share_overall"])},
        {"q": "Do prices converge to final outcome as seconds_to_close->0?",
         "test": "convergence_bins: mean |mid-0.5| by seconds-to-close bucket. Needs resolved tickers (market_resolutions) to score against outcome, not 0.5."},
        {"q": "Which single gate most blocks near-miss signals, and would flipping it have created +EV or just more trades?",
         "test": "sole_blocker_near_misses=%s. Counterfactual must be scored at settlement before any pre-registered v-next loosens it." % abl["sole_blocker_near_misses"]},
        {"q": "Weather: what is Δprice per NWS forecast revision, and does price lag the forecast?",
         "test": "Today every revision on file is SEED_SYNTHETIC (%s). Ingest live NWS forecast+actuals from Actions, then re-run weather_revision_study; beta on seed data is a generator diagnostic only." % ctx["weather"]["verdict"][:60]},
        {"q": "9-of-10 prop legs: persistent skill or multiple-testing noise?",
         "test": "player_game_stats rows=%d. Until official game logs exist the parlay builder has no inputs; then permutation-test hit rates with BH correction." % slate["player_game_stats_rows"]},
        {"q": "Is the 1-unit ladder calibrated per event type?",
         "test": "BET signals by units=%s, all MARK (unsettled). Promote/demote tiers only on settled ROI by category with n>=30/event type." % stake["n_bet_signals"]},
        {"q": "Rest/travel and injury-swing magnitudes: fitted or assumed?",
         "test": "Regress margin residuals on rest/travel/injury features from verified finals; injury_diffs timestamps allow a 15-min price-response event study."},
        {"q": "Fee model: does 7%%*p(1-p) match actual demo fills?",
         "test": "Join trades.price_usd vs order fills when live mode settles; refit fee_rate before trusting sub-$0.02 EV edges."},
        {"q": "Slate neutral-venue (HCA=0) cost for NBA market-slate signals?",
         "test": "Re-simulate identical margins with cfg-pinned HCA once venue is sourced; compare gate pass-rate and MARK pnl."},
    ]


def read_only_connect(db_path):
    return sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)


def full_payload(db_path, cfg=None):
    if cfg is None:
        from savehumanity.config import Config
        cfg = Config()
    conn = read_only_connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        payload = {
            "session": SESSION, "namespace": NAMESPACE,
            "generated_from_db": str(db_path),
            "time_price": time_price_study(conn),
            "weather": weather_revision_study(conn),
            "gate_ablation": gate_ablation(conn),
            "staking": staking_audit(conn),
            "slate": build_slate(conn),
            "rankings": trade_rankings(conn),
        }
        payload["open_questions"] = open_questions(payload)
        # category plan is read-only here; backfill runs separately
        plan, evidence = plan_category_backfill(conn, cfg)
        payload["category_backfill_plan"] = {
            "rows_to_update": len(plan),
            "by_series": {f"{k[0]}->{k[2]}": v for k, v in
                          Counter((p["series_ticker"], p["from"], p["to"]) for p in plan).most_common()},
            "evidence_titles": {f"{k[0]}->{k[1]}": v for k, v in evidence.items()}}
        return payload
    finally:
        conn.close()

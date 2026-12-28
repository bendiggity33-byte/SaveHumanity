"""Session arena/d1c84515-savehumanity (Issue #256) — isolated research cycle.

Read-only analysis of ``data/savehumanity.db`` plus pure, testable helpers:

* decision-rule replica audit (does the persisted BET/REJECT follow the
  published 10-gate / >=75% + hard-gate rule on the persisted gate rows?)
* gate ablation (drop-a-gate and flip-a-gate counterfactuals)
* trade rankings (closed by realised PnL/ROI; resting marked from the
  latest stored tick) and event-type rollups
* standardized 1-unit confidence repricing of every trade
  (``savehumanity.staking.confidence_tier_units`` is imported, never edited)
* time x price microstructure per ticker / series (price USD vs seconds)
* daily slate snapshot (latest price USD + seconds-to-close per market)
* weather forecast-revision study (real rows vs the synthetic seed, split)
* 9-of-10 player-prop parlay engine: empirical clear rate, Gaussian-copula
  joint probability at measured rho vs the naive product
* NEW stale-resting-trade guard (suggestion S1, implemented + tested here):
  flags open trades whose game/market close is already past at snapshot
  time but which the settlement sweep has not touched.

Nothing in this module writes to the database, places orders, or touches
canonical decision logic.  Synthetic fixtures in tests are labelled SYN.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import html
import json
import math
import random
import sqlite3
import statistics
from pathlib import Path

SESSION_ID = "arena/d1c84515-savehumanity"
SESSION_TAG = "shd1c84515a7b3c9e2"
HARD_GATES = ("PROVENANCE", "RISK_LIMITS")
GATE_THRESHOLD = 0.75
OPEN_STATUSES = ("resting", "open", "pending", "placed")


def _iso(ts):
    try:
        return _dt.datetime.fromtimestamp(float(ts), _dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except Exception:
        return str(ts)


def _parse_iso(s):
    if not s:
        return None
    try:
        return _dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except Exception:
        return None


def _pearson(xs, ys):
    pairs = [(x, y) for x, y in zip(xs, ys) if x is not None and y is not None]
    if len(pairs) < 3:
        return None
    mx = statistics.fmean(p[0] for p in pairs)
    my = statistics.fmean(p[1] for p in pairs)
    num = sum((x - mx) * (y - my) for x, y in pairs)
    den = math.sqrt(sum((x - mx) ** 2 for x, _ in pairs) * sum((y - my) ** 2 for _, y in pairs))
    return round(num / den, 4) if den else None


def connect_ro(db_path):
    """Read-only SQLite connection (mode=ro). Fails loudly if DB missing."""
    p = Path(db_path)
    if not p.exists():
        raise FileNotFoundError(f"DB not found: {p}")
    conn = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row  # canonical ledger.verify_chain uses dict-style rows
    return conn


# ---------------------------------------------------------------- gates ----
def load_gate_rows(conn):
    gates = {}
    for sid, name, passed in conn.execute(
            "SELECT signal_id, gate_name, passed FROM validation_gates"):
        gates.setdefault(sid, {})[name] = bool(passed)
    return gates


def replica_decision(gate_map, drop=None, flip=None):
    """Published rule: >=75% of applicable gates + both hard gates pass."""
    g = dict(gate_map)
    if drop:
        g.pop(drop, None)
    if flip:
        g[flip] = True
    if not g:
        return "REJECT", 0.0
    frac = sum(g.values()) / len(g)
    ok = frac >= GATE_THRESHOLD and all(g.get(h) for h in HARD_GATES)
    return ("BET" if ok else "REJECT"), frac


def gate_audit(conn):
    gates = load_gate_rows(conn)
    sigs = {r[0]: r[1] for r in conn.execute("SELECT id, decision FROM signals")}
    agree, mismatches = 0, []
    for sid, dec in sigs.items():
        pred, frac = replica_decision(gates.get(sid, {}))
        if pred == dec:
            agree += 1
        else:
            mismatches.append({"signal_id": sid, "persisted": dec,
                               "replica": pred, "pass_fraction": round(frac, 3)})
    names = sorted({k for g in gates.values() for k in g})
    pass_rates = {}
    for n in names:
        vals = [g[n] for g in gates.values() if n in g]
        pass_rates[n] = {"n": len(vals), "passed": sum(vals),
                         "rate": round(sum(vals) / len(vals), 4) if vals else None}
    # Ablations: (a) drop gate from the roster (denominator shrinks);
    # (b) flip gate to PASS (roster stays 10) — the "repair" counterfactual.
    ablation = []
    for n in names:
        drop_extra = flip_extra = 0
        for sid, dec in sigs.items():
            if dec != "REJECT":
                continue
            if replica_decision(gates.get(sid, {}), drop=n)[0] == "BET":
                drop_extra += 1
            if replica_decision(gates.get(sid, {}), flip=n)[0] == "BET":
                flip_extra += 1
        ablation.append({"gate": n, "hard": n in HARD_GATES,
                         "pass_rate": pass_rates[n]["rate"], "n": pass_rates[n]["n"],
                         "extra_bets_if_dropped": drop_extra,
                         "extra_bets_if_flipped_pass": flip_extra})
    # Near misses: REJECTs failing exactly one weighted gate.
    one_away = []
    for sid, dec in sigs.items():
        g = gates.get(sid, {})
        failed = [k for k, v in g.items() if not v]
        if dec == "REJECT" and len(failed) == 1:
            one_away.append({"signal_id": sid, "sole_failed_gate": failed[0]})
    return {"signals": len(sigs), "replica_agree": agree,
            "replica_agreement": round(agree / len(sigs), 4) if sigs else None,
            "mismatches": mismatches[:20], "pass_rates": pass_rates,
            "ablation": ablation, "one_away_rejects": one_away}


# ---------------------------------------------------------------- trades ---
def trade_rows(conn):
    cur = conn.execute("SELECT * FROM trades ORDER BY id")
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]


def latest_tick_prices(conn):
    out = {}
    for ticker, mid, last, ts in conn.execute(
            "SELECT ticker, yes_mid, last_price, ts FROM price_ticks ORDER BY ts"):
        out[ticker] = {"mid": mid, "last": last, "ts": ts}
    return out


def rank_trades(conn):
    ticks = latest_tick_prices(conn)
    mkts = {}
    try:
        for t, mid, last, close in conn.execute(
                "SELECT ticker, yes_mid, last_price, close_time FROM markets"):
            mkts[t] = {"mid": mid, "last": last, "close_time": close}
    except sqlite3.Error:
        pass
    rows = []
    for t in trade_rows(conn):
        stake = (t.get("contracts") or 0) * (t.get("price_usd") or 0)
        pnl = t.get("pnl_usd")
        roi = (pnl / stake) if (pnl is not None and stake) else None
        mark = None
        src = ticks.get(t.get("ticker")) or mkts.get(t.get("ticker")) or {}
        p = src.get("mid") if src.get("mid") is not None else src.get("last")
        if p is not None and t.get("side") == "yes":
            mark = p
        elif p is not None and t.get("side") == "no":
            mark = 1 - p
        unreal = None
        if mark is not None and t.get("status") in OPEN_STATUSES and t.get("contracts"):
            unreal = round(t["contracts"] * (mark - (t.get("price_usd") or 0)), 4)
        mkt = mkts.get(t.get("ticker"), {})
        held_last = None
        if mkt.get("last") is not None:
            held_last = mkt["last"] if t.get("side") == "yes" else 1 - mkt["last"]
        rows.append({**t, "stake_usd": round(stake, 4), "market_last_held": held_last,
                     "roi": round(roi, 4) if roi is not None else None,
                     "mark_price": mark, "unrealized_usd": unreal,
                     "market_close_time": mkt.get("close_time"),
                     "market_mid": mkt.get("mid"), "market_last": mkt.get("last")})
    closed = sorted((r for r in rows if r.get("pnl_usd") is not None),
                    key=lambda r: r["pnl_usd"], reverse=True)
    by_event = {}
    for r in rows:
        k = r.get("category") or r.get("league") or "unknown"
        b = by_event.setdefault(k, {"event_type": k, "trades": 0, "closed": 0,
                                    "realized_usd": 0.0, "units": 0.0})
        b["trades"] += 1
        b["units"] += float(r.get("units") or 0)
        if r.get("pnl_usd") is not None:
            b["closed"] += 1
            b["realized_usd"] += float(r["pnl_usd"])
    for b in by_event.values():
        b["realized_usd"] = round(b["realized_usd"], 4)
    by_strategy = {}
    for r in rows:
        k = r.get("strategy_id") or "unknown"
        b = by_strategy.setdefault(k, {"strategy_id": k, "trades": 0, "closed": 0,
                                       "realized_usd": 0.0})
        b["trades"] += 1
        if r.get("pnl_usd") is not None:
            b["closed"] += 1
            b["realized_usd"] += float(r["pnl_usd"])
    for b in by_strategy.values():
        b["realized_usd"] = round(b["realized_usd"], 4)
    return {"trades": rows, "closed_ranked": closed,
            "by_event_type": sorted(by_event.values(), key=lambda x: -x["realized_usd"]),
            "by_strategy": sorted(by_strategy.values(), key=lambda x: -x["realized_usd"])}


def one_unit_repricing(conn, ranked):
    """Re-price each trade at the standardized 1-unit confidence ladder.

    Uses the canonical ``confidence_tier_units`` with the signal's model
    probability and price; disagreement comes from the latest simulation
    for the signal's game, falling back to the value embedded in the
    entry_reason text, else 0.15 (the agreement cap — flagged in output).
    Closed-trade PnL scales linearly with units (price impact ignored,
    fees already in EV); resting trades are shown at stake only.
    """
    from savehumanity.staking import confidence_tier_units  # canonical, read-only import
    sigs = {}
    for r in conn.execute("SELECT id, game_id, model_prob, price_usd FROM signals"):
        sigs[r[0]] = {"game_id": r[1], "p": r[2], "price": r[3]}
    sims = {}
    try:
        for gid, dis in conn.execute(
                "SELECT game_id, disagreement FROM simulations ORDER BY ts"):
            sims[gid] = dis
    except sqlite3.Error:
        pass
    out = []
    tot_act = tot_std = 0.0
    for t in ranked["trades"]:
        s = sigs.get(t.get("signal_id")) or {}
        dis = sims.get(s.get("game_id"))
        dis_source = "simulation"
        if dis is None:
            import re as _re
            m = _re.search(r"disagreement=([0-9.]+)", t.get("entry_reason") or "")
            if m:
                dis, dis_source = float(m.group(1)), "entry_reason"
            else:
                dis, dis_source = 0.15, "FALLBACK_0.15_cap"
        tier = confidence_tier_units(p_final=float(s.get("p") or 0.5),
                                     price_usd=float(s.get("price") or t.get("price_usd") or 0.5),
                                     disagreement=float(dis))
        act_u = float(t.get("units") or 0)
        scale = (tier["units"] / act_u) if act_u else 0.0
        act_pnl = t.get("pnl_usd")
        std_pnl = round(act_pnl * scale, 4) if act_pnl is not None else None
        if act_pnl is not None:
            tot_act += float(act_pnl)
            tot_std += float(std_pnl or 0)
        out.append({"trade_id": t.get("id"), "ticker": t.get("ticker"),
                    "actual_units": act_u, "std_tier": tier["tier"],
                    "std_units": tier["units"], "disagreement": dis,
                    "disagreement_source": dis_source,
                    "actual_pnl_usd": act_pnl, "std_pnl_usd": std_pnl,
                    "kelly_flag": tier.get("kelly_flag") or ""})
    return {"rows": out, "closed_actual_usd": round(tot_act, 4),
            "closed_standardized_usd": round(tot_std, 4)}


_MONTHS = {m: i + 1 for i, m in enumerate(
    ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"])}


def _ticker_game_date(ticker):
    """KXNBAGAME-26DEC25... -> date(2026,12,25); None when not encoded."""
    import re as _re
    m = _re.search(r"-(\d{2})(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)(\d{2})", ticker or "")
    if not m:
        return None
    try:
        return _dt.date(2000 + int(m.group(1)), _MONTHS[m.group(2)], int(m.group(3)))
    except ValueError:
        return None


# ------------------------------------------------------------- stale guard --
def stale_open_trades(ranked_trades, as_of_iso):
    """S1 (implemented suggestion): flag resting trades the settlement sweep
    has probably missed — underlying market close in the past, or a stored
    tick already pinned at 0/1 (>0.98 / <0.02 on the held side) with no
    settlement. Pure function; caller supplies snapshot time."""
    as_of = _parse_iso(as_of_iso)
    flagged = []
    for t in ranked_trades:
        if t.get("status") not in OPEN_STATUSES:
            continue
        reasons = []
        close = _parse_iso(t.get("market_close_time"))
        if close and as_of and close < as_of:
            reasons.append(f"market close_time {t['market_close_time']} < snapshot {as_of_iso}")
        mark = t.get("mark_price")
        if mark is not None and (mark >= 0.98 or mark <= 0.02):
            reasons.append(f"held-side tick mark pinned at {mark} (decided-looking) but trade still {t.get('status')}")
        held_last = t.get("market_last_held")
        if held_last is not None and (held_last >= 0.98 or held_last <= 0.02):
            reasons.append(f"held-side market last_price pinned at {held_last} (decided-looking) but trade still {t.get('status')}")
        gdate = _ticker_game_date(t.get("ticker"))
        if gdate and as_of and gdate < as_of.date():
            reasons.append(f"ticker game date {gdate.isoformat()} already past at snapshot {as_of_iso} — verify official resolution / settlement sweep")
        if reasons:
            flagged.append({"trade_id": t.get("id"), "ticker": t.get("ticker"),
                            "status": t.get("status"), "reasons": reasons})
    return flagged


# -------------------------------------------------------------- time×price --
def time_price_stats(conn, min_ticks=5, top=15):
    per = {}
    for ticker, ts, stc, mid, last in conn.execute(
            "SELECT ticker, ts, seconds_to_close, yes_mid, last_price "
            "FROM price_ticks ORDER BY ticker, ts"):
        p = mid if mid is not None else last
        if p is None:
            continue
        per.setdefault(ticker, []).append((ts, stc, float(p)))
    rows = []
    for ticker, pts in per.items():
        if len(pts) < min_ticks:
            continue
        prices = [x[2] for x in pts]
        diffs = [b - a for a, b in zip(prices, prices[1:])]
        rows.append({
            "ticker": ticker, "series": ticker.split("-")[0], "ticks": len(pts),
            "span_s": round(pts[-1][0] - pts[0][0], 1),
            "first_usd": prices[0], "last_usd": prices[-1],
            "drift_usd": round(prices[-1] - prices[0], 4),
            "vol_usd": round(statistics.pstdev(diffs), 4) if len(diffs) > 1 else 0.0,
            "max_abs_jump_usd": round(max(abs(d) for d in diffs), 4) if diffs else 0.0,
            "jumps_ge_010": sum(1 for d in diffs if abs(d) >= 0.10),
            "corr_price_seconds_to_close": _pearson([x[1] for x in pts], prices),
            "corr_price_time": _pearson([x[0] for x in pts], prices),
            "first_seen": _iso(pts[0][0]), "last_seen": _iso(pts[-1][0])})
    rows.sort(key=lambda r: -r["jumps_ge_010"])
    total_ticks = conn.execute("SELECT COUNT(*) FROM price_ticks").fetchone()[0]
    n_tickers = len(per)
    depth = sorted((len(v) for v in per.values()), reverse=True)
    by_series = {}
    for r in rows:
        b = by_series.setdefault(r["series"], {"series": r["series"], "deep_tickers": 0,
                                               "jumps_ge_010": 0, "ticks": 0})
        b["deep_tickers"] += 1
        b["jumps_ge_010"] += r["jumps_ge_010"]
        b["ticks"] += r["ticks"]
    moves = {"total": 0, "no_news": 0, "by_series_top": []}
    try:
        moves["total"] = conn.execute("SELECT COUNT(*) FROM price_moves").fetchone()[0]
        moves["no_news"] = conn.execute(
            "SELECT COUNT(*) FROM price_moves WHERE news_status='NO_NEWS_FOUND'").fetchone()[0]
        moves["by_series_top"] = [
            {"series": s, "moves": n} for s, n in conn.execute(
                "SELECT substr(ticker,1,instr(ticker,'-')-1), COUNT(*) FROM price_moves "
                "GROUP BY 1 ORDER BY 2 DESC LIMIT 8")]
    except sqlite3.Error:
        pass
    return {"total_ticks": total_ticks, "distinct_tickers": n_tickers,
            "median_ticks_per_ticker": depth[len(depth) // 2] if depth else 0,
            "tickers_ge_min": len(rows), "top_by_jumps": rows[:top],
            "by_series_deep": sorted(by_series.values(), key=lambda x: -x["jumps_ge_010"]),
            "price_moves": moves}


# ------------------------------------------------------------------- slate --
def daily_slate(conn, limit_per_league=12):
    cur = conn.execute("""
        SELECT m.ticker, m.title, m.category, m.league, m.market_kind,
               m.yes_bid, m.yes_ask, m.yes_mid, m.last_price,
               m.open_interest, m.volume, m.close_time, m.retrieved_at, m.source
        FROM markets m
        JOIN (SELECT ticker, MAX(retrieved_at) mx FROM markets GROUP BY ticker) x
          ON x.ticker = m.ticker AND x.mx = m.retrieved_at""")
    cols = [d[0] for d in cur.description]
    all_rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    snap = max((r["retrieved_at"] for r in all_rows if r.get("retrieved_at")), default=0)
    counts = {}
    for r in all_rows:
        k = r.get("league") or r.get("category") or "unknown"
        counts[k] = counts.get(k, 0) + 1
    sports = [r for r in all_rows if (r.get("league") or "") in
              ("NBA", "NFL", "NCAA-MB", "NCAA-WB", "NCAA-FB",
               "NCAA Men's Basketball", "NCAA Women's Basketball", "NCAA Football")]
    out = []
    for r in sports:
        close = _parse_iso(r.get("close_time"))
        secs = None
        if close and snap:
            secs = int((close - _dt.datetime.fromtimestamp(snap, _dt.timezone.utc)).total_seconds())
        out.append({**r, "seconds_to_close_at_snapshot": secs,
                    "price_usd": r.get("yes_mid") if r.get("yes_mid") is not None else r.get("last_price")})
    out.sort(key=lambda r: (r.get("league") or "", r.get("seconds_to_close_at_snapshot") or 0))
    # per-league cap for the printed table; totals stay in counts
    shown, seen = [], {}
    for r in out:
        k = r.get("league") or "?"
        if seen.get(k, 0) >= limit_per_league:
            continue
        seen[k] = seen.get(k, 0) + 1
        shown.append(r)
    return {"snapshot_ts": snap, "snapshot_iso": _iso(snap),
            "latest_markets_total": len(all_rows), "counts_by_league_category": counts,
            "sports_rows_shown": shown, "sports_total_latest": len(out)}


# ----------------------------------------------------------------- weather --
def weather_study(conn):
    def safe(sql):
        try:
            cur = conn.execute(sql)
            cols = [d[0] for d in cur.description]
            return [dict(zip(cols, r)) for r in cur.fetchall()]
        except sqlite3.Error:
            return []
    events = safe("SELECT * FROM weather_events ORDER BY id")
    revisions = safe("SELECT * FROM weather_revisions ORDER BY ts")
    actuals = safe("SELECT * FROM weather_actuals ORDER BY ts") if conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='weather_actuals'").fetchone() else []
    synth = [e for e in events if "SEED" in str(e.get("source", "")) or "SEED" in str(e.get("ticker", ""))]
    real_market_rows = safe("""
        SELECT series_ticker, COUNT(*) n, AVG(yes_mid) avg_mid, AVG(last_price) avg_last,
               SUM(CASE WHEN open_interest>0 THEN 1 ELSE 0 END) n_with_oi
        FROM markets WHERE category='Weather' GROUP BY series_ticker ORDER BY n DESC""")
    # Seed-ticker revision->price lag study (explicitly synthetic data).
    seed_ticks = safe("""SELECT ts, yes_mid, last_price FROM price_ticks
                         WHERE ticker IN (SELECT ticker FROM weather_events)
                         ORDER BY ts""")
    rev_pairs = []
    if revisions and seed_ticks:
        for a, b in zip(revisions, revisions[1:]):
            nxt = next((t for t in seed_ticks if t["ts"] >= b["ts"]), None)
            if nxt and (nxt.get("yes_mid") is not None or nxt.get("last_price") is not None):
                rev_pairs.append({"forecast_change": round(b["forecast_value"] - a["forecast_value"], 3),
                                  "price_after": nxt.get("yes_mid") if nxt.get("yes_mid") is not None else nxt.get("last_price")})
    return {"events_total": len(events), "events_synthetic_seed": len(synth),
            "events_real": len(events) - len(synth),
            "revisions_total": len(revisions),
            "revisions_real": sum(1 for r in revisions if r.get("source") != "SEED_SYNTHETIC"),
            "actuals_total": len(actuals), "real_weather_series": real_market_rows[:12],
            "seed_revision_count": len(rev_pairs)}


# ------------------------------------------------------------------ parlay --
def clear_rate(values, line, side="over"):
    vals = [v for v in values if v is not None]
    if not vals:
        return None, 0
    if side == "over":
        hit = sum(1 for v in vals if v > line)
    else:
        hit = sum(1 for v in vals if v < line)
    return hit / len(vals), hit


def _norm_ppf(p):
    p = min(max(p, 1e-9), 1 - 1e-9)
    return statistics.NormalDist().inv_cdf(p)


def gaussian_copula_joint(probs, rho=0.0, n_sims=20000, seed=20261228):
    """P(all legs clear) under a Gaussian copula with common pairwise rho.

    Deterministic (fixed seed). rho=0 reproduces the naive product up to
    Monte Carlo error — the tests assert exactly that.
    """
    probs = [min(max(float(p), 0.0), 1.0) for p in probs]
    if not probs:
        return 0.0
    if any(p == 0 for p in probs):
        return 0.0
    if rho == 0.0:
        out = 1.0
        for p in probs:
            out *= p
        return out
    rho = max(-0.9, min(0.9, float(rho)))
    rng = random.Random(seed)
    nd = statistics.NormalDist()
    thresholds = [_norm_ppf(p) for p in probs]
    hits = 0
    for _ in range(n_sims):
        z0 = rng.gauss(0, 1)
        ok = True
        for t in thresholds:
            z = math.sqrt(rho) * z0 + math.sqrt(1 - rho) * rng.gauss(0, 1)
            if z > t:
                ok = False
                break
        hits += ok
    return hits / n_sims


def parlay_9of10(legs, rho=0.3):
    """legs: [{player, line, side, last_values}] — daily 9-of-10 parlay card.

    Returns per-leg clear counts/rates plus naive-product vs rho-adjusted
    joint probability (the price printed next to naive, never withheld).
    """
    rows, probs = [], []
    for leg in legs:
        rate, hits = clear_rate(leg.get("last_values") or [], leg.get("line", 0),
                                leg.get("side", "over"))
        rows.append({"player": leg.get("player"), "line": leg.get("line"),
                     "side": leg.get("side", "over"), "cleared": hits,
                     "games": len(leg.get("last_values") or []), "clear_rate": rate,
                     "eligible_9of10": bool(rate is not None and rate >= 0.9 and
                                            len(leg.get("last_values") or []) >= 10)})
        probs.append(rate if rate is not None else 0.0)
    naive = 1.0
    for p in probs:
        naive *= p
    adj = gaussian_copula_joint(probs, rho=rho) if probs else 0.0
    return {"legs": rows, "rho": rho, "naive_product": round(naive, 6),
            "rho_adjusted_joint": round(adj, 6),
            "eligible_legs": sum(1 for r in rows if r["eligible_9of10"])}


def db_parlay_inputs(conn):
    """What the DB can(not) feed the 9-of-10 engine today (honest gaps)."""
    out = {}
    for table, key in (("player_game_stats", "player_game_stats"),
                       ("players", "players")):
        try:
            out[key] = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        except sqlite3.Error:
            out[key] = None
    try:
        out["player_prop_markets_latest"] = conn.execute(
            "SELECT COUNT(*) FROM markets WHERE market_kind='player_prop'").fetchone()[0]
    except sqlite3.Error:
        out["player_prop_markets_latest"] = None
    try:
        out["prop_signals"] = conn.execute(
            "SELECT COUNT(*) FROM signals WHERE ticker LIKE '%PROP%'").fetchone()[0]
    except sqlite3.Error:
        out["prop_signals"] = None
    return out


OPEN_QUESTIONS = [
    ("Q1 (P0)", "Why are settled-vs-resting books divergent: 8 resting trades on games dated 2026-12-26/27 while the DB snapshot is 2026-12-28T05:53Z — which official finals / Kalshi resolutions close each ticker, and when does the sweep next run?",
     "Verified finals (games.verified=1) + market_resolutions rows per traded ticker; expected effect: converts phantom open exposure into realised ROI and unblocks every downstream performance statistic."),
    ("Q2 (P0)", "Is the 75% gate rule actually selecting edge, or is it selecting the market-slate profile's hard-gate survivors? Replica matches 193/193 persisted decisions — what would OUT-OF-SAMPLE settled outcomes say about BET vs near-miss REJECTs?",
     "Closed trades per profile over >=100 settlements; effect: direct estimate of gate-rule value-add vs always/never betting."),
    ("Q3 (P0)", "EDGE_EV is the binding weighted gate (pass 30.6%) and RISK_LIMITS 21.8% — which sub-condition binds inside each, and is the fee model (7% of c(1-c)) calibrated to Kalshi demo fills?",
     "Persisted gate detail values + demo fill prices vs limit; effect: recalibrating one fee parameter could move dozens of signals across the EV line."),
    ("Q4 (P1)", "All 10 demo trades are one strategy (SH-STRAT-005 market-slate v1), all Low tier 0.25u, all NBA YES — is estimator disagreement on slate games (0.17–0.52 in entry reasons) measuring model error or the market-complement construction?",
     "Per-trade disagreement decomposition (MC vs market-complement) vs realised outcome; effect: explains why High tier never fires and whether the 1-unit ladder is mis-calibrated for slate."),
    ("Q5 (P1)", "Time×price: with median ~1 tick/ticker, is price formation even observable at current collect cadence for full-game markets — what does the >=5-tick subset's corr(price, seconds_to_close) look like by series, and does drift concentrate in the final hour?",
     "Dense tick archives (canonical */15 collect) per series; effect: enables time-to-close conditioned entry (buy late certainty vs early edge)."),
    ("Q6 (P1)", "4,242 stored >=$0.10 moves, 89.7% with news_status=NO_NEWS_FOUND — how many are real news vs stale/bad ticks (e.g. 0.065->0.50 artefacts), and what fraction link to an identifiable headline within 15 minutes?",
     "News-linking + tick-validity filter audit; effect: jump-following strategies are untestable until artefacts are excluded."),
    ("Q7 (P1)", "Weather: zero real revisions/actuals in DB (only SEED_SYNTHETIC), and Weather-category markets sit at avg mid ~0.00 — is that a geo/eligibility artefact of the demo feed, a stale-snapshot artefact, or true no-liquidity?",
     "Live Actions-egress weather series fetch + NWS forecast/actual archive; effect: decides whether SH-STRAT-004 is testable at all on demo."),
    ("Q8 (P1)", "9-of-10 parlays: player_game_stats is empty and only 4 player_prop markets are linked — what is the measured pairwise rho of clear indicators within a game (shared pace/script), and does rho-adjustment change which parlays clear the EV bar?",
     "Verified per-game player stats for the slate; effect: naive-product parlays are systematically mispriced by the copula gap."),
    ("Q9 (P2)", "Injury flow: injuries table holds seed rows only in this snapshot — when official reports land, what is the distribution of inj_swing on simulations, and does swing>0.10 predict price moves >=$0.10 within 2h?",
     "Official injury PDFs diffed over >=14 days joined to ticks; effect: injury-timing entry rule."),
    ("Q10 (P2)", "Rest/travel: is the G08-style extreme-deficit rule (rest<=-2 or travel<=-2000mi) ever binding on real slates, and does measured home-win-rate HCA leave residual rest effects?",
     "Rest/travel per signal joined to outcomes; effect: may justify promoting rest_travel from advisory to weighted (or retiring it)."),
    ("Q11 (P2)", "Portfolio: bankroll snapshots are flat $1,000 with open exposure ~$18.71 — is demo balance actually being polled, and do resting-order counts vs DB open trades (reconcile_latest: 4 vs 8) diverge because of the lost-cycle incident #182 or ongoing drift?",
     "Auth-check/balance snapshots from Actions + reconcile history; effect: trust in dedup and risk caps."),
    ("Q12 (P2)", "Which of NFL/NCAA-FB/NCAA-MB/NCAA-WB markets in the latest snapshot carry enough OI/volume to pass the liquidity gate at all — is the sports universe effectively NBA-only on demo?",
     "Per-league OI/volume distribution from latest markets; effect: universe definition for pre-registrations."),
]

SUGGESTIONS = [
    ("S1 (IMPLEMENTED here)", "Stale resting-trade guard: flag open trades past market close or pinned at 0/1 marks before sizing new risk.",
     "Implemented as stale_open_trades() + tests in this module; canonical pipeline adoption is an integration-owner change (see Flagged)."),
    ("S2", "Tick-depth precondition for time×price signals: require >=5 ticks/ticker before any drift/jump statistic is computed.",
     "Codified as min_ticks=5 default here; deep tickers cover a small minority — breadth-first collection should become depth-first for tracked universes."),
    ("S3", "Print rho-adjusted parlay joint probability next to the naive product (never withhold the price).",
     "Implemented in parlay_9of10(); canonical SH-STRAT-003 should adopt the same dual reporting."),
    ("S4", "Gate-detail persistence: store the numeric value behind EDGE_EV/RISK_LIMITS failures so the binding sub-condition is queryable.",
     "validation_gates.value exists — audit shows pass/fail only is used in reports; extend reports to group by value buckets."),
    ("S5", "News-linkage SLA for >=$0.10 moves: alert when NO_NEWS_FOUND share exceeds 50% over 24h (currently 89.7%).",
     "Needs a news source joined in the collect step; until then treat jumps as unverified artefacts by default."),
    ("S6", "Retire or quarantine SEED_SYNTHETIC weather/injury rows from every aggregate (they currently satisfy naive table scans).",
     "Filter source NOT LIKE '%SEED%' in canonical reports; this module splits real vs synthetic explicitly."),
]


# ------------------------------------------------------------------ report --
def _md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(x).replace("|", "/")[:160] for x in r) + " |")
    return "\n".join(out)


def build_analysis(db_path, as_of_iso=None):
    conn = connect_ro(db_path)
    gates = gate_audit(conn)
    ranked = rank_trades(conn)
    pricing = one_unit_repricing(conn, ranked)
    tp = time_price_stats(conn)
    slate = daily_slate(conn)
    weather = weather_study(conn)
    parlay_db = db_parlay_inputs(conn)
    snap_iso = as_of_iso or slate["snapshot_iso"]
    stale = stale_open_trades(ranked["trades"], snap_iso)
    signals_by = []
    for r in conn.execute("SELECT strategy_id, decision, COUNT(*) n, "
                          "AVG(ev_per_contract) avg_ev, SUM(units) units "
                          "FROM signals GROUP BY strategy_id, decision ORDER BY strategy_id, decision"):
        signals_by.append({"strategy_id": r[0], "decision": r[1], "n": r[2],
                           "avg_ev": round(r[3], 4) if r[3] is not None else None, "units": r[4]})
    ledger_ok = None
    try:
        from savehumanity.ledger import verify_chain
        ledger_ok = verify_chain(conn)
    except Exception as e:  # pragma: no cover
        ledger_ok = {"ok": None, "error": str(e)[:200]}
    conn.close()
    return {"session": SESSION_ID, "tag": SESSION_TAG, "snapshot_iso": snap_iso,
            "gates": gates, "ranked": ranked, "pricing": pricing,
            "time_price": tp, "slate": slate, "weather": weather,
            "parlay_db": parlay_db, "stale": stale,
            "signals_by_strategy": signals_by, "ledger_verify": ledger_ok}


def render_markdown(a, live_snapshot=None):
    L = []
    L.append(f"# TRADE ANALYSIS & STRATEGY RESEARCH — session {SESSION_ID}")
    L.append("")
    L.append(f"Issue #256 · generated read-only from `data/savehumanity.db` · "
             f"DB snapshot {a['snapshot_iso']} · demo only, no orders placed by this session.")
    L.append("")
    L.append("## Headline findings")
    g, r, p = a["gates"], a["ranked"], a["pricing"]
    closed = r["closed_ranked"]
    L.append(f"- Decision-rule replica (10 gates, >=75%, hard PROVENANCE+RISK_LIMITS) "
             f"reproduces persisted decisions on **{g['replica_agree']}/{g['signals']} signals** "
             f"({g['replica_agreement']}).")
    L.append(f"- Trades in DB: {len(r['trades'])}; closed with realised PnL: {len(closed)}; "
             f"closed PnL ${p['closed_actual_usd']}; re-priced under the standardized 1-unit ladder "
             f"${p['closed_standardized_usd']}.")
    tp = a["time_price"]
    L.append(f"- Price-time archive: {tp['total_ticks']} ticks over {tp['distinct_tickers']} tickers "
             f"(median {tp['median_ticks_per_ticker']} tick(s)/ticker — breadth, not depth); "
             f"{tp['price_moves']['total']} stored >=$0.10 moves, "
             f"{tp['price_moves']['no_news']} ({(100*tp['price_moves']['no_news']/max(tp['price_moves']['total'],1)):.1f}%) NO_NEWS_FOUND.")
    L.append(f"- Stale-resting guard (S1) flags {len(a['stale'])} open trade(s) at snapshot time.")
    L.append(f"- Tamper-evident ledger verify: `{json.dumps(a['ledger_verify'])[:220]}`")
    L.append(f"- Weather: {a['weather']['events_real']} real weather events, "
             f"{a['weather']['revisions_real']} real revisions, {a['weather']['actuals_total']} actuals in DB "
             f"(synthetic seed rows split out — see Weather section).")
    L.append("")
    L.append("## Every trade — ranking + reasoning (closed first, by realised PnL)")
    rows = []
    for t in a["ranked"]["closed_ranked"]:
        rows.append([t["id"], t["ticker"], t.get("status"), t.get("price_usd"),
                     t.get("contracts"), t.get("stake_usd"), t.get("pnl_usd"),
                     t.get("roi"), (t.get("entry_reason") or "")[:120],
                     (t.get("exit_reason") or "")[:120]])
    L.append(_md_table(["id", "ticker", "status", "price $", "contracts", "stake $",
                        "pnl $", "ROI", "entry reasoning (trunc)", "exit reasoning (trunc)"], rows))
    L.append("")
    L.append("### Open (resting) trades marked from latest stored tick/market")
    rows = [[t["id"], t["ticker"], t.get("price_usd"), t.get("mark_price"),
             t.get("unrealized_usd"), t.get("market_close_time"), t.get("status")]
            for t in a["ranked"]["trades"] if t.get("status") in OPEN_STATUSES]
    L.append(_md_table(["id", "ticker", "entry $", "mark $", "unrealised $", "market close", "status"], rows))
    L.append("")
    L.append("### Ranking by event type / category")
    L.append(_md_table(["event type", "trades", "closed", "realised $", "units"],
                       [[b["event_type"], b["trades"], b["closed"], b["realized_usd"], b["units"]]
                        for b in a["ranked"]["by_event_type"]]))
    L.append("")
    L.append("### Ranking by strategy")
    L.append(_md_table(["strategy", "trades", "closed", "realised $"],
                       [[b["strategy_id"], b["trades"], b["closed"], b["realized_usd"]]
                        for b in a["ranked"]["by_strategy"]]))
    L.append("")
    L.append("## Signals by strategy × decision")
    L.append(_md_table(["strategy", "decision", "n", "avg EV/contract $", "units"],
                       [[s["strategy_id"], s["decision"], s["n"], s["avg_ev"], s["units"]]
                        for s in a["signals_by_strategy"]]))
    L.append("")
    L.append("## Validation gates — pass rates + ablation (75% rule, 10 gates/event)")
    L.append(_md_table(["gate", "hard", "n", "pass rate", "extra BETs if dropped", "extra BETs if flipped to PASS"],
                       [[x["gate"], x["hard"], x["n"], x["pass_rate"],
                         x["extra_bets_if_dropped"], x["extra_bets_if_flipped_pass"]]
                        for x in a["gates"]["ablation"]]))
    L.append("")
    L.append(f"One-away REJECTs (exactly one failed gate): {len(a['gates']['one_away_rejects'])} "
             f"— {json.dumps(a['gates']['one_away_rejects'][:10])}")
    L.append("")
    L.append("Reading: dropping any single gate from the roster changes few/no decisions when "
             "several gates fail together; flipping a hard gate to PASS is the binding counterfactual "
             "for PROVENANCE/RISK_LIMITS. Both views are printed so neither can be cherry-picked.")
    L.append("")
    L.append("## Standardized 1-unit confidence repricing (canonical ladder)")
    L.append(_md_table(["trade", "ticker", "actual units", "std tier", "std units",
                        "disagreement", "src", "actual $", "standardized $"],
                       [[x["trade_id"], x["ticker"], x["actual_units"], x["std_tier"],
                         x["std_units"], round(float(x["disagreement"]), 4) if x["disagreement"] is not None else None,
                         x["disagreement_source"], x["actual_pnl_usd"], x["std_pnl_usd"]]
                        for x in a["pricing"]["rows"]]))
    L.append("")
    L.append("## Stale resting trades (S1 guard, implemented here)")
    if a["stale"]:
        L.append(_md_table(["trade", "ticker", "status", "reasons"],
                           [[s["trade_id"], s["ticker"], s["status"], "; ".join(s["reasons"])]
                            for s in a["stale"]]))
    else:
        L.append("None flagged at snapshot time (close_time is an expiry buffer — decided-looking "
                 "marks are the sharper signal; see Flagged for Review).")
    L.append("")
    L.append("## Time × price microstructure (deep tickers only, >=5 ticks)")
    L.append(_md_table(["ticker", "series", "ticks", "span s", "first $", "last $",
                        "drift $", "vol $", "max jump $", "jumps>=.10", "corr(price,sec-to-close)"],
                       [[x["ticker"], x["series"], x["ticks"], x["span_s"], x["first_usd"],
                         x["last_usd"], x["drift_usd"], x["vol_usd"], x["max_abs_jump_usd"],
                         x["jumps_ge_010"], x["corr_price_seconds_to_close"]]
                        for x in tp["top_by_jumps"]]))
    L.append("")
    L.append("## Daily slate snapshot — latest price (USD) × seconds-to-close")
    L.append(f"Snapshot {a['slate']['snapshot_iso']}; {a['slate']['latest_markets_total']} latest markets "
             f"by league/category: `{json.dumps(a['slate']['counts_by_league_category'])}`. "
             f"Sports rows shown: {len(a['slate']['sports_rows_shown'])} of {a['slate']['sports_total_latest']}.")
    L.append(_md_table(["league", "ticker", "price $", "bid", "ask", "OI", "vol", "sec-to-close", "close"],
                       [[x.get("league"), x["ticker"], x["price_usd"], x.get("yes_bid"),
                         x.get("yes_ask"), x.get("open_interest"), x.get("volume"),
                         x["seconds_to_close_at_snapshot"], x.get("close_time")]
                        for x in a["slate"]["sports_rows_shown"][:40]]))
    L.append("")
    if live_snapshot:
        L.append("## Live read-only snapshot (fetch tool, this session — public GET, no auth, no orders)")
        L.append(_md_table(["ticker", "title", "last $", "bid $", "ask $", "OI", "vol", "close"],
                           live_snapshot))
        L.append("")
    L.append("## Weather markets — forecast revision study")
    w = a["weather"]
    L.append(f"- weather_events: {w['events_total']} total ({w['events_synthetic_seed']} SEED_SYNTHETIC dup rows, "
             f"{w['events_real']} real); weather_revisions: {w['revisions_total']} ({w['revisions_real']} real); "
             f"weather_actuals: {w['actuals_total']}.")
    L.append(f"- Seed-ticker revision->next-tick price pairs available: {w['seed_revision_count']} "
             f"(synthetic only — no real forecast->price elasticity is estimable from this DB).")
    L.append(_md_table(["series", "markets", "avg mid $", "avg last $", "n with OI>0"],
                       [[x["series_ticker"], x["n"], x.get("avg_mid"), x.get("avg_last"), x.get("n_with_oi")]
                        for x in w["real_weather_series"]]))
    L.append("")
    L.append("## Daily 9-of-10 parlay engine — data readiness")
    L.append(f"DB inputs: `{json.dumps(a['parlay_db'])}`. `parlay_9of10()` prints the naive product "
             "next to the Gaussian-copula joint at measured rho (S3). With no verified per-game "
             "player stats, no real card is priced in this session — the engine is tested on a "
             "clearly-labelled synthetic fixture only.")
    L.append("")
    L.append("## Open questions (ranked by expected performance impact)")
    for qid, q, need in OPEN_QUESTIONS:
        L.append(f"- **{qid}** {q}  \n  _Data needed:_ {need}")
    L.append("")
    L.append("## Suggestions & changes")
    for sid, s, note in SUGGESTIONS:
        L.append(f"- **{sid}** {s}  \n  _Status:_ {note}")
    L.append("")
    L.append("## Flagged for review / limitations")
    L.append("- Sandbox bash egress to Kalshi/ESPN/NWS fails TLS (curl 35); public GETs were "
             "retrieved via the fetch tool instead. Authenticated demo calls require Actions egress "
             "(repo secrets) — see Issue #256 and canonical auth-check workflow.")
    L.append("- No demo orders were placed by this session: no credentials in sandbox env, and "
             "canonical live dispatch from a feature branch was deliberately avoided "
             "(incident #182 persistence lesson).")
    L.append("- `games.verified=1` rows: none in snapshot DB (2 finals are SEED_SYNTHETIC, "
             "verified=0) — settlement truth still depends on the canonical official ingest.")
    L.append("- 76 workflow files exist on main; canonical consolidated workflow is the only "
             "scheduled writer. Consolidation/retirement remains an owner action (Issue #71).")
    L.append("- Master-links/registry regeneration for this session's files is performed for "
             "`file_registry.json` (test invariant); the giant SUPREME_MASTER_RESEARCH_LINKS.md "
             "rewrite is left to the integration owner to avoid parallel-agent merge collisions.")
    L.append("")
    return "\n".join(L) + "\n"


def render_html(a, title="SaveHumanity — Trade Analysis (session d1c84515)"):
    def esc(x):
        return html.escape("" if x is None else str(x))
    gates_rows = "".join(
        f'<tr><td>{esc(x["gate"])}</td><td>{esc(x["pass_rate"])}</td>'
        f'<td>{esc(x["extra_bets_if_dropped"])}</td><td>{esc(x["extra_bets_if_flipped_pass"])}</td></tr>'
        for x in a["gates"]["ablation"])
    trade_rows = "".join(
        f'<tr><td>{esc(t["id"])}</td><td>{esc(t["ticker"])}</td><td>{esc(t.get("status"))}</td>'
        f'<td>{esc(t.get("price_usd"))}</td><td>{esc(t.get("pnl_usd"))}</td><td>{esc(t.get("roi"))}</td></tr>'
        for t in a["ranked"]["trades"])
    tp_rows = "".join(
        f'<tr><td>{esc(x["ticker"])}</td><td>{esc(x["ticks"])}</td><td>{esc(x["drift_usd"])}</td>'
        f'<td>{esc(x["jumps_ge_010"])}</td><td>{esc(x["corr_price_seconds_to_close"])}</td></tr>'
        for x in a["time_price"]["top_by_jumps"])
    q_rows = "".join(f"<li><b>{esc(q[0])}:</b> {esc(q[1])} <i>Needed:</i> {esc(q[2])}</li>"
                     for q in OPEN_QUESTIONS)
    s_rows = "".join(f"<li><b>{esc(s[0])}:</b> {esc(s[1])} — {esc(s[2])}</li>" for s in SUGGESTIONS)
    p = a["pricing"]
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<style>
body{{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:#0f1419;color:#e6edf3;margin:0}}
header{{padding:28px 20px;background:linear-gradient(135deg,#12263a,#1b3a2d)}}
h1{{margin:0 0 8px;font-size:26px}} h2{{margin:26px 0 10px;border-bottom:1px solid #30363d;padding-bottom:6px}}
main{{max-width:1100px;margin:auto;padding:8px 20px 40px}} .cards{{display:flex;gap:12px;flex-wrap:wrap;margin-top:14px}}
.card{{background:#161b22;border:1px solid #30363d;border-radius:10px;padding:14px 18px;min-width:170px}}
.card b{{display:block;font-size:22px}} table{{border-collapse:collapse;width:100%;background:#161b22}}
th,td{{border:1px solid #30363d;padding:6px 8px;font-size:13px;text-align:left}} th{{background:#1c2531}}
.mut{{color:#8b949e;font-size:13px}} li{{margin:8px 0;line-height:1.45}} code{{background:#21262d;padding:1px 5px;border-radius:4px}}
</style></head><body>
<header><h1>SaveHumanity — Trade Analysis &amp; Strategy Research</h1>
<div class="mut">Session {esc(SESSION_ID)} · Issue #256 · read-only DB snapshot {esc(a['snapshot_iso'])} · Kalshi DEMO only · no orders placed by this session</div>
<div class="cards">
<div class="card">Signals<b>{esc(a['gates']['signals'])}</b>replica agreement {esc(a['gates']['replica_agreement'])}</div>
<div class="card">Closed PnL $<b>{esc(p['closed_actual_usd'])}</b>standardized ${esc(p['closed_standardized_usd'])}</div>
<div class="card">Trades<b>{esc(len(a['ranked']['trades']))}</b>{esc(a['ranked']['closed_ranked'].__len__())} closed</div>
<div class="card">Price ticks<b>{esc(a['time_price']['total_ticks'])}</b>{esc(a['time_price']['distinct_tickers'])} tickers</div>
<div class="card">Stale resting flagged<b>{esc(len(a['stale']))}</b>S1 guard (new)</div>
</div></header><main>
<h2>Validation gates (10 per event, ≥75% + hard gates)</h2>
<table><tr><th>Gate</th><th>Pass rate</th><th>Extra BETs if dropped</th><th>Extra BETs if flipped PASS</th></tr>{gates_rows}</table>
<h2>Trades</h2>
<table><tr><th>id</th><th>ticker</th><th>status</th><th>price $</th><th>pnl $</th><th>ROI</th></tr>{trade_rows}</table>
<h2>Time × price — deepest tickers</h2>
<table><tr><th>ticker</th><th>ticks</th><th>drift $</th><th>jumps ≥$0.10</th><th>corr(price, sec-to-close)</th></tr>{tp_rows}</table>
<h2>Open questions by expected impact</h2><ul>{q_rows}</ul>
<h2>Suggestions &amp; changes</h2><ul>{s_rows}</ul>
<h2>Limitations</h2><p class="mut">Sandbox egress to Kalshi/ESPN/NWS is TLS-blocked from bash; public GETs used the fetch tool. "
"Authenticated demo calls run only via GitHub Actions secrets. No verified finals (verified=1) in snapshot DB — "
"settlement truth comes from the canonical official ingest. Full detail: reports/SESSION_2026-12-28__shd1c84515__TRADE_ANALYSIS.md</p>
</main></body></html>"""


# Live public-GET snapshot captured via fetch tool during this session
# (2026-12-28, Kalshi DEMO public markets API, series KXNBAGAME, limit=4).
LIVE_SNAPSHOT_ROWS = [
    ["KXNBAGAME-27JAN02BOSPOR-POR", "Portland wins (vs Boston, Jan 2)", "0.47", "0.44", "0.48", "4", "26", "2027-01-05T03:00:00Z"],
    ["KXNBAGAME-27JAN02BOSPOR-BOS", "Boston wins (vs Portland, Jan 2)", "0.52", "0.52", "0.56", "4", "4", "2027-01-05T03:00:00Z"],
    ["KXNBAGAME-26DEC31NYKPHX-PHX", "Phoenix wins (vs New York, Dec 31)", "0.00", "0.41", "0.50", "0", "0", "2027-01-03T02:00:00Z"],
    ["KXNBAGAME-26DEC31NYKPHX-NYK", "New York wins (vs Phoenix, Dec 31)", "0.00", "0.43", "0.50", "0", "0", "2027-01-03T02:00:00Z"],
]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--md", default="reports/SESSION_2026-12-28__shd1c84515__TRADE_ANALYSIS.md")
    ap.add_argument("--html", default="dashboard/shd1c84515a7b3c9e2__index.html")
    args = ap.parse_args(argv)
    a = build_analysis(args.db)
    md = render_markdown(a, live_snapshot=LIVE_SNAPSHOT_ROWS)
    Path(args.md).parent.mkdir(parents=True, exist_ok=True)
    Path(args.md).write_text(md, encoding="utf-8")
    Path(args.html).parent.mkdir(parents=True, exist_ok=True)
    Path(args.html).write_text(render_html(a), encoding="utf-8")
    print(json.dumps({"md": args.md, "html": args.html,
                      "signals": a["gates"]["signals"],
                      "replica_agreement": a["gates"]["replica_agreement"],
                      "closed_pnl_usd": a["pricing"]["closed_actual_usd"],
                      "stale_flagged": len(a["stale"]),
                      "snapshot": a["snapshot_iso"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

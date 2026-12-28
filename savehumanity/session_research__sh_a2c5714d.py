"""Read-only session research pack (session sh_a2c5714d, issue #262).

Everything here reads the canonical DB copy read-only (SQLite URI
``mode=ro``) and the official finals feed. Nothing mutates shared state.

Sections:
  1. Gate counterfactuals on all 193 stored signals: which hard-gate sets
     would have admitted/blocked the 12 stored BET signals (all 10 traded
     signals failed AGREEMENT under the v1 rules).
  2. 1-unit confidence re-pricing of the 10 trades via the canonical
     ``staking.confidence_tier_units`` ladder.
  3. Time x price study on 36k ticks + 4.2k flagged >=$0.10 moves
     (resolution jumps separated from genuine mid-life moves; stored
     news URLs kept, Google-News search links constructed where absent
     and labelled as search links, never as fetched articles).
  4. Daily slate snapshot as of the last tick: full-game + player-prop
     markets with price in USD and seconds-to-close.
  5. Weather evidence verdict from canonical tables (honest small-n).
  6. Small-n calibration on the 9 trades resolvable from verified finals
     (2 exit-closed crosschecked + 7 bridge-settleable).
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import math
import sqlite3
import urllib.parse
from collections import defaultdict
from pathlib import Path

from .settlement_bridge__sh_a2c5714d import parse_finals_csv, run_audit as bridge_audit
from .staking import confidence_tier_units, contracts_for_units
from .validation import canonical_gate_key

SPORTS_LEAGUES = {"NBA", "NFL", "NCAA-FB", "NCAA-MB", "NCAA-WB",
                  "NCAA Football", "NCAA Men's Basketball", "NCAA Women's Basketball"}


def _ro_connect(db_path):
    conn = sqlite3.connect(f"file:{Path(db_path).resolve()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _iso(ts):
    return _dt.datetime.fromtimestamp(float(ts), _dt.timezone.utc).isoformat()


def _parse_close(s):
    if not s:
        return None
    try:
        d = _dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=_dt.timezone.utc)
    return d.timestamp()


# --------------------------------------------------------------------- gates

def gate_counterfactuals(conn):
    signals = [dict(r) for r in conn.execute("SELECT * FROM signals ORDER BY id")]
    gates_by_signal = defaultdict(dict)
    for r in conn.execute("SELECT signal_id, gate_name, passed, value FROM validation_gates"):
        key = canonical_gate_key(r["gate_name"])
        if key == "rest_travel":  # advisory only, never weighted
            continue
        gates_by_signal[r["signal_id"]][key] = bool(r["passed"])

    def disagreement(sig_id):
        row = conn.execute(
            "SELECT value FROM validation_gates WHERE signal_id=? AND gate_name='AGREEMENT'",
            (sig_id,)).fetchone()
        try:
            return float(row["value"]) if row else None
        except (TypeError, ValueError):
            return None

    def admits(sig, hard_keys):
        g = gates_by_signal.get(sig["id"], {})
        if not g:
            return False
        frac = sum(g.values()) / len(g)
        if frac < 0.75:
            return False
        return all(g.get(h) for h in hard_keys if h in g) and \
            all(h in g for h in hard_keys if h in ("provenance", "risk_limits"))

    rules = {
        "ACTUAL_STORED": None,  # stored decision column
        "HARD2_PROV_RISK": ("provenance", "risk_limits"),
        "SLATE_UNION_+AGREEMENT": ("provenance", "risk_limits", "agreement"),
        "MARKET_HARD_+EDGE": ("provenance", "risk_limits", "edge_ev",
                              "edge_vs_market"),
        "STRICT_ALL_GATES": "ALL",
    }
    out_rules = {}
    per_signal = {}
    for name, hard in rules.items():
        admitted = []
        for sig in signals:
            if name == "ACTUAL_STORED":
                ok = sig["decision"] == "BET"
            elif hard == "ALL":
                g = gates_by_signal.get(sig["id"], {})
                ok = bool(g) and all(g.values())
            else:
                ok = admits(sig, hard)
            if ok:
                admitted.append(sig["id"])
        out_rules[name] = {"admitted": len(admitted), "signal_ids": admitted}
    bet_ids = [s["id"] for s in signals if s["decision"] == "BET"]
    for sig in signals:
        if sig["id"] in bet_ids:
            g = gates_by_signal.get(sig["id"], {})
            per_signal[sig["id"]] = {
                "ticker": sig["ticker"], "strategy_id": sig["strategy_id"],
                "model_prob": sig["model_prob"], "market_prob": sig["market_prob"],
                "price_usd": sig["price_usd"], "ev_per_contract": sig["ev_per_contract"],
                "stored_units": sig["units"],
                "disagreement": disagreement(sig["id"]),
                "failed_gates": sorted(k for k, v in g.items() if not v),
                "passed_fraction": round(sum(g.values()) / len(g), 3) if g else None,
                "n_gates": len(g),
            }
    # gate pass rates overall
    pass_rates = {}
    for r in conn.execute(
            "SELECT gate_name, COUNT(*) n, SUM(passed) p FROM validation_gates "
            "GROUP BY gate_name"):
        pass_rates[r["gate_name"]] = {"n": r["n"], "passed": int(r["p"] or 0),
                                     "rate": round((r["p"] or 0) / r["n"], 4)}
    return {"rules": out_rules, "bet_signal_ids": bet_ids,
            "bet_signal_detail": per_signal, "gate_pass_rates": pass_rates,
            "n_signals": len(signals)}


# ------------------------------------------------------------------- staking

def staking_counterfactual(conn, gate_data, bridge):
    """Re-price each traded BET signal on the canonical 1-unit ladder."""
    trades = {r["signal_id"]: dict(r) for r in conn.execute("SELECT * FROM trades")}
    bridge_pnl = {v["trade_id"]: v.get("would_be_pnl_usd")
                  for v in bridge["open_trade_verdicts"]}
    rows = []
    for sid in gate_data["bet_signal_ids"]:
        det = gate_data["bet_signal_detail"][sid]
        tier = confidence_tier_units(
            p_final=det["model_prob"], price_usd=det["price_usd"],
            disagreement=det["disagreement"] or 9.9,
            ev_usd=det["ev_per_contract"])
        new_contracts = contracts_for_units(tier["units"], 10.0, det["price_usd"])
        t = trades.get(sid)
        rec = {"signal_id": sid, "ticker": det["ticker"],
               "disagreement": det["disagreement"],
               "stored_units": det["stored_units"], "stored_tier_note": "v1 stored",
               "ladder_units": tier["units"], "ladder_tier": tier["tier"],
               "ladder_reason": tier["reason"],
               "actual_contracts": t["contracts"] if t else None,
               "repriced_contracts": new_contracts,
               "price_usd": det["price_usd"]}
        if t:
            if t["status"] == "closed":
                # exit-booked PnL scaled linearly to repriced size (estimate, labelled)
                scale = (new_contracts / t["contracts"]) if t["contracts"] else 0
                rec["actual_pnl_usd"] = t["pnl_usd"]
                rec["repriced_pnl_est_usd"] = round(t["pnl_usd"] * scale, 2)
                rec["pnl_basis"] = "closed exit-booked, scaled"
            else:
                bp = bridge_pnl.get(t["id"])
                if bp is not None:
                    scale = (new_contracts / t["contracts"]) if t["contracts"] else 0
                    rec["actual_pnl_usd"] = None
                    rec["bridge_would_be_pnl_usd"] = bp
                    rec["repriced_pnl_est_usd"] = round(bp * scale, 2)
                    rec["pnl_basis"] = "bridge would-be (verified-final), scaled"
        rows.append(rec)
    return rows


# --------------------------------------------------------------- time x price

def _bucket(seconds_to_close):
    s = seconds_to_close
    if s is None:
        return "unknown"
    if s <= 0:
        return "<=0s (at/after close)"
    if s < 3600:
        return "0-1h to close"
    if s < 86400:
        return "1h-1d to close"
    if s < 604800:
        return "1-7d to close"
    return ">7d to close"


def time_price_study(conn):
    ticks = conn.execute(
        "SELECT ticker, ts, seconds_to_close, yes_mid FROM price_ticks "
        "ORDER BY ticker, ts").fetchall()
    buckets = defaultdict(lambda: {"n": 0, "moves": [], "sum_mid": 0.0})
    prev = {}
    for t in ticks:
        b = _bucket(t["seconds_to_close"])
        buckets[b]["n"] += 1
        if t["yes_mid"] is not None:
            buckets[b]["sum_mid"] += float(t["yes_mid"])
        p = prev.get(t["ticker"])
        if (p is not None and t["yes_mid"] is not None and p["yes_mid"] is not None
                and (t["ts"] - p["ts"]) <= 3600):
            # gap-filtered: only consecutive collector observations <=1h apart
            # count as tick-to-tick moves (cross-day first ticks are not moves)
            buckets[b]["moves"].append(abs(float(t["yes_mid"]) - float(p["yes_mid"])))
        prev[t["ticker"]] = t
    bucket_rows = []
    order = ["<=0s (at/after close)", "0-1h to close", "1h-1d to close",
             "1-7d to close", ">7d to close", "unknown"]
    for b in order:
        d = buckets.get(b)
        if not d:
            continue
        mv = sorted(d["moves"])
        def _med(v):
            n = len(v)
            return round(v[n // 2], 4) if n else None
        bucket_rows.append({
            "bucket": b, "ticks": d["n"],
            "mean_abs_tick_move_usd": round(sum(mv) / len(mv), 4) if mv else None,
            "median_abs_tick_move_usd": _med(mv),
            "share_zero_move": round(sum(1 for x in mv if x == 0) / len(mv), 4) if mv else None,
            "pairs": len(mv),
            "mean_mid": round(d["sum_mid"] / d["n"], 4) if d["n"] else None})

    moves = [dict(r) for r in conn.execute("SELECT * FROM price_moves ORDER BY ts DESC")]
    def is_resolution(m):
        return (m["from_price"] in (0.0, None) or (m["to_price"] or 0) >= 0.99
                or (m["to_price"] or 1) <= 0.01)
    resolution = [m for m in moves if is_resolution(m)]
    genuine = [m for m in moves if not is_resolution(m)]
    genuine_sorted = sorted(genuine, key=lambda m: -abs(m["move_usd"] or 0))[:12]
    titles = {r["ticker"]: r["title"] for r in
              conn.execute("SELECT ticker, title FROM markets")}
    jump_rows = []
    for m in genuine_sorted:
        title = titles.get(m["ticker"], "")
        news = (m.get("news_urls") or "").splitlines()
        news = [n for n in news if n.strip()]
        q = urllib.parse.quote(f"{title} {m['ticker']}".strip())
        jump_rows.append({
            "ticker": m["ticker"], "title": title,
            "ts_iso": _iso(m["ts"]), "from_price": m["from_price"],
            "to_price": m["to_price"], "move_usd": m["move_usd"],
            "stored_news_urls": news,
            "google_news_search_url":
                f"https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en",
            "news_status": m.get("news_status")})
    with_news = sum(1 for m in moves if (m.get("news_urls") or "").strip())
    return {
        "ticks_total": len(ticks),
        "buckets": bucket_rows,
        "moves_total": len(moves),
        "resolution_like_moves": len(resolution),
        "genuine_moves_ge_0p10": len(genuine),
        "moves_with_stored_news_urls": with_news,
        "top_genuine_jumps": jump_rows,
    }


# ---------------------------------------------------------------------- slate

def _classify(m):
    """moneyline | player_prop | other_game (spread/total/team-total)."""
    if m.get("market_kind") == "player_prop":
        return "player_prop"
    title = (m.get("title") or "").strip()
    if m.get("market_kind") == "moneyline" or title.endswith(" wins"):
        return "moneyline"
    if ": " in title and "+" in title:
        return "player_prop"
    return "other_game"


def slate_snapshot(conn, snapshot_ts):
    rows = [dict(r) for r in conn.execute(
        "SELECT ticker, title, category, league, yes_bid, yes_ask, yes_mid, "
        "last_price, open_interest, volume, close_time, market_kind, side_team "
        "FROM markets")]
    sports, weather_n, by_category = [], 0, defaultdict(int)
    for m in rows:
        if m.get("category"):
            by_category[m["category"]] += 1
        if (m.get("category") or "") == "Weather":
            ct = _parse_close(m.get("close_time"))
            if ct is not None and ct > snapshot_ts:
                weather_n += 1
        if m.get("league") in SPORTS_LEAGUES:
            ct = _parse_close(m.get("close_time"))
            if ct is not None and ct > snapshot_ts:
                m["_seconds_to_close"] = int(ct - snapshot_ts)
                sports.append(m)
    full, props, other = [], [], []
    for m in sports:
        cls = _classify(m)
        m["_cls"] = cls
        (full if cls == "moneyline" else props if cls == "player_prop" else other).append(m)
    def slim(m):
        return {"ticker": m["ticker"], "title": m["title"], "league": m["league"],
                "yes_bid_usd": m["yes_bid"], "yes_ask_usd": m["yes_ask"],
                "yes_mid_usd": m["yes_mid"], "last_price_usd": m["last_price"],
                "open_interest": m["open_interest"], "volume": m["volume"],
                "close_time": m["close_time"],
                "seconds_to_close": m["_seconds_to_close"]}
    full_sorted = sorted(full, key=lambda m: -(m["open_interest"] or 0))
    props_sorted = sorted(props, key=lambda m: -(m["open_interest"] or 0))
    by_league = defaultdict(lambda: {"moneyline": 0, "player_props": 0, "other_game": 0})
    for m in sports:
        by_league[m["league"]][{"moneyline": "moneyline", "player_prop": "player_props",
                                "other_game": "other_game"}[m["_cls"]]] += 1
    return {
        "snapshot_ts": snapshot_ts, "snapshot_iso": _iso(snapshot_ts),
        "sports_open_markets": len(sports),
        "full_game_open": len(full), "player_props_open": len(props),
        "other_game_open": len(other),
        "by_league": dict(by_league),
        "weather_open_markets": weather_n,
        "universe_by_category_top": dict(
            sorted(by_category.items(), key=lambda kv: -kv[1])[:20]),
        "full_game_top_by_open_interest": [slim(m) for m in full_sorted[:60]],
        "props_top_by_open_interest": [slim(m) for m in props_sorted[:40]],
    }


# -------------------------------------------------------------------- weather

def weather_verdict(conn):
    ev = [dict(r) for r in conn.execute("SELECT source, COUNT(*) n FROM weather_events GROUP BY source")]
    rev = [dict(r) for r in conn.execute("SELECT source, COUNT(*) n FROM weather_revisions GROUP BY source")]
    act = conn.execute("SELECT COUNT(*) FROM weather_actuals").fetchone()[0]
    return {"events_by_source": ev, "revisions_by_source": rev,
            "actuals_rows": act,
            "verdict": ("Canonical weather tables contain ONLY seed-synthetic "
                        "rows (KXHIGH-SEED-DEMO, repeated 58.5->61.0->60.2 pattern) "
                        "and zero actuals: no live forecast-revision event study "
                        "is possible from canonical tables today. Live weather "
                        "tickers exist in the demo markets ingest (see slate "
                        "weather_open_markets); revision ingestion is the gap.")}


# ---------------------------------------------------------------- calibration

def calibration_small_n(conn, bridge):
    """Model vs market log-loss/Brier on the 9 final-resolvable trades."""
    bridge_by_trade = {v["trade_id"]: v for v in bridge["open_trade_verdicts"]}
    closed_x = {c["trade_id"]: c for c in bridge["closed_trade_crosscheck"]}
    sig_by_trade = {}
    for r in conn.execute("SELECT id, signal_id FROM trades"):
        sig_by_trade[r["id"]] = r["signal_id"]
    sigs = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM signals")}
    rows = []
    def add(trade_id, won, basis):
        sid = sig_by_trade.get(trade_id)
        s = sigs.get(sid) if sid else None
        if not s or won is None:
            return
        rows.append({"trade_id": trade_id, "signal_id": sid, "basis": basis,
                     "won": bool(won), "model_prob": s["model_prob"],
                     "market_prob": s["market_prob"], "price_usd": s["price_usd"]})
    for tid, v in bridge_by_trade.items():
        if v["verdict"] == "settleable_now":
            add(tid, v["outcome"] == "win", "bridge_verified_final")
    for tid, c in closed_x.items():
        if c["final_check"] == "matched" and c["hold_to_final_pnl_usd"] is not None:
            add(tid, c["hold_to_final_pnl_usd"] > 0, "exit_closed_hold_counterfactual")
    def logloss(key):
        vals = []
        for r in rows:
            p = min(max(r[key] if r[key] is not None else 0.5, 1e-6), 1 - 1e-6)
            y = 1.0 if r["won"] else 0.0
            vals.append(-(y * math.log(p) + (1 - y) * math.log(1 - p)))
        return round(sum(vals) / len(vals), 4) if vals else None
    def brier(key):
        vals = []
        for r in rows:
            p = r[key] if r[key] is not None else 0.5
            y = 1.0 if r["won"] else 0.0
            vals.append((p - y) ** 2)
        return round(sum(vals) / len(vals), 4) if vals else None
    return {"n": len(rows), "rows": rows,
            "model_logloss": logloss("model_prob"),
            "market_logloss": logloss("market_prob"),
            "model_brier": brier("model_prob"),
            "market_brier": brier("market_prob"),
            "warning": "n=9 final-resolvable trades only; exploratory, not a skill claim."}


# ------------------------------------------------------------------------ main

def run(db_path, finals_path):
    conn = _ro_connect(db_path)
    try:
        snapshot_ts = conn.execute("SELECT MAX(ts) FROM price_ticks").fetchone()[0]
        if snapshot_ts is None:
            snapshot_ts = conn.execute("SELECT MAX(retrieved_at) FROM markets").fetchone()[0]
        gates = gate_counterfactuals(conn)
        bridge = bridge_audit(db_path, finals_path)
        staking = staking_counterfactual(conn, gates, bridge)
        tp = time_price_study(conn)
        slate = slate_snapshot(conn, float(snapshot_ts))
        weather = weather_verdict(conn)
        weather["verdict"] += f" Open weather markets in snapshot: {slate['weather_open_markets']}."
        calib = calibration_small_n(conn, bridge)
        trades = [dict(r) for r in conn.execute(
            "SELECT id, signal_id, ticker, status, contracts, price_usd, units, "
            "pnl_usd, outcome FROM trades ORDER BY id")]
    finally:
        conn.close()
    return {"snapshot_ts": snapshot_ts, "snapshot_iso": _iso(snapshot_ts),
            "gates": gates, "staking_counterfactual": staking,
            "time_price": tp, "slate": slate, "weather": weather,
            "calibration": calib, "trades": trades,
            "bridge_summary": bridge["summary"]}


def main():
    ap = argparse.ArgumentParser(description="Session research pack (read-only)")
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--finals", default="data/finals/official_finals_feed.csv")
    ap.add_argument("--json-out", required=True)
    args = ap.parse_args()
    payload = run(args.db, args.finals)
    Path(args.json_out).write_text(json.dumps(payload, indent=2))
    print(f"snapshot {payload['snapshot_iso']} ({payload['snapshot_ts']})")
    print("rules:", {k: v["admitted"] for k, v in payload["gates"]["rules"].items()})
    print("bridge:", payload["bridge_summary"])
    print("calibration n:", payload["calibration"]["n"],
          "model LL", payload["calibration"]["model_logloss"],
          "market LL", payload["calibration"]["market_logloss"])
    print("slate sports open:", payload["slate"]["sports_open_markets"],
          "full", payload["slate"]["full_game_open"],
          "props", payload["slate"]["player_props_open"])


if __name__ == "__main__":
    main()

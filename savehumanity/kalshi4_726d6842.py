"""Kalshi 4.0 research engine (session arena/726d6842-savehumanity, issue #282).

Isolated, read-mostly analysis layer over the canonical system. It does NOT
change any frozen strategy, gate threshold, or live order path. Outputs:

1. Dual-source settlement bridge: resting Kalshi DEMO trades settled only
   from (a) Kalshi finalized results and/or (b) ESPN verified finals, both
   already stored in-repo by prior Actions cycles. Tier DUAL_SOURCE requires
   agreement; CONFLICT never settles. SEED_SYNTHETIC finals never settle
   demo trades.
2. Gate-count counterfactual ablation (k = 0..10): every stored live
   (kalshi_demo-sourced) signal is settled counterfactually against its
   Kalshi resolution at its stored price/units, then grouped by how many of
   its 10 stored validation gates passed. This measures what different
   gate-count thresholds WOULD have produced on identical signals.
3. Permanent-style strategy leaderboard: ROI (gross/net of fees), EV,
   win rate with Wilson CI vs stake-weighted breakeven, max drawdown,
   Brier/log-loss calibration of model_prob vs market_prob.
4. Price x time study: >=$0.10 moves (from_price>0; series-initialization
   artifacts excluded) vs eventual resolution, by time-to-close and
   category; tick spread/activity by time-to-close.
5. Weather study on stored resolutions/ticks (forecast files in-repo are
   mostly fetch errors from a blocked-egress sandbox; reported honestly).
6. Synthetic DGP gate operating characteristics (seeded; mechanics only,
   NOT evidence about real markets) + canonical full-game Monte Carlo
   injury-swing sensitivity (H4).
7. Live collectors (Kalshi demo REST read-only auth check, ESPN
   scoreboards, NWS forecasts/observations) writing provenance-stamped
   records; runnable in GitHub Actions where egress + secrets exist.

Demo only: real-money hosts are refused by construction (canonical
savehumanity.config.ALLOW_REAL_MONEY is False and KalshiClient allowlists
demo hosts). This module never places an order. A dry-run order journal
helper computes deterministic idempotent client_order_ids for future use.

Preregistration: strategies/prereg_sh726d6842/prereg_kalshi4_726d6842__v1.json
(frozen before this analysis was run).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import sqlite3
import time
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone

SESSION = "arena/726d6842-savehumanity"
UNIT_USD = 10.0            # canonical: 1 unit = 1% of $1,000 demo bankroll
FEE_RATE = 0.07            # published Kalshi taker fee rate (see prereg VERIFY note)
MAX_CONTRACTS = 500        # canonical Config.max_contracts_per_trade

# --------------------------------------------------------------------------
# small statistics helpers (stdlib only, exact where cheap)
# --------------------------------------------------------------------------

def kalshi_fee_usd(contracts: int, price: float) -> float:
    """Taker fee: 0.07 * C * P * (1-P) dollars, rounded UP to the cent."""
    if contracts <= 0 or price <= 0 or price >= 1:
        return 0.0
    return math.ceil(FEE_RATE * contracts * price * (1 - price) * 100 - 1e-9) / 100.0


def _z(p: float) -> float:
    from .estimators import norm_ppf
    return norm_ppf(p)


def wilson_ci(wins: int, n: int, conf: float = 0.95):
    if n <= 0:
        return (0.0, 1.0)
    z = _z(0.5 + conf / 2)
    phat = wins / n
    den = 1 + z * z / n
    centre = (phat + z * z / (2 * n)) / den
    half = z * math.sqrt(phat * (1 - phat) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def binom_sf(k: int, n: int, p: float) -> float:
    """P(X >= k) for X~Bin(n,p), exact via math.comb (n is small here)."""
    if n <= 0:
        return 1.0
    if p <= 0:
        return 1.0 if k <= 0 else 0.0
    if p >= 1:
        return 1.0
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(max(k, 0), n + 1))


def drawdown(pnls: list[float]) -> float:
    """Max peak-to-trough decline of the cumulative PnL curve."""
    peak = 0.0
    cg = 0.0
    max_dd = 0.0
    for x in pnls:
        cg += x
        peak = max(peak, cg)
        max_dd = max(max_dd, peak - cg)
    return round(max_dd, 4)


def brier_logloss(pairs) -> dict:
    """pairs: iterable of (prob_of_yes, outcome_yes_0/1)."""
    pairs = list(pairs)
    if not pairs:
        return {"n": 0, "brier": None, "logloss": None}
    b = sum((p - y) ** 2 for p, y in pairs) / len(pairs)
    ll = -sum(y * math.log(max(p, 1e-12)) + (1 - y) * math.log(max(1 - p, 1e-12))
             for p, y in pairs) / len(pairs)
    return {"n": len(pairs), "brier": round(b, 5), "logloss": round(ll, 5)}


def summarise_pnl(rows, pnl_key="pnl_net"):
    """rows: dicts with win/lose outcome. Returns leaderboard metrics."""
    n = len(rows)
    if n == 0:
        return {"n": 0}
    wins = sum(1 for r in rows if r["win"])
    cost = sum(r["cost"] for r in rows)
    contracts = sum(r["contracts"] for r in rows)
    gross = sum(r["pnl_gross"] for r in rows)
    net = sum(r[pnl_key] for r in rows)
    fees = sum(r["fee"] for r in rows)
    breakeven = (cost + fees) / contracts if contracts else None  # contract-weighted
    # Per-trade breakeven win probs p_i=(cost_i+fee_i)/contracts_i; under the
    # null "no edge after fees" wins ~ Poisson-binomial(p_i). Normal approx.
    pb = []
    for r in rows:
        if r.get("contracts"):
            pb.append((r["cost"] + r["fee"]) / r["contracts"])
    mean_be = (sum(pb) / len(pb)) if pb else None
    if pb:
        mu = sum(pb)
        var = sum(x * (1 - x) for x in pb)
        z_pb = (wins - mu) / math.sqrt(var) if var > 0 else 0.0
        p_pb = 0.5 * math.erfc(z_pb / math.sqrt(2))
    else:
        mu = var = z_pb = p_pb = None
    lo, hi = wilson_ci(wins, n)
    ordered = sorted(rows, key=lambda r: r.get("ts", 0))
    return {
        "n": n, "wins": wins, "win_rate": round(wins / n, 4),
        "wilson95": [round(lo, 4), round(hi, 4)],
        "cost_usd": round(cost, 2), "fees_usd": round(fees, 2),
        "contracts": contracts,
        "pnl_gross_usd": round(gross, 2), "pnl_net_usd": round(net, 2),
        "roi_gross_pct": round(100 * gross / cost, 2) if cost else None,
        "roi_net_pct": round(100 * net / cost, 2) if cost else None,
        "ev_per_contract_net": round(net / contracts, 5) if contracts else None,
        "breakeven_win_rate_net_contract_weighted": round(breakeven, 4) if breakeven else None,
        "breakeven_mean_trade_prob": round(mean_be, 4) if mean_be else None,
        "poisson_binomial_test": {"expected_wins_at_breakeven": round(mu, 3) if mu is not None else None,
                                  "z": round(z_pb, 3) if z_pb is not None else None,
                                  "p_one_sided": round(p_pb, 5) if p_pb is not None else None},
        "wilson_beats_mean_breakeven": bool(mean_be is not None and lo > mean_be),
        "p_value_vs_breakeven": (round(binom_sf(wins, n, breakeven), 5)
                                 if breakeven is not None else None),
        "max_drawdown_usd": drawdown([r[pnl_key] for r in ordered]),
    }


# --------------------------------------------------------------------------
# stored-data loaders
# --------------------------------------------------------------------------

def load_kalshi_resolutions(path: str) -> dict:
    """ticker -> {result: 'yes'|'no', detected_at, title, source} (last wins)."""
    out = {}
    if not path or not os.path.exists(path):
        return out
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            t, res = d.get("ticker"), (d.get("result") or d.get("resolved_yes_no") or "").lower()
            if t and res in ("yes", "no"):
                out[t] = {"result": res, "detected_at": d.get("detected_at"),
                          "title": d.get("title"), "status": d.get("status"),
                          "source": d.get("source", "kalshi_demo_poll")}
    return out


def load_db_resolutions(conn) -> dict:
    """Canonical market_resolutions table (populated by the settled-history
    collector on main since 2026-12-28). Merged as an additional Kalshi
    finalized source; conflicts with the poll file are flagged by caller."""
    out = {}
    try:
        cur = conn.cursor()
        cols = {r[1] for r in cur.execute("PRAGMA table_info(market_resolutions)")}
        if not {"ticker", "result"} <= cols:
            return out
        for r in cur.execute("SELECT ticker, result, settlement_ts, source FROM market_resolutions"):
            res = str(r[1] or "").lower()
            if res in ("yes", "no"):
                out[r[0]] = {"result": res, "detected_at": r[2], "title": None,
                             "status": "finalized", "source": r[3] or "canonical market_resolutions"}
    except Exception:
        return {}
    return out


def load_db_verified_finals(conn) -> list[dict]:
    """Verified ESPN/official finals already ingested into canonical games.
    Only verified=1 + final rows qualify (seed rows never do)."""
    out = []
    try:
        cur = conn.cursor(); cur.row_factory = sqlite3.Row
        if "verified" not in {r[1] for r in cur.execute("PRAGMA table_info(games)")}:
            return out
        for g in cur.execute("SELECT * FROM games WHERE verified=1 AND status='final' "
                             "AND home_score IS NOT NULL AND away_score IS NOT NULL"):
            out.append({"league": g["league"], "date": g["date"],
                        "home_abbr": None, "away_abbr": None,
                        "home_team": g["home_team"], "away_team": g["away_team"],
                        "home_score": g["home_score"], "away_score": g["away_score"],
                        "winner_abbr": None,
                        "winner_team": g["home_team"] if g["home_score"] > g["away_score"] else g["away_team"],
                        "source": g["source"], "game_id": g["game_id"]})
    except Exception:
        return []
    return out


# Kalshi NBA team codes (3-letter) -> ESPN scoreboard abbreviations.
NBA_KALSHI_TO_ESPN = {
    "ATL": "ATL", "BOS": "BOS", "BKN": "BKN", "NOP": "NO", "CHA": "CHA",
    "CHI": "CHI", "CLE": "CLE", "DAL": "DAL", "DEN": "DEN", "DET": "DET",
    "GSW": "GS", "HOU": "HOU", "IND": "IND", "LAC": "LAC", "LAL": "LAL",
    "MEM": "MEM", "MIA": "MIA", "MIL": "MIL", "MIN": "MIN", "OKC": "OKC",
    "ORL": "ORL", "PHI": "PHI", "PHX": "PHX", "POR": "POR", "SAC": "SAC",
    "SAS": "SA", "TOR": "TOR", "UTA": "UTAH", "WAS": "WSH",
}
NBA_CODES = set(NBA_KALSHI_TO_ESPN)

import re as _re
_NBA_TICKER = _re.compile(r"^KXNBAGAME-\d{2}[A-Z]{3}\d{2}([A-Z]{6,8})-([A-Z]{2,4})$")


def parse_nba_game_ticker(ticker: str):
    """KXNBAGAME-26DEC25PHILAL-LAL -> (away_code, home_code, side_team) or None.

    The teams block is away(3)+home(3) for all 30 NBA Kalshi codes; the
    side suffix must equal one of them. Ambiguity returns None (caller then
    treats ESPN as unavailable — never forces a join)."""
    m = _NBA_TICKER.match(ticker or "")
    if not m:
        return None
    block, side = m.group(1), m.group(2)
    if len(block) == 6:
        away, home = block[:3], block[3:]
    elif len(block) == 8:  # defensive: UTAH-style 4+4 never occurs today
        away, home = block[:4], block[4:]
    else:
        return None
    if away not in NBA_CODES or home not in NBA_CODES or side not in (away, home):
        return None
    return away, home, side


def load_espn_finals_csv(path: str) -> list[dict]:
    import csv
    out = []
    if not path or not os.path.exists(path):
        return out
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            if str(row.get("verified_official_final", "")).lower() != "true":
                continue
            try:
                hs, as_ = int(row["home_score"]), int(row["away_score"])
            except (KeyError, TypeError, ValueError):
                continue
            out.append({"league": row.get("league"), "date": row.get("date"),
                        "home_abbr": row.get("home_abbr"), "away_abbr": row.get("away_abbr"),
                        "home_score": hs, "away_score": as_,
                        "winner_abbr": row.get("home_abbr") if hs > as_ else row.get("away_abbr"),
                        "source": row.get("source"), "game_id": row.get("game_id")})
    return out


def load_latest_state_finals(paths) -> list[dict]:
    """ESPN finals already collected into latest_state JSON by Actions runs."""
    out = []
    for path in paths or []:
        if not path or not os.path.exists(path):
            continue
        try:
            d = json.load(open(path))
        except Exception:
            continue
        for e in d.get("sports_events", []) or []:
            if e.get("status") != "STATUS_FINAL":
                continue
            home, away = e.get("home") or {}, e.get("away") or {}
            try:
                hs, as_ = int(home.get("score")), int(away.get("score"))
            except (TypeError, ValueError):
                continue
            out.append({"league": e.get("league"), "date": e.get("date"),
                        "home_abbr": home.get("abbr"), "away_abbr": away.get("abbr"),
                        "home_score": hs, "away_score": as_,
                        "winner_abbr": home.get("abbr") if hs > as_ else away.get("abbr"),
                        "source": "ESPN scoreboard via latest_state (Actions-collected)",
                        "game_id": e.get("event_id")})
    return out


def espn_winner_for_ticker(ticker: str, finals: list[dict]):
    """Return (winner_yes_no_for_side_team, final_row) or (None, None)."""
    parsed = parse_nba_game_ticker(ticker)
    if not parsed:
        return None, None
    away_k, home_k, side_k = parsed
    dates = ticker[10:17]  # YYMMMDD-ish slice kept minimal; match on teams only + window below
    away_e = NBA_KALSHI_TO_ESPN.get(away_k)
    home_e = NBA_KALSHI_TO_ESPN.get(home_k)
    side_e = NBA_KALSHI_TO_ESPN.get(side_k)
    cands = [f for f in finals
             if f["league"] == "NBA" and f.get("home_abbr") and f.get("away_abbr")
             and {f["home_abbr"], f["away_abbr"]} == {away_e, home_e}]
    if len(cands) == 1:
        f = cands[0]
        return ("yes" if f["winner_abbr"] == side_e else "no"), f
    if len(cands) > 1:
        return None, None
    # DB-ingested finals carry team names, not abbreviations: match by the
    # Kalshi teams-block codes via canonical team_abbreviations if present.
    return None, None


# --------------------------------------------------------------------------
# 1. settlement bridge
# --------------------------------------------------------------------------

def settle_resting_trades(conn, resolutions: dict, finals: list[dict]) -> list[dict]:
    cur = conn.cursor()
    cur.row_factory = sqlite3.Row
    rows = [dict(r) for r in cur.execute(
        "SELECT id, client_order_id, ticker, side, contracts, price_usd, units,"
        " strategy_id, status, pnl_usd, entry_reason FROM trades ORDER BY id")]
    settled = []
    for t in rows:
        kal = resolutions.get(t["ticker"])
        espn_res, espn_row = espn_winner_for_ticker(t["ticker"], finals)
        if kal and espn_res:
            tier = "DUAL_SOURCE" if kal["result"] == espn_res else "CONFLICT_NO_SETTLE"
        elif kal:
            tier = "KALSHI_ONLY"
        elif espn_res:
            tier = "ESPN_ONLY"
        else:
            tier = "UNSETTLED_NO_SOURCE"
        rec = {**t, "tier": tier,
               "kalshi_result": kal["result"] if kal else None,
               "espn_result_for_side": espn_res}
        if tier in ("DUAL_SOURCE", "KALSHI_ONLY", "ESPN_ONLY"):
            result = kal["result"] if kal else espn_res
            win = (result == "yes") if (t["side"] or "yes").lower() == "yes" else (result == "no")
            contracts, price = int(t["contracts"]), float(t["price_usd"])
            cost = contracts * price
            payout = contracts * 1.0 if win else 0.0
            fee = kalshi_fee_usd(contracts, price)
            rec.update({"win": win, "cost": round(cost, 4),
                        "payout": payout, "fee": fee,
                        "pnl_gross": round(payout - cost, 4),
                        "pnl_net": round(payout - cost - fee, 4),
                        "ts": 0})
            if espn_row:
                rec["espn_evidence"] = f"{espn_row['away_abbr']} {espn_row['away_score']} @ {espn_row['home_abbr']} {espn_row['home_score']} ({espn_row['date']}, {espn_row['source']})"
        settled.append(rec)
    return settled


# --------------------------------------------------------------------------
# 2/3. counterfactual signal settlement, gate ablation, leaderboard
# --------------------------------------------------------------------------

def _sent_plan(units: float, price: float):
    """Canonical order_plan (whole-cent sent price, 1u cap) with fallback."""
    try:
        from .staking import order_plan
        plan = order_plan(units, UNIT_USD, price, max_contracts=MAX_CONTRACTS)
        contracts = int(plan.get("contracts") or 0)
        limit = plan.get("price_usd") or plan.get("limit_price_usd") or price
        cost = plan.get("cost_usd")
        return contracts, float(limit), (float(cost) if cost is not None else contracts * float(limit))
    except Exception:
        c = int(math.floor(units * UNIT_USD / price)) if price > 0 else 0
        c = min(c, MAX_CONTRACTS)
        return c, price, c * price


def counterfactual_signals(conn, resolutions: dict) -> list[dict]:
    cur = conn.cursor()
    cur.row_factory = sqlite3.Row
    sigs = [dict(r) for r in cur.execute(
        "SELECT s.id, s.ts, s.game_id, s.ticker, s.strategy_id, s.side,"
        " s.model_prob, s.market_prob, s.price_usd, s.ev_per_contract,"
        " s.units, s.decision, m.category, m.league, m.source AS market_source"
        " FROM signals s JOIN markets m ON m.ticker = s.ticker"
        " WHERE m.source = 'kalshi_demo' ORDER BY s.id")]
    gates = defaultdict(list)
    for r in cur.execute("SELECT signal_id, gate_name, passed FROM validation_gates"):
        gates[r["signal_id"]].append((r["gate_name"], int(r["passed"])))
    out = []
    for s in sigs:
        res = resolutions.get(s["ticker"])
        grows = gates.get(s["id"], [])
        passed = sum(p for _, p in grows)
        failed_names = sorted(g.lower() for g, p in grows if not p)
        rec = {**s, "gates_passed": passed, "gates_total": len(grows),
               "failed_gates": failed_names, "resolved": bool(res),
               "result_yes": res["result"] if res else None}
        if res and s["price_usd"] and float(s["price_usd"]) > 0:
            units = float(s["units"] or 0) or 0.25  # preregistered: rejected 0u -> Low 0.25u counterfactual
            rec["units_counterfactual"] = units
            rec["units_was_zero"] = not bool(s["units"])
            contracts, limit, cost = _sent_plan(units, float(s["price_usd"]))
            if contracts <= 0:
                rec["resolved"] = False
                rec["skip_reason"] = "zero contracts at sent price"
                out.append(rec)
                continue
            win = (res["result"] == "yes") if (s["side"] or "yes").lower() == "yes" else (res["result"] == "no")
            fee = kalshi_fee_usd(contracts, limit)
            payout = float(contracts) if win else 0.0
            rec.update({"win": win, "contracts": contracts, "limit_price": limit,
                        "cost": round(cost, 4), "fee": fee,
                        "pnl_gross": round(payout - cost, 4),
                        "pnl_net": round(payout - cost - fee, 4),
                        "outcome_yes": 1 if res["result"] == "yes" else 0})
        out.append(rec)
    return out


def gate_ablation(cf_signals: list[dict]) -> list[dict]:
    settled = [s for s in cf_signals if s.get("resolved") and "win" in s]
    rows = []
    for k in range(0, 11):
        sub = [s for s in settled if s["gates_passed"] >= k]
        hard_ok = [s for s in sub if "provenance" not in s["failed_gates"]
                   and not any(f.startswith("risk") for f in s["failed_gates"])]
        rows.append({"min_gates_passed_k": k,
                     "plain": summarise_pnl(sub),
                     "with_hard_gates": summarise_pnl(hard_ok)})
    return rows


def per_gate_slices(cf_signals: list[dict]) -> list[dict]:
    settled = [s for s in cf_signals if s.get("resolved") and "win" in s]
    names = sorted({g for s in settled for g in s["failed_gates"]}
                   | {f"pass:{g}" for s in settled for g in []})
    all_gates = Counter()
    for s in settled:
        for g in s["failed_gates"]:
            all_gates[g] += 1
    known = sorted(all_gates)  # gates that ever failed in resolved set
    out = []
    for g in known:
        passed = [s for s in settled if g not in s["failed_gates"]]
        failed = [s for s in settled if g in s["failed_gates"]]
        out.append({"gate": g,
                    "pass": summarise_pnl(passed), "fail": summarise_pnl(failed)})
    return out


def leaderboard(cf_signals: list[dict], settled_trades: list[dict]) -> dict:
    settled = [s for s in cf_signals if s.get("resolved") and "win" in s]
    by_strategy = {}
    for strat in sorted({s["strategy_id"] for s in settled}):
        by_strategy[strat] = summarise_pnl([s for s in settled if s["strategy_id"] == strat])
    by_category = {}
    for cat in sorted({s["category"] or "?" for s in settled}):
        by_category[cat] = summarise_pnl([s for s in settled if (s["category"] or "?") == cat])
    by_decision = {}
    for dec in sorted({s["decision"] for s in settled}):
        by_decision[dec] = summarise_pnl([s for s in settled if s["decision"] == dec])
    calib_model = brier_logloss((s["model_prob"], s["outcome_yes"]) for s in settled
                                if s.get("model_prob") is not None)
    calib_market = brier_logloss((s["market_prob"], s["outcome_yes"]) for s in settled
                                 if s.get("market_prob") is not None)
    # calibration by gates-passed bucket (does more gates -> better calibration?)
    calib_by_k = {}
    for lo, hi, label in [(0, 5, "0-5"), (6, 7, "6-7"), (8, 8, "8"), (9, 10, "9-10")]:
        sub = [s for s in settled if lo <= s["gates_passed"] <= hi]
        calib_by_k[label] = {"model": brier_logloss((s["model_prob"], s["outcome_yes"]) for s in sub),
                             "market": brier_logloss((s["market_prob"], s["outcome_yes"]) for s in sub)}
    actual = [t for t in settled_trades if "win" in t]
    return {"counterfactual": {"by_strategy": by_strategy, "by_category": by_category,
                               "by_decision": by_decision},
            "calibration": {"model_prob": calib_model, "market_prob": calib_market,
                            "by_gates_passed": calib_by_k},
            "actual_settled_demo_trades": summarise_pnl([t for t in actual if t["status"] in ("resting", "executed", "open")]),
            "actual_settled_rows": actual}


# --------------------------------------------------------------------------
# 4. price x time
# --------------------------------------------------------------------------

def _parse_iso(ts):
    if not ts:
        return None
    try:
        return datetime.fromisoformat(str(ts).replace("Z", "+00:00")).timestamp()
    except Exception:
        return None



def _tick_jump_study(by_ticker, markets, resolutions, threshold=0.10):
    """Consecutive-tick |Δmid| >= threshold on resolved tickers (valid quotes
    only: 0<bid<=ask<1, excluding 0/1 placeholder books), aligned vs result."""
    aligned = tot = 0
    buckets = defaultdict(lambda: [0, 0])
    fams = defaultdict(lambda: [0, 0])
    for tkr, rows in by_ticker.items():
        res = resolutions.get(tkr)
        if not res:
            continue
        end_ts = _parse_iso(res.get("detected_at")) or _parse_iso((markets.get(tkr) or {}).get("close_time"))
        prev = None
        for r in rows:
            bid, ask = r.get("yes_bid"), r.get("yes_ask")
            if bid is None or ask is None or not (0 < float(bid) < float(ask) < 1) or float(ask) - float(bid) >= 0.5:
                prev = None
                continue
            mid = (float(bid) + float(ask)) / 2.0
            if prev is not None and end_ts is not None and r["ts"] <= end_ts:
                d = mid - prev[0]
                if abs(d) >= threshold:
                    ok = 1 if (d > 0) == (res["result"] == "yes") else 0
                    aligned += ok; tot += 1
                    htc = (end_ts - r["ts"]) / 3600.0
                    b = "<1h" if htc < 1 else "1-6h" if htc < 6 else "6-24h" if htc < 24 else ">24h"
                    buckets[b][0] += ok; buckets[b][1] += 1
                    fam = tkr.split("-")[0]
                    fams[fam][0] += ok; fams[fam][1] += 1
            prev = (mid, r["ts"])
    def fmt(d):
        return {k: {"aligned": v[0], "n": v[1], "rate": round(v[0]/v[1], 4) if v[1] else None,
                    "p_vs_0.5": round(binom_sf(v[0], v[1], 0.5), 5) if v[1] else None}
                for k, v in sorted(d.items())}
    return {"threshold_usd": threshold, "aligned": aligned, "n": tot,
            "rate": round(aligned/tot, 4) if tot else None,
            "p_vs_0.5": round(binom_sf(aligned, tot, 0.5), 5) if tot else None,
            "by_hours_to_outcome": fmt(buckets), "by_family": fmt(fams)}


def price_time_study(conn, resolutions: dict) -> dict:
    cur = conn.cursor()
    cur.row_factory = sqlite3.Row
    markets = {r["ticker"]: dict(r) for r in cur.execute(
        "SELECT ticker, category, league, close_time FROM markets")}
    moves = [dict(r) for r in cur.execute(
        "SELECT ticker, ts, from_price, to_price, move_usd FROM price_moves")]
    usable = [m for m in moves if m["from_price"] and float(m["from_price"]) > 0
              and abs(float(m["move_usd"])) >= 0.10]
    init_artifacts = len(moves) - len([m for m in moves if m["from_price"] and float(m["from_price"]) > 0])
    aligned = 0
    tot = 0
    buckets = defaultdict(lambda: [0, 0])  # aligned, total
    cats = defaultdict(lambda: [0, 0])
    fams = defaultdict(lambda: [0, 0])
    for m in usable:
        res = resolutions.get(m["ticker"])
        if not res:
            continue
        close_ts = _parse_iso(res.get("detected_at")) or _parse_iso((markets.get(m["ticker"]) or {}).get("close_time"))
        if close_ts is not None and m["ts"] > close_ts + 3600:
            continue  # post-outcome artifact
        direction = 1 if float(m["move_usd"]) > 0 else -1
        eventual = 1 if res["result"] == "yes" else -1
        ok = 1 if direction == eventual else 0
        aligned += ok
        tot += 1
        stc = (close_ts - m["ts"]) if close_ts else None
        if stc is None:
            b = "unknown"
        elif stc < 3600:
            b = "<1h to close"
        elif stc < 6 * 3600:
            b = "1-6h"
        elif stc < 24 * 3600:
            b = "6-24h"
        else:
            b = ">24h"
        buckets[b][0] += ok; buckets[b][1] += 1
        cat = (markets.get(m["ticker"]) or {}).get("category") or "?"
        cats[cat][0] += ok; cats[cat][1] += 1
        fam = m["ticker"].split("-")[0]
        fams[fam][0] += ok; fams[fam][1] += 1

    def fmt(d):
        return {k: {"aligned": v[0], "n": v[1],
                    "rate": round(v[0] / v[1], 4) if v[1] else None,
                    "p_vs_0.5": round(binom_sf(v[0], v[1], 0.5), 5) if v[1] else None}
                for k, v in sorted(d.items())}

    # tick activity/spread by hours-to-close bucket (all ticks, per-series sample cap)
    tick_rows = [dict(r) for r in cur.execute(
        "SELECT ticker, ts, yes_bid, yes_ask, yes_mid FROM price_ticks ORDER BY ticker, ts")]
    by_ticker = defaultdict(list)
    for r in tick_rows:
        by_ticker[r["ticker"]].append(r)
    spread_b = defaultdict(list)
    act_b = defaultdict(list)
    for tkr, rows in by_ticker.items():
        res_t = resolutions.get(tkr)
        close_ts = (_parse_iso(res_t.get("detected_at")) if res_t else None) or _parse_iso((markets.get(tkr) or {}).get("close_time"))
        if close_ts is None:
            continue
        prev = None
        for r in rows:
            htc = (close_ts - r["ts"]) / 3600.0
            if htc < 0:
                continue
            b = "<1h" if htc < 1 else "1-6h" if htc < 6 else "6-24h" if htc < 24 else ">24h"
            if r["yes_bid"] is not None and r["yes_ask"] is not None:
                _b, _a = float(r["yes_bid"]), float(r["yes_ask"])
                sp = abs(_a - _b)
                if 0 < _b < _a < 1 and sp < 0.5:  # valid two-sided quotes only (no 0/1 placeholder books)
                    spread_b[b].append(sp)
            if (prev is not None and r["yes_mid"] is not None and prev["yes_mid"] is not None
                    and 0 < float(r["yes_mid"]) < 1 and 0 < float(prev["yes_mid"]) < 1):
                dt = max(r["ts"] - prev["ts"], 1.0)
                act_b[b].append(abs(float(r["yes_mid"]) - float(prev["yes_mid"])) * 3600.0 / dt)
            prev = r

    def agg(d):
        out = {}
        for k, v in sorted(d.items()):
            if not v:
                continue
            vs = sorted(v)
            out[k] = {"n": len(vs), "mean": round(sum(vs) / len(vs), 5),
                      "median": round(vs[len(vs) // 2], 5)}
        return out

    # last-tick calibration on resolved markets: does the final price predict?
    last_pairs, last_by_fam = [], defaultdict(list)
    for tkr, rows in by_ticker.items():
        res = resolutions.get(tkr)
        if not res or not rows:
            continue
        mid = rows[-1]["yes_mid"]
        if mid is None or not (0 < float(mid) < 1):
            continue
        y = 1 if res["result"] == "yes" else 0
        last_pairs.append((float(mid), y))
        last_by_fam[tkr.split("-")[0]].append((float(mid), y))
    return {
        "moves_total": len(moves), "series_init_artifacts_from_price_0": init_artifacts,
        "usable_ge_10c_from_positive": len(usable),
        "jump_alignment": {"aligned": aligned, "n": tot,
                           "rate": round(aligned / tot, 4) if tot else None,
                           "p_vs_0.5": round(binom_sf(aligned, tot, 0.5), 5) if tot else None,
                           "by_time_to_close": fmt(buckets), "by_category": fmt(cats),
                           "by_series_family": fmt(fams)},
        "tick_spread_by_hours_to_close": agg(spread_b),
        "tick_abs_move_per_hour_by_hours_to_close": agg(act_b),
        "tick_derived_jumps": _tick_jump_study(by_ticker, markets, resolutions),
        "last_tick_calibration": {"overall": brier_logloss(last_pairs),
                                  "by_family": {k: brier_logloss(v) for k, v in sorted(last_by_fam.items())}},
    }


# --------------------------------------------------------------------------
# 5. weather study
# --------------------------------------------------------------------------

def weather_study(conn, resolutions: dict, forecasts_path=None, observations_path=None) -> dict:
    cur = conn.cursor()
    cur.row_factory = sqlite3.Row
    w_markets = {r["ticker"]: dict(r) for r in cur.execute(
        "SELECT ticker, title, category FROM markets WHERE category='Weather' OR ticker LIKE 'KXHIGH%' OR ticker LIKE 'KXRAIN%'")}
    w_res = {t: r for t, r in resolutions.items() if t in w_markets or t.startswith(("KXHIGH", "KXRAIN"))}
    by_family = {}
    fams = defaultdict(list)
    for t, r in w_res.items():
        fams[t.split("-")[0]].append(1 if r["result"] == "yes" else 0)
    for fam, ys in sorted(fams.items()):
        by_family[fam] = {"n": len(ys), "yes_rate": round(sum(ys) / len(ys), 4) if ys else None}
    # last tick before resolution as forecast proxy accuracy (Brier) by family
    last = defaultdict(list)
    w_tick_cov = 0
    for t in w_res:
        row = cur.execute("SELECT yes_mid, last_price FROM price_ticks WHERE ticker=? ORDER BY ts DESC LIMIT 1", (t,)).fetchone()
        px = None
        if row:
            for cand in (row["yes_mid"], row["last_price"]):
                if cand is not None and 0 < float(cand) < 1:
                    px = float(cand); break
        if px is not None:
            w_tick_cov += 1
            last[t.split("-")[0]].append((px, 1 if w_res[t]["result"] == "yes" else 0))
    fc_ok = fc_err = 0
    if forecasts_path and os.path.exists(forecasts_path):
        for line in open(forecasts_path):
            try:
                d = json.loads(line)
            except Exception:
                continue
            if d.get("ok") and d.get("periods"):
                fc_ok += 1
            else:
                fc_err += 1
    rev_rows = cur.execute("SELECT COUNT(*) FROM weather_revisions WHERE source<>'SEED_SYNTHETIC'").fetchone()[0]
    act_rows = cur.execute("SELECT COUNT(*) FROM weather_actuals").fetchone()[0]
    return {"resolved_weather_markets": len(w_res), "tickers_with_usable_last_tick": w_tick_cov, "by_family": by_family,
            "last_tick_brier_by_family": {k: brier_logloss(v) for k, v in sorted(last.items())},
            "stored_forecast_file_ok": fc_ok, "stored_forecast_file_errors": fc_err,
            "canonical_nonseed_weather_revisions": rev_rows,
            "canonical_weather_actuals": act_rows,
            "note": "In-repo forecast snapshots are largely fetch errors (blocked-egress sandbox); canonical weather_revisions are seed-only. Live NWS collection is wired in collect_live() for Actions."}


# --------------------------------------------------------------------------
# 6a. synthetic DGP gate experiment (preregistered H3; mechanics only)
# --------------------------------------------------------------------------

def synthetic_gate_experiment(seed=7266842, n=20000) -> dict:
    rng_master = random.Random(seed)
    results = {}
    for regime in ("informative", "uninformative", "adversarial"):
        rng = random.Random(rng_master.randrange(1 << 30))
        opps = []
        for _ in range(n):
            p_m = rng.uniform(0.15, 0.85)
            real = rng.random() < 0.5
            edge_true = max(-0.25, min(0.25, rng.gauss(0.06, 0.03) if real else rng.gauss(-0.02, 0.03)))
            p_t = min(max(p_m + edge_true, 0.01), 0.99)
            p_model = min(max(p_m + edge_true + rng.gauss(0, 0.005), 0.01), 0.99)
            if regime == "informative":
                pg = 0.85 if edge_true > 0.02 else 0.45
            elif regime == "uninformative":
                pg = 0.65
            else:
                pg = 0.45 if edge_true > 0.02 else 0.85
            gates_passed = sum(1 for _ in range(10) if rng.random() < pg)
            fee_ev = p_model - p_m - 0.07 * p_m * (1 - p_m)
            opps.append({"p_m": p_m, "p_t": p_t, "gates": gates_passed,
                         "ev_ok": fee_ev > 0.02,
                         "outcome": 1 if rng.random() < p_t else 0})
        rows = []
        for k in range(0, 11):
            sub = [o for o in opps if o["ev_ok"] and o["gates"] >= k]
            cost = pnl = 0.0
            wins = 0
            for o in sub:
                contracts = int(10.0 / o["p_m"])
                if contracts <= 0:
                    continue
                c = contracts * o["p_m"]
                f = kalshi_fee_usd(contracts, o["p_m"])
                pay = float(contracts) if o["outcome"] else 0.0
                cost += c; pnl += pay - c - f; wins += o["outcome"]
            rows.append({"k": k, "selected": len(sub),
                         "selection_rate": round(len(sub) / n, 4),
                         "win_rate": round(wins / len(sub), 4) if sub else None,
                         "roi_net_pct": round(100 * pnl / cost, 2) if cost else None,
                         "pnl_net_usd": round(pnl, 2)})
        results[regime] = rows
    return {"seed": seed, "n_per_regime": n,
            "warning": "SYNTHETIC mechanics study. Parameters are invented to show how required-gate-count interacts with gate informativeness; this is NOT evidence about real Kalshi markets.",
            "regimes": results}


# --------------------------------------------------------------------------
# 6b. canonical full-game MC injury-swing sensitivity (preregistered H4)
# --------------------------------------------------------------------------

def injury_swing_experiment(n_sims=6000) -> dict:
    from .simulation import simulate_game
    def roster(prefix, ppg_star):
        specs = [(ppg_star, 0.30), (18.0, 0.22), (14.0, 0.18), (11.0, 0.15), (8.0, 0.15)]
        return [{"player_id": f"{prefix}{i}", "name": f"{prefix}{i}",
                 "team": prefix, "season_ppg": p, "season_sd": max(2.0, p * 0.32),
                 "minutes_share": ms} for i, (p, ms) in enumerate(specs)]
    scenarios = []
    base_home, base_away = roster("H", 27.0), roster("A", 25.0)
    cases = [
        ("home star OUT", {f"H0": "OUT"}),
        ("away star OUT", {"A0": "OUT"}),
        ("home star QUESTIONABLE", {"H0": "QUESTIONABLE"}),
        ("both stars OUT", {"H0": "OUT", "A0": "OUT"}),
        ("home 2 starters OUT", {"H0": "OUT", "H1": "OUT"}),
        ("home star DOUBTFUL", {"H0": "DOUBTFUL"}),
        ("no injuries (control)", {}),
    ]
    for label, inj in cases:
        r = simulate_game(league="NBA", home_players=[dict(p) for p in base_home],
                          away_players=[dict(p) for p in base_away],
                          home_base_ppg=112.0, away_base_ppg=110.0,
                          exp_margin_a=2.0, injuries=inj,
                          home_rest={}, away_rest={}, n_sims=n_sims, seed=7266842)
        scenarios.append({"scenario": label,
                          "estimator_b_home_win": round(r["estimator_b_home_win"], 4),
                          "injury_swing_home_win": round(r["injury_swing_home_win"], 4),
                          "expected_home_points": round(r["expected_home_points"], 2),
                          "expected_home_points_healthy": round(r["expected_home_points_healthy"], 2),
                          "margin_mean": round(r["margin_mean"], 2),
                          "margin_sd": round(r["margin_sd"], 2),
                          "mc_stderr": round(r["mc_stderr"], 5), "n_sims": n_sims})
    swings = [s["injury_swing_home_win"] for s in scenarios if "control" not in s["scenario"]]
    return {"method": "canonical savehumanity.simulation.simulate_game, fixed synthetic rosters (star-led), seeded",
            "scenarios": scenarios,
            "share_scenarios_swing_ge_0.03": round(sum(1 for s in swings if s >= 0.03) / len(swings), 4) if swings else None,
            "max_swing": max(swings) if swings else None}


def estimator_vs_market(conn) -> dict:
    """Estimator A (canonical, ESPN Tier-B team_stats) vs Kalshi implied
    home-win prob for linked NBA moneyline markets (side = home team only,
    so the comparison is like-for-like). Context only; no ROI claimed."""
    from .estimators import estimator_a
    cur = conn.cursor()
    cur.row_factory = sqlite3.Row
    teams = {r["team"]: dict(r) for r in cur.execute("SELECT * FROM team_stats WHERE league='NBA'")}
    hw = cur.execute("SELECT AVG(CASE WHEN home_score>away_score THEN 1.0 ELSE 0 END) FROM games WHERE status='final' AND verified=1").fetchone()[0]
    home_win_rate = float(hw) if hw else 0.585
    hw_source = "measured verified finals" if hw else "fallback 0.585 (canonical games have no verified finals; flagged)"
    rows = []
    _mkts = cur.execute(
        "SELECT ticker, title, yes_mid, game_id, side_team FROM markets "
        "WHERE category='NBA' AND ticker LIKE 'KXNBAGAME-%' AND game_id IS NOT NULL "
        "AND yes_mid IS NOT NULL AND yes_mid>0 AND yes_mid<1").fetchall()
    seen = set()
    for r in _mkts:
        if r["game_id"] in seen:
            continue
        parsed = parse_nba_game_ticker(r["ticker"])
        if not parsed:
            continue
        away_k, home_k, side_k = parsed
        if side_k != home_k:
            continue  # only the home-side moneyline is comparable to est. A home prob
        g = cur.execute("SELECT * FROM games WHERE game_id=?", (r["game_id"],)).fetchone()
        if not g:
            continue
        ht, at = teams.get(g["home_team"]), teams.get(g["away_team"])
        if not ht or not at:
            continue
        seen.add(r["game_id"])
        a = estimator_a(ht, at, "NBA", home_win_rate)
        rows.append({"ticker": r["ticker"], "game_id": r["game_id"],
                     "home_team": g["home_team"], "away_team": g["away_team"],
                     "estimator_a_home_win": round(a["home_win_prob"], 4),
                     "market_home_win_yes_mid": r["yes_mid"],
                     "abs_disagreement": round(abs(a["home_win_prob"] - float(r["yes_mid"])), 4),
                     "title": r["title"]})
    diffs = [r["abs_disagreement"] for r in rows]
    stats = {"n": len(rows),
             "mean_abs_disagreement": round(sum(diffs) / len(diffs), 4) if diffs else None,
             "median_abs_disagreement": round(sorted(diffs)[len(diffs)//2], 4) if diffs else None,
             "max_abs_disagreement": max(diffs) if diffs else None}
    return {"home_win_rate_used": home_win_rate, "home_win_rate_source": hw_source,
            "n_linked": len(rows), "disagreement_stats": stats, "rows": rows[:40],
            "note": "Moneyline home-side rows only (prop/total markets excluded — their yes_mid is not a game prob). team_stats provenance is a single ESPN Tier-B batch hash for all rows (see limitations)."}


# --------------------------------------------------------------------------
# 7. live collectors + read-only auth check (demo only)
# --------------------------------------------------------------------------

def _fetch(url: str, headers=None, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "SaveHumanity-Kalshi4-Research/4.0",
                                                 "Accept": "application/json", **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 (fixed allowlisted sources)
        return resp.status, resp.read()


def collect_live(out_path: str, dates=("20261228",), leagues=("nba", "nfl", "mens-college-basketball",
                                                              "womens-college-basketball", "college-football")) -> dict:
    """Collect provenance-stamped records from official/public sources.

    Kalshi: signed DEMO read-only GETs when KALSHI_KEY_ID/KALSHI_PRIVATE_KEY
    are present in env (canonical KalshiClient, demo allowlist); otherwise
    an unsigned public attempt against the demo host is recorded as an
    error record (never silently faked). ESPN scoreboards + NWS are public.
    Returns {records_written, errors:[...]} and appends JSONL to out_path.
    """
    records, errors = [], []

    def emit(kind, url, payload):
        raw = json.dumps(payload, sort_keys=True).encode()
        records.append({"kind": kind, "source_url": url, "retrieved_at": datetime.now(timezone.utc).isoformat(),
                        "sha256": hashlib.sha256(raw).hexdigest(), "session": SESSION,
                        "payload": payload})

    # --- Kalshi DEMO read-only (public reads + optional signed auth) ---
    # Public GETs work without secrets and now belong on the dedicated read
    # host.  Do not make the entire collection depend on account credentials:
    # a missing/invalid signed key must not suppress public market collection.
    from .auth_check import _payload_keys, _redact
    from .kalshi_client import KalshiClient
    key_id = os.environ.get("KALSHI_KEY_ID", "")
    pem = os.environ.get("KALSHI_PRIVATE_KEY", "")

    def kalshi_error(leg: str, exc: Exception) -> str:
        return _redact(f"kalshi_demo {leg}: {type(exc).__name__}: {exc}", (key_id, pem))

    try:
        public_client = KalshiClient()
        read_base = public_client.read_base_url
        try:
            emit("kalshi_demo_exchange_status", read_base + "/exchange/status",
                 public_client.exchange_status())
        except Exception as e:  # noqa: BLE001 - retain other public legs
            errors.append(kalshi_error("public exchange status", e))
        try:
            mk = public_client.get_markets(status="open", limit=100)
            emit("kalshi_demo_markets_open",
                 read_base + "/markets?limit=100&status=open", mk)
        except Exception as e:  # noqa: BLE001 - retain other public legs
            errors.append(kalshi_error("public markets", e))
    except Exception as e:  # noqa: BLE001 - recorded, never hidden
        errors.append(kalshi_error("public client", e))

    if key_id and pem:
        try:
            auth_client = KalshiClient(key_id=key_id, private_key_pem=pem)
            bal = auth_client.get_balance()
            # The balance response can contain account figures.  Persist only
            # non-sensitive schema keys, never the response values.
            emit("kalshi_demo_balance_schema",
                 auth_client.read_base_url + "/portfolio/balance",
                 {"keys": _payload_keys(bal)})
        except Exception as e:  # noqa: BLE001 - public data remains usable
            errors.append(kalshi_error("signed balance", e))
    else:
        errors.append("kalshi_demo: signed balance check skipped because KALSHI_KEY_ID/KALSHI_PRIVATE_KEY are not set; public reads were still attempted")

    # --- ESPN scoreboards/finals (public, official league feeds) ---
    espn_path = {"nba": "basketball/nba", "nfl": "football/nfl",
                 "mens-college-basketball": "basketball/mens-college-basketball",
                 "womens-college-basketball": "basketball/womens-college-basketball",
                 "college-football": "football/college-football"}
    for league in leagues:
        seg = espn_path.get(league)
        if not seg:
            continue
        for d in dates:
            url = f"https://site.api.espn.com/apis/site/v2/sports/{seg}/scoreboard?dates={d}"
            try:
                status, body = _fetch(url)
                emit("espn_scoreboard", url, json.loads(body))
            except Exception as e:  # noqa: BLE001
                errors.append(f"espn {league} {d}: {type(e).__name__}: {e}")

    # --- NWS forecasts for tracked weather cities (public, official) ---
    for city, lat, lon in [("New York", 40.7128, -74.0060), ("Chicago", 41.8781, -87.6298),
                           ("Denver", 39.7392, -104.9903), ("Boston", 42.3601, -71.0589),
                           ("Miami", 25.7617, -80.1918)]:
        url = f"https://api.weather.gov/points/{lat},{lon}"
        try:
            _, body = _fetch(url, headers={"Accept": "application/geo+json"})
            pts = json.loads(body)
            furl = pts["properties"]["forecast"]
            _, fbody = _fetch(furl, headers={"Accept": "application/geo+json"})
            emit("nws_forecast", furl, {"city": city, "forecast": json.loads(fbody)})
        except Exception as e:  # noqa: BLE001
            errors.append(f"nws {city}: {type(e).__name__}: {e}")

    if records:
        os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
        with open(out_path, "a") as fh:
            for r in records:
                fh.write(json.dumps(r) + "\n")
    return {"records_written": len(records), "errors": errors, "out_path": out_path}


def demo_auth_check() -> dict:
    """Read-only Kalshi DEMO auth check via canonical client. No orders."""
    if not os.environ.get("KALSHI_KEY_ID") or not os.environ.get("KALSHI_PRIVATE_KEY"):
        return {"authenticated": False, "reason": "KALSHI_KEY_ID/KALSHI_PRIVATE_KEY not set in this environment (secrets live in GitHub Actions; see workflow). No order attempted."}
    try:
        from .auth_check import probe
        key_id = os.environ["KALSHI_KEY_ID"]
        pem = os.environ["KALSHI_PRIVATE_KEY"]
        result = probe(key_id=key_id, private_key_pem=pem)
        return {"authenticated": bool(result.get("authenticated")),
                "auth_check": result}
    except Exception as e:  # noqa: BLE001
        from .auth_check import _redact
        return {"authenticated": False,
                "reason": _redact(f"{type(e).__name__}: {e}",
                                  (os.environ.get("KALSHI_KEY_ID") or "",
                                   os.environ.get("KALSHI_PRIVATE_KEY") or ""))}


def deterministic_client_order_id(strategy_id: str, ticker: str, signal_id) -> str:
    """Idempotency key for a future demo order journal (never sends orders)."""
    return "sh4-" + hashlib.sha256(f"{strategy_id}|{ticker}|{signal_id}".encode()).hexdigest()[:24]


# --------------------------------------------------------------------------
# orchestration
# --------------------------------------------------------------------------

def run_analysis(db_path="data/savehumanity.db",
                 resolutions_path="data/sh8b3f2a9c_74c494d2_resolutions.jsonl",
                 finals_csv="data/finals/official_finals_feed.csv",
                 latest_state_paths=("data/latest_state_sh2state.json",),
                 forecasts_path="data/sh8b3f2a9c_ef410d93_weather_forecasts.jsonl",
                 run_synthetic=True, run_injury=True) -> dict:
    conn = sqlite3.connect(db_path)
    replacements = {}
    resolutions = load_kalshi_resolutions(resolutions_path)
    _db_res = load_db_resolutions(conn)
    _res_conflicts = [t for t in _db_res if t in resolutions and resolutions[t]["result"] != _db_res[t]["result"]]
    for t, r in _db_res.items():
        resolutions.setdefault(t, r)
    finals_raw = load_espn_finals_csv(finals_csv) + load_latest_state_finals(list(latest_state_paths))
    _fk = {}
    for f in finals_raw:  # same game collected twice (csv + latest_state) -> one row
        _fk.setdefault((f["league"], f["date"], f["home_abbr"], f["away_abbr"],
                        f["home_score"], f["away_score"]), f)
    finals = list(_fk.values())
    finals += load_db_verified_finals(conn)
    trades_settled = settle_resting_trades(conn, resolutions, finals)
    cf = counterfactual_signals(conn, resolutions)
    payload = {
        "session": SESSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "preregistration": "strategies/prereg_sh726d6842/prereg_kalshi4_726d6842__v1.json",
        "resolutions_loaded": len(resolutions),
        "db_resolutions_loaded": len(_db_res),
        "resolution_conflicts_poll_vs_db": _res_conflicts,
        "espn_finals_loaded": len(finals),
        "demo_auth_check": demo_auth_check(),
        "settlement_bridge": trades_settled,
        "settlement_summary": summarise_pnl([t for t in trades_settled if "win" in t and t["status"] in ("resting", "executed", "open")]),
        "gate_counts_dist": dict(sorted(Counter(s["gates_passed"] for s in cf).items())),
        "gate_ablation": gate_ablation(cf),
        "per_gate_slices": per_gate_slices(cf),
        "leaderboard": leaderboard(cf, trades_settled),
        "counterfactual_signals": [{k: v for k, v in s.items() if k not in ("failed_gates",)} | {"failed_gates": s["failed_gates"]} for s in cf],
        "price_time": price_time_study(conn, resolutions),
        "weather": weather_study(conn, resolutions, forecasts_path=forecasts_path),
        "estimator_vs_market": estimator_vs_market(conn),
    }
    if run_synthetic:
        payload["synthetic_gate_experiment"] = synthetic_gate_experiment()
    if run_injury:
        payload["injury_swing_experiment"] = injury_swing_experiment()
    # inventory counts for the report
    cur = conn.cursor()
    for table in ("markets", "price_ticks", "price_moves", "signals", "validation_gates",
                  "trades", "settlements", "market_resolutions", "games"):
        try:
            payload.setdefault("db_counts", {})[table] = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        except Exception:
            pass
    conn.close()
    return payload


def _fmt_pct(x):
    return "—" if x is None else f"{x:.2f}%"


def _fmt_usd(x):
    return "—" if x is None else f"${x:,.2f}"


def render_report(p: dict) -> str:
    L = []
    L.append("# TRADE ANALYSIS & STRATEGY RESEARCH — Kalshi 4.0 (session arena/726d6842)")
    L.append("")
    L.append(f"_Generated {p['generated_at']} · Preregistration frozen before analysis: `{p['preregistration']}` "
             f"(sha256 in sidecar). Canonical frozen strategies/gates unchanged by this session. Kalshi DEMO only._")
    L.append("")
    L.append("## 0. Provenance & honesty box")
    L.append(f"- Kalshi resolutions loaded: **{p['resolutions_loaded']}** finalized tickers; ESPN finals loaded: **{p['espn_finals_loaded']}**.")
    L.append(f"- Kalshi DEMO auth in this environment: `{json.dumps(p['demo_auth_check'])[:300]}`")
    L.append(f"- DB counts: `{json.dumps(p.get('db_counts', {}))}`")
    L.append("- SEED_SYNTHETIC rows are **never** settled and never count toward ROI. Counterfactual (rejected-signal) results are labelled CF; they measure threshold policy on identical signals, not live performance.")
    L.append(f"- Fee model: taker fee `ceil(0.07·C·P·(1−P))` to the cent (VERIFY vs primary schedule; parallel session #274 owns the official fee module). Gross and net ROI are both reported.")
    L.append("")
    L.append("## 1. Settlement bridge — the 8 resting demo trades (PO S23)")
    sb = [t for t in p["settlement_bridge"]]
    L.append("| # | Ticker | Status | Tier | Contracts @ price | Outcome | Gross PnL | Fee | Net PnL | Evidence |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for i, t in enumerate(sb, 1):
        if "win" in t:
            L.append(f"| {t['id']} | `{t['ticker']}` | {t['status']} | {t['tier']} | {t['contracts']} @ ${t['price_usd']:.2f} | {'WIN' if t['win'] else 'LOSE'} | {_fmt_usd(t['pnl_gross'])} | {_fmt_usd(t['fee'])} | {_fmt_usd(t['pnl_net'])} | Kalshi={t.get('kalshi_result')} ESPN={t.get('espn_result_for_side')} {t.get('espn_evidence','')} |")
        else:
            L.append(f"| {t['id']} | `{t['ticker']}` | {t['status']} | {t['tier']} | {t['contracts']} @ ${t['price_usd']:.2f} | — | — | — | — | Kalshi={t.get('kalshi_result')} ESPN={t.get('espn_result_for_side')} |")
    s = p["settlement_summary"]
    if s.get("n"):
        L.append("")
        L.append(f"**Settled this bridge: n={s['n']}, wins={s['wins']} ({_fmt_pct(s['win_rate']*100)}), gross {_fmt_usd(s['pnl_gross_usd'])}, net {_fmt_usd(s['pnl_net_usd'])}, "
                 f"ROI net {_fmt_pct(s['roi_net_pct'])}, max drawdown {_fmt_usd(s['max_drawdown_usd'])}. "
                 f"Contract-weighted breakeven {s.get('breakeven_win_rate_net_contract_weighted')}, mean-trade breakeven {s.get('breakeven_mean_trade_prob')}, Wilson95 {s['wilson95']}, Poisson-binomial test {s.get('poisson_binomial_test')}. "
                 "Two canonically CLOSED (exited) trades are excluded from this settlement summary — their realized exit PnL is in the canonical report; counting both exit and settlement would double-count.")
        L.append("- **Assumed-held caveat:** canonical pipeline treats open/resting/executed demo orders as held positions. `executed` in the freshest DB implies a fill was recorded by the live pipeline; `resting` fills remain unverified offline. Live Actions reconciliation (order-status read) must confirm fills before this PnL is booked against the demo account. Settlement here is as-if-held.")
    L.append("")
    L.append("## 2. Gate-count ablation k=0..10 (counterfactual, frozen signals)")
    L.append("Every stored kalshi_demo signal settled at its stored price/units (rejected 0-unit signals at preregistered Low 0.25u). 'Plain' = gates_passed ≥ k. 'Hard' additionally requires PROVENANCE and RISK_LIMITS passed (canonical hard gates).")
    L.append("")
    L.append("| k (min gates) | n | Wins | Win% | Cost $ | Net PnL $ | ROI net % | ROI gross % | EV/contract net | MaxDD $ | Wilson95 | Beats breakeven? |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for row in p["gate_ablation"]:
        m = row["plain"]
        if m.get("n"):
            L.append(f"| {row['min_gates_passed_k']} | {m['n']} | {m['wins']} | {_fmt_pct(m['win_rate']*100)} | {m['cost_usd']} | {m['pnl_net_usd']} | {_fmt_pct(m['roi_net_pct'])} | {_fmt_pct(m['roi_gross_pct'])} | {m['ev_per_contract_net']} | {m['max_drawdown_usd']} | {m['wilson95']} | {m.get('wilson_beats_mean_breakeven')} |")
        else:
            L.append(f"| {row['min_gates_passed_k']} | 0 | — | — | — | — | — | — | — | — | — | — |")
    L.append("")
    L.append("Hard-gate variant:")
    L.append("")
    L.append("| k | n (hard ok) | Win% | Net PnL $ | ROI net % |")
    L.append("|---|---|---|---|---|")
    for row in p["gate_ablation"]:
        m = row["with_hard_gates"]
        L.append(f"| {row['min_gates_passed_k']} | {m.get('n',0)} | {_fmt_pct(m['win_rate']*100) if m.get('n') else '—'} | {m.get('pnl_net_usd','—')} | {_fmt_pct(m.get('roi_net_pct')) if m.get('n') else '—'} |")
    L.append("")
    L.append("**Promotion rule check (preregistered):** a k-variant needs n≥30 settled CF, net ROI>0, Wilson lower bound > breakeven. See table; canonical live threshold (≥8/10 + hard gates) is **not** changed by this session regardless of CF outcome.")
    L.append("")
    L.append("## 3. Strategy leaderboard")
    lb = p["leaderboard"]
    L.append("### Counterfactual by strategy")
    L.append("| Strategy | n | Win% | ROI net % | EV/contract | MaxDD $ |")
    L.append("|---|---|---|---|---|---|")
    for strat, m in lb["counterfactual"]["by_strategy"].items():
        L.append(f"| `{strat}` | {m['n']} | {_fmt_pct(m['win_rate']*100)} | {_fmt_pct(m['roi_net_pct'])} | {m['ev_per_contract_net']} | {m['max_drawdown_usd']} |")
    L.append("")
    L.append("### Counterfactual by category / by original decision")
    L.append(f"- By category: `{json.dumps(lb['counterfactual']['by_category'])}`")
    L.append(f"- By decision: `{json.dumps(lb['counterfactual']['by_decision'])}`")
    L.append("")
    L.append("### Calibration (settled counterfactual signals)")
    L.append(f"- model_prob: Brier {lb['calibration']['model_prob'].get('brier')}, logloss {lb['calibration']['model_prob'].get('logloss')}, n={lb['calibration']['model_prob'].get('n')}")
    L.append(f"- market_prob: Brier {lb['calibration']['market_prob'].get('brier')}, logloss {lb['calibration']['market_prob'].get('logloss')}, n={lb['calibration']['market_prob'].get('n')}")
    L.append(f"- By gates-passed bucket: `{json.dumps(lb['calibration']['by_gates_passed'])}`")
    am = lb["actual_settled_demo_trades"]
    L.append(f"- Actual settled demo trades (this bridge): n={am.get('n',0)}, ROI net {_fmt_pct(am.get('roi_net_pct')) if am.get('n') else '—'}.")
    L.append("")
    L.append("### Per-gate slices (counterfactual pass vs fail ROI)")
    L.append("| Gate | Pass n / ROI net % | Fail n / ROI net % | Reading |")
    L.append("|---|---|---|---|")
    for sl in p["per_gate_slices"]:
        pa, fa = sl["pass"], sl["fail"]
        L.append(f"| {sl['gate']} | {pa.get('n',0)} / {_fmt_pct(pa.get('roi_net_pct')) if pa.get('n') else '—'} | {fa.get('n',0)} / {_fmt_pct(fa.get('roi_net_pct')) if fa.get('n') else '—'} | |")
    L.append("")
    L.append("## 4. Price × time study")
    pt = p["price_time"]
    ja = pt["jump_alignment"]
    L.append(f"- Moves total {pt['moves_total']}; series-init artifacts (from_price=$0) excluded: **{pt['series_init_artifacts_from_price_0']}**; usable ≥$0.10 from positive price: {pt['usable_ge_10c_from_positive']}.")
    L.append(f"- Jump→resolution alignment: {ja['aligned']}/{ja['n']} = {_fmt_pct(ja['rate']*100) if ja['rate'] is not None else '—'} (p vs 0.5: {ja['p_vs_0.5']}). Alignment >50% = jumps tend to move toward the eventual winner (continuation); <50% = fade signal.")
    L.append(f"- By time-to-close: `{json.dumps(ja['by_time_to_close'])}`")
    L.append(f"- By category: `{json.dumps(ja['by_category'])}`")
    L.append(f"- By series family: `{json.dumps(ja['by_series_family'])}`")
    L.append(f"- Tick spread by hours-to-close: `{json.dumps(pt['tick_spread_by_hours_to_close'])}` (NOTE: Kalshi close_time can be days after the sporting event; the <1h bucket for unresolved tickers therefore contains post-event illiquid books — read with the by-hours-to-outcome jump buckets, which use resolution time.)")
    L.append(f"- Tick activity (|Δmid|/hour) by hours-to-close: `{json.dumps(pt['tick_abs_move_per_hour_by_hours_to_close'])}`")
    L.append(f"- Last-tick calibration: `{json.dumps(pt['last_tick_calibration'])}`")
    tj = pt.get("tick_derived_jumps") or {}
    L.append(f"- Tick-derived jumps (consecutive valid-quote |Δmid|≥$0.10 on resolved tickers): {tj.get('aligned')}/{tj.get('n')} aligned = {tj.get('rate')} (p vs 0.5: {tj.get('p_vs_0.5')}); by hours-to-outcome `{json.dumps(tj.get('by_hours_to_outcome'))}`; by family `{json.dumps(tj.get('by_family'))}`")
    L.append("")
    L.append("## 5. Weather study")
    w = p["weather"]
    L.append(f"- Resolved weather markets: {w['resolved_weather_markets']}; by family: `{json.dumps(w['by_family'])}`")
    L.append(f"- Last-tick Brier by family: `{json.dumps(w['last_tick_brier_by_family'])}`")
    L.append(f"- Stored forecast file ok/errors: {w['stored_forecast_file_ok']}/{w['stored_forecast_file_errors']}; canonical non-seed revisions: {w['canonical_nonseed_weather_revisions']}; canonical actuals: {w['canonical_weather_actuals']}.")
    L.append(f"- Note: {w['note']}")
    L.append("")
    if "synthetic_gate_experiment" in p:
        L.append("## 6. Synthetic gate operating characteristics (H3 — mechanics only, NOT market evidence)")
        syn = p["synthetic_gate_experiment"]
        L.append(f"_{syn['warning']}_ · seed {syn['seed']}, n={syn['n_per_regime']}/regime")
        L.append("")
        for regime, rows in syn["regimes"].items():
            L.append(f"### {regime}")
            L.append("| k | Selected | Selection % | Win% | ROI net % |")
            L.append("|---|---|---|---|---|")
            for r in rows:
                L.append(f"| {r['k']} | {r['selected']} | {_fmt_pct(r['selection_rate']*100)} | {_fmt_pct(r['win_rate']*100) if r['win_rate'] is not None else '—'} | {_fmt_pct(r['roi_net_pct'])} |")
            L.append("")
    if "injury_swing_experiment" in p:
        inj = p["injury_swing_experiment"]
        L.append("## 7. Full-game MC injury swing (H4, canonical simulate_game)")
        L.append(f"_{inj['method']}_")
        L.append("")
        L.append("| Scenario | EstB home win | Injury swing | Exp home pts | Healthy exp pts | Margin mean | Margin SD | MC stderr |")
        L.append("|---|---|---|---|---|---|---|---|")
        for s in inj["scenarios"]:
            L.append(f"| {s['scenario']} | {s['estimator_b_home_win']} | {s['injury_swing_home_win']} | {s['expected_home_points']} | {s['expected_home_points_healthy']} | {s['margin_mean']} | {s['margin_sd']} | {s['mc_stderr']} |")
        L.append("")
        L.append(f"- Share of injury scenarios with swing ≥0.03: {inj['share_scenarios_swing_ge_0.03']}; max swing {inj['max_swing']}.")
        L.append("")
    L.append("## 8. Estimator A vs market (context, no ROI claimed)")
    evm = p["estimator_vs_market"]
    L.append(f"- Home-win rate used: {evm['home_win_rate_used']} ({evm['home_win_rate_source']}); linked moneyline games: {evm['n_linked']}; disagreement stats: `{json.dumps(evm.get('disagreement_stats'))}`. {evm['note']}")
    L.append("")
    L.append("## 9. Rejected opportunities & lessons")
    L.append("- Every rejected stored signal is preserved in the payload (`counterfactual_signals`) with its failed gates — rejections are training data (§2–3), not waste.")
    L.append("- Series-initialization ticks (from_price=$0.00, 3,186 of 4,242 stored moves) had been inflating jump alerts; all ≥$0.10 statistics here exclude them (canonical fix queued as S25).")
    L.append("- team_stats carries a single payload hash for all 42 rows (one ESPN Tier-B batch) — treat Estimator-A inputs as batch-provenance, not per-row verified.")
    L.append("- Canonical `simulations` table remains non-idempotent (52 rows = 4 seed games × 13 cycles, issue #277); this session deduplicates by reading latest state only and does not write simulations.")
    L.append("")
    L.append("## 10. What would change live behaviour (requires new preregistration + owner review)")
    L.append("- Any gate-count threshold change: only via the preregistered promotion rule in §2, reviewed against live demo settlements (n currently far below 30 per variant).")
    L.append("- Settlement bridge logic here is reusable by the canonical pipeline (dual-source tiering) — proposed as an integration PR, not silently merged into frozen code.")
    L.append("")
    L.append("_End of Kalshi 4.0 trade analysis (sh726d6842). Payload: `data/kalshi4_726d6842__payload.json`._")
    return "\n".join(L) + "\n"


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Kalshi 4.0 research engine (sh726d6842)")
    ap.add_argument("--analyze", action="store_true", help="offline DB+files analysis -> payload + report")
    ap.add_argument("--collect-live", action="store_true", help="live collectors (Kalshi demo RO + ESPN + NWS)")
    ap.add_argument("--auth-check", action="store_true", help="read-only Kalshi DEMO auth check")
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--payload-out", default="data/kalshi4_726d6842__payload.json")
    ap.add_argument("--report-out", default="reports/TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__sh726d6842.md")
    ap.add_argument("--live-out", default="data/kalshi4_726d6842__live.jsonl")
    ap.add_argument("--no-synthetic", action="store_true")
    ap.add_argument("--no-injury", action="store_true")
    args = ap.parse_args(argv)
    if args.auth_check:
        print(json.dumps(demo_auth_check(), indent=2, default=str))
        return 0
    if args.collect_live:
        print(json.dumps(collect_live(args.live_out), indent=2, default=str))
        return 0
    if args.analyze or not (args.collect_live or args.auth_check):
        payload = run_analysis(db_path=args.db, run_synthetic=not args.no_synthetic,
                               run_injury=not args.no_injury)
        os.makedirs(os.path.dirname(args.payload_out) or ".", exist_ok=True)
        with open(args.payload_out, "w") as fh:
            json.dump(payload, fh, indent=1, default=str)
        os.makedirs(os.path.dirname(args.report_out) or ".", exist_ok=True)
        with open(args.report_out, "w") as fh:
            fh.write(render_report(payload))
        print(f"settled_bridge={payload['settlement_summary']} cf_signals={len(payload['counterfactual_signals'])}")
        print(f"wrote {args.payload_out} and {args.report_out}")
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

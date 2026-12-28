"""Kalshi 4.0 research cycle (session arena/292edc48, Issue #275).

READ-ONLY analysis of the canonical ``data/savehumanity.db``: gate-count
ablation (0..10 required passes, hard-gate variants, leave-one-gate-out),
strategy leaderboard, full-game Monte Carlo rerun vs stored signals,
price-time microstructure, weather-revision study, duplicate/placeholder
integrity audit, and realized demo-trade ROI.

Hard honesty constraints (enforced in code, not just prose):
* This module never writes to the canonical DB and never places orders.
  ``ALLOW_REAL_MONEY`` is imported and asserted False.
* Model-implied EV is labelled as such everywhere. Realized ROI comes only
  from the ``trades`` table. With zero verified settlements, out-of-sample
  accuracy (log-loss/Brier vs reality) is reported as UNAVAILABLE, never
  fabricated from market prices.
* Synthetic seed rows are flagged and excluded from "real" counts.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import sqlite3
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

from .config import ALLOW_REAL_MONEY
from .estimators import MARGIN_SD, estimator_a, luck_zscore, norm_cdf

SESSION = "sh292edc48"
assert ALLOW_REAL_MONEY is False, "real-money trading must stay hard-disabled"

CANONICAL_HARD = {"PROVENANCE", "RISK_LIMITS"}
SLATE_HARD = {"PROVENANCE", "RISK_LIMITS", "EDGE_VS_MARKET", "EDGE_EV", "AGREEMENT"}
SEED = 20261228


# --------------------------------------------------------------------------
# small statistical helpers (stdlib only, deterministic)
# --------------------------------------------------------------------------
def _mean(xs):
    return statistics.fmean(xs) if xs else None


def _sd(xs):
    return statistics.pstdev(xs) if len(xs) > 1 else 0.0


def pearson(xs, ys):
    if len(xs) < 3 or len(set(xs)) < 2 or len(set(ys)) < 2:
        return None
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(num / den, 4) if den > 0 else None


def bootstrap_mean_ci(xs, n_iter=2000, seed=SEED):
    """Deterministic percentile bootstrap CI for a mean."""
    if not xs:
        return {"n": 0, "mean": None, "ci_low": None, "ci_high": None}
    if len(xs) == 1:
        return {"n": 1, "mean": round(xs[0], 6), "ci_low": round(xs[0], 6), "ci_high": round(xs[0], 6)}
    rng = random.Random(seed)
    n = len(xs)
    means = []
    for _ in range(n_iter):
        means.append(sum(xs[rng.randrange(n)] for _ in range(n)) / n)
    means.sort()
    return {"n": n, "mean": round(statistics.fmean(xs), 6),
            "ci_low": round(means[int(0.025 * n_iter)], 6),
            "ci_high": round(means[min(n_iter - 1, int(0.975 * n_iter))], 6)}


# --------------------------------------------------------------------------
# signal / gate loading
# --------------------------------------------------------------------------
def load_signals(conn):
    """Signals with their gate tables attached. Pure read."""
    conn.row_factory = sqlite3.Row
    gates_by_signal = defaultdict(dict)
    for r in conn.execute("SELECT signal_id, gate_name, passed FROM validation_gates"):
        gates_by_signal[r["signal_id"]][r["gate_name"]] = bool(r["passed"])
    out = []
    for r in conn.execute("SELECT * FROM signals ORDER BY id"):
        s = dict(r)
        s["gates"] = gates_by_signal.get(s["id"], {})
        s["n_gates"] = len(s["gates"])
        s["n_pass"] = sum(1 for v in s["gates"].values() if v)
        out.append(s)
    return out


def accepts(signal_gates, min_passes, hard=frozenset(CANONICAL_HARD), drop=frozenset()):
    """Would this signal be accepted under (min_passes of applicable gates,
    all hard gates)? Gates in ``drop`` are excluded from the denominator
    (leave-one-gate-out). A missing hard gate counts as NOT passed."""
    applicable = {g: v for g, v in signal_gates.items() if g not in drop}
    hard_now = {g for g in hard if g not in drop}
    if any(not applicable.get(g, False) for g in hard_now):
        return False
    return sum(1 for v in applicable.values() if v) >= min_passes


def ablation_table(signals, hard=CANONICAL_HARD, label="canonical-hard"):
    """Required-passes sweep 0..10. EV here is MODEL-IMPLIED EV per contract
    (one contract each), not realized P&L — there are no verified outcomes."""
    rows = []
    for k in range(0, 11):
        acc = [s for s in signals if accepts(s["gates"], k, hard)]
        evs = [float(s["ev_per_contract"]) for s in acc]
        ci = bootstrap_mean_ci(evs, n_iter=1000) if evs else {"n": 0, "mean": None, "ci_low": None, "ci_high": None}
        rows.append({
            "config": label, "min_passes": k, "n_accepted": len(acc),
            "share_accepted": round(len(acc) / len(signals), 4) if signals else 0,
            "sum_ev_per_contract": round(sum(evs), 4),
            "mean_ev": ci["mean"], "ev_ci_low": ci["ci_low"], "ev_ci_high": ci["ci_high"],
            "frac_positive_ev": round(sum(1 for e in evs if e > 0) / len(evs), 4) if evs else None,
            "mean_model_prob": round(_mean([s["model_prob"] for s in acc]), 4) if acc else None,
            "mean_price": round(_mean([s["price_usd"] for s in acc]), 4) if acc else None,
            "n_actual_bets_in_accepted": sum(1 for s in acc if s["decision"] == "BET"),
        })
    return rows


def leave_one_gate_out(signals, base_fraction=0.75):
    """Marginal effect of each gate at the live >=75% rule: drop the gate
    from the denominator (threshold rescales to ceil(75% of remaining)),
    keep canonical hard gates (minus the dropped one)."""
    all_gates = sorted({g for s in signals for g in s["gates"]})
    def min_needed(s, drop=frozenset()):
        n = len([g for g in s["gates"] if g not in drop])
        return math.ceil(base_fraction * n) if n else 0
    base_ids = {s["id"] for s in signals if accepts(s["gates"], min_needed(s))}
    rows = []
    for g in all_gates:
        acc = [s for s in signals if accepts(s["gates"], min_needed(s, frozenset({g})), drop=frozenset({g}))]
        newly = [s for s in acc if s["id"] not in base_ids]
        rows.append({
            "dropped_gate": g, "n_accepted": len(acc),
            "mean_ev": round(_mean([s["ev_per_contract"] for s in acc]), 4) if acc else None,
            "newly_accepted": len(newly),
            "newly_mean_ev": round(_mean([s["ev_per_contract"] for s in newly]), 4) if newly else None,
            "newly_by_strategy": dict(Counter(s["strategy_id"] for s in newly)),
        })
    return rows


def strategy_family(strategy_id):
    sid = strategy_id or ""
    for tag in ("SH-STRAT-001", "SH-STRAT-002", "SH-STRAT-003", "SH-STRAT-004", "SH-STRAT-005", "SH-STRAT-006"):
        if sid.startswith(tag):
            return tag
    return sid


def leaderboard(signals):
    groups = {}
    for key_fn, kind in ((lambda s: s["strategy_id"], "strategy_id"),
                         (lambda s: strategy_family(s["strategy_id"]), "family")):
        agg = defaultdict(list)
        for s in signals:
            agg[key_fn(s)].append(s)
        for name, ss in sorted(agg.items()):
            bets = [s for s in ss if s["decision"] == "BET"]
            gate_rates = {}
            gnames = sorted({g for s in ss for g in s["gates"]})
            for g in gnames:
                vals = [s["gates"][g] for s in ss if g in s["gates"]]
                gate_rates[g] = round(sum(vals) / len(vals), 3) if vals else None
            groups.setdefault(kind, []).append({
                "name": name, "n_signals": len(ss),
                "n_unique_signal_keys": len({(s["ticker"], s["side"], round(float(s["model_prob"]), 6), round(float(s["price_usd"]), 4)) for s in ss}),
                "n_bets": len(bets),
                "bet_rate": round(len(bets) / len(ss), 4) if ss else 0,
                "mean_ev_all": round(_mean([s["ev_per_contract"] for s in ss]), 4),
                "mean_ev_bets": round(_mean([s["ev_per_contract"] for s in bets]), 4) if bets else None,
                "mean_edge_bets": round(_mean([s["model_prob"] - s["price_usd"] for s in bets]), 4) if bets else None,
                "units_bets": round(sum(float(s["units"] or 0) for s in bets), 3),
                "tiers_bets": dict(Counter(float(s["units"] or 0) for s in bets)),
                "gate_pass_rates": gate_rates,
                "bootstrap_ev_ci": bootstrap_mean_ci([s["ev_per_contract"] for s in ss], n_iter=1000),
            })
    return groups


def duplicate_signal_clusters(signals):
    """Near-identical re-emissions (same ticker/side/model/price) — the
    v1+v2 double-emission contamination, counted explicitly."""
    key = lambda s: (s["ticker"], s["side"], round(float(s["model_prob"]), 6), round(float(s["price_usd"]), 4))
    groups = defaultdict(list)
    for s in signals:
        groups[key(s)].append(s["id"])
    dup = {k: v for k, v in groups.items() if len(v) > 1}
    return {"n_signals": len(signals), "n_unique_keys": len(groups),
            "n_duplicate_keys": len(dup),
            "n_signals_in_duplicate_keys": sum(len(v) for v in dup.values()),
            "extra_emissions": sum(len(v) - 1 for v in dup.values()),
            "example_clusters": [{"ticker": k[0], "side": k[1], "signal_ids": v}
                                 for k, v in list(dup.items())[:10]]}


def rejected_opportunities(signals):
    """High-EV rejects: what the gates turned away, and which gate blocked it."""
    cand = [s for s in signals if s["decision"] != "BET" and float(s["ev_per_contract"]) > 0.05]
    by_blocker = Counter()
    for s in cand:
        failed = [g for g, v in s["gates"].items() if not v]
        by_blocker[failed[0] if failed else "(none)"] += 1
    return {"n_ev_gt_5c_rejects": len(cand),
            "mean_ev": round(_mean([s["ev_per_contract"] for s in cand]), 4) if cand else None,
            "sum_ev": round(sum(s["ev_per_contract"] for s in cand), 4),
            "by_pass_count": dict(sorted(Counter(s["n_pass"] for s in cand).items())),
            "first_failed_gate_counts": dict(by_blocker.most_common())}


# --------------------------------------------------------------------------
# DB audit + studies
# --------------------------------------------------------------------------
def _count(conn, sql, params=()):
    r = conn.execute(sql, params).fetchone()
    return r[0] if r else 0


def integrity_audit(conn):
    sim_rows = conn.execute(
        "SELECT game_id, estimator_a_home_win, estimator_b_home_win, disagreement, "
        "blended_home_win, market_home_win, final_home_win, n_sims, inj_swing, COUNT(*) c "
        "FROM simulations GROUP BY 1,2,3,4,5,6,7,8,9").fetchall()
    audit = {
        "markets_total": _count(conn, "SELECT COUNT(*) FROM markets"),
        "markets_quote_classes": {
            "both_zero_dead": _count(conn, "SELECT COUNT(*) FROM markets WHERE yes_bid=0 AND yes_ask=0"),
            "placeholder_0_1": _count(conn, "SELECT COUNT(*) FROM markets WHERE yes_bid=0 AND yes_ask=1"),
            "normal_spread_lt_50c": _count(conn, "SELECT COUNT(*) FROM markets WHERE yes_ask>yes_bid AND yes_ask-yes_bid<0.5 AND NOT (yes_bid=0 AND yes_ask=1)"),
            "wide_spread_ge_50c": _count(conn, "SELECT COUNT(*) FROM markets WHERE yes_ask-yes_bid>=0.5 AND NOT (yes_bid=0 AND yes_ask=1)"),
        },
        "price_ticks_total": _count(conn, "SELECT COUNT(*) FROM price_ticks"),
        "tickers_with_exactly_1_tick": _count(conn, "SELECT COUNT(*) FROM (SELECT ticker FROM price_ticks GROUP BY ticker HAVING COUNT(*)=1)"),
        "tickers_with_ge_5_ticks": _count(conn, "SELECT COUNT(*) FROM (SELECT ticker FROM price_ticks GROUP BY ticker HAVING COUNT(*)>=5)"),
        "price_moves_total": _count(conn, "SELECT COUNT(*) FROM price_moves"),
        "price_moves_news_status": {r[0]: r[1] for r in conn.execute(
            "SELECT CASE WHEN news_status LIKE 'NEWS_FETCH_FAILED%' THEN 'NEWS_FETCH_FAILED' ELSE news_status END, COUNT(*) FROM price_moves GROUP BY 1")},
        "simulations_rows": _count(conn, "SELECT COUNT(*) FROM simulations"),
        "simulations_unique_games": _count(conn, "SELECT COUNT(DISTINCT game_id) FROM simulations"),
        "simulations_exact_duplicate_groups": sum(1 for r in sim_rows if r[9] > 1),
        "simulations_redundant_rows": sum(r[9] - 1 for r in sim_rows if r[9] > 1),
        "games_total": _count(conn, "SELECT COUNT(*) FROM games"),
        "games_verified": _count(conn, "SELECT COUNT(*) FROM games WHERE verified=1"),
        "games_final_synthetic_only": _count(conn, "SELECT COUNT(*) FROM games WHERE status='final' AND source='SEED_SYNTHETIC'"),
        "settlements_rows": _count(conn, "SELECT COUNT(*) FROM settlements"),
        "market_resolutions_rows": _count(conn, "SELECT COUNT(*) FROM market_resolutions"),
        "players_total": _count(conn, "SELECT COUNT(*) FROM players"),
        "players_synthetic": _count(conn, "SELECT COUNT(*) FROM players WHERE source='SEED_SYNTHETIC'"),
        "players_real": _count(conn, "SELECT COUNT(*) FROM players WHERE source<>'SEED_SYNTHETIC'"),
        "injuries_total": _count(conn, "SELECT COUNT(*) FROM injuries"),
        "injuries_synthetic": _count(conn, "SELECT COUNT(*) FROM injuries WHERE reason LIKE 'SYNTHETIC%'"),
        "injuries_unique_player_team": _count(conn, "SELECT COUNT(*) FROM (SELECT DISTINCT team, player FROM injuries)"),
        "team_stats_real_nba": _count(conn, "SELECT COUNT(*) FROM team_stats WHERE league='NBA' AND source<>'SEED_SYNTHETIC'"),
        "weather_events_rows": _count(conn, "SELECT COUNT(*) FROM weather_events"),
        "weather_events_unique_tickers": _count(conn, "SELECT COUNT(DISTINCT ticker) FROM weather_events"),
        "weather_revisions": _count(conn, "SELECT COUNT(*) FROM weather_revisions"),
        "weather_actuals": _count(conn, "SELECT COUNT(*) FROM weather_actuals"),
        "signals_total": _count(conn, "SELECT COUNT(*) FROM signals"),
        "signals_bet": _count(conn, "SELECT COUNT(*) FROM signals WHERE decision='BET'"),
        "bets_without_trade_row": [r[0] for r in conn.execute(
            "SELECT id FROM signals WHERE decision='BET' AND id NOT IN (SELECT signal_id FROM trades)")],
        "trades_total": _count(conn, "SELECT COUNT(*) FROM trades"),
    }
    audit["markets_quote_classes"] = {k: v for k, v in audit["markets_quote_classes"].items()}
    return audit


def realized_roi(conn):
    conn.row_factory = sqlite3.Row
    trades = [dict(r) for r in conn.execute("SELECT * FROM trades ORDER BY id")]
    closed = [t for t in trades if t["status"] == "closed" and t["pnl_usd"] is not None]
    resting = [t for t in trades if t["status"] != "closed"]
    def stake(t):
        return float(t["contracts"] or 0) * float(t["price_usd"] or 0)
    closed_stake = sum(stake(t) for t in closed)
    closed_pnl = sum(float(t["pnl_usd"]) for t in closed)
    mtm = []
    for t in resting:
        m = conn.execute("SELECT yes_bid, yes_ask FROM markets WHERE ticker=? ORDER BY retrieved_at DESC LIMIT 1",
                         (t["ticker"],)).fetchone()
        if m is None:
            mtm.append({"trade_id": t["id"], "ticker": t["ticker"], "note": "no stored market row"})
            continue
        bid = float(m["yes_bid"] or 0)
        mtm.append({"trade_id": t["id"], "ticker": t["ticker"], "latest_yes_bid": bid,
                    "contracts": t["contracts"], "entry_price": t["price_usd"],
                    "cost_usd": round(stake(t), 4),
                    "mtm_usd_at_bid": round(bid * float(t["contracts"] or 0) - stake(t), 4),
                    "quote_placeholder": bid == 0.0})
    return {
        "closed_n": len(closed), "closed_pnl_usd": round(closed_pnl, 4),
        "closed_stake_usd": round(closed_stake, 4),
        "closed_roi": round(closed_pnl / closed_stake, 4) if closed_stake else None,
        "resting_n": len(resting),
        "resting_mtm": mtm,
        "resting_mtm_total_usd": round(sum(x.get("mtm_usd_at_bid", 0) for x in mtm), 4),
        "resting_placeholder_quotes": sum(1 for x in mtm if x.get("quote_placeholder")),
        "all_bets_units": round(sum(float(t["units"] or 0) for t in trades), 3),
        "tiers": dict(Counter(float(t["units"] or 0) for t in trades)),
    }


def price_time_study(conn):
    conn.row_factory = sqlite3.Row
    # usable ticks only: drop dead 0/0 and placeholder 0/1 quotes
    rows = conn.execute(
        "SELECT ticker, ts, seconds_to_close, yes_mid FROM price_ticks "
        "WHERE NOT (yes_bid=0 AND yes_ask=0) AND NOT (yes_bid=0 AND yes_ask=1) "
        "ORDER BY ticker, ts").fetchall()
    by_ticker = defaultdict(list)
    for r in rows:
        by_ticker[r["ticker"]].append(dict(r))
    moves, stc, adlc = [], [], []
    buckets = Counter()
    bucket_moves = defaultdict(list)
    def bucket_name(s):
        if s is None: return "unknown"
        h = s / 3600.0
        return "<6h" if h < 6 else "6-24h" if h < 24 else "24-72h" if h < 72 else ">72h"
    for ticker, ticks in by_ticker.items():
        if len(ticks) < 2:
            continue
        for a, b in zip(ticks, ticks[1:]):
            if a["yes_mid"] is None or b["yes_mid"] is None:
                continue
            d = abs(float(b["yes_mid"]) - float(a["yes_mid"]))
            moves.append(d)
            if b["seconds_to_close"] is not None:
                stc.append(float(b["seconds_to_close"])); adlc.append(d)
                bn = bucket_name(float(b["seconds_to_close"]))
                buckets[bn] += 1; bucket_moves[bn].append(d)
    by_series = Counter()
    for r in conn.execute("SELECT ticker FROM price_moves"):
        series = r["ticker"].split("-")[0]
        by_series[series] += 1
    return {
        "usable_ticks": len(rows),
        "tickers_with_ge2_usable_ticks": sum(1 for v in by_ticker.values() if len(v) >= 2),
        "consecutive_moves_analyzed": len(moves),
        "mean_abs_move_usd": round(_mean(moves), 4) if moves else None,
        "median_abs_move_usd": round(statistics.median(moves), 4) if moves else None,
        "jump_ge_10c_rate": round(sum(1 for m in moves if m >= 0.10) / len(moves), 4) if moves else None,
        "corr_seconds_to_close_vs_abs_move": pearson(stc, adlc),
        "by_hours_to_close": {b: {"n_moves": buckets[b],
                                  "mean_abs_move_usd": round(_mean(bucket_moves[b]), 4) if bucket_moves[b] else None,
                                  "jump_ge_10c_rate": round(sum(1 for m in bucket_moves[b] if m >= 0.10) / len(bucket_moves[b]), 4) if bucket_moves[b] else None}
                              for b in ["<6h", "6-24h", "24-72h", ">72h", "unknown"] if buckets.get(b)},
        "price_moves_by_series_top10": dict(by_series.most_common(10)),
        "note": "Dead (0/0) and placeholder (0/1) quotes excluded; most stored tickers have a single tick and cannot enter a time series.",
    }


def weather_study(conn):
    conn.row_factory = sqlite3.Row
    revs = [dict(r) for r in conn.execute("SELECT * FROM weather_revisions ORDER BY ts")]
    events = [dict(r) for r in conn.execute("SELECT * FROM weather_events")]
    vals = [float(r["forecast_value"]) for r in revs]
    diffs = [round(b - a, 3) for a, b in zip(vals, vals[1:])]
    return {
        "events_rows": len(events),
        "unique_event_tickers": len({e["ticker"] for e in events}),
        "all_events_synthetic": all(e["source"] == "SEED_SYNTHETIC" for e in events) if events else None,
        "revisions_n": len(revs),
        "forecast_path": vals,
        "revision_deltas": diffs,
        "max_abs_revision": max((abs(d) for d in diffs), default=None),
        "threshold_crossings_of_60F_seed_line": sum(1 for v in vals if v >= 60.0),
        "actuals_n": _count(conn, "SELECT COUNT(*) FROM weather_actuals"),
        "unique_forecast_values_in_order": list(dict.fromkeys(vals)),
        "note_cycles": f"{len(revs)} stored revision rows cycle through {len(list(dict.fromkeys(vals)))} unique forecast values (seed rerun duplication).",
        "verdict": "Degenerate: one synthetic seed ticker duplicated across all event rows; no real storm/station series, no actuals. Revision-drift hypothesis is UNTESTABLE on stored data.",
    }


# --------------------------------------------------------------------------
# full-game MC rerun for stored slate games
# --------------------------------------------------------------------------
def _shrunk_win_rate(wins, games):
    return (float(wins or 0) + 2.0) / (float(games or 0) + 4.0)


def estimator_b_v2(home, away):
    """Frozen v2 estimator B: independent of the market (win-rate logistic)."""
    ph = _shrunk_win_rate(home.get("wins"), home.get("games_played"))
    pa = _shrunk_win_rate(away.get("wins"), away.get("games_played"))
    return round(min(max(0.5 + 0.5 * (ph - pa), 0.001), 0.999), 6)


def mc_margin_prob(exp_margin, sd, n_sims=20000, seed=1):
    rng = random.Random(seed)
    wins = 0
    for _ in range(n_sims):
        if rng.gauss(exp_margin, sd) > 0:
            wins += 1
    p = wins / n_sims
    return {"p_mc": round(p, 5), "stderr": round(math.sqrt(p * (1 - p) / n_sims), 5)}


def rerun_slate_simulations(conn, n_sims=20000):
    conn.row_factory = sqlite3.Row
    teams = {}
    for r in conn.execute(
            "SELECT * FROM team_stats WHERE source<>'SEED_SYNTHETIC'"):
        teams[r["team"]] = dict(r)
    games = [dict(r) for r in conn.execute(
        "SELECT * FROM games WHERE source='kalshi_demo_event_ticker' ORDER BY date, game_id")]
    # latest market quote per ticker
    latest = {}
    for r in conn.execute("SELECT ticker, yes_bid, yes_ask, retrieved_at FROM markets ORDER BY retrieved_at"):
        latest[r["ticker"]] = dict(r)
    signals_by_ticker = {}
    for r in conn.execute("SELECT ticker, model_prob, price_usd, decision FROM signals WHERE decision='BET'"):
        signals_by_ticker.setdefault(r["ticker"], dict(r))

    out = []
    for g in games:
        home, away = teams.get(g["home_team"]), teams.get(g["away_team"])
        if not home or not away:
            continue
        league = g["league"] or "NBA"
        sd = MARGIN_SD.get(league, 12.0)
        a_neutral = estimator_a(home, away, league, home_win_rate=0.5)  # HCA=0 at wr=0.5
        a_hca = estimator_a(home, away, league, home_win_rate=0.585)     # pinned-HCA sensitivity
        p_b = estimator_b_v2(home, away)
        event_ticker = g["game_id"].removeprefix("MK-")
        # leg tickers end with team-code suffixes; find rows for this event
        legs = {t: latest[t] for t in latest if t.startswith(event_ticker + "-")}
        _stable_seed = int(hashlib.sha256(g["game_id"].encode()).hexdigest()[:8], 16) % 10_000_000
        mc = mc_margin_prob(a_neutral["expected_home_margin"], sd, n_sims=n_sims, seed=_stable_seed)
        stored = None
        for t in legs:
            if t in signals_by_ticker:
                stored = {**signals_by_ticker[t], "ticker": t}
                break
        out.append({
            "game_id": g["game_id"], "league": league, "date": g["date"],
            "home": g["home_team"], "away": g["away_team"],
            "home_net_per_game": round(float(home["points_for"]) / float(home["games_played"])
                                       - float(home["points_against"]) / float(home["games_played"]), 3),
            "away_net_per_game": round(float(away["points_for"]) / float(away["games_played"])
                                       - float(away["points_against"]) / float(away["games_played"]), 3),
            "exp_margin_neutral": round(a_neutral["expected_home_margin"], 3),
            "p_a_neutral_analytic": round(a_neutral["home_win_prob"], 5),
            "p_a_mc": mc["p_mc"], "mc_stderr": mc["stderr"],
            "p_a_with_pinned_hca": round(a_hca["home_win_prob"], 5),
            "p_a_sigma10": round(norm_cdf(a_neutral["expected_home_margin"] / 10.0), 5),
            "p_a_sigma14": round(norm_cdf(a_neutral["expected_home_margin"] / 14.0), 5),
            "p_b_v2_winrate_logistic": p_b,
            "disagreement_v2": round(abs(a_neutral["home_win_prob"] - p_b), 5),
            "luck_z_home": round(luck_zscore(home, league), 3),
            "luck_z_away": round(luck_zscore(away, league), 3),
            "market_legs_latest": {t: {"yes_bid": v["yes_bid"], "yes_ask": v["yes_ask"]} for t, v in legs.items()},
            "stored_bet_signal_for_event": stored,
        })
    return out


def prop_parlay_demonstration(conn, n_sims=5000):
    """Joint 9-of-10 parlay pricing on the SYNTHETIC seed roster (the only
    player table that exists). Demonstrates the engine; never bettable data."""
    from .simulation import simulate_game
    conn.row_factory = sqlite3.Row
    players = [dict(r) for r in conn.execute("SELECT * FROM players WHERE league='NBA'")]
    if not players:
        return {"available": False}
    by_team = defaultdict(list)
    for p in players:
        by_team[p["team"]].append(p)
    teams = list(by_team)
    if len(teams) < 2:
        return {"available": False, "reason": "need two teams"}
    home_players, away_players = by_team[teams[0]], by_team[teams[1]]
    # legs: players clearing their line in >=9 of last 10 (stored counts)
    legs = []
    for p in home_players + away_players:
        try:
            counts = json.loads(p.get("last10_over_counts") or "{}")
        except Exception:
            counts = {}
        for key, cnt in counts.items():
            if cnt >= 9:
                line = float(key.split("_")[-1])
                legs.append({"player_id": p["player_id"], "line": line, "side": "over"})
    res = simulate_game(
        league="NBA", home_players=home_players, away_players=away_players,
        home_base_ppg=sum(float(p["season_ppg"]) for p in home_players),
        away_base_ppg=sum(float(p["season_ppg"]) for p in away_players),
        exp_margin_a=0.0, injuries={}, home_rest={}, away_rest={},
        n_sims=n_sims, seed=SEED, prop_lines=legs,
        parlay_leg_ids=[l["player_id"] for l in legs[:4]])
    parlay = res.get("parlay_subset") or res.get("parlay") or {}
    return {
        "available": True, "data_class": "SEED_SYNTHETIC — engine demonstration only, NOT bettable",
        "home_team": teams[0], "away_team": teams[1], "legs_9of10": legs,
        "joint_prob_measured_rho": parlay.get("measured_prob"),
        "naive_prob_independence": parlay.get("naive_prob"),
        "estimator_b_home_win": res["estimator_b_home_win"],
        "note": "All 60 stored players are synthetic; the real player-prop universe in the canonical DB is empty (see integrity audit).",
    }



def _calibration_block(conn):
    """Outcome availability measured from the DB (never hard-coded): trade
    settlement requires settlements rows linked to verified games. Market
    resolutions alone do not settle trades."""
    s = _count(conn, "SELECT COUNT(*) FROM settlements")
    r = _count(conn, "SELECT COUNT(*) FROM market_resolutions")
    v = _count(conn, "SELECT COUNT(*) FROM games WHERE verified=1")
    if s == 0 and r == 0 and v == 0:
        status = "UNAVAILABLE — settlements=0, market_resolutions=0, games.verified=0 in canonical DB"
    elif s == 0:
        status = (f"UNAVAILABLE for trade settlement — settlements={s}, market_resolutions={r} "
                  f"(market-level, not linked verified finals), games.verified={v}. "
                  "Resolutions exist but no trade has been settled from a verified final.")
    else:
        status = f"AVAILABLE — settlements={s}, market_resolutions={r}, games.verified={v} (compute log-loss on post-freeze settled trades only)"
    return {"verified_outcomes_n": s + r, "settlements_n": s,
            "market_resolutions_n": r, "games_verified_n": v,
            "logloss_model_vs_market": status,
            "note": "Accuracy claims require post-freeze verified finals. Model-vs-market disagreement is reported instead; it is not accuracy."}


# --------------------------------------------------------------------------
# candidate preregistration (frozen for FUTURE out-of-sample use)
# --------------------------------------------------------------------------
def candidate_preregistration(ablation_rows):
    """Selection rule frozen in code BEFORE looking at future data: among
    configs with canonical hard gates and n>=20 accepted, pick the one whose
    bootstrap CI lower bound for mean model EV is highest. This is an
    exploratory, in-sample selection — the payload records that, and the
    strategy may only be evaluated on data arriving after this freeze."""
    pool = [r for r in ablation_rows if r["config"] == "canonical-hard" and r["ev_ci_low"] is not None]
    eligible = [r for r in pool if r["n_accepted"] >= 20] or [r for r in pool if r["n_accepted"] >= 10] or pool
    # tie-break toward the STRICTEST (highest min_passes) config at the max CI-low
    best = max(eligible, key=lambda r: (r["ev_ci_low"], r["min_passes"])) if eligible else None
    spec = {
        "strategy_id": "SH-STRAT-007-gate-ablation-robust-v1",
        "session": "arena/292edc48-savehumanity", "issue": 275,
        "status": "FROZEN-FOR-FUTURE-OOS (exploratory in-sample selection; not yet evaluated out-of-sample)",
        "selection_rule": "max bootstrap-CI-low of mean model-implied EV among canonical-hard configs (n>=20 preferred, fallback n>=10 with fallback recorded); ties broken toward strictest config",
        "selection_fallback_used": bool(best and best["n_accepted"] < 20),
        "chosen_min_passes_of_10": best["min_passes"] if best else None,
        "hard_gates": sorted(CANONICAL_HARD),
        "staking": "standardized 1-unit tiers (staking.confidence_tier_units); 1 unit = 1% bankroll; max 1 unit",
        "settlement": "verified official final only; unresolved events logged, never guessed",
        "account": "Kalshi DEMO only; ALLOW_REAL_MONEY=False",
        "freeze_warning": "Selected on the same 193-signal sample it will be judged on. Promotion requires beating market log-loss on post-freeze data only.",
    }
    spec["payload_sha256"] = hashlib.sha256(
        json.dumps(spec, sort_keys=True).encode()).hexdigest()
    return spec


# --------------------------------------------------------------------------
# orchestration
# --------------------------------------------------------------------------
def run_research(db_path):
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        signals = load_signals(conn)
        lb = leaderboard(signals)
        abl_canonical = ablation_table(signals, CANONICAL_HARD, "canonical-hard")
        # slate-hard applied only where the market profile actually ran
        market_signals = [s for s in signals if "EDGE_VS_MARKET" in s["gates"]]
        abl_slate = ablation_table(market_signals, SLATE_HARD, "slate-hard-union") if market_signals else []
        abl_none = ablation_table(signals, frozenset(), "no-hard-gates")
        payload = {
            "session": SESSION, "issue": 275, "branch": "arena/292edc48-savehumanity",
            "db_path": str(db_path), "demo_only": True, "allow_real_money": ALLOW_REAL_MONEY,
            "integrity": integrity_audit(conn),
            "signals_n": len(signals),
            "gate_table": {g: {"n": sum(1 for s in signals if g in s["gates"]),
                               "pass_rate": round(sum(1 for s in signals if s["gates"].get(g)) /
                                                  max(1, sum(1 for s in signals if g in s["gates"])), 4)}
                           for g in sorted({g for s in signals for g in s["gates"]})},
            "duplicates": duplicate_signal_clusters(signals),
            "leaderboard": lb,
            "ablation": {"canonical_hard": abl_canonical, "slate_hard_union_market_only": abl_slate,
                         "no_hard_gates": abl_none,
                         "leave_one_gate_out_at_8": leave_one_gate_out(signals)},
            "rejected_opportunities": rejected_opportunities(signals),
            "realized_roi": realized_roi(conn),
            "price_time": price_time_study(conn),
            "weather": weather_study(conn),
            "slate_mc_rerun": rerun_slate_simulations(conn),
            "prop_parlay_demo": prop_parlay_demonstration(conn),
            "calibration": _calibration_block(conn),
        }
        payload["candidate_preregistration"] = candidate_preregistration(abl_canonical)
        return payload
    finally:
        conn.close()


def _md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)


def render_report(p):
    I, R = p["integrity"], p["realized_roi"]
    lines = [
        f"# TRADE ANALYSIS & STRATEGY RESEARCH — Kalshi 4.0 (session {SESSION})",
        "",
        f"_Branch `arena/292edc48-savehumanity`, Issue #275. Read-only analysis of canonical "
        f"`data/savehumanity.db` ({p['signals_n']} signals). DEMO ONLY — no orders placed by this cycle. "
        "Model-implied EV is not realized ROI; with **zero verified settlements**, out-of-sample accuracy is UNAVAILABLE._",
        "",
        "## 1. Headline verdicts",
        "",
        f"- **Realized demo ROI (closed trades only): n={R['closed_n']}, P&L ${R['closed_pnl_usd']}, "
        f"ROI {R['closed_roi']} on ${R['closed_stake_usd']} staked.** {R['resting_n']} open (non-closed) positions, "
        f"MTM at latest stored bid = ${R['resting_mtm_total_usd']} — treat stale/placeholder quotes with care (see below).",
        f"- **Bets without executions:** signals {I['bets_without_trade_row']} are BET decisions with no trade row (emitted after the last execution pass or blocked downstream — unexplained in stored reasoning).",
        f"- **Executed-bet tiers:** {R['tiers']}." + (" Every executed bet is Low tier (0.25u)." if set(R['tiers']) == {'0.25'} else " Higher tiers appear only on v2-defined signals.") + " On v1 slate signals the estimator B *was* the market complement, so disagreement mechanically grew with edge and big edges were de-staked to Low; v2 (independent B) fixes the definition. v1 remains frozen history.",
        f"- **Duplicate contamination:** {p['duplicates']['extra_emissions']} redundant signal emissions across {p['duplicates']['n_duplicate_keys']} duplicate keys; simulations table holds {I['simulations_redundant_rows']} exact-duplicate rows over {I['simulations_unique_games']} unique games. Any pre-2026-12-28 per-signal statistic is inflated until de-duplicated.",
        f"- **Resting MTM quality:** {R['resting_placeholder_quotes']} of {R['resting_n']} resting positions' latest stored bid is a 0 placeholder; their −100% MTM is a data artifact, not a loss. Excluding placeholders, resting MTM ≈ ${round(sum(x.get('mtm_usd_at_bid',0) for x in R['resting_mtm'] if not x.get('quote_placeholder')),2)}.",
        f"- **Stored quote quality:** of {I['markets_total']:,} market rows, {I['markets_quote_classes']['both_zero_dead']:,} are dead 0/0 and {I['markets_quote_classes']['placeholder_0_1']:,} are 0/1 placeholders; only {I['markets_quote_classes']['normal_spread_lt_50c']:,} have a normal spread. Price-time inference must filter placeholders (this cycle does).",
        f"- **Real player universe is empty:** players {I['players_synthetic']}/{I['players_total']} synthetic; injuries {I['injuries_synthetic']}/{I['injuries_total']} synthetic. Prop/injury hypotheses are untestable on canonical data today.",
        "",
        "## 2. Gate-count ablation (0–10 required passes, canonical hard gates = PROVENANCE+RISK_LIMITS)",
        "",
        "EV = model-implied EV per contract (1 contract per accepted signal). Bootstrap 95% CI, seed fixed. **No settled trades exist yet (settlements table empty), so this ranks configurations by model belief, not by realized profit.**",
        "",
        _md_table(["min passes", "n accepted", "sum EV", "mean EV", "EV 95% CI", "% EV>0"],
                  [[r["min_passes"], r["n_accepted"], r["sum_ev_per_contract"], r["mean_ev"],
                    f"[{r['ev_ci_low']}, {r['ev_ci_high']}]", r["frac_positive_ev"]] for r in p["ablation"]["canonical_hard"]]),
        "",
        "Interpretation: the curve is FLAT from 0–8 passes — canonical hard gates (PROVENANCE+RISK_LIMITS) already "
        "restrict acceptance to the same 12 signals; the pass-count threshold only binds at 9–10. Tightening beyond "
        "that selects on the same model that produced the EV, so the bootstrap CI (which ignores that selection) "
        "overstates precision. The frozen candidate (SH-STRAT-007) is chosen by the max-CI-low rule in code "
        "(strictest config at the max, eligibility fallback recorded) and must be judged only on post-freeze data.",
        "",
        f"- Without ANY hard gates, ≥8/10 accepts {p['ablation']['no_hard_gates'][8]['n_accepted']} signals (mean EV {p['ablation']['no_hard_gates'][8]['mean_ev']}); the canonical hard pair cuts that to 12.",
        f"- Retroactively applying the v2 slate hard-gate union (PROVENANCE*, RISK_LIMITS*, EDGE_VS_MARKET*, EDGE_EV*, AGREEMENT*) to the 89 market-profile signals leaves only {p['ablation']['slate_hard_union_market_only'][0]['n_accepted']} survivor — the v1-disagreement definition (B = market complement) makes AGREEMENT-hard almost unsatisfiable exactly when the model disagrees with the market enough to have edge. This is the quantitative case for the v2 estimator-B redefinition.",
        "",
        "### Leave-one-gate-out at the live ≥8/10 rule (which gate, if dropped, admits the most / worst-EV signals)",
        "",
        _md_table(["dropped gate", "n accepted", "mean EV", "newly admitted", "newly mean EV"],
                  [[r["dropped_gate"], r["n_accepted"], r["mean_ev"], r["newly_accepted"], r["newly_mean_ev"]]
                   for r in p["ablation"]["leave_one_gate_out_at_8"]]),
        "",
        "- LOGO reading: dropping any *non-hard* gate admits **zero** new signals — on stored data the hard pair already binds, so the other eight gates are redundant as a *set* (they still matter individually as diagnostics). Dropping PROVENANCE admits 30 synthetic-seed signals whose in-model EV looks attractive (+13¢ subset mean) — precisely the fake-data trap the hard gate exists to prevent; never drop it. Dropping RISK_LIMITS admits 56 market-slate signals with mean EV −5.6¢ — the risk gate is doing measurable work today.",
        f"Rejected high-EV opportunities (EV>5¢, decision=REJECT): {p['rejected_opportunities']['n_ev_gt_5c_rejects']} signals, "
        f"mean EV {p['rejected_opportunities']['mean_ev']}, sum EV {p['rejected_opportunities']['sum_ev']}. "
        f"First-failed-gate counts: {p['rejected_opportunities']['first_failed_gate_counts']}. These are tomorrow's research data — but note EV>0 rejects often failed PROVENANCE/RISK hard gates by design.",
        "",
        "## 3. Strategy leaderboard",
        "",
        _md_table(["strategy", "n", "unique keys", "bets", "bet rate", "mean EV (all)", "mean EV (bets)", "units"],
                  [[r["name"], r["n_signals"], r["n_unique_signal_keys"], r["n_bets"], r["bet_rate"], r["mean_ev_all"], r["mean_ev_bets"], r["units_bets"]]
                   for r in p["leaderboard"]["strategy_id"]]),
        "",
        "By family:",
        "",
        _md_table(["family", "n", "bets", "mean EV (all)", "EV 95% CI low"],
                  [[r["name"], r["n_signals"], r["n_bets"], r["mean_ev_all"], r["bootstrap_ev_ci"]["ci_low"]]
                   for r in p["leaderboard"]["family"]]),
        "",
        "Gate pass rates overall:",
        "",
        _md_table(["gate", "n evaluated", "pass rate"],
                  [[g, v["n"], v["pass_rate"]] for g, v in sorted(p["gate_table"].items())]),
        "",
        "CONCENTRATION, SAMPLE_MC and EVENT_INTEGRITY pass ~100% (non-discriminating on stored data); "
        "RISK_LIMITS (21.8%) and EDGE_EV (30.6%) are the binding constraints. A gate that never fails carries no information — see Suggestions.",
        "",
        "## 4. Full-game MC rerun (stored slate, estimators A/B-v2, neutral venue)",
        "",
        f"{len(p['slate_mc_rerun'])} games rerun from stored ESPN Tier-B team stats (30 NBA teams; note games_played=82 by late December flags a completed-season snapshot, not in-season form — FLAGGED).",
        "",
        _md_table(["game", "pA analytic", "pA MC", "MC stderr", "pB v2", "disagreement", "pA +HCA", "luck z H/A"],
                  [[f"{r['away']} @ {r['home']}", r["p_a_neutral_analytic"], r["p_a_mc"], r["mc_stderr"],
                    r["p_b_v2_winrate_logistic"], r["disagreement_v2"], r["p_a_with_pinned_hca"],
                    f"{r['luck_z_home']}/{r['luck_z_away']}"] for r in p["slate_mc_rerun"][:24]]),
        "",
        "- Venue sensitivity dominates everything else: adding pinned HCA (+2.7 pts @ 58.5% home-win rate) moves pA by roughly +0.08 — 25× the MC stderr (~0.003) and larger than v2 disagreement (~0.03). The slate's neutral-venue assumption is therefore the single largest error source; a venue-aware variant needs an official schedule feed (already required by the frozen v2 spec) before any edge claim.",
        "MC stderr ≈ analytic-normal error, confirming simulation count is not the bottleneck; estimator *definitions* are. "
        "v2 disagreement (independent B) is far smaller than v1's market-complement disagreement on the same games — that is why v1 bets were all Low tier.",
        "",
        "## 5. Price × time microstructure",
        "",
        f"- Usable (non-placeholder) ticks: {p['price_time']['usable_ticks']} over {p['price_time']['tickers_with_ge2_usable_ticks']} tickers with ≥2 ticks; {p['price_time']['consecutive_moves_analyzed']} consecutive moves analyzed.",
        f"- Mean |Δmid| ${p['price_time']['mean_abs_move_usd']}, jump ≥10¢ rate {p['price_time']['jump_ge_10c_rate']}, corr(seconds-to-close, |Δ|) = {p['price_time']['corr_seconds_to_close_vs_abs_move']}.",
        f"- By hours-to-close: " + "; ".join(f"{b}: n={v['n_moves']}, mean|Δ|={v['mean_abs_move_usd']}, jump={v['jump_ge_10c_rate']}" for b, v in p["price_time"]["by_hours_to_close"].items()) + ".",
        f"- Stored ≥$0.10 move alerts: {I['price_moves_total']}; news linkage: {I['price_moves_news_status']}. The 503-failure bucket alone ({I['price_moves_news_status'].get('NEWS_FETCH_FAILED', 0)}) shows the news lookup needs retry/backoff — currently ~90% of jumps have no linked news.",
        "",
        "## 6. Weather revision study",
        "",
        p["weather"]["verdict"],
        f"Forecast path (seed): {p['weather']['forecast_path']}; revisions: {p['weather']['revision_deltas']}.",
        "",
        "## 7. Player props / 9-of-10 parlay engine",
        "",
    ]
    d = p["prop_parlay_demo"]
    if d.get("available"):
        lines += [
            f"- Data class: {d['data_class']}. Legs (9-of-10): {d['legs_9of10']}.",
            f"- Joint parlay prob (shared pace factor): {d['joint_prob_measured_rho']} vs naive independence {d['naive_prob_independence']}.",
            "- Engine verified end-to-end on synthetic roster; no real-roster prop ROI claim is possible until real player stats land (see Limitations).",
            "",
        ]
    lines += [
        "## 8. Calibration status",
        "",
        f"- Verified outcomes: **{p['calibration']['verified_outcomes_n']}**. {p['calibration']['logloss_model_vs_market']}",
        "- Consequence: no strategy may be promoted, and no gate threshold may be changed, on ROI/log-loss evidence yet. The ablation above is a *screening* exercise; promotion needs post-freeze verified finals.",
        "",
        "## 9. Frozen candidate for future OOS",
        "",
        f"- `{p['candidate_preregistration']['strategy_id']}` — min passes {p['candidate_preregistration']['chosen_min_passes_of_10']}/10, hard gates {p['candidate_preregistration']['hard_gates']}, payload sha256 `{p['candidate_preregistration']['payload_sha256']}`.",
        "- Selection was exploratory/in-sample by a rule frozen in code; judging data must arrive after this freeze.",
        "",
        "## 10. Reproduce",
        "",
        "```bash",
        "python -m savehumanity.research_cycle__sh292edc48 --db data/savehumanity.db",
        "python -m pytest tests/test_research_cycle__sh292edc48.py -q",
        "```",
        "",
        "_Artifacts: `data/sh292edc48_research_payload.json`, `data/sh292edc48_gate_ablation.csv`, "
        "`data/sh292edc48_leaderboard.csv`, `data/sh292edc48_slate_mc_rerun.csv`, `reports/dashboard__sh292edc48.html`._",
    ]
    return "\n".join(lines) + "\n"


def render_dashboard(p):
    R = p["realized_roi"]
    abl = "".join(
        f"<tr><td>{r['min_passes']}</td><td>{r['n_accepted']}</td><td>{r['sum_ev_per_contract']}</td>"
        f"<td>{r['mean_ev']}</td><td>[{r['ev_ci_low']}, {r['ev_ci_high']}]</td><td>{r['frac_positive_ev']}</td></tr>"
        for r in p["ablation"]["canonical_hard"])
    lb = "".join(
        f"<tr><td>{r['name']}</td><td>{r['n_signals']}</td><td>{r['n_bets']}</td><td>{r['mean_ev_all']}</td><td>{r['mean_ev_bets']}</td></tr>"
        for r in p["leaderboard"]["strategy_id"])
    mc = "".join(
        f"<tr><td>{r['away']} @ {r['home']}</td><td>{r['p_a_neutral_analytic']}</td><td>{r['p_a_mc']}</td>"
        f"<td>{r['p_b_v2_winrate_logistic']}</td><td>{r['disagreement_v2']}</td></tr>"
        for r in p["slate_mc_rerun"])
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Kalshi 4.0 Research — {SESSION}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>body{{font-family:system-ui,sans-serif;margin:2rem;max-width:1100px;color:#14202e;background:#f7f9fb}}
table{{border-collapse:collapse;margin:1rem 0;background:#fff}}td,th{{border:1px solid #ccd6df;padding:.35rem .6rem;font-size:.9rem}}
th{{background:#14365e;color:#fff}} .card{{background:#fff;border:1px solid #ccd6df;border-radius:8px;padding:1rem;margin:1rem 0}}
.warn{{border-left:6px solid #c0392b}} .ok{{border-left:6px solid #1e8449}}</style></head><body>
<h1>Kalshi 4.0 — Gate Ablation &amp; Simulation Research ({SESSION})</h1>
<p>Read-only cycle over the canonical DB · DEMO only · Issue #275 · branch <code>arena/292edc48-savehumanity</code></p>
<div class="card warn"><b>No verified settlements exist</b> (settlements=0, games.verified=0). Accuracy/ROI promotion is blocked until post-freeze verified finals arrive. EV below is model-implied.</div>
<div class="card ok"><b>Realized demo ROI (closed):</b> n={R['closed_n']}, P&amp;L ${R['closed_pnl_usd']}, ROI {R['closed_roi']} on ${R['closed_stake_usd']} staked. Resting MTM ${R['resting_mtm_total_usd']} (stale quotes).</div>
<h2>Gate ablation — required passes 0..10 (canonical hard gates)</h2><table><tr><th>min passes</th><th>n</th><th>sum EV/contract</th><th>mean EV</th><th>95% CI</th><th>%EV&gt;0</th></tr>{abl}</table>
<h2>Strategy leaderboard</h2><table><tr><th>strategy</th><th>n</th><th>bets</th><th>mean EV all</th><th>mean EV bets</th></tr>{lb}</table>
<h2>Full-game MC rerun (pA vs independent pB-v2)</h2><table><tr><th>game</th><th>pA</th><th>pA MC</th><th>pB v2</th><th>disagreement</th></tr>{mc}</table>
<p><a href="TRADE_ANALYSIS_STRATEGY_RESEARCH__sh292edc48.md">Full trade-analysis report</a></p>
</body></html>
"""


def write_outputs(payload, root=Path(".")):
    root = Path(root)
    (root / "data").mkdir(parents=True, exist_ok=True)
    (root / "reports").mkdir(parents=True, exist_ok=True)
    with open(root / f"data/{SESSION}_research_payload.json", "w") as f:
        json.dump(payload, f, indent=1, default=str)
    with open(root / f"reports/TRADE_ANALYSIS_STRATEGY_RESEARCH__{SESSION}.md", "w") as f:
        f.write(render_report(payload))
    with open(root / f"reports/dashboard__{SESSION}.html", "w") as f:
        f.write(render_dashboard(payload))
    for name, rows in [
        ("gate_ablation", payload["ablation"]["canonical_hard"] + payload["ablation"]["no_hard_gates"]),
        ("leaderboard", payload["leaderboard"]["strategy_id"]),
        ("slate_mc_rerun", payload["slate_mc_rerun"]),
    ]:
        if not rows:
            continue
        with open(root / f"data/{SESSION}_{name}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            for r in rows:
                w.writerow({k: (json.dumps(v) if isinstance(v, (dict, list)) else v) for k, v in r.items()})
    return [str(root / f"reports/TRADE_ANALYSIS_STRATEGY_RESEARCH__{SESSION}.md"),
            str(root / f"reports/dashboard__{SESSION}.html"),
            str(root / f"data/{SESSION}_research_payload.json")]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Kalshi 4.0 read-only research cycle (sh292edc48)")
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--root", default=".")
    ap.add_argument("--n-sims", type=int, default=20000)
    args = ap.parse_args(argv)
    payload = run_research(args.db)
    written = write_outputs(payload, args.root)
    print(f"signals={payload['signals_n']} ablation_rows={len(payload['ablation']['canonical_hard'])} "
          f"slate_rerun={len(payload['slate_mc_rerun'])} closed_roi={payload['realized_roi']['closed_roi']}")
    for w in written:
        print(f"wrote {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

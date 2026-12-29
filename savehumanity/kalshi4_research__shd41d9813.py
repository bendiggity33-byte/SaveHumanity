"""Kalshi 4.0 research cycle (session shd41d9813, 2026-12-29).

What changed / why this module exists
-------------------------------------
The last live cycle (2026-12-29T02:29Z, ``pipeline_summary.json``) failed
its market fetch with HTTP 410 ``read_endpoint_moved``: Kalshi moved all
demo REST GETs to the read host on 2026-12-28. The canonical client now
routes GETs to ``external-api-read.demo.kalshi.co`` and writes to
``external-api.demo.kalshi.co`` (see ``kalshi_client.py``). Because the
fetch died, ``market_resolutions`` never received the traded NBA legs,
so 17 demo trades sat unsettled in the DB long after their games ended.

This module is the read-only research pass over the canonical DB plus a
provenance-stamped snapshot of Kalshi demo read-API GETs fetched
in-session (``data/kalshi4_0_snapshot__shd41d9813.json``). It computes:

1. Fee-accurate implied settlement of every demo trade (gross + net of
   Kalshi taker fees via ``kalshi_fees__sh22b68fa5.net_binary_pnl``),
   mark-to-market of still-active positions at the fetched bid, and the
   hold-to-settlement counterfactual for the two early-closed trades.
   The DB itself is NOT mutated: flipping ``trades.status`` to settled
   from Kalshi results is behind the owner policy flag
   ``Config.settle_from_kalshi_resolutions`` (default False).
2. Calibration of every logged signal whose leg outcome is now known
   (Brier / log-loss for model vs market, reliability bins), all-signals
   and latest-per-ticker deduped views.
3. Realized validation-gate ablation: realized EV per contract by
   gates-passed count / decision / strategy under identical outcomes.
4. Time-vs-price study on stored ticks + $0.10 move alerts for the
   settled legs.
5. Market-universe + injury-data audits (honest nulls where the DB has
   no real rows).

DEMO ONLY. No network, no secrets, no writes except the report/JSON
files named on the CLI. Run::

    python -m savehumanity.kalshi4_research__shd41d9813 \
        --db data/savehumanity.db \
        --snapshot data/kalshi4_0_snapshot__shd41d9813.json \
        --out-md reports/SESSION_2026-12-29__shd41d9813__KALSHI4_RESEARCH.md \
        --out-json data/kalshi4_0_research__shd41d9813.json \
        --out-csv data/kalshi4_0_strategy_leaderboard__shd41d9813.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sqlite3
import statistics
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

from .kalshi_fees__sh22b68fa5 import net_binary_pnl

SESSION = "shd41d9813"
SESSION_DATE = "2026-12-29"


# --------------------------------------------------------------------------
# snapshot / outcome plumbing
# --------------------------------------------------------------------------

def load_snapshot(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def event_of(ticker: str) -> str:
    """KXNBAGAME-26DEC26PHXDAL-PHX -> KXNBAGAME-26DEC26PHXDAL"""
    return ticker.rsplit("-", 1)[0] if "-" in ticker else ticker


def event_winners(snapshot: dict) -> dict[str, dict]:
    """event_ticker -> {winner_ticker, settlement_ts} from finalized legs
    with result == 'yes'. A game-moneyline event has exactly one winner."""
    winners: dict[str, dict] = {}
    for ticker, m in (snapshot.get("markets") or {}).items():
        if m.get("status") == "finalized" and m.get("result") == "yes":
            winners[event_of(ticker)] = {
                "winner_ticker": ticker,
                "settlement_ts": m.get("settlement_ts"),
            }
    return winners


def leg_outcome(ticker: str, snapshot: dict, winners: dict) -> int | None:
    """1 if this YES leg won, 0 if it lost, None if not yet known."""
    markets = snapshot.get("markets") or {}
    m = markets.get(ticker)
    if m and m.get("status") == "finalized" and m.get("result") in ("yes", "no"):
        return 1 if m["result"] == "yes" else 0
    w = winners.get(event_of(ticker))
    if w:  # binary game event: the other leg necessarily lost
        return 1 if w["winner_ticker"] == ticker else 0
    # Inverse inference for binary 2-leg game events (KXNBAGAME): if the
    # fetched leg of this event finalized "no", the opponent leg won.
    if ticker.startswith("KXNBAGAME-"):
        for other, om in markets.items():
            if (event_of(other) == event_of(ticker) and other != ticker
                    and om.get("status") == "finalized" and om.get("result") == "no"):
                return 1
    return None


def _f(x, default=None):
    try:
        return Decimal(str(x)) if x not in (None, "") else default
    except Exception:
        return default


def _round(x, nd=4):
    return None if x is None else round(float(x), nd)


# --------------------------------------------------------------------------
# 1. trade settlement (implied) + MTM + counterfactuals
# --------------------------------------------------------------------------

def settle_trades(conn, snapshot: dict) -> dict:
    winners = event_winners(snapshot)
    markets = snapshot.get("markets") or {}
    rows = []
    for t in conn.execute(
            "SELECT id,ticker,side,contracts,price_usd,units,status,pnl_usd,"
            "strategy_id,source FROM trades ORDER BY id"):
        tid, ticker, side, contracts, price, units, status, stored_pnl, strat, src = t
        price_d = _f(price)
        outcome = leg_outcome(ticker, snapshot, winners)
        won_side = None if outcome is None else (
            (outcome == 1) if side.lower() == "yes" else (outcome == 0))
        row = {"trade_id": tid, "ticker": ticker, "side": side,
               "contracts": contracts, "entry_price": _round(price_d),
               "units": units, "db_status": status, "strategy_id": strat,
               "source": src, "stored_pnl_usd": _round(stored_pnl)}
        maker_entry = status == "resting"  # resting limit: maker if filled
        if status == "closed":
            row["kind"] = "closed_early"
            row["net_pnl_usd"] = _round(stored_pnl)
            if outcome is not None:
                cf = net_binary_pnl(entry_price=price_d, contracts=contracts,
                                    won=won_side, entry_maker=False)
                row["hold_to_settlement_gross_usd"] = _round(cf["gross_pnl_usd"])
                row["hold_to_settlement_net_usd"] = _round(cf["net_pnl_usd"])
                row["exit_penalty_usd"] = _round(
                    Decimal(str(stored_pnl or 0)) - cf["net_pnl_usd"])
        elif outcome is not None and status == "executed":
            pnl = net_binary_pnl(entry_price=price_d, contracts=contracts,
                                 won=won_side, entry_maker=False)
            row.update(kind="settled_implied", won=won_side,
                       gross_pnl_usd=_round(pnl["gross_pnl_usd"]),
                       fees_usd=_round(pnl["fees_usd"]),
                       net_pnl_usd=_round(pnl["net_pnl_usd"]),
                       cost_usd=_round(pnl["cost_usd"]),
                       roi_net=_round(pnl["roi_net"]),
                       settlement_ts=(markets.get(ticker) or {}).get("settlement_ts")
                       or winners[event_of(ticker)]["settlement_ts"])
        elif outcome is None and status == "executed":
            m = markets.get(ticker) or {}
            bid_key = "yes_bid" if side.lower() == "yes" else "no_bid"
            exit_px = _f(m.get(bid_key))
            row["kind"] = "active_executed"
            if exit_px is not None:
                mtm = net_binary_pnl(entry_price=price_d, contracts=contracts,
                                     won=False, exit_price=exit_px,
                                     entry_maker=False, exit_maker=False)
                row.update(exit_bid=_round(exit_px),
                           mtm_gross_usd=_round(mtm["gross_pnl_usd"]),
                           mtm_net_usd=_round(mtm["net_pnl_usd"]))
        else:  # resting (fill unknown) or settled with unknown outcome
            row["kind"] = "resting_unfilled_or_pending"
            m = markets.get(ticker) or {}
            bid_key = "yes_bid" if side.lower() == "yes" else "no_bid"
            exit_px = _f(m.get(bid_key))
            if exit_px is not None and outcome is None:
                mtm = net_binary_pnl(entry_price=price_d, contracts=contracts,
                                     won=False, exit_price=exit_px,
                                     entry_maker=True, exit_maker=False)
                row.update(if_filled_exit_bid=_round(exit_px),
                           if_filled_mtm_net_usd=_round(mtm["net_pnl_usd"]))
        rows.append(row)

    settled = [r for r in rows if r["kind"] == "settled_implied"]
    closed = [r for r in rows if r["kind"] == "closed_early"]
    active = [r for r in rows if r["kind"] == "active_executed"]

    def _sum(key, subset):
        vals = [Decimal(str(r[key])) for r in subset if r.get(key) is not None]
        return _round(sum(vals, Decimal("0"))) if vals else 0.0

    cost = sum(Decimal(str(r["cost_usd"])) for r in settled if r.get("cost_usd"))
    net = sum(Decimal(str(r["net_pnl_usd"])) for r in settled if r.get("net_pnl_usd") is not None)
    # cumulative curve ordered by settlement_ts -> max drawdown ($)
    curve, peak, max_dd = Decimal("0"), Decimal("0"), Decimal("0")
    for r in sorted(settled, key=lambda r: r.get("settlement_ts") or ""):
        curve += Decimal(str(r["net_pnl_usd"]))
        peak = max(peak, curve)
        max_dd = max(max_dd, peak - curve)
    realized_net = net + sum(Decimal(str(r["net_pnl_usd"]))
                             for r in closed if r.get("net_pnl_usd") is not None)
    return {
        "trades": rows,
        "settled_executed": {
            "n": len(settled), "wins": sum(1 for r in settled if r.get("won")),
            "cost_usd": _round(cost), "gross_pnl_usd": _sum("gross_pnl_usd", settled),
            "fees_usd": _sum("fees_usd", settled), "net_pnl_usd": _round(net),
            "roi_net": _round(net / cost) if cost else None,
            "max_drawdown_usd": _round(max_dd),
        },
        "closed_early": {"n": len(closed),
                         "stored_net_pnl_usd": _sum("net_pnl_usd", closed)},
        "realized_net_incl_closed_usd": _round(realized_net),
        "active_mtm_net_usd": _sum("mtm_net_usd", active),
        "active_n": len(active),
    }


# --------------------------------------------------------------------------
# 2/3. signal calibration + realized gate ablation
# --------------------------------------------------------------------------

def _brier(ps, ys):
    return statistics.fmean((p - y) ** 2 for p, y in zip(ps, ys)) if ps else None


def _logloss(ps, ys):
    if not ps:
        return None
    eps = 1e-12
    return statistics.fmean(
        -(y * math.log(min(max(p, eps), 1 - eps))
          + (1 - y) * math.log(min(max(1 - p, eps), 1 - eps)))
        for p, y in zip(ps, ys))


def _group_stats(rows, keyfn):
    groups: dict[str, list] = defaultdict(list)
    for r in rows:
        groups[str(keyfn(r))].append(r)
    out = {}
    for k in sorted(groups):
        g = groups[k]
        evs = [r["realized_ev"] for r in g]
        out[k] = {
            "n": len(g),
            "win_rate": _round(statistics.fmean(r["actual"] for r in g)),
            "mean_realized_ev": _round(statistics.fmean(evs)),
            "sum_realized_ev": _round(sum(evs)),
            "mean_model_ev": _round(statistics.fmean(r["model_ev"] for r in g)),
        }
    return out


def signal_analysis(conn, snapshot: dict) -> dict:
    winners = event_winners(snapshot)
    gates = defaultdict(int)
    failed: dict[int, list] = defaultdict(list)
    for sid, name, passed in conn.execute(
            "SELECT signal_id,gate_name,passed FROM validation_gates"):
        gates[sid] += int(passed or 0)
        if not passed:
            failed[sid].append(name)
    rows = []
    for (sid, ts, ticker, side, model_p, market_p, price, ev,
         decision, strat) in conn.execute(
            "SELECT id,ts,ticker,side,model_prob,market_prob,price_usd,"
            "ev_per_contract,decision,strategy_id FROM signals"):
        outcome = leg_outcome(ticker, snapshot, winners)
        if outcome is None or model_p is None or price is None:
            continue
        # signal side is always YES on its leg in the market-slate build;
        # payoff is computed for buying that leg at the ask.
        rows.append({
            "signal_id": sid, "ts": ts, "ticker": ticker, "side": side,
            "model_prob": float(model_p), "market_prob": float(market_p or price),
            "price": float(price), "model_ev": float(ev or 0.0),
            "decision": decision, "strategy_id": strat,
            "gates_passed": gates.get(sid, 0),
            "failed_gates": sorted(failed.get(sid, [])),
            "actual": outcome,
            "realized_ev": outcome - float(price),
        })
    # latest-per-ticker view (the slate re-evaluates each game per cycle;
    # counting every cycle double-counts the same bet)
    latest: dict[str, dict] = {}
    for r in rows:
        cur = latest.get(r["ticker"])
        if cur is None or (r["ts"] or 0) >= (cur["ts"] or 0):
            latest[r["ticker"]] = r
    deduped = list(latest.values())

    def _calib(subset):
        ys = [r["actual"] for r in subset]
        mp = [r["model_prob"] for r in subset]
        kp = [r["market_prob"] for r in subset]
        return {
            "n": len(subset),
            "model_brier": _round(_brier(mp, ys)),
            "market_brier": _round(_brier(kp, ys)),
            "model_logloss": _round(_logloss(mp, ys)),
            "market_logloss": _round(_logloss(kp, ys)),
            "model_accuracy": _round(statistics.fmean(
                1.0 if (p >= 0.5) == bool(y) else 0.0 for p, y in zip(mp, ys))
                if ys else None),
            "mean_realized_ev": _round(statistics.fmean(
                r["realized_ev"] for r in subset)) if subset else None,
        }

    bins = {}
    for i in range(10):
        lo, hi = i / 10.0, (i + 1) / 10.0
        key = f"{lo:.1f}-{hi:.1f}"
        sub = [r for r in deduped if lo <= r["model_prob"] < hi or
               (hi >= 1.0 and r["model_prob"] == 1.0)]
        if sub:
            bins[key] = {"n": len(sub),
                         "mean_model_prob": _round(statistics.fmean(
                             r["model_prob"] for r in sub)),
                         "actual_rate": _round(statistics.fmean(
                             r["actual"] for r in sub))}
    # Gate ablation uses ALL logged signals: the slate re-evaluates each
    # leg per cycle, and the executed BETs came from an early cycle that
    # later cycles often REJECTed — latest-per-ticker would erase the
    # very bets whose ROI we are measuring. Duplicates are not
    # independent; that caveat is printed with the tables.
    return {
        "n_all_signals_with_outcome": len(rows),
        "n_deduped_latest_per_ticker": len(deduped),
        "calibration_all": _calib(rows),
        "calibration_deduped": _calib(deduped),
        "reliability_bins_deduped": bins,
        "by_gates_passed_all": _group_stats(rows, lambda r: r["gates_passed"]),
        "by_decision_all": _group_stats(rows, lambda r: r["decision"]),
        "by_strategy_all": _group_stats(rows, lambda r: r["strategy_id"]),
        "by_failed_gate_all": {
            g: _group_stats([r for r in rows if g in r["failed_gates"]],
                            lambda r: "failed_" + g)[f"failed_{g}"]
            for g in sorted({g for r in rows for g in r["failed_gates"]})},
        "rows_all": rows,
        "rows_deduped": deduped,
    }


# --------------------------------------------------------------------------
# 4/5. time-price + universe/injury audits
# --------------------------------------------------------------------------

def time_price_analysis(conn, snapshot: dict) -> dict:
    winners = event_winners(snapshot)
    settled_tickers = [t for t in (snapshot.get("markets") or {})
                       if leg_outcome(t, snapshot, winners) is not None]
    per_ticker = []
    for ticker in sorted(settled_tickers):
        ticks = conn.execute(
            "SELECT ts,yes_mid,last_price FROM price_ticks WHERE ticker=? "
            "ORDER BY ts", (ticker,)).fetchall()
        outcome = leg_outcome(ticker, snapshot, winners)
        moves = conn.execute(
            "SELECT move_usd FROM price_moves WHERE ticker=?", (ticker,)).fetchall()
        toward = sum(1 for (mv,) in moves
                     if (mv > 0) == bool(outcome) and mv != 0)
        per_ticker.append({
            "ticker": ticker, "actual_yes": outcome, "n_ticks": len(ticks),
            "first_mid": _round(ticks[0][1]) if ticks else None,
            "last_mid": _round(ticks[-1][1]) if ticks else None,
            "last_tick_ts": ticks[-1][0] if ticks else None,
            "n_move_alerts": len(moves),
            "moves_toward_winner": toward,
        })
    return {"settled_tickers": per_ticker,
            "total_ticks_on_settled_legs": sum(r["n_ticks"] for r in per_ticker),
            "total_move_alerts_on_settled_legs":
                sum(r["n_move_alerts"] for r in per_ticker),
            "moves_toward_winner":
                sum(r["moves_toward_winner"] for r in per_ticker)}


def universe_and_injury_audit(conn) -> dict:
    cats = conn.execute(
        "SELECT category,COUNT(*) n FROM markets WHERE source='kalshi_demo' "
        "GROUP BY category ORDER BY n DESC").fetchall()
    dead = conn.execute(
        "SELECT COUNT(*) FROM markets WHERE source='kalshi_demo' AND "
        "(yes_bid IS NULL OR yes_bid=0) AND (yes_ask IS NULL OR yes_ask>=1)"
    ).fetchone()[0]
    total_mkts = sum(n for _, n in cats)
    inj = conn.execute(
        "SELECT source_url,COUNT(*) n FROM injuries GROUP BY source_url").fetchall()
    sim_nonseed = conn.execute(
        "SELECT COUNT(*) FROM simulations WHERE game_id NOT LIKE 'SEED%' AND "
        "game_id NOT LIKE 'SEED-%'").fetchone()[0]
    sim_swing = conn.execute(
        "SELECT COUNT(*) FROM simulations WHERE inj_swing IS NOT NULL AND "
        "ABS(inj_swing)>0").fetchone()[0]
    return {
        "markets_by_category": {c: n for c, n in cats},
        "markets_total_kalshi_demo": total_mkts,
        "empty_book_markets": dead,
        "empty_book_share": _round(dead / total_mkts) if total_mkts else None,
        "ticks_total": conn.execute("SELECT COUNT(*) FROM price_ticks").fetchone()[0],
        "ticks_distinct_tickers": conn.execute(
            "SELECT COUNT(DISTINCT ticker) FROM price_ticks").fetchone()[0],
        "move_alerts_total": conn.execute(
            "SELECT COUNT(*) FROM price_moves").fetchone()[0],
        "signals_total": conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0],
        "trades_total": conn.execute("SELECT COUNT(*) FROM trades").fetchone()[0],
        "resolutions_stored": conn.execute(
            "SELECT COUNT(*) FROM market_resolutions").fetchone()[0],
        "injuries_by_source": {u: n for u, n in inj},
        "simulations_nonseed_games": sim_nonseed,
        "simulations_with_nonzero_injury_swing": sim_swing,
    }


# --------------------------------------------------------------------------
# leaderboard + report
# --------------------------------------------------------------------------

def build_leaderboard(signals: dict, trades: dict) -> list[dict]:
    rows = []
    all_rows = signals.get("rows_all") or signals.get("rows_deduped") or []
    by_strat = signals.get("by_strategy_all") or {}
    trade_strats = {t["strategy_id"] for t in trades["trades"]}
    for strat in sorted(set(by_strat) | trade_strats):
        g = by_strat.get(strat, {"n": 0, "mean_realized_ev": None,
                                 "mean_model_ev": None})
        bets = [r for r in all_rows
                if r["strategy_id"] == strat and r["decision"] == "BET"]
        rows.append({
            "strategy_id": strat,
            "settled_signals_deduped_n": g["n"],
            "settled_bet_signals_n": len(bets),
            "bet_win_rate": _round(statistics.fmean(r["actual"] for r in bets))
            if bets else None,
            "bet_mean_realized_ev_per_contract": _round(statistics.fmean(
                r["realized_ev"] for r in bets)) if bets else None,
            "all_mean_realized_ev_per_contract": g["mean_realized_ev"],
            "all_mean_model_ev_per_contract": g["mean_model_ev"],
        })
    # realized trade PnL by strategy (implied settlements)
    pnl_by = defaultdict(float)
    for t in trades["trades"]:
        if t.get("kind") in ("settled_implied", "closed_early") \
                and t.get("net_pnl_usd") is not None:
            pnl_by[t["strategy_id"]] += float(t["net_pnl_usd"])
    for r in rows:
        r["realized_trade_net_pnl_usd"] = _round(pnl_by.get(r["strategy_id"], 0.0))
    rows.sort(key=lambda r: (r["realized_trade_net_pnl_usd"] or 0.0), reverse=True)
    return rows


def build_report(db_path: str, snapshot: dict) -> tuple[str, dict, list]:
    conn = sqlite3.connect(str(db_path))
    try:
        trades = settle_trades(conn, snapshot)
        signals = signal_analysis(conn, snapshot)
        tp = time_price_analysis(conn, snapshot)
        audit = universe_and_injury_audit(conn)
    finally:
        conn.close()
    leaderboard = build_leaderboard(signals, trades)
    payload = {"session": SESSION, "date": SESSION_DATE,
               "snapshot_retrieved": snapshot.get("retrieved"),
               "snapshot_source": snapshot.get("source"),
               "trades": trades,
               "signals": {k: v for k, v in signals.items() if k != "rows_deduped"},
               "signal_rows_deduped": signals["rows_deduped"],
               "time_price": tp, "audit": audit, "leaderboard": leaderboard}

    s = trades["settled_executed"]
    L = []
    L.append(f"# Kalshi 4.0 Research — session {SESSION} ({SESSION_DATE})")
    L.append("")
    L.append("> **DEMO ONLY.** Read-only analysis of `data/savehumanity.db` plus the")
    L.append("> in-session Kalshi demo read-API snapshot "
             f"(`{snapshot.get('source')}`, retrieved: {snapshot.get('retrieved')}).")
    L.append("> The canonical DB is **not** mutated: trade statuses flip to settled only")
    L.append("> behind owner flag `Config.settle_from_kalshi_resolutions` (default False).")
    L.append("> Fee math: `kalshi_fees__sh22b68fa5.net_binary_pnl` "
             "(taker 0.07·C·P·(1−P), centicent round-up; no settlement fee).")
    L.append("")
    L.append("## P0 — read-host breakage fixed (why settlement was stuck)")
    L.append("")
    L.append("- Last Actions cycle (2026-12-29T02:29Z) logged: `HTTP 410 GET /markets… "
             "read_endpoint_moved — Use https://external-api-read.demo.kalshi.co`.")
    L.append("- Kalshi docs (API Environments and Endpoints): demo GETs moved to the "
             "`external-api-read` host 2026-12-28; POST/PUT/DELETE stay on the trading "
             "host; paths/signing unchanged. SDKs route reads automatically.")
    L.append("- Fix: `KalshiClient` now resolves a READ base and a TRADE base from any "
             "configured demo host (`resolve_read_base_url` / `resolve_trade_base_url` in "
             "`kalshi_client.py`), routes per-method on every attempt, keeps the exact-"
             "host allowlist (production read host refused), and the GET-only collectors "
             "(`settled_history`, market-ingest provenance URL, maxexec probe, "
             "`arena_d6aa` client) prefer the read host. Tests: "
             "`tests/test_kalshi_read_host_shd41d9813.py`.")
    L.append("- Consequence in the DB: `market_resolutions` (600 rows, retrieved in one "
             "2026-12-28 batch) contains **zero** of the traded NBA legs — resolutions "
             "ingest died with the same 410. The snapshot below re-collects them.")
    L.append("")
    L.append("## 1. Demo trade settlement — now measurable")
    L.append("")
    L.append(f"- Executed trades with a finalized Kalshi result: **{s['n']}** "
             f"(wins {s['wins']}, losses {s['n'] - s['wins']}).")
    L.append(f"- Cost basis ${s['cost_usd']}, gross PnL ${s['gross_pnl_usd']}, "
             f"taker entry fees ${s['fees_usd']}, **net PnL ${s['net_pnl_usd']} "
             f"(ROI net {s['roi_net']})**, max drawdown ${s['max_drawdown_usd']} "
             "on the settlement-ordered curve.")
    L.append(f"- Plus early-closed trades (stored, net of their exit fills): "
             f"${trades['closed_early']['stored_net_pnl_usd']} → "
             f"**realized incl. closed ${trades['realized_net_incl_closed_usd']}** "
             f"on settled+closed cost (demo bankroll baseline $1,000; "
             f"ROI on settled cost only above).")
    L.append(f"- Still-active executed positions MTM at fetched bid (net of "
             f"entry+exit taker fees, as if exited at the bid now): "
             f"**${trades['active_mtm_net_usd']}** across "
             f"{trades['active_n']} trades. Resting trades are excluded from "
             "settled/MTM totals until a fill is confirmed.")
    L.append("")
    L.append("| # | Ticker | Side | Ctr | Entry | Units | Kind | Won | Gross $ | Fees $ | Net $ | Note |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for t in trades["trades"]:
        note = ""
        if t["kind"] == "closed_early" and "hold_to_settlement_net_usd" in t:
            note = (f"hold-to-settlement would net "
                    f"${t['hold_to_settlement_net_usd']} (exit penalty "
                    f"${t.get('exit_penalty_usd')})")
        elif t["kind"] == "active_executed":
            note = f"bid {t.get('exit_bid')}, MTM net ${t.get('mtm_net_usd')}"
        elif t["kind"].startswith("resting"):
            note = "fill status unverified in DB"
        L.append(f"| {t['trade_id']} | {t['ticker']} | {t['side']} | {t['contracts']} | "
                 f"{t['entry_price']} | {t['units']} | {t['kind']} | "
                 f"{t.get('won', '')} | {t.get('gross_pnl_usd', '')} | "
                 f"{t.get('fees_usd', '')} | {t.get('net_pnl_usd', '')} | {note} |")
    L.append("")
    L.append("Exit-discipline counterfactual: the two % -stop/thesis exits (trades 1–2) "
             "both closed before settlement; `Note` shows hold-to-settlement net so the "
             "cost/benefit of early exits is measured, not assumed (n=2 — directional "
             "only).")
    L.append("")
    cal = signals["calibration_deduped"]
    cal_all = signals["calibration_all"]
    L.append("## 2. Signal calibration vs actual outcomes")
    L.append("")
    L.append(f"- Signals with a known leg outcome: {signals['n_all_signals_with_outcome']} "
             f"logged; {signals['n_deduped_latest_per_ticker']} latest-per-ticker "
             "(slate cycles re-log the same leg — deduped is the honest denominator).")
    L.append(f"- Deduped: model Brier {cal['model_brier']} vs market Brier "
             f"{cal['market_brier']}; log-loss {cal['model_logloss']} vs "
             f"{cal['market_logloss']}; model directional accuracy "
             f"{cal['model_accuracy']}; mean realized EV/contract at ask "
             f"${cal['mean_realized_ev']}.")
    L.append(f"- All-signals view: model Brier {cal_all['model_brier']} vs market "
             f"{cal_all['market_brier']} (n={cal_all['n']}).")
    if signals["reliability_bins_deduped"]:
        L.append("")
        L.append("| Model-prob bin | n | Mean model p | Actual rate |")
        L.append("|---|---|---|---|")
        for k, b in signals["reliability_bins_deduped"].items():
            L.append(f"| {k} | {b['n']} | {b['mean_model_prob']} | {b['actual_rate']} |")
    L.append("")
    L.append("## 3. Validation-gate ablation on realized outcomes")
    L.append("")
    L.append("Same settled legs, realized EV = actual(0/1) − ask paid, grouped by the "
             "gates that were logged at decision time. Small-n: treat as hypothesis "
             "generation, not proof. All logged signals are used (not latest-per-ticker): "
             "the slate re-evaluates legs each cycle and later cycles often REJECTed "
             "legs that early cycles had BET — latest-only would erase the executed "
             "bets. Duplicate cycle evaluations of the same leg are not independent "
             "samples; counts are logged-signal counts, stated plainly.")
    L.append("")
    L.append("### By gates passed (all logged signals with known outcomes)")
    L.append("")
    L.append("| Gates | n | Win rate | Mean realized EV | Sum realized EV | Mean model EV |")
    L.append("|---|---|---|---|---|---|")
    for k, g in signals["by_gates_passed_all"].items():
        L.append(f"| {k}/10 | {g['n']} | {g['win_rate']} | {g['mean_realized_ev']} | "
                 f"{g['sum_realized_ev']} | {g['mean_model_ev']} |")
    L.append("")
    L.append("### By decision (all logged signals)")
    L.append("")
    L.append("| Decision | n | Win rate | Mean realized EV | Sum realized EV |")
    L.append("|---|---|---|---|---|")
    for k, g in signals["by_decision_all"].items():
        L.append(f"| {k} | {g['n']} | {g['win_rate']} | {g['mean_realized_ev']} | "
                 f"{g['sum_realized_ev']} |")
    L.append("")
    L.append("### Cost of each failed gate (signals failing that gate)")
    L.append("")
    L.append("| Failed gate | n | Win rate | Mean realized EV |")
    L.append("|---|---|---|---|")
    for k, g in signals["by_failed_gate_all"].items():
        L.append(f"| {k.replace('failed_', '')} | {g['n']} | {g['win_rate']} | "
                 f"{g['mean_realized_ev']} |")
    L.append("")
    L.append("## 4. Strategy leaderboard (realized, this snapshot)")
    L.append("")
    L.append("| Strategy | Settled signals | BET signals | BET win rate | BET mean realized EV | Realized trade net $ |")
    L.append("|---|---|---|---|---|---|")
    for r in leaderboard:
        def _c(v):
            return "" if v is None else v
        L.append(f"| {r['strategy_id']} | {r['settled_signals_deduped_n']} | "
                 f"{r['settled_bet_signals_n']} | {_c(r['bet_win_rate'])} | "
                 f"{_c(r['bet_mean_realized_ev_per_contract'])} | "
                 f"{r['realized_trade_net_pnl_usd']} |")
    L.append("")
    L.append("Strategies with no finalized leg yet (all their trades still active) "
             "show 0 settled signals; their live MTM is in §1. The model-implied "
             "gate-configuration tournament (432 configs, walk-forward halves) was "
             "also regenerated this session: "
             "`reports/STRATEGY_LEADERBOARD__shd41d9813.md` — emitting config "
             "`k>=8/10 hard[provenance+risk_limits] EV>=0.03` admits 8 counterfactual "
             "bets with stable halves; its ROI is model-implied (tournament header's "
             "settled_n counter reads the DB, which this session deliberately did not "
             "mutate), while §3 above is the realized-outcome counterpart. Prior "
             "independent session sh726d6842's settlement bridge reached the same "
             "3W/4L conclusion on these trades (net +$3.77 on its fee treatment).")
    L.append("")
    L.append("## 5. Time-vs-price on settled legs")
    L.append("")
    L.append(f"- Stored ticks on settled legs: {tp['total_ticks_on_settled_legs']}; "
             f"$0.10+ move alerts on those legs: {tp['total_move_alerts_on_settled_legs']}, "
             f"of which toward the eventual winner: {tp['moves_toward_winner']}.")
    L.append("- Per-leg first/last stored mid and tick counts are in the JSON payload. "
             "Move alerts include empty-book artifacts from first ticks (mid 0.065→0.50 "
             f"class), so the {tp['moves_toward_winner']}/"
             f"{tp['total_move_alerts_on_settled_legs']} toward-winner share is "
             "directional only. "
             "Tick coverage is pre-game REST polling (the 15-min collector); in-game "
             "WS ticks are not in this DB, so 'price converges to outcome by close' "
             "cannot be tested here — flagged, not faked.")
    L.append("")
    L.append("## 6. Universe & injury audit (honest nulls)")
    L.append("")
    L.append(f"- Kalshi demo markets stored: {audit['markets_total_kalshi_demo']} "
             f"across {len(audit['markets_by_category'])} categories; empty-book rows "
             f"{audit['empty_book_markets']} ({audit['empty_book_share']}). Stored ticks: "
             f"{audit['ticks_total']} on {audit['ticks_distinct_tickers']} tickers; move "
             f"alerts {audit['move_alerts_total']}; signals {audit['signals_total']}; "
             f"trades {audit['trades_total']} (settled in DB: 0 — see §1 for implied).")
    L.append(f"- Injuries table sources: {audit['injuries_by_source']} — i.e. **no real "
             "injury rows linked to traded games**; simulations exist only for seed "
             f"games ({audit['simulations_nonseed_games']} non-seed sim rows), so the "
             "injury→minutes→win-probability hypothesis remains untested on real data "
             "until official injury ingest lands in the live cycle.")
    L.append("")
    L.append("## 7. Lessons & next hypotheses (frozen for the next test)")
    L.append("")
    L.append("1. **Host routing is now a hard gate for data freshness**: any future "
             "410/`read_endpoint_moved` in Actions must page the runbook, not silently "
             "freeze settlement. The auth-check-first v4 workflow already surfaces it.")
    L.append("2. **Settlement lag destroys ROI measurement**: trades sat 'executed' for "
             "days after finalization. Next live cycle should ingest resolutions via "
             "the read host and run the dry-run planner; flipping "
             "`settle_from_kalshi_resolutions` remains an owner decision, but the "
             "planner output (§1 equivalent) must be reviewed every cycle.")
    _g = signals["by_gates_passed_all"]
    def _gev(k):
        return _g.get(str(k), {}).get("mean_realized_ev")
    def _gn(k):
        return _g.get(str(k), {}).get("n", 0)
    _ee = signals["by_failed_gate_all"].get("EDGE_EV", {})
    _cal_d, _cal_a = signals["calibration_deduped"], signals["calibration_all"]
    L.append(f"3. **Gate-count ROI is now testable on realized legs** (§3): ≥8/10-gate "
             f"signals realized EV { _gev(8) } (8/10, n={_gn(8)}) and "
             f"{_gev(9)} (9/10, n={_gn(9)}) per contract; 7/10 realized "
             f"{_gev(7)} (n={_gn(7)}) and 6/10 {_gev(6)} (n={_gn(6)}); signals "
             f"failing EDGE_EV realized {_ee.get('mean_realized_ev')} "
             f"(n={_ee.get('n')}, win rate {_ee.get('win_rate')}). Frozen candidate "
             f"for the next test (no cherry-picking per cycle): keep ≥8/10 with "
             f"EDGE_EV/EDGE_VS_MARKET hard and the 1-unit tier ladder unchanged; "
             f"re-judge only after ≥30 newly settled signals. Model Brier vs market "
             f"Brier on this snapshot: {_cal_d['model_brier']} vs "
             f"{_cal_d['market_brier']} (deduped), {_cal_a['model_brier']} vs "
             f"{_cal_a['market_brier']} (all-signals) — directionally favorable but "
             f"reliability bins are small-n; calibration improvement is a hypothesis, "
             f"not a result.")
    L.append("4. **Early-exit counterfactuals** (§1) must accumulate n≥20 before exit "
             "thresholds change.")
    L.append("5. **Injury hypothesis still has zero real-data n.** Prioritize official "
             "injury ingest (NBA) + ESPN/multi-league finals linkage in Actions; "
             "sandbox egress to those hosts is blocked, Actions is the collector.")
    L.append("")
    L.append(f"_Generated by `savehumanity/kalshi4_research__shd41d9813.py` "
             f"({SESSION_DATE}). Machine-readable payload: "
             "`data/kalshi4_0_research__shd41d9813.json`; leaderboard CSV: "
             "`data/kalshi4_0_strategy_leaderboard__shd41d9813.csv`._")
    return "\n".join(L) + "\n", payload, leaderboard


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--snapshot", default=f"data/kalshi4_0_snapshot__{SESSION}.json")
    ap.add_argument("--out-md", default=None)
    ap.add_argument("--out-json", default=None)
    ap.add_argument("--out-csv", default=None)
    args = ap.parse_args(argv)
    snapshot = load_snapshot(args.snapshot)
    md, payload, leaderboard = build_report(args.db, snapshot)
    if args.out_md:
        Path(args.out_md).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out_md).write_text(md, encoding="utf-8")
    if args.out_json:
        Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out_json).write_text(
            json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n",
            encoding="utf-8")
    if args.out_csv:
        Path(args.out_csv).parent.mkdir(parents=True, exist_ok=True)
        with open(args.out_csv, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(leaderboard[0].keys()))
            w.writeheader()
            w.writerows(leaderboard)
    print(md.splitlines()[0])
    print(f"settled_executed={payload['trades']['settled_executed']}")
    print(f"realized_incl_closed={payload['trades']['realized_net_incl_closed_usd']} "
          f"active_mtm_net={payload['trades']['active_mtm_net_usd']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

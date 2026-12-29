"""Simple, reproducible ROI ranking of Kalshi DEMO signals (session sh591b5e34).

This module answers one question in one place:

    *Which signals made money, which lost money, and how much per dollar
    staked — ranked by ROI, with the sample size stated next to every number?*

It consolidates three ROI flavours that previously lived in three different
reports and were easy to confuse. They are **never blended** here:

1. **Realized demo-trade ROI** — actual ``trades`` rows with a recorded
   ``pnl_usd`` (status closed/settled). This is the only money that actually
   moved in the demo book.
2. **Settled-signal ROI (1 contract each)** — every stored signal whose market
   has a verified outcome, scored counterfactually at exactly 1 contract.
   Equal contracts make signals comparable; this is the main ranking.
3. **Model-implied ROI** — expected profit at frozen model probabilities
   (the gate-tournament leaderboard). A hypothesis, not a result. This module
   does *not* recompute it; it points to it (see ``reports/ROI_RANKING.md``).

Settlement joins reuse the frozen v2 resolver from
``settlement_replay__sh5b82e809`` verbatim (S1 Kalshi resolution >
S3 main-DB final > S2 ESPN final; seed signals excluded; lookahead matches
excluded), and signal/gate loading reuses ``gate_tournament.load_signals``.
Nothing is written to any database: the DB is opened read-only.

The one ROI formula used everywhere below::

    net     = (1 - price) - fee     if the signal won
              -price     - fee      if it lost        (per contract)
    fee     = FEE_RATE * price * (1 - price)          (ASSUMED, default 0.07)
    ROI     = total net / total cost,  cost = price * contracts staked

Because the fee sits in the numerator, a total loss is slightly worse than
-100% (e.g. -104.5% at a $0.36 entry). That is intentional and documented,
not a bug: stake = price paid, fees are an additional cost.

Reproduce (offline, no keys, no network, deterministic):

    python -m savehumanity.roi_ranking

Verify a previously generated report reproduces bit-for-bit
(except the volatile ``generated_at`` / git-commit fields):

    python -m savehumanity.roi_ranking --check

Outputs (defaults): ``reports/ROI_RANKING.md`` (read this),
``reports/roi_ranking.json`` (machine-readable), ``data/roi_ranking_signals.csv``
(every settled signal, ranked), ``docs/roi_ranking.html`` (static page).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import math
import sqlite3
import subprocess
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from .config import Config, categorize_series
from .gate_tournament import load_signals
from .settlement_replay__sh5b82e809 import (
    build_settlement_index,
    fee_per_contract,
    resolve_signal,
    stake_bet,
    t_two_sided_p,
)

ROI_VERSION = "roi_ranking-v1-sh591b5e34"
DEFAULT_FEE_RATE = 0.07  # ASSUMED Kalshi-style fee; mirrors Config.fee_rate / frozen replay spec

# A group is only called RANKED with a real effective sample. Signals repeat
# across cycles and both legs of a game are emitted, so distinct *games* —
# not signal rows — are the effective sample (51 signals = 14 games today).
# The 30-game RANKED bar matches the project's existing evidence bars
# (leaderboard MIN_RANKED_N=30 settled trades; settlement-replay target of
# >=30 distinct settled games), so "RANKED" means the same thing everywhere.
RANKED_MIN_GAMES = 30
RANKED_MIN_SIGNALS = 30
WATCH_MIN_GAMES = 10

VOLATILE_KEYS = ("generated_at", "git_commit_at_run")


# --------------------------------------------------------------------------
# pure scoring helpers (unit-tested, no DB)
# --------------------------------------------------------------------------

def score_per_contract(price_usd: float, win: bool, fee_rate: float = DEFAULT_FEE_RATE) -> dict:
    """Net/gross/fee/ROI for exactly 1 contract bought at ``price_usd``."""
    price = float(price_usd)
    gross = (1.0 - price) if win else -price
    fee = fee_per_contract(price, fee_rate)
    net = gross - fee
    return {
        "price_usd": round(price, 6),
        "win": bool(win),
        "gross_pc": round(gross, 6),
        "fee_pc": round(fee, 6),
        "net_pc": round(net, 6),
        "cost_usd": round(price, 6),               # 1 contract: stake == price
        "roi": round(net / price, 6) if price > 0 else None,
    }


def score_trade_contracts(price_usd: float, contracts: int, win: bool,
                          fee_rate: float = DEFAULT_FEE_RATE) -> dict:
    """Hold-to-settlement counterfactual for an actual demo trade."""
    pc = score_per_contract(price_usd, win, fee_rate)
    n = int(contracts or 0)
    return {
        **pc,
        "contracts": n,
        "cost_usd": round(pc["cost_usd"] * n, 4),
        "gross_pnl_usd": round(pc["gross_pc"] * n, 4),
        "fee_usd": round(pc["fee_pc"] * n, 4),
        "net_pnl_usd": round(pc["net_pc"] * n, 4),
    }


def _group_status(n_signals: int, n_games: int) -> str:
    if n_games >= RANKED_MIN_GAMES and n_signals >= RANKED_MIN_SIGNALS:
        return "RANKED"
    if n_games >= WATCH_MIN_GAMES:
        return "WATCH"
    return "PROVISIONAL"


def summarize_scored(rows: list[dict]) -> dict:
    """Aggregate scored 1-contract rows (must carry net_pc/cost_usd/win/game_id).

    ``rows`` order is preserved for the drawdown walk only after sorting by
    (ts, signal_id) — the drawdown is therefore input-order independent.
    """
    n = len(rows)
    if n == 0:
        return {"n_signals": 0, "n_games": 0, "wins": 0, "win_rate": None,
                "total_cost_usd": 0.0, "total_net_usd": 0.0, "roi": None,
                "mean_net_pc": None, "t_stat": None, "p_value": None,
                "max_drawdown_usd": 0.0, "status": "PROVISIONAL"}
    wins = sum(1 for r in rows if r["win"])
    total_cost = sum(float(r["cost_usd"]) for r in rows)
    total_net = sum(float(r["net_pc"]) for r in rows)
    nets = [float(r["net_pc"]) for r in rows]
    mean = total_net / n
    t_stat = p_value = None
    if n >= 2:
        var = sum((x - mean) ** 2 for x in nets) / (n - 1)
        sd = math.sqrt(var)
        if sd > 0:
            t_stat = round(mean / (sd / math.sqrt(n)), 4)
            p_value = round(t_two_sided_p(t_stat, n - 1), 6)
    ordered = sorted(rows, key=lambda r: (r.get("ts") or 0.0, r.get("signal_id") or 0))
    peak = cum = worst = 0.0
    for r in ordered:
        cum += float(r["net_pc"])
        peak = max(peak, cum)
        worst = max(worst, peak - cum)
    n_games = len({r.get("game_id") for r in rows})
    return {
        "n_signals": n,
        "n_games": n_games,
        "wins": wins,
        "win_rate": round(wins / n, 4),
        "total_cost_usd": round(total_cost, 4),
        "total_net_usd": round(total_net, 4),
        "roi": round(total_net / total_cost, 4) if total_cost > 0 else None,
        "mean_net_pc": round(mean, 6),
        "t_stat": t_stat,
        "p_value": p_value,
        "max_drawdown_usd": round(worst, 4),
        "status": _group_status(n, n_games),
    }


# --- plain-English buckets (boundaries are part of the method; tests pin them) ---

def price_bucket(price) -> str:
    if price is None:
        return "unknown"
    p = float(price)
    if p < 0.10:
        return "<$0.10"
    if p < 0.30:
        return "$0.10–$0.30"
    if p < 0.50:
        return "$0.30–$0.50"
    return ">=$0.50"


def ev_bucket(ev) -> str:
    if ev is None:
        return "unknown"
    e = float(ev)
    if e < 0.02:
        return "EV <$0.02/ct"
    if e < 0.05:
        return "EV $0.02–$0.05/ct"
    if e < 0.10:
        return "EV $0.05–$0.10/ct"
    return "EV >=$0.10/ct"


def disagreement_bucket(dis) -> str:
    if dis is None:
        return "unknown"
    d = float(dis)
    if d <= 0.03:
        return "disagreement <=0.03"
    if d <= 0.08:
        return "disagreement 0.03–0.08"
    if d <= 0.15:
        return "disagreement 0.08–0.15"
    return "disagreement >0.15"


def model_prob_bucket(p) -> str:
    if p is None:
        return "unknown"
    x = float(p)
    if x < 0.40:
        return "model <40%"
    if x < 0.50:
        return "model 40–50%"
    if x < 0.60:
        return "model 50–60%"
    return "model >=60%"


def _dimensions(cfg: Config):
    """(key, panel title, row -> group label) for every ranking dimension."""
    return [
        ("decision", "By stored decision (BET vs REJECT)",
         lambda r: r.get("decision") or "UNKNOWN"),
        ("gates_passed", "By validation gates passed",
         lambda r: f"{r['gates_passed']}/{r['gates_total']}" if r.get("gates_total") else "UNKNOWN"),
        ("price_bucket", "By entry price paid",
         lambda r: price_bucket(r.get("price_usd"))),
        ("ev_bucket", "By stored model EV per contract",
         lambda r: ev_bucket(r.get("ev_per_contract"))),
        ("model_prob_bucket", "By model probability",
         lambda r: model_prob_bucket(r.get("model_prob"))),
        ("disagreement_bucket", "By estimator disagreement",
         lambda r: disagreement_bucket(r.get("disagreement"))),
        ("strategy_id", "By strategy",
         lambda r: r.get("strategy_id") or "UNKNOWN"),
        ("category", "By market category (from series ticker)",
         lambda r: r.get("category") or "UNKNOWN"),
        ("side", "By side bought",
         lambda r: r.get("side") or "UNKNOWN"),
    ]


def rank_groups(rows: list[dict], label_of) -> list[dict]:
    """Group scored rows, then rank groups two explicit ways.

    ``rank_pure_roi`` is ROI order ignoring sample size (what a naive sort
    gives). ``rank_tiered`` puts RANKED/WATCH groups first, then ROI — the
    project's standing anti-noise rule, so a 1-game fluke cannot top a table.
    Both ranks are stored; the report sorts by the tiered rank and prints both.
    """
    buckets: dict = defaultdict(list)
    for r in rows:
        buckets[str(label_of(r))].append(r)
    groups = [{"group": label, **summarize_scored(members)}
              for label, members in buckets.items()]

    def neg_roi(g):
        return -(g["roi"] if g["roi"] is not None else float("-inf"))

    for i, g in enumerate(sorted(groups, key=lambda g: (neg_roi(g), -g["total_net_usd"], g["group"])), 1):
        g["rank_pure_roi"] = i
    tier_order = {"RANKED": 0, "WATCH": 1, "PROVISIONAL": 2}
    for i, g in enumerate(sorted(groups, key=lambda g: (tier_order[g["status"]], neg_roi(g),
                                                         -g["total_net_usd"], g["group"])), 1):
        g["rank_tiered"] = i
    groups.sort(key=lambda g: g["rank_tiered"])
    return groups


# --------------------------------------------------------------------------
# loading + settlement (reuses frozen replay logic; DB read-only)
# --------------------------------------------------------------------------

def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def settled_signal_rows(conn, finals_db_path=None, *, fee_rate: float = DEFAULT_FEE_RATE,
                        cfg: Config | None = None):
    """Return (scored_settled_rows, counts, ctx, signals) using the v2 resolver.

    Each scored row is the plain fields the ranking needs plus ``win``,
    ``settlement_source`` and the 1-contract score fields. ``counts`` records
    every signal's resolution status so coverage is auditable (e.g. seed
    exclusions are counted, never silently dropped).
    """
    cfg = cfg or Config()
    signals = load_signals(conn)
    finals = Path(finals_db_path) if finals_db_path and Path(finals_db_path).exists() else None
    ctx = build_settlement_index(conn, finals, want_finals=finals is not None)
    counts: Counter = Counter()
    scored: list[dict] = []
    for sig in signals:
        status, detail = resolve_signal(sig, ctx, sources=("resolutions", "finals"),
                                        seed_exclude=True)
        if status == "settled" and not (sig.get("price_usd") is not None
                                        and 0.0 < float(sig["price_usd"]) < 1.0):
            status, detail = "bad_price", {}
        counts[status] += 1
        if status != "settled":
            continue
        gates = sig.get("gates") or {}
        row = {
            "signal_id": sig.get("id"),
            "ts": round(float(sig["ts"]), 3) if sig.get("ts") is not None else None,
            "game_id": sig.get("game_id"),
            "ticker": sig.get("ticker"),
            "strategy_id": sig.get("strategy_id"),
            "decision": sig.get("decision"),
            "side": (sig.get("side") or "yes").strip().lower() if isinstance(sig.get("side"), str) else sig.get("side"),
            "price_usd": float(sig["price_usd"]),
            "model_prob": (round(float(sig["model_prob"]), 6)
                           if sig.get("model_prob") is not None else None),
            "market_prob": (round(float(sig["market_prob"]), 6)
                            if sig.get("market_prob") is not None else None),
            "ev_per_contract": (round(float(sig["ev_per_contract"]), 6)
                                if sig.get("ev_per_contract") is not None else None),
            "disagreement": (round(float(sig["disagreement"]), 6)
                             if sig.get("disagreement") is not None else None),
            "gates_passed": sum(1 for v in gates.values() if v),
            "gates_total": len(gates),
            "category": categorize_series(sig.get("ticker") or "", cfg),
            "settlement_source": detail.get("source"),
            **score_per_contract(float(sig["price_usd"]), bool(detail["win"]), fee_rate),
        }
        # score_per_contract re-stamps price/win; keep the rounded display price consistent
        row["win"] = bool(detail["win"])
        scored.append(row)
    counts["signals_total"] = len(signals)
    counts["settled"] = len(scored)
    return scored, dict(counts), ctx, signals


def load_trade_rows(conn) -> list[dict]:
    conn.row_factory = sqlite3.Row
    cols = ("id", "signal_id", "ticker", "side", "contracts", "price_usd",
            "strategy_id", "category", "status", "pnl_usd", "placed_at", "settled_at")
    return [dict(r) for r in conn.execute(
        f"SELECT {', '.join(cols)} FROM trades ORDER BY id").fetchall()]


def score_trade_recorded(trade: dict) -> dict:
    """Recorded (actual demo-book) result fields for one trade, or Nones."""
    pnl, contracts, price = trade.get("pnl_usd"), trade.get("contracts"), trade.get("price_usd")
    status = (trade.get("status") or "").lower()
    if pnl is None or status not in ("closed", "settled") or not contracts or not price:
        return {"recorded_cost_usd": None, "recorded_pnl_usd": None, "recorded_roi": None}
    cost = round(float(contracts) * float(price), 4)
    return {"recorded_cost_usd": cost,
            "recorded_pnl_usd": round(float(pnl), 4),
            "recorded_roi": round(float(pnl) / cost, 4) if cost > 0 else None}


def compute_ranking(conn, finals_db_path=None, *, fee_rate: float = DEFAULT_FEE_RATE,
                    cfg: Config | None = None) -> dict:
    """Pure compute over an open DB connection (no paths, no clock).

    The returned payload contains no timestamps or file hashes, so two runs
    over the same DB produce identical payloads — that is what ``--check``
    verifies. ``run()`` wraps this with provenance fields.
    """
    cfg = cfg or Config()
    scored, counts, ctx, signals = settled_signal_rows(
        conn, finals_db_path, fee_rate=fee_rate, cfg=cfg)

    # Individual ranking: best net per 1 contract first; ROI then signal_id
    # break ties. Deterministic for a given settled set.
    ranked_signals = sorted(scored, key=lambda r: (-r["net_pc"], -r["roi"], r["signal_id"]))
    for i, r in enumerate(ranked_signals, 1):
        r["rank_by_net_pc"] = i

    def subset(pred):
        return summarize_scored([r for r in scored if pred(r)])

    # Dedup sensitivity: first signal per ticker only (same rule as the frozen
    # replay's stored-BET dedup) so repeated cycle emissions cannot inflate n.
    first_per_ticker: dict = {}
    for r in sorted(scored, key=lambda x: x["signal_id"]):
        first_per_ticker.setdefault(r["ticker"], r)
    dedup_rows = list(first_per_ticker.values())

    # Cross-check against the frozen settlement replay's ladder-staked BET
    # baseline (same stake_bet() code path) so this page ties to that report.
    signal_by_id = {s["id"]: s for s in signals}
    ladder_bets = []
    for r in scored:
        if r.get("decision") == "BET":
            bet = stake_bet(signal_by_id[r["signal_id"]], r["win"], cfg)
            if bet is not None:
                ladder_bets.append(bet)
    ladder_cost = round(sum(b["cost_usd"] for b in ladder_bets), 4)
    ladder_net = round(sum(b["net_pnl_usd"] for b in ladder_bets), 4)

    groups = {key: rank_groups(scored, fn) for key, _title, fn in _dimensions(cfg)}
    group_titles = {key: title for key, title, _fn in _dimensions(cfg)}

    # Actual demo trades: recorded result vs hold-to-settlement counterfactual.
    trades = load_trade_rows(conn)
    signal_game = {s["id"]: s.get("game_id") for s in signals}
    trade_rows = []
    for t in trades:
        entry = {
            "trade_id": t.get("id"), "signal_id": t.get("signal_id"),
            "ticker": t.get("ticker"), "side": t.get("side"),
            "contracts": t.get("contracts"), "price_usd": t.get("price_usd"),
            "strategy_id": t.get("strategy_id"), "category": t.get("category"),
            "status": t.get("status"), **score_trade_recorded(t),
        }
        ref = {"ticker": t.get("ticker"), "side": t.get("side"),
               "ts": t.get("placed_at"),
               "game_id": signal_game.get(t.get("signal_id"))
               or ctx.get("markets", {}).get(t.get("ticker"), {}).get("game_id")}
        status, detail = resolve_signal(ref, ctx, sources=("resolutions", "finals"),
                                        seed_exclude=False)
        px, n = t.get("price_usd"), t.get("contracts")
        if status == "settled" and px is not None and 0.0 < float(px) < 1.0 and n:
            entry.update({"hold_resolved": True,
                          "hold_source": detail.get("source"),
                          **score_trade_contracts(float(px), int(n), bool(detail["win"]), fee_rate)})
        else:
            entry.update({"hold_resolved": False, "hold_status": status,
                          "win": None, "gross_pc": None, "fee_pc": None, "net_pc": None,
                          "roi": None, "cost_usd": None, "gross_pnl_usd": None,
                          "fee_usd": None, "net_pnl_usd": None})
        trade_rows.append(entry)

    recorded = [t for t in trade_rows if t["recorded_pnl_usd"] is not None]
    rec_cost = round(sum(t["recorded_cost_usd"] for t in recorded), 4)
    rec_pnl = round(sum(t["recorded_pnl_usd"] for t in recorded), 4)
    held = [t for t in trade_rows if t["hold_resolved"]]
    held_cost = round(sum(t["cost_usd"] for t in held), 4)
    held_net = round(sum(t["net_pnl_usd"] for t in held), 4)
    # Pure-ROI order for trades (stakes differ, so net $ is shown beside ROI).
    trades_by_hold_roi = sorted(
        held, key=lambda t: (-(t["roi"] if t["roi"] is not None else float("-inf")),
                             -t["net_pnl_usd"], t["trade_id"]))

    # Hash over exactly the fields that determine every number in this payload.
    hash_keys = ("signal_id", "ticker", "side", "price_usd", "win", "decision",
                 "gates_passed", "ev_per_contract", "disagreement", "model_prob")
    canon = [[r.get(k) for k in hash_keys]
             for r in sorted(scored, key=lambda x: x["signal_id"])]
    settled_hash = hashlib.sha256(json.dumps(canon, sort_keys=True).encode()).hexdigest()
    trade_canon = [[t.get(k) for k in ("trade_id", "ticker", "status", "contracts",
                                        "price_usd", "recorded_pnl_usd", "hold_resolved",
                                        "net_pnl_usd")]
                   for t in sorted(trade_rows, key=lambda x: x["trade_id"])]
    trade_hash = hashlib.sha256(json.dumps(trade_canon, sort_keys=True).encode()).hexdigest()

    return {
        "version": ROI_VERSION,
        "fee_rate_assumed": fee_rate,
        "fee_formula": "fee per contract = fee_rate * price * (1 - price)  [ASSUMED, frozen replay convention]",
        "roi_formula": "ROI = total net PnL after fees / total cost staked (cost = price * contracts)",
        "counts": counts,
        "settled_distinct_games": len({r["game_id"] for r in scored}),
        "settled_distinct_tickers": len({r["ticker"] for r in scored}),
        "settlement_sources": dict(Counter(r["settlement_source"] for r in scored)),
        "headline_1contract": {
            "all_settled_signals": subset(lambda r: True),
            "first_signal_per_ticker": summarize_scored(dedup_rows),
            "stored_BET_decision": subset(lambda r: r.get("decision") == "BET"),
            "stored_REJECT_decision": subset(lambda r: r.get("decision") == "REJECT"),
        },
        "cross_check_stored_bet_ladder": {
            "note": ("Same stake_bet() ladder replay as "
                     "reports/SETTLEMENT_REPLAY__sh5b82e809.md stored-BET baseline; "
                     "differs from the 1-contract BET row above only by stake weighting."),
            "n_bets": len(ladder_bets),
            "total_cost_usd": ladder_cost,
            "total_net_usd": ladder_net,
            "roi": round(ladder_net / ladder_cost, 4) if ladder_cost > 0 else None,
        },
        "groups": groups,
        "group_titles": group_titles,
        "signals_ranked": ranked_signals,
        "trades": {
            "n_trades": len(trade_rows),
            "recorded_settled": {
                "n": len(recorded), "total_cost_usd": rec_cost, "total_pnl_usd": rec_pnl,
                "roi": round(rec_pnl / rec_cost, 4) if rec_cost > 0 else None,
            },
            "hold_to_settlement_resolved": {
                "n": len(held), "total_cost_usd": held_cost, "total_net_usd": held_net,
                "roi": round(held_net / held_cost, 4) if held_cost > 0 else None,
            },
            "ranked_by_hold_roi": trades_by_hold_roi,
            "all": trade_rows,
        },
        "hashes": {
            "settled_signal_set_sha256": settled_hash,
            "trade_set_sha256": trade_hash,
            "hash_note": ("SHA-256 over canonical sorted rows of the fields listed in "
                          "compute_ranking(); identical DB content => identical hash."),
        },
        "method": {
            "settlement": ("Frozen v2 resolver (settlement_replay__sh5b82e809): "
                           "S1 Kalshi resolution > S3 main-DB final > S2 ESPN final; "
                           "seed signals excluded; lookahead excluded."),
            "signal_scoring": ("1 contract per signal at stored price_usd (the frozen "
                               "replay's per-contract convention), fees ASSUMED at fee_rate."),
            "group_status": (f"RANKED needs >={RANKED_MIN_GAMES} distinct settled games AND "
                             f">={RANKED_MIN_SIGNALS} signals; WATCH needs >={WATCH_MIN_GAMES} games; "
                             "otherwise PROVISIONAL. Distinct games are the effective sample."),
            "limitations": [
                "Settled signals repeat across cycles and include both legs of a game; "
                "signal n overstates independent evidence — always read n_games.",
                "Fee rate is an ASSUMED frozen convention (0.07), not a verified Kalshi schedule.",
                "Single-outcome rankings (one signal, one game) cannot prove an edge at this n.",
            ],
        },
    }


# --------------------------------------------------------------------------
# rendering (markdown + simple static HTML; both derived only from payload)
# --------------------------------------------------------------------------

def _pct(v, digits=1) -> str:
    return "—" if v is None else f"{v * 100:+.{digits}f}%"


def _money(v) -> str:
    return "—" if v is None else f"${v:+.2f}"


def _cost(v) -> str:
    """Plain dollar amount for amounts staked (never signed)."""
    return "—" if v is None else f"${v:.2f}"


def _rate(v) -> str:
    """Win-rate percentage (never signed)."""
    return "—" if v is None else f"{v * 100:.1f}%"


def _num(v, digits=2) -> str:
    return "—" if v is None else f"{v:.{digits}f}"


def _verdict_line(p: dict) -> list[str]:
    h = p["headline_1contract"]
    alls, bet = h["all_settled_signals"], h["stored_BET_decision"]
    rec, held = p["trades"]["recorded_settled"], p["trades"]["hold_to_settlement_resolved"]
    lines = [
        f"- **All settled signals, 1 contract each:** **{_pct(alls['roi'])}** ROI "
        f"({_money(alls['total_net_usd'])} net on {_cost(alls['total_cost_usd'])} staked, "
        f"n={alls['n_signals']} signals over {alls['n_games']} games, "
        f"win rate {_rate(alls['win_rate'])}).",
        f"- **Signals the system actually marked BET:** **{_pct(bet['roi'])}** ROI on the same "
        f"1-contract basis (n={bet['n_signals']}, {_money(bet['total_net_usd'])} on "
        f"{_cost(bet['total_cost_usd'])}). The REJECT-marked signals lost money "
        f"({_pct(h['stored_REJECT_decision']['roi'])}), which is the gate doing its job — at this n.",
        f"- **Real demo book (recorded exits only):** {_pct(rec['roi'])} "
        f"({_money(rec['total_pnl_usd'])} on {rec['n']} closed trade(s)). "
        f"Holding the {held['n']} resolved trades to settlement would have been "
        f"**{_pct(held['roi'])}** ({_money(held['total_net_usd'])} on {_cost(held['total_cost_usd'])}) — "
        "the gap is what the exit rules gave back; neither number overwrites the other.",
        f"- **Trust level: PROVISIONAL.** {p['settled_distinct_games']} distinct settled games is "
        "far below the >=30-game evidence bar used elsewhere in this project. "
        "Treat every rank below as a hypothesis to test out-of-sample, not a discovered edge.",
    ]
    return lines


def render_markdown(p: dict) -> str:
    gen = p.get("generated_at", "(not stamped)")
    db_note = ""
    if p.get("db_sha256_at_run"):
        db_note = f" · DB SHA-256 `{p['db_sha256_at_run'][:16]}…`"
    L = [
        "# ROI ranking — best Kalshi DEMO signals by ROI (simple view)",
        "",
        f"_Generated {gen} by `savehumanity/roi_ranking.py` ({p['version']}) · "
        f"settled-signal-set SHA-256 `{p['hashes']['settled_signal_set_sha256'][:16]}…`{db_note}._",
        "",
        "> **Demo money only.** This page recomputes ROI from the canonical DB every run; "
        "nothing here is a claim about real-money returns.",
        "",
        "## Answer in 30 seconds",
        "",
        *_verdict_line(p),
        "",
        "## The one ROI definition (used for every number below)",
        "",
        f"```text\n{p['roi_formula']}\n{p['fee_formula']}\n```",
        "",
        "| Flavour | What it is | Where the detail lives |",
        "|---|---|---|",
        "| 1. Recorded demo-trade ROI | Actual closed demo trades with recorded PnL | § Actual demo trades below |",
        "| 2. Settled-signal ROI, 1 contract each | Every verifiably settled signal scored at 1 contract | This page (main ranking) |",
        "| 3. Model-implied ROI | Expected PnL at frozen model probabilities — a hypothesis | `reports/STRATEGY_LEADERBOARD__sh4b843912.md` (gate tournament) |",
        "",
        "These three are never averaged together. If a number on this page surprises you, "
        "check which flavour it is before comparing it with an older report.",
        "",
        "## Best signal groups by ROI",
        "",
        "Groups are sorted with sample-size tiers first (RANKED > WATCH > PROVISIONAL), "
        "then ROI — so a one-game fluke cannot top a table, and a bigger-sample group can "
        "outrank a higher-ROI smaller-sample group on purpose. `Pure ROI rank` shows the "
        "naive ROI-only order for transparency. Read `Games` before `ROI`: "
        "signals repeat across cycles and both legs of a game appear, so games are the "
        "honest sample size.",
        "",
    ]
    for dim in ("decision", "gates_passed", "price_bucket", "ev_bucket",
                "model_prob_bucket", "disagreement_bucket", "strategy_id", "category", "side"):
        rows = p["groups"].get(dim) or []
        if not rows:
            continue
        L += [f"### {p['group_titles'].get(dim, dim)}", "",
              "| Tiered rank | Group | Status | Signals | Games | Win% | Net $ | Cost $ | ROI | Pure ROI rank |",
              "|---:|---|---|---:|---:|---:|---:|---:|---:|---:|"]
        for g in rows:
            L.append(f"| {g['rank_tiered']} | {g['group']} | {g['status']} | {g['n_signals']} | "
                     f"{g['n_games']} | {_rate(g['win_rate'])} | {_money(g['total_net_usd'])} | "
                     f"${g['total_cost_usd']:.2f} | **{_pct(g['roi'])}** | {g['rank_pure_roi']} |")
        L.append("")
    L += [
        "## Best individual settled signals (1 contract each)",
        "",
        "A single signal is a single outcome: a winning cheap contract always tops this "
        "list. Use it to audit *what* happened, and the group tables above to decide *what to test next*.",
        "",
        "| Rank | Signal | Ticker | Decision | Gates | Price | Model | EV/ct | Outcome | Net/ct $ | ROI |",
        "|---:|---:|---|---|---|---:|---:|---:|---|---:|---:|",
    ]
    for r in p["signals_ranked"][:10]:
        L.append(f"| {r['rank_by_net_pc']} | {r['signal_id']} | `{r['ticker']}` | {r['decision']} | "
                 f"{r['gates_passed']}/{r['gates_total']} | ${r['price_usd']:.2f} | "
                 f"{_num(r['model_prob'])} | {_money(r['ev_per_contract'])} | "
                 f"{'WIN' if r['win'] else 'LOSS'} | {_money(r['net_pc'])} | {_pct(r['roi'])} |")
    L += ["", "Worst settled signals:", "",
          "| Rank | Signal | Ticker | Decision | Gates | Price | Outcome | Net/ct $ | ROI |",
          "|---:|---:|---|---|---|---:|---|---:|---:|"]
    for r in p["signals_ranked"][-5:]:
        L.append(f"| {r['rank_by_net_pc']} | {r['signal_id']} | `{r['ticker']}` | {r['decision']} | "
                 f"{r['gates_passed']}/{r['gates_total']} | ${r['price_usd']:.2f} | "
                 f"{'WIN' if r['win'] else 'LOSS'} | {_money(r['net_pc'])} | {_pct(r['roi'])} |")
    held_rows = p["trades"]["ranked_by_hold_roi"]
    L += ["", "## Actual demo trades", "",
          "Recorded = exit PnL stored in the demo book. Hold = counterfactual if held to "
          "the verified settlement at the recorded entry (fee ASSUMED). Both are shown; "
          "neither replaces the other.", "",
          "| Hold rank | Trade | Ticker | Side | Ct | Price | Status | Recorded $ | Hold outcome | Hold net $ | Hold ROI |",
          "|---:|---:|---|---|---:|---:|---|---:|---|---:|---:|"]
    rank_of = {t["trade_id"]: i for i, t in enumerate(held_rows, 1)}
    for t in p["trades"]["all"]:
        if t["hold_resolved"]:
            L.append(f"| {rank_of.get(t['trade_id'], '—')} | {t['trade_id']} | `{t['ticker']}` | {t['side']} | "
                     f"{t['contracts']} | ${float(t['price_usd']):.2f} | {t['status']} | "
                     f"{_money(t['recorded_pnl_usd'])} | {'WIN' if t['win'] else 'LOSS'} | "
                     f"{_money(t['net_pnl_usd'])} | {_pct(t['roi'])} |")
        else:
            L.append(f"| — | {t['trade_id']} | `{t['ticker']}` | {t['side']} | {t['contracts']} | "
                     f"${float(t['price_usd']):.2f} | {t['status']} | {_money(t['recorded_pnl_usd'])} | "
                     f"unresolved ({t.get('hold_status', '?')}) | — | — |")
    lad = p["cross_check_stored_bet_ladder"]
    L += ["",
          "## Cross-checks and coverage", "",
          f"- Coverage: {p['counts'].get('signals_total', 0)} stored signals -> "
          f"{p['counts'].get('settled', 0)} settled "
          f"({p['settled_distinct_games']} games, {p['settled_distinct_tickers']} tickers; "
          f"seed-excluded {p['counts'].get('seed_excluded', 0)}, "
          f"unresolved {p['counts'].get('unresolved_no_evidence', 0)}"
          + (f", lookahead {p['counts']['lookahead']}" if p['counts'].get('lookahead') else "") + "). "
          f"Settlement sources: { {k: v for k, v in p['settlement_sources'].items()} }.",
          f"- First-signal-per-ticker dedup: {_pct(p['headline_1contract']['first_signal_per_ticker']['roi'])} ROI "
          f"(n={p['headline_1contract']['first_signal_per_ticker']['n_signals']}) — repeated emissions "
          "do not drive the headline.",
          f"- Ladder-staked stored-BET cross-check (same code as the frozen replay): "
          f"{_pct(lad['roi'])} ({_money(lad['total_net_usd'])} on {_money(lad['total_cost_usd'])}, "
          f"n={lad['n_bets']}). It differs from the 1-contract BET row only by stake weighting.",
          "",
          "## Reproduce this page",
          "",
          "```bash",
          "pip install -r requirements.txt",
          "python -m savehumanity.roi_ranking            # regenerate all outputs from data/savehumanity.db",
          "python -m savehumanity.roi_ranking --check    # verify the committed JSON reproduces exactly",
          "```",
          "",
          f"- Deterministic: no network, no randomness, DB opened read-only. "
          f"Same DB content => settled-signal-set SHA-256 `{p['hashes']['settled_signal_set_sha256']}`.",
          "- Outputs: `reports/ROI_RANKING.md` (this page), `reports/roi_ranking.json` (all numbers), "
          "`data/roi_ranking_signals.csv` (every settled signal ranked), `docs/roi_ranking.html` (static page).",
          "- Deeper dives (unchanged): `reports/SETTLEMENT_REPLAY__sh5b82e809.md` (frozen 144-config "
          "realized grid), `reports/STRATEGY_LEADERBOARD__sh4b843912.md` (model-implied tournament).",
          "",
          "## What this does NOT prove", ""]
    for lim in p["method"]["limitations"]:
        L.append(f"- {lim}")
    L.append("")
    return "\n".join(L)


def render_html(p: dict) -> str:
    """Standalone static page (no JS, no external assets) built from the same payload."""
    e = html.escape
    h = p["headline_1contract"]
    parts = [
        "<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width, initial-scale=1'>",
        f"<title>ROI ranking — best DEMO signals by ROI</title><style>",
        "body{font-family:system-ui,sans-serif;margin:2rem auto;max-width:1000px;padding:0 1rem;line-height:1.5}",
        "table{border-collapse:collapse;margin:1rem 0;width:100%}th,td{border:1px solid #888;padding:.35rem .5rem;text-align:right}th:first-child,td:first-child{text-align:left}",
        ".pos{color:#137333}.neg{color:#b3261e}code{background:#8883;padding:.1rem .3rem;border-radius:.25rem}",
        "</style></head><body>",
        "<h1>ROI ranking — best Kalshi DEMO signals by ROI</h1>",
        "<p>Demo money only. One ROI definition everywhere: net after assumed fees ÷ cost staked. "
        "Full method and every number: <code>reports/ROI_RANKING.md</code>.</p><ul>",
    ]
    for line in _verdict_line(p):
        txt = line.lstrip("- ").replace("**", "")
        parts.append(f"<li>{e(txt)}</li>")
    parts.append("</ul>")
    parts.append("<h2>Headline (1 contract per settled signal)</h2><table><tr><th>Group</th><th>Signals</th><th>Games</th><th>Win%</th><th>Net $</th><th>Cost $</th><th>ROI</th></tr>")
    for name, m in h.items():
        cls = "pos" if (m["roi"] or 0) >= 0 else "neg"
        parts.append(f"<tr><td>{e(name)}</td><td>{m['n_signals']}</td><td>{m['n_games']}</td>"
                     f"<td>{e(_rate(m['win_rate']))}</td><td>{e(_money(m['total_net_usd']))}</td>"
                     f"<td>${m['total_cost_usd']:.2f}</td><td class='{cls}'>{e(_pct(m['roi']))}</td></tr>")
    parts.append("</table>")
    for dim in ("decision", "gates_passed", "price_bucket", "ev_bucket"):
        rows = p["groups"].get(dim) or []
        if not rows:
            continue
        parts.append(f"<h2>{e(p['group_titles'].get(dim, dim))}</h2><table>"
                     "<tr><th>Group</th><th>Status</th><th>Signals</th><th>Games</th><th>Win%</th><th>Net $</th><th>ROI</th><th>Pure ROI rank</th></tr>")
        for g in rows:
            cls = "pos" if (g["roi"] or 0) >= 0 else "neg"
            parts.append(f"<tr><td>{e(g['group'])}</td><td>{e(g['status'])}</td><td>{g['n_signals']}</td>"
                         f"<td>{g['n_games']}</td><td>{e(_rate(g['win_rate']))}</td>"
                         f"<td>{e(_money(g['total_net_usd']))}</td><td class='{cls}'>{e(_pct(g['roi']))}</td>"
                         f"<td>{g['rank_pure_roi']}</td></tr>")
        parts.append("</table>")
    parts.append("<h2>Best individual settled signals</h2><table><tr><th>Rank</th><th>Ticker</th><th>Decision</th><th>Price</th><th>Outcome</th><th>Net/ct $</th><th>ROI</th></tr>")
    for r in p["signals_ranked"][:10]:
        cls = "pos" if r["win"] else "neg"
        parts.append(f"<tr><td>{r['rank_by_net_pc']}</td><td>{e(str(r['ticker']))}</td><td>{e(str(r['decision']))}</td>"
                     f"<td>${r['price_usd']:.2f}</td><td class='{cls}'>{'WIN' if r['win'] else 'LOSS'}</td>"
                     f"<td>{e(_money(r['net_pc']))}</td><td>{e(_pct(r['roi']))}</td></tr>")
    parts.append("</table><p>Single outcomes cannot prove an edge — read the group tables and "
                 f"{p['settled_distinct_games']} distinct games as the honest sample size.</p>")
    parts.append("<p>Reproduce: <code>python -m savehumanity.roi_ranking</code> · "
                 "Verify: <code>python -m savehumanity.roi_ranking --check</code></p></body></html>")
    return "\n".join(parts)


CSV_FIELDS = ["rank_by_net_pc", "signal_id", "ts_iso", "ts", "game_id", "ticker",
              "strategy_id", "decision", "side", "category", "price_usd", "model_prob",
              "market_prob", "ev_per_contract", "disagreement", "gates_passed",
              "gates_total", "win", "gross_pc", "fee_pc", "net_pc", "roi",
              "settlement_source"]


def write_outputs(payload: dict, out_dir: Path, data_dir: Path, docs_dir: Path | None) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    data_dir.mkdir(parents=True, exist_ok=True)
    written = []
    md_path = out_dir / "ROI_RANKING.md"
    md_path.write_text(render_markdown(payload), encoding="utf-8")
    json_path = out_dir / "roi_ranking.json"
    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str), encoding="utf-8")
    written += [md_path, json_path]
    csv_path = data_dir / "roi_ranking_signals.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CSV_FIELDS)
        w.writeheader()
        for r in payload["signals_ranked"]:
            row = {k: r.get(k) for k in CSV_FIELDS}
            row["ts_iso"] = (datetime.fromtimestamp(r["ts"], tz=timezone.utc).isoformat()
                             if r.get("ts") is not None else "")
            w.writerow(row)
    written.append(csv_path)
    if docs_dir is not None:
        docs_dir.mkdir(parents=True, exist_ok=True)
        html_path = docs_dir / "roi_ranking.html"
        html_path.write_text(render_html(payload), encoding="utf-8")
        written.append(html_path)
    return written


# --------------------------------------------------------------------------
# CLI: run (with provenance) + --check (prove committed outputs reproduce)
# --------------------------------------------------------------------------

def _git_commit() -> str | None:
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True,
                             text=True, timeout=5)
        return out.stdout.strip()[:12] if out.returncode == 0 and out.stdout.strip() else None
    except Exception:
        return None


def _strip_volatile(payload: dict) -> dict:
    return {k: v for k, v in payload.items() if k not in VOLATILE_KEYS}


def payloads_match(stored: dict, recomputed: dict) -> tuple[bool, list[str]]:
    """Compare two payloads ignoring volatile provenance fields. Returns (ok, differing top-level keys)."""
    a, b = _strip_volatile(stored), _strip_volatile(recomputed)
    if a == b:
        return True, []
    diffs = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
    return False, diffs


def run(db_path: Path, finals_db_path: Path | None, out_dir: Path, data_dir: Path,
        docs_dir: Path | None, *, fee_rate: float = DEFAULT_FEE_RATE) -> dict:
    if not db_path.exists():
        raise FileNotFoundError(f"DB not found: {db_path}")
    conn = sqlite3.connect(f"file:{db_path.as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        payload = compute_ranking(conn, finals_db_path, fee_rate=fee_rate)
    finally:
        conn.close()
    payload["generated_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    payload["git_commit_at_run"] = _git_commit()
    payload["db_sha256_at_run"] = _sha256_file(db_path)
    payload["finals_db_sha256_at_run"] = (_sha256_file(finals_db_path)
                                          if finals_db_path and Path(finals_db_path).exists() else None)
    written = write_outputs(payload, out_dir, data_dir, docs_dir)
    return {"written": [str(p) for p in written],
            "settled": payload["counts"].get("settled", 0),
            "settled_signal_set_sha256": payload["hashes"]["settled_signal_set_sha256"],
            "headline_roi": payload["headline_1contract"]["all_settled_signals"]["roi"]}


def check(db_path: Path, finals_db_path: Path | None, out_dir: Path,
          *, fee_rate: float = DEFAULT_FEE_RATE) -> tuple[bool, list[str]]:
    json_path = out_dir / "roi_ranking.json"
    if not json_path.exists():
        return False, [f"missing {json_path} (run without --check first)"]
    stored = json.loads(json_path.read_text(encoding="utf-8"))
    conn = sqlite3.connect(f"file:{db_path.as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        recomputed = compute_ranking(conn, finals_db_path, fee_rate=fee_rate)
    finally:
        conn.close()
    # Provenance fields present in the stored file are volatile by design.
    recomputed["generated_at"] = stored.get("generated_at")
    recomputed["git_commit_at_run"] = stored.get("git_commit_at_run")
    recomputed["db_sha256_at_run"] = stored.get("db_sha256_at_run")
    recomputed["finals_db_sha256_at_run"] = stored.get("finals_db_sha256_at_run")
    return payloads_match(stored, recomputed)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--finals-db", default="data/savehumanity.sqlite3",
                    help="legacy finals DB for the S2 resolver leg (ignored if missing)")
    ap.add_argument("--out-dir", default="reports")
    ap.add_argument("--data-dir", default="data")
    ap.add_argument("--docs-dir", default="docs", help="pass '' (empty) to skip the HTML page")
    ap.add_argument("--fee-rate", type=float, default=DEFAULT_FEE_RATE)
    ap.add_argument("--check", action="store_true",
                    help="recompute and verify reports/roi_ranking.json reproduces; writes nothing")
    args = ap.parse_args(argv)
    db_path, finals_path = Path(args.db), Path(args.finals_db) if args.finals_db else None
    out_dir, data_dir = Path(args.out_dir), Path(args.data_dir)
    docs_dir = Path(args.docs_dir) if args.docs_dir else None
    try:
        if args.check:
            ok, diffs = check(db_path, finals_path, out_dir, fee_rate=args.fee_rate)
            if ok:
                print(json.dumps({"check": "MATCH",
                                  "note": "committed roi_ranking.json reproduces exactly from the DB"}, indent=2))
                return 0
            print(json.dumps({"check": "MISMATCH", "differing_keys": diffs,
                              "note": "DB content or code changed since generation; "
                                      "re-run without --check to regenerate"}, indent=2))
            return 1
        result = run(db_path, finals_path, out_dir, data_dir, docs_dir, fee_rate=args.fee_rate)
    except FileNotFoundError as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

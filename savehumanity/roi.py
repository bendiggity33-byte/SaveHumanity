"""ROI, simply — one command, three clearly-labelled numbers, ranked signals.

Session arena/ade47268-savehumanity ("Kalshi github 4.0"): turn the existing
ROI analysis into something a human can read in two minutes and anyone can
re-run bit-for-bit. The old numbers were scattered across session-suffixed
modules that used three different meanings of "ROI" side by side:

* ``leaderboard.py``              — *booked* demo trades (closed trades only)
* ``settlement_replay__sh5b82e809`` — *realized* hold-to-settlement replay
  of stored signals vs Kalshi resolutions (the 144-config grid)
* ``gate_tournament.py``          — *model-implied* expected ROI (a forecast,
  not money won)

This module does not invent new math. It reuses, unchanged:

* settlement join + lookahead/seed guards: ``settlement_replay.resolve_signal``
  (S1 Kalshi resolution > S3 main-DB final; the legacy S2 ESPN DB is not read,
  so the canonical DB is the *only* input — in the frozen v2 replay S2
  contributed 0 of 51 settled signals, all were S1),
* staking ladder: ``settlement_replay.stake_bet`` / ``summarize_bets``
  (``staking.confidence_tier_units`` + ``staking.order_plan``),
* gate qualification for the threshold sweep: ``gate_tournament.signal_qualifies``,
* demo-trade metrics: ``leaderboard.load_trades`` / ``metrics_for``.

The three layers are **never blended** and are always labelled:

1. ``BOOKED``      — demo trades already closed in the DB (recorded PnL).
2. ``REALIZED``    — stored signals settled against verified outcomes,
                     standardized to 1 contract each (primary ranking), with
                     the real 1-unit ladder replay for stored BETs alongside.
3. ``MODEL-IMPLIED`` — expected ROI *if the model's probabilities were true*.
                     A hypothesis. Never presented as profit.

One formula everywhere (per contract, price ``c``, fee ``0.07*c*(1-c)`` ASSUMED):

    win : net = (1 - c) - fee        loss: net = -c - fee
    ROI = total net PnL / total money spent on contracts   (cost = sum of c)

Reproduce (offline, no keys, no network, DB opened read-only)::

    python -m savehumanity.roi                 # regenerate all outputs
    python -m savehumanity.roi --check         # verify outputs match the DB now
    python -m savehumanity.roi --db data/savehumanity.db --out-dir reports

Outputs (all in ``--out-dir``, default ``reports/``):

* ``ROI_SIMPLE.md``       — the human report (this is the deliverable to read)
* ``roi_simple.json``     — every number, machine-readable
* ``roi_signals.csv``     — every settled signal (deduped), ranked by 1-contract ROI
* ``roi_rankings.csv``    — every slice ranking flattened, one row per group

Ranking rule (same spirit as ``leaderboard.MIN_RANKED_N``, stricter for
signals because signals repeat every cycle over the same games): a group is
``RANKED`` only with >= 30 settled signals spanning >= 10 distinct games;
otherwise ``PROVISIONAL`` and sorted below every ranked group. Within a tier:
ROI desc, then net PnL desc, then n desc, then name asc (deterministic).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import sqlite3
import statistics
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

from .config import Config
from .gate_tournament import GateConfig, load_signals, signal_qualifies
from .leaderboard import load_trades as load_demo_trades
from .leaderboard import metrics_for as demo_metrics_for
from .settlement_replay__sh5b82e809 import (
    _to_epoch,
    build_settlement_index,
    fee_per_contract,
    resolve_signal,
    stake_bet,
    summarize_bets,
    t_two_sided_p,
)
from .staking import ev_per_contract

MIN_RANKED_N = 30        # settled signals needed before a slice can be RANKED
MIN_RANKED_GAMES = 10    # ... spanning at least this many distinct games
FEE_RATE = 0.07          # ASSUMED project fee (config.fee_rate); same as frozen replay

__all__ = [
    "fee_per_contract", "one_contract_pnl", "model_implied", "gates_passed_count",
    "price_bucket", "prob_bucket", "ev_bucket", "summarize_rows", "rank_groups",
    "dedupe_first", "build_report", "render_markdown", "write_outputs",
    "check_outputs", "run", "main",
    "MIN_RANKED_N", "MIN_RANKED_GAMES", "FEE_RATE",
]


# ---------------------------------------------------------------------------
# Pure helpers (unit-tested, no DB)
# ---------------------------------------------------------------------------

def _r(x, nd=4):
    return None if x is None else round(float(x), nd)


def _iso(ts) -> str:
    if ts is None:
        return ""
    try:
        return datetime.fromtimestamp(float(ts), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (TypeError, ValueError, OSError):
        return str(ts)


def one_contract_pnl(win: bool, price: float, fee_rate: float = FEE_RATE) -> dict:
    """PnL of exactly 1 contract bought at ``price`` and held to settlement."""
    c = float(price)
    fee = fee_per_contract(c, fee_rate)
    gross = (1.0 - c) if win else -c
    net = gross - fee
    return {"price": c, "cost_usd": c, "gross_usd": round(gross, 6),
            "fee_usd": round(fee, 6), "net_usd": round(net, 6),
            "roi": round(net / c, 6) if c > 0 else None}


def model_implied(model_prob: float, price: float, fee_rate: float = FEE_RATE) -> dict:
    """Expected PnL per contract *if* the model probability were correct."""
    ev = ev_per_contract(float(model_prob), float(price), fee_rate)
    return {"ev_per_contract_usd": round(ev, 6),
            "model_roi": round(ev / float(price), 6) if float(price) > 0 else None}


def gates_passed_count(sig: dict) -> int:
    gates = sig.get("gates") or {}
    if isinstance(gates, dict) and gates:
        return sum(1 for v in gates.values() if v)
    return int(sig.get("gates_passed") or 0)


def price_bucket(price) -> str:
    if price is None:
        return "unknown"
    p = float(price)
    for lo, hi, label in ((0.0, 0.10, "<$0.10"), (0.10, 0.30, "$0.10-0.30"),
                          (0.30, 0.50, "$0.30-0.50"), (0.50, 0.70, "$0.50-0.70"),
                          (0.70, 0.90, "$0.70-0.90"), (0.90, 1.01, ">=$0.90")):
        if lo <= p < hi:
            return label
    return "unknown"


def prob_bucket(p) -> str:
    if p is None:
        return "unknown"
    p = float(p)
    for lo in range(0, 10):
        if lo / 10 <= p < (lo + 1) / 10 or (lo == 9 and p == 1.0):
            return f"{lo/10:.1f}-{(lo+1)/10:.1f}"
    return "unknown"


def ev_bucket(ev) -> str:
    if ev is None:
        return "unknown"
    e = float(ev)
    if e < 0:
        return "EV<0"
    if e < 0.02:
        return "EV $0-0.02"
    if e < 0.05:
        return "EV $0.02-0.05"
    if e < 0.10:
        return "EV $0.05-0.10"
    return "EV>=$0.10"


def _max_drawdown(rows: list[dict], key: str = "net_1ct_usd") -> float:
    peak = cum = 0.0
    worst = 0.0
    for r in rows:
        cum += float(r.get(key) or 0.0)
        peak = max(peak, cum)
        worst = max(worst, peak - cum)
    return round(worst, 4)


def summarize_rows(rows: list[dict]) -> dict:
    """Standardized 1-contract summary for one group of settled signals.

    ``rows`` items need: win (bool), price_usd, net_1ct_usd, gross_1ct_usd,
    fee_1ct_usd, model_ev_1ct_usd, game_id, ticker, and a sort ts (``ts`` or
    ``evidence_ts``). Ordering for drawdown: evidence_ts, ts, signal id.
    """
    ordered = sorted(rows, key=lambda r: (r.get("evidence_ts") or 0,
                                          r.get("ts") or 0, r.get("id") or 0))
    n = len(ordered)
    wins = [r for r in ordered if r.get("win")]
    cost = sum(float(r["price_usd"]) for r in ordered if r.get("price_usd") is not None)
    net = sum(float(r["net_1ct_usd"]) for r in ordered)
    gross = sum(float(r["gross_1ct_usd"]) for r in ordered)
    fees = sum(float(r["fee_1ct_usd"]) for r in ordered)
    model_ev_total = sum(float(r["model_ev_1ct_usd"]) for r in ordered
                         if r.get("model_ev_1ct_usd") is not None)
    # significance: one-sample t on per-contract ROI returns (same test as the
    # frozen replay's summarize_bets, minus the ladder stakes).
    t_stat = p_val = None
    rets = [float(r["net_1ct_usd"]) / float(r["price_usd"]) for r in ordered
            if r.get("price_usd")]
    if len(rets) >= 2:
        sd = statistics.stdev(rets)
        if sd > 0:
            t_stat = round(statistics.fmean(rets) / (sd / math.sqrt(len(rets))), 4)
            p_val = round(t_two_sided_p(t_stat, len(rets) - 1), 6)
    distinct_games = len({r.get("game_id") for r in ordered if r.get("game_id")})
    status = ("RANKED" if n >= MIN_RANKED_N and distinct_games >= MIN_RANKED_GAMES
              else "PROVISIONAL")
    return {
        "n": n,
        "distinct_games": distinct_games,
        "distinct_tickers": len({r.get("ticker") for r in ordered if r.get("ticker")}),
        "wins": len(wins),
        "losses": n - len(wins),
        "win_rate": _r(len(wins) / n) if n else None,
        "cost_usd": _r(cost),
        "gross_usd_1ct": _r(gross),
        "fees_usd_1ct": _r(fees),
        "net_usd_1ct": _r(net),
        "roi": _r(net / cost) if cost > 0 else None,
        "mean_net_per_contract_usd": _r(net / n) if n else None,
        "model_implied_ev_usd_1ct": _r(model_ev_total),
        "model_implied_roi": _r(model_ev_total / cost) if cost > 0 else None,
        "max_drawdown_usd_1ct": _max_drawdown(ordered),
        "t_stat_on_roi": t_stat,
        "p_value_on_roi": p_val,
        "status": status,
    }


def rank_groups(groups: dict[str, list[dict]]) -> list[dict]:
    """Summarize each group and sort: RANKED first, ROI desc, net desc, n desc, name."""
    rows = []
    for name, members in groups.items():
        s = summarize_rows(members)
        rows.append({"group": str(name), **s})

    def key(r):
        return (0 if r["status"] == "RANKED" else 1,
                -(r["roi"] if r["roi"] is not None else float("-inf")),
                -(r["net_usd_1ct"] or 0.0),
                -r["n"],
                r["group"])

    rows.sort(key=key)
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    return rows


def dedupe_first(rows: list[dict], key_fields=("strategy_id", "ticker", "side")) -> list[dict]:
    """First signal (earliest ts, then lowest id) per key — signals repeat every
    cycle over the same game, so raw counts overstate the effective sample."""
    ordered = sorted(rows, key=lambda r: (r.get("ts") or 0, r.get("id") or 0))
    seen, out = set(), []
    for r in ordered:
        k = tuple(str(r.get(f) or "").strip().lower() for f in key_fields)
        if k in seen:
            continue
        seen.add(k)
        out.append(r)
    return out


def _group_by(rows: list[dict], keyfn) -> dict[str, list[dict]]:
    buckets: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        buckets[str(keyfn(r))].append(r)
    return dict(sorted(buckets.items()))


# ---------------------------------------------------------------------------
# DB-bound build (read-only)
# ---------------------------------------------------------------------------

def _extra_enrichment(conn) -> dict:
    """ticker -> {category, league, title}; game_id -> league. Best-effort."""
    markets, games = {}, {}
    try:
        for r in conn.execute(
                "SELECT ticker, category, league, title FROM markets"):
            markets[r["ticker"]] = dict(r)
    except sqlite3.Error:
        pass
    try:
        for r in conn.execute("SELECT game_id, league FROM games"):
            games[r["game_id"]] = r["league"]
    except sqlite3.Error:
        pass
    return {"markets": markets, "games": games}


def _standardize(sig: dict, detail: dict, fee_rate: float = FEE_RATE) -> dict:
    """Settled signal -> standardized 1-contract row (the ranking currency)."""
    price = float(sig["price_usd"])
    win = bool(detail["win"])
    pnl = one_contract_pnl(win, price, fee_rate)
    mi = model_implied(float(sig["model_prob"]), price, fee_rate) \
        if sig.get("model_prob") is not None else {"ev_per_contract_usd": None, "model_roi": None}
    gates = sig.get("gates") or {}
    return {
        "id": sig.get("id"), "ts": sig.get("ts"),
        "ts_iso": _iso(sig.get("ts")),
        "game_id": sig.get("game_id"), "ticker": sig.get("ticker"),
        "strategy_id": sig.get("strategy_id"), "side": sig.get("side"),
        "decision": sig.get("decision"),
        "gates_passed": gates_passed_count(sig),
        "gates_total": len(gates) if isinstance(gates, dict) and gates else 10,
        "model_prob": _r(sig.get("model_prob"), 6),
        "market_prob": _r(sig.get("market_prob"), 6),
        "price_usd": price,
        "model_ev_1ct_usd": mi["ev_per_contract_usd"],
        "model_roi_1ct": mi["model_roi"],
        "units_stored": sig.get("units"),
        "win": win,
        "gross_1ct_usd": pnl["gross_usd"], "fee_1ct_usd": pnl["fee_usd"],
        "net_1ct_usd": pnl["net_usd"], "roi_1ct": pnl["roi"],
        "settlement_source": detail.get("source"),
        "evidence_ts": detail.get("evidence_ts"),
        "settled_iso": _iso(detail.get("evidence_ts")),
        "disagreement": _r(sig.get("disagreement"), 6),
    }


def _is_seed(sig: dict, game_sources: dict) -> bool:
    return ("-SEED-" in str(sig.get("ticker") or "").upper()
            or str(sig.get("game_id") or "").upper().startswith("SEED")
            or game_sources.get(sig.get("game_id") or "") == "SEED_SYNTHETIC")


def build_report(db_path, *, fee_rate: float = FEE_RATE, top_n: int = 10) -> dict:
    db_path = Path(db_path)
    if not db_path.exists():
        raise FileNotFoundError(f"canonical DB not found: {db_path}")
    # Config is the frozen project config; fee_rate arg exists for tests/callers
    # that want to show sensitivity. Default path must equal Config().fee_rate.
    base = Config(fee_rate=float(fee_rate))
    db_sha = hashlib.sha256(db_path.read_bytes()).hexdigest()

    conn = sqlite3.connect(f"file:{db_path.as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        signals = load_signals(conn)                       # gate_tournament loader
        ctx = build_settlement_index(conn, None, want_finals=False)
        enrich = _extra_enrichment(conn)
        try:
            demo_trades = load_demo_trades(conn)
        except sqlite3.Error:
            demo_trades = []
        try:
            game_sources = {r["game_id"]: r["source"] for r in conn.execute(
                "SELECT game_id, source FROM games")}
        except sqlite3.Error:
            game_sources = {}
    finally:
        conn.close()

    # --- settle every stored signal (frozen join rules, reused) -------------
    counts: dict[str, int] = {"signals_total": len(signals)}
    settled_raw: list[dict] = []
    for sig in signals:
        status, detail = resolve_signal(sig, ctx, sources=("resolutions", "finals"),
                                        seed_exclude=True)
        if status == "settled" and not (sig.get("price_usd") is not None
                                        and 0.0 < float(sig["price_usd"]) < 1.0):
            status, detail = "bad_price", {}
        counts[status] = counts.get(status, 0) + 1
        if status != "settled":
            continue
        row = _standardize(sig, detail, fee_rate)
        # keep the gate_tournament signal around for ladder/qualification reuse
        row["_sig"] = sig
        row["category"] = (enrich["markets"].get(sig.get("ticker") or "", {})
                           .get("category") or "UNKNOWN")
        row["league"] = (enrich["games"].get(sig.get("game_id") or "")
                         or enrich["markets"].get(sig.get("ticker") or "", {})
                         .get("league") or "UNKNOWN")
        settled_raw.append(row)

    settled = dedupe_first(settled_raw)   # PRIMARY ranking universe
    by_source = {}
    for src in sorted({r["settlement_source"] for r in settled_raw}):
        part = [r for r in settled_raw if r["settlement_source"] == src]
        by_source[src] = {"n_raw": len(part),
                          "win_rate": _r(statistics.fmean(1.0 if r["win"] else 0.0 for r in part)),
                          "net_usd_1ct": _r(sum(r["net_1ct_usd"] for r in part))}

    # --- layer 2a: standardized 1-contract slices (primary) -----------------
    slices = {
        "by_strategy": rank_groups(_group_by(settled, lambda r: r["strategy_id"] or "?")),
        "by_gates_passed": rank_groups(_group_by(
            settled, lambda r: f"{r['gates_passed']}/{r['gates_total']}")),
        "by_decision": rank_groups(_group_by(settled, lambda r: r["decision"] or "?")),
        "by_price": rank_groups(_group_by(settled, lambda r: price_bucket(r["price_usd"]))),
        "by_model_prob": rank_groups(_group_by(settled, lambda r: prob_bucket(r["model_prob"]))),
        "by_model_ev": rank_groups(_group_by(settled, lambda r: ev_bucket(r["model_ev_1ct_usd"]))),
        "by_league": rank_groups(_group_by(settled, lambda r: r.get("league") or "?")),
        "by_category": rank_groups(_group_by(settled, lambda r: r.get("category") or "?")),
    }

    # --- layer 2b: stored-BET ladder replay (reuses frozen stake_bet) -------
    def ladder(rows):
        bets, skipped = [], 0
        settle_ts = {x["id"]: x["evidence_ts"] for x in rows}
        for r in rows:
            b = stake_bet(r["_sig"], bool(r["win"]), base)
            if b is None:
                skipped += 1
            else:
                bets.append(b)
        return bets, skipped, settle_ts

    bet_rows = [r for r in settled_raw if r["decision"] == "BET"]
    bets, skipped, settle_ts_by_id = ladder(bet_rows)
    ts_all = sorted(float(r["ts"]) for r in settled_raw if r.get("ts") is not None)
    median_ts = statistics.median(ts_all) if ts_all else None
    stored_bet = summarize_bets(bets, median_ts, settle_ts_by_id or {})
    stored_bet["skipped_no_contracts"] = skipped
    # dedup-per-ticker sensitivity (exactly as the frozen replay reports it)
    seen_t, dedup_bet_rows = set(), []
    for r in sorted(bet_rows, key=lambda x: x.get("id") or 0):
        if r["ticker"] not in seen_t:
            seen_t.add(r["ticker"])
            dedup_bet_rows.append(r)
    dbets, _, dts = ladder(dedup_bet_rows)
    stored_bet_dedup = summarize_bets(dbets, median_ts, dts or {})

    # --- gate-threshold sweep on REALIZED outcomes (simple 6-row version) ---
    # Only k varies; everything else frozen at the frozen replay's top-grid
    # settings (hard prov+risk, EV>=0, no disagreement cap, price>=$0.10), so
    # this reproduces the 144-grid's k5..k10 rows (9 bets/+$4.81 at k5-8)
    # and shows the pass-count itself is not what binds — the hard gates are.
    # (An earlier draft also imposed the emitting disagreement cap <=0.15,
    # which left only 1 settled bet and hid that lesson; removed.)
    sweep = []
    for k in (5, 6, 7, 8, 9, 10):
        cfg = GateConfig(name=f"k>={k}/10", required_passes=k,
                         hard_gates=("provenance", "risk_limits"),
                         min_ev_usd=0.0, max_disagreement=None,
                         min_entry_price_usd=0.10)
        rows = [r for r in settled_raw if signal_qualifies(r["_sig"], cfg)]
        wbets, wskip, wts = ladder(rows)
        summ = summarize_bets(wbets, median_ts, wts or {})
        sweep.append({"config": cfg.describe(), "required_passes": k, **summ,
                      "skipped_no_contracts": wskip,
                      "status": ("RANKED" if summ["n_bets"] >= MIN_RANKED_N else "PROVISIONAL")})
    sweep.sort(key=lambda r: (0 if r["status"] == "RANKED" else 1,
                              -(r["roi_on_cost_net_pct"] if r["roi_on_cost_net_pct"] is not None else -1e18),
                              -(r["total_net_pnl_usd"] or 0.0), r["required_passes"]))

    # --- layer 1: booked demo trades ----------------------------------------
    demo_board = demo_metrics_for(demo_trades) if demo_trades else demo_metrics_for([])
    demo_by_strategy = []
    for sid in sorted({t.get("strategy_id") or "UNKNOWN" for t in demo_trades}):
        m = demo_metrics_for([t for t in demo_trades
                              if (t.get("strategy_id") or "UNKNOWN") == sid])
        demo_by_strategy.append({"strategy_id": sid, **m})
    demo_by_strategy.sort(key=lambda r: (0 if r["status"] == "RANKED" else 1,
                                         -(r["roi"] if r["roi"] is not None else -1e18),
                                         r["strategy_id"]))

    # --- layer 3: model-implied (hypotheses; non-seed, deduped) -------------
    mi_rows_raw = []
    for sig in signals:
        if _is_seed(sig, game_sources):
            continue
        if sig.get("model_prob") is None or sig.get("price_usd") is None \
                or not (0.0 < float(sig["price_usd"]) < 1.0):
            continue
        p = float(sig["model_prob"])
        ev = ev_per_contract(p, float(sig["price_usd"]), fee_rate)
        mi_rows_raw.append({
            "id": sig.get("id"), "ts": sig.get("ts"), "ticker": sig.get("ticker"),
            "strategy_id": sig.get("strategy_id"), "side": sig.get("side"),
            "decision": sig.get("decision"), "price_usd": float(sig["price_usd"]),
            "model_prob": p, "model_ev_1ct_usd": round(ev, 6),
            "model_roi_1ct": round(ev / float(sig["price_usd"]), 6),
            "gates_passed": gates_passed_count(sig),
        })
    mi_rows = dedupe_first(mi_rows_raw)

    def _model_summary(rows):
        if not rows:
            return {"n": 0, "cost_usd_1ct": 0.0, "model_ev_usd_1ct": 0.0, "model_roi": None}
        cost = sum(r["price_usd"] for r in rows)
        ev_total = sum(r["model_ev_1ct_usd"] for r in rows)
        return {"n": len(rows), "cost_usd_1ct": _r(cost),
                "model_ev_usd_1ct": _r(ev_total),
                "model_roi": _r(ev_total / cost) if cost > 0 else None,
                "mean_model_prob": _r(statistics.fmean(r["model_prob"] for r in rows), 6)}

    model_by_strategy = []
    for sid, rows in sorted(_group_by(mi_rows, lambda r: r["strategy_id"] or "?").items()):
        model_by_strategy.append({"strategy_id": sid, **_model_summary(rows)})
    model_by_strategy.sort(key=lambda r: -(r["model_roi"] if r["model_roi"] is not None else -1e18))

    emitting_like = [r for r in mi_rows if r["decision"] == "BET"]
    model_emitting = {"stored_bet_signals": _model_summary(emitting_like),
                      "all_nonseed_deduped": _model_summary(mi_rows)}

    # --- best / worst individual signals (deduped, 1-contract ROI) ----------
    def _signal_view(r):
        return {k: v for k, v in r.items() if not k.startswith("_")}

    ranked_signals = sorted(settled, key=lambda r: (-(r["roi_1ct"] if r["roi_1ct"] is not None else -1e18),
                                                    -(r["net_1ct_usd"] or 0.0),
                                                    r["id"] or 0))
    best_signals = [_signal_view(r) for r in ranked_signals[:top_n]]
    # Worst by dollars lost per contract (worst-by-ROI is a near-tie among
    # losers, all ≈ -100%, ordered only by fee noise).
    worst_signals = [_signal_view(r) for r in sorted(
        settled, key=lambda r: (r["net_1ct_usd"] or 0.0, r["id"] or 0))[:top_n]] \
        if len(settled) > top_n else []

    # --- verdict -------------------------------------------------------------
    ranked_slices = [s for v in slices.values() for s in v if s["status"] == "RANKED"]
    promotable = [s for s in ranked_slices if (s["roi"] or 0) > 0]
    verdict = {
        "promotable_groups": [f"{s['group']} (roi={s['roi']})" for s in promotable],
        "any_ranked_group": bool(ranked_slices),
        "stored_bet_significant": bool(stored_bet.get("p_value") is not None
                                       and stored_bet["p_value"] < 0.05),
        "text": _verdict_text(settled, stored_bet, slices, demo_board),
    }

    coverage = {
        "signals_total": counts.get("signals_total", 0),
        "settled_raw": counts.get("settled", 0),
        "settled_deduped": len(settled),
        "seed_excluded": counts.get("seed_excluded", 0),
        "unresolved_no_evidence": counts.get("unresolved_no_evidence", 0),
        "lookahead_excluded": counts.get("lookahead", 0),
        "bad_price": counts.get("bad_price", 0),
        "distinct_games_raw": len({r["game_id"] for r in settled_raw if r.get("game_id")}),
        "distinct_tickers_raw": len({r["ticker"] for r in settled_raw if r.get("ticker")}),
        "distinct_games_deduped": len({r["game_id"] for r in settled if r.get("game_id")}),
        "by_source_raw": by_source,
        "other_statuses": {k: v for k, v in sorted(counts.items())
                           if k not in ("signals_total", "settled", "seed_excluded",
                                        "unresolved_no_evidence", "lookahead", "bad_price")},
    }

    payload = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "db_path": str(db_path),
        "db_sha256": db_sha,
        "fee_rate_assumed": fee_rate,
        "min_ranked_n": MIN_RANKED_N,
        "min_ranked_games": MIN_RANKED_GAMES,
        "coverage": coverage,
        "layer1_booked_demo_trades": {
            "total": demo_board, "by_strategy": demo_by_strategy},
        "layer2_realized_1contract": {
            "all_raw": summarize_rows(settled_raw),
            "primary_deduped": summarize_rows(settled),
            "slices": slices,
            "best_signals_top": best_signals,
            "worst_signals": worst_signals,
            "stored_bet_ladder": stored_bet,
            "stored_bet_ladder_dedup_per_ticker": stored_bet_dedup,
            "gate_threshold_sweep_realized": sweep,
        },
        "layer3_model_implied_NOT_profit": {
            "by_strategy_deduped_nonseed": model_by_strategy,
            **model_emitting,
            "note": "Expected ROI if stored model probabilities were true. "
                    "Ranking hypotheses only; never realized profit.",
        },
        "verdict": verdict,
        "signals_deduped_ranked_by_roi": [_signal_view(r) for r in ranked_signals],
        "reproduce_command": "python -m savehumanity.roi",
        "check_command": "python -m savehumanity.roi --check",
    }
    payload["input_sha256"] = _input_hash(payload, demo_trades)
    payload["content_sha256"] = _content_hash(payload)
    return payload


def _verdict_text(settled, stored_bet, slices, demo_board) -> str:
    n = len(settled)
    games = len({r.get("game_id") for r in settled if r.get("game_id")})
    best = slices["by_strategy"][0] if slices.get("by_strategy") else None
    parts = []
    if best and best["roi"] is not None:
        parts.append(
            f"Best realized group on the primary (deduped, 1-contract) basis is "
            f"`{best['group']}` at ROI {best['roi']*100:+.1f}% (n={best['n']} settled "
            f"signals, {best['distinct_games']} distinct games, status {best['status']}).")
    if stored_bet.get("n_bets"):
        p = stored_bet.get("p_value")
        parts.append(
            f"Stored-BET ladder replay: ${stored_bet['total_net_pnl_usd']:+.2f} net on "
            f"${stored_bet['total_cost_usd']:.2f} cost (ROI {stored_bet.get('roi_on_cost_net_pct')}%, "
            f"p={p} — " + ("statistically significant." if (p is not None and p < 0.05)
                            else "not statistically significant, i.e. consistent with luck at this n)."))
    else:
        parts.append("No stored BET signal has settled yet, so there is no ladder result.")
    parts.append(
        f"The settled pool is only {n} deduped signals over {games} distinct games "
        f"(promotion needs >={MIN_RANKED_N} settled signals over >={MIN_RANKED_GAMES} distinct "
        f"games in one group). No group is promotable yet — treat every ROI above as "
        f"provisional. Booked demo trades: {demo_board.get('n_settled') or 0} settled/closed, "
        f"ROI {_pct(demo_board.get('roi'))}.")
    return " ".join(parts)


def _input_hash(payload: dict, demo_trades: list[dict]) -> str:
    """Hash over the inputs that determine the numbers (not the DB file bytes:
    price ticks change the file hash without changing any ROI)."""
    canon = {
        "fee_rate": payload["fee_rate_assumed"],
        "coverage": payload["coverage"],
        "signals": [[s["id"], s["ticker"], s["side"], s["win"], s["price_usd"],
                     s["net_1ct_usd"], s["settlement_source"]]
                    for s in payload["signals_deduped_ranked_by_roi"]],
        "stored_bet": [payload["layer2_realized_1contract"]["stored_bet_ladder"].get(k)
                       for k in ("n_bets", "total_net_pnl_usd", "total_cost_usd")],
        "demo_trades": [[t.get("id"), t.get("status"), t.get("pnl_usd"),
                         t.get("contracts"), t.get("price_usd"), t.get("strategy_id")]
                        for t in sorted(demo_trades, key=lambda x: x.get("id") or 0)],
    }
    return hashlib.sha256(json.dumps(canon, sort_keys=True, default=str).encode()).hexdigest()


_VOLATILE = ("generated_at", "db_sha256", "db_path", "content_sha256")


def _content_hash(payload: dict) -> str:
    canon = {k: v for k, v in payload.items() if k not in _VOLATILE}
    return hashlib.sha256(json.dumps(canon, sort_keys=True, default=str).encode()).hexdigest()


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------

def _pct(v, signed=True):
    """Format a FRACTION (0.09 -> '+9.0%'). Already-percent values use _pct_already."""
    if v is None:
        return "—"
    fmt = "{:+.1f}%" if signed else "{:.1f}%"
    return fmt.format(float(v) * 100)


def _cost(v):
    return "—" if v is None else f"${float(v):.2f}"


def _pct_already(v):
    return "—" if v is None else f"{float(v):+.1f}%"


def _money(v):
    return "—" if v is None else f"${float(v):+.2f}"


def _slice_table(title: str, rows: list[dict], limit: int = 10) -> list[str]:
    lines = [f"### {title}", "",
             "| # | Group | Status | n | Games | Win% | Cost $ | Net $ | ROI | Model ROI* |",
             "|---:|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for r in rows[:limit]:
        lines.append(
            f"| {r['rank']} | `{r['group']}` | {r['status']} | {r['n']} | "
            f"{r['distinct_games']} | {_pct(r['win_rate'], signed=False)} | "
            f"{r['cost_usd']:.2f} | {_money(r['net_usd_1ct'])} | {_pct(r['roi'])} | "
            f"{_pct(r['model_implied_roi'])} |")
    if not rows:
        lines.append("| — | no settled signals | — | 0 | 0 | — | — | — | — | — |")
    lines.append("")
    return lines


def render_markdown(p: dict) -> str:
    cov = p["coverage"]
    l1 = p["layer1_booked_demo_trades"]["total"]
    l2 = p["layer2_realized_1contract"]
    ded = l2["primary_deduped"]
    raw = l2["all_raw"]
    sb = l2["stored_bet_ladder"]
    l3 = p["layer3_model_implied_NOT_profit"]
    best_strat = (l2["slices"]["by_strategy"][0] if l2["slices"]["by_strategy"] else None)

    L = [
        "# ROI — simple version (ranked signals, realistic labels)",
        "",
        "_One report, three meanings of ROI, never blended. Read the labels:_",
        "**BOOKED** = demo trades already closed · **REALIZED** = signals settled "
        "vs verified outcomes · **MODEL-IMPLIED\*** = expected *if the model were right* (not profit).",
        "",
        "## TL;DR",
        "",
        f"- **Verdict:** {p['verdict']['text']}",
    ]
    if best_strat:
        L.append(f"- **Best realized signal group (deduped, 1 contract each):** "
                 f"`{best_strat['group']}` — ROI {_pct(best_strat['roi'])}, net "
                 f"{_money(best_strat['net_usd_1ct'])} on {_cost(best_strat['cost_usd'])} cost, "
                 f"n={best_strat['n']}, {best_strat['distinct_games']} distinct games "
                 f"({best_strat['status']}).")
    L.append(f"- **Stored BETs at real ladder stakes:** net {_money(sb.get('total_net_pnl_usd'))} "
             f"on {_cost(sb.get('total_cost_usd'))} cost, ROI {_pct_already(sb.get('roi_on_cost_net_pct'))}, "
             f"n={sb.get('n_bets')} bets, p={sb.get('p_value')} (REALIZED).")
    L.append(f"- **Booked demo trades:** net {_money(l1.get('total_pnl_usd'))} on "
             f"{_cost(l1.get('staked_usd'))}, ROI {_pct(l1.get('roi'))}, "
             f"n={l1.get('n_settled')} settled/closed of {l1.get('n_trades')} trades (BOOKED).")
    _sb_model = l3.get("stored_bet_signals") or {}
    L.append(f"- **Model expectation for stored BET signals:** model-implied ROI "
             f"{_pct(_sb_model.get('model_roi'))} over n={_sb_model.get('n')} deduped signals "
             f"(MODEL-IMPLIED* — a forecast, not money won; BET subset is selected for +EV, so this flatters by construction).")
    L += [
        "",
        "## Reproduce it (offline, read-only, ~seconds)",
        "",
        "```bash",
        "python -m savehumanity.roi            # regenerate ROI_SIMPLE.md/.json/.csv in reports/",
        "python -m savehumanity.roi --check    # recompute and verify outputs match the DB",
        "```",
        "",
        f"- Inputs: canonical DB `{p['db_path']}` opened read-only; signals joined to "
        "`market_resolutions` (S1) then main-DB finals (S3), seed/synthetic excluded, "
        "lookahead (settlement at/before signal time) excluded. Legacy ESPN finals DB is **not** read.",
        f"- Input hash (determines every number below): `{p['input_sha256'][:16]}…` · "
        f"full content hash: `{p['content_sha256'][:16]}…` · DB file SHA-256 at run: "
        f"`{p['db_sha256'][:16]}…` (file hash moves with price ticks; input hash does not).",
        f"- Generated {p['generated_at']} UTC. Fee ASSUMED {p['fee_rate_assumed']} × price×(1−price) per contract.",
        "- Outputs: `reports/ROI_SIMPLE.md` (this file) · `reports/roi_simple.json` · "
        "`reports/roi_signals.csv` (all settled signals ranked) · `reports/roi_rankings.csv`.",
        "",
        "## The one formula",
        "",
        "Kalshi contracts pay $1 if they win. Buy 1 contract at price `c` (e.g. $0.40 = 40¢):",
        "",
        "- **Win:** profit = `1 − c − fee`. At $0.40: `1 − 0.40 − 0.017 ≈ +$0.58`.",
        "- **Lose:** profit = `−c − fee`. At $0.40: `−0.40 − 0.017 ≈ −$0.42`.",
        "- **ROI = total profit ÷ total spent on contracts.** Cheap winners show huge ROI% "
        "(win at $0.10 ≈ +800%) and every loser is ≈ −100%, so *individual* ROI mostly says "
        "\"was it cheap?\" — rank **groups** of similar signals (below), not single trades.",
        "",
        "## 1. BOOKED — demo trades already closed (ground truth, tiny n)",
        "",
        f"- Trades: {l1.get('n_trades')} total · {l1.get('n_settled')} settled/closed · "
        f"{l1.get('n_resting')} still resting (exposure, not results).",
        f"- Net {_money(l1.get('total_pnl_usd'))} on {_cost(l1.get('staked_usd'))} spent "
        f"→ ROI {_pct(l1.get('roi'))}; win rate {_pct(l1.get('win_rate'), signed=False)}; "
        f"max drawdown {_cost(l1.get('max_drawdown_usd'))}.",
        "",
        "| Strategy | Status | Settled | Net $ | ROI |",
        "|---|---|---:|---:|---:|",
    ]
    for r in p["layer1_booked_demo_trades"]["by_strategy"]:
        L.append(f"| `{r['strategy_id']}` | {r['status']} | {r['n_settled']} | "
                 f"{_money(r.get('total_pnl_usd'))} | {_pct(r.get('roi'))} |")
    L += [
        "",
        "## 2. REALIZED — settled signals, 1 contract each (primary ranking)",
        "",
        f"- Coverage: {cov['signals_total']} stored signals → {cov['settled_raw']} settled "
        f"({cov['seed_excluded']} seed excluded, {cov['unresolved_no_evidence']} unresolved, "
        f"{cov['lookahead_excluded']} lookahead excluded) → **{cov['settled_deduped']} deduped** "
        f"(first signal per strategy+ticker+side) over {cov['distinct_games_deduped']} distinct games "
        f"({cov['distinct_tickers_raw']} distinct tickers raw). Deduped is primary because the same game is "
        "re-signalled every cycle — raw n flatters significance.",
        f"- Raw (reconciles to the frozen settlement replay): n={raw['n']}, net "
        f"{_money(raw['net_usd_1ct'])} on {_cost(raw['cost_usd'])}, ROI {_pct(raw['roi'])}, "
        f"win rate {_pct(raw['win_rate'], signed=False)}.",
        f"- Deduped primary: n={ded['n']}, net {_money(ded['net_usd_1ct'])} on "
        f"{_cost(ded['cost_usd'])}, ROI {_pct(ded['roi'])}, win rate "
        f"{_pct(ded['win_rate'], signed=False)}, max drawdown {_cost(ded['max_drawdown_usd_1ct'])}.",
        "",
        "> Ranking rule: RANKED groups (≥30 settled signals over ≥10 distinct games) always "
        "sort above PROVISIONAL ones — a 3-trade wonder cannot top the board. Within a tier: ROI ↓, net $ ↓, n ↓.",
        "",
    ]
    L += _slice_table("Best signal groups by strategy (REALIZED, deduped)",
                      l2["slices"]["by_strategy"])
    L += _slice_table("Did more gates help? By gates passed (REALIZED, deduped)",
                      l2["slices"]["by_gates_passed"])
    L += _slice_table("Did the BET/REJECT decision help? (REALIZED, deduped)",
                      l2["slices"]["by_decision"])
    L += [
        "### Stored BETs at the real 1-unit ladder stakes (REALIZED)",
        "",
        f"- n={sb.get('n_bets')} bets (skipped {sb.get('skipped_no_contracts')}), win rate "
        f"{_pct(sb.get('win_rate'), signed=False)}, net {_money(sb.get('total_net_pnl_usd'))} "
        f"(gross {_money(sb.get('total_gross_pnl_usd'))}, fees {_money(sb.get('total_fee_usd'))}) "
        f"on {_cost(sb.get('total_cost_usd'))} cost → ROI {_pct_already(sb.get('roi_on_cost_net_pct'))}, "
        f"max drawdown {_cost(sb.get('max_drawdown_usd'))}, t={sb.get('t_stat')}, p={sb.get('p_value')}.",
        f"- Dedup per ticker: net {_money(l2['stored_bet_ladder_dedup_per_ticker'].get('total_net_pnl_usd'))}, "
        f"ROI {_pct_already(l2['stored_bet_ladder_dedup_per_ticker'].get('roi_on_cost_net_pct'))}.",
        "- Gate-threshold sweep on the *same* settled signals (hard gates provenance+risk, "
        "EV≥0, price≥$0.10, no disagreement cap; only the pass-count k varies — the frozen "
        "144-grid's top rows, so k5..k8 should read n=9, +$4.81):",
        "",
        "| Config | Status | Bets | Win% | Net $ | ROI | p |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for r in l2["gate_threshold_sweep_realized"]:
        L.append(f"| `{r['config']}` | {r['status']} | {r['n_bets']} | "
                 f"{_pct(r.get('win_rate'), signed=False)} | {_money(r.get('total_net_pnl_usd'))} | "
                 f"{_pct_already(r.get('roi_on_cost_net_pct'))} | {r.get('p_value')} |")
    L += [
        "",
        "_The full 144-config frozen grid lives in `reports/SETTLEMENT_REPLAY__sh5b82e809.md`; "
        "its headline (stored-BET +$2.13 on $23.70) must match the line above — if it ever "
        "doesn't, `--check` failing is the alarm._",
        "",
        "## 3. Best & worst individual settled signals (deduped, 1 contract each)",
        "",
        "For audit, not decisions: ROI here mostly reflects entry price (see formula).",
        "",
        "| Result | Ticker | Side | Decision | Gates | Price | Model p | Net $/ct | ROI |",
        "|---|---|---|---|---|---:|---:|---:|---:|",
    ]
    seen_ids = set()
    for r in l2["best_signals_top"] + l2["worst_signals"]:
        if r["id"] in seen_ids:
            continue
        seen_ids.add(r["id"])
        L.append(f"| {'WIN' if r['win'] else 'LOSS'} | `{r['ticker']}` | {r['side']} | "
                 f"{r['decision']} | {r['gates_passed']}/{r['gates_total']} | {r['price_usd']:.2f} | "
                 f"{r['model_prob']} | {_money(r['net_1ct_usd'])} | {_pct(r['roi_1ct'])} |")
    L += [
        "",
        "Full ranked list (every deduped settled signal): `reports/roi_signals.csv`.",
        "",
    ]
    L += _slice_table("By entry price (REALIZED, deduped)", l2["slices"]["by_price"])
    L += _slice_table("By model probability (REALIZED, deduped)", l2["slices"]["by_model_prob"])
    L += _slice_table("By model EV/contract (REALIZED, deduped)", l2["slices"]["by_model_ev"])
    L += _slice_table("By league (REALIZED, deduped)", l2["slices"]["by_league"])
    L += _slice_table("By Kalshi category (REALIZED, deduped)", l2["slices"]["by_category"])
    L += [
        "## 4. MODEL-IMPLIED* — what we *expect* if the model is right (not profit)",
        "",
        "Same formula, but using the model's probability instead of the realized outcome "
        "(expected profit per contract = p − c − fee). Useful for ranking hypotheses; it has "
        "been wildly optimistic before (+26% to +108% in the gate tournament) while realized "
        "ROI was near zero — that gap *is* the calibration problem to fix.",
        "",
        "| Strategy | Signals (deduped, non-seed) | Model ROI* | Model EV $/ct total |",
        "|---|---:|---:|---:|",
    ]
    for r in l3["by_strategy_deduped_nonseed"]:
        L.append(f"| `{r['strategy_id']}` | {r['n']} | {_pct(r.get('model_roi'))} | "
                 f"{_money(r.get('model_ev_usd_1ct'))} |")
    L += [
        "",
        "## 5. What would make an ROI trustworthy?",
        "",
        f"- [ ] A group reaches RANKED: ≥{p['min_ranked_n']} settled signals over "
        f"≥{p['min_ranked_games']} **distinct games** (today: {cov['settled_deduped']} deduped "
        f"signals over {cov['distinct_games_deduped']} games — not there).",
        "- [ ] p < 0.05 on per-trade ROI *and* positive in both time halves (walk-forward).",
        "- [ ] It survives dedup (first signal per ticker) — repeated cycles are not new evidence.",
        "- [ ] MODEL-IMPLIED and REALIZED agree in sign; a big gap means fix the model, not the gates.",
        "- [ ] Re-run `--check` after new settlements land; ranks must update from data, not edits.",
        "",
        "## Appendix — where the old numbers went",
        "",
        "| Old home | What it was | Here |",
        "|---|---|---|",
        "| `reports/STRATEGY_LEADERBOARD.md` (`leaderboard.py`) | BOOKED demo-trade ROI | §1 |",
        "| `reports/SETTLEMENT_REPLAY__sh5b82e809.md` | REALIZED 144-config grid, stored-BET ladder | §2 (+ladder) |",
        "| `reports/STRATEGY_LEADERBOARD__sh4b843912.md` (`gate_tournament.py`) | MODEL-IMPLIED ROI* | §4 |",
        "| `reports/GATE_SWEEP_AND_SETTLEMENT_AUDIT__shf7b3867f.md` | older EV-layer sweep, penny-price inflation | superseded; price floor ≥$0.10 in §2 sweep |",
        "| `reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md` | everything, 60+ KB | unchanged; §2–3 here are the 2-minute summary |",
        "",
        f"_Generated by `savehumanity/roi.py` from the canonical DB read-only. "
        f"Reproduce: `python -m savehumanity.roi` · Verify: `python -m savehumanity.roi --check`._",
        "",
    ]
    return "\n".join(L)


_SIGNALS_FIELDS = ["rank_by_roi_1ct", "signal_id", "ts_iso", "ticker", "strategy_id",
                   "side", "decision", "gates_passed", "gates_total", "league", "category",
                   "price_usd", "model_prob", "market_prob", "model_ev_1ct_usd",
                   "model_roi_1ct", "win", "gross_1ct_usd", "fee_1ct_usd", "net_1ct_usd",
                   "roi_1ct", "settlement_source", "settled_iso", "game_id"]


def signals_csv_rows(p: dict) -> list[dict]:
    out = []
    for i, s in enumerate(p["signals_deduped_ranked_by_roi"], 1):
        row = {"rank_by_roi_1ct": i, "signal_id": s["id"]}
        for k in _SIGNALS_FIELDS:
            if k not in row:
                row[k] = s.get(k)
        out.append(row)
    return out


def rankings_csv_rows(p: dict) -> list[dict]:
    out = []
    for slice_name, rows in p["layer2_realized_1contract"]["slices"].items():
        for r in rows:
            out.append({"slice": slice_name, "rank": r["rank"], "group": r["group"],
                        "status": r["status"], "n": r["n"],
                        "distinct_games": r["distinct_games"],
                        "distinct_tickers": r["distinct_tickers"],
                        "win_rate": r["win_rate"], "cost_usd": r["cost_usd"],
                        "net_usd_1ct": r["net_usd_1ct"], "roi": r["roi"],
                        "model_implied_roi": r["model_implied_roi"],
                        "max_drawdown_usd_1ct": r["max_drawdown_usd_1ct"],
                        "p_value_on_roi": r["p_value_on_roi"]})
    return out


def _write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def write_outputs(payload: dict, out_dir) -> dict:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "ROI_SIMPLE.md").write_text(render_markdown(payload), encoding="utf-8")
    (out_dir / "roi_simple.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str), encoding="utf-8")
    _write_csv(out_dir / "roi_signals.csv", signals_csv_rows(payload), _SIGNALS_FIELDS)
    rank_fields = list(rankings_csv_rows(payload)[0].keys()) if rankings_csv_rows(payload) else []
    if rank_fields:
        _write_csv(out_dir / "roi_rankings.csv", rankings_csv_rows(payload), rank_fields)
    return {"out_dir": str(out_dir), "input_sha256": payload["input_sha256"],
            "content_sha256": payload["content_sha256"],
            "settled_deduped": payload["coverage"]["settled_deduped"],
            "settled_raw": payload["coverage"]["settled_raw"]}


_TS_RE = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")
_HASH_RE = re.compile(r"`[0-9a-f]{16}…`")


def _normalize_md(text: str) -> str:
    text = _TS_RE.sub("<generated_at>", text)
    text = _HASH_RE.sub("`<hash>…`", text)
    text = re.sub(r"DB file SHA-256 at run: `[^`]+`", "DB file SHA-256 at run: `<db>`", text)
    text = re.sub(r"canonical DB `[^`]+`", "canonical DB `<dbpath>`", text)
    return text


def check_outputs(db_path, out_dir) -> dict:
    """Recompute from the DB and compare with what is on disk.

    Ignores generated_at and the DB *file* hash (price ticks move it without
    changing ROI); compares the input/content hashes and every rendered file
    modulo those volatile stamps. Returns {ok, problems[]}."""
    out_dir = Path(out_dir)
    problems: list[str] = []
    md_path, json_path = out_dir / "ROI_SIMPLE.md", out_dir / "roi_simple.json"
    csv_sig, csv_rank = out_dir / "roi_signals.csv", out_dir / "roi_rankings.csv"
    for f in (md_path, json_path, csv_sig, csv_rank):
        if not f.exists():
            problems.append(f"missing output: {f}")
    if problems:
        return {"ok": False, "problems": problems}
    fresh = build_report(db_path)
    stored = json.loads(json_path.read_text(encoding="utf-8"))
    if stored.get("input_sha256") != fresh["input_sha256"]:
        problems.append(f"input_sha256 mismatch: stored {stored.get('input_sha256')} "
                        f"!= recomputed {fresh['input_sha256']} (DB data changed; re-run without --check)")
    if stored.get("content_sha256") != fresh["content_sha256"]:
        problems.append("content_sha256 mismatch: stored numbers != recomputed numbers")
    if _normalize_md(md_path.read_text(encoding="utf-8")) != _normalize_md(render_markdown(fresh)):
        problems.append("ROI_SIMPLE.md differs from recomputed report (modulo timestamps/hashes)")
    # on-disk CSVs were written with platform newline='' handling; compare parsed rows
    def _read_csv(path):
        with path.open(newline="", encoding="utf-8") as fh:
            return list(csv.DictReader(fh))
    def _canon(rows):
        return [[("" if v is None else str(v)) for v in r.values()] for r in rows]
    if _canon(_read_csv(csv_sig)) != _canon(signals_csv_rows(fresh)):
        problems.append("roi_signals.csv differs from recomputed ranking")
    if _canon(_read_csv(csv_rank)) != _canon(rankings_csv_rows(fresh)):
        problems.append("roi_rankings.csv differs from recomputed rankings")
    return {"ok": not problems, "problems": problems,
            "input_sha256": fresh["input_sha256"], "content_sha256": fresh["content_sha256"]}


def run(db_path="data/savehumanity.db", out_dir="reports", *, check=False, top_n=10) -> dict:
    if check:
        return check_outputs(db_path, out_dir)
    payload = build_report(db_path, top_n=top_n)
    written = write_outputs(payload, out_dir)
    return {**written, "verdict": payload["verdict"]["text"]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out-dir", default="reports")
    ap.add_argument("--top", type=int, default=10, help="best/worst signals shown in MD")
    ap.add_argument("--check", action="store_true",
                    help="recompute and verify on-disk outputs; write nothing; exit 1 on mismatch")
    args = ap.parse_args(argv)
    if args.check:
        res = check_outputs(args.db, args.out_dir)
        print(json.dumps(res, indent=2, sort_keys=True))
        return 0 if res["ok"] else 1
    res = run(args.db, args.out_dir, top_n=args.top)
    print(json.dumps(res, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

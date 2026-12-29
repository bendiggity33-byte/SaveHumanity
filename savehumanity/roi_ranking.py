"""ROI ranking — the simple, reproducible "best signals by ROI" report.

Session arena/d9bb90e2-savehumanity ("Kalshi github 4.0").

WHY THIS MODULE EXISTS
----------------------
ROI conclusions were scattered across three reports that answer three
different questions and can be (and were) misread as one ranking:

1. ``leaderboard.py``      — ACTUAL demo trades (recorded exits, stakes as
   placed). Only closed trades with recorded PnL count. Tiny n.
2. ``settlement_replay``   — hold-to-settlement REPLAY of every stored
   signal through the real 1-unit staking ladder, plus a 144-config grid.
   Raw signal count (51) double-counts outcomes: the same leg emitted in
   two cycles counts twice, and both legs of one game count as two
   "independent" bets although one leg's win is the other's loss.
3. ``reports.py``/RANKINGS — signals ranked by CLAIMED (model-implied) EV
   at decision time. That ranks model confidence, not realized profit.

This module answers the one question asked — *which signals actually made
money, ranked by ROI, in a way anyone can re-run and check* — with one
canonical, deduplicated method:

* Settlement: the frozen resolver from ``settlement_replay`` (S1 Kalshi
  resolution > S3 main-DB final > S2 ESPN final; seed-synthetic excluded;
  lookahead excluded). Nothing here re-implements settlement rules.
* Economics: ONE contract per signal at its stored entry price, minus the
  project's standard assumed fee ``0.07 * price * (1-price)`` (same formula
  as ``settlement_replay.fee_per_contract``; labeled ASSUMED everywhere).
  ROI = net PnL / money staked. Using 1 contract for every signal keeps
  the ranking about signal quality, not about ladder stake noise.
* Deduplication (the fix): first signal per (ticker, side, strategy_id) —
  earliest ``ts``, tie-break lowest ``id``. Duplicates are reported, never
  silently counted twice. Distinct games are always shown next to n,
  because both legs of a game are negatively correlated bets.
* Confidence tiers: a group is RANKED only with >= ``min_ranked_n``
  deduplicated settled signals spanning >= ``min_ranked_games`` distinct
  games; below that it is PROVISIONAL/MICRO and sorts below ranked groups,
  however glamorous its ROI. A single binary contract's ROI is either a
  big win or about -100%, so *individual* signal ROI ranks luck; the
  headline ranking is over GROUPS (strategy, gates, price band, edge band).
  The per-signal table is an audit list, labeled as such.
* The two books are never blended: (a) actual demo trades with recorded
  PnL, (b) hold-to-settlement replay. Settled-signal coverage (what share
  of signals could be settled at all) is printed next to every ROI.

REPRODUCE (from repo root, stdlib only, reads the DB read-only)::

    python -m savehumanity.roi_ranking

Outputs (deterministic given the same DB + fee rate)::

    reports/ROI_RANKING.md      human-readable, start here
    reports/roi_ranking.json    machine-readable payload + SHA-256 hashes
    reports/roi_signals.csv     every deduplicated settled signal, ROI-sorted

Verify a committed copy still matches the DB::

    python -m savehumanity.roi_ranking --verify        # exit 0 = match

The payload hash covers the exact inputs (signals, gates, resolutions for
signal tickers, games for signal games, demo trades, finals-DB hash, fee
rate, dedup rule version) and excludes only the wall-clock timestamp, so
re-running on an unchanged DB reproduces the identical hash.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import sqlite3
import statistics
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from .config import Config
from .gate_tournament import GateConfig, load_signals, signal_qualifies
from .leaderboard import load_trades as load_demo_trades
from .leaderboard import metrics_for as demo_metrics_for
from .settlement_replay__sh5b82e809 import (
    build_settlement_index,
    fee_per_contract,
    resolve_signal,
    t_two_sided_p,
)
from .staking import ev_per_contract

DEDUP_RULE_VERSION = "roi-dedup-v1:first-per-(ticker,side,strategy_id)-earliest-ts-lowest-id"
DEFAULT_MIN_RANKED_N = 30        # deduped settled signals needed to be RANKED
DEFAULT_MIN_RANKED_GAMES = 15    # distinct games needed (both-legs correlation)
CONFIDENCE_ORDER = {"RANKED": 0, "PROVISIONAL": 1, "MICRO": 2, "NO_EVIDENCE": 3}


# --------------------------------------------------------------------------
# Pure helpers (unit-tested; no DB access)
# --------------------------------------------------------------------------

def iso(ts) -> str:
    """Epoch seconds -> ISO-8601 UTC string ('' when unknown)."""
    if ts is None:
        return ""
    try:
        return datetime.fromtimestamp(float(ts), tz=timezone.utc).isoformat()
    except (TypeError, ValueError, OSError, OverflowError):
        return ""


def gates_counts(row: dict) -> tuple[int, int]:
    """(passed, total) gates for a signal row.

    Accepts either a ``gates`` dict (canonical keys -> bool, as produced by
    ``gate_tournament.load_signals``) or precomputed
    ``gates_passed``/``gates_total`` ints.
    """
    gates = row.get("gates")
    if isinstance(gates, dict) and gates:
        return sum(1 for v in gates.values() if v), len(gates)
    passed = row.get("gates_passed")
    total = row.get("gates_total")
    if passed is None:
        return 0, 0
    return int(passed), int(total or 0)


def signal_economics(win: bool, price_usd: float, fee_rate: float) -> dict:
    """Per-contract economics of one settled signal held to settlement.

    A Kalshi contract pays $1.00 if the held side wins, $0 otherwise::

        cost      = price
        gross_pc  = payoff - price
        fee_pc    = fee_rate * price * (1 - price)     (ASSUMED, project-wide)
        net_pc    = gross_pc - fee_pc
        roi       = net_pc / price        (win: ~+(1-p)/p, loss: ~-1-fee/p)
    """
    price = float(price_usd)
    if not 0.0 < price < 1.0:
        raise ValueError(f"price_usd must be in (0,1) for settlement economics, got {price!r}")
    fee = fee_per_contract(price, fee_rate)
    gross = (1.0 if win else 0.0) - price
    net = gross - fee
    return {
        "cost_usd": round(price, 6),
        "gross_pc": round(gross, 6),
        "fee_pc": round(fee, 6),
        "net_pc": round(net, 6),
        "roi": round(net / price, 6),
    }


def enrich(row: dict, fee_rate: float) -> dict:
    """Add gates counts, per-contract economics and ranking fields to a
    settled signal row (must carry ``win``). Returns a new dict."""
    out = dict(row)
    price = float(row["price_usd"])
    out["price_usd"] = price
    econ = signal_economics(bool(row["win"]), price, fee_rate)
    out.update(econ)
    out["outcome"] = "WIN" if row["win"] else "LOSS"
    passed, total = gates_counts(row)
    out["gates_passed"], out["gates_total"] = passed, total
    p = row.get("model_prob")
    out["model_prob"] = float(p) if p is not None else None
    out["market_prob"] = float(row["market_prob"]) if row.get("market_prob") is not None else None
    # Claimed edge recomputed with the same fee so claimed-vs-realized is fair.
    out["claimed_ev_pc"] = (
        round(ev_per_contract(out["model_prob"], price, fee_rate), 6)
        if out["model_prob"] is not None else None
    )
    out["edge_prob"] = (
        round(out["model_prob"] - price, 6) if out["model_prob"] is not None else None
    )
    out["price_bucket"] = price_bucket(price)
    out["edge_bucket"] = edge_bucket(out["edge_prob"])
    out["model_bucket"] = model_bucket(out["model_prob"])
    return out


def dedup_signals(rows: list[dict], *, key=("ticker", "side", "strategy_id")) -> list[dict]:
    """First signal per (ticker, side, strategy): earliest ts, tie lowest id.

    Deterministic and order-independent. The same leg re-emitted in a later
    cycle is the same bet seen twice, not two bets.
    """
    best: dict[tuple, dict] = {}
    for r in rows:
        k = tuple(r.get(f) for f in key)
        cur = best.get(k)
        cand_key = (r.get("ts") if r.get("ts") is not None else float("inf"), r.get("id") or 0)
        if cur is None:
            best[k] = r
        else:
            cur_key = (cur.get("ts") if cur.get("ts") is not None else float("inf"), cur.get("id") or 0)
            if cand_key < cur_key:
                best[k] = r
    return sorted(best.values(), key=lambda r: (r.get("ts") or 0, r.get("id") or 0))


def price_bucket(price: float) -> str:
    if price < 0.10:
        return "<$0.10"
    if price < 0.30:
        return "$0.10-0.30"
    if price < 0.50:
        return "$0.30-0.50"
    if price < 0.70:
        return "$0.50-0.70"
    return ">$0.70"


PRICE_BUCKET_ORDER = ["<$0.10", "$0.10-0.30", "$0.30-0.50", "$0.50-0.70", ">$0.70"]


def edge_bucket(edge: float | None) -> str:
    """Claimed edge = model_prob - entry price."""
    if edge is None:
        return "unknown"
    if edge < 0:
        return "edge<0"
    if edge < 0.03:
        return "edge 0-0.03"
    if edge < 0.10:
        return "edge 0.03-0.10"
    return "edge>0.10"


EDGE_BUCKET_ORDER = ["edge<0", "edge 0-0.03", "edge 0.03-0.10", "edge>0.10", "unknown"]


def model_bucket(p: float | None) -> str:
    if p is None:
        return "unknown"
    if p < 0.30:
        return "model<0.30"
    if p < 0.40:
        return "model 0.30-0.40"
    if p < 0.50:
        return "model 0.40-0.50"
    if p < 0.60:
        return "model 0.50-0.60"
    return "model>0.60"


MODEL_BUCKET_ORDER = ["model<0.30", "model 0.30-0.40", "model 0.40-0.50",
                      "model 0.50-0.60", "model>0.60", "unknown"]


def wilson_ci(wins: int, n: int, z: float = 1.959964) -> tuple[float | None, float | None]:
    """95% Wilson score interval for a win rate (honest at small n)."""
    if n <= 0:
        return None, None
    p = wins / n
    denom = 1.0 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)


def confidence_label(n: int, n_games: int,
                     min_ranked_n: int = DEFAULT_MIN_RANKED_N,
                     min_ranked_games: int = DEFAULT_MIN_RANKED_GAMES) -> str:
    """Evidence tier for a group. RANKED needs breadth, not just count:
    30 signals from 14 games are 14 almost-independent outcomes or fewer."""
    if n <= 0:
        return "NO_EVIDENCE"
    if n >= min_ranked_n and n_games >= min_ranked_games:
        return "RANKED"
    if n >= 10:
        return "PROVISIONAL"
    return "MICRO"


def _max_drawdown_ordered(rows: list[dict]) -> float:
    """Max peak-to-trough fall of cumulative net PnL (settlement-time order)."""
    peak, cum, worst = 0.0, 0.0, 0.0
    for r in sorted(rows, key=lambda x: (x.get("evidence_ts") or x.get("ts") or 0, x.get("id") or 0)):
        cum += float(r["net_pc"])
        peak = max(peak, cum)
        worst = max(worst, peak - cum)
    return round(worst, 4)


def summarize_group(name: str, rows: list[dict], n_raw: int | None = None,
                    min_ranked_n: int = DEFAULT_MIN_RANKED_N,
                    min_ranked_games: int = DEFAULT_MIN_RANKED_GAMES) -> dict:
    """ROI summary for one group of ENRICHED (deduped) settled signals.

    ``rows`` must already carry economics from :func:`enrich`.
    ``n_raw`` is the pre-dedup count, reported so duplication is visible.
    """
    n = len(rows)
    games = len({r.get("game_id") for r in rows if r.get("game_id")})
    wins = sum(1 for r in rows if r["win"])
    cost = round(sum(float(r["cost_usd"]) for r in rows), 4)
    gross = round(sum(float(r["gross_pc"]) for r in rows), 4)
    fees = round(sum(float(r["fee_pc"]) for r in rows), 4)
    net = round(sum(float(r["net_pc"]) for r in rows), 4)
    rois = [float(r["roi"]) for r in rows]
    t_stat, p_val = None, None
    if n >= 2:
        sd = statistics.stdev(rois)
        if sd > 0:
            t_stat = round(statistics.fmean(rois) / (sd / math.sqrt(n)), 4)
            p_val = t_two_sided_p(t_stat, n - 1)
    # Walk-forward halves by signal time (the anti-overfit guard used by the
    # settlement replay: both halves must stand on their own).
    halves = []
    if n:
        ts_sorted = sorted((float(r["ts"]) for r in rows if r.get("ts") is not None))
        med = statistics.median(ts_sorted) if ts_sorted else None
        for label, part in (("H1(first half by time)", [r for r in rows if med is None or (r.get("ts") or 0) < med]),
                            ("H2(second half by time)", [r for r in rows if med is not None and (r.get("ts") or 0) >= med])):
            c = sum(float(r["cost_usd"]) for r in part)
            halves.append({
                "half": label, "n": len(part),
                "win_rate": round(sum(1 for r in part if r["win"]) / len(part), 4) if part else None,
                "net_usd": round(sum(float(r["net_pc"]) for r in part), 4),
                "roi_pct": round(100 * sum(float(r["net_pc"]) for r in part) / c, 2) if c > 0 else None,
            })
    stable = bool(halves) and all(h["n"] >= 3 and h["net_usd"] > 0 for h in halves)
    lo, hi = wilson_ci(wins, n)
    return {
        "group": name,
        "confidence": confidence_label(n, games, min_ranked_n, min_ranked_games),
        "n_signals_raw": n_raw if n_raw is not None else n,
        "n_settled_deduped": n,
        "n_games": games,
        "wins": wins,
        "losses": n - wins,
        "win_rate": round(wins / n, 4) if n else None,
        "win_rate_ci95": [lo, hi],
        "avg_price_usd": round(statistics.fmean(float(r["price_usd"]) for r in rows), 4) if n else None,
        "avg_claimed_ev_pc": round(statistics.fmean(float(r["claimed_ev_pc"]) for r in rows), 4)
            if n and all(r.get("claimed_ev_pc") is not None for r in rows) else None,
        "cost_usd_1contract_each": cost if n else None,
        "gross_usd_1contract_each": gross if n else None,
        "fees_usd_assumed": fees if n else None,
        "net_usd_1contract_each": net if n else None,
        "roi_net_pct": round(100 * net / cost, 2) if n and cost > 0 else None,
        "roi_gross_pct": round(100 * gross / cost, 2) if n and cost > 0 else None,
        "ev_realized_pc": round(net / n, 4) if n else None,
        "mean_roi_per_signal_pct": round(100 * statistics.fmean(rois), 2) if n else None,
        "t_stat_on_roi": t_stat,
        "p_value_twoway": round(p_val, 6) if p_val is not None else None,
        "max_drawdown_usd_1c": _max_drawdown_ordered(rows) if n else None,
        "halves": halves,
        "stable_both_halves": stable,
    }


def rank_groups(groups: dict[str, list[dict]], raw_counts: dict[str, int] | None = None,
                min_ranked_n: int = DEFAULT_MIN_RANKED_N,
                min_ranked_games: int = DEFAULT_MIN_RANKED_GAMES) -> list[dict]:
    """Summarize and rank groups by ROI.

    Order: RANKED groups first, then PROVISIONAL, then MICRO, then
    NO_EVIDENCE; inside a tier by ROI (net) descending, then net dollars,
    then n, then name — fully deterministic. A lucky MICRO group can
    therefore never outrank a RANKED one.
    """
    raw_counts = raw_counts or {}
    out = [summarize_group(name, rows, n_raw=raw_counts.get(name),
                           min_ranked_n=min_ranked_n, min_ranked_games=min_ranked_games)
           for name, rows in groups.items()]

    def sort_key(r: dict):
        roi = r["roi_net_pct"] if r["roi_net_pct"] is not None else float("-inf")
        net = r["net_usd_1contract_each"] if r["net_usd_1contract_each"] is not None else float("-inf")
        return (CONFIDENCE_ORDER.get(r["confidence"], 9), -roi, -net,
                -r["n_settled_deduped"], r["group"])

    out.sort(key=sort_key)
    for i, r in enumerate(out, 1):
        r["roi_rank"] = i
    return out


def grouped(rows: list[dict]) -> dict[str, dict[str, list[dict]]]:
    """Bucket enriched rows by each ranking dimension (values -> row lists)."""

    def bucket(keyfn):
        buckets: dict[str, list[dict]] = defaultdict(list)
        for r in rows:
            buckets[str(keyfn(r))].append(r)
        return dict(buckets)

    return {
        "by_strategy": bucket(lambda r: r.get("strategy_id") or "UNKNOWN"),
        "by_decision": bucket(lambda r: r.get("decision") or "UNKNOWN"),
        "by_league": bucket(lambda r: r.get("league") or "UNKNOWN"),
        "by_gates_passed": bucket(lambda r: f"{r['gates_passed']} of {r['gates_total'] or 10}"),
        "by_price_bucket": bucket(lambda r: r["price_bucket"]),
        "by_edge_bucket": bucket(lambda r: r["edge_bucket"]),
        "by_model_bucket": bucket(lambda r: r["model_bucket"]),
    }


def raw_group_counts(raw_rows: list[dict], keyfn) -> dict[str, int]:
    counts: Counter = Counter(str(keyfn(r)) for r in raw_rows)
    return dict(counts)


# --------------------------------------------------------------------------
# Gate-count sweep (small on purpose: k = 5..10, emitting-style hard gates)
# --------------------------------------------------------------------------

def gate_sweep_configs() -> list[GateConfig]:
    """Six configs only — 'does requiring MORE total gates help?' — varying
    k alone (hard gates provenance+risk always on; no EV/disagreement/price
    filters, so the axis under test is pure gate count). Deliberately NOT
    the 144-config search in settlement_replay (which is where data-mined
    winners go to be Bonferroni-corrected) and NOT the emitting config
    (stored-BET baseline covers emitted behavior). Economics are
    1-contract deduped (see module docstring for how this differs from
    the replay's ladder stakes)."""
    return [
        GateConfig(name=f"k{k}|prov+risk-only",
                   required_passes=k, hard_gates=("provenance", "risk_limits"),
                   min_ev_usd=0.0, max_disagreement=None, min_entry_price_usd=0.0)
        for k in (5, 6, 7, 8, 9, 10)
    ]


def run_gate_sweep(deduped_rows: list[dict], raw_rows: list[dict],
                   fee_rate: float,
                   min_ranked_n: int = DEFAULT_MIN_RANKED_N,
                   min_ranked_games: int = DEFAULT_MIN_RANKED_GAMES) -> list[dict]:
    alpha = 0.05 / 6
    out = []
    for cfg in gate_sweep_configs():
        rows = [r for r in deduped_rows if signal_qualifies(r, cfg)]
        raw_n = sum(1 for r in raw_rows if signal_qualifies(r, cfg))
        summ = summarize_group(cfg.name, rows, n_raw=raw_n,
                               min_ranked_n=min_ranked_n, min_ranked_games=min_ranked_games)
        summ["config"] = cfg.name
        summ["description"] = cfg.describe()
        summ["required_passes"] = cfg.required_passes
        summ["bonferroni_alpha_6"] = round(alpha, 6)
        summ["significant_bonferroni6"] = bool(
            summ["p_value_twoway"] is not None and summ["p_value_twoway"] < alpha)
        out.append(summ)
    return out


# --------------------------------------------------------------------------
# DB loading (read-only) + payload assembly
# --------------------------------------------------------------------------

def _sha256_file(path: Path) -> str | None:
    if not path.exists():
        return None
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_settled_signals(db_path: Path, finals_db_path: Path | None,
                         fee_rate: float) -> dict:
    """Load signals, resolve settlements with the frozen resolver, enrich.

    Returns {settled_raw (enriched, pre-dedup), coverage counts, league map,
    inputs_for_hash}. Seed-synthetic and lookahead signals are excluded by
    the resolver and counted in coverage — never silently dropped.
    """
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        signals = load_signals(conn)
        want_finals = finals_db_path is not None and Path(finals_db_path).exists()
        ctx = build_settlement_index(conn, finals_db_path if want_finals else None,
                                     want_finals=want_finals)
        league_by_game = {}
        try:
            league_by_game = {r["game_id"]: r["league"] for r in conn.execute(
                "SELECT game_id, league FROM games").fetchall()}
        except sqlite3.Error:
            league_by_game = {}
        demo_trades = load_demo_trades(conn)
    finally:
        conn.close()

    sources = ("resolutions", "finals") if want_finals else ("resolutions",)
    counts: Counter = Counter()
    settled_raw: list[dict] = []
    for sig in signals:
        status, detail = resolve_signal(sig, ctx, sources=sources, seed_exclude=True)
        if status == "settled" and not (sig.get("price_usd") is not None
                                        and 0.0 < float(sig["price_usd"]) < 1.0):
            status, detail = "bad_price", {}
        counts[status] += 1
        if status != "settled":
            continue
        row = dict(sig)
        row.update(detail)
        row["league"] = league_by_game.get(row.get("game_id") or "") or "UNKNOWN"
        settled_raw.append(enrich(row, fee_rate))

    # Inputs hash: everything the numbers depend on, canonically serialized.
    sig_inputs = []
    for s in signals:
        passed, total = gates_counts(s)
        sig_inputs.append([s.get("id"), s.get("ticker"), s.get("side"), s.get("strategy_id"),
                           s.get("game_id"), s.get("ts"), s.get("price_usd"),
                           s.get("model_prob"), s.get("market_prob"), s.get("decision"),
                           passed, total])
    res_inputs = []
    for t in sorted({s.get("ticker") for s in signals if s.get("ticker")}):
        res = ctx["resolutions"].get(t)
        res_inputs.append([t, res.get("result"), res.get("settlement_ts"), res.get("close_time")]
                          if res else [t, None, None, None])
    game_inputs = []
    for gid in sorted({s.get("game_id") for s in signals if s.get("game_id")}):
        g = ctx["games"].get(gid)
        game_inputs.append([gid, g.get("status"), g.get("source"), g.get("home_score"),
                            g.get("away_score"), g.get("retrieved_at")] if g else [gid, None, None, None, None, None])
    trade_inputs = [[t.get(k) for k in ("id", "signal_id", "ticker", "side", "contracts",
                                        "price_usd", "strategy_id", "status", "pnl_usd", "settled_at")]
                    for t in sorted(demo_trades, key=lambda x: x.get("id") or 0)]
    finals_sha = _sha256_file(Path(finals_db_path)) if want_finals else None

    return {
        "signals_total": len(signals),
        "settled_raw": settled_raw,
        "coverage_counts": dict(counts),
        "demo_trades": demo_trades,
        "settlement_sources": list(sources),
        "inputs_for_hash": {
            "signals": sig_inputs,
            "resolutions_for_signal_tickers": res_inputs,
            "games_for_signals": game_inputs,
            "demo_trades": trade_inputs,
            "finals_db_sha256": finals_sha,
            "fee_rate": fee_rate,
            "dedup_rule": DEDUP_RULE_VERSION,
        },
    }


def payload_sha256(payload_core: dict) -> str:
    """SHA-256 over the canonical payload (generated_at/command excluded)."""
    canon = {k: v for k, v in payload_core.items()
             if k not in ("meta",)}
    meta = {k: v for k, v in payload_core.get("meta", {}).items()
            if k not in ("generated_at", "command", "payload_sha256")}
    blob = json.dumps({"meta": meta, "core": canon}, sort_keys=True,
                      separators=(",", ":")).encode()
    return hashlib.sha256(blob).hexdigest()


def build_payload(loaded: dict, *, db_path: Path, finals_db_path: Path | None,
                  fee_rate: float, min_ranked_n: int, min_ranked_games: int,
                  generated_at: str, command: str) -> dict:
    """Assemble the full ranking payload from loaded (already enriched) rows.

    Pure with respect to ``loaded`` — tests drive this with synthetic rows
    by constructing the same shape (settled_raw enriched, demo_trades as
    dicts acceptable to ``leaderboard.metrics_for``, coverage counts).
    """
    raw_rows = loaded["settled_raw"]
    deduped = dedup_signals(raw_rows)
    groups = grouped(deduped)
    raw_groups = grouped([{**r, "gates_passed": r["gates_passed"],
                            "gates_total": r["gates_total"]} for r in raw_rows])

    def raw_counts(dim: str) -> dict[str, int]:
        return {k: len(v) for k, v in raw_groups[dim].items()}

    ranked = {
        dim: rank_groups(rows, raw_counts(dim), min_ranked_n, min_ranked_games)
        for dim, rows in groups.items()
    }

    # Natural-order views for bucket tables (trend reading); roi_rank field
    # inside each row still carries the ROI order.
    def natural(dim: str, order: list[str]) -> list[dict]:
        by_name = {r["group"]: r for r in ranked[dim]}
        return [by_name[o] for o in order if o in by_name]

    by_gates_order = sorted(ranked["by_gates_passed"],
                            key=lambda r: int(r["group"].split(" ")[0]))

    sweep = run_gate_sweep(deduped, raw_rows, fee_rate, min_ranked_n, min_ranked_games)

    baselines = {
        "ALL_deduped": summarize_group("ALL deduped settled signals (1 contract each)",
                                       deduped, n_raw=len(raw_rows),
                                       min_ranked_n=min_ranked_n, min_ranked_games=min_ranked_games),
        "STORED_BET_deduped": summarize_group(
            "Stored BET signals only (decision=BET as emitted)",
            [r for r in deduped if r.get("decision") == "BET"],
            n_raw=sum(1 for r in raw_rows if r.get("decision") == "BET"),
            min_ranked_n=min_ranked_n, min_ranked_games=min_ranked_games),
        "STORED_REJECT_as_bets": summarize_group(
            "Stored REJECT signals, had they been bet (1 contract each)",
            [r for r in deduped if r.get("decision") != "BET"],
            n_raw=sum(1 for r in raw_rows if r.get("decision") != "BET"),
            min_ranked_n=min_ranked_n, min_ranked_games=min_ranked_games),
    }

    # Actual demo book (separate book — reuse leaderboard metrics verbatim).
    demo_trades = loaded.get("demo_trades") or []
    demo_by_strategy: dict[str, list[dict]] = defaultdict(list)
    for t in demo_trades:
        demo_by_strategy[t.get("strategy_id") or "UNKNOWN"].append(t)
    demo_book = {
        "overall": demo_metrics_for(list(demo_trades)) if demo_trades else None,
        "by_strategy": {sid: demo_metrics_for(rows)
                        for sid, rows in sorted(demo_by_strategy.items())},
        "note": ("Recorded demo exits (trades.status closed/settled with pnl_usd). "
                 "Resting/executed trades are exposure, not results. Never add to replay numbers."),
    }

    coverage = {
        **loaded.get("coverage_counts", {}),
        "signals_total": loaded.get("signals_total", len(raw_rows)),
        "settled_raw_signals": len(raw_rows),
        "settled_deduped_signals": len(deduped),
        "duplicate_signals_removed": len(raw_rows) - len(deduped),
        "distinct_games_settled_deduped": len({r.get("game_id") for r in deduped if r.get("game_id")}),
        "distinct_tickers_settled_deduped": len({r.get("ticker") for r in deduped if r.get("ticker")}),
        "settled_share_of_nonseed_signals": None,
    }
    nonseed = coverage["signals_total"] - coverage.get("seed_excluded", 0)
    if nonseed > 0:
        coverage["settled_share_of_nonseed_signals"] = round(len(raw_rows) / nonseed, 4)

    warnings = []
    if coverage["settled_share_of_nonseed_signals"] is not None and coverage["settled_share_of_nonseed_signals"] < 0.5:
        warnings.append("Less than half of non-seed signals could be settled; ROI below "
                        "describes the settled subset only and may not generalize to unresolved signals.")
    if any(str(r.get("side")).lower() == "no" for r in deduped):
        warnings.append("side=no signals are present: price_usd is treated as the held-side "
                        "price (the settlement_replay convention). Verify before trusting those rows.")
    if coverage["duplicate_signals_removed"]:
        warnings.append(f"{coverage['duplicate_signals_removed']} duplicate settled signal(s) removed by "
                        f"dedup ({DEDUP_RULE_VERSION}); raw-count ROI would double-count those outcomes.")
    all_conf = baselines["ALL_deduped"]["confidence"]
    if all_conf != "RANKED":
        warnings.append(f"Overall evidence tier is {all_conf}: treat every ROI in this report as "
                        "provisional until more distinct settled games accumulate.")

    db_sha = _sha256_file(Path(db_path)) if db_path else None
    finals_sha = _sha256_file(Path(finals_db_path)) if finals_db_path else None
    meta = {
        "generated_at": generated_at,
        "command": command,
        "db_path": str(db_path),
        "db_sha256": db_sha,
        "finals_db_path": str(finals_db_path) if finals_db_path else None,
        "finals_db_sha256": finals_sha,
        "fee_rate": fee_rate,
        "fee_formula": "fee per contract = fee_rate * price * (1-price)  [ASSUMED project-wide]",
        "min_ranked_n_deduped": min_ranked_n,
        "min_ranked_games": min_ranked_games,
        "dedup_rule": DEDUP_RULE_VERSION,
        "settlement_priority": "S1 Kalshi resolution > S3 main-DB final > S2 ESPN final (frozen resolver)",
        "economics": "1 contract per deduped settled signal at stored price_usd, held to settlement",
        "python": sys.version.split()[0],
    }
    payload: dict = {
        "meta": meta,
        "coverage": coverage,
        "baselines": baselines,
        "demo_book": demo_book,
        "rankings": {
            "by_strategy_roi_ranked": ranked["by_strategy"],
            "by_decision": ranked["by_decision"],
            "by_league_roi_ranked": ranked["by_league"],
            "by_gates_passed_natural_order": by_gates_order,
            "by_price_bucket_natural_order": natural("by_price_bucket", PRICE_BUCKET_ORDER),
            "by_edge_bucket_natural_order": natural("by_edge_bucket", EDGE_BUCKET_ORDER),
            "by_model_bucket_natural_order": natural("by_model_bucket", MODEL_BUCKET_ORDER),
        },
        "gate_sweep_k5_to_k10": sweep,
        "warnings": warnings,
        "signals_deduped_sorted_by_roi": sorted(
            [_signal_record(r, i + 1) for i, r in
             enumerate(sorted(deduped, key=lambda x: (-float(x["roi"]), x.get("id") or 0)))],
            key=lambda r: r["roi_rank_by_roi"]),
    }
    payload["meta"]["inputs_sha256"] = hashlib.sha256(json.dumps(
        loaded.get("inputs_for_hash", {}), sort_keys=True, separators=(",", ":"),
        default=str).encode()).hexdigest()
    payload["meta"]["payload_sha256"] = payload_sha256(payload)
    return payload


def _signal_record(r: dict, roi_rank: int) -> dict:
    return {
        "roi_rank_by_roi": roi_rank,
        "signal_id": r.get("id"),
        "ts": iso(r.get("ts")),
        "ticker": r.get("ticker"),
        "side": r.get("side"),
        "strategy_id": r.get("strategy_id"),
        "decision": r.get("decision"),
        "league": r.get("league"),
        "game_id": r.get("game_id"),
        "gates_passed": r.get("gates_passed"),
        "gates_total": r.get("gates_total"),
        "price_usd": r.get("price_usd"),
        "model_prob": round(float(r["model_prob"]), 4) if r.get("model_prob") is not None else None,
        "market_prob": round(float(r["market_prob"]), 4) if r.get("market_prob") is not None else None,
        "claimed_ev_pc": r.get("claimed_ev_pc"),
        "edge_prob": r.get("edge_prob"),
        "outcome": r.get("outcome"),
        "win": bool(r.get("win")),
        "gross_pc": r.get("gross_pc"),
        "fee_pc": r.get("fee_pc"),
        "net_pc": r.get("net_pc"),
        "roi_pct": round(100 * float(r["roi"]), 2),
        "cost_usd_1c": r.get("cost_usd"),
        "settlement_source": r.get("source"),
        "evidence_ts": iso(r.get("evidence_ts")),
    }


# --------------------------------------------------------------------------
# Rendering (human-readable, deliberately plain)
# --------------------------------------------------------------------------

def _pct(v, digits: int = 1) -> str:
    return "—" if v is None else f"{v:.{digits}f}%"


def _money(v, digits: int = 2) -> str:
    return "—" if v is None else f"${v:+.{digits}f}"


def _money_abs(v, digits: int = 2) -> str:
    """Unsigned money for quantities that are costs/stakes/drawdowns (>= 0)."""
    return "—" if v is None else f"${abs(v):.{digits}f}"


def _pval(v) -> str:
    if v is None:
        return "—"
    return "<0.001" if v < 0.001 else f"{v:.3f}"


def _num(v, digits: int = 3) -> str:
    return "—" if v is None else f"{v:.{digits}f}"


def _group_table(rows: list[dict], first_col: str) -> list[str]:
    lines = [
        f"| {first_col} | Evidence | Settled (dedup / raw) | Games | Win rate [95% CI] | Net $ (1c each) | ROI net | EV/contract | t | p | Max DD $ |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        ci = r.get("win_rate_ci95") or [None, None]
        ci_s = f"{_pct(None if ci[0] is None else ci[0]*100)}–{_pct(None if ci[1] is None else ci[1]*100)}" \
            if ci[0] is not None else "—"
        wr = _pct(None if r["win_rate"] is None else r["win_rate"] * 100)
        lines.append(
            f"| `{r['group']}` | {r['confidence']} | {r['n_settled_deduped']} / {r['n_signals_raw']} | "
            f"{r['n_games']} | {wr} [{ci_s}] | {_money(r['net_usd_1contract_each'])} | "
            f"{_pct(r['roi_net_pct'])} | {_money(r['ev_realized_pc'], 4)} | {_num(r['t_stat_on_roi'])} | "
            f"{_pval(r['p_value_twoway'])} | {_money_abs(r['max_drawdown_usd_1c'])} |")
    if not rows:
        lines.append(f"| — | — | 0 / 0 | 0 | — | — | — | — | — | — | — |")
    return lines


def render_markdown(payload: dict) -> str:
    meta, cov = payload["meta"], payload["coverage"]
    base = payload["baselines"]["ALL_deduped"]
    bet = payload["baselines"]["STORED_BET_deduped"]
    rej = payload["baselines"]["STORED_REJECT_as_bets"]
    demo = payload["demo_book"]["overall"]
    ranked_strats = payload["rankings"]["by_strategy_roi_ranked"]
    top_ranked = next((r for r in ranked_strats if r["confidence"] == "RANKED"), None)
    top_any = ranked_strats[0] if ranked_strats else None

    L: list[str] = []
    L += [
        "# ROI RANKING — best signals by ROI (simple edition)",
        "",
        f"_Generated {meta['generated_at']} · reproducible: `{meta['command']}` · "
        f"inputs SHA-256 `{meta.get('inputs_sha256','')[:16]}…` · payload SHA-256 `{meta.get('payload_sha256','')[:16]}…`_",
        "",
        "> **Demo money only. Research report — no orders are placed by this module.**",
        "> Two books, never added together: **(A)** actual demo trades with recorded exits, "
        "**B)** hold-to-settlement replay of signals (1 contract each, fees assumed).",
        "",
        "## Bottom line (60 seconds)",
        "",
    ]
    L.append(f"- **Settled evidence:** {cov['settled_deduped_signals']} deduped settled signals "
             f"({cov['settled_raw_signals']} raw, {cov['duplicate_signals_removed']} duplicates removed) "
             f"from {cov['distinct_games_settled_deduped']} distinct games / "
             f"{cov['distinct_tickers_settled_deduped']} tickers. "
             f"Overall tier: **{base['confidence']}**.")
    if top_ranked:
        L.append(f"- **Best RANKED strategy by ROI:** `{top_ranked['group']}` at "
                 f"{_pct(top_ranked['roi_net_pct'])} net (n={top_ranked['n_settled_deduped']} deduped, "
                 f"{top_ranked['n_games']} games, t={_num(top_ranked['t_stat_on_roi'])}, p={_num(top_ranked['p_value_twoway'])}).")
    elif top_any:
        L.append(f"- **No strategy is RANKED yet** (needs ≥{meta['min_ranked_n_deduped']} deduped signals "
                 f"across ≥{meta['min_ranked_games']} games). Highest-ROI group so far is "
                 f"`{top_any['group']}` at {_pct(top_any['roi_net_pct'])} — **{top_any['confidence']}**, "
                 "a hint to investigate, not a result to promote.")
    else:
        L.append("- **No settled signals at all.** There is no realized ROI to rank yet.")
    L.append(f"- **All deduped settled signals (1 contract each):** net {_money(base['net_usd_1contract_each'])} "
             f"on {_money_abs(base['cost_usd_1contract_each'])} staked = **ROI {_pct(base['roi_net_pct'])}** "
             f"(gross {_pct(base['roi_gross_pct'])} before assumed fees), win rate "
             f"{_pct(None if base['win_rate'] is None else base['win_rate']*100)}.")
    L.append(f"- **Did the gates help?** Stored BET signals: ROI {_pct(bet['roi_net_pct'])} "
             f"(n={bet['n_settled_deduped']}). Stored REJECT signals had they been bet: "
             f"ROI {_pct(rej['roi_net_pct'])} (n={rej['n_settled_deduped']}). "
             + ("The emitted BET set outperformed rejects on the settled subset"
                if (bet['roi_net_pct'] is not None and rej['roi_net_pct'] is not None and bet['roi_net_pct'] > rej['roi_net_pct'])
                else "The emitted BET set did NOT outperform rejects on the settled subset — see §3 before trusting the gate bar")
             + (", but neither set is statistically distinguishable from zero ROI yet (p-values in §3)."
                if (bet['p_value_twoway'] is None or bet['p_value_twoway'] > 0.05)
                and (rej['p_value_twoway'] is None or rej['p_value_twoway'] > 0.05) else "."))
    if demo:
        L.append(f"- **Actual demo book (recorded exits only):** {demo['n_settled']} settled/closed of "
                 f"{demo['n_trades']} trades, net {_money(demo['total_pnl_usd'])}, "
                 f"ROI {_pct(None if demo['roi'] is None else demo['roi']*100)} on "
                 f"{_money_abs(demo['staked_usd'])} staked ({demo['status']}). "
                 f"{demo['n_resting']} trade(s) resting/executed are exposure, not results.")
    else:
        L.append("- **Actual demo book:** no demo trades in DB.")
    for w in payload.get("warnings", []):
        L.append(f"- ⚠️ {w}")
    L += [
        "",
        "## How to reproduce (copy-paste)",
        "",
        "```bash",
        meta["command"],
        "# verify the committed outputs still match the DB (exit 0 = match):",
        meta["command"] + " --verify",
        "```",
        "",
        f"Inputs: DB `{meta['db_path']}` (SHA-256 `{str(meta.get('db_sha256'))[:16]}…`), "
        f"finals DB `{meta.get('finals_db_path')}` (SHA-256 `{str(meta.get('finals_db_sha256'))[:16]}…`), "
        f"fee rate {meta['fee_rate']} with formula `{meta['fee_formula']}`. "
        "The DB is opened read-only; nothing is written to it. "
        f"Outputs: `reports/ROI_RANKING.md` (this file), `reports/roi_ranking.json`, `reports/roi_signals.csv`.",
        "",
        "## How to read this (definitions in plain English)",
        "",
        "| Term | Meaning here |",
        "|---|---|",
        "| ROI (net) | Net profit ÷ money staked, after assumed fees. +10% means $1.10 back per $1 staked. |",
        "| 1 contract each | Every deduped settled signal scored as one $price contract held to settlement — signal quality, not stake size. |",
        f"| Deduped | First signal per (ticker, side, strategy). Re-emissions of the same leg in later cycles count once. Rule: `{DEDUP_RULE_VERSION}`. |",
        f"| RANKED / PROVISIONAL / MICRO | Evidence tier. RANKED needs ≥{meta['min_ranked_n_deduped']} deduped settled signals across ≥{meta['min_ranked_games']} distinct games; below that a group can look brilliant by luck and is sorted below RANKED groups. |",
        "| Games | Distinct games behind the signals. Both legs of one game are near-mirror bets, so 51 signals from 14 games is ~14 independent outcomes, not 51. |",
        "| t / p | One-sample t-test on per-signal ROI (is mean ROI distinguishable from 0?). Small n ⇒ large p ⇒ 'not proven', whatever the ROI %. |",
        "| Claimed EV | What the model hoped at decision time (model_prob − price − fee). Compared with realized EV/contract in §4 to check calibration. |",
        "",
        "## 1. Headline ranking — strategies by realized ROI (deduped, 1 contract each)",
        "",
        *_group_table(ranked_strats, "Strategy (ROI-ranked within tier)"),
        "",
        "## 2. Actual demo trades book (recorded exits — separate book, do not add to §1)",
        "",
    ]
    if demo:
        L += [
            f"Overall: {demo['n_settled']} settled/closed, {demo['n_resting']} resting/open, "
            f"net {_money(demo['total_pnl_usd'])} on {_money_abs(demo['staked_usd'])} staked, "
            f"ROI {_pct(None if demo['roi'] is None else demo['roi']*100)}, win rate "
            f"{_pct(None if demo['win_rate'] is None else demo['win_rate']*100)} ({demo['status']}).",
            "",
            "| Strategy | Trades | Settled | Resting | Win rate | Net $ | ROI | Status |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for sid, m in payload["demo_book"]["by_strategy"].items():
            L.append(f"| `{sid}` | {m['n_trades']} | {m['n_settled']} | {m['n_resting']} | "
                     f"{_pct(None if m['win_rate'] is None else m['win_rate']*100)} | {_money(m['total_pnl_usd'])} | "
                     f"{_pct(None if m['roi'] is None else m['roi']*100)} | {m['status']} |")
    else:
        L.append("No demo trades recorded in the DB.")
    L += [
        "",
        "## 3. Did the validation gates help?",
        "",
        "Stored decision (deduped settled signals, 1 contract each):",
        "",
        *_group_table(payload["rankings"]["by_decision"], "Stored decision"),
        "",
        "By gates passed (natural order — look for a trend, not a single lucky row):",
        "",
        *_group_table(payload["rankings"]["by_gates_passed_natural_order"], "Gates passed"),
        "",
        "Gate-count sweep (only k varies: hard gates provenance+risk always required, no EV/disagreement/price "
        "filters; deduped 1-contract economics; Bonferroni over these 6 only):",
        "",
        "| Config | Evidence | Dedup / raw | Games | Win rate | Net $ | ROI net | t | p | Bonferroni-sig | Stable halves |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for s in payload["gate_sweep_k5_to_k10"]:
        L.append(f"| `{s['config']}` | {s['confidence']} | {s['n_settled_deduped']} / {s['n_signals_raw']} | "
                 f"{s['n_games']} | {_pct(None if s['win_rate'] is None else s['win_rate']*100)} | "
                 f"{_money(s['net_usd_1contract_each'])} | {_pct(s['roi_net_pct'])} | {_num(s['t_stat_on_roi'])} | "
                 f"{_pval(s['p_value_twoway'])} | {'yes' if s['significant_bonferroni6'] else 'no'} | "
                 f"{'yes' if s['stable_both_halves'] else 'no'} |")
    L += [
        "",
        "If consecutive sweep rows are identical, the hard gates — not the count k — are what binds: "
        "raising the required count changed nothing until the rows that pass the hard gates ran out. "
        "Read the sweep as 'hard gates + count', never as count alone.",
    ]
    L += [
        "",
        "## 4. Where did ROI come from? (price, claimed edge, model confidence, league)",
        "",
        "By entry price:",
        "",
        *_group_table(payload["rankings"]["by_price_bucket_natural_order"], "Entry price"),
        "",
        "By claimed edge at decision time (model_prob − entry price) — does claiming more edge pay more?",
        "",
        *_group_table(payload["rankings"]["by_edge_bucket_natural_order"], "Claimed edge"),
        "",
        "By model probability (calibration view):",
        "",
        *_group_table(payload["rankings"]["by_model_bucket_natural_order"], "Model prob"),
        "",
        "By league (ROI-ranked within tier):",
        "",
        *_group_table(payload["rankings"]["by_league_roi_ranked"], "League"),
        "",
        "## 5. Per-signal league table (audit list — winners are luck, not edge)",
        "",
        "Top 10 and bottom 5 of the deduped settled signals by single-signal ROI. "
        "Every deduped settled signal ranked by its single realized ROI lives in "
        "`reports/roi_signals.csv`. The top of that list is mostly cheap contracts that happened "
        f"to win (a $0.10 winner shows +800% ROI by arithmetic). Use it to audit individual calls, "
        "not to pick 'best signals' — §1–§4 group rankings are the ranking.",
        "",
        "| ROI rank | Signal | Ticker (side) | Strategy | Price | Model p | Claimed EV/ctr | Gates | Outcome | Net/ctr | ROI |",
        "|---:|---|---|---|---|---|---|---|---|---|---|",
    ]
    sigs = payload["signals_deduped_sorted_by_roi"]
    shown = sigs[:10] + ([None] + sigs[-5:] if len(sigs) > 15 else [])
    for i, s in enumerate(shown):
        if s is None:
            L.append("| … | … | … | … | … | … | … | … | … | … | … |")
            continue
        L.append(f"| {s['roi_rank_by_roi']} | {s['signal_id']} | `{s['ticker']}` ({s['side']}) | "
                 f"`{s['strategy_id']}` | ${s['price_usd']:.2f} | {_num(s['model_prob'], 3)} | "
                 f"{_money(s['claimed_ev_pc'], 4)} | {s['gates_passed']}/{s['gates_total']} | {s['outcome']} | "
                 f"{_money(s['net_pc'], 4)} | {_pct(s['roi_pct'])} |")
    if not sigs:
        L.append("| — | no deduped settled signals | | | | | | | | | |")
    L += [
        "",
        "## 6. Coverage & honesty checks",
        "",
        "| Funnel step | Count |",
        "|---|---:|",
    ]
    for k in ("signals_total", "seed_excluded", "settled_raw_signals",
              "duplicate_signals_removed", "settled_deduped_signals",
              "distinct_games_settled_deduped", "distinct_tickers_settled_deduped",
              "unresolved_no_evidence", "lookahead", "bad_price", "bad_result"):
        if k in cov:
            L.append(f"| {k} | {cov[k]} |")
    share = cov.get("settled_share_of_nonseed_signals")
    L += [
        f"| settled share of non-seed signals | {(_num(share,3) if share is not None else '—')} |",
        "",
        "- Settlements come from the frozen resolver (Kalshi resolution first, then verified finals); "
        "seed-synthetic signals are excluded and lookahead-tainted matches are dropped, counted above.",
        "- ROI is computed only on the settled subset. If unresolved signals differ systematically "
        "(e.g. voided or unrecorded games), settled ROI is a biased estimate — the share above shows how much was settled.",
        "- Fees are ASSUMED at the project-wide rate in the header, not read from fill receipts; gross ROI is shown alongside net.",
        "- The 144-configuration grid with staking-ladder economics and Bonferroni correction lives in "
        "`reports/SETTLEMENT_REPLAY__sh5b82e809.md` (regenerated by `savehumanity.settlement_replay__sh5b82e809`). "
        "This report deliberately does not re-rank 144 configs: with few settled games, the top of such a grid is noise.",
        "- Walk-forward check: each group's two time halves are in `roi_ranking.json` (`halves`); "
        "`stable_both_halves` requires both halves to have n≥3 and positive net.",
        "",
        "## Reproducibility block",
        "",
        f"- Command: `{meta['command']}` (append `--verify` to check committed outputs match the DB).",
        f"- DB: `{meta['db_path']}` SHA-256 `{meta.get('db_sha256')}` (read-only open).",
        f"- Finals DB: `{meta.get('finals_db_path')}` SHA-256 `{meta.get('finals_db_sha256')}`.",
        f"- Inputs SHA-256: `{meta.get('inputs_sha256')}` (signals+gates, resolutions, games, demo trades, finals hash, fee, dedup rule).",
        f"- Payload SHA-256: `{meta.get('payload_sha256')}` (all numbers above; excludes only the timestamp/command).",
        f"- Fee assumption: {meta['fee_rate']} × price×(1−price) per contract (ASSUMED). Dedup: `{meta['dedup_rule']}`.",
        f"- Settlement priority: {meta['settlement_priority']}. Python {meta.get('python')}.",
        "",
        "_Previous ROI views (kept, superseded as the headline): `reports/STRATEGY_LEADERBOARD.md` "
        "(demo trades only), `reports/SETTLEMENT_REPLAY__sh5b82e809.md` (144-config replay), `reports/RANKINGS.md` (claimed-EV ranking)._",
        "",
    ]
    return "\n".join(L)


CSV_FIELDS = ["roi_rank_by_roi", "signal_id", "ts", "ticker", "side", "strategy_id", "decision",
              "league", "game_id", "gates_passed", "gates_total", "price_usd", "model_prob",
              "market_prob", "claimed_ev_pc", "edge_prob", "outcome", "win", "gross_pc",
              "fee_pc", "net_pc", "roi_pct", "cost_usd_1c", "settlement_source", "evidence_ts"]


def render_csv(payload: dict) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=CSV_FIELDS, extrasaction="ignore")
    w.writeheader()
    for r in payload["signals_deduped_sorted_by_roi"]:
        w.writerow(r)
    return buf.getvalue()


def _command_string(args) -> str:
    parts = ["python -m savehumanity.roi_ranking"]
    if args.db != "data/savehumanity.db":
        parts.append(f"--db {args.db}")
    if args.finals_db != "data/savehumanity.sqlite3":
        parts.append(f"--finals-db {args.finals_db}")
    if args.no_finals:
        parts.append("--no-finals")
    if args.fee_rate is not None:
        parts.append(f"--fee-rate {args.fee_rate}")
    if args.min_ranked_n != DEFAULT_MIN_RANKED_N:
        parts.append(f"--min-ranked-n {args.min_ranked_n}")
    if args.min_ranked_games != DEFAULT_MIN_RANKED_GAMES:
        parts.append(f"--min-ranked-games {args.min_ranked_games}")
    if args.out_dir != "reports":
        parts.append(f"--out-dir {args.out_dir}")
    return " ".join(parts)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--finals-db", default="data/savehumanity.sqlite3")
    ap.add_argument("--no-finals", action="store_true", help="resolutions only (no ESPN/main-DB finals)")
    ap.add_argument("--fee-rate", type=float, default=None, help="assumed fee rate (default: Config.fee_rate)")
    ap.add_argument("--min-ranked-n", type=int, default=DEFAULT_MIN_RANKED_N)
    ap.add_argument("--min-ranked-games", type=int, default=DEFAULT_MIN_RANKED_GAMES)
    ap.add_argument("--out-dir", default="reports")
    ap.add_argument("--verify", action="store_true",
                    help="recompute and compare payload_sha256 with the committed JSON; write nothing")
    args = ap.parse_args(argv)

    cfg = Config()
    fee_rate = cfg.fee_rate if args.fee_rate is None else float(args.fee_rate)
    db_path = Path(args.db)
    if not db_path.exists():
        print(f"ERROR: DB not found: {db_path}", file=sys.stderr)
        return 2
    finals_path = None if args.no_finals else Path(args.finals_db)
    loaded = load_settled_signals(db_path, finals_path, fee_rate)
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    payload = build_payload(
        loaded, db_path=db_path, finals_db_path=finals_path, fee_rate=fee_rate,
        min_ranked_n=args.min_ranked_n, min_ranked_games=args.min_ranked_games,
        generated_at=generated_at, command=_command_string(args))
    base = payload["baselines"]["ALL_deduped"]
    summary = (f"ROI ranking: {payload['coverage']['settled_deduped_signals']} deduped settled signals "
               f"({payload['coverage']['distinct_games_settled_deduped']} games), "
               f"ROI {_pct(base['roi_net_pct'])} net, tier {base['confidence']}, "
               f"payload_sha256={payload['meta']['payload_sha256'][:16]}…")

    out_dir = Path(args.out_dir)
    if args.verify:
        committed_path = out_dir / "roi_ranking.json"
        if not committed_path.exists():
            print(f"VERIFY FAIL: no committed payload at {committed_path}", file=sys.stderr)
            return 1
        committed = json.loads(committed_path.read_text())
        want = committed.get("meta", {}).get("payload_sha256")
        got = payload["meta"]["payload_sha256"]
        # Recompute the hash over the committed content itself too, so a
        # tampered numbers field fails even if the stored hash is untouched.
        committed_hash = payload_sha256(committed)
        if want != got or committed_hash != want:
            print(f"VERIFY FAIL: committed payload_sha256 {want} != recomputed {got} "
                  f"(committed content hashes to {committed_hash})\n"
                  f"Re-run without --verify to regenerate reports.", file=sys.stderr)
            return 1
        print(f"VERIFY OK: {summary}")
        return 0

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "ROI_RANKING.md").write_text(render_markdown(payload))
    (out_dir / "roi_ranking.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n")
    (out_dir / "roi_signals.csv").write_text(render_csv(payload))
    print(summary)
    print(f"Wrote {out_dir/'ROI_RANKING.md'}, {out_dir/'roi_ranking.json'}, {out_dir/'roi_signals.csv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

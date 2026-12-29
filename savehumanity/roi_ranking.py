"""ROI ranking: which signals made money, measured on verified outcomes?

One command, one table. It reads the canonical DB read-only, settles every
signal with the frozen SH-5B82E809-SETTLEMENT-REPLAY-v2 join rules, scores each
signal as a flat 1-contract bet at its recorded price (net of an ASSUMED fee),
ranks signal families and individual signals by ROI, and writes a plain-English
report plus machine-readable outputs with a result hash.

    python -m savehumanity.roi_ranking            # write the outputs
    python -m savehumanity.roi_ranking --check    # recompute and verify the committed run

Parameters (families, bands, minimums, bootstrap seed, fee) live only in
strategies_prereg/ROI-RANKING-v1.json, verified against its .sha256 sidecar.

Exit codes for --check:
    0  reproduces exactly from the current DB
    1  NOT REPRODUCIBLE (same DB hash, different result) or committed file inconsistent
    2  no committed run found
    3  STALE: the DB changed since the committed run (re-run and commit)
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import platform
import random
import sqlite3
import subprocess
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from .analysis import pearson
from .gate_tournament import load_signals
from .leaderboard import build_leaderboard, load_trades
from .settlement_replay__sh5b82e809 import (
    build_settlement_index,
    calibration_table,
    fee_per_contract,
    max_drawdown,
    resolve_signal,
    t_two_sided_p,
)

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / "data" / "savehumanity.db"
DEFAULT_FINALS = ROOT / "data" / "savehumanity.sqlite3"
DEFAULT_SPEC = ROOT / "strategies_prereg" / "ROI-RANKING-v1.json"
DEFAULT_REPORT = ROOT / "reports" / "ROI_RANKING.md"
DEFAULT_DATA_DIR = ROOT / "data" / "roi_ranking"

JSON_NAME = "roi_ranking.json"
CSV_NAME = "roi_signals.csv"
SEED_STATUS = "seed_excluded"

CSV_COLUMNS = [
    "signal_id", "ts_utc", "game_id", "ticker", "ticker_series", "strategy_id",
    "decision", "side", "model_prob", "market_prob", "price_usd", "ev_per_contract",
    "disagreement", "gates_passed", "gates_total", "settlement_status",
    "settlement_source", "evidence_ts_utc", "win", "gross_pc", "fee_pc", "net_pc",
    "signal_roi", "scored", "ev_band", "price_band", "disagreement_band",
]

STATUS_ORDER = {"RANKED": 0, "PROVISIONAL": 1, "NO_SETTLED": 2}


# ---------------------------------------------------------------------------
# spec + small pure helpers
# ---------------------------------------------------------------------------

def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_spec(path: Path) -> tuple[dict, str]:
    """Load the frozen spec and verify it against its .sha256 sidecar."""
    path = Path(path)
    raw = path.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    sidecar = path.with_suffix(path.suffix + ".sha256")
    if not sidecar.exists():
        raise ValueError(f"spec sidecar missing: {sidecar}")
    recorded = sidecar.read_text().split()[0]
    if recorded != sha:
        raise ValueError(f"spec hash mismatch: file {sha} != sidecar {recorded}")
    return json.loads(raw), sha


def band(value, edges: list[float], labels: list[str]) -> str:
    """Half-open bands: value < edges[0] -> labels[0]; edges[i] <= value < edges[i+1] -> labels[i+1]."""
    if value is None:
        return "missing"
    for i, edge in enumerate(edges):
        if value < edge:
            return labels[i]
    return labels[-1]


def flat_pnl(win: bool, price: float, fee_rate: float) -> dict:
    """1 contract bought at `price` on the signal side, settled at 1 or 0."""
    gross = (1.0 if win else 0.0) - price
    fee = fee_per_contract(price, fee_rate)
    net = gross - fee
    return {"gross_pc": gross, "fee_pc": fee, "net_pc": net, "signal_roi": net / price}


def cluster_bootstrap_ci(rows: list[dict], *, resamples: int, seed_label: str,
                         level: float) -> tuple[float | None, float | None]:
    """Percentile CI for group ROI (sum net / sum price), resampling GAMES.

    Signals on the same game are correlated, so the unit of resampling is the
    game (cluster), not the signal. Deterministic: seeded from a string label.
    """
    clusters: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
    for r in rows:
        c = clusters[r["cluster"]]
        c[0] += r["net_pc"]
        c[1] += r["price_usd"]
    pairs = [tuple(clusters[k]) for k in sorted(clusters)]
    if len(pairs) < 2:
        return None, None
    rng = random.Random(seed_label)
    k = len(pairs)
    stats = []
    for _ in range(resamples):
        num = den = 0.0
        for _ in range(k):
            a, b = pairs[rng.randrange(k)]
            num += a
            den += b
        if den > 0:
            stats.append(num / den)
    if not stats:
        return None, None
    stats.sort()
    lo_i = int(math.floor(((1 - level) / 2) * len(stats)))
    hi_i = min(len(stats) - 1, int(math.ceil(((1 + level) / 2) * len(stats))) - 1)
    return round(stats[lo_i], 6), round(stats[hi_i], 6)


def _verdict(status: str, ci_lo, ci_hi, p_bonf, alpha: float) -> str:
    if status == "NO_SETTLED":
        return "NO_SETTLED"
    if status == "PROVISIONAL":
        return "PROVISIONAL"
    if ci_lo is None:
        return "INCONCLUSIVE"
    if ci_lo > 0:
        return "PROFITABLE_SIGNIFICANT" if (p_bonf is not None and p_bonf < alpha) else "PROFITABLE"
    if ci_hi is not None and ci_hi < 0:
        return "UNPROFITABLE"
    return "INCONCLUSIVE"


def _series(ticker: str | None) -> str:
    t = (ticker or "").strip()
    return t.split("-")[0] if t else "UNKNOWN"


def _iso(ts) -> str | None:
    if ts is None:
        return None
    return datetime.fromtimestamp(float(ts), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _r(x, nd=6):
    return None if x is None else round(float(x), nd)


# ---------------------------------------------------------------------------
# row construction (settlement + scoring, one row per signal)
# ---------------------------------------------------------------------------

def build_rows(conn: sqlite3.Connection, finals_db_path: Path | None,
               spec: dict) -> list[dict]:
    fee_rate = float(spec["fee_rate"])
    gates_total_spec = int(spec.get("gates_total", 10))
    bands = spec["families"]
    ctx = build_settlement_index(conn, finals_db_path, want_finals=finals_db_path is not None)
    rows = []
    for s in load_signals(conn):
        status, detail = resolve_signal(s, ctx, sources=("resolutions", "finals"),
                                        seed_exclude=True)
        price = s.get("price_usd")
        if status == "settled" and not (price is not None and 0.0 < float(price) < 1.0):
            status, detail = "bad_price", {}
        gates = s.get("gates") or {}
        gp = sum(1 for v in gates.values() if v)
        gt = len(gates)
        row = {
            "signal_id": s["id"],
            "ts": float(s["ts"]) if s.get("ts") is not None else None,
            "ts_utc": _iso(s.get("ts")),
            "game_id": s.get("game_id"),
            "ticker": s.get("ticker"),
            "ticker_series": _series(s.get("ticker")),
            "strategy_id": s.get("strategy_id") or "UNKNOWN",
            "decision": s.get("decision"),
            "side": s.get("side"),
            "model_prob": _r(s.get("model_prob")),
            "market_prob": _r(s.get("market_prob")),
            "price_usd": _r(price),
            "ev_per_contract": _r(s.get("ev_per_contract")),
            "disagreement": _r(s.get("disagreement")),
            "gates_passed": gp,
            "gates_total": gt,
            "gates_label": f"{gp}/{gt}",
            "settlement_status": status,
            "settlement_source": detail.get("source"),
            "evidence_ts_utc": _iso(detail.get("evidence_ts")),
            "win": None,
            "gross_pc": None,
            "fee_pc": None,
            "net_pc": None,
            "signal_roi": None,
            "scored": False,
            "cluster": s.get("game_id") or s.get("ticker") or f"signal-{s['id']}",
        }
        if status == SEED_STATUS:
            row["scored"] = False
        if status == "settled":
            win = bool(detail["win"])
            pnl = flat_pnl(win, float(price), fee_rate)
            row.update({"win": win, "gross_pc": _r(pnl["gross_pc"]),
                        "fee_pc": _r(pnl["fee_pc"]), "net_pc": _r(pnl["net_pc"]),
                        "signal_roi": _r(pnl["signal_roi"]), "scored": True})
        row["ev_band"] = band(row["ev_per_contract"], bands["ev_band"]["edges"],
                              bands["ev_band"]["labels"])
        row["price_band"] = band(row["price_usd"], bands["price_band"]["edges"],
                                 bands["price_band"]["labels"])
        row["disagreement_band"] = band(row["disagreement"],
                                        bands["disagreement_band"]["edges"],
                                        bands["disagreement_band"]["labels"])
        if gt and gt != gates_total_spec:
            row["gate_count_note"] = f"gates_total {gt} != spec {gates_total_spec}"
        rows.append(row)
    return rows


def family_key(row: dict, cfg: dict) -> str:
    if "fields" in cfg:
        return " | ".join(str(row.get(f)) for f in cfg["fields"])
    if "edges" in cfg:
        return band(row.get(cfg["field"]), cfg["edges"], cfg["labels"])
    v = row.get(cfg["field"])
    return "missing" if v is None else str(v)


# ---------------------------------------------------------------------------
# group statistics
# ---------------------------------------------------------------------------

def group_stats(all_rows: list[dict], settled: list[dict], *, spec: dict,
                seed_label: str) -> dict:
    rk = spec["ranking"]
    inf = spec["inference"]
    n_all, n = len(all_rows), len(settled)
    out = {"n_signals": n_all, "n_settled": n, "n_games": 0, "wins": 0,
           "win_rate": None, "avg_price": None, "roi": None, "gross_roi": None,
           "net_pnl_per_contract": None, "roi_ci_low": None, "roi_ci_high": None,
           "t_stat": None, "p_value": None, "max_drawdown_per_contract": None,
           "status": "NO_SETTLED", "verdict": "NO_SETTLED"}
    if n == 0:
        return out
    settled = sorted(settled, key=lambda r: (r["ts"] or 0.0, r["signal_id"]))
    cost = sum(r["price_usd"] for r in settled)
    net = sum(r["net_pc"] for r in settled)
    gross = sum(r["gross_pc"] for r in settled)
    wins = sum(1 for r in settled if r["win"])
    games = len({r["cluster"] for r in settled})
    rois = [r["signal_roi"] for r in settled]
    t_stat = p_val = None
    if n >= 2:
        mean = sum(rois) / n
        var = sum((x - mean) ** 2 for x in rois) / (n - 1)
        sd = math.sqrt(var)
        if sd > 0:
            t_stat = mean / (sd / math.sqrt(n))
            p_val = t_two_sided_p(t_stat, n - 1)
    ci_lo, ci_hi = cluster_bootstrap_ci(settled, resamples=int(inf["bootstrap_resamples"]),
                                        seed_label=f"{inf['bootstrap_seed']}|{seed_label}",
                                        level=float(inf["ci_level"]))
    status = ("RANKED" if (n >= int(rk["min_settled_signals_to_rank"])
                           and games >= int(rk["min_distinct_games_to_rank"]))
              else "PROVISIONAL")
    out.update({
        "n_games": games,
        "wins": wins,
        "win_rate": _r(wins / n, 4),
        "avg_price": _r(cost / n, 4),
        "roi": _r(net / cost, 4) if cost > 0 else None,
        "gross_roi": _r(gross / cost, 4) if cost > 0 else None,
        "net_pnl_per_contract": _r(net, 4),
        "roi_ci_low": _r(ci_lo, 4),
        "roi_ci_high": _r(ci_hi, 4),
        "t_stat": _r(t_stat, 4),
        "p_value": _r(p_val, 6),
        "max_drawdown_per_contract": _r(max_drawdown([r["net_pc"] for r in settled]), 4),
        "status": status,
    })
    return out


def _sort_key(g: dict):
    roi = g["roi"] if g["roi"] is not None else float("-inf")
    return (STATUS_ORDER[g["status"]], -roi, -g["n_settled"], g["group"])


# ---------------------------------------------------------------------------
# event structure (matched legs) and sensitivity checks
# ---------------------------------------------------------------------------

def event_structure(scored: list[dict]) -> dict:
    """Per-game view of the legs: one entry per distinct ticker (earliest signal).

    Signals for both legs of one event are emitted repeatedly across cycles, so the
    raw signal count overstates independent bets. This view prices each leg once.
    """
    by_game: dict[str, list[dict]] = defaultdict(list)
    for r in scored:
        by_game[r["cluster"]].append(r)
    games = []
    for gid in sorted(by_game):
        rs = sorted(by_game[gid], key=lambda r: (r["ts"] or 0.0, r["signal_id"]))
        first: dict[str, dict] = {}
        for r in rs:
            first.setdefault(r["ticker"], r)
        legs = list(first.values())
        settled_legs = [r for r in legs if r["scored"]]
        cost = sum(r["price_usd"] for r in settled_legs)
        fees = sum(r["fee_pc"] for r in settled_legs)
        net = sum(r["net_pc"] for r in settled_legs)
        games.append({
            "game_id": gid,
            "signals": len(rs),
            "legs": len(legs),
            "settled_legs": len(settled_legs),
            "complete": len(settled_legs) == len(legs),
            "winning_legs": sum(1 for r in settled_legs if r["win"]),
            "sum_leg_prices": _r(cost, 4),
            "fees": _r(fees, 4),
            "net_one_contract_per_leg": _r(net, 4),
            "leg_tickers": [r["ticker"] for r in legs],
            "locked_profit_at_recorded_prices": bool(
                len(legs) == 2 and len(settled_legs) == 2 and cost + fees < 1.0),
        })
    two = [g for g in games if g["complete"] and g["legs"] == 2]
    summary = {
        "games_total": len(games),
        "games_complete_two_leg": len(two),
        "two_leg_games_exactly_one_winner": sum(1 for g in two if g["winning_legs"] == 1),
        "two_leg_mean_sum_leg_prices": _r(sum(g["sum_leg_prices"] for g in two) / len(two), 4) if two else None,
        "two_leg_mean_fees": _r(sum(g["fees"] for g in two) / len(two), 4) if two else None,
        "two_leg_games_locked_profit_at_recorded_prices": sum(
            1 for g in two if g["locked_profit_at_recorded_prices"]),
        "two_leg_mean_net_per_game": _r(sum(g["net_one_contract_per_leg"] for g in two) / len(two), 4) if two else None,
        "duplicate_signals_same_ticker": sum(g["signals"] - g["legs"] for g in games),
    }
    return {"summary": summary, "games": games}


def sensitivity_first_per_ticker(settled: list[dict], *, spec: dict) -> dict:
    seen: set[str] = set()
    first = []
    for r in sorted(settled, key=lambda r: (r["ts"] or 0.0, r["signal_id"])):
        if r["ticker"] not in seen:
            seen.add(r["ticker"])
            first.append(r)
    st = group_stats(first, first, spec=spec, seed_label="sensitivity|first_per_ticker")
    keys = ("n_signals", "n_settled", "n_games", "wins", "win_rate", "roi", "roi_ci_low",
            "roi_ci_high", "p_value", "status", "verdict")
    out = {k: st[k] for k in keys}
    out["verdict"] = _verdict(st["status"], st["roi_ci_low"], st["roi_ci_high"], None,
                              float(spec["inference"]["alpha"]))
    return out


# ---------------------------------------------------------------------------
# full payload (deterministic; no wall-clock values)
# ---------------------------------------------------------------------------

def compute_payload(db_path: Path, spec_path: Path = DEFAULT_SPEC,
                    finals_db_path: Path | None = DEFAULT_FINALS) -> dict:
    spec, spec_sha = load_spec(spec_path)
    db_path = Path(db_path)
    db_sha = _sha256_file(db_path)
    finals_sha = None
    finals = Path(finals_db_path) if finals_db_path else None
    if finals is not None and finals.exists():
        finals_sha = _sha256_file(finals)
    else:
        finals = None
    uri = f"file:{db_path.as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    try:
        rows = build_rows(conn, finals, spec)
        trades = load_trades(conn)
    finally:
        conn.close()

    seed_rows = [r for r in rows if r["settlement_status"] == SEED_STATUS]
    scored = [r for r in rows if r["settlement_status"] != SEED_STATUS]
    settled = [r for r in scored if r["scored"]]
    status_counts = Counter(r["settlement_status"] for r in rows)
    source_counts = Counter(r["settlement_source"] for r in settled)

    # --- families -----------------------------------------------------------
    fam_specs: list[tuple[str, dict]] = [("overall", {"description": "every settled non-seed signal, pooled", "_all": True})]
    fam_specs += list(spec["families"].items())
    all_groups_flat: list[dict] = []
    families_out = []
    family_seed = {}
    for fname, cfg in fam_specs:
        buckets_all: dict[str, list[dict]] = defaultdict(list)
        buckets_set: dict[str, list[dict]] = defaultdict(list)
        if cfg.get("_all"):
            buckets_all["all settled non-seed signals"] = []
        for r in scored:
            key = "all settled non-seed signals" if cfg.get("_all") else family_key(r, cfg)
            buckets_all[key].append(r)
            if r["scored"]:
                buckets_set[key].append(r)
        groups = []
        for key in sorted(buckets_all):
            st = buckets_set.get(key, [])
            stats = group_stats(buckets_all[key], st, spec=spec,
                                seed_label=f"{fname}|{key}")
            groups.append({"family": fname, "group": key, **stats})
        families_out.append({"family": fname,
                             "description": cfg.get("description", ""),
                             "groups": groups})
        all_groups_flat.extend(groups)

    # Bonferroni over every non-empty group (each one is a tested hypothesis)
    tested = [g for g in all_groups_flat if g["n_settled"] > 0]
    n_tests = max(len(tested), 1)
    alpha = float(spec["inference"]["alpha"])
    for g in all_groups_flat:
        g["p_bonferroni"] = (_r(min(1.0, g["p_value"] * n_tests), 6)
                             if g["p_value"] is not None else None)
        g["verdict"] = _verdict(g["status"], g["roi_ci_low"], g["roi_ci_high"],
                                g["p_bonferroni"], alpha)
    for fam in families_out:
        fam["groups"].sort(key=_sort_key)
        rank = 0
        for g in fam["groups"]:
            if g["n_settled"] > 0:
                rank += 1
                g["rank"] = rank
            else:
                g["rank"] = None
    leaderboard = sorted([g for g in all_groups_flat if g["n_settled"] > 0], key=_sort_key)
    for i, g in enumerate(leaderboard, 1):
        g["overall_rank"] = i
    for g in all_groups_flat:
        g.setdefault("overall_rank", None)

    # --- individual signals ---------------------------------------------------
    ranked_sig = sorted(settled, key=lambda r: (-r["signal_roi"], r["signal_id"]))
    def _sig_view(r):
        return {k: r[k] for k in ("signal_id", "ts_utc", "ticker", "strategy_id", "decision",
                                  "price_usd", "model_prob", "ev_per_contract",
                                  "disagreement", "win", "net_pc", "signal_roi",
                                  "settlement_source", "evidence_ts_utc")}
    signal_ranking = {"n_settled": len(settled),
                      "top": [_sig_view(r) for r in ranked_sig[:10]],
                      "bottom": [_sig_view(r) for r in ranked_sig[::-1][:10]]}

    # --- correlations & calibration -------------------------------------------
    def _pairs(xkey, ykey):
        pts = [(float(r[xkey]), float(r[ykey])) for r in settled
               if r.get(xkey) is not None and r.get(ykey) is not None]
        if len(pts) < 3:
            return {"n": len(pts), "r": None}
        return {"n": len(pts), "r": pearson([p[0] for p in pts], [p[1] for p in pts])}
    for r in settled:
        r["_edge"] = _r((r["model_prob"] or 0) - (r["price_usd"] or 0))
        r["_win_num"] = 1.0 if r["win"] else 0.0
    correlations = {
        "ev_per_contract_vs_net_per_contract": _pairs("ev_per_contract", "net_pc"),
        "model_edge_vs_net_per_contract": _pairs("_edge", "net_pc"),
        "disagreement_vs_net_per_contract": _pairs("disagreement", "net_pc"),
        "price_vs_win": _pairs("price_usd", "_win_num"),
        "model_prob_vs_win": _pairs("model_prob", "_win_num"),
    }
    calib = calibration_table([{**r, "win": r["win"]} for r in settled]) if settled else None
    calibration = None
    if calib:
        calibration = {"brier_model": calib["brier_model"], "brier_model_n": calib["brier_model_n"],
                       "brier_market": calib["brier_market"], "brier_market_n": calib["brier_market_n"],
                       "buckets": calib["buckets"]}

    # --- actual demo fills (reported, not ranked) -------------------------------
    board = build_leaderboard(trades)
    demo_book = {"n_trades_total": board["n_trades_total"],
                 "strategies": [{k: r[k] for k in ("strategy_id", "status", "n_trades", "n_settled",
                                                   "n_resting", "total_pnl_usd", "roi",
                                                   "win_rate", "resting_exposure_usd")}
                                for r in board["strategies"]]}

    pooled = next(g for g in families_out[0]["groups"])
    event = event_structure(scored)
    sensitivity = {"first_signal_per_ticker": sensitivity_first_per_ticker(settled, spec=spec)}
    flags = []
    if seed_rows:
        flags.append(f"{len(seed_rows)} seed fixture signals excluded from every family (never pooled).")
    unresolved = len(scored) - len(settled)
    if unresolved:
        flags.append(f"{unresolved} non-seed signals have no verified settlement evidence yet and carry no ROI.")
    if settled and len({r['cluster'] for r in settled}) < int(spec["ranking"]["min_distinct_games_to_rank"]):
        flags.append("Settled games are below the ranking minimum: no group can be RANKED yet.")
    if settled and event["summary"]["games_complete_two_leg"]:
        flags.append("The CI is narrow because each complete two-leg game's P&L is almost fixed by its entry "
                     "prices (one leg always pays $1). It measures the cost structure of the pairs, not the "
                     "precision of a model edge.")
    if event["summary"]["duplicate_signals_same_ticker"]:
        flags.append(f"{event['summary']['duplicate_signals_same_ticker']} signals repeat a ticker already emitted; "
                     "they count in the raw n but not in the leg count. The first-signal-per-ticker sensitivity removes them.")
    flags.append("Every signal's side is 'yes'; the side that is actually held is encoded in the ticker "
                 "(home or away leg), so the leg identity comes from the ticker, not the side field.")
    gate_notes = sorted({r["gate_count_note"] for r in rows if "gate_count_note" in r})
    flags.extend(gate_notes)
    flags.append("Fee is an ASSUMED 7% x p x (1-p) per contract (ROI-RANKING-v1 fee_rate); the Kalshi fee schedule was not re-verified in this run.")

    payload = {
        "spec_id": spec["spec_id"],
        "spec_sha256": spec_sha,
        "db_sha256": db_sha,
        "finals_db_sha256": finals_sha,
        "fee_rate_assumed": float(spec["fee_rate"]),
        "ranking_minimums": {"min_settled_signals": int(spec["ranking"]["min_settled_signals_to_rank"]),
                             "min_distinct_games": int(spec["ranking"]["min_distinct_games_to_rank"])},
        "counts": {
            "signals_total": len(rows),
            "seed_excluded": len(seed_rows),
            "non_seed_signals": len(scored),
            "settled": len(settled),
            "settled_games": len({r["cluster"] for r in settled}),
            "settled_tickers": len({r["ticker"] for r in settled}),
            "by_settlement_status": dict(sorted(status_counts.items())),
            "settled_by_source": dict(sorted(source_counts.items())),
            "bet_decisions": sum(1 for r in rows if r["decision"] == "BET"),
            "bet_settled": sum(1 for r in settled if r["decision"] == "BET"),
        },
        "pooled": {k: pooled[k] for k in ("n_settled", "n_games", "wins", "win_rate", "avg_price",
                                          "roi", "gross_roi", "net_pnl_per_contract", "roi_ci_low",
                                          "roi_ci_high", "p_value", "p_bonferroni",
                                          "max_drawdown_per_contract", "status", "verdict")},
        "n_tests_for_bonferroni": n_tests,
        "families": families_out,
        "leaderboard": [{k: g[k] for k in ("overall_rank", "family", "group", "status", "verdict",
                                           "n_signals", "n_settled", "n_games", "wins", "win_rate",
                                           "avg_price", "roi", "gross_roi", "net_pnl_per_contract",
                                           "roi_ci_low", "roi_ci_high", "t_stat", "p_value",
                                           "p_bonferroni", "max_drawdown_per_contract")}
                        for g in leaderboard],
        "signal_ranking": signal_ranking,
        "event_structure": event,
        "sensitivity": sensitivity,
        "correlations": correlations,
        "calibration": calibration,
        "demo_book": demo_book,
        "data_quality_flags": flags,
        "signals": [{k: r.get(k) for k in CSV_COLUMNS} for r in rows],
    }
    return _round_floats(payload)


def _round_floats(obj):
    if isinstance(obj, float):
        return round(obj, 6)
    if isinstance(obj, dict):
        return {k: _round_floats(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_round_floats(v) for v in obj]
    return obj


def result_sha256(payload: dict) -> str:
    canon = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# rendering
# ---------------------------------------------------------------------------

def _pct(v, signed=False):
    if v is None:
        return "—"
    s = f"{v * 100:+.1f}%" if signed else f"{v * 100:.1f}%"
    return s


def _num(v, nd=3):
    return "—" if v is None else f"{v:.{nd}f}"


def _money(v):
    if v is None:
        return "—"
    return f"{'+' if v >= 0 else '-'}${abs(v):.2f}"


def _g(label) -> str:
    """Group keys may contain ' | ' (family keys); keep markdown tables intact."""
    return str(label).replace(" | ", " · ")


def _ci(lo, hi):
    if lo is None or hi is None:
        return "—"
    return f"[{lo * 100:+.1f}%, {hi * 100:+.1f}%]"


def _roi_cell(v):
    return "—" if v is None else f"{v * 100:+.1f}%"


def render_markdown(p: dict, *, meta: dict, result_hash: str) -> str:
    c = p["counts"]
    pooled = p["pooled"]
    lb = p["leaderboard"]
    ranked = [g for g in lb if g["status"] == "RANKED"]
    L: list[str] = []
    L += [
        "# ROI Ranking — which signals made money?",
        "",
        f"_Generated {meta['generated_at_utc']} by `python -m savehumanity.roi_ranking` "
        f"(module `savehumanity/roi_ranking.py`, spec `{p['spec_id']}` sha256 `{p['spec_sha256'][:16]}…`)._",
        "",
        f"- Inputs: canonical DB sha256 `{p['db_sha256'][:16]}…`, finals DB sha256 "
        f"`{(p['finals_db_sha256'] or 'none')[:16]}…`",
        f"- Result sha256 `{result_hash}` — verify with `python -m savehumanity.roi_ranking --check`",
        f"- Code: git `{meta.get('git_commit') or 'unknown'}` · Python {meta['python']}",
        "",
        "> **Analysis only — nothing here places, changes or closes an order.** ROI is return per dollar risked, "
        "net of an **assumed** fee (7% × p × (1−p) per contract). Demo-money data; verified outcomes only.",
        "",
        "## Bottom line",
        "",
        f"- **{c['non_seed_signals']} real (non-seed) signals**, of which **{c['settled']} settled** on verified outcomes "
        f"across **{c['settled_games']} games**. {c['seed_excluded']} synthetic seed fixtures are excluded.",
    ]
    if pooled["n_settled"]:
        L.append(f"- **Pooled ROI of every settled signal: {_roi_cell(pooled['roi'])}** "
                 f"(95% game-cluster bootstrap CI {_ci(pooled['roi_ci_low'], pooled['roi_ci_high'])}, "
                 f"p = {_num(pooled['p_value'], 3)}). Verdict: **{pooled['verdict']}**.")
    else:
        L.append("- No signal has a verified settlement yet, so there is no ROI to report.")
    dec = {g["group"]: g for g in next(f for f in p["families"] if f["family"] == "decision")["groups"]}
    if "BET" in dec and "REJECT" in dec and dec["BET"]["n_settled"] and dec["REJECT"]["n_settled"]:
        b, r_ = dec["BET"], dec["REJECT"]
        L.append(f"- **Gate check:** BET signals ROI {_roi_cell(b['roi'])} (n={b['n_settled']} settled, CI "
                 f"{_ci(b['roi_ci_low'], b['roi_ci_high'])}) vs REJECT {_roi_cell(r_['roi'])} "
                 f"(n={r_['n_settled']}, CI {_ci(r_['roi_ci_low'], r_['roi_ci_high'])}). "
                 + ("The gates separate winners from losers only if BET ROI clearly exceeds REJECT ROI. "
                    + ("The BET sample is too small to show that yet."
                       if b["n_settled"] < int(p["ranking_minimums"]["min_settled_signals"])
                       else "The BET sample is large enough to compare directly.")))
    es = p["event_structure"]["summary"]
    if es["games_complete_two_leg"]:
        L.append(f"- **Structure:** signals come in matched pairs. In {es['two_leg_games_exactly_one_winner']} of "
                 f"{es['games_complete_two_leg']} fully settled two-leg games exactly one leg won. Buying both legs "
                 f"cost ${_num(es['two_leg_mean_sum_leg_prices'], 3)} on average against a $1.00 payout. "
                 f"In {es['two_leg_games_locked_profit_at_recorded_prices']} of those games the leg prices plus fees "
                 "fell below $1, the only way the pair could lock a profit. "
                 "Per-game P&L is therefore set almost entirely by entry prices, not by which side won (see §2).")
    sens = p["sensitivity"]["first_signal_per_ticker"]
    if sens["n_settled"] and sens["n_settled"] != pooled["n_settled"]:
        L.append(f"- Sensitivity: keeping one signal per ticker ({sens['n_settled']} signals) gives ROI "
                 f"{_roi_cell(sens['roi'])}, CI {_ci(sens['roi_ci_low'], sens['roi_ci_high'])}.")
    rm = p["ranking_minimums"]
    L.append(f"- Groups that meet the ranking minimum (≥{rm['min_settled_signals']} settled signals and "
             f"≥{rm['min_distinct_games']} games): "
             f"**{len(ranked)}**" + (" — none, so nothing can be promoted or retired on this evidence."
                                     if not ranked else "."))
    prov = [g for g in lb if g["status"] == "PROVISIONAL"]
    if prov:
        top = prov[0]
        L.append(f"- Best provisional group, for orientation only: `{top['family']}` → **{top['group']}** "
                 f"ROI {_roi_cell(top['roi'])} on {top['n_settled']} settled signals "
                 f"({top['n_games']} games), verdict {top['verdict']}.")
    L += [
        "",
        "## How ROI is measured (plain English)",
        "",
        "1. Each signal is treated as **one contract bought at its recorded price** on the signal's side. "
        "Stake is $price per contract, so every signal is scored the same way regardless of the 1-unit ladder.",
        "2. A winning contract pays $1; a losing one pays $0. Fee assumed: `0.07 × p × (1−p)`.",
        "3. **ROI = total net profit ÷ total dollars risked** for a group of signals. +10% means $10 back on every $100 risked.",
        "4. A signal's outcome comes only from Kalshi's own resolution or a verified final score, never a guess. "
        "Signals whose evidence arrives before the signal itself are excluded (look-ahead guard).",
        "5. The **95% CI** resamples **games**, not signals, because signals on one game move together.",
        f"6. A group is **RANKED** only with ≥{p['ranking_minimums']['min_settled_signals']} settled signals and "
        f"≥{p['ranking_minimums']['min_distinct_games']} games; otherwise **PROVISIONAL** and listed below every RANKED group.",
        "7. Because many groups are tested, each p-value is also Bonferroni-corrected across all groups.",
        "",
        f"> ROI on a 2¢ contract that wins is enormous (about {_roi_cell(flat_pnl(True, 0.02, 0.07)['signal_roi'])}). "
        "Always read ROI together with the settled count, the game count and the CI, not on its own.",
        "",
        "## 1. Leaderboard — every group with settled signals, best ROI first",
        "",
    ]
    if lb:
        L += ["| # | Family | Group | Status | Settled | Games | Win % | Avg price | ROI | 95% CI | p | Verdict |",
              "|---:|---|---|---|---:|---:|---:|---:|---:|---|---:|---|"]
        for g in lb:
            L.append(f"| {g['overall_rank']} | `{g['family']}` | {_g(g['group'])} | {g['status']} | {g['n_settled']} | "
                     f"{g['n_games']} | {_pct(g['win_rate'])} | ${_num(g['avg_price'], 2)} | "
                     f"{_roi_cell(g['roi'])} | {_ci(g['roi_ci_low'], g['roi_ci_high'])} | "
                     f"{_num(g['p_value'], 3)} | {g['verdict']} |")
    else:
        L.append("_No group has a settled signal yet._")
    L += ["", "Groups overlap across families (one signal can sit in several groups), so the table is for comparison, "
          "not an additive total.", ""]

    L += ["## 2. Signal structure — matched legs (read before the ranking)", "",
          f"Each game has one row per distinct ticker (its earliest signal). "
          f"{p['event_structure']['summary']['duplicate_signals_same_ticker']} signals are repeats of a ticker "
          "already emitted in an earlier cycle; they inflate the raw signal count but not the number of legs.", ""]
    games_all = p["event_structure"]["games"]
    games_settled = [g for g in games_all if g["settled_legs"]]
    if games_settled:
        L += ["| Game | Legs | Signals | Settled legs | Winning legs | Σ leg prices | Fees | Net if one contract per leg |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
        for g in games_settled:
            L.append(f"| `{g['game_id']}` | {g['legs']} | {g['signals']} | {g['settled_legs']} | "
                     f"{g['winning_legs'] if g['settled_legs'] else '—'} | ${_num(g['sum_leg_prices'], 2)} | "
                     f"${_num(g['fees'], 3)} | {_money(g['net_one_contract_per_leg'])} |")
        open_n = len(games_all) - len(games_settled)
        L += ["", f"{open_n} further games have signals but no settled leg yet and are left out of this table.",
              "", "A two-leg game with one winner pays $1 for the whole pair. If the leg prices plus fees add up to "
              "more than $1, the pair loses money whichever side wins. That is the overround, not a model edge."]
    else:
        L.append("_No game has a settled leg yet._")
    L.append("")

    L += ["## 3. Family tables", ""]
    for fam in p["families"]:
        if fam["family"] == "overall":
            continue
        L.append(f"### `{fam['family']}` — {fam['description']}")
        L.append("")
        groups = fam["groups"]
        L += ["| Rank | Group | Status | Settled / total | Games | ROI | 95% CI | p | Verdict |",
              "|---:|---|---|---:|---:|---:|---|---:|---|"]
        for g in groups:
            rank = "—" if g["rank"] is None else str(g["rank"])
            L.append(f"| {rank} | {_g(g['group'])} | {g['status']} | {g['n_settled']} / {g['n_signals']} | "
                     f"{g['n_games']} | {_roi_cell(g['roi'])} | {_ci(g['roi_ci_low'], g['roi_ci_high'])} | "
                     f"{_num(g['p_value'], 3)} | {g['verdict']} |")
        L.append("")

    sr = p["signal_ranking"]
    L += ["## 4. Best and worst individual settled signals", "",
          f"Out of {sr['n_settled']} settled signals, ranked by their own ROI. Cheap contracts dominate the extremes.", ""]
    for label, items in (("Best 10", sr["top"]), ("Worst 10", sr["bottom"])):
        L += [f"**{label}**", "",
              "| Signal | Time (UTC) | Ticker | Strategy | Decision | Price | Model p | EV/ct | Disagree | Won | Net/ct | ROI | Settled via |",
              "|---:|---|---|---|---|---:|---:|---:|---:|---|---:|---:|---|"]
        for it in items:
            L.append(f"| {it['signal_id']} | {it['ts_utc']} | `{it['ticker']}` | `{it['strategy_id']}` | "
                     f"{it['decision']} | ${_num(it['price_usd'], 2)} | {_num(it['model_prob'], 3)} | "
                     f"{_money(it['ev_per_contract'])} | {_num(it['disagreement'], 3)} | "
                     f"{'yes' if it['win'] else 'no'} | {_money(it['net_pc'])} | {_roi_cell(it['signal_roi'])} | "
                     f"{it['settlement_source']} |")
        L.append("")

    L += ["## 5. Coverage — why most signals are not scored", "",
          "| Settlement status | Signals |", "|---|---:|"]
    for k, v in c["by_settlement_status"].items():
        L.append(f"| `{k}` | {v} |")
    L += ["", f"- BET decisions: {c['bet_decisions']} total, {c['bet_settled']} settled.",
          f"- Settled by source (first match wins): "
          + (", ".join(f"`{k}` {v}" for k, v in c["settled_by_source"].items()) or "none") + ".",
          "- Settlement sources: S1 Kalshi `market_resolutions`, S3 main-DB verified final, S2 ESPN final from "
          "`data/savehumanity.sqlite3` (sha256 recorded). Rules are the frozen SH-5B82E809-SETTLEMENT-REPLAY-v2 rules.", ""]

    co = p["correlations"]
    L += ["## 6. Relationships and calibration (settled signals)", "",
          "| Relationship | n | Pearson r | How to read it |", "|---|---:|---:|---|"]
    notes = {
        "ev_per_contract_vs_net_per_contract": "Positive = signals with higher model EV earned more.",
        "model_edge_vs_net_per_contract": "Positive = a bigger model-vs-price gap earned more.",
        "disagreement_vs_net_per_contract": "Negative = more disagreement between the two estimators earned less.",
        "price_vs_win": "Positive = higher-priced (favourite) contracts won more often. A calibrated market has win rate ≈ price.",
        "model_prob_vs_win": "Positive = higher model probability was followed by more wins.",
    }
    for key, val in co.items():
        L.append(f"| `{key}` | {val['n']} | {_num(val['r'], 3)} | {notes.get(key, '')} |")
    cal = p["calibration"]
    if cal:
        L += ["", f"Brier score (lower is better): model {_num(cal['brier_model'], 4)} vs market "
              f"{_num(cal['brier_market'], 4)} on n={cal['brier_model_n']}. "
              "Calibration buckets at this sample size are dominated by a few games; do not read them as evidence yet."]
    L.append("")

    db = p["demo_book"]
    L += ["## 7. Actual Kalshi demo fills (reported, not part of the ranking)", "",
          f"{db['n_trades_total']} demo trades recorded. Only closed/settled trades with a recorded P&L count toward ROI, "
          "and the table below comes from `savehumanity/leaderboard.py`.", ""]
    if db["strategies"]:
        L += ["| Strategy | Status | Trades | Settled | Resting | P&L $ | ROI | Win % | Resting exposure $ |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
        for s in db["strategies"]:
            L.append(f"| `{s['strategy_id']}` | {s['status']} | {s['n_trades']} | {s['n_settled']} | {s['n_resting']} | "
                     f"{_money(s['total_pnl_usd'])} | {_roi_cell(s['roi'])} | {_pct(s['win_rate'])} | "
                     f"${_num(s['resting_exposure_usd'], 2)} |")
    else:
        L.append("_No demo trades in the DB._")
    L.append("")

    L += ["## 8. Reproduce this report", "",
          "```bash",
          "pip install -r requirements.txt",
          "python -m pytest tests/test_roi_ranking.py -q      # unit + reproducibility tests",
          "python -m savehumanity.roi_ranking                  # regenerate report, JSON and CSV",
          "python -m savehumanity.roi_ranking --check          # 0 = identical result, 3 = DB changed since this run",
          "```",
          "",
          "| Output | File |", "|---|---|",
          "| This report | `reports/ROI_RANKING.md` |",
          "| Machine-readable result (incl. `result_sha256`) | `data/roi_ranking/roi_ranking.json` |",
          "| One row per signal (all fields used) | `data/roi_ranking/roi_signals.csv` |",
          "| Frozen parameters + sha256 sidecar | `strategies_prereg/ROI-RANKING-v1.json` |",
          "| Walk-through for a new reader | `docs/ROI_RANKING.md` |", ""]

    L += ["## 9. Data-quality flags and limitations", ""]
    for f in p["data_quality_flags"]:
        L.append(f"- {f}")
    L += ["- Settled sample is small and clustered on few games. Treat every ROI here as a hypothesis, not an edge.",
          "- Historical signals were scored with the gate state recorded at the time. Gates were not re-run on new data.",
          "- Every number is verifiable from the DB hash above; a changed DB is reported as STALE by `--check`.", ""]
    return "\n".join(L)


CSV_ROW_ORDER = CSV_COLUMNS


def render_csv(payload: dict) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=CSV_ROW_ORDER, lineterminator="\n")
    w.writeheader()
    for r in payload["signals"]:
        row = {}
        for k in CSV_ROW_ORDER:
            v = r.get(k)
            if isinstance(v, bool):
                v = int(v)
            row[k] = "" if v is None else v
        w.writerow(row)
    return buf.getvalue()


def _git_commit() -> str | None:
    try:
        out = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
                             capture_output=True, text=True, timeout=10)
        if out.returncode != 0:
            return None
        return out.stdout.strip() or None
    except Exception:  # noqa: BLE001 - git may be absent in some CI images
        return None


def write_outputs(payload: dict, *, report_path: Path, data_dir: Path,
                  command: str) -> dict:
    res_sha = result_sha256(payload)
    meta = {
        "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "command": command,
        "git_commit": _git_commit(),
        "python": platform.python_version(),
        "module": "savehumanity/roi_ranking.py",
    }
    data_dir.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    md = render_markdown(payload, meta=meta, result_hash=res_sha)
    report_path.write_text(md, encoding="utf-8")
    doc = {**payload, "result_sha256": res_sha, "meta": meta}
    (data_dir / JSON_NAME).write_text(json.dumps(doc, indent=2, sort_keys=True, allow_nan=False) + "\n",
                                      encoding="utf-8")
    (data_dir / CSV_NAME).write_text(render_csv(payload), encoding="utf-8")
    return {"result_sha256": res_sha, "report": str(report_path), "json": str(data_dir / JSON_NAME),
            "csv": str(data_dir / CSV_NAME)}


def check_committed(payload: dict, data_dir: Path) -> tuple[int, str]:
    """Compare a fresh computation with the committed run. Returns (exit_code, message)."""
    path = data_dir / JSON_NAME
    if not path.exists():
        return 2, f"no committed run at {path}"
    committed = json.loads(path.read_text(encoding="utf-8"))
    body = {k: v for k, v in committed.items() if k not in ("result_sha256", "meta")}
    if result_sha256(body) != committed.get("result_sha256"):
        return 1, "NOT REPRODUCIBLE: committed JSON is internally inconsistent (its payload does not hash to result_sha256)."
    fresh = result_sha256(payload)
    if (committed.get("db_sha256") != payload["db_sha256"]
            or committed.get("finals_db_sha256") != payload.get("finals_db_sha256")):
        return 3, (f"STALE: an input DB changed since the committed run "
                   f"(main {str(committed.get('db_sha256'))[:16]}… → {payload['db_sha256'][:16]}…, "
                   f"finals {str(committed.get('finals_db_sha256'))[:16]}… → "
                   f"{str(payload.get('finals_db_sha256'))[:16]}…). "
                   "Re-run `python -m savehumanity.roi_ranking` and commit the outputs.")
    if fresh != committed.get("result_sha256"):
        return 1, (f"NOT REPRODUCIBLE: same DB hash but result {fresh[:16]}… != committed "
                   f"{str(committed.get('result_sha256'))[:16]}….")
    return 0, f"OK: reproduces exactly (result_sha256 {fresh})."


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="ROI ranking of signals on verified outcomes.")
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--finals-db", default=str(DEFAULT_FINALS))
    ap.add_argument("--spec", default=str(DEFAULT_SPEC))
    ap.add_argument("--report", default=str(DEFAULT_REPORT))
    ap.add_argument("--data-dir", default=str(DEFAULT_DATA_DIR))
    ap.add_argument("--check", action="store_true",
                    help="recompute and compare with the committed run; write nothing")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)
    command = "python -m savehumanity.roi_ranking" + (" --check" if args.check else "")
    payload = compute_payload(Path(args.db), Path(args.spec), Path(args.finals_db))
    if args.check:
        code, msg = check_committed(payload, Path(args.data_dir))
        print(msg)
        return code
    res = write_outputs(payload, report_path=Path(args.report), data_dir=Path(args.data_dir),
                        command=command)
    if not args.quiet:
        c = payload["counts"]
        print(json.dumps({"result_sha256": res["result_sha256"], "non_seed_signals": c["non_seed_signals"],
                          "settled": c["settled"], "settled_games": c["settled_games"],
                          "pooled_roi": payload["pooled"]["roi"], "pooled_verdict": payload["pooled"]["verdict"],
                          "report": res["report"], "json": res["json"], "csv": res["csv"]},
                         indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

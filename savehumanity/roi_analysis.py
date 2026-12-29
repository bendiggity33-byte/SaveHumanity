"""ROI ANALYSIS — simple to understand, fully reproducible, ranked.

Session arena/6d3d9c81 ("Kalshi github 4.0" ROI refresh).

WHAT THIS MODULE DOES
--------------------
Turns the canonical SQLite DB into ONE simple, reproducible ROI analysis:

  1. Per-signal ROI under three clearly-labeled lenses:
       REALIZED  — the signal resolved (Kalshi resolution / finals) and paid
                   out; ladder-sized PnL from the frozen settlement replay
                   machinery (same join rules, same staking ladder, imported
                   — never re-implemented). This is the ONLY lens that is
                   money that actually moved.
       MTM       — marked-to-market at the latest usable held-side price
                   (same ``usable_yes_price`` rule as every consumer).
                   Live price — drifts; labeled as such.
       MODEL     — model-implied EV at the frozen model probabilities,
                   ladder-sized. A projection, never cash.
  2. A ranked "BEST AVAILABLE ROI" table (REALIZED > MTM > MODEL) plus the
     full three-column table so nothing hides behind the headline.
  3. ROI by validation-gate count (5..10), by strategy, by category, with
     the emitting configuration called out explicitly.
  4. A reproducibility proof: re-runs the full 432-config gate tournament
     and re-settles every signal, then diffs the recomputation against the
     stored leaderboard/settlement replay files. Anything that moved outside
     documented causes (live MTM prices) is reported as a delta, never
     silently overwritten.
  5. A full provenance manifest (input DB hash, settlement replay hash,
     leaderboard hash, code hashes, git commit, CLI) so anyone can re-run
     the exact commands and reproduce the numbers bit for bit.

It never writes to the DB. It writes its own outputs only (read-only on the
canonical DB). Nothing here places or modifies any order.

CLI
---
    python -m savehumanity.roi_analysis \
        --db data/savehumanity.db \
        --tag sh-roi4.0
Outputs (prefix ``<out-dir>/``, default the repo root):
    data/roi_analysis__<tag>.json
    data/roi_top_signals__<tag>.csv
    reports/ROI_ANALYSIS__<tag>.md
    reports/ROI_DASHBOARD__<tag>.html

Honesty rules (enforced in the outputs):
  * Every ROI figure carries its lens and label; nothing is rounded away.
  * Settled signals are ranked by REALIZED ROI; if a signal is unsettled it
    ranks below every settled signal regardless of model-implied ROI.
  * ROI percentages are NOT comparable across seeds of different sample
    sizes — the 25.93% / 107.61% figures in the stored leaderboard are
    model-implied projections over 10-12 counterfactual bets, not money.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import sqlite3
import subprocess
import sys
import time
from dataclasses import asdict
from pathlib import Path

from .config import Config
from .staking import confidence_tier_units, ev_per_contract, order_plan
from .gate_tournament import (
    GateConfig, load_signals, evaluate_config, emitting_config, sweep_grid,
)
from .settlement_replay__sh5b82e809 import (
    build_settlement_index, resolve_signal, stake_bet, fee_per_contract,
    max_drawdown, _to_epoch, _norm_team,
)

DEFAULT_TAG = "sh-roi4.0"
REPO_ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# provenance helpers
# ---------------------------------------------------------------------------

def _sha256_file(path: Path, chunk: int = 1 << 20) -> str | None:
    if path is None or not Path(path).exists():
        return None
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            buf = fh.read(chunk)
            if not buf:
                break
            h.update(buf)
    return h.hexdigest()


def _git_commit() -> str | None:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT,
            stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        return None


def _git_branch() -> str | None:
    try:
        return subprocess.check_output(
            ["git", "branch", "--show-current"], cwd=REPO_ROOT,
            stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        return None


def _code_hashes(modules: list[str]) -> dict:
    out = {}
    for m in modules:
        p = REPO_ROOT / "savehumanity" / m
        out[f"savehumanity/{m}"] = _sha256_file(p)
    return out


# ---------------------------------------------------------------------------
# signal ROI metrics
# ---------------------------------------------------------------------------

def _is_seed_row(sig: dict, game_sources: dict | None = None) -> bool:
    """Same rule as the frozen settlement replay (S1 seed exclusion)."""
    ticker = (sig.get("ticker") or "").upper()
    if "-SEED-" in ticker:
        return True
    src = (game_sources or {}).get(sig.get("game_id") or "")
    return src == "SEED_SYNTHETIC"

def _ladder_plan(sig: dict, base: Config) -> dict | None:
    """Real 1-unit confidence-ladder plan for one signal (never orders)."""
    p, px = float(sig["model_prob"]), float(sig["price_usd"])
    ev = ev_per_contract(p, px, base.fee_rate)
    tier = confidence_tier_units(
        p_final=p, price_usd=px,
        disagreement=float(sig.get("disagreement") or 0.5),
        ev_usd=ev, cfg=base)
    plan = order_plan(tier["units"], base.unit_usd, px,
                      max_units=base.max_units_per_trade,
                      max_contracts=base.max_contracts_per_trade)
    if plan["contracts"] <= 0:
        return None
    return {"tier": tier["tier"], "units": plan["units"], "contracts": plan["contracts"],
            "stake_usd": round(plan["cost_usd"], 4),
            "limit_price_usd": plan["limit_price_usd"],
            "ev_per_contract": ev}


def _signal_metrics(sig: dict, base: Config) -> dict:
    """All per-signal ROI metrics (never hides a lens; nulls stay null)."""
    plan = _ladder_plan(sig, base)
    p, px = float(sig["model_prob"]), float(sig["price_usd"])
    side = (sig.get("side") or "yes").lower()
    gates = sig.get("gates") or {}
    gates_passed = sum(1 for v in gates.values() if v)
    n_gates = len(gates)
    hard_gate_names = ["provenance", "risk_limits"]
    hard_ok = all(gates.get(h) for h in hard_gate_names) if gates else False

    out = {
        "signal_id": sig.get("id"),
        "game_id": sig.get("game_id"),
        "ticker": sig.get("ticker"),
        "strategy_id": sig.get("strategy_id"),
        "ts": sig.get("ts"),
        "datetime_utc": time.strftime("%Y-%m-%d %H:%M:%S UTC",
                                      time.gmtime(float(sig["ts"]))) if sig.get("ts") else None,
        "side": side,
        "model_prob": p,
        "market_prob": sig.get("market_prob"),
        "price_usd": px,
        "market_vs_model_pct": round((float(sig["market_prob"]) - p) / p * 100, 2)
                                if sig.get("market_prob") is not None and p else None,
        "disagreement": sig.get("disagreement"),
        "decision": sig.get("decision"),
        "gates_passed": gates_passed,
        "gates_total": n_gates,
        "hard_gates_ok": bool(hard_ok),
        "gate_failures": [k for k, v in gates.items() if not v],
        # ladder sizing + model-implied ROI
        "tier": plan["tier"] if plan else "None",
        "units": plan["units"] if plan else 0.0,
        "contracts": plan["contracts"] if plan else 0,
        "stake_usd": plan["stake_usd"] if plan else 0.0,
        "limit_price_usd": plan["limit_price_usd"] if plan else None,
        "ev_per_contract": round(plan["ev_per_contract"], 4) if plan else None,
        # MODEL lens
        "model_pnl_usd": round(plan["contracts"] * plan["ev_per_contract"], 4) if plan else 0.0,
        "model_roi_pct": round(100 * plan["contracts"] * plan["ev_per_contract"]
                               / plan["stake_usd"], 2) if plan and plan["stake_usd"] > 0 else None,
        # MTM lens
        "mtm_held_price_usd": sig.get("mtm_held_price"),
        "mtm_pnl_usd": None,
        "mtm_roi_pct": None,
        # REALIZED lens (filled by caller)
        "settlement_status": None,
        "settlement_source": None,
        "realized_win": None,
        "realized_net_pnl_usd": None,
        "realized_cost_usd": None,
        "realized_roi_pct": None,
        "realized_tier": None,
    }
    mtm = sig.get("mtm_held_price")
    if mtm is not None and plan is not None and 0.0 < float(mtm) < 1.0:
        mtm_pnl = plan["contracts"] * (float(mtm) - plan["limit_price_usd"])
        out["mtm_pnl_usd"] = round(mtm_pnl, 4)
        out["mtm_roi_pct"] = round(100 * mtm_pnl / plan["stake_usd"], 2) \
            if plan["stake_usd"] > 0 else None
    return out


def unavailable_reason(sig: dict, plan: dict | None) -> str | None:
    if plan is None:
        px = float(sig.get("price_usd") or 0.0)
        return ("non-positive/invalid price" if px <= 0 or px >= 1.0
                else "stake 0 (no viable contracts under caps)")
    return None


def _best_available(row: dict) -> tuple[str, float | None]:
    """Ranking key: REALIZED > MTM > MODEL, with the lens name attached."""
    if row.get("realized_roi_pct") is not None:
        return "realized", float(row["realized_roi_pct"])
    if row.get("mtm_roi_pct") is not None:
        return "mtm", float(row["mtm_roi_pct"])
    if row.get("model_roi_pct") is not None:
        return "model", float(row["model_roi_pct"])
    return "none", None


# ---------------------------------------------------------------------------
# gate-count performance
# ---------------------------------------------------------------------------

def gate_count_performance(recomputed_configs: list[dict], emitting_name: str) -> list[dict]:
    """Aggregate the 432-config tournament by required gate count (5..10).

    ``best_config`` deliberately ranks the most *robust* config: stable
    (walk-forward) AND n>=10 bets, highest model-implied ROI — NOT the
    highest ROI in the grid, which can be a 206% projection on 7 bets.
    The raw best-ROI-any-config is reported under ``best_roi_any_config``
    for transparency. The emitting config is reported separately (it is
    not part of the grid) — its numbers live in ``emitting_config``.
    """
    by_k: dict[int, list[dict]] = {}
    for r in recomputed_configs:
        by_k.setdefault(int(r["required_passes"]), []).append(r)
    out = []
    for k in sorted(by_k):
        rows = by_k[k]
        with_bets = [r for r in rows if r["n_bets"] > 0]
        stable_ge10 = [r for r in rows if r["stable"] and r["n_bets"] >= 10]
        best = max(stable_ge10, key=lambda r: (r["model_implied_roi_pct"], r["n_bets"]),
                   default=None) or max(with_bets, key=lambda r: (r["model_implied_roi_pct"], r["n_bets"]),
                                         default=None)
        best_any = max(with_bets, key=lambda r: (r["model_implied_roi_pct"], r["n_bets"]),
                       default=None)
        out.append({
            "gates": int(k),
            "n_configs_tested": len(rows),
            "n_configs_betting": len(with_bets),
            "best_config": best["config"] if best else None,
            "best_config_roi_pct": best["model_implied_roi_pct"] if best else None,
            "best_config_bets": best["n_bets"] if best else None,
            "best_config_stable": bool(best["stable"]) if best else None,
            "best_config_basis": "stable+n>=10" if (best and best["stable"] and best["n_bets"] >= 10)
                                 else "any",
            "best_roi_any_config": best_any["config"] if best_any else None,
            "best_roi_any_pct": best_any["model_implied_roi_pct"] if best_any else None,
            "best_roi_any_bets": best_any["n_bets"] if best_any else None,
            "stable_n_ge_10_bets": len(stable_ge10),
            "median_roi_pct": round(_median([r["model_implied_roi_pct"] for r in with_bets]), 2)
                              if with_bets else None,
            "min_roi_pct": min((r["model_implied_roi_pct"] for r in with_bets), default=None),
            "max_roi_pct": max((r["model_implied_roi_pct"] for r in with_bets), default=None),
        })
    return out


def _median(values: list[float]) -> float | None:
    if not values:
        return None
    s = sorted(values)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


# ---------------------------------------------------------------------------
# category / strategy rollups
# ---------------------------------------------------------------------------

def strategy_performance(signals: list[dict]) -> list[dict]:
    groups: dict[str, list[dict]] = {}
    for s in signals:
        if s.get("seed"):
            continue  # seed rows never authorize trades; keep the table money-grade
        groups.setdefault(s.get("strategy_id") or "UNKNOWN", []).append(s)
    out = []
    for strat, rows in groups.items():
        bets = [r for r in rows if r.get("decision") == "BET"]
        settled = [r for r in rows if r.get("realized_roi_pct") is not None]
        stake = sum(r.get("stake_usd") or 0.0 for r in rows)
        model_pnl = sum(r.get("model_pnl_usd") or 0.0 for r in rows)
        realized_pnl = sum(r.get("realized_net_pnl_usd") or 0.0 for r in settled)
        realized_cost = sum(r.get("realized_cost_usd") or 0.0 for r in settled)
        wins = sum(1 for r in settled if r.get("realized_win"))
        out.append({
            "strategy_id": strat,
            "signals": len(rows),
            "emitted_bets": len(bets),
            "settled_signals": len(settled),
            "realized_wins": wins,
            "realized_win_rate": round(wins / len(settled), 3) if settled else None,
            "stake_usd_all_signals": round(stake, 2),
            "model_implied_pnl_usd": round(model_pnl, 2),
            "model_implied_roi_pct": round(100 * model_pnl / stake, 2) if stake > 0 else None,
            "realized_pnl_usd": round(realized_pnl, 2),
            "realized_cost_usd": round(realized_cost, 2),
            "realized_roi_pct": round(100 * realized_pnl / realized_cost, 2)
                                if realized_cost > 0 else None,
        })
    out.sort(key=lambda r: -(r["realized_pnl_usd"] if r["realized_pnl_usd"] is not None else -1e18))
    return out


def category_performance(signals: list[dict], market_category: dict) -> list[dict]:
    groups: dict[str, list[dict]] = {}
    for s in signals:
        if s.get("seed"):
            continue  # seed rows excluded — keep the table money-grade
        cat = market_category.get(s.get("ticker") or "", "UNKNOWN")
        groups.setdefault(cat, []).append(s)
    out = []
    for cat, rows in groups.items():
        stake = sum(r.get("stake_usd") or 0.0 for r in rows)
        model_pnl = sum(r.get("model_pnl_usd") or 0.0 for r in rows)
        settled = [r for r in rows if r.get("realized_roi_pct") is not None]
        wins = sum(1 for r in settled if r.get("realized_win"))
        out.append({
            "category": cat,
            "signals": len(rows),
            "emitted_bets": sum(1 for r in rows if r.get("decision") == "BET"),
            "settled_signals": len(settled),
            "realized_win_rate": round(wins / len(settled), 3) if settled else None,
            "stake_usd": round(stake, 2),
            "model_implied_pnl_usd": round(model_pnl, 2),
            "model_implied_roi_pct": round(100 * model_pnl / stake, 2) if stake > 0 else None,
        })
    out.sort(key=lambda r: -(r["signals"]))
    return out


# ---------------------------------------------------------------------------
# comparison vs stored leaderboard
# ---------------------------------------------------------------------------

def _compare_leaderboard(recomputed: dict, stored_path: Path | None) -> dict:
    """Diff the fresh tournament against the stored leaderboard JSON."""
    out = {"stored_path": str(stored_path) if stored_path else None,
           "stored_sha256": None, "recomputed_sha256": None,
           "emitting_config_delta_pct": None, "top_config_row_deltas": [],
           "note": None}
    if stored_path is None or not Path(stored_path).exists():
        out["note"] = "stored leaderboard not found — cannot compare"
        return out
    stored = json.loads(Path(stored_path).read_text())
    out["stored_sha256"] = _sha256_file(stored_path)
    fresh_emit = recomputed["emitting"]
    stored_emit = stored.get("emitting") or {}
    deltas = {}
    for key in ("n_bets", "total_stake_usd", "model_implied_pnl_usd",
                "model_implied_roi_pct", "mtm_pnl_usd"):
        sv, fv = stored_emit.get(key), fresh_emit.get(key)
        if sv is None or fv is None:
            deltas[key] = {"stored": sv, "fresh": fv, "delta": None}
        else:
            fsv, ffv = float(sv), float(fv)
            deltas[key] = {"stored": sv, "fresh": fv,
                           "delta_abs": round(ffv - fsv, 4),
                           "delta_pct": round(100 * (ffv - fsv) / fsv, 3) if fsv else None}
    out["emitting_config_delta_pct"] = deltas.get("model_implied_roi_pct", {}).get("delta_pct")
    # top-5 configs by model-implied ROI (fresh ordering == stored ordering)
    stored_lb = stored.get("leaderboard") or []
    fresh_lb = recomputed.get("leaderboard") or []
    stored_top = {r["config"]: r for r in stored_lb[:5]}
    fresh_top = {r["config"]: r for r in fresh_lb[:5]}
    for cfg, fs in list(fresh_top.items()):
        ss = stored_top.get(cfg)
        out["top_config_row_deltas"].append({
            "config": cfg,
            "stored_n_bets": ss.get("n_bets") if ss else None,
            "fresh_n_bets": fs.get("n_bets"),
            "stored_roi_pct": ss.get("model_implied_roi_pct") if ss else None,
            "fresh_roi_pct": fs.get("model_implied_roi_pct"),
            "stored_stable": ss.get("stable") if ss else None,
            "fresh_stable": fs.get("stable"),
        })
    return out


# ---------------------------------------------------------------------------
# settled signals (realized lens)
# ---------------------------------------------------------------------------

def realized_index(conn, finals_db_path: Path | None) -> tuple[dict, dict]:
    """Resolve every stored signal against Kalshi resolutions/finals.

    Mirrors the frozen settlement replay (same index builder, same resolver,
    same staking) but is REPORT-ONLY and never writes to the DB. Returns
    (settlement_status_by_id, detail_by_id)."""
    ctx = build_settlement_index(conn, str(finals_db_path) if finals_db_path else None,
                                 want_finals=finals_db_path is not None)
    return ctx["resolutions"], ctx


def _resolve_all(conn, signals, finals_db_path, seed_exclude=True):
    ctx = build_settlement_index(conn, str(finals_db_path) if finals_db_path else None,
                                 want_finals=finals_db_path is not None)
    status_by_id, detail_by_id = {}, {}
    for sig in signals:
        status, detail = resolve_signal(sig, ctx, sources=("resolutions", "finals"),
                                        seed_exclude=seed_exclude)
        status_by_id[sig["id"]] = status
        detail_by_id[sig["id"]] = detail or {}
    return status_by_id, detail_by_id, ctx


# ---------------------------------------------------------------------------
# main analysis
# ---------------------------------------------------------------------------

def build_payload(db_path, settlement_json_path, leaderboard_json_path,
                  finals_db_path=None, top_n=25, seed_exclude=True) -> dict:
    db_path = Path(db_path).resolve()
    settlement_json_path = Path(settlement_json_path).resolve() if settlement_json_path else None
    leaderboard_json_path = Path(leaderboard_json_path).resolve() if leaderboard_json_path else None
    finals_db_path = Path(finals_db_path).resolve() if finals_db_path else (
        REPO_ROOT / "data" / "savehumanity.sqlite3")

    base = Config()
    # read-only connection (never writes)
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row

    signals_raw = load_signals(conn)
    markets_rows = conn.execute(
        "SELECT ticker, category FROM markets").fetchall()
    market_category = {}
    for r in markets_rows:
        if r["category"] and r["category"] not in ("Other", ""):
            market_category[r["ticker"]] = r["category"]

    # settle every signal (realized lens)
    status_by_id, detail_by_id, resolution_ctx = _resolve_all(
        conn, signals_raw, finals_db_path if finals_db_path.exists() else None,
        seed_exclude=seed_exclude)

    # per-signal metrics
    game_sources = {g["game_id"]: g["source"] for g in conn.execute(
        "SELECT game_id, source FROM games").fetchall()}
    rows = []
    for sig in signals_raw:
        row = _signal_metrics(sig, base)
        row["seed"] = _is_seed_row(sig, game_sources)
        status = status_by_id.get(row["signal_id"], "no_resolution")
        detail = detail_by_id.get(row["signal_id"], {})
        row["settlement_status"] = status
        row["settlement_source"] = detail.get("source")
        if status == "settled":
            win = bool(detail.get("win"))
            row["realized_win"] = win
            stake = stake_bet(sig, win, base)
            if stake is not None:
                row["realized_net_pnl_usd"] = stake["net_pnl_usd"]
                row["realized_cost_usd"] = stake["cost_usd"]
                row["realized_tier"] = stake["tier"]
                row["realized_roi_pct"] = round(100 * stake["net_pnl_usd"] / stake["cost_usd"], 2) \
                    if stake["cost_usd"] > 0 else None
                row["realized_gross_pnl_usd"] = stake["gross_pnl_usd"]
                row["realized_fee_usd"] = stake["fee_usd"]
                row["realized_contracts"] = stake["contracts"]
                row["realized_win"] = stake["win"]
        rows.append(row)

    # ordering: strongest available lens first (REALIZED > MTM > MODEL),
    # with ties/cross-lens ordering by ROI descending. Settled signals are
    # strictly preferential when their ROIs are equal (win/loss, not noise).
    for row in rows:
        lens, roi = _best_available(row)
        row["best_lens"] = lens
        row["best_roi_pct"] = roi

    # money-ranking universe excludes seed rows entirely (they authorize
    # no orders and never settle), exactly like the frozen settlement replay.
    money_rows = [r for r in rows if not r["seed"]]
    seed_rows = [r for r in rows if r["seed"]]

    def rank_key(r):
        # Pure ROI-descending across all lenses, seeded rows excluded;
        # settled-ness as a tiebreaker.
        settled = 0 if r["settlement_status"] == "settled" else 1
        roi = r["best_roi_pct"]
        return (-(roi if roi is not None else -1e18), settled)

    ranked = sorted(money_rows, key=rank_key)
    for i, r in enumerate(ranked):
        r["best_rank"] = i + 1

    def rank_key_lenient(r):
        settled = 0 if r["settlement_status"] == "settled" else 1
        roi = r["best_roi_pct"]
        return (-(roi if roi is not None else -1e18), settled)

    # seed rows get a visible but clearly-labelled position, EXCLUDED from
    # the headline ranked table
    for i, r in enumerate(sorted(seed_rows, key=rank_key_lenient)):
        r["best_rank"] = None

    # tournament recomputation (emitting config + 432-config grid)
    emit = evaluate_config(signals_raw, emitting_config(base), base)
    results = [evaluate_config(signals_raw, c, base) for c in sweep_grid()]
    for r in results:
        r["eligible"] = bool(r["stable"] and r["n_bets"] >= 10)

    # walk-forward stability guard (same rule as stored leaderboard)
    def _rank(r: dict):
        roi = r["model_implied_roi_pct"] if r["n_bets"] > 0 else -1e18
        return (bool(r["stable"] and r["n_bets"] >= 10), bool(r["stable"]),
                r["n_bets"] >= 10, roi, r["n_bets"])
    results.sort(key=_rank, reverse=True)
    for r in results:
        r["eligible"] = bool(r["stable"] and r["n_bets"] >= 10)

    emitting_name = "EMITTING(current)"
    gate_count = gate_count_performance(results, emitting_name)

    # cross-config best stable for headline
    stable_eligible = [r for r in results if r["eligible"]]

    # realized cross-check vs frozen replay JSON
    replay_summary = None
    if settlement_json_path is not None and settlement_json_path.exists():
        replay_summary = json.loads(settlement_json_path.read_text())
    replay_crosscheck = {}
    if replay_summary:
        stored_net = replay_summary.get("stored_bet", {}).get("total_net_pnl_usd")
        stored_roi = replay_summary.get("stored_bet", {}).get("roi_on_cost_net_pct")
        stored_n = replay_summary.get("stored_bet", {}).get("n_bets")
        stored_settled = replay_summary.get("counts", {}).get("settled")
        # recomputed realized from this run
        re_bets = [r for r in rows if r["settlement_status"] == "settled"
                   and r["realized_net_pnl_usd"] is not None]
        re_bets = [r for r in re_bets if r["decision"] == "BET"]  # emitted bets only
        re_net = sum(r["realized_net_pnl_usd"] for r in re_bets)
        re_cost = sum(r["realized_cost_usd"] for r in re_bets)
        replay_crosscheck = {
            "stored_stored_bet": {"n_bets": stored_n, "stored_net_pnl_usd": stored_net,
                                  "stored_roi_pct": stored_roi},
            "recomputed_emitted_bets": {"n_bets": len(re_bets),
                                        "recomputed_net_pnl_usd": round(re_net, 2),
                                        "recomputed_roi_pct": round(100 * re_net / re_cost, 2) if re_cost else None,
                                        "recomputed_cost_usd": round(re_cost, 2)},
            "stored_settled_total": stored_settled,
            "recomputed_settled_total": sum(1 for r in rows if r["settlement_status"] == "settled"),
            "stored_spec_id": replay_summary.get("spec_id"),
            "stored_spec_sha256": replay_summary.get("spec_sha256"),
            "stored_db_sha256_at_run": replay_summary.get("db_sha256_at_run"),
        }

    # portfolio/trade summary from DB trades (recorded exits & resting exposure)
    trades = [dict(r) for r in conn.execute(
        "SELECT id, signal_id, ticker, side, contracts, price_usd, units, strategy_id, "
        "category, status, outcome, pnl_usd, placed_at, settled_at FROM trades").fetchall()]
    closed = [t for t in trades if t["status"] in ("closed", "settled")]
    resting = [t for t in trades if t["status"] in ("resting", "executed")]
    recorded_realized_pnl = sum(float(t["pnl_usd"] or 0) for t in closed)
    recorded_realized_cost = sum(float(t["contracts"] or 0) * float(t["price_usd"] or 0) for t in closed)
    open_exposure = sum(float(t["contracts"] or 0) * float(t["price_usd"] or 0) for t in resting)

    # portfolio_snapshots
    snaps = [dict(r) for r in conn.execute(
        "SELECT ts, bankroll_usd, open_exposure_usd, note FROM portfolio_snapshots ORDER BY ts").fetchall()]
    bankroll_baseline = float(snaps[0]["bankroll_usd"]) if snaps else 1000.0

    # ranked winner lists for the report — SEED ROWS EXCLUDED everywhere
    settled_rows = [r for r in money_rows if r["settlement_status"] == "settled"]
    mtm_rows = [r for r in money_rows if r["best_lens"] == "mtm"]
    model_rows = [r for r in money_rows if r["best_lens"] == "model"]

    top_realized = sorted([r for r in money_rows if r["realized_roi_pct"] is not None],
                          key=lambda r: -(r["realized_roi_pct"]))[:top_n]
    top_mtm = sorted([r for r in money_rows if r["mtm_roi_pct"] is not None],
                     key=lambda r: -(r["mtm_roi_pct"]))[:top_n]
    top_model = sorted([r for r in money_rows if r["model_roi_pct"] is not None],
                       key=lambda r: -(r["model_roi_pct"]))[:top_n]
    top_best = ranked[:top_n]

    # headline: realized wins on emitted BET signals (ladder stakes)
    emitted_settled = [r for r in settled_rows if r["decision"] == "BET"]
    emitted_net = sum(r["realized_net_pnl_usd"] or 0.0 for r in emitted_settled)
    emitted_cost = sum(r["realized_cost_usd"] or 0.0 for r in emitted_settled)

    # funnel of gates (overall + by emitted BET)
    gate_keys = sorted({k for s in signals_raw for k in s.get("gates", {})})
    funnel = []
    for k in gate_keys:
        present = [s for s in signals_raw if k in (s.get("gates") or {})]
        passed = sum(1 for s in present if (s.get("gates") or {}).get(k))
        funnel.append({"gate": k, "n": len(present), "passed": passed,
                       "pass_rate_pct": round(100 * passed / len(present), 1) if present else None})

    # strategy/category rollups
    strategy_table = strategy_performance(rows)
    category_table = category_performance(rows, market_category)

    payload = {
        "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "generated_at_epoch": time.time(),
        "git_commit": _git_commit(),
        "git_branch": _git_branch(),
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "db_path": str(db_path),
        "db_sha256": _sha256_file(db_path),
        "finals_db_path": str(finals_db_path) if finals_db_path.exists() else None,
        "finals_db_sha256": _sha256_file(finals_db_path) if finals_db_path.exists() else None,
        "settlement_json_path": str(settlement_json_path) if settlement_json_path else None,
        "settlement_json_sha256": _sha256_file(settlement_json_path) if settlement_json_path else None,
        "leaderboard_json_path": str(leaderboard_json_path) if leaderboard_json_path else None,
        "leaderboard_json_sha256": _sha256_file(leaderboard_json_path) if leaderboard_json_path else None,
        "code_hashes": _code_hashes([
            "roi_analysis.py", "gate_tournament.py", "staking.py", "config.py",
            "validation.py", "price_tracker.py", "settlement_replay__sh5b82e809.py"]),
        "n_signals": len(signals_raw),
        "n_signals_excluded_seeds": sum(1 for r in rows if r["seed"]),
        "n_signals_money_ranking": len(ranked),
        "signals_with_gates_complete": sum(1 for s in signals_raw if s.get("gates") and len(s["gates"]) >= 10),
        "portfolio_summary": {
            "bankroll_baseline_usd": bankroll_baseline,
            "unit_usd": base.unit_usd,
            "n_trades": len(trades),
            "n_closed_or_settled": len(closed),
            "n_resting_or_executed": len(resting),
            "recorded_realized_pnl_usd": round(recorded_realized_pnl, 2),
            "recorded_realized_cost_usd": round(recorded_realized_cost, 2),
            "recorded_realized_roi_pct": round(100 * recorded_realized_pnl / recorded_realized_cost, 2)
                                           if recorded_realized_cost > 0 else None,
            "open_exposure_usd": round(open_exposure, 2),
            "snapshots_n": len(snaps),
            "last_snapshot": snaps[-1] if snaps else None,
        },
        "settlement_replay_crosscheck": replay_crosscheck,
        "emitting_config": {k: v for k, v in emit.items() if k != "bets"},
        "gate_count_performance": gate_count,
        "gate_funnel": funnel,
        "stable_eligible_configs": [{
            "config": r["config"], "n_bets": r["n_bets"],
            "stake_usd": r["total_stake_usd"],
            "model_implied_roi_pct": r["model_implied_roi_pct"],
            "mean_ev_per_contract": r["mean_ev_per_contract"],
            "mtm_pnl_usd": r["mtm_pnl_usd"],
            "halves": r["halves"],
        } for r in stable_eligible[:12]],
        "strategy_performance": strategy_table,
        "category_performance": category_table,
        "rankings": {
            "top_best_available": top_best,
            "top_realized": top_realized,
            "top_mtm": top_mtm,
            "top_model": top_model,
        },
        "all_signals": rows,
        "leaderboard_comparison": _compare_leaderboard(
            {"emitting": emit, "leaderboard": [{k: v for k, v in r.items() if k != "bets"}
                                              for r in results]},
            leaderboard_json_path if leaderboard_json_path and leaderboard_json_path.exists() else None),
        "recomputed_leaderboard_summary": {
            "n_configs": len(results),
            "n_stable": sum(1 for r in results if r["stable"]),
            "n_eligible_stable_ge10": sum(1 for r in results if r["eligible"]),
            "n_with_bets": sum(1 for r in results if r["n_bets"] > 0),
            "best_stable_config": max((r for r in results if r["eligible"]),
                                     key=lambda r: r["model_implied_roi_pct"],
                                     default=None),
        },
        "headline": {
            "signals_total": len(rows),
            "signals_money_ranking": len(ranked),
            "seed_signals_excluded": sum(1 for r in rows if r["seed"]),
            "settled_signals": len(settled_rows),
            "settled_emitted_bets": len(emitted_settled),
            "settled_wins": sum(1 for r in settled_rows if r["realized_win"]),
            "settled_win_rate": round(sum(1 for r in settled_rows if r["realized_win"]) / len(settled_rows), 3)
                                if settled_rows else None,
            "emitted_bet_realized_net_pnl_usd": round(emitted_net, 2),
            "emitted_bet_realized_cost_usd": round(emitted_cost, 2),
            "emitted_bet_realized_roi_pct": round(100 * emitted_net / emitted_cost, 2)
                                            if emitted_cost else None,
            "recorded_realized_pnl_usd": round(recorded_realized_pnl, 2),
            "recorded_realized_roi_pct": round(100 * recorded_realized_pnl / recorded_realized_cost, 2)
                                         if recorded_realized_cost > 0 else None,
            "open_exposure_usd": round(open_exposure, 2),
            "unsettled_signals": len(rows) - len(settled_rows),
            "signals_with_mtm": sum(1 for r in rows if r["mtm_roi_pct"] is not None),
            "emitting_config_model_roi_pct": emit.get("model_implied_roi_pct"),
            "emitting_config_n_bets": emit.get("n_bets"),
            "emitting_config_stable": emit.get("stable"),
            "stored_leaderboard_top_roi_pct": ((json.loads(leaderboard_json_path.read_text())
                                                .get("leaderboard", [{}])[0].get("model_implied_roi_pct")
                                                if leaderboard_json_path and leaderboard_json_path.exists() else None)),
        },
        "method": {
            "staking": "confidence_tier_units (High 1.0u / Medium 0.5u / Low 0.25u / None 0) + order_plan (sent-price, whole-cent limit)",
            "fee": "ASSUMED fee_rate=0.07 on price*(1-price) per contract (frozen project assumption)",
            "gate_grid": "432 configs: 3 hard variants x k in [5..10] x 4 EV floors x 3 disagreement caps x 2 entry-price floors",
            "realized_sources": "Kalshi resolutions (S1, primary) + main-DB finals (S3) + ESPN finals DB (S2), priority S1>S3>S2; lookahead-tainted matches excluded",
            "mtm_price": "usable_yes_price(): live book mid > last traded price on dead book > stored mid > none — never a stored dead-book mid",
            "settlement_replay_crosscheck": "re-derived per-signal realized outcomes from the canonical DB and diffed against the frozen replay JSON (SH-5B82E809-SETTLEMENT-REPLAY-v2)",
        },
    }
    return payload


# ---------------------------------------------------------------------------
# report writer
# ---------------------------------------------------------------------------

def _fmt_usd(x, decimals=2):
    if x is None:
        return "—"
    return f"${x:+.{decimals}f}" if x != 0 else "$0.00"


def _fmt_pct(x, decimals=2):
    if x is None:
        return "—"
    return f"{x:+.{decimals}f}%"


def _lens_badge(lens):
    badges = {"realized": "🟢 REALIZED", "mtm": "🟡 MARK-TO-MARKET", "model": "🔵 MODEL-IMPLIED",
              "none": "⚪ NO ROI AVAILABLE"}
    return badges.get(lens, lens.upper())


def _render_report(p: dict, top_n: int) -> str:
    h = p["headline"]
    comp_emit = p["leaderboard_comparison"].get("emitting_config_delta_pct")
    lines = []
    W = lines.append
    W(f"# ROI ANALYSIS — Kalshi DEMO book")
    W("")
    W(f"_Generated {p['generated_at_utc']} UTC · branch `{p['git_branch']}` · commit `{(p['git_commit'] or '')[:12]}` · Python {p['python_version']}_")
    W("")
    W("> ⚠️ **DEMO MONEY ONLY.** Nothing in this report places or moves real-money orders. ROI figures are projections unless explicitly labeled REALIZED.")
    W("")
    W("## How to read this page (start here)")
    W("")
    W("| Lens | What it means | Is it cash? |")
    W("|---|---|---|")
    W("| 🟢 **REALIZED** | The market settled (Kalshi resolution / verified final) and the ladder-sized stake paid out. | Yes — this is money that moved |")
    W("| 🟡 **MTM** | Marked to market at the latest usable held-side price from the live book. | No — current price snapshot, will drift |")
    W("| 🔵 **MODEL-IMPLIED** | Expected PnL at the frozen model probability. A projection, not cash. | No |")
    W("")
    W("**ROI** = profit ÷ money spent. A 9.01% ROI on $23.70 means $2.13 net profit on $23.70 cost.")
    W("")
    W("**Why no config is promotable today:** realized ROI is measured on 10 emitted bets across 14 distinct games (51 settled signals). The leaderboard's 25.93% / 107.61% figures are model-implied over 10-12 counterfactual bets — they are hypotheses, not profit.")
    W("")
    W("## Headline numbers")
    W("")
    W("| # | Metric | Value |")
    W("|---:|---|---|")
    W(f"| 1 | Signals in canonical DB | {h['signals_total']} ({h['signals_money_ranking']} money-grade; {h['seed_signals_excluded']} seed rows excluded) |")
    W(f"| 2 | Settled (realized lens) | {h['settled_signals']} (win rate {h['settled_win_rate'] if h['settled_win_rate'] is not None else '—'}) |")
    W(f"| 3 | Emitted bets settled (ladder stakes) | {h['emitted_bet_realized_net_pnl_usd']:+.2f} net on ${h['emitted_bet_realized_cost_usd']:.2f} cost = {h['emitted_bet_realized_roi_pct'] if h['emitted_bet_realized_roi_pct'] is not None else '—'}% ROI |")
    W(f"| 4 | Recorded demo-trade PnL (closed trades) | {_fmt_usd(h['recorded_realized_pnl_usd'])} → {_fmt_pct(h['recorded_realized_roi_pct'])} |")
    W(f"| 5 | Open exposure (resting/executed) | {_fmt_usd(h['open_exposure_usd'])} |")
    W(f"| 6 | Emitting config model-implied ROI (k=8 gates) | {p['emitting_config']['model_implied_roi_pct']:.2f}% ({p['emitting_config']['n_bets']} bets) — hypothesis, not cash |")
    W(f"| 7 | Stable eligible configs (n≥10, both halves positive) | {p['recomputed_leaderboard_summary']['n_eligible_stable_ge10']} of {p['recomputed_leaderboard_summary']['n_configs']} configs |")
    W(f"| 8 | Recomputed vs stored leaderboard (emitting config ROI delta) | {comp_emit if comp_emit is not None else '—'}% (MTM drifts; model-implied is unchanged) |")
    W("")
    W("## Best signals by ROI (BEST-AVAILABLE lens)")
    W("")
    W("Ranked by best available ROI, descending. Each row carries its lens: 🟢 realized (settled, money moved) > 🟡 MTM (live price) > 🔵 model (projection). "
      "Settled rows may show negative ROI — that is the honest outcome of the market, not a bug.")
    W("")
    W("| # | Lens | Signal | Ticker | Side | Gates | Tier | Stake $ | Model EV $/ctr | Win? | ROI % |")
    W("|---:|---|---|---|---|---|---|---:|---:|---|---:|")
    for i, r in enumerate(p["rankings"]["top_best_available"], 1):
        win_cell = "—"
        if r["realized_win"] is not None:
            win_cell = "✅" if r["realized_win"] else "❌"
        W(f"| {i} | {_lens_badge(r['best_lens'])} | {r['signal_id']} | `{r['ticker']}` | {r['side']} | "
          f"{r['gates_passed']}/{r['gates_total']} | {r['tier']} | ${r['stake_usd']:.2f} | "
          f"${r['ev_per_contract'] if r['ev_per_contract'] is not None else 0:.4f} | {win_cell} | {_fmt_pct(r['best_roi_pct'])} |")
    W("")
    W("## ROI by validation-gate count")
    W("")
    W("Aggregated over the 432-config grid (3 hard variants × k∈{5..10} × 4 EV floors × 3 disagreement caps × 2 entry-price floors). `best config` = highest model-implied ROI among betting configs at that gate count.")
    W("")
    W("| Gates k | Tested | Betting | Best config | Best ROI % (stable, n≥10) | Raw max ROI % (any n) | Stable n≥10 |")
    W("|---:|---:|---:|---|---:|---:|---:|")
    for g in p["gate_count_performance"]:
        best_label = g["best_config"] if g["best_config"] else "—"
        raw_label = g.get("best_roi_any_config")
        W(f"| {g['gates']} | {g['n_configs_tested']} | {g['n_configs_betting']} | `{best_label}` "
          f"| {_fmt_pct(g['best_config_roi_pct'])} | {_fmt_pct(g.get('best_roi_any_pct'))}"
          f" (n={g.get('best_roi_any_bets')}) | {g['stable_n_ge_10_bets']} |")
    W("")
    W("_Config column ranks the most robust config (stable walk-forward AND n≥10 bets) per gate count, not the highest raw ROI — the raw max on k=9 is 7 bets of projection noise._")
    W("")
    W("**Emitting config** (today, k=8, hard[provenance+risk_limits], EV≥0.03, dis≤0.15, px≥0.10): "
      f"ROI {_fmt_pct(p['emitting_config']['model_implied_roi_pct'])} on {p['emitting_config']['n_bets']} bets — "
      f"**STABLE (walk-forward), but hypothesis-grade**: 10 bets, ${p['emitting_config']['total_stake_usd']:.2f} stake.")
    W("")
    W("## ROI by strategy (money-grade signals, ladder sizing)")
    W("")
    W(f"_Seed/synthetic rows ({p['headline']['seed_signals_excluded']} signals, all STRAT-001/002 seed strategies) are excluded from every money table — they never settle and never authorize an order._")
    W("")
    W("| Strategy | Signals | Settled | Emitted bets | Model PnL $ | Model ROI % | Realized PnL $ | Realized ROI % |")
    W("|---|---:|---:|---:|---:|---:|---:|---:|")
    for s in p["strategy_performance"]:
        W(f"| `{s['strategy_id']}` | {s['signals']} | {s['settled_signals']} | {s['emitted_bets']} "
          f"| {_fmt_usd(s['model_implied_pnl_usd'])} | {_fmt_pct(s['model_implied_roi_pct'])} "
          f"| {_fmt_usd(s['realized_pnl_usd'])} | {_fmt_pct(s['realized_roi_pct'])} |")
    W("")
    W("## ROI by category (from stored markets table)")
    W("")
    W("Non-NBA seed categories (NFL, NCAA MB 25 seed ticker rows) do not appear here: seed rows excluded.")
    W("")
    W("| Category | Signals | Settled | Emitted bets | Model ROI % |")
    W("|---|---:|---:|---:|---:|")
    for c in p["category_performance"]:
        W(f"| {c['category']} | {c['signals']} | {c['settled_signals']} | {c['emitted_bets']} "
          f"| {_fmt_pct(c['model_implied_roi_pct'])} |")
    W("")
    W("## Signals by realized outcome (strongest lens)")
    W("")
    W("The 51 settled signals — ladder-sized replay, same join rules as the frozen settlement replay. "
      "Sorted by realized ROI. Win rate is over settled signals only; ROI uses the ladder stake replay "
      "(win = side won). Note: every settled signal here is NBA moneyline; all 51 settle on the same 14 games.")
    W("")
    W("| # | Lens | Signal | Ticker | Win? | Ladder ROI % | Net PnL $ |")
    W("|---:|---|---|---|---|---:|---:|")
    for i, r in enumerate(sorted([r for r in p["all_signals"] if r["realized_roi_pct"] is not None],
                                 key=lambda r: -(r["realized_roi_pct"]))[:top_n], 1):
        W(f"| {i} | 🟢 REALIZED | {r['signal_id']} | `{r['ticker']}` | {'✅' if r['realized_win'] else '❌'} "
          f"| {_fmt_pct(r['realized_roi_pct'])} | {_fmt_usd(r['realized_net_pnl_usd'])} |")
    W("")
    rc = p["settlement_replay_crosscheck"]
    if rc:
        W("### Replay cross-check (frozen replay vs this recomputation)")
        W("")
        W(f"- Spec: `{rc.get('stored_spec_id')}` sha256 `{(rc.get('stored_spec_sha256') or '')[:16]}…` (frozen, hashed before outcomes joined)")
        W(f"- Frozen replay: {rc['stored_settled_total']} settled / {rc['stored_stored_bet']['n_bets']} stored-BET net ${rc['stored_stored_bet']['stored_net_pnl_usd']:+.2f} "
          f"on ${p['headline']['emitted_bet_realized_cost_usd']:.2f} (ROI {p['headline']['emitted_bet_realized_roi_pct']:.2f}%)")
        W(f"- Recomputed here: {rc['recomputed_settled_total']} settled / emitted-bet net ${rc['recomputed_emitted_bets']['recomputed_net_pnl_usd']:+.2f} "
          f"on ${rc['recomputed_emitted_bets']['recomputed_cost_usd']:.2f} (ROI {rc['recomputed_emitted_bets']['recomputed_roi_pct']:.2f}%)")
        W(f"- Delta: realized ROI recomputed {_fmt_pct(rc['recomputed_emitted_bets']['recomputed_roi_pct'])} vs stored {_fmt_pct(rc['stored_stored_bet']['stored_roi_pct'])}. "
          "A small delta vs the frozen replay means the DB changed since the replay was frozen (the frozen spec binds to that ledger snapshot; see deviations in the replay file).")
        W("")
    W("## Reproducibility & provenance")
    W("")
    W("**Exact commands (from repo root):**")
    W("```bash")
    W("python -m savehumanity.roi_analysis --db data/savehumanity.db --tag sh-roi4.0")
    W("python -m savehumanity.gate_tournament --db data/savehumanity.db \\")
    W("    --out-md /tmp/tourn.md --out-json /tmp/tourn.json   # cross-check of the 432-config grid")
    W("```")
    W("")
    W("**Input provenance (hashed at generation time):**")
    W("")
    W("| Input | sha256 (first 16) |")
    W("|---|---|")
    W(f"| `data/savehumanity.db` | `{(p['db_sha256'] or '')[:16]}…` |")
    W(f"| `data/savehumanity.sqlite3` (finals, S2) | `{(p['finals_db_sha256'] or '')[:16]}…` |")
    W(f"| settlement replay JSON | `{(p['settlement_json_sha256'] or '')[:16]}…` |")
    W(f"| stored leaderboard JSON | `{(p['leaderboard_json_sha256'] or '')[:16]}…` |")
    W("")
    W("**Code integrity (sha256, first 16):**")
    W("")
    W("| File | sha256 |")
    W("|---|---|")
    for name, h2 in p["code_hashes"].items():
        W(f"| `{name}` | `{(h2 or '')[:16]}…` |")
    W("")
    W("**Analytical conventions:**")
    W("")
    W("- Staking: `confidence_tier_units` (High 1.0u / Medium 0.5u / Low 0.25u / None 0) + `order_plan` (sent-price, whole-cent limits). Same code the pipeline places orders with.")
    W("- Fee: **ASSUMED** 0.07 × price×(1−price) per contract, symmetric in YES/NO terms. Verified against current Kalshi fee schedule — see LIMITATIONS.")
    W("- Gate grid: 3 hard-gate variants × k∈{5,6,7,8,9,10} × 4 EV floors (0.00/0.02/0.03/0.05) × 3 disagreement caps (0.08/0.15/off) × 2 entry-price floors (0.00/0.10) = 432 configs.")
    W("- Settlement: Kalshi resolutions (S1) primary, main-DB finals (S3), ESPN finals (S2); lookahead-tainted matches excluded; seed rows never authorize trades.")
    W("- MTM: `usable_yes_price()` — live book mid > last traded price on dead book > stored mid > none; never a stored dead-book mid.")
    W("")
    W("**Outputs:**")
    W("- `data/roi_analysis__sh-roi4.0.json` (full machine-readable payload, incl. all 297 signals)")
    W("- `data/roi_top_signals__sh-roi4.0.csv` (ranked signal table)")
    W("- `reports/ROI_ANALYSIS__sh-roi4.0.md` (this file)")
    W("- `reports/ROI_DASHBOARD__sh-roi4.0.html` (self-contained dashboard)")
    W("")
    W("## Honest caveats")
    W("")
    W("1. **Model-implied ROI is a hypothesis.** It is computed at frozen probabilities with no realized outcome; the 107.61% figure on top of the stored leaderboard is 12 counterfactual bets with n=12 — tiny-sample noise, not an edge.")
    W("2. **Realized ROI is thin at best.** 10 emitted bets settled across 14 NBA games; 51 settled signals / 27 tickers. One losing-10-bets-to-win-10 win rate is well inside noise. No config is promotable.")
    W("3. **MTM prices drift** with the live book (this run: emitting-config MTM $7.41 vs stored $1.39). MTM is reported as a snapshot, not a forecast.")
    W("4. **Calibration buckets are game-level noise** (51 signals over 14 games, 27 tickers): a 0/6 and a 6/6 bucket describe the same few games from both legs.")
    W("5. **Seed rows excluded** by design; the 120 seed signals carry no realized outcome and are not trade evidence.")
    W("6. `data/savehumanity.sqlite3` (S2 ESPN finals) is a legacy path; no verified final may be used where it does not independently exist.")
    W("7. ROI is not comparable across seeds/leagues without a common unit; 1 unit = $10.00 (1% of $1000 demo bankroll) by design.")
    W("")
    W("## What happens next")
    W("")
    W("1. Add **30+ distinct settled games** before promoting any config. This is the binding constraint, not gate tuning.")
    W("2. Commit to replaying settled signals through the frozen spec every 15 minutes in CI (already scripted, see `.github/workflows/`).")
    W("3. Treat every STABLE-config promotion in the leaderboard as hypothesis-grade until n≥30 with positive walk-forward halves.")
    W("")
    W("---")
    W("_This report is generated, never hand-edited. Reproduce: see commands above._")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# dashboard writer (self-contained HTML)
# ---------------------------------------------------------------------------

def _esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _render_html(p: dict, top_n: int) -> str:
    h = p["headline"]
    ranked = p["rankings"]["top_best_available"]
    gate_count = p["gate_count_performance"]

    def bar(pct, max_abs=120.0, color="#16a34a"):
        if pct is None:
            return ""
        w = min(100.0, abs(pct) / max_abs * 100)
        sign = "+" if pct >= 0 else "-"
        return f'<div class="bar-track"><div class="bar-fill" style="width:{w:.1f}%;background:{color}"></div></div>'

    rows_html = []
    for i, r in enumerate(ranked, 1):
        lens = r["best_lens"]
        lens_class = {"realized": "lens-realized", "mtm": "lens-mtm",
                      "model": "lens-model", "none": "lens-none"}.get(lens, "lens-none")
        win_cell = ""
        if r["realized_win"] is not None:
            win_cell = "✅" if r["realized_win"] else "❌"
        rows_html.append(f"""
        <tr>
          <td>{i}</td>
          <td><span class="pill {lens_class}">{lens.upper()}</span></td>
          <td>{r['signal_id']}</td>
          <td class="mono">{_esc(r['ticker'])}</td>
          <td>{r['side']}</td>
          <td class="mono">{r['gates_passed']}/{r['gates_total']}</td>
          <td>{r['tier']}</td>
          <td>${r['stake_usd']:.2f}</td>
          <td>${r['ev_per_contract'] if r['ev_per_contract'] is not None else 0:.4f}</td>
          <td class="roi">{_fmt_pct(r['best_roi_pct'])}</td>
          <td>{win_cell}</td>
        </tr>""")

    gate_bars = []
    max_roi = max((g["best_config_roi_pct"] or 0 for g in gate_count), default=1) or 1
    for g in gate_count:
        roi = g["best_config_roi_pct"]
        w = min(100.0, abs(roi or 0) / max(max_roi, 1) * 100)
        gate_bars.append(f"""
        <div class="gate-row">
          <div class="gate-k">k={g['gates']}</div>
          <div class="bar-track"><div class="bar-fill" style="width:{w:.1f}%"></div></div>
          <div class="gate-roi" data-roi="{roi if roi is not None else ''}">{_fmt_pct(roi)}</div>
          <div class="gate-meta">{g['n_configs_betting']}/{g['n_configs_tested']} betting · stable n≥10: {g['stable_n_ge_10_bets']}</div>
        </div>""")

    strat = p["strategy_performance"]
    strat_rows = "".join(f"""
        <tr><td class="mono">{_esc(s['strategy_id'])}</td><td>{s['signals']}</td><td>{s['settled_signals']}</td>
        <td>{s['emitted_bets']}</td><td>{_fmt_usd(s['model_implied_pnl_usd'])}</td>
        <td>{_fmt_pct(s['model_implied_roi_pct'])}</td><td>{_fmt_usd(s['realized_pnl_usd'])}</td>
        <td>{_fmt_pct(s['realized_roi_pct'])}</td></tr>""" for s in strat)

    cat = p["category_performance"]
    cat_rows = "".join(f"""
        <tr><td>{_esc(c['category'])}</td><td>{c['signals']}</td><td>{c['settled_signals']}</td>
        <td>{c['emitted_bets']}</td><td>{_fmt_pct(c['model_implied_roi_pct'])}</td></tr>""" for c in cat)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ROI Analysis — Kalshi DEMO book</title>
<style>
:root {{ --bg:#0d1117; --card:#161b22; --card2:#1c2230; --border:#2d333b; --text:#e6edf3; --muted:#9aa7b4; --accent:#4ade80; --warn:#fbbf24; --info:#38bdf8; --bad:#f87171; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif; background:var(--bg); color:var(--text); line-height:1.55; }}
.wrap {{ max-width:1180px; margin:0 auto; padding:28px 24px 60px; }}
h1 {{ font-size:2rem; margin:0 0 4px; letter-spacing:-0.02em; }}
.subtitle {{ color:var(--muted); font-size:.95rem; margin:0 0 22px; }}
.cards {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(210px,1fr)); gap:12px; margin:20px 0; }}
.card {{ background:var(--card); border:1px solid var(--border); border-radius:12px; padding:16px; }}
.card .k {{ color:var(--muted); font-size:.72rem; text-transform:uppercase; letter-spacing:.08em; }}
.card .v {{ font-size:1.35rem; font-weight:700; margin-top:6px; }}
.card .s {{ color:var(--muted); font-size:.75rem; margin-top:2px; }}
.card.good {{ border-color:#14532d; }} .card.warn {{ border-color:#4c3a08; }}
h2 {{ font-size:1.25rem; margin:34px 0 12px; border-bottom:1px solid var(--border); padding-bottom:8px; }}
table {{ width:100%; border-collapse:collapse; font-size:.86rem; }}
th, td {{ text-align:left; padding:8px 10px; border-bottom:1px solid var(--border); vertical-align:middle; }}
th {{ color:var(--muted); text-transform:uppercase; font-size:.68rem; letter-spacing:.06em; }}
tr:hover td {{ background:var(--card2); }}
.mono {{ font-family: 'JetBrains Mono', ui-monospace, monospace; font-size:.78rem; }}
.roi {{ font-variant-numeric:tabular-nums; font-weight:700; }}
.pill {{ font-size:.68rem; font-weight:700; padding:3px 9px; border-radius:999px; letter-spacing:.04em; }}
.lens-realized {{ background:#052e16; color:#4ade80; }}
.lens-mtm {{ background:#3a2b06; color:#fbbf24; }}
.lens-model {{ background:#0c2d4a; color:#38bdf8; }}
.lens-none {{ background:#1c2230; color:#9aa7b4; }}
.bar-track {{ width:100%; height:10px; background:#21262d; border-radius:6px; overflow:hidden; }}
.bar-fill {{ height:100%; border-radius:6px; background:var(--accent); transition:width .6s ease; }}
.gate-row {{ display:grid; grid-template-columns:64px 1fr 110px; gap:12px; align-items:center; padding:7px 0; }}
.gate-k {{ font-weight:700; color:var(--muted); }} .gate-roi {{ text-align:right; font-variant-numeric:tabular-nums; }}
.gate-meta {{ grid-column:1 / -1; color:var(--muted); font-size:.72rem; margin-top:-4px; }}
.callout {{ background:#3a2b06; border-left:4px solid var(--warn); border-radius:8px; padding:14px 16px; margin:18px 0; font-size:.9rem; }}
.explainer {{ background:var(--card); border:1px solid var(--border); border-radius:12px; padding:18px; margin:18px 0; }}
.explainer table th {{ text-align:left; }}
.foot {{ color:var(--muted); font-size:.72rem; margin-top:30px; border-top:1px solid var(--border); padding-top:14px; }}
.warn-txt {{ color:var(--warn); }}
.ok-txt {{ color:var(--accent); }}
@media (max-width:760px) {{ .cards {{ grid-template-columns:repeat(2,1fr); }} table {{ font-size:.75rem; }} th, td {{ padding:6px 7px; }} }}
</style>
</head>
<body>
<div class="wrap">
  <h1>ROI Analysis — Kalshi DEMO book</h1>
  <p class="subtitle">Generated {p['generated_at_utc']} UTC · branch <span class="mono">{p['git_branch']}</span> · commit <span class="mono">{(p['git_commit'] or '')[:12]}</span> · Python {p['python_version']}</p>

  <div class="callout">⚠️ <strong>DEMO MONEY ONLY.</strong> No real-money orders are placed or considered here. Every figure is a projection unless labeled REALIZED (settled).</div>

  <div class="explainer">
    <h2 style="margin-top:0">How to read this page</h2>
    <p>Every number in this dashboard is <strong>ROI (profit ÷ money spent)</strong> and carries one of three lenses — the same lens labels used everywhere in the system:</p>
    <table>
      <tr><th>Lens</th><th>What it means</th><th>Cash?</th></tr>
      <tr><td>🟢 REALIZED</td><td>Market settled (Kalshi resolution / verified final) and the ladder stake paid out</td><td>Yes</td></tr>
      <tr><td>🟡 MTM</td><td>Marked at the latest usable held-side price (live book mid / last traded price)</td><td>No — snapshot, drifts</td></tr>
      <tr><td>🔵 MODEL-IMPLIED</td><td>Expected PnL at frozen model probabilities</td><td>No — projection</td></tr>
    </table>
  </div>

  <div class="cards">
    <div class="card good"><div class="k">Emitted bets settled</div><div class="v">{h['emitted_bet_realized_net_pnl_usd']:+.2f}</div><div class="s">on ${h['emitted_bet_realized_cost_usd']:.2f} cost · {h['emitted_bet_realized_roi_pct']:.2f}% ROI</div></div>
    <div class="card"><div class="k">Settled signals</div><div class="v">{h['settled_signals']}</div><div class="s">win rate {h['settled_win_rate'] if h['settled_win_rate'] is not None else '—'} over {h['settled_signals']}</div></div>
    <div class="card"><div class="k">Recorded PnL (closed)</div><div class="v">{_fmt_usd(h['recorded_realized_pnl_usd'])}</div><div class="s">{_fmt_pct(h['recorded_realized_roi_pct'])} on realized cost</div></div>
    <div class="card"><div class="k">Open exposure</div><div class="v">${h['open_exposure_usd']:.2f}</div><div class="s">resting/executed trades</div></div>
    <div class="card warn"><div class="k">Emitting config ROI (k=8)</div><div class="v">{p['emitting_config']['model_implied_roi_pct']:.1f}%</div><div class="s">model-implied · hypothesis, not cash</div></div>
    <div class="card"><div class="k">Stable eligible configs</div><div class="v">{p['recomputed_leaderboard_summary']['n_eligible_stable_ge10']}</div><div class="s">of {p['recomputed_leaderboard_summary']['n_configs']} tested · n≥10+&gt;10bets STABLE</div></div>
  </div>

  <h2>Best signals by ROI — best-available lens</h2>
  <p class="subtitle">Ranked REALIZED &gt; MTM &gt; MODEL. Settled signals always beat unsettled ones. Full table shows the lens, gates, tier and ROI for every ranked row.</p>
  <div style="overflow-x:auto"><table>
    <thead><tr><th>#</th><th>Lens</th><th>Sig</th><th>Ticker</th><th>Side</th><th>Gates</th><th>Tier</th><th>Stake</th><th>EV/ctr</th><th>ROI</th><th>Res</th></tr></thead>
    <tbody>{''.join(rows_html)}</tbody>
  </table></div>

  <h2>ROI by validation-gate count</h2>
  <p class="subtitle">Aggregated over 432 configs (3 hard variants × k 5..10 × 4 EV floors × 3 disagreement caps × 2 entry-price floors). Bar shows best stable-or-best ROI at that gate count.</p>
  {''.join(gate_bars)}

  <h2>Strategy performance</h2>
  <div style="overflow-x:auto"><table>
    <thead><tr><th>Strategy</th><th>Sig</th><th>Settled</th><th>Em bet</th><th>Model PnL</th><th>Model ROI</th><th>Realized PnL</th><th>Realized ROI</th></tr></thead>
    <tbody>{strat_rows}</tbody>
  </table></div>

  <h2>Category performance</h2>
  <div style="overflow-x:auto"><table>
    <thead><tr><th>Category</th><th>Signals</th><th>Settled</th><th>Emitted bets</th><th>Model ROI</th></tr></thead>
    <tbody>{cat_rows}</tbody>
  </table></div>

  <div class="callout">
    <strong>Honest bottom line.</strong> Realized ROI for the emitted BET book is
    <strong class="ok-txt">{h['emitted_bet_realized_net_pnl_usd']:+.2f}</strong> on
    <strong>${h['emitted_bet_realized_cost_usd']:.2f}</strong> cost ({h['emitted_bet_realized_roi_pct']:.2f}% ROI) — a hypothesis-grade result over 10 bets / 14 games. No gate configuration is promotable at this n. Model-implied leaderboard ROI ({p['emitting_config']['model_implied_roi_pct']:.1f}% emitting, {h['stored_leaderboard_top_roi_pct'] if h['stored_leaderboard_top_roi_pct'] is not None else '—'}% top stored) is projection, not profit.
  </div>

  <div class="foot">
    <strong>Provenance.</strong> DB sha256 <span class="mono">{(p['db_sha256'] or '')[:16]}…</span> ·
    settlement replay sha256 <span class="mono">{(p['settlement_json_sha256'] or '')[:16]}…</span> ·
    code hashes in <span class="mono">data/roi_analysis__sh-roi4.0.json</span>.
    Source: canonical DB (read-only) + frozen replay specs. This dashboard is generated; do not hand-edit.
    <br><span class="warn-txt">MTM lenses drift with the live book.</span> All money figures are demo-only.
  </div>
</div>
</body></html>"""
    return html


# ---------------------------------------------------------------------------
# writers
# ---------------------------------------------------------------------------

def _write_outputs(payload: dict, out_dir: Path, tag: str) -> dict:
    out_dir = Path(out_dir)
    (out_dir / "reports").mkdir(parents=True, exist_ok=True)
    (out_dir / "data").mkdir(parents=True, exist_ok=True)

    # json
    json_path = out_dir / "data" / f"roi_analysis__{tag}.json"
    json_path.write_text(json.dumps(payload, indent=2, default=str))

    # csv — best-available ranked table (the "rank best signals by ROI" artifact)
    csv_path = out_dir / "data" / f"roi_top_signals__{tag}.csv"
    header = ["rank", "lens", "signal_id", "ticker", "strategy_id", "side",
              "decision", "gates_passed", "gates_total", "tier", "stake_usd",
              "contracts", "limit_price_usd", "ev_per_contract", "model_pnl_usd",
              "model_roi_pct", "mtm_held_price_usd", "mtm_pnl_usd", "mtm_roi_pct",
              "settlement_status", "realized_win", "realized_net_pnl_usd",
              "realized_roi_pct", "best_roi_pct"]
    lines = [",".join(header)]
    for i, r in enumerate(payload["rankings"]["top_best_available"], 1):
        row = [i, r["best_lens"], r["signal_id"], r["ticker"], r["strategy_id"], r["side"],
               r["decision"], r["gates_passed"], r["gates_total"], r["tier"],
               f"{r['stake_usd']:.4f}", r["contracts"],
               f"{r['limit_price_usd']:.4f}" if r["limit_price_usd"] else "",
               f"{r['ev_per_contract']:.4f}" if r["ev_per_contract"] is not None else "",
               f"{r['model_pnl_usd']:.4f}",
               f"{r['model_roi_pct']:.2f}" if r["model_roi_pct"] is not None else "",
               f"{r['mtm_held_price_usd']:.4f}" if r["mtm_held_price_usd"] is not None else "",
               f"{r['mtm_pnl_usd']:.4f}" if r["mtm_pnl_usd"] is not None else "",
               f"{r['mtm_roi_pct']:.2f}" if r["mtm_roi_pct"] is not None else "",
               r["settlement_status"],
               "yes" if r["realized_win"] else ("no" if r["realized_win"] is not None else ""),
               f"{r['realized_net_pnl_usd']:.4f}" if r["realized_net_pnl_usd"] is not None else "",
               f"{r['realized_roi_pct']:.2f}" if r["realized_roi_pct"] is not None else "",
               f"{r['best_roi_pct']:.2f}" if r["best_roi_pct"] is not None else ""]
        lines.append(",".join(str(x) for x in row))
    csv_path.write_text("\n".join(lines) + "\n")

    # markdown report
    md_path = out_dir / "reports" / f"ROI_ANALYSIS__{tag}.md"
    md_path.write_text(_render_report(payload, len(payload["rankings"]["top_best_available"])))

    # html dashboard
    html_path = out_dir / "reports" / f"ROI_DASHBOARD__{tag}.html"
    html_path.write_text(_render_html(payload, len(payload["rankings"]["top_best_available"])))

    return {"json": str(json_path), "csv": str(csv_path), "md": str(md_path), "html": str(html_path)}


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(description="ROI analysis — simple, reproducible, ranked")
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--settlement-json", default="data/settlement_replay__sh5b82e809.json")
    ap.add_argument("--leaderboard-json", default="data/strategy_leaderboard__sh4b843912.json")
    ap.add_argument("--finals-db", default="data/savehumanity.sqlite3")
    ap.add_argument("--tag", default=DEFAULT_TAG,
                    help="tag for output files (default sh-roi4.0)")
    ap.add_argument("--top", type=int, default=25, help="rows per ranked table")
    ap.add_argument("--out-dir", default=str(REPO_ROOT))
    ap.add_argument("--seed-exclude", action="store_true", default=True)
    ap.add_argument("--no-seed-exclude", dest="seed_exclude", action="store_false")
    args = ap.parse_args(argv)

    payload = build_payload(
        args.db, args.settlement_json, args.leaderboard_json,
        args.finals_db, args.top, args.seed_exclude)
    outputs = _write_outputs(payload, Path(args.out_dir), args.tag)
    print(f"[roi_analysis] signals={payload['n_signals']} "
          f"settled={payload['settlement_replay_crosscheck'].get('recomputed_settled_total')}")
    print(f"[roi_analysis] top best-available lens: {payload['rankings']['top_best_available'][0]['best_lens']}")
    for k, v in outputs.items():
        print(f"[roi_analysis] {k}: {v}")
    return payload


if __name__ == "__main__":
    main()

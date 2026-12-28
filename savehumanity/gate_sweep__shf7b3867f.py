"""Validation-gate configuration sweep + settlement audit (session shf7b3867f).

Frozen spec: ``strategies_prereg/SWEEP-GATE-CONFIG__shf7b3867f_v1.json``
(sha256 sidecar verified at run time). This module:

1. Replays EVERY stored signal (deduped to latest per
   strategy/game/ticker/side) under competing gate configurations on the
   *identical* stored gate evaluations — threshold sweep 5..10 of 10,
   five hard-gate sets, EV floors, and leave-one-gate-out rosters.
   Original signals/thresholds are never edited; the sweep only reads.
2. Joins deduped signals and the 10 DB trades to Kalshi demo poll
   resolutions (exact ticker, ``status=finalized``) and cross-checks
   winners against the ESPN finals feed. Resting-trade PnL from those
   outcomes is reported as a separate COUNTERFACTUAL book — fill status
   is unverified (demo geo-block, LIMITATIONS L18), so it never merges
   into booked ROI and no canonical settlement is written here.
3. Studies the time x price relationship on DB ``price_ticks`` with
   series-init ticks (mid <= 0) excluded from jump detection
   (suggestions S25).

Read-only: the DB is opened ``mode=ro``; outputs are a JSON payload and
a Markdown report. DEMO research only — no orders, no credentials.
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
from collections import defaultdict
from pathlib import Path

from .config import Config
from .gates import fee_estimate
from .staking import confidence_tier_units, ev_per_contract
from .validation import EXECUTION_PROFILE_GATES, canonical_gate_key

HARD_SETS: dict[str, tuple[str, ...]] = {
    "FROZEN_SPORTS": ("provenance", "risk_limits"),
    "SLATE_STRICT": ("provenance", "risk_limits", "agreement"),
    "MARKET_STRICT": ("provenance", "risk_limits", "edge_ev", "edge_vs_market"),
    "PROV_ONLY": ("provenance",),
    "NONE_DIAGNOSTIC_ONLY": (),
}
BOOTSTRAP_SEED = 20261228
BOOTSTRAP_N = 2000
EPS = 1e-12


# --------------------------------------------------------------------------
# Loading (read-only)
# --------------------------------------------------------------------------
def _connect_ro(db_path: str | Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{Path(db_path)}?mode=ro", uri=True)


def parse_disagreement(gates: dict[str, dict], default: float = 0.15) -> float:
    """Disagreement from the stored AGREEMENT gate value.

    Stored values look like ``"0.5215"`` (market slate) or ``"0.1082"``
    (sports |pA-pB|). Non-numeric values fall back to ``default`` — a
    deliberately un-optimistic value that can earn at most the Low tier.
    """
    row = gates.get("agreement")
    if not row:
        return default
    try:
        v = float(str(row.get("value")).strip())
    except (TypeError, ValueError):
        return default
    return v if math.isfinite(v) and 0.0 <= v <= 1.0 else default


def load_deduped_signals(conn: sqlite3.Connection) -> list[dict]:
    """Latest signal per (strategy, game, ticker, side) with its gates.

    Repeated pipeline cycles re-emit the same matchup; sweeping all 193
    rows would count one game up to a dozen times (see RANKINGS.md).
    The deduped universe is the honest denominator for selection rates.
    """
    conn.row_factory = sqlite3.Row
    sigs = [dict(r) for r in conn.execute(
        "SELECT id, ts, game_id, ticker, strategy_id, side, model_prob, "
        "market_prob, price_usd, ev_per_contract, units, decision, "
        "decision_reason FROM signals ORDER BY ts, id")]
    gates_by_signal: dict[int, dict[str, dict]] = defaultdict(dict)
    for r in conn.execute(
            "SELECT signal_id, gate_name, passed, value, detail "
            "FROM validation_gates"):
        key = canonical_gate_key(r["gate_name"])
        if key:
            gates_by_signal[r["signal_id"]][key] = {
                "passed": bool(r["passed"]), "value": r["value"],
                "detail": r["detail"]}
    latest: dict[tuple, dict] = {}
    for s in sigs:
        k = (s["strategy_id"], s["game_id"], s["ticker"], s["side"])
        if k not in latest or (s["ts"], s["id"]) >= (latest[k]["ts"], latest[k]["id"]):
            latest[k] = s
    out = []
    for s in latest.values():
        gates = gates_by_signal.get(s["id"], {})
        keys = set(gates)
        profile = next((name for name, roster in EXECUTION_PROFILE_GATES.items()
                        if set(roster) == keys), None)
        out.append({**s, "gates": gates, "profile": profile,
                    "disagreement": parse_disagreement(gates)})
    return sorted(out, key=lambda s: (s["ts"] or 0, s["id"]))


# --------------------------------------------------------------------------
# Selection core (pure — unit-tested on synthetic signals)
# --------------------------------------------------------------------------
def pass_fraction(signal: dict, drop: str | None = None) -> tuple[int, int]:
    gates = {k: v for k, v in signal["gates"].items() if k != drop}
    n = len(gates)
    return sum(1 for v in gates.values() if v["passed"]), n


def select_signals(signals: list[dict], *, min_pass: int = 8,
                   hard_gates: tuple[str, ...] = HARD_SETS["FROZEN_SPORTS"],
                   ev_floor: float = 0.0, drop_gate: str | None = None,
                   cfg: Config | None = None) -> list[dict]:
    """Replay stored gate evaluations under one configuration.

    A signal is selected iff: its remaining roster is complete (exactly
    the profile roster minus the dropped gate), passes >= ``min_pass``
    of that roster, every hard gate is present in the roster and passed,
    and stored EV >= ``ev_floor``. Hard gates never silently pass by
    absence. Units are recomputed with the governing staking ladder.
    """
    cfg = cfg or Config()
    selected = []
    for s in signals:
        gates = {k: v for k, v in s["gates"].items() if k != drop_gate}
        if s.get("profile") is None:
            continue  # unknown/incomplete roster can never be selected
        roster = set(EXECUTION_PROFILE_GATES[s["profile"]]) - ({drop_gate} if drop_gate else set())
        if set(gates) != roster:
            continue
        n_pass = sum(1 for v in gates.values() if v["passed"])
        if n_pass < min_pass:
            continue
        if any(h not in gates or not gates[h]["passed"] for h in hard_gates):
            continue
        ev = s.get("ev_per_contract")
        if ev is None or ev < ev_floor:
            continue
        sizing = confidence_tier_units(
            p_final=float(s["model_prob"]), price_usd=float(s["price_usd"]),
            disagreement=float(s.get("disagreement", 0.15)),
            ev_usd=float(ev), fee_rate=cfg.fee_rate, cfg=cfg)
        selected.append({**s, "n_pass": n_pass, "roster_n": len(gates),
                         "units_recomputed": sizing["units"],
                         "tier": sizing["tier"]})
    return selected


def bootstrap_ci(values: list[float], *, seed: int = BOOTSTRAP_SEED,
                 n: int = BOOTSTRAP_N) -> tuple[float, float] | None:
    if not values:
        return None
    if len(values) == 1:
        return (values[0], values[0])
    rng = random.Random(seed)
    means = []
    m = len(values)
    for _ in range(n):
        means.append(statistics.fmean(values[rng.randrange(m)] for _ in range(m)))
    means.sort()
    lo = means[int(0.025 * (n - 1))]
    hi = means[int(0.975 * (n - 1))]
    return (round(lo, 4), round(hi, 4))


def config_metrics(selected: list[dict], universe_n: int, cfg: Config) -> dict:
    evs = [float(s["ev_per_contract"]) for s in selected]
    stake = sum(float(s["units_recomputed"]) * cfg.unit_usd for s in selected)
    profit = sum(float(s["units_recomputed"]) * cfg.unit_usd
                 * float(s["ev_per_contract"]) / float(s["price_usd"])
                 for s in selected if float(s["price_usd"]) > 0)
    return {
        "n_selected": len(selected),
        "selection_rate": round(len(selected) / universe_n, 4) if universe_n else 0.0,
        "mean_ev": round(statistics.fmean(evs), 4) if evs else None,
        "sum_ev": round(sum(evs), 4),
        "units_total": round(sum(float(s["units_recomputed"]) for s in selected), 2),
        "expected_profit_usd": round(profit, 2),
        "expected_roi_on_stake": round(profit / stake, 4) if stake > 0 else None,
        "bootstrap_ci_mean_ev": bootstrap_ci(evs),
    }


def run_sweeps(signals: list[dict], cfg: Config) -> list[dict]:
    rows: list[dict] = []
    universe_n = len(signals)
    for hard_name, hard in HARD_SETS.items():
        for min_pass in (5, 6, 7, 8, 9, 10):
            sel = select_signals(signals, min_pass=min_pass, hard_gates=hard, cfg=cfg)
            rows.append({"config": f"thr{min_pass}__{hard_name}",
                         "kind": "threshold_x_hardset", "min_pass": min_pass,
                         "hard_set": hard_name, "ev_floor": 0.0,
                         **config_metrics(sel, universe_n, cfg)})
    for floor in (0.02, 0.05):
        sel = select_signals(signals, min_pass=8,
                             hard_gates=HARD_SETS["FROZEN_SPORTS"],
                             ev_floor=floor, cfg=cfg)
        rows.append({"config": f"thr8__FROZEN_SPORTS__ev>={floor}",
                     "kind": "ev_floor", "min_pass": 8,
                     "hard_set": "FROZEN_SPORTS", "ev_floor": floor,
                     **config_metrics(sel, universe_n, cfg)})
    all_gates = sorted({k for s in signals for k in s["gates"]})
    for g in all_gates:
        hard = tuple(h for h in HARD_SETS["FROZEN_SPORTS"] if h != g)
        sel = select_signals(signals, min_pass=7, hard_gates=hard,
                             drop_gate=g, cfg=cfg)
        rows.append({"config": f"loo8of9__drop_{g.upper()}",
                     "kind": "leave_one_gate_out", "min_pass": 7,
                     "hard_set": "FROZEN_SPORTS", "ev_floor": 0.0,
                     "dropped_gate": g,
                     **config_metrics(sel, universe_n, cfg)})
    return rows


# --------------------------------------------------------------------------
# Outcome layer: resolutions + ESPN cross-check + counterfactual trades
# --------------------------------------------------------------------------
def load_resolutions(path: str | Path) -> dict[str, str]:
    """Exact-ticker finalized results: ticker -> 'yes'/'no'."""
    out: dict[str, str] = {}
    p = Path(path)
    if not p.exists():
        return out
    for line in p.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        if r.get("status") == "finalized" and r.get("result") in ("yes", "no"):
            out[r["ticker"]] = r["result"]
    return out


def load_espn_finals(path: str | Path) -> list[dict]:
    p = Path(path)
    if not p.exists():
        return []
    with p.open(newline="") as fh:
        return [dict(r) for r in csv.DictReader(fh)]


def outcome_pnl(*, price: float, contracts: float, won: bool,
                fee_rate: float = 0.07) -> dict:
    """Realized PnL if a YES position had been filled at ``price``."""
    contracts = float(contracts)
    gross = (1.0 - price) * contracts if won else -price * contracts
    fees = fee_estimate(price, contracts, fee_rate)
    return {"pnl_gross": round(gross, 2), "fees_est": round(fees, 2),
            "pnl_net": round(gross - fees, 2)}


def trade_counterfactual(conn: sqlite3.Connection, resolutions: dict[str, str],
                         finals: list[dict], fee_rate: float = 0.07) -> list[dict]:
    """The 10 DB trades against verified outcomes — two books kept apart.

    Booked book = trades already closed in DB (exits with realized PnL).
    Counterfactual book = what resting trades *would* have returned had
    they filled at the stored price. Fill status is unverified, so these
    rows are evidence about signal quality, never booked ROI.
    """
    conn.row_factory = sqlite3.Row
    # finals feed keyed by (date, away_team, home_team) from games table
    final_by_key = {}
    for f in finals:
        d = str(f.get("date", ""))[:10]
        final_by_key[(d, f.get("away_team"), f.get("home_team"))] = f
    rows = []
    for t in conn.execute("SELECT * FROM trades ORDER BY id"):
        t = dict(t)
        won = None
        source = None
        detail = ""
        if t["ticker"] in resolutions:
            won = resolutions[t["ticker"]] == "yes" if t["side"] == "yes" \
                else resolutions[t["ticker"]] == "no"
            source = "kalshi_demo_poll_resolution"
            detail = f"result={resolutions[t['ticker']]}"
        # ESPN cross-check / fallback through the games table. The finals
        # feed timestamps are UTC while games.date is the US local date,
        # so late-evening US games land on the next UTC date: try +/-1 day.
        g = conn.execute(
            "SELECT g.*, m.side_team AS market_side_team FROM games g "
            "JOIN markets m ON m.game_id=g.game_id "
            "WHERE m.ticker=? LIMIT 1", (t["ticker"],)).fetchone()
        espn_won = None
        if g is not None:
            f = None
            for delta in (0, -1, 1):
                key_date = _shift_date(g["date"], delta)
                f = final_by_key.get((key_date, g["away_team"], g["home_team"]))
                if f is not None:
                    break
            if f is not None:
                try:
                    hs, as_ = int(f["home_score"]), int(f["away_score"])
                except (TypeError, ValueError):
                    hs = as_ = None
                if hs is not None and hs != as_:
                    espn_won = _won_from_final(t, dict(g), f, hs > as_)
        if won is None and espn_won is not None:
            won, source = espn_won, "espn_finals_feed"
            detail = "via games-table team/date join"
        # Agreement is only meaningful when Kalshi is the outcome source;
        # an ESPN-only outcome trivially "agrees" with itself.
        agree = (won == espn_won) if (source == "kalshi_demo_poll_resolution"
                                      and espn_won is not None) else None
        cf = None
        if won is not None and t["status"] in ("resting", "open", "placed", "placed_local"):
            cf = outcome_pnl(price=float(t["price_usd"]),
                             contracts=float(t["contracts"]), won=won,
                             fee_rate=fee_rate)
        rows.append({
            "trade_id": t["id"], "ticker": t["ticker"], "side": t["side"],
            "contracts": t["contracts"], "price_usd": t["price_usd"],
            "units": t["units"], "status": t["status"],
            "booked_pnl_usd": t["pnl_usd"], "strategy_id": t["strategy_id"],
            "outcome_won": won, "outcome_source": source,
            "outcome_detail": detail, "espn_agrees_with_kalshi": agree,
            "counterfactual_if_filled": cf,
        })
    return rows


def _shift_date(iso_date: str, delta_days: int) -> str:
    if delta_days == 0:
        return str(iso_date)[:10]
    import datetime as _dt
    try:
        d = _dt.date.fromisoformat(str(iso_date)[:10])
    except ValueError:
        return str(iso_date)[:10]
    return (d + _dt.timedelta(days=delta_days)).isoformat()


def _won_from_final(trade: dict, game: dict, final: dict, home_won: bool) -> bool | None:
    """YES wins iff the market's side team won the final.

    ``markets.side_team`` stores the full team name, and the finals feed
    carries full names — match on names, never on ticker abbreviations
    (ESPN abbrevs like UTAH vs ticker UTA would silently miss). Returns
    None when the side team matches neither finalist (stays open).
    """
    side_team = game.get("market_side_team")
    if side_team == final.get("home_team"):
        side_is_home = True
    elif side_team == final.get("away_team"):
        side_is_home = False
    else:
        return None
    yes_won = home_won if side_is_home else not home_won
    return yes_won if trade["side"] == "yes" else not yes_won


def signal_outcomes(signals: list[dict], resolutions: dict[str, str],
                    cfg: Config) -> list[dict]:
    rows = []
    for s in signals:
        res = resolutions.get(s["ticker"])
        if res is None:
            continue
        won = (res == "yes") if s["side"] == "yes" else (res == "no")
        p = min(max(float(s["model_prob"]), EPS), 1 - EPS)
        pm = min(max(float(s["market_prob"] or p), EPS), 1 - EPS)
        y = 1.0 if won else 0.0
        rows.append({**s, "won": won,
                     "brier_model": (p - y) ** 2, "brier_market": (pm - y) ** 2,
                     "logloss_model": -(y * math.log(p) + (1 - y) * math.log(1 - p)),
                     "logloss_market": -(y * math.log(pm) + (1 - y) * math.log(1 - pm))})
    return rows


# --------------------------------------------------------------------------
# Time x price study
# --------------------------------------------------------------------------
TIME_BUCKETS = [(0, 60), (60, 300), (300, 900), (900, 3600),
                (3600, 21600), (21600, 86400), (86400, math.inf)]


def bucket_label(lo: float, hi: float) -> str:
    hi_s = "inf" if math.isinf(hi) else f"{hi:g}"
    return f"[{lo:g},{hi_s})"


def time_price_study(conn: sqlite3.Connection) -> dict:
    """Consecutive-tick |move| on yes_mid, init ticks excluded.

    A move is counted only when both endpoints have mid > 0 — the
    0.00 -> 0.995 series-initialization artifact (S25) is excluded from
    both numerator and denominator and reported as its own count.
    """
    conn.row_factory = sqlite3.Row
    per_bucket: dict[str, dict] = {bucket_label(lo, hi): {
        "bucket": bucket_label(lo, hi), "moves": 0, "jumps_ge_010": 0,
        "abs_move_sum": 0.0}
        for lo, hi in TIME_BUCKETS}
    init_excluded = 0
    total_moves = 0
    prev: dict[str, tuple[float, float]] = {}
    for r in conn.execute(
            "SELECT ticker, ts, seconds_to_close, yes_mid FROM price_ticks "
            "ORDER BY ticker, ts, id"):
        mid = r["yes_mid"]
        stc = r["seconds_to_close"]
        if mid is None or stc is None:
            continue
        tk = r["ticker"]
        if tk in prev:
            pmid, _ = prev[tk]
            if pmid <= 0 or mid <= 0:
                init_excluded += 1
            else:
                total_moves += 1
                mv = abs(mid - pmid)
                for lo, hi in TIME_BUCKETS:
                    if lo <= stc < hi:
                        b = per_bucket[bucket_label(lo, hi)]
                        b["moves"] += 1
                        b["abs_move_sum"] += mv
                        if mv >= 0.10 - 1e-9:  # float-edge epsilon (0.60-0.50 < 0.10 in binary; cf. S16)
                            b["jumps_ge_010"] += 1
                        break
        prev[tk] = (float(mid), float(stc))
    buckets = []
    for b in per_bucket.values():
        m = b["moves"]
        total_abs = b["abs_move_sum"]
        buckets.append({**b, "abs_move_sum": round(total_abs, 4),
                        "jump_rate": round(b["jumps_ge_010"] / m, 5) if m else None,
                        "mean_abs_move": round(total_abs / m, 5) if m else None})
    return {"total_moves_counted": total_moves,
            "init_ticks_excluded": init_excluded, "buckets": buckets}


def ws_time_price_study(conn: sqlite3.Connection, path: str | Path) -> dict:
    """EXPLORATORY ADDENDUM (post-freeze, not in the preregistered spec):
    same jump study on the 150k-row demo WebSocket tick file, with
    seconds_to_close derived as markets.close_time - tick_ts. The DB
    price_ticks table is dominated by >24h-to-close rows (section 5);
    the WS file covers live in-event trading, so near-close buckets
    actually populate. Init ticks (price <= 0 endpoints) excluded.
    """
    import datetime as _dt
    conn.row_factory = sqlite3.Row
    close_epoch: dict[str, float] = {}
    for r in conn.execute("SELECT ticker, close_time FROM markets"):
        try:
            dt = _dt.datetime.fromisoformat(str(r["close_time"]).replace("Z", "+00:00"))
        except ValueError:
            continue
        close_epoch[r["ticker"]] = dt.timestamp()
    per_ticker: dict[str, list[tuple[float, float]]] = defaultdict(list)
    p = Path(path)
    if p.exists():
        for line in p.read_text().splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
                price = float(r["price_usd"])
                ts = float(r["ts"])
            except (json.JSONDecodeError, KeyError, TypeError, ValueError):
                continue
            if r.get("ticker") in close_epoch:
                per_ticker[r["ticker"]].append((ts, price))
    per_bucket: dict[str, dict] = {bucket_label(lo, hi): {
        "bucket": bucket_label(lo, hi), "moves": 0, "jumps_ge_010": 0,
        "total_abs_move": 0.0} for lo, hi in TIME_BUCKETS}
    init_excluded = 0
    after_close = 0
    identical_excluded = 0
    total_moves = 0
    for tk, rows in per_ticker.items():
        rows.sort()
        ce = close_epoch[tk]
        for (t0, p0), (t1, p1) in zip(rows, rows[1:]):
            stc = ce - t1
            if stc < 0:
                after_close += 1
                continue
            if p0 <= 0 or p1 <= 0:
                init_excluded += 1
                continue
            if p1 == p0:
                # Same dedupe semantics as DB tick retention: repeated
                # identical snapshot prices are not price moves.
                identical_excluded += 1
                continue
            total_moves += 1
            mv = abs(p1 - p0)
            for lo, hi in TIME_BUCKETS:
                if lo <= stc < hi:
                    b = per_bucket[bucket_label(lo, hi)]
                    b["moves"] += 1
                    b["total_abs_move"] += mv
                    if mv >= 0.10 - 1e-9:  # float-edge epsilon (0.60-0.50 < 0.10 in binary; cf. S16)
                        b["jumps_ge_010"] += 1
                    break
    buckets = []
    for b in per_bucket.values():
        m = b["moves"]
        buckets.append({"bucket": b["bucket"], "moves": m,
                        "jumps_ge_010": b["jumps_ge_010"],
                        "jump_rate": round(b["jumps_ge_010"] / m, 5) if m else None,
                        "mean_abs_move": round(b["total_abs_move"] / m, 5) if m else None})
    return {"source_file": str(path), "tickers_with_close": len(per_ticker),
            "total_moves_counted": total_moves, "init_ticks_excluded": init_excluded,
            "identical_price_excluded": identical_excluded,
            "after_close_excluded": after_close, "buckets": buckets}


# --------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------
def verify_prereg(prereg: Path) -> str:
    sidecar = prereg.with_suffix(prereg.suffix + ".sha256")
    digest = hashlib.sha256(prereg.read_bytes()).hexdigest()
    if sidecar.exists():
        expected = sidecar.read_text().split()[0]
        if expected != digest:
            raise SystemExit(f"PREREG HASH MISMATCH: {prereg} expected {expected} got {digest}")
    return digest


def build_report(payload: dict, prereg_sha: str) -> str:
    sw = payload["sweep"]
    frozen = next(r for r in sw if r["config"] == "thr8__FROZEN_SPORTS")
    lines = [
        "# GATE-CONFIG SWEEP & SETTLEMENT AUDIT — session shf7b3867f",
        "",
        f"_Frozen spec sha256 `{prereg_sha}` (strategies_prereg/SWEEP-GATE-CONFIG__shf7b3867f_v1.json). "
        f"Universe: {payload['universe']['deduped_signals']} deduped signals "
        f"(from {payload['universe']['raw_signals']} stored, latest per strategy/game/ticker/side); "
        f"profiles: {payload['universe']['profiles']}. DB opened read-only._",
        "",
        "> **No configuration below is promoted.** Promotion requires ≥30 OOS settled "
        "trades under a new frozen preregistration (spec promotion_rule). EV-layer "
        "rankings rank *hypotheses*; only the outcome layer measures settlement. "
        "Resting-trade PnL is a counterfactual book (fills unverified, demo geo-block L18).",
        "",
        "## 1. Threshold × hard-gate sweep (identical stored signals)",
        "",
        "| Config | Selected | Sel.% | Mean EV $/ctr | 95% CI mean EV | Units | E[profit $] | E[ROI on stake] |",
        "|---|---:|---:|---:|---|---:|---:|---:|",
    ]
    for r in sw:
        if r["kind"] != "threshold_x_hardset":
            continue
        ci = r["bootstrap_ci_mean_ev"]
        ci_s = f"[{ci[0]}, {ci[1]}]" if ci else "—"
        roi = f"{r['expected_roi_on_stake']*100:.1f}%" if r["expected_roi_on_stake"] is not None else "—"
        lines.append(f"| {r['config']} | {r['n_selected']} | {r['selection_rate']*100:.1f} | "
                     f"{r['mean_ev']} | {ci_s} | {r['units_total']} | {r['expected_profit_usd']} | {roi} |")
    lines += ["", "## 2. EV floors at frozen 8/10 + FROZEN_SPORTS; leave-one-gate-out (≥7 of remaining 9)", "",
              "| Config | Selected | Mean EV | E[profit $] | E[ROI] |", "|---|---:|---:|---:|---:|"]
    for r in sw:
        if r["kind"] == "threshold_x_hardset" and r["config"] != "thr8__FROZEN_SPORTS":
            continue
        roi = f"{r['expected_roi_on_stake']*100:.1f}%" if r["expected_roi_on_stake"] is not None else "—"
        label = r["config"] + (" ← FROZEN BASELINE" if r["config"] == "thr8__FROZEN_SPORTS" else "")
        lines.append(f"| {label} | {r['n_selected']} | {r['mean_ev']} | {r['expected_profit_usd']} | {roi} |")
    ol = payload["outcome_layer"]
    lines += ["", "## 3. Outcome layer (Kalshi demo poll resolutions, exact ticker)", "",
              f"- Deduped signals with a finalized resolution: **{ol['resolved_signals']}** "
              f"of {payload['universe']['deduped_signals']} "
              f"(unresolved = future/stale slate, excluded honestly).",
              f"- Model Brier {ol['brier_model_mean']} vs market Brier {ol['brier_market_mean']}; "
              f"model log-loss {ol['logloss_model_mean']} vs market {ol['logloss_market_mean']} "
              f"(side = YES on stored ticker; market_prob as stored at signal time).",
              f"- Model direction won {ol['model_wins']}/{ol['resolved_signals']} resolved signals "
              f"(mean model_prob on resolved subset: {ol['mean_model_prob_resolved']}).",
              "", "Realized 1-unit PnL by threshold (resolved subset only, fees estimated):", "",
              "| Threshold (FROZEN_SPORTS) | Signals taken | W/L | Net PnL $ | ROI on cost % |",
              "|---|---:|---|---:|---:|"]
    for r in ol["realized_by_threshold"]:
        roi = f"{r['roi_on_cost_pct']:.1f}" if r["roi_on_cost_pct"] is not None else "—"
        lines.append(f"| >={r['min_pass']}/10 | {r['n']} | {r['wins']}/{r['losses']} | "
                     f"{r['pnl_net_usd']} | {roi} |")
    lines += ["", "## 4. The 10 DB trades — booked book vs counterfactual book", "",
              "Booked = realized exits already in DB. Counterfactual = resting trades "
              "settled *as if filled* at stored price (outcome: Kalshi resolution, "
              "else ESPN finals feed via games join; both checked when available).", "",
              "| Trade | Ticker | Status | Booked PnL $ | Outcome | Source | ESPN agrees | CF net $ (if filled) |",
              "|---:|---|---|---:|---|---|---|---:|"]
    for t in payload["trades"]:
        cf = t["counterfactual_if_filled"]
        lines.append(f"| {t['trade_id']} | {t['ticker']} | {t['status']} | "
                     f"{t['booked_pnl_usd'] if t['booked_pnl_usd'] is not None else '—'} | "
                     f"{t['outcome_won']} | {t['outcome_source'] or '—'} | "
                     f"{t['espn_agrees_with_kalshi']} | {cf['pnl_net'] if cf else '—'} |")
    cb = payload["counterfactual_book"]
    lines += ["", f"**Counterfactual book (resting trades with known outcome): "
              f"{cb['wins']}W/{cb['losses']}L, net {cb['pnl_net_usd']} $ on cost "
              f"{cb['cost_usd']} $ (ROI {cb['roi_on_cost_pct']}%), fees est. {cb['fees_est_usd']} $.** "
              f"Unresolved trades excluded: {cb['unresolved_trade_ids']}. "
              "This book is signal-quality evidence only until demo fill status is "
              "confirmed by read-only order sync in Actions (S23/A4).", ""]
    tp = payload["time_price"]
    lines += ["## 5. Time × price (DB price_ticks, init ticks excluded)", "",
              f"- Consecutive moves counted: {tp['total_moves_counted']}; "
              f"series-init moves excluded: {tp['init_ticks_excluded']}.", "",
              "| Seconds to close | Moves | Jumps ≥$0.10 | Jump rate | Mean |move| |",
              "|---|---:|---:|---:|---:|"]
    for b in tp["buckets"]:
        lines.append(f"| {b['bucket']} | {b['moves']} | {b['jumps_ge_010']} | "
                     f"{b['jump_rate']} | {b['mean_abs_move']} |")
    ws = payload.get("ws_time_price")
    if ws:
        lines += ["", "### 5b. Exploratory addendum — WebSocket tick file (post-freeze)", "",
                  f"Source `{ws['source_file']}` joined to markets.close_time; "
                  f"tickers matched: {ws['tickers_with_close']}; moves counted: "
                  f"{ws['total_moves_counted']}; init excluded: {ws['init_ticks_excluded']}; "
                  f"identical-price excluded: {ws.get('identical_price_excluded')}; "
                  f"after-close excluded: {ws['after_close_excluded']}.", "",
                  "| Seconds to close | Moves | Jumps ≥$0.10 | Jump rate | Mean |move| |",
                  "|---|---:|---:|---:|---:|"]
        for b in ws["buckets"]:
            lines.append(f"| {b['bucket']} | {b['moves']} | {b['jumps_ge_010']} | "
                         f"{b['jump_rate']} | {b['mean_abs_move']} |")
    lines += ["", "## 6. Findings & queued work", ""]
    for f in payload["findings"]:
        lines.append(f"- {f}")
    lines += ["", "_Generated by savehumanity/gate_sweep__shf7b3867f.py (read-only). "
              "Regenerate: python3 -m savehumanity.gate_sweep__shf7b3867f"]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--resolutions", default="data/sh8b3f2a9c_74c494d2_resolutions.jsonl")
    ap.add_argument("--finals", default="data/finals/official_finals_feed.csv")
    ap.add_argument("--ws-ticks", default="data/sh8b3f2a9c_8753329b_time_price.jsonl")
    ap.add_argument("--prereg", default="strategies_prereg/SWEEP-GATE-CONFIG__shf7b3867f_v1.json")
    ap.add_argument("--out-md", default="reports/GATE_SWEEP_AND_SETTLEMENT_AUDIT__shf7b3867f.md")
    ap.add_argument("--out-json", default="data/gate_sweep__shf7b3867f.json")
    args = ap.parse_args(argv)

    prereg_sha = verify_prereg(Path(args.prereg))
    cfg = Config()
    conn = _connect_ro(args.db)
    try:
        raw_n = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
        signals = load_deduped_signals(conn)
        sweep = run_sweeps(signals, cfg)
        resolutions = load_resolutions(args.resolutions)
        finals = load_espn_finals(args.finals)
        outcomes = signal_outcomes(signals, resolutions, cfg)
        trades = trade_counterfactual(conn, resolutions, finals, cfg.fee_rate)
        tp = time_price_study(conn)
        ws_tp = ws_time_price_study(conn, args.ws_ticks)
    finally:
        conn.close()

    # realized PnL by threshold on resolved subset (1-unit ladder, fees est.)
    realized = []
    for min_pass in (5, 6, 7, 8, 9, 10):
        sel = select_signals(outcomes, min_pass=min_pass,
                             hard_gates=HARD_SETS["FROZEN_SPORTS"], cfg=cfg)
        wins = sum(1 for s in sel if s["won"])
        pnl = 0.0
        cost = 0.0
        for s in sel:
            units = float(s["units_recomputed"])
            contracts = int(units * cfg.unit_usd / float(s["price_usd"])) if float(s["price_usd"]) > 0 else 0
            contracts = min(contracts, cfg.max_contracts_per_trade)
            if contracts <= 0:
                continue
            r = outcome_pnl(price=float(s["price_usd"]), contracts=contracts,
                            won=s["won"], fee_rate=cfg.fee_rate)
            pnl += r["pnl_net"]
            cost += contracts * float(s["price_usd"])
        realized.append({"min_pass": min_pass, "n": len(sel), "wins": wins,
                         "losses": len(sel) - wins, "pnl_net_usd": round(pnl, 2),
                         "cost_usd": round(cost, 2),
                         "roi_on_cost_pct": round(100 * pnl / cost, 1) if cost > 0 else None})

    cf_rows = [t for t in trades if t["counterfactual_if_filled"]]
    cf_cost = sum(float(t["contracts"]) * float(t["price_usd"]) for t in cf_rows)
    cf_net = sum(t["counterfactual_if_filled"]["pnl_net"] for t in cf_rows)
    payload = {
        "session": "arena/f7b3867f-savehumanity",
        "prereg_sha256": prereg_sha,
        "universe": {
            "raw_signals": raw_n, "deduped_signals": len(signals),
            "profiles": {p: sum(1 for s in signals if s["profile"] == p)
                         for p in sorted({str(s["profile"]) for s in signals})},
        },
        "sweep": sweep,
        "outcome_layer": {
            "resolved_signals": len(outcomes),
            "model_wins": sum(1 for s in outcomes if s["won"]),
            "mean_model_prob_resolved": round(statistics.fmean(float(s["model_prob"]) for s in outcomes), 4) if outcomes else None,
            "brier_model_mean": round(statistics.fmean(s["brier_model"] for s in outcomes), 4) if outcomes else None,
            "brier_market_mean": round(statistics.fmean(s["brier_market"] for s in outcomes), 4) if outcomes else None,
            "logloss_model_mean": round(statistics.fmean(s["logloss_model"] for s in outcomes), 4) if outcomes else None,
            "logloss_market_mean": round(statistics.fmean(s["logloss_market"] for s in outcomes), 4) if outcomes else None,
            "realized_by_threshold": realized,
        },
        "trades": trades,
        "counterfactual_book": {
            "wins": sum(1 for t in cf_rows if t["outcome_won"]),
            "losses": sum(1 for t in cf_rows if not t["outcome_won"]),
            "pnl_net_usd": round(cf_net, 2), "cost_usd": round(cf_cost, 2),
            "fees_est_usd": round(sum(t["counterfactual_if_filled"]["fees_est"] for t in cf_rows), 2),
            "roi_on_cost_pct": round(100 * cf_net / cf_cost, 1) if cf_cost > 0 else None,
            "unresolved_trade_ids": [t["trade_id"] for t in trades
                                     if t["outcome_won"] is None],
        },
        "espn_finals_parsed": len(finals),
        "time_price": tp,
        "ws_time_price": ws_tp,
        "findings": [],
    }
    # findings derived from computed payload (kept in code, not hand-written)
    frozen = next(r for r in sweep if r["config"] == "thr8__FROZEN_SPORTS")
    early_exit_winners = [t for t in trades if t["status"] == "closed"
                          and t["outcome_won"] is True]
    exit_line = (
        f"{len(early_exit_winners)} closed trade(s) were exited early and their "
        f"tickers later resolved YES for the held side (trade_ids "
        f"{[t['trade_id'] for t in early_exit_winners]}): booked exit PnL stands, "
        "and the forfeited hold-to-settlement value is shown only as a "
        "counterfactual — evidence for the queued exit-rule review (S26), not a "
        "retroactive rewrite."
        if early_exit_winners else
        "No closed trade's ticker resolved for the held side after its exit.")
    def _gp(s: dict, gname: str) -> bool:
        r = s["gates"].get(gname)
        return bool(r and r["passed"])
    funnel = {
        "deduped": len(signals),
        "pass_ge_8": sum(1 for s in signals
                         if sum(1 for v in s["gates"].values() if v["passed"]) >= 8),
        "provenance_pass": sum(1 for s in signals if _gp(s, "provenance")),
        "risk_limits_pass": sum(1 for s in signals if _gp(s, "risk_limits")),
        "both_hard_pass": sum(1 for s in signals
                              if _gp(s, "provenance") and _gp(s, "risk_limits")),
        "selected_lt_10c": [s["ticker"] for s in select_signals(
            signals, min_pass=8, cfg=cfg) if float(s["price_usd"]) < 0.10],
    }
    payload["funnel"] = funnel
    payload["findings"] = [
        f"Frozen baseline (8/10 + PROVENANCE/RISK_LIMITS) selects {frozen['n_selected']} of "
        f"{len(signals)} deduped signals; mean EV ${frozen['mean_ev']}/contract "
        f"(bootstrap CI {frozen['bootstrap_ci_mean_ev']}).",
        f"Gate funnel on the deduped universe: >=8/10 pass = {funnel['pass_ge_8']}, "
        f"PROVENANCE pass = {funnel['provenance_pass']}, RISK_LIMITS pass = "
        f"{funnel['risk_limits_pass']}, both hard = {funnel['both_hard_pass']}. "
        "RISK_LIMITS is the binding constraint on latest-per-key rows (stored "
        "detail includes dup/used_today/execution_ready evaluated at each "
        "cycle), so thresholds 5-8 select identically — the fraction is not "
        "what binds; the hard gates are. A first-signal-per-key universe is "
        "queued as sweep v2 (S27).",
        (f"Sub-$0.10 entries among frozen-selected signals: "
         f"{funnel['selected_lt_10c'] or 'none'}. Stored gate evaluations "
         "predate the $0.10 entry floor / $0.20 gap cap (a0e84508), so EV-layer "
         "ROI on those rows is penny-price inflation, not a tradable edge; "
         "the floor itself is queued for sweep v2 (S27)."),
        exit_line,
        "Resting trades past their game date with known outcomes are stale-risk "
        "flags until read-only demo order-status sync confirms fills (Actions; "
        "this sandbox has no Kalshi egress or credentials).",
        "No sweep configuration is promoted: outcome-layer n is small and the "
        "promotion rule requires ≥30 OOS settled trades under a new preregistration.",
    ]
    Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_json).write_text(json.dumps(payload, indent=1, default=str))
    Path(args.out_md).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_md).write_text(build_report(payload, prereg_sha))
    print(f"wrote {args.out_md} and {args.out_json} "
          f"(deduped={len(signals)} resolved={len(outcomes)} cf_book={payload['counterfactual_book']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

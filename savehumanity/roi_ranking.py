"""ROI ranking — one simple, reproducible answer to "which signals make money?"

Kalshi GitHub 4.0 deliverable. The ROI machinery already existed in five
places with slightly different definitions (``analysis.trade_pnl``,
``leaderboard`` over the demo book, ``gate_tournament`` counterfactual
replay, ``kalshi4_726d6842.summarise_pnl``, ``research_cycle__sh292edc48``).
This module consolidates the *reporting* layer into a single plain-language
ranking built only from data already stored in the canonical DB
(``data/savehumanity.db``) plus the committed gate-tournament snapshot. It
invents nothing: every number below can be recomputed from the stored rows,
and the trade-set SHA-256 in the output lets anyone verify they used the
same inputs.

Four things are ranked, and they must never be confused:

1. **REALIZED ROI** — actual money won/lost on FINISHED demo trades
   (``closed``/``settled`` rows with a stored ``pnl_usd``). This is the
   only ground truth. A strategy needs >= ``MIN_RANKED_N`` (30) finished
   trades to be RANKED; below that it is PROVISIONAL and sorts last,
   however good its ROI looks (same rule as ``leaderboard.py``).
2. **MEASURED ROI** — the frozen settlement replay
   (``settlement_replay__sh5b82e809``, spec hashed before any outcome join)
   joins stored signals to verified Kalshi resolutions and replays the real
   1-unit staking ladder on them: real outcomes, simulated stakes, fills
   unverified. This is the bridge between forecast and banked money.
3. **EXPECTED ROI** — what the model *expects* per BET signal, from the
   stored model probability: ``expected_roi = ev_per_contract / price``.
   This is a forecast, not a result. Reported with a bootstrap 95% CI on
   mean EV and a t-statistic so a lucky penny-price signal cannot hide.
4. **Gate-configuration ROI** — read from the committed
   ``gate_tournament`` snapshot (model-implied and mark-to-market ROI per
   gate config). That snapshot's ``settled_trades`` is 0, so these numbers
   are model-implied expectations, never realized profit.

Definitions (plain language; also printed in the report):
* **ROI** = profit / money risked. Risk $2.50, lose $1.25 -> -50%.
* **EV per contract** = expected profit on one contract if the model's
  probability is right, after the estimated Kalshi fee
  (``staking.ev_per_contract``: p - price - 0.07*price*(1-price)).
* **Expected ROI** = EV per contract / price — the return the model
  expects per $1 staked.
* **Win rate** = finished trades with pnl > 0 / finished trades.
* **Gates** = the 10 validation checks each signal must pass before a bet.

Synthetic/seed fixture records are excluded from every aggregate (rule
#108; ``analysis.is_synthetic_record`` plus SEED tokens in DB
ticker/game_id, which the evaluations-file helper does not see).

Reproduce:
    python -m savehumanity.settlement_replay__sh5b82e809 \
        --spec strategies_prereg/SH-5B82E809-SETTLEMENT-REPLAY-v2.json \
        --allow-different-db
    python -m savehumanity.roi_ranking --db data/savehumanity.db \
        --out-md reports/ROI_RANKINGS.md --out-json data/roi_rankings.json

Outputs: ``reports/ROI_RANKINGS.md`` (human) and ``data/roi_rankings.json``
(machine). Read-only DB access; demo book only; no orders are placed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import sqlite3
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

from .analysis import is_synthetic_record

MIN_RANKED_N = 30           # same threshold as leaderboard.py
FINISHED_STATUSES = ("closed", "settled")
PENNY_PRICE = 0.10          # below this, % ROI explodes on tiny stakes
BOOTSTRAP_SEED = 42
BOOTSTRAP_N = 2000
DEFAULT_TOURNAMENT_JSON = "data/strategy_leaderboard__sh4b843912.json"
DEFAULT_REPLAY_JSON = "data/settlement_replay__sh5b82e809.json"
EMITTING_FALLBACK_DESC = ("k>=8/10 hard[provenance+risk_limits] EV>=0.03 "
                          "dis<=0.15 px>=0.1")

DEFINITIONS = [
    ("ROI", "profit / money risked. Risk $2.50 and lose $1.25 -> -50%."),
    ("EV per contract",
     "expected profit on ONE contract if the model's probability is right, "
     "after the estimated Kalshi fee (p - price - 0.07*price*(1-price))."),
    ("Expected ROI",
     "EV per contract / price — the return the model EXPECTS per $1 staked. "
     "A forecast, not a result."),
    ("REALIZED ROI",
     "actual profit / actual stake on trades that have FINISHED "
     "(closed/settled with recorded PnL). The only ground truth."),
    ("Win rate", "finished trades with profit > $0, divided by finished trades."),
    ("PROVISIONAL",
     "fewer than 30 finished trades — too few to trust the ranking, "
     "however good the ROI looks. RANKED means >= 30 finished trades."),
    ("MEASURED (counterfactual)",
     "real Kalshi outcomes × ladder-simulated stakes from the frozen "
     "settlement replay — outcomes are facts, stakes are a faithful replay, "
     "fills unverified, fee ASSUMED."),
    ("Gates", "the 10 validation checks a signal must pass before it can be bet on."),
]


# --------------------------------------------------------------------------
# small statistics helpers (stdlib only, deterministic)
# --------------------------------------------------------------------------

def wilson_ci(wins: int, n: int, z: float = 1.96) -> tuple[float | None, float | None]:
    """95% Wilson score interval for a binomial proportion."""
    if n <= 0:
        return None, None
    p = wins / n
    den = 1.0 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def bootstrap_mean_ci(values: list[float], seed: int = BOOTSTRAP_SEED,
                      n_boot: int = BOOTSTRAP_N) -> tuple[float | None, float | None]:
    """Deterministic bootstrap 95% CI for the mean (fixed seed)."""
    if not values:
        return None, None
    if len(values) == 1:
        return values[0], values[0]
    rng = random.Random(seed)
    n = len(values)
    means = sorted(sum(values[rng.randrange(n)] for _ in range(n)) / n
                   for _ in range(n_boot))
    return means[int(0.025 * n_boot)], means[min(n_boot - 1, int(0.975 * n_boot))]


def t_stat(values: list[float]) -> float | None:
    """One-sample t-statistic of mean != 0 (None if undefined)."""
    n = len(values)
    if n < 2:
        return None
    sd = statistics.stdev(values)
    if sd == 0:
        return None
    return round(statistics.mean(values) / (sd / math.sqrt(n)), 3)


def expected_roi_pct(ev_per_contract: float | None, price: float | None) -> float | None:
    """Expected return per $1 staked, in percent: EV / price * 100."""
    if ev_per_contract is None or price is None or price <= 0:
        return None
    return round(100.0 * ev_per_contract / price, 2)


def max_drawdown_usd(pnls_in_order: list[float]) -> float:
    """Largest peak-to-trough fall of cumulative PnL ($)."""
    cum = peak = max_dd = 0.0
    for x in pnls_in_order:
        cum += x
        peak = max(peak, cum)
        max_dd = max(max_dd, peak - cum)
    return round(max_dd, 2)


# --------------------------------------------------------------------------
# data loading (read-only; tolerant of missing tables)
# --------------------------------------------------------------------------

def _is_fixture(row: dict) -> bool:
    """#108 exclusion, extended to DB SEED fixtures (ticker/game_id tokens
    are not visible to the evaluations-file helper in analysis.py)."""
    if is_synthetic_record(row):
        return True
    blob = f"{row.get('ticker') or ''} {row.get('game_id') or ''}".upper()
    return "SEED" in blob


def load_rows(db_path: str) -> dict:
    """Load signals (+gate tallies) and trades from the canonical DB."""
    if not Path(db_path).exists():
        raise FileNotFoundError(f"DB not found: {db_path}")
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    out: dict = {"signals": [], "trades": [], "missing_tables": []}
    try:
        tables = {r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'")}
        if "signals" in tables:
            gate_sql = """
                SELECT s.*, COALESCE(g.n_gates,0) AS gates_total,
                       COALESCE(g.n_passed,0) AS gates_passed
                FROM signals s
                LEFT JOIN (SELECT signal_id, COUNT(*) n_gates,
                                  SUM(passed) n_passed
                           FROM validation_gates GROUP BY signal_id) g
                  ON g.signal_id = s.id
            """
            out["signals"] = [dict(r) for r in conn.execute(gate_sql)]
        else:
            out["missing_tables"].append("signals")
        if "trades" in tables:
            out["trades"] = [dict(r) for r in conn.execute("SELECT * FROM trades")]
        else:
            out["missing_tables"].append("trades")
    finally:
        conn.close()
    return out


def trade_set_hash(trades: list[dict]) -> str:
    """SHA-256 over the fields that determine realized ROI (audit anchor)."""
    h = hashlib.sha256()
    for t in sorted(trades, key=lambda r: r.get("id") or 0):
        h.update(f"{t.get('id')}|{t.get('status')}|{t.get('pnl_usd')}|"
                 f"{t.get('contracts')}|{t.get('price_usd')}|"
                 f"{t.get('strategy_id')}\n".encode())
    return h.hexdigest()


# --------------------------------------------------------------------------
# ranking computations (pure functions over loaded rows)
# --------------------------------------------------------------------------

def realized_ranking(trades: list[dict], min_n: int = MIN_RANKED_N) -> list[dict]:
    """Per-strategy REALIZED ROI from finished trades (stored pnl_usd)."""
    by_strat: dict[str, list[dict]] = {}
    for t in trades:
        by_strat.setdefault(t.get("strategy_id") or "(unknown)", []).append(t)
    rows = []
    for strat, ts in by_strat.items():
        finished = [t for t in ts
                    if t.get("status") in FINISHED_STATUSES
                    and t.get("pnl_usd") is not None]
        finished.sort(key=lambda t: (t.get("settled_at") or "", t.get("id") or 0))
        stake = sum((t.get("contracts") or 0) * (t.get("price_usd") or 0.0)
                    for t in finished)
        pnl = sum(t.get("pnl_usd") or 0.0 for t in finished)
        wins = sum(1 for t in finished if (t.get("pnl_usd") or 0) > 0)
        n = len(finished)
        lo, hi = wilson_ci(wins, n)
        rows.append({
            "strategy_id": strat,
            "status": "RANKED" if n >= min_n else "PROVISIONAL",
            "n_finished": n,
            "n_open": len(ts) - n,
            "wins": wins,
            "win_rate_pct": round(100 * wins / n, 1) if n else None,
            "win_rate_ci95_pct": [round(100 * lo, 1), round(100 * hi, 1)]
                                 if lo is not None else None,
            "stake_usd": round(stake, 2),
            "pnl_usd": round(pnl, 2),
            "roi_pct": round(100 * pnl / stake, 2) if stake > 0 else None,
            "max_drawdown_usd": max_drawdown_usd(
                [t.get("pnl_usd") or 0.0 for t in finished]),
        })

    def sort_key(r: dict):
        ranked = 0 if (r["status"] == "RANKED" and r["n_finished"] > 0) else 1
        roi = r["roi_pct"] if r["roi_pct"] is not None else -math.inf
        return (ranked, -roi, -r["n_finished"])

    rows.sort(key=sort_key)
    return rows


def expected_ranking(signals: list[dict]) -> list[dict]:
    """Per-strategy EXPECTED ROI over non-fixture BET signals."""
    by_strat: dict[str, list[dict]] = {}
    for s in signals:
        if _is_fixture(s) or s.get("decision") != "BET":
            continue
        by_strat.setdefault(s.get("strategy_id") or "(unknown)", []).append(s)
    rows = []
    for strat, ss in by_strat.items():
        evs = [s["ev_per_contract"] for s in ss
               if s.get("ev_per_contract") is not None]
        exp_rois = [expected_roi_pct(s.get("ev_per_contract"), s.get("price_usd"))
                    for s in ss]
        exp_rois = [x for x in exp_rois if x is not None]
        lo, hi = bootstrap_mean_ci(evs) if evs else (None, None)
        rows.append({
            "strategy_id": strat,
            "n_bet_signals": len(ss),
            "mean_ev_per_contract": round(statistics.mean(evs), 4) if evs else None,
            "median_ev_per_contract":
                round(statistics.median(evs), 4) if evs else None,
            "mean_ev_ci95": [round(lo, 4), round(hi, 4)] if lo is not None else None,
            "t_stat_mean_ev": t_stat(evs),
            "mean_expected_roi_pct":
                round(statistics.mean(exp_rois), 1) if exp_rois else None,
            "median_expected_roi_pct":
                round(statistics.median(exp_rois), 1) if exp_rois else None,
            "avg_price_usd": round(statistics.mean(
                [s["price_usd"] for s in ss if s.get("price_usd") is not None]), 3)
                if any(s.get("price_usd") is not None for s in ss) else None,
            "avg_gates_passed": round(statistics.mean(
                [s.get("gates_passed") or 0 for s in ss]), 1),
            "n_penny_price": sum(1 for s in ss
                                 if (s.get("price_usd") or 1) < PENNY_PRICE),
        })
    rows.sort(key=lambda r: (r["mean_expected_roi_pct"] is None,
                             -(r["mean_expected_roi_pct"] or -math.inf)))
    return rows


def best_signals(signals: list[dict], trades: list[dict],
                 limit: int = 25) -> list[dict]:
    """Individual BET signals ranked by expected ROI, with realized outcome
    attached when the linked trade has finished."""
    finished_by_signal = {}
    for t in trades:
        if (t.get("status") in FINISHED_STATUSES
                and t.get("pnl_usd") is not None
                and t.get("signal_id") is not None):
            finished_by_signal[t["signal_id"]] = t
    rows = []
    for s in signals:
        if _is_fixture(s) or s.get("decision") != "BET":
            continue
        exp = expected_roi_pct(s.get("ev_per_contract"), s.get("price_usd"))
        t = finished_by_signal.get(s.get("id"))
        realized = None
        if t is not None:
            stake = (t.get("contracts") or 0) * (t.get("price_usd") or 0.0)
            realized = {
                "status": t.get("status"),
                "pnl_usd": t.get("pnl_usd"),
                "roi_pct": round(100 * (t.get("pnl_usd") or 0) / stake, 1)
                           if stake > 0 else None,
            }
        rows.append({
            "signal_id": s.get("id"),
            "ticker": s.get("ticker"),
            "strategy_id": s.get("strategy_id"),
            "side": s.get("side"),
            "price_usd": s.get("price_usd"),
            "model_prob": (round(s["model_prob"], 4)
                           if s.get("model_prob") is not None else None),
            "ev_per_contract": (round(s["ev_per_contract"], 4)
                                if s.get("ev_per_contract") is not None else None),
            "expected_roi_pct": exp,
            "penny_price": (s.get("price_usd") or 1) < PENNY_PRICE,
            "gates": f"{s.get('gates_passed') or 0}/{s.get('gates_total') or 0}",
            "realized": realized,
        })
    rows.sort(key=lambda r: (r["expected_roi_pct"] is None,
                             -(r["expected_roi_pct"] or -math.inf)))
    return rows[:limit]


def gate_configs_from_snapshot(path: str, top_n: int = 8) -> dict:
    """Top gate configurations from the committed gate_tournament snapshot.
    Model-implied/MTM ROI only — that snapshot has settled_trades=0."""
    result: dict = {"available": False, "top": [], "emitting": None,
                    "settled_trades": None, "snapshot_generated_at": None}
    p = Path(path)
    if not p.exists():
        return result
    try:
        snap = json.loads(p.read_text())
    except (json.JSONDecodeError, OSError):
        return result
    result["available"] = True
    result["settled_trades"] = snap.get("settled_trades")
    result["snapshot_generated_at"] = snap.get("generated_at")
    lb = snap.get("leaderboard") or []
    eligible = [r for r in lb if r.get("stable") and r.get("n_bets", 0) > 0]
    eligible.sort(key=lambda r: -(r.get("model_implied_roi_pct") or -math.inf))

    def slim(r: dict) -> dict:
        return {"description": r.get("description"),
                "n_bets": r.get("n_bets"),
                "stake_usd": r.get("total_stake_usd"),
                "model_implied_roi_pct": r.get("model_implied_roi_pct"),
                "mtm_roi_pct": r.get("mtm_roi_pct"),
                "stable": bool(r.get("stable"))}

    result["top"] = [slim(r) for r in eligible[:top_n]]
    if snap.get("emitting"):
        result["emitting"] = slim(snap["emitting"])
    return result


def _slim_bet(r: dict) -> dict:
    return {
        "n_bets": r.get("n_bets"), "win_rate": r.get("win_rate"),
        "cost_usd": r.get("total_cost_usd"), "net_usd": r.get("total_net_pnl_usd"),
        "roi_pct": r.get("roi_on_cost_net_pct"), "t_stat": r.get("t_stat"),
        "p_value": r.get("p_value"), "max_drawdown_usd": r.get("max_drawdown_usd"),
        "stable": bool(r.get("stable")),
        "halves": [{"half": h.get("half"), "n": h.get("n"),
                    "roi_pct": h.get("roi_pct")}
                   for h in (r.get("halves") or [])],
    }


def _slim_config(r: dict) -> dict:
    return {"description": r.get("description"), "n_bets": r.get("n_bets"),
            "win_rate": r.get("win_rate"), "net_usd": r.get("total_net_pnl_usd"),
            "roi_pct": r.get("roi_on_cost_net_pct"), "p_value": r.get("p_value"),
            "stable": bool(r.get("stable"))}


def measured_from_replay(path: str, current_signals_total: int,
                         emitting_description: str | None = None) -> dict:
    """MEASURED tier from the frozen settlement-replay snapshot (read-only).

    Real Kalshi outcomes x real 1-unit ladder stakes, fills unverified.
    Tolerant: missing/corrupt snapshot -> available=False. Staleness is
    judged by signal count vs the live DB (the replay freezes its join
    rules, not the data)."""
    out: dict = {"available": False, "path": path, "spec_id": None,
                 "counts": {}, "distinct_games": None, "distinct_tickers": None,
                 "stored_bet": None, "per_contract": None, "calibration": None,
                 "configs": None, "stale_vs_db": False}
    p = Path(path)
    if not p.exists():
        return out
    try:
        snap = json.loads(p.read_text())
    except (json.JSONDecodeError, OSError):
        return out
    out["available"] = True
    out["spec_id"] = snap.get("spec_id")
    out["counts"] = snap.get("counts") or {}
    out["distinct_games"] = snap.get("distinct_settled_games")
    out["distinct_tickers"] = snap.get("distinct_settled_tickers")
    snap_total = out["counts"].get("signals_total")
    out["stale_vs_db"] = (snap_total is not None
                          and snap_total != current_signals_total)
    if snap.get("stored_bet"):
        out["stored_bet"] = _slim_bet(snap["stored_bet"])
    pc = snap.get("per_contract_all_settled") or {}
    if pc:
        out["per_contract"] = {"n": pc.get("n"), "win_rate": pc.get("win_rate"),
                               "net_pnl_per_contract":
                                   pc.get("net_pnl_per_contract")}
    cal = snap.get("calibration") or {}
    if cal:
        out["calibration"] = {"brier_model": cal.get("brier_model"),
                              "brier_market": cal.get("brier_market"),
                              "n": cal.get("brier_model_n")}
    all_rows = snap.get("configs_ranked") or []
    rows = [r for r in all_rows if r.get("n_bets")]
    alpha = snap.get("bonferroni_alpha")
    emitting = None
    if emitting_description:
        for r in rows:
            if r.get("description") == emitting_description:
                emitting = _slim_config(r)
                break
    best = (max(rows, key=lambda r: r.get("total_net_pnl_usd") or -math.inf)
            if rows else None)
    out["configs"] = {
        "n_total": len(all_rows),
        "n_stable": sum(1 for r in rows if r.get("stable")),
        "n_significant": sum(
            1 for r in rows
            if alpha is not None and (r.get("p_value") or 1.0) < alpha),
        "bonferroni_alpha": alpha,
        "emitting": emitting,
        "best_by_net": _slim_config(best) if best else None,
    }
    return out


def build_rankings(db_path: str, tournament_json: str = DEFAULT_TOURNAMENT_JSON,
                   min_n: int = MIN_RANKED_N,
                   replay_json: str = DEFAULT_REPLAY_JSON) -> dict:
    """Assemble the full ROI-ranking payload from stored data only."""
    data = load_rows(db_path)
    signals, trades = data["signals"], data["trades"]
    fixture_signals = [s for s in signals if _is_fixture(s)]
    finished = [t for t in trades if t.get("status") in FINISHED_STATUSES
                and t.get("pnl_usd") is not None]
    caveats: list[str] = []
    if data["missing_tables"]:
        caveats.append(f"Tables missing from DB (treated as empty): "
                       f"{', '.join(data['missing_tables'])}.")
    if len(finished) < min_n:
        caveats.append(f"Only {len(finished)} finished trades in total — no "
                       f"strategy can be RANKED yet (needs >= {min_n}). "
                       f"All realized ROIs below are PROVISIONAL.")
    closed_no_outcome = [t for t in finished if not t.get("outcome")]
    if closed_no_outcome:
        caveats.append(f"{len(closed_no_outcome)} finished trade(s) have no "
                       f"recorded win/loss outcome; wins are inferred from "
                       f"the sign of stored pnl_usd.")
    penny_bets = [s for s in signals if not _is_fixture(s)
                  and s.get("decision") == "BET"
                  and (s.get("price_usd") or 1) < PENNY_PRICE]
    if penny_bets:
        caveats.append(f"{len(penny_bets)} BET signal(s) priced under "
                       f"${PENNY_PRICE:.2f}: their expected-ROI % is inflated "
                       f"by the tiny stake (flagged 'penny' in the signal list).")
    open_trades = [t for t in trades if t.get("status") not in FINISHED_STATUSES]
    if open_trades:
        caveats.append(f"{len(open_trades)} trade(s) not finished yet "
                       f"(executed/resting) — excluded from realized ROI.")
    if fixture_signals:
        caveats.append(f"{len(fixture_signals)} seed/fixture signal(s) "
                       f"excluded from every aggregate (rule #108).")
    gate_configs = gate_configs_from_snapshot(tournament_json)
    emitting_desc = ((gate_configs.get("emitting") or {}).get("description")
                     or EMITTING_FALLBACK_DESC)
    measured = measured_from_replay(replay_json, len(signals), emitting_desc)
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "db_path": db_path,
        "trade_set_sha256": trade_set_hash(trades),
        "min_ranked_n": min_n,
        "definitions": [{"term": k, "meaning": v} for k, v in DEFINITIONS],
        "counts": {
            "signals_total": len(signals),
            "signals_fixture_excluded": len(fixture_signals),
            "trades_total": len(trades),
            "trades_finished": len(finished),
            "trades_open": len(open_trades),
        },
        "realized_by_strategy": realized_ranking(trades, min_n),
        "expected_by_strategy": expected_ranking(signals),
        "best_signals": best_signals(signals, trades),
        "gate_configs": gate_configs,
        "measured_replay": measured,
        "caveats": caveats,
    }
    if not payload["gate_configs"]["available"]:
        payload["caveats"].append(
            f"Gate-tournament snapshot not found at {tournament_json}; "
            f"regenerate with: python -m savehumanity.gate_tournament")
    mr = payload["measured_replay"]
    if not mr["available"]:
        payload["caveats"].append(
            f"Settlement-replay snapshot not found at {replay_json}; the "
            f"MEASURED tier is empty. Regenerate with: python -m "
            f"savehumanity.settlement_replay__sh5b82e809 --spec "
            f"strategies_prereg/SH-5B82E809-SETTLEMENT-REPLAY-v2.json "
            f"--allow-different-db")
    else:
        if mr["stale_vs_db"]:
            payload["caveats"].append(
                f"Settlement replay predates the current DB (signals "
                f"{mr['counts'].get('signals_total')} at replay vs "
                f"{len(signals)} now) — regenerate it before trusting the "
                f"MEASURED tier.")
        payload["caveats"].append(
            f"MEASURED tier is counterfactual (real outcomes x ladder-stake "
            f"replay; demo fills unverified; fee ASSUMED 0.07 in the frozen "
            f"replay spec) and covers only resolved tickers "
            f"({mr.get('distinct_tickers')} tickers / "
            f"{mr.get('distinct_games')} games).")
    return payload


# --------------------------------------------------------------------------
# rendering
# --------------------------------------------------------------------------

def _pct(x, ndigits: int = 1) -> str:
    return "—" if x is None else f"{x:+.{ndigits}f}%"


def _num(x, ndigits: int = 2) -> str:
    return "—" if x is None else f"{x:.{ndigits}f}"


def render_markdown(p: dict) -> str:
    """Plain-language markdown report (the deliverable a human reads)."""
    ranked = [r for r in p["realized_by_strategy"] if r["status"] == "RANKED"]
    best_real = next((r for r in p["realized_by_strategy"]
                      if r["roi_pct"] is not None), None)
    lines: list[str] = []
    lines.append("# ROI Rankings — which signals actually make money?")
    lines.append("")
    lines.append(f"_Generated {p['generated_at']} from `{p['db_path']}` "
                 f"(read-only) · trade-set SHA-256 `{p['trade_set_sha256'][:16]}…` · "
                 f"generator: `savehumanity/roi_ranking.py`._")
    lines.append("")
    lines.append("## The 30-second answer")
    lines.append("")
    if ranked:
        top = ranked[0]
        lines.append(f"**Best RANKED strategy: `{top['strategy_id']}` — "
                     f"REALIZED ROI {_pct(top['roi_pct'])} "
                     f"({top['n_finished']} finished trades, "
                     f"PnL ${top['pnl_usd']:+.2f}).**")
    elif best_real is not None:
        lines.append(f"**No strategy is RANKED yet** — only "
                     f"{p['counts']['trades_finished']} finished trade(s) exist "
                     f"in total (ranking needs ≥{p['min_ranked_n']} per strategy). "
                     f"Best so far (PROVISIONAL): `{best_real['strategy_id']}` at "
                     f"REALIZED ROI {_pct(best_real['roi_pct'])} on "
                     f"${best_real['stake_usd']:.2f} risked.")
    else:
        lines.append("**No finished trades yet** — there is no realized ROI "
                     "to rank. EXPECTED ROI below is the model's forecast only.")
    mr = p.get("measured_replay") or {}
    sb0 = mr.get("stored_bet") if mr.get("available") else None
    if sb0:
        p_txt = "—" if sb0.get("p_value") is None else f"{sb0['p_value']:.3f}"
        sig_word = ("a statistically significant edge"
                    if (sb0.get("p_value") or 1.0) < 0.05
                    else "no statistically significant edge yet")
        lines.append(f"MEASURED on resolved signals (real outcomes, simulated "
                     f"stakes): emitted BETs {_pct(sb0.get('roi_pct'))} counterfactual "
                     f"ROI (n={sb0.get('n_bets')}, p={p_txt}) — {sig_word}.")
    if p["expected_by_strategy"]:
        e = p["expected_by_strategy"][0]
        lines.append(f"Highest EXPECTED ROI (model forecast, not profit): "
                     f"`{e['strategy_id']}` at {_pct(e['mean_expected_roi_pct'])} "
                     f"mean (median {_pct(e['median_expected_roi_pct'])}) "
                     f"over {e['n_bet_signals']} BET signals.")
    lines.append("")
    lines.append("## Words used below")
    lines.append("")
    lines.append("| Term | Meaning |")
    lines.append("|---|---|")
    for d in p["definitions"]:
        lines.append(f"| **{d['term']}** | {d['meaning']} |")
    lines.append("")
    lines.append("## 1. REALIZED ROI — actual money won/lost (ground truth)")
    lines.append("")
    lines.append("Finished trades only (`closed`/`settled` with recorded PnL). "
                 "Sorted: RANKED first, then PROVISIONAL by ROI.")
    lines.append("")
    lines.append("| # | Strategy | Status | Finished | Wins | Win rate | Stake | PnL | **ROI** | Max DD |")
    lines.append("|---:|---|---|---:|---:|---:|---:|---:|---:|---:|")
    n_rank = 0
    for r in p["realized_by_strategy"]:
        if r["status"] == "RANKED":
            n_rank += 1
            num = str(n_rank)
        else:
            num = "prov."
        wr = "—" if r["win_rate_pct"] is None else f"{r['win_rate_pct']:.0f}%"
        lines.append(
            f"| {num} | `{r['strategy_id']}` | {r['status']} "
            f"| {r['n_finished']} | {r['wins']} | {wr} "
            f"| ${r['stake_usd']:.2f} | ${r['pnl_usd']:+.2f} "
            f"| **{_pct(r['roi_pct'])}** | ${r['max_drawdown_usd']:.2f} |")
    if not p["realized_by_strategy"]:
        lines.append("| — | _(no trades stored)_ | — | 0 | 0 | — | $0.00 | $0.00 | — | $0.00 |")
    lines.append("")
    lines.append("## 2. MEASURED ROI — real outcomes, simulated stakes (settlement replay)")
    lines.append("")
    mr = p.get("measured_replay") or {}
    if mr.get("available") and mr.get("stored_bet"):
        sb = mr["stored_bet"]
        pc = mr.get("per_contract") or {}
        cal = mr.get("calibration") or {}
        cfg = mr.get("configs") or {}
        lines.append(f"From the frozen settlement replay (`{mr.get('spec_id')}`, "
                     f"`{mr.get('path')}`): {mr['counts'].get('settled')} of "
                     f"{mr['counts'].get('signals_total')} stored signals joined to "
                     f"verified Kalshi resolutions ({mr.get('distinct_tickers')} "
                     f"tickers / {mr.get('distinct_games')} games). Stakes are the "
                     f"real 1-unit ladder replayed on those signals; fills are "
                     f"unverified and the fee is ASSUMED (0.07·price·(1−price) per "
                     f"contract, frozen spec). Real outcomes, hypothetical stakes — "
                     f"the bridge between forecast and banked money.")
        lines.append("")
        lines.append("| Emitted BETs (resolved) | Win rate | Stake | Net $ | **ROI** | Max DD | t-stat | p-value | Stable |")
        lines.append("|---:|---:|---:|---:|---:|---:|---:|---:|:---:|")
        wr = "—" if sb.get("win_rate") is None else f"{100 * sb['win_rate']:.0f}%"
        lines.append(f"| {sb.get('n_bets')} | {wr} | ${sb.get('cost_usd') or 0:.2f} "
                     f"| ${sb.get('net_usd') or 0:+.2f} | **{_pct(sb.get('roi_pct'))}** "
                     f"| ${sb.get('max_drawdown_usd') or 0:.2f} | {_num(sb.get('t_stat'), 2)} "
                     f"| {_num(sb.get('p_value'), 3)} | {'✓' if sb.get('stable') else '—'} |")
        halves = sb.get("halves") or []
        if halves:
            htxt = "; ".join(f"{h.get('half')} {_pct(h.get('roi_pct'))} (n={h.get('n')})"
                             for h in halves)
            lines.append(f"Walk-forward halves: {htxt}.")
            lines.append("")
        if pc:
            lines.append(f"- Buying every settled signal's side (1 contract each, "
                         f"n={pc.get('n')}): net {_num(pc.get('net_pnl_per_contract'), 3)} "
                         f"$/contract after assumed fees — what a blind "
                         f"follow-every-signal rule would have earned.")
        if cal:
            lines.append(f"- Calibration on settled signals: model Brier "
                         f"{_num(cal.get('brier_model'), 4)} vs market Brier "
                         f"{_num(cal.get('brier_market'), 4)} (n={cal.get('n')}; lower "
                         f"is better) — but the settled pool spans few games with both "
                         f"legs emitted, so treat this as noise-level evidence.")
        if cfg:
            alpha = cfg.get("bonferroni_alpha")
            alpha_txt = "—" if alpha is None else f"{alpha:.6f}"
            lines.append(f"- Gate-configuration grid measured on real outcomes: "
                         f"{cfg.get('n_total')} configs, {cfg.get('n_stable')} stable, "
                         f"{cfg.get('n_significant')} Bonferroni-significant "
                         f"(α={alpha_txt}).")
            em = cfg.get("emitting")
            if em:
                lines.append(f"- Currently-emitting config `{em.get('description')}` "
                             f"measured: **{_pct(em.get('roi_pct'))}** on n={em.get('n_bets')} "
                             f"resolved bet(s) — compare its model-implied expectation in §4.")
            bb = cfg.get("best_by_net")
            if bb:
                lines.append(f"- Best-by-net-$ config (hypothesis, p={_num(bb.get('p_value'), 3)}): "
                             f"`{bb.get('description')}` at **{_pct(bb.get('roi_pct'))}** on "
                             f"n={bb.get('n_bets')} resolved bets. Searched over the whole "
                             f"grid — expect luck, not edge, until it proves out-of-sample.")
        lines.append("")
    else:
        lines.append("_Settlement-replay snapshot not available; see caveats. "
                     "Regenerate with the command in 'Reproduce these numbers'._")
        lines.append("")
    lines.append("## 3. EXPECTED ROI — what the model forecasts per BET signal")
    lines.append("")
    lines.append("From stored model probabilities on signals the system actually "
                 "bet on (`decision = BET`, fixtures excluded). This is a "
                 "forecast: it assumes the model is right. The 95% CI is a "
                 "bootstrap interval for mean EV/contract (seed "
                 f"{BOOTSTRAP_SEED}); if it includes 0, the edge is not "
                 "statistically clear.")
    lines.append("")
    lines.append("| # | Strategy | BET signals | Mean EV/contract | EV 95% CI | t-stat | Mean expected ROI | Median expected ROI | Avg price | Avg gates | penny-price bets |")
    lines.append("|---:|---|---:|---:|---|---:|---:|---:|---:|---:|---:|")
    for i, r in enumerate(p["expected_by_strategy"], 1):
        ci = "—" if not r["mean_ev_ci95"] else \
            f"[{r['mean_ev_ci95'][0]:+.3f}, {r['mean_ev_ci95'][1]:+.3f}]"
        lines.append(
            f"| {i} | `{r['strategy_id']}` | {r['n_bet_signals']} "
            f"| {_num(r['mean_ev_per_contract'], 3)} | {ci} "
            f"| {_num(r['t_stat_mean_ev'], 1)} | **{_pct(r['mean_expected_roi_pct'])}** "
            f"| {_pct(r['median_expected_roi_pct'])} | ${_num(r['avg_price_usd'], 2)} "
            f"| {r['avg_gates_passed']:.1f} | {r['n_penny_price']} |")
    if not p["expected_by_strategy"]:
        lines.append("| — | _(no BET signals)_ | 0 | — | — | — | — | — | — | — | 0 |")
    lines.append("")
    gc = p["gate_configs"]
    lines.append("## 4. Gate configurations — model-implied ROI (NOT realized)")
    lines.append("")
    if gc["available"]:
        lines.append(f"From the committed gate-tournament snapshot "
                     f"({gc['snapshot_generated_at']}); its settled-trade count "
                     f"is **{gc['settled_trades']}**, so these ROIs are what the "
                     f"model *expects* under each gate configuration "
                     f"(mark-to-market also shown). Only stable configs "
                     f"(positive EV in both time halves) are listed.")
        lines.append("")
        lines.append("| Config | Bets | Stake | Model-implied ROI | Mark-to-market ROI | Stable |")
        lines.append("|---|---:|---:|---:|---:|:---:|")
        ordered = ([gc["emitting"]] if gc["emitting"] else []) + gc["top"]
        seen = set()
        for r in ordered:
            if r["description"] in seen:
                continue
            seen.add(r["description"])
            lines.append(
                f"| {r['description']} | {r['n_bets']} | ${r['stake_usd']:.2f} "
                f"| **{_pct(r['model_implied_roi_pct'])}** | {_pct(r['mtm_roi_pct'])} "
                f"| {'✓' if r['stable'] else '—'} |")
    else:
        lines.append("_Gate-tournament snapshot not available; see caveats._")
    lines.append("")
    lines.append("## 5. Best individual signals (by expected ROI)")
    lines.append("")
    lines.append("Highest model-implied return per $1 staked. `penny` = priced "
                 "under $0.10, where % ROI looks huge on a tiny stake — treat "
                 "with care. REALIZED shows the actual outcome where the "
                 "trade has finished.")
    lines.append("")
    lines.append("| Signal | Ticker | Side | Price | Model prob | EV/contract | Expected ROI | Gates | Realized |")
    lines.append("|---:|---|---|---:|---:|---:|---:|---:|---|")
    for s in p["best_signals"]:
        real = "open"
        if s["realized"] is not None:
            real = (f"{_pct(s['realized']['roi_pct'])} "
                    f"(${s['realized']['pnl_usd']:+.2f}, {s['realized']['status']})")
        flag = " **penny**" if s["penny_price"] else ""
        lines.append(
            f"| {s['signal_id']} | `{s['ticker']}` | {s['side']} "
            f"| ${_num(s['price_usd'], 2)}{flag} | {_num(s['model_prob'], 3)} "
            f"| {_num(s['ev_per_contract'], 3)} | **{_pct(s['expected_roi_pct'])}** "
            f"| {s['gates']} | {real} |")
    if not p["best_signals"]:
        lines.append("| — | _(no BET signals)_ | — | — | — | — | — | — | — |")
    lines.append("")
    lines.append("## Caveats and data quality")
    lines.append("")
    for c in p["caveats"]:
        lines.append(f"- {c}")
    lines.append(f"- Realized PnL is the stored demo-book `pnl_usd` "
                 f"(fees already reflected by the venue); stake = "
                 f"contracts × price. EV uses the approximate fee "
                 f"0.07·price·(1−price) per contract (see `gates.fee_estimate`).")
    lines.append(f"- Counts: {p['counts']['signals_total']} signals stored "
                 f"({p['counts']['signals_fixture_excluded']} seed/fixture "
                 f"excluded), {p['counts']['trades_total']} trades "
                 f"({p['counts']['trades_finished']} finished, "
                 f"{p['counts']['trades_open']} open).")
    lines.append("")
    lines.append("## Reproduce these numbers")
    lines.append("")
    lines.append("```bash")
    lines.append("# refresh the MEASURED tier first (frozen spec, read-only):")
    lines.append("python -m savehumanity.settlement_replay__sh5b82e809 \\")
    lines.append("    --spec strategies_prereg/SH-5B82E809-SETTLEMENT-REPLAY-v2.json \\")
    lines.append("    --allow-different-db")
    lines.append(f"python -m savehumanity.roi_ranking --db {p['db_path']} \\")
    lines.append("    --out-md reports/ROI_RANKINGS.md "
                 "--out-json data/roi_rankings.json")
    lines.append("```")
    lines.append("")
    lines.append("Same DB + same snapshot ⇒ same numbers (the timestamp, and "
                 "only the timestamp, changes). Verify you used the same "
                 "inputs by comparing the trade-set SHA-256 above. Related: "
                 "`savehumanity/leaderboard.py` (permanent demo-book "
                 "leaderboard), `savehumanity/settlement_replay__sh5b82e809.py` "
                 "(frozen measured-outcome replay), "
                 "`savehumanity/gate_tournament.py` (gate-config "
                 "tournament), `savehumanity/analysis.py` (canonical per-trade "
                 "ROI).")
    lines.append("")
    return "\n".join(lines)


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Simple, reproducible ROI ranking")
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--tournament-json", default=DEFAULT_TOURNAMENT_JSON)
    ap.add_argument("--replay-json", default=DEFAULT_REPLAY_JSON,
                    help="settlement-replay snapshot (MEASURED tier)")
    ap.add_argument("--out-md", default="reports/ROI_RANKINGS.md")
    ap.add_argument("--out-json", default="data/roi_rankings.json")
    ap.add_argument("--min-n", type=int, default=MIN_RANKED_N,
                    help="finished trades needed for RANKED status")
    args = ap.parse_args(argv)
    try:
        payload = build_rankings(args.db, args.tournament_json, args.min_n,
                                 replay_json=args.replay_json)
    except FileNotFoundError as exc:
        print(f"[roi_ranking] ERROR: {exc}", file=sys.stderr)
        return 2
    md = render_markdown(payload)
    if args.out_md:
        Path(args.out_md).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out_md).write_text(md)
    if args.out_json:
        Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out_json).write_text(json.dumps(payload, indent=2) + "\n")
    top_real = next((r for r in payload["realized_by_strategy"]
                     if r["roi_pct"] is not None), None)
    top_exp = (payload["expected_by_strategy"][0]
               if payload["expected_by_strategy"] else None)
    print(f"[roi_ranking] finished_trades={payload['counts']['trades_finished']} "
          f"signals={payload['counts']['signals_total']} "
          f"(fixtures excluded: {payload['counts']['signals_fixture_excluded']})")
    if top_real:
        print(f"[roi_ranking] best REALIZED (provisional unless RANKED): "
              f"{top_real['strategy_id']} ROI={top_real['roi_pct']}% "
              f"n={top_real['n_finished']} status={top_real['status']}")
    else:
        print("[roi_ranking] no finished trades — realized ROI unavailable")
    if top_exp:
        print(f"[roi_ranking] best EXPECTED: {top_exp['strategy_id']} "
              f"mean_expected_roi={top_exp['mean_expected_roi_pct']}% "
              f"n_bets={top_exp['n_bet_signals']}")
    _mr = payload["measured_replay"]
    if _mr.get("available") and _mr.get("stored_bet"):
        _sb = _mr["stored_bet"]
        print(f"[roi_ranking] MEASURED stored-BET counterfactual: "
              f"roi={_sb.get('roi_pct')}% n={_sb.get('n_bets')} "
              f"p={_sb.get('p_value')}")
    else:
        print("[roi_ranking] MEASURED tier unavailable "
              "(no settlement-replay snapshot)")
    print(f"[roi_ranking] wrote {args.out_md} and {args.out_json} "
          f"(trade_set_sha256={payload['trade_set_sha256'][:16]}…)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

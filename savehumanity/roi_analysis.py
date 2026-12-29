"""Reproducible, plain-English ROI analysis for the Kalshi DEMO database.

This module is deliberately read-only and does not import a Kalshi client.  It
never places an order and never needs KALSHI_KEY_ID/KALSHI_PRIVATE_KEY.

The important distinction in this repository is between three different
numbers:

* **recorded ROI** — PnL already stored on closed/settled rows in ``trades``;
* **signal replay ROI** — what a stored signal would have returned if it had
  been bought at its recorded price and held to a verified resolution;
* **model-implied EV** — a probability estimate, not a realized result.

They are never added together.  The default signal ranking uses a normalized
one-contract, after-fee ROI on cost so position sizing cannot disguise signal
quality.  The existing canonical 1-unit staking ladder is also replayed for
emitted BET signals and for the frozen gate-configuration grid.

Run::

    python -m savehumanity.roi_analysis \
        --db data/savehumanity.db \
        --out-md reports/ROI_ANALYSIS.md \
        --out-json data/roi_analysis.json \
        --out-csv data/roi_signal_ranking.csv

Use ``--generated-at 2026-12-29T00:00:00Z`` (or the workflow's commit
 timestamp) when byte-for-byte reproduction of a report is required.  The JSON
contains input hashes, the method-spec hash, and a results hash that excludes
wall-clock time and output paths.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import shlex
import sqlite3
import statistics
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Iterable

from .analysis import is_synthetic_record
from .config import ALLOW_REAL_MONEY, Config
from .db import OPEN_TRADE_STATUSES
from .gate_tournament import load_signals as load_replay_signals
from .gate_tournament import signal_qualifies
from .settlement_replay__sh5b82e809 import (
    _to_epoch,
    build_settlement_index,
    frozen_grid,
    resolve_signal,
    stake_bet,
    t_two_sided_p,
)
from .validation import canonical_gate_key

# This is an analysis module, not an execution path.  Keep the hard guard next
# to the code so a future edit cannot accidentally turn it into a trading bot.
assert ALLOW_REAL_MONEY is False, "ROI analysis must remain demo-only/read-only"

ANALYSIS_VERSION = "1.0.0"
ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SPEC = ROOT / "strategies_prereg" / "ROI-ANALYSIS-v1.json"
DEFAULT_DB = ROOT / "data" / "savehumanity.db"
DEFAULT_OUT_MD = ROOT / "reports" / "ROI_ANALYSIS.md"
DEFAULT_OUT_JSON = ROOT / "data" / "roi_analysis.json"
DEFAULT_OUT_CSV = ROOT / "data" / "roi_signal_ranking.csv"
DEMO_SOURCE = "kalshi_demo"
RECORDED_STATUSES = {"closed", "settled"}
DEFAULT_FEE_RATE = 0.07
DEFAULT_MIN_RANKED_N = 30
GRID_COUNT = 144


# ---------------------------------------------------------------------------
# Small, deterministic helpers
# ---------------------------------------------------------------------------


def _r(value, digits=8):
    """Round a numeric value without turning None into a fake zero."""
    if value is None:
        return None
    try:
        return round(float(value), digits)
    except (TypeError, ValueError):
        return value


def _canonical_json(value) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)


def _hash_value(value) -> str:
    return hashlib.sha256(_canonical_json(value).encode("utf-8")).hexdigest()


def _file_sha256(path: str | Path | None) -> str | None:
    if path is None:
        return None
    p = Path(path)
    if not p.exists():
        return None
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _display_path(path: str | Path | None) -> str | None:
    if path is None:
        return None
    p = Path(path)
    try:
        return p.resolve().relative_to(ROOT).as_posix()
    except (ValueError, OSError):
        return str(path)


def _rows_hash(rows: Iterable[dict], fields: tuple[str, ...] | None = None) -> str:
    material = []
    for row in rows:
        if fields is not None:
            row = {k: row.get(k) for k in fields}
        material.append(row)
    return _hash_value(material)


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _generated_at(value: str | None) -> str:
    if value is None:
        return _utc_now()
    text = str(value).strip()
    if not text:
        return _utc_now()
    try:
        # Accept an epoch as a convenience for workflow callers.
        dt = datetime.fromtimestamp(float(text), tz=timezone.utc)
    except ValueError:
        try:
            dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError(f"invalid --generated-at value: {value!r}") from exc
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _as_float(value) -> float | None:
    if value is None:
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _outcome_bool(value) -> bool:
    if isinstance(value, bool):
        return value
    if value in (0, 1):
        return bool(value)
    text = str(value).strip().lower()
    if text in {"1", "true", "yes"}:
        return True
    if text in {"0", "false", "no"}:
        return False
    raise ValueError(f"outcome_yes must be boolean/yes/no, got {value!r}")


def _is_synthetic_for_analysis(record: dict) -> bool:
    """Include the resolver's SEED ticker convention as well as SYN fixtures."""
    return is_synthetic_record(record) or "-SEED-" in str(record.get("ticker") or "").upper()


def _md(value) -> str:
    """Escape the small amount of Markdown needed for ticker/strategy names."""
    if value is None:
        return "—"
    return str(value).replace("|", "\\|").replace("\n", " ")


def _pct(value, digits=2) -> str:
    return "—" if value is None else f"{float(value) * 100:.{digits}f}%"


def _money(value, digits=2, signed=True) -> str:
    if value is None:
        return "—"
    return f"${float(value):+.{digits}f}" if signed else f"${float(value):.{digits}f}"


# ---------------------------------------------------------------------------
# ROI arithmetic and statistics
# ---------------------------------------------------------------------------


def contract_pnl(
    side: str,
    price_usd: float,
    outcome_yes: bool | int,
    *,
    contracts: int = 1,
    fee_rate: float = DEFAULT_FEE_RATE,
) -> dict:
    """Return PnL for a binary contract bought at the selected-side price.

    ``price_usd`` is the price paid for the *selected* side (YES or NO), not
    necessarily the market's YES quote.  A winning contract pays $1 per
    contract; a losing contract pays $0.  Fees use the project's explicitly
    assumed formula ``fee_rate * price * (1-price)`` per contract.  ROI is
    PnL divided by entry cost, so a loss can be less than -100% after fees.
    """
    side = str(side or "yes").strip().lower()
    if side not in {"yes", "no"}:
        raise ValueError(f"side must be yes/no, got {side!r}")
    price = _as_float(price_usd)
    if price is None or not 0.0 < price < 1.0:
        raise ValueError(f"price_usd must be strictly between 0 and 1, got {price_usd!r}")
    if outcome_yes is None:
        raise ValueError("outcome_yes is required for a settled contract")
    # Validate explicitly; arbitrary strings must never silently become NO.
    outcome = _outcome_bool(outcome_yes)
    if isinstance(contracts, bool) or int(contracts) != contracts or int(contracts) <= 0:
        raise ValueError("contracts must be a positive integer")
    contracts = int(contracts)
    fee_rate = _as_float(fee_rate)
    if fee_rate is None or fee_rate < 0:
        raise ValueError("fee_rate must be a finite non-negative number")

    won = outcome if side == "yes" else not outcome
    cost = contracts * price
    payout = float(contracts) if won else 0.0
    gross = payout - cost
    fee = contracts * fee_rate * price * (1.0 - price)
    net = gross - fee
    return {
        "side": side,
        "contracts": contracts,
        "entry_price_usd": _r(price),
        "cost_usd": _r(cost),
        "payout_usd": _r(payout),
        "gross_pnl_usd": _r(gross),
        "fee_usd": _r(fee),
        "net_pnl_usd": _r(net),
        "roi_gross": _r(gross / cost),
        "roi_net": _r(net / cost),
        "roi_gross_pct": _r(100 * gross / cost, 6),
        "roi_net_pct": _r(100 * net / cost, 6),
        "outcome_yes": outcome,
        "won": won,
        "fee_formula": "contracts * fee_rate * entry_price * (1-entry_price)",
    }


def wilson_interval(wins: int, n: int, z: float = 1.959963984540054) -> list[float | None]:
    """95% Wilson interval for a binomial win rate (no normal approximation)."""
    if n <= 0:
        return [None, None]
    p = wins / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [_r(max(0.0, centre - half)), _r(min(1.0, centre + half))]


def max_drawdown(pnls: Iterable[float]) -> float:
    """Largest peak-to-trough decline of cumulative PnL, in dollars."""
    peak = cumulative = worst = 0.0
    for pnl in pnls:
        cumulative += float(pnl)
        peak = max(peak, cumulative)
        worst = max(worst, peak - cumulative)
    return _r(worst)


def _t_test(values: list[float]) -> tuple[float | None, float | None]:
    """Two-sided one-sample t-test, returned as (t, p), without inventing a
    result for zero/one observation or zero variance."""
    if len(values) < 2:
        return None, None
    sd = statistics.stdev(values)
    if not math.isfinite(sd) or sd <= 0:
        return None, None
    t_stat = statistics.fmean(values) / (sd / math.sqrt(len(values)))
    return t_stat, t_two_sided_p(t_stat, len(values) - 1)


def _row_result(row: dict) -> str:
    """Win/loss/breakeven from realized net PnL, with a boolean fallback."""
    net = _as_float(row.get("net_pnl_usd"))
    if net is not None:
        if net > 0:
            return "win"
        if net < 0:
            return "loss"
        return "breakeven"
    if row.get("won") is True:
        return "win"
    if row.get("won") is False:
        return "loss"
    return "unknown"


def _time_value(row: dict) -> float:
    for key in ("evidence_ts", "settled_at", "ts", "placed_at"): 
        value = _as_float(row.get(key))
        if value is not None:
            return value
    return 0.0


def _signal_time(row: dict) -> float:
    """Signal/entry time for walk-forward splits (not settlement time)."""
    for key in ("ts", "placed_at", "evidence_ts", "settled_at"):
        value = _as_float(row.get(key))
        if value is not None:
            return value
    return 0.0


def _row_id(row: dict) -> int:
    for key in ("signal_id", "id", "trade_id"):
        value = row.get(key)
        try:
            return int(value)
        except (TypeError, ValueError):
            pass
    return 0


def _ordered(rows: list[dict]) -> list[dict]:
    return sorted(rows, key=lambda r: (_time_value(r), _row_id(r)))


def _walk_forward(rows: list[dict], median_ts: float | None = None) -> dict:
    """A transparent signal-time half check; not a substitute for OOS data."""
    ordered = sorted(rows, key=lambda r: (_signal_time(r), _row_id(r)))
    if len(ordered) < 6:
        return {"stable": False, "halves": []}
    timestamps = [_signal_time(r) for r in ordered if _signal_time(r) > 0]
    if not timestamps:
        return {"stable": False, "halves": []}
    median = statistics.median(timestamps) if median_ts is None else float(median_ts)
    halves = []
    for label, part in (("H1", [r for r in ordered if _signal_time(r) < median]),
                        ("H2", [r for r in ordered if _signal_time(r) >= median])):
        cost = sum(float(r.get("cost_usd") or 0) for r in part)
        net = sum(float(r.get("net_pnl_usd") or 0) for r in part)
        halves.append({
            "half": label,
            "n": len(part),
            "cost_usd": _r(cost),
            "net_pnl_usd": _r(net),
            "roi_net": _r(net / cost) if cost > 0 else None,
        })
    stable = (len(halves) == 2 and all(h["n"] >= 3 and (h["net_pnl_usd"] or 0) > 0 for h in halves))
    return {"stable": bool(stable), "halves": halves}


def _median_signal_time(rows: list[dict]) -> float | None:
    values = [_signal_time(r) for r in rows if _signal_time(r) > 0]
    return statistics.median(values) if values else None


def _execution_metadata(row: dict) -> dict:
    ts = _signal_time(row)
    if ts <= 0:
        return {"execution_date": None, "execution_hour_utc": None}
    try:
        dt = datetime.fromtimestamp(ts, tz=timezone.utc)
    except (OverflowError, OSError, ValueError):
        return {"execution_date": None, "execution_hour_utc": None}
    return {
        "execution_date": dt.date().isoformat(),
        "execution_hour_utc": dt.strftime("%Y-%m-%dT%H:00:00Z"),
    }


def summarize(
    rows: list[dict],
    *,
    min_ranked_n: int = DEFAULT_MIN_RANKED_N,
    median_ts: float | None = None,
) -> dict:
    """Summarize settled rows using cost-weighted ROI and realized PnL.

    The input rows must already have ``cost_usd``, ``net_pnl_usd`` and ``won``.
    ``gross_pnl_usd`` and ``fee_usd`` may be None for recorded-exit rows; in
    that case those fields stay None rather than inventing a fee breakdown.
    """
    rows = list(rows)
    n = len(rows)
    if not n:
        return {
            "n": 0, "wins": 0, "losses": 0, "breakeven": 0, "unknown": 0, "win_rate": None,
            "wilson95": [None, None], "contracts": 0, "cost_usd": 0.0,
            "total_gross_pnl_usd": None, "total_fee_usd": None,
            "total_net_pnl_usd": 0.0, "roi_gross": None, "roi_net": None,
            "roi_gross_pct": None, "roi_net_pct": None,
            "mean_net_pnl_per_trade_usd": None, "ev_per_contract_net": None,
            "pnl_stdev_usd": None, "t_stat": None, "p_value": None,
            "signal_level_t_stat": None, "signal_level_p_value": None,
            "statistical_basis": "none", "n_statistical_units": 0,
            "max_drawdown_usd": 0.0, "avg_win_usd": None, "avg_loss_usd": None,
            "risk_reward": None, "profit_factor": None, "status": "PROVISIONAL",
            "effective_n": 0, "statistically_significant_95": False, "n_distinct_games": 0,
            "n_distinct_tickers": 0, **_walk_forward([]),
        }

    costs = [_as_float(r.get("cost_usd")) or 0.0 for r in rows]
    nets = [_as_float(r.get("net_pnl_usd")) or 0.0 for r in rows]
    gross_values = [r.get("gross_pnl_usd") for r in rows]
    fee_values = [r.get("fee_usd") for r in rows]
    gross = sum(_as_float(v) or 0.0 for v in gross_values) if all(v is not None for v in gross_values) else None
    fees = sum(_as_float(v) or 0.0 for v in fee_values) if all(v is not None for v in fee_values) else None
    contracts = sum(int(r.get("contracts") or 0) for r in rows)
    total_cost = sum(costs)
    total_net = sum(nets)
    results = [_row_result(r) for r in rows]
    wins = results.count("win")
    losses = results.count("loss")
    breakeven = results.count("breakeven")
    unknown = results.count("unknown")
    returns = [net / cost for net, cost in zip(nets, costs) if cost > 0]
    signal_t, signal_p = _t_test(returns)

    # A signal-level t-test is retained for audit, but it is not the primary
    # significance test when several emissions belong to one game.  Aggregate
    # each game's cost-weighted ROI first, then test those game-level returns.
    game_buckets: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        if row.get("game_id") and _as_float(row.get("net_pnl_usd")) is not None \
                and (_as_float(row.get("cost_usd")) or 0) > 0:
            game_buckets[str(row["game_id"])].append(row)
    if game_buckets:
        game_returns = []
        for group in game_buckets.values():
            game_cost = sum(_as_float(r.get("cost_usd")) or 0 for r in group)
            game_net = sum(_as_float(r.get("net_pnl_usd")) or 0 for r in group)
            game_returns.append(game_net / game_cost)
        t_stat, p_value = _t_test(game_returns)
        statistical_basis = "game_clustered_cost_weighted_net_roi"
        n_statistical_units = len(game_returns)
    else:
        t_stat, p_value = signal_t, signal_p
        statistical_basis = "row_level_unverified_independence"
        n_statistical_units = len(returns)
    ordered = _ordered(rows)
    ordered_nets = [_as_float(r.get("net_pnl_usd")) or 0.0 for r in ordered]
    positive = [x for x in nets if x > 0]
    negative = [x for x in nets if x < 0]
    avg_win = statistics.fmean(positive) if positive else None
    avg_loss = statistics.fmean(negative) if negative else None
    risk_reward = avg_win / abs(avg_loss) if avg_win is not None and avg_loss else None
    profit_factor = sum(positive) / abs(sum(negative)) if negative and sum(negative) else None
    roi_gross = gross / total_cost if gross is not None and total_cost > 0 else None
    roi_net = total_net / total_cost if total_cost > 0 else None
    distinct_games = len({r.get("game_id") for r in rows if r.get("game_id")})
    # Repeated signals from one game are not independent observations.  When
    # game links exist, require both the row threshold and the same threshold
    # in distinct games before calling a group RANKED.
    effective_n = distinct_games if distinct_games else n
    wf = _walk_forward(rows, median_ts)
    return {
        "n": n,
        "wins": wins,
        "losses": losses,
        "breakeven": breakeven,
        "unknown": unknown,
        "win_rate": _r(wins / n),
        "wilson95": wilson_interval(wins, n),
        "contracts": contracts,
        "cost_usd": _r(total_cost),
        "total_gross_pnl_usd": _r(gross),
        "total_fee_usd": _r(fees),
        "total_net_pnl_usd": _r(total_net),
        "roi_gross": _r(roi_gross),
        "roi_net": _r(roi_net),
        # ``roi`` is retained as a convenient alias; all new APIs prefer the
        # explicit net name.  It always means after-fee/net ROI when available.
        "roi": _r(roi_net),
        "roi_gross_pct": _r(100 * roi_gross, 6) if roi_gross is not None else None,
        "roi_net_pct": _r(100 * roi_net, 6) if roi_net is not None else None,
        "mean_net_pnl_per_trade_usd": _r(total_net / n),
        "ev_per_contract_net": _r(total_net / contracts) if contracts else None,
        "pnl_stdev_usd": _r(statistics.stdev(nets)) if n >= 2 else None,
        "t_stat": _r(t_stat, 6),
        "p_value": _r(p_value, 8),
        "signal_level_t_stat": _r(signal_t, 6),
        "signal_level_p_value": _r(signal_p, 8),
        "statistical_basis": statistical_basis,
        "n_statistical_units": n_statistical_units,
        "win_rate_interval_basis": "descriptive binomial interval; repeated signals may be dependent",
        "max_drawdown_usd": max_drawdown(ordered_nets),
        "avg_win_usd": _r(avg_win),
        "avg_loss_usd": _r(avg_loss),
        "risk_reward": _r(risk_reward, 6),
        "profit_factor": _r(profit_factor, 6),
        "status": "RANKED" if n >= min_ranked_n and effective_n >= min_ranked_n and total_cost > 0 else "PROVISIONAL",
        "effective_n": effective_n,
        "statistically_significant_95": bool(
            p_value is not None and p_value < 0.05
            and statistical_basis == "game_clustered_cost_weighted_net_roi"
        ),
        "n_distinct_games": distinct_games,
        "n_distinct_tickers": len({r.get("ticker") for r in rows if r.get("ticker")}),
        **wf,
    }


def rank_groups(
    rows: list[dict],
    key_fn: Callable[[dict], str],
    key_name: str,
    *,
    min_ranked_n: int = DEFAULT_MIN_RANKED_N,
) -> list[dict]:
    """Rank groups by net ROI, putting adequately sampled groups first."""
    buckets: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        buckets[str(key_fn(row) or "UNKNOWN")].append(row)
    result = []
    median_ts = _median_signal_time(rows)
    for key, group in buckets.items():
        result.append({key_name: key, **summarize(
            group, min_ranked_n=min_ranked_n, median_ts=median_ts,
        )})

    def sort_key(row):
        roi = row.get("roi_net")
        return (
            0 if row["status"] == "RANKED" else 1,
            -(roi if roi is not None else -1e18),
            -row["n"],
            str(row[key_name]),
        )

    result.sort(key=sort_key)
    for index, row in enumerate(result, 1):
        row["rank"] = index
    return result


# ---------------------------------------------------------------------------
# Database loading and settlement
# ---------------------------------------------------------------------------


def _load_inputs(conn: sqlite3.Connection) -> dict:
    conn.row_factory = sqlite3.Row
    signals = load_replay_signals(conn)
    markets = {r["ticker"]: dict(r) for r in conn.execute("SELECT * FROM markets")}
    for signal in signals:
        market = markets.get(signal.get("ticker") or "", {})
        signal["category"] = market.get("category") or "UNKNOWN"
        signal["league"] = market.get("league") or "UNKNOWN"
        signal["market_source"] = market.get("source")
        signal["side_team"] = market.get("side_team")
        signal["market_game_id"] = market.get("game_id")
        gates = signal.get("gates") or {}
        signal["gates_passed"] = sum(1 for passed in gates.values() if passed)
        signal["gates_total"] = len(gates)
        signal["failed_gates"] = sorted(k for k, passed in gates.items() if not passed)

    # Keep raw rows for input hashes and for the audit trail.  The replay
    # loader has already attached canonical gate names and disagreement.
    raw_signals = [dict(r) for r in conn.execute("SELECT * FROM signals ORDER BY id")]
    raw_gates = [dict(r) for r in conn.execute(
        "SELECT signal_id, gate_name, passed, value, detail FROM validation_gates ORDER BY signal_id, gate_name"
    )]
    raw_resolutions = [dict(r) for r in conn.execute("SELECT * FROM market_resolutions ORDER BY ticker")]
    raw_trades = [dict(r) for r in conn.execute(
        "SELECT * FROM trades WHERE source=? ORDER BY id", (DEMO_SOURCE,)
    )]
    raw_markets = [{
        "ticker": r["ticker"], "category": r["category"], "league": r["league"],
        "source": r["source"], "side_team": r["side_team"], "game_id": r["game_id"],
    } for r in conn.execute(
        "SELECT ticker, category, league, source, side_team, game_id FROM markets ORDER BY ticker"
    )]
    return {
        "signals": signals,
        "raw_signals": raw_signals,
        "raw_gates": raw_gates,
        "raw_resolutions": raw_resolutions,
        "raw_trades": raw_trades,
        "raw_markets": raw_markets,
        "markets": markets,
    }


def _outcome_from_detail(side: str, detail: dict) -> bool:
    """Convert the resolver's selected-side ``win`` to a YES outcome.

    ``resolve_signal`` already accounts for a NO side in ``detail.win``.  This
    conversion is therefore essential: treating that field as a YES result
    would invert NO-side payoffs.
    """
    side = str(side or "yes").strip().lower()
    if side not in {"yes", "no"}:
        raise ValueError(f"side must be yes/no, got {side!r}")
    selected_side_win = _outcome_bool(detail.get("win"))
    return selected_side_win if side == "yes" else not selected_side_win


def _settle_signal(signal: dict, ctx: dict, sources: tuple[str, ...], require_evidence: bool) -> tuple[str, dict]:
    """Apply the frozen resolver and add strict audit exclusions.

    The default source list contains only exchange resolutions.  Optional
    finals sources use the existing, tested resolver but are explicitly
    labelled in the output; they are not silently blended with exchange
    settlements.
    """
    game = ctx.get("games", {}).get(signal.get("game_id") or "", {})
    synthetic_probe = {
        **signal,
        "source": signal.get("market_source") or game.get("source") or "",
        "event_label": signal.get("ticker") or "",
    }
    if _is_synthetic_for_analysis(synthetic_probe):
        return "seed_excluded", {}
    signal_ts = _to_epoch(signal.get("ts"))
    if signal_ts is None:
        return "missing_signal_timestamp", {}
    signal = {**signal, "ts": signal_ts}
    status, detail = resolve_signal(signal, ctx, sources=sources, seed_exclude=True)
    if status == "settled":
        price = _as_float(signal.get("price_usd"))
        if price is None or not 0 < price < 1:
            return "bad_price", {}
        evidence = _to_epoch(detail.get("evidence_ts"))
        if evidence is None:
            evidence = _to_epoch(detail.get("settlement_ts"))
        if require_evidence and evidence is None:
            return "missing_evidence_timestamp", {"source": detail.get("source")}
        detail = {**detail, "evidence_ts": evidence}
    elif status == "no_resolution":
        # The legacy resolver returns no_resolution for an invalid resolution
        # as well as for a missing one.  Preserve the distinction for auditors.
        resolution = ctx.get("resolutions", {}).get(signal.get("ticker"))
        if resolution is not None and str(resolution.get("result") or "").lower() not in {"yes", "no"}:
            return "bad_result", {"result": resolution.get("result")}
    return status, detail


def _flat_signal(record: dict) -> dict:
    """Flatten normalized and ladder results for JSON/CSV consumers."""
    normalized = record.get("normalized")
    ladder = record.get("ladder")
    out = {
        "signal_id": record.get("id"),
        "signal_ts": record.get("ts"),
        **_execution_metadata(record),
        "ticker": record.get("ticker"),
        "game_id": record.get("game_id"),
        "source": record.get("market_source") or record.get("source"),
        "strategy_id": record.get("strategy_id") or "UNKNOWN",
        "category": record.get("category") or "UNKNOWN",
        "league": record.get("league") or "UNKNOWN",
        "side": record.get("side") or "yes",
        "decision": record.get("decision") or "UNKNOWN",
        "model_prob": record.get("model_prob"),
        "market_prob": record.get("market_prob"),
        "ev_per_contract": record.get("ev_per_contract"),
        "disagreement": record.get("disagreement"),
        "entry_price_usd": record.get("price_usd"),
        "units_stored": record.get("units"),
        "gates_passed": record.get("gates_passed", 0),
        "gates_total": record.get("gates_total", 0),
        "failed_gates": record.get("failed_gates", []),
        "settlement_status": record.get("settlement_status"),
        "settlement_source": record.get("settlement_source"),
        "evidence_ts": record.get("evidence_ts"),
        "outcome_yes": record.get("outcome_yes"),
        "won": record.get("won"),
        "rank": None,
        "ranking_included": False,
        "exclusion_reason": None,
        "duplicate_of_signal_id": record.get("duplicate_of_signal_id"),
    }
    if normalized:
        out.update({
            "contracts": normalized["contracts"],
            "cost_usd": normalized["cost_usd"],
            "payout_usd": normalized["payout_usd"],
            "gross_pnl_usd": normalized["gross_pnl_usd"],
            "fee_usd": normalized["fee_usd"],
            "net_pnl_usd": normalized["net_pnl_usd"],
            "roi_gross": normalized["roi_gross"],
            "roi_net": normalized["roi_net"],
            "roi_gross_pct": normalized["roi_gross_pct"],
            "roi_net_pct": normalized["roi_net_pct"],
        })
    else:
        out.update({k: None for k in (
            "contracts", "cost_usd", "payout_usd", "gross_pnl_usd", "fee_usd",
            "net_pnl_usd", "roi_gross", "roi_net", "roi_gross_pct", "roi_net_pct",
        )})
    if ladder:
        out.update({
            "ladder_contracts": ladder.get("contracts"),
            "ladder_units": ladder.get("units"),
            "ladder_tier": ladder.get("tier"),
            "ladder_entry_price_usd": ladder.get("price"),
            "ladder_cost_usd": ladder.get("cost_usd"),
            "ladder_gross_pnl_usd": ladder.get("gross_pnl_usd"),
            "ladder_fee_usd": ladder.get("fee_usd"),
            "ladder_net_pnl_usd": ladder.get("net_pnl_usd"),
            "ladder_roi_net": _r((ladder.get("net_pnl_usd") or 0) / ladder["cost_usd"]) if ladder.get("cost_usd") else None,
        })
    else:
        out.update({k: None for k in (
            "ladder_contracts", "ladder_units", "ladder_tier", "ladder_entry_price_usd",
            "ladder_cost_usd", "ladder_gross_pnl_usd", "ladder_fee_usd",
            "ladder_net_pnl_usd", "ladder_roi_net",
        )})
    return out


def _ladder_row(record: dict, bet: dict) -> dict:
    """Add grouping/audit fields to the canonical staking replay result."""
    cost = _as_float(bet.get("cost_usd")) or 0.0
    net = _as_float(bet.get("net_pnl_usd")) or 0.0
    gross = _as_float(bet.get("gross_pnl_usd"))
    return {
        **bet,
        "signal_id": record.get("id"),
        "id": record.get("id"),
        **_execution_metadata(record),
        "game_id": record.get("game_id"),
        "ticker": record.get("ticker"),
        "category": record.get("category") or "UNKNOWN",
        "league": record.get("league") or "UNKNOWN",
        "strategy_id": record.get("strategy_id") or "UNKNOWN",
        "decision": record.get("decision"),
        "gates_passed": record.get("gates_passed", 0),
        "gates_total": record.get("gates_total", 0),
        "evidence_ts": record.get("evidence_ts"),
        "outcome_yes": record.get("outcome_yes"),
        "won": record.get("won"),
        "cost_usd": _r(cost),
        "net_pnl_usd": _r(net),
        "gross_pnl_usd": _r(gross) if gross is not None else None,
        "roi_net": _r(net / cost) if cost > 0 else None,
        "roi_net_pct": _r(100 * net / cost, 6) if cost > 0 else None,
        "pnl_basis": "counterfactual_1unit_ladder",
    }


def _normalized_row(record: dict) -> dict:
    normalized = record["normalized"]
    return {
        **normalized,
        "signal_id": record.get("id"),
        "id": record.get("id"),
        **_execution_metadata(record),
        "game_id": record.get("game_id"),
        "ticker": record.get("ticker"),
        "category": record.get("category") or "UNKNOWN",
        "league": record.get("league") or "UNKNOWN",
        "strategy_id": record.get("strategy_id") or "UNKNOWN",
        "decision": record.get("decision"),
        "gates_passed": record.get("gates_passed", 0),
        "gates_total": record.get("gates_total", 0),
        "failed_gates": record.get("failed_gates", []),
        "evidence_ts": record.get("evidence_ts"),
        "ts": record.get("ts"),
        "pnl_basis": "counterfactual_one_contract",
    }


def _prepare_signals(
    signals: list[dict], ctx: dict, sources: tuple[str, ...], base: Config,
    require_evidence: bool,
) -> list[dict]:
    prepared = []
    for original in signals:
        signal = dict(original)
        signal_ts = _to_epoch(signal.get("ts"))
        if signal_ts is not None:
            signal["ts"] = signal_ts
        status, detail = _settle_signal(signal, ctx, sources, require_evidence)
        signal["settlement_status"] = status
        signal["settlement_source"] = detail.get("source")
        signal["evidence_ts"] = detail.get("evidence_ts")
        signal["normalized"] = None
        signal["ladder"] = None
        signal["ladder_status"] = "not_settled"
        if status == "settled":
            outcome = _outcome_from_detail(signal.get("side") or "yes", detail)
            signal["outcome_yes"] = outcome
            signal["won"] = outcome if str(signal.get("side") or "yes").lower() == "yes" else not outcome
            try:
                signal["normalized"] = contract_pnl(
                    signal.get("side") or "yes", signal.get("price_usd"), outcome,
                    contracts=1, fee_rate=base.fee_rate,
                )
            except ValueError:
                signal["settlement_status"] = "bad_price"
                signal["normalized"] = None
            else:
                # The ladder is calculated for every settled signal as a
                # research field, but only BET rows are used in the emitted-bet
                # summary.  Rejected signals remain explicitly counterfactual.
                try:
                    bet = stake_bet(signal, bool(signal["won"]), base)
                except (KeyError, TypeError, ValueError):
                    bet = None
                if bet is not None:
                    signal["ladder"] = bet
                    signal["ladder_status"] = "replayed"
                else:
                    signal["ladder_status"] = "no_positive_ev_or_no_stake"
        prepared.append(signal)
    return prepared


def _add_duplicate_metadata(records: list[dict], mode: str) -> None:
    """Mark repeat emissions without deleting any historical signal."""
    seen: dict[tuple, int] = {}
    for record in sorted(records, key=lambda r: _row_id(r)):
        if mode == "ticker":
            key = (record.get("ticker"),)
        else:
            key = (record.get("ticker"), str(record.get("side") or "yes").lower())
        previous = seen.get(key)
        record["duplicate_of_signal_id"] = previous
        if previous is None:
            seen[key] = _row_id(record)


def _rank_signals(
    records: list[dict], *, population: str, dedup: str,
) -> tuple[list[dict], list[dict]]:
    """Return (all flat signal rows, ranked subset) with explicit exclusions.

    Deduplication is among *eligible settled* rows.  Otherwise an unresolved
    earlier emission could incorrectly suppress a later settled emission for
    the same ticker/side.
    """
    _add_duplicate_metadata(records, dedup if dedup != "none" else "ticker_side")
    flat = [_flat_signal(r) for r in records]
    by_id = {r["signal_id"]: r for r in flat}
    candidates = []
    for record in records:
        row = by_id[_row_id(record)]
        if record.get("settlement_status") != "settled" or not record.get("normalized"):
            row["exclusion_reason"] = record.get("settlement_status") or "not_settled"
            continue
        decision = str(record.get("decision") or "").upper()
        if population == "bets" and decision != "BET":
            row["exclusion_reason"] = "population:not_BET"
            continue
        if population == "rejected" and decision == "BET":
            row["exclusion_reason"] = "population:BET"
            continue
        candidates.append(record)

    eligible = []
    seen: dict[tuple, int] = {}
    for record in sorted(candidates, key=_row_id):
        row = by_id[_row_id(record)]
        if dedup == "none":
            row["ranking_included"] = True
            eligible.append(row)
            continue
        key = (record.get("ticker"),) if dedup == "ticker" else (
            record.get("ticker"), str(record.get("side") or "yes").lower()
        )
        previous = seen.get(key)
        # Replace any all-row audit marker with the marker for this population.
        row["duplicate_of_signal_id"] = previous
        if previous is not None:
            row["exclusion_reason"] = f"duplicate_of:{previous}"
            continue
        seen[key] = _row_id(record)
        row["ranking_included"] = True
        eligible.append(row)
    eligible.sort(key=lambda r: (
        -(r["roi_net"] if r["roi_net"] is not None else -1e18),
        -(_as_float(r.get("net_pnl_usd")) or 0.0),
        _row_id(r),
    ))
    for index, row in enumerate(eligible, 1):
        row["rank"] = index
    return flat, eligible


# ---------------------------------------------------------------------------
# Gate sweeps and the frozen configuration grid
# ---------------------------------------------------------------------------


def _hard_gates_passed(record: dict, required: Iterable[str] = ("provenance", "risk_limits")) -> bool:
    gates = record.get("gates") or {}
    return all(bool(gates.get(str(name).lower())) for name in required)


def gate_sweep(
    records: list[dict], *, min_ranked_n: int,
    required_passes: Iterable[int] = range(11),
    hard_gates: Iterable[str] = ("provenance", "risk_limits"),
    bonferroni_alpha: float = 0.05 / 22,
) -> list[dict]:
    """Evaluate frozen required-pass thresholds, with and without hard gates."""
    settled = [r for r in records if r.get("settlement_status") == "settled" and r.get("normalized")]
    # One frozen split for every gate configuration avoids choosing a favorable
    # threshold boundary separately for each variant.
    median_ts = _median_signal_time(settled)
    thresholds = [int(k) for k in required_passes]
    hard_names = tuple(str(name).lower() for name in hard_gates)
    output = []
    for hard in (False, True):
        for k in thresholds:
            selected = [r for r in settled if r.get("gates_passed", 0) >= k]
            if hard:
                selected = [r for r in selected if _hard_gates_passed(r, hard_names)]
            rows = [_normalized_row(r) for r in selected]
            metrics = summarize(rows, min_ranked_n=min_ranked_n, median_ts=median_ts)
            output.append({
                "min_gates_passed": k,
                "hard_gates_required": hard,
                "config": f"k>={k}/10" + (
                    " + " + "+".join(name.upper() for name in hard_names) if hard else ""
                ),
                "signal_ids": [_row_id(r) for r in selected],
                **metrics,
                "significant_bonferroni": bool(
                    metrics.get("p_value") is not None and metrics["p_value"] < bonferroni_alpha
                ),
            })
    return output


def configuration_grid(
    records: list[dict], base: Config, *, min_ranked_n: int,
    expected_count: int = GRID_COUNT, bonferroni_alpha: float | None = None,
) -> list[dict]:
    """Replay the existing frozen 144-config grid using realized resolutions.

    Only summary rows and signal IDs are emitted; full per-bet arithmetic is
    available through ``stake_bet`` and the signal IDs in this payload.
    """
    settled = [r for r in records if r.get("settlement_status") == "settled" and r.get("normalized")]
    median_ts = _median_signal_time(settled)
    configs = frozen_grid()
    if len(configs) != expected_count:
        raise ValueError(f"frozen grid has {len(configs)} configurations; spec declares {expected_count}")
    output = []
    alpha = (0.05 / len(configs)) if bonferroni_alpha is None else float(bonferroni_alpha)
    if not 0 < alpha < 1:
        raise ValueError("bonferroni_alpha must be between 0 and 1")
    for cfg in configs:
        qualified = [r for r in settled if signal_qualifies(r, cfg)]
        rows = []
        skipped = 0
        for record in qualified:
            try:
                bet = stake_bet(record, bool(record["won"]), base)
            except (KeyError, TypeError, ValueError):
                bet = None
            if bet is None:
                skipped += 1
            else:
                rows.append(_ladder_row(record, bet))
        metrics = summarize(rows, min_ranked_n=min_ranked_n, median_ts=median_ts)
        output.append({
            "config": cfg.name,
            "description": cfg.describe(),
            "required_passes": cfg.required_passes,
            "hard_gates": list(cfg.hard_gates),
            "min_ev_usd": cfg.min_ev_usd,
            "max_disagreement": cfg.max_disagreement,
            "min_entry_price_usd": cfg.min_entry_price_usd,
            "n_qualified": len(qualified),
            "skipped_no_contracts": skipped,
            "signal_ids": [_row_id(r) for r in rows],
            **metrics,
            "significant_bonferroni": bool(metrics.get("p_value") is not None and metrics["p_value"] < alpha),
        })
    # Adequately sampled + stable configurations lead.  ROI, not total PnL,
    # is the primary key, as requested; sample size and name break ties.
    output.sort(key=lambda r: (
        0 if r["status"] == "RANKED" else 1,
        0 if r["stable"] else 1,
        -(r["roi_net"] if r["roi_net"] is not None else -1e18),
        -r["n"],
        r["config"],
    ))
    for index, row in enumerate(output, 1):
        row["rank"] = index
    return output


# ---------------------------------------------------------------------------
# Actual demo trades (kept separate from signal replay)
# ---------------------------------------------------------------------------


def _flat_trade(trade: dict, signal: dict | None) -> dict:
    return {
        "trade_id": trade.get("id"),
        "signal_id": trade.get("signal_id"),
        **_execution_metadata(trade),
        "client_order_id": trade.get("client_order_id"),
        "kalshi_order_id": trade.get("kalshi_order_id"),
        "source": trade.get("source"),
        "ticker": trade.get("ticker"),
        "side": trade.get("side") or "yes",
        "strategy_id": trade.get("strategy_id") or "UNKNOWN",
        "category": trade.get("category") or (signal or {}).get("category") or "UNKNOWN",
        "league": trade.get("league") or (signal or {}).get("league") or "UNKNOWN",
        "game_id": (signal or {}).get("game_id"),
        "contracts": trade.get("contracts"),
        "units": trade.get("units"),
        "entry_price_usd": trade.get("price_usd"),
        "status": trade.get("status"),
        "outcome": trade.get("outcome"),
        "entry_reason": trade.get("entry_reason"),
        "exit_reason": trade.get("exit_reason"),
        "placed_at": trade.get("placed_at"),
        "settled_at": trade.get("settled_at"),
        "gates_passed": (signal or {}).get("gates_passed", 0),
        "gates_total": (signal or {}).get("gates_total", 0),
        "decision": (signal or {}).get("decision"),
    }


def _recorded_trade_row(trade: dict, signal: dict | None) -> dict | None:
    status = str(trade.get("status") or "").lower()
    pnl = _as_float(trade.get("pnl_usd"))
    contracts = _as_float(trade.get("contracts"))
    price = _as_float(trade.get("price_usd"))
    if status not in RECORDED_STATUSES or pnl is None or not contracts or not price or price <= 0:
        return None
    cost = contracts * price
    row = _flat_trade(trade, signal)
    row.update({
        "cost_usd": _r(cost),
        "net_pnl_usd": _r(pnl),
        "gross_pnl_usd": None,
        "fee_usd": None,
        "roi_net": _r(pnl / cost),
        "roi_net_pct": _r(100 * pnl / cost, 6),
        "won": pnl > 0,
        "evidence_ts": _as_float(trade.get("settled_at")) or _as_float(trade.get("placed_at")),
        "pnl_basis": "recorded_closed_trade_pnl",
    })
    return row


def _resolution_trade_row(
    trade: dict, signal: dict | None, ctx: dict, sources: tuple[str, ...], fee_rate: float,
) -> dict | None:
    entry_ts = _to_epoch(trade.get("placed_at"))
    if entry_ts is None:
        return None
    market = (ctx.get("markets", {}).get(trade.get("ticker"), {}) or {})
    game = (ctx.get("games", {}).get(
        (signal or {}).get("game_id") or market.get("game_id") or "", {}
    ) or {})
    if _is_synthetic_for_analysis({
        **trade, "event_label": trade.get("ticker") or "",
        "source": market.get("source") or game.get("source") or trade.get("source"),
    }):
        return None
    ref = {
        "ticker": trade.get("ticker"),
        "side": trade.get("side") or "yes",
        "ts": entry_ts,
        "game_id": (signal or {}).get("game_id") or market.get("game_id"),
    }
    status, detail = resolve_signal(ref, ctx, sources=sources, seed_exclude=False)
    if status != "settled":
        return None
    evidence = _to_epoch(detail.get("evidence_ts"))
    if evidence is None:
        evidence = _to_epoch(detail.get("settlement_ts"))
    if evidence is None:
        return None
    try:
        pnl = contract_pnl(
            ref["side"], trade.get("price_usd"), _outcome_from_detail(ref["side"], detail),
            contracts=int(trade.get("contracts") or 0), fee_rate=fee_rate,
        )
    except (ValueError, TypeError):
        return None
    row = _flat_trade(trade, signal)
    row.update({
        **pnl,
        "entry_price_usd": trade.get("price_usd"),
        "evidence_ts": evidence,
        "settlement_source": detail.get("source"),
        "pnl_basis": "counterfactual_hold_to_settlement",
    })
    return row


def analyze_trades(
    trades: list[dict], signals: list[dict], ctx: dict, sources: tuple[str, ...],
    base: Config, *, min_ranked_n: int,
) -> dict:
    by_signal = {_row_id(s): s for s in signals}
    recorded, open_rows, replay = [], [], []
    synthetic_rows, audit_only_rows = [], []
    for trade in trades:
        signal = by_signal.get(trade.get("signal_id"))
        flat = _flat_trade(trade, signal)
        market = (ctx.get("markets", {}).get(trade.get("ticker"), {}) or {})
        game = (ctx.get("games", {}).get(
            (signal or {}).get("game_id") or market.get("game_id") or "", {}
        ) or {})
        synthetic_probe = {
            **trade,
            "event_label": trade.get("ticker") or "",
            "source": market.get("source") or game.get("source") or trade.get("source"),
        }
        if _is_synthetic_for_analysis(synthetic_probe):
            synthetic_rows.append(flat)
            continue
        status = str(trade.get("status") or "").lower()
        recorded_row = _recorded_trade_row(trade, signal)
        if recorded_row is not None:
            recorded.append(recorded_row)
        elif status in OPEN_TRADE_STATUSES:
            flat["exposure_usd"] = _r((_as_float(trade.get("contracts")) or 0) * (_as_float(trade.get("price_usd")) or 0))
            open_rows.append(flat)
        elif status in RECORDED_STATUSES:
            # A closed row without usable PnL is visible in the audit, but is
            # never converted into a zero-PnL win/loss.
            flat["audit_exclusion"] = "closed_or_settled_without_valid_pnl"
            audit_only_rows.append(flat)
        replay_row = _resolution_trade_row(trade, signal, ctx, sources, base.fee_rate)
        if replay_row is not None:
            replay.append(replay_row)
    recorded_summary = summarize(recorded, min_ranked_n=min_ranked_n)
    replay_summary = summarize(replay, min_ranked_n=min_ranked_n)
    return {
        "recorded_summary": recorded_summary,
        "recorded_trades": recorded,
        "open_trades": open_rows,
        "open_exposure_usd": _r(sum(float(r.get("exposure_usd") or 0) for r in open_rows)),
        "open_exposure_basis": "entry cost, not current mark-to-market exposure",
        "synthetic_excluded_trades": synthetic_rows,
        "audit_only_trades": audit_only_rows,
        "resolution_replay_summary": replay_summary,
        "resolution_replay_trades": replay,
        "recorded_by_strategy": rank_groups(recorded, lambda r: r["strategy_id"], "strategy_id", min_ranked_n=min_ranked_n),
        "recorded_by_category": rank_groups(recorded, lambda r: r["category"], "category", min_ranked_n=min_ranked_n),
        "recorded_by_league": rank_groups(recorded, lambda r: r["league"], "league", min_ranked_n=min_ranked_n),
        "recorded_by_market": rank_groups(recorded, lambda r: r["ticker"], "market", min_ranked_n=min_ranked_n),
        "recorded_by_execution_date": rank_groups(recorded, lambda r: r.get("execution_date"), "execution_date", min_ranked_n=min_ranked_n),
        "recorded_by_gates": rank_groups(recorded, lambda r: f"{r['gates_passed']}/{r['gates_total']}", "gates", min_ranked_n=min_ranked_n),
        "resolution_replay_by_strategy": rank_groups(replay, lambda r: r["strategy_id"], "strategy_id", min_ranked_n=min_ranked_n),
        "resolution_replay_by_category": rank_groups(replay, lambda r: r["category"], "category", min_ranked_n=min_ranked_n),
        "resolution_replay_by_league": rank_groups(replay, lambda r: r["league"], "league", min_ranked_n=min_ranked_n),
        "resolution_replay_by_market": rank_groups(replay, lambda r: r["ticker"], "market", min_ranked_n=min_ranked_n),
        "resolution_replay_by_execution_date": rank_groups(replay, lambda r: r.get("execution_date"), "execution_date", min_ranked_n=min_ranked_n),
        "note": "Recorded closed-trade PnL and hold-to-settlement replay are separate views; neither is blended with signal replay.",
    }


# ---------------------------------------------------------------------------
# Method spec, payload, and rendering
# ---------------------------------------------------------------------------


def _load_spec(path: Path) -> tuple[dict, str, list[str]]:
    raw = path.read_bytes()
    spec = json.loads(raw)
    sha = hashlib.sha256(raw).hexdigest()
    warnings = []
    sidecar = path.with_suffix(path.suffix + ".sha256")
    if sidecar.exists():
        recorded = sidecar.read_text().split()[0]
        if recorded != sha:
            raise ValueError(f"method spec hash mismatch: {sha} != {recorded}")
    else:
        warnings.append(f"method spec has no sidecar hash: {path}")
    return spec, sha, warnings


def _spec_value(spec: dict, *path, default=None):
    value = spec
    for key in path:
        if not isinstance(value, dict) or key not in value:
            return default
        value = value[key]
    return value


def _input_hashes(inputs: dict) -> dict:
    return {
        "signals": _rows_hash(inputs["raw_signals"]),
        "validation_gates": _rows_hash(inputs["raw_gates"]),
        "market_resolutions": _rows_hash(inputs["raw_resolutions"]),
        "markets": _rows_hash(inputs["raw_markets"]),
        "demo_trades": _rows_hash(inputs["raw_trades"]),
    }


def _coverage(records: list[dict]) -> dict:
    statuses: dict[str, int] = defaultdict(int)
    seen_ticker_side = set()
    duplicate_ticker_side = 0
    for record in sorted(records, key=_row_id):
        statuses[record.get("settlement_status") or "unknown"] += 1
        key = (record.get("ticker"), str(record.get("side") or "yes").lower())
        if key in seen_ticker_side:
            duplicate_ticker_side += 1
        else:
            seen_ticker_side.add(key)
    settled = [r for r in records if r.get("settlement_status") == "settled" and r.get("normalized")]
    return {
        "signals_total": len(records),
        "settled_signals": len(settled),
        "settled_bets": sum(1 for r in settled if str(r.get("decision") or "").upper() == "BET"),
        "settled_distinct_games": len({r.get("game_id") for r in settled if r.get("game_id")}),
        "settled_distinct_tickers": len({r.get("ticker") for r in settled if r.get("ticker")}),
        "status_counts": dict(sorted(statuses.items())),
        "duplicate_ticker_side_signals": duplicate_ticker_side,
    }


def _summary_for_records(records: list[dict], basis: str, min_ranked_n: int) -> dict:
    if basis == "normalized":
        rows = [_normalized_row(r) for r in records if r.get("normalized")]
    elif basis == "ladder_bets":
        rows = [_ladder_row(r, r["ladder"]) for r in records
                if str(r.get("decision") or "").upper() == "BET" and r.get("ladder")]
    else:
        raise ValueError(f"unknown basis {basis!r}")
    return summarize(rows, min_ranked_n=min_ranked_n)


def _group_records(records: list[dict], basis: str, min_ranked_n: int) -> dict:
    if basis == "normalized":
        rows = [_normalized_row(r) for r in records if r.get("normalized")]
    else:
        rows = [_ladder_row(r, r["ladder"]) for r in records
                if str(r.get("decision") or "").upper() == "BET" and r.get("ladder")]
    return {
        "by_strategy": rank_groups(rows, lambda r: r["strategy_id"], "strategy_id", min_ranked_n=min_ranked_n),
        "by_category": rank_groups(rows, lambda r: r["category"], "category", min_ranked_n=min_ranked_n),
        "by_league": rank_groups(rows, lambda r: r["league"], "league", min_ranked_n=min_ranked_n),
        "by_market": rank_groups(rows, lambda r: r["ticker"], "market", min_ranked_n=min_ranked_n),
        "by_game": rank_groups(rows, lambda r: r["game_id"], "game", min_ranked_n=min_ranked_n),
        "by_execution_date": rank_groups(rows, lambda r: r.get("execution_date"), "execution_date", min_ranked_n=min_ranked_n),
        "by_execution_hour_utc": rank_groups(rows, lambda r: r.get("execution_hour_utc"), "execution_hour_utc", min_ranked_n=min_ranked_n),
        "by_gates_passed": rank_groups(rows, lambda r: f"{r['gates_passed']}/{r['gates_total']}", "gates", min_ranked_n=min_ranked_n),
        "by_decision": rank_groups(rows, lambda r: r["decision"] or "UNKNOWN", "decision", min_ranked_n=min_ranked_n),
    }


def _result_hash(payload: dict) -> str:
    # Deliberately exclude generated_at, paths, and the reproduce command.
    # Thus the same database + method spec produces the same results hash even
    # when a report is regenerated at a different time or in another checkout.
    keys = (
        "analysis_version", "method_spec_sha256", "method", "input_hashes", "config", "coverage", "summaries",
        "signal_ranking", "rankings", "gate_sweep", "configuration_grid", "actual_demo",
        "warnings",
    )
    return _hash_value({k: payload.get(k) for k in keys})


def analyze_db(
    db_path: str | Path = DEFAULT_DB,
    *,
    spec_path: str | Path = DEFAULT_SPEC,
    sources: tuple[str, ...] | None = None,
    fee_rate: float | None = None,
    min_ranked_n: int | None = None,
    population: str | None = None,
    dedup: str | None = None,
    include_grid: bool | None = None,
    generated_at: str | None = None,
    finals_db_path: str | Path | None = None,
    bankroll_usd: float | None = None,
    unit_fraction: float | None = None,
    expect_db_sha256: str | None = None,
    reproduce_command: str | None = None,
) -> dict:
    """Analyze a SQLite DB without modifying it or contacting Kalshi."""
    db_path = Path(db_path)
    spec_path = Path(spec_path)
    spec, spec_sha, spec_warnings = _load_spec(spec_path)
    if sources is None:
        sources = tuple(_spec_value(spec, "settlement", "default_sources", default=["resolutions"]))
    sources = tuple(sources)
    if not sources or any(s not in {"resolutions", "finals"} for s in sources):
        raise ValueError("sources must be a non-empty combination of resolutions and finals")
    if "resolutions" not in sources:
        raise ValueError("resolutions must be the primary settlement source")
    fee_rate = float(_spec_value(spec, "fee", "rate", default=DEFAULT_FEE_RATE) if fee_rate is None else fee_rate)
    if not math.isfinite(fee_rate) or fee_rate < 0:
        raise ValueError("fee_rate must be finite and non-negative")
    min_ranked_n = int(_spec_value(spec, "ranking", "min_ranked_n", default=DEFAULT_MIN_RANKED_N)
                       if min_ranked_n is None else min_ranked_n)
    population = population or _spec_value(spec, "ranking", "default_population", default="all")
    dedup = dedup or _spec_value(spec, "ranking", "default_dedup", default="ticker_side")
    if population not in {"all", "bets", "rejected"}:
        raise ValueError("population must be all, bets, or rejected")
    if dedup not in {"none", "ticker", "ticker_side"}:
        raise ValueError("dedup must be none, ticker, or ticker_side")
    if min_ranked_n < 1:
        raise ValueError("min_ranked_n must be >= 1")
    grid_spec = _spec_value(spec, "gate_analysis", "configuration_grid", default={})
    if include_grid is None:
        include_grid = bool(grid_spec.get("enabled", True))
    expected_grid_count = int(grid_spec.get("count", GRID_COUNT))
    grid_alpha = float(grid_spec.get("bonferroni_alpha", 0.05 / GRID_COUNT))
    required_passes = [int(k) for k in _spec_value(
        spec, "gate_analysis", "required_pass_thresholds", default=list(range(11)),
    )]
    hard_gate_names = tuple(_spec_value(
        spec, "gate_analysis", "hard_gate_variant", default=["provenance", "risk_limits"],
    ))
    gate_alpha = float(_spec_value(spec, "gate_analysis", "bonferroni_alpha", default=0.05 / 22))
    if not required_passes or any(k < 0 for k in required_passes):
        raise ValueError("required_pass_thresholds must contain non-negative integers")
    if not hard_gate_names:
        raise ValueError("hard_gate_variant must name at least one gate")
    if not 0 < gate_alpha < 1 or not 0 < grid_alpha < 1:
        raise ValueError("Bonferroni alpha values must be between 0 and 1")

    db_sha = _file_sha256(db_path)
    if expect_db_sha256 and db_sha != expect_db_sha256:
        raise ValueError(f"database hash mismatch: {db_sha} != {expect_db_sha256}")
    if not db_path.exists():
        raise FileNotFoundError(db_path)
    base_kwargs = {"fee_rate": fee_rate}
    ladder_spec = _spec_value(spec, "ladder_replay", default={})
    base_kwargs["bankroll_usd"] = float(
        bankroll_usd if bankroll_usd is not None
        else ladder_spec.get("default_bankroll_usd", 1000.0)
    )
    base_kwargs["unit_fraction"] = float(
        unit_fraction if unit_fraction is not None
        else ladder_spec.get("default_unit_fraction", 0.01)
    )
    base_kwargs["max_units_per_trade"] = float(ladder_spec.get("maximum_units_per_trade", 1.0))
    if base_kwargs["bankroll_usd"] <= 0 or not 0 < base_kwargs["unit_fraction"] <= 1:
        raise ValueError("bankroll must be positive and unit_fraction must be in (0, 1]")
    if not 0 < base_kwargs["max_units_per_trade"] <= 1:
        raise ValueError("maximum_units_per_trade must be in (0, 1]")
    base = Config(**base_kwargs)

    # mode=ro is intentional: analysis must never migrate or repair the DB.
    conn = sqlite3.connect(f"file:{db_path.as_posix()}?mode=ro", uri=True)
    try:
        inputs = _load_inputs(conn)
        finals_path = Path(finals_db_path) if finals_db_path else None
        if "finals" in sources and finals_path is None:
            candidate = ROOT / "data" / "savehumanity.sqlite3"
            finals_path = candidate if candidate.exists() else None
        ctx = build_settlement_index(
            conn, finals_db_path=finals_path if "finals" in sources else None,
            want_finals="finals" in sources,
        )
        records = _prepare_signals(inputs["signals"], ctx, sources, base, require_evidence=True)
        actual = analyze_trades(inputs["raw_trades"], records, ctx, sources, base, min_ranked_n=min_ranked_n)
    finally:
        conn.close()

    flat, ranked = _rank_signals(records, population=population, dedup=dedup)
    coverage = _coverage(records)
    # Duplicate metadata is added by _rank_signals after coverage in some
    # callers; recompute it here so the payload is internally consistent.
    coverage = _coverage(records)
    settled_records = [r for r in records if r.get("settlement_status") == "settled" and r.get("normalized")]
    summaries = {
        "all_settled_normalized": _summary_for_records(settled_records, "normalized", min_ranked_n),
        "emitted_bets_ladder": _summary_for_records(records, "ladder_bets", min_ranked_n),
        "ranking_population_normalized": summarize(
            [_normalized_row(r) for r in settled_records
             if any(x["signal_id"] == _row_id(r) for x in ranked)],
            min_ranked_n=min_ranked_n,
        ),
    }
    rankings = {
        "normalized_all_settled": _group_records(settled_records, "normalized", min_ranked_n),
        "ladder_emitted_bets": _group_records(records, "ladder", min_ranked_n),
    }
    sweep = gate_sweep(
        records, min_ranked_n=min_ranked_n, required_passes=required_passes,
        hard_gates=hard_gate_names, bonferroni_alpha=gate_alpha,
    )
    grid = configuration_grid(
        records, base, min_ranked_n=min_ranked_n,
        expected_count=expected_grid_count, bonferroni_alpha=grid_alpha,
    ) if include_grid else []

    warnings = list(spec_warnings)
    if coverage["settled_distinct_games"] < min_ranked_n:
        warnings.append(
            f"Only {coverage['settled_distinct_games']} distinct settled games; grouped rankings are provisional, not evidence of a durable edge."
        )
    if coverage["duplicate_ticker_side_signals"]:
        if dedup == "none":
            warnings.append(
                f"{coverage['duplicate_ticker_side_signals']} repeat ticker/side emissions are retained in the ranking; use --dedup ticker_side for a de-duplicated sensitivity ranking."
            )
        else:
            warnings.append(
                f"{coverage['duplicate_ticker_side_signals']} repeat ticker/side emissions are retained in audit and aggregate replay but excluded from the best-signal table by --dedup {dedup}."
            )
    if actual["open_trades"]:
        warnings.append(f"{len(actual['open_trades'])} demo trades remain open/resting/executed and are excluded from recorded ROI; open_exposure_usd is entry cost, not current mark-to-market exposure.")
    if actual.get("synthetic_excluded_trades"):
        warnings.append(f"{len(actual['synthetic_excluded_trades'])} synthetic demo trades were excluded from every performance aggregate.")
    if actual.get("audit_only_trades"):
        warnings.append(f"{len(actual['audit_only_trades'])} closed/settled demo rows lacked valid recorded PnL and remain audit-only.")
    if "finals" in sources:
        warnings.append("Optional finals fallback is enabled; inspect each row's settlement_source and evidence timestamp.")
    if actual["recorded_summary"]["n"] < min_ranked_n:
        warnings.append("Recorded closed-trade sample is below the ranked threshold; do not promote strategies from it.")
    warnings.append("Fee rate is an assumption (0.07 * price * (1-price) per contract by default), not a verified live fee receipt.")

    config = {
        "fee_rate": fee_rate,
        "fee_formula": "contracts * fee_rate * entry_price * (1-entry_price)",
        "price_semantics": "signals.price_usd is the price paid for the selected YES/NO side",
        "settlement_sources": list(sources),
        "require_evidence_timestamp": True,
        "exclude_synthetic": True,
        "exclude_lookahead": True,
        "signal_rank_metric": "normalized_one_contract_net_roi_on_cost",
        "group_rank_metric": "cost_weighted_net_roi_on_cost",
        "ladder": "canonical confidence_tier_units + order_plan; emitted BET rows only for ladder summary",
        "population": population,
        "dedup": dedup,
        "min_ranked_n": min_ranked_n,
        "include_grid": bool(include_grid),
        "grid_count": expected_grid_count if include_grid else 0,
        "grid_bonferroni_alpha": grid_alpha if include_grid else None,
        "gate_required_passes": required_passes,
        "gate_hard_gates": list(hard_gate_names),
        "gate_bonferroni_alpha": gate_alpha,
        "walk_forward": "common signal-time median within each comparison family; diagnostic only, not out-of-sample validation",
        "statistical_significance": "game-clustered cost-weighted net ROI when game links exist; otherwise exploratory row-level test only",
        "bankroll_usd": base.bankroll_usd,
        "unit_fraction": base.unit_fraction,
        "unit_usd": base.unit_usd,
        "max_units_per_trade": base.max_units_per_trade,
    }
    payload = {
        "analysis_version": ANALYSIS_VERSION,
        "generated_at": _generated_at(generated_at),
        "method_spec_sha256": spec_sha,
        "method_spec": {"path": _display_path(spec_path), "sha256": spec_sha, "id": spec.get("spec_id")},
        "database": {"path": _display_path(db_path), "sha256": db_sha},
        "finals_database": {"path": _display_path(finals_path), "sha256": _file_sha256(finals_path) if "finals" in sources else None},
        "input_hashes": _input_hashes(inputs),
        "config": config,
        "coverage": coverage,
        "summaries": summaries,
        "signal_ranking": ranked,
        "signals": flat,
        "rankings": rankings,
        "gate_sweep": sweep,
        "configuration_grid": grid,
        "actual_demo": actual,
        "warnings": warnings,
        "reproduce_command": reproduce_command,
        "method": {
            "roi": "(payout - entry_cost - fees) / entry_cost",
            "normalized_signal": "one contract at the stored selected-side entry price",
            "recorded": "trades.pnl_usd / (contracts * price_usd), only closed/settled rows with PnL",
            "replay": "counterfactual hold-to-resolution at stored entry; never actual account PnL",
            "ranking": "net ROI descending; RANKED requires the configured row and distinct-game sample thresholds",
            "statistics": "Descriptive Wilson win-rate interval; primary t-test uses game-clustered cost-weighted net ROI when game links exist, with signal-level test retained for audit; walk-forward halves are diagnostics", 
        },
    }
    payload["results_sha256"] = _result_hash(payload)
    return payload


def _signal_table(rows: list[dict], limit: int = 25) -> list[str]:
    lines = [
        "| Rank | Signal | Ticker | Side | Decision | Strategy | Gates | Entry | Result | Net PnL $ | Net ROI | Evidence |",
        "|---:|---:|---|:---:|:---:|---|:---:|---:|:---:|---:|---:|---|",
    ]
    if not rows:
        lines.append("| — | no settled signals in this population | — | — | — | — | — | — | — | — | — | — |")
    for row in rows[:limit]:
        lines.append(
            f"| {row.get('rank') or '—'} | {row.get('signal_id')} | `{_md(row.get('ticker'))}` | "
            f"{row.get('side')} | {row.get('decision')} | `{_md(row.get('strategy_id'))}` | "
            f"{row.get('gates_passed')}/{row.get('gates_total')} | ${_as_float(row.get('entry_price_usd')) or 0:.2f} | "
            f"{'WIN' if row.get('won') else 'LOSS'} | {_money(row.get('net_pnl_usd'))} | "
            f"{_pct(row.get('roi_net'))} | {_md(row.get('settlement_source'))} |"
        )
    return lines


def _group_table(rows: list[dict], key: str, limit: int = 15) -> list[str]:
    lines = [
        f"| Rank | {key} | Status | n | Games | Win rate | Net PnL $ | Net ROI | Max DD $ | p (game-clustered) |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    if not rows:
        lines.append(f"| — | no settled rows | — | 0 | 0 | — | — | — | — | — |")
    for row in rows[:limit]:
        lines.append(
            f"| {row.get('rank')} | `{_md(row.get(key))}` | {row.get('status')} | {row.get('n')} | "
            f"{row.get('n_distinct_games', 0)} | {_pct(row.get('win_rate'), 1)} | "
            f"{_money(row.get('total_net_pnl_usd'))} | {_pct(row.get('roi_net'))} | "
            f"{_money(row.get('max_drawdown_usd'))} | {row.get('p_value') if row.get('p_value') is not None else '—'} |"
        )
    return lines


def render_markdown(payload: dict) -> str:
    """Render the short human report; full detail stays in JSON and CSV."""
    generated = payload["generated_at"]
    db = payload["database"]
    config = payload["config"]
    coverage = payload["coverage"]
    summaries = payload["summaries"]
    actual = payload["actual_demo"]
    recorded = actual["recorded_summary"]
    ladder = summaries["emitted_bets_ladder"]
    normalized = summaries["all_settled_normalized"]
    lines = [
        "# ROI ANALYSIS — Kalshi DEMO (reproducible)",
        "",
        f"_Generated {generated} · method `{payload['method_spec']['id']}` sha256 `{payload['method_spec']['sha256'][:16]}…` · results sha256 `{payload['results_sha256'][:16]}…`_",
        "",
        "> **DEMO / RESEARCH ONLY.** This command reads a SQLite snapshot and never places orders. "
        "Recorded closed-trade ROI, counterfactual signal replay, and model-implied EV are different quantities and are not added together.",
        "",
        "## Bottom line",
        "",
        f"- **Recorded demo trades:** {recorded['n']} closed/settled rows, net/recorded PnL {_money(recorded['total_net_pnl_usd'])}, "
        f"ROI {_pct(recorded['roi_net'])} on {_money(recorded['cost_usd'], signed=False)} cost. "
        f"{len(actual['open_trades'])} other positions are open/resting/executed and are not counted as results.",
        f"- **Emitted BET signal replay:** {ladder['n']} settled BET signals using the canonical 1-unit ladder; "
        f"net PnL {_money(ladder['total_net_pnl_usd'])}, ROI {_pct(ladder['roi_net'])}. This is counterfactual research, not a second account balance.",
        f"- **All settled signals, normalized:** {normalized['n']} signals across {coverage['settled_distinct_games']} distinct games; "
        f"net ROI {_pct(normalized['roi_net'])} using one contract per signal. Use the ranking below as a diagnostic, not proof of edge.",
        f"- **Coverage:** {coverage['signals_total']} signals; {coverage['settled_signals']} settled with a usable resolution; "
        f"{coverage['status_counts'].get('seed_excluded', 0)} synthetic/seed signals excluded.",
        "",
        "## ROI in one minute",
        "",
        "For one contract, `cost = entry price`, `payout = $1` if the selected side wins and `$0` otherwise. "
        "The report shows both gross and net results; net subtracts the assumed fee `fee_rate × price × (1 − price)` per contract. "
        "**ROI = (payout − cost − fees) / cost.** A losing trade therefore has ROI below −100% after fees.",
        "",
        "The signal table ranks **one-contract net ROI** so a large position cannot look like a better signal. "
        "The emitted-BET summary separately uses the repository's canonical 1-unit ladder. "
        "`RANKED` requires at least "
        f"{config['min_ranked_n']} settled rows **and** {config['min_ranked_n']} distinct linked games when game links exist; "
        "smaller or repeated-game groups remain `PROVISIONAL` even when their ROI is high.",
        "",
        "## Reproduce this exact snapshot",
        "",
        "```bash",
        payload.get("reproduce_command") or "python -m savehumanity.roi_analysis",
        "```",
        "",
        f"- Database: `{db['path']}` · SHA-256 `{db['sha256']}`",
        f"- Input row hashes: `{json.dumps(payload['input_hashes'], sort_keys=True)}`",
        f"- Fee assumption: `{config['fee_rate']}` · sources: `{', '.join(config['settlement_sources'])}` · "
        f"population: `{config['population']}` · dedup: `{config['dedup']}`",
        "- The results hash excludes wall-clock time and output paths. To reproduce byte-for-byte, also pin `--generated-at` and the same DB/spec files.",
        "",
        "## Best settled signals by ROI",
        "",
        f"Population: **{config['population']}**; ranking basis: **one-contract net ROI after assumed fees**. "
        "A single winning signal is not a strategy. The complete audit list, including unresolved and duplicate-excluded rows, is in the CSV/JSON.",
        "",
        *_signal_table(payload["signal_ranking"]),
        "",
        "## Strategy ranking — normalized signal replay",
        "",
        *_group_table(payload["rankings"]["normalized_all_settled"]["by_strategy"], "strategy_id"),
        "",
        "## Emitted BET ladder by strategy",
        "",
        *_group_table(payload["rankings"]["ladder_emitted_bets"]["by_strategy"], "strategy_id"),
        "",
        "## Performance by sport, market, execution timing, and gates",
        "",
        "### League / sport (normalized signal replay)",
        "",
        *_group_table(payload["rankings"]["normalized_all_settled"]["by_league"], "league"),
        "",
        "### Category (normalized signal replay)",
        "",
        *_group_table(payload["rankings"]["normalized_all_settled"]["by_category"], "category"),
        "",
        "### Market / ticker (normalized signal replay)",
        "",
        *_group_table(payload["rankings"]["normalized_all_settled"]["by_market"], "market"),
        "",
        "### UTC entry date (normalized signal replay)",
        "",
        *_group_table(payload["rankings"]["normalized_all_settled"]["by_execution_date"], "execution_date"),
        "",
        "### Gates passed (normalized signal replay)",
        "",
        *_group_table(payload["rankings"]["normalized_all_settled"]["by_gates_passed"], "gates"),
        "",
        "## Validation-gate threshold sweep",
        "",
        "Each row reuses the same settled signals and one common signal-time median. `k>=n` requires at least n passed gates; the hard-gate variant additionally requires PROVENANCE and RISK_LIMITS. "
        "These are counterfactual normalized ROIs, not new trades; p-values use game-clustered ROI when game links exist.",
        "",
        "| Config | n | Games | Status | Win rate | Net PnL $ | Net ROI | Stable | Bonferroni sig |",
        "|---|---:|---:|:---:|---:|---:|---:|:---:|:---:|",
    ]
    for row in payload["gate_sweep"]:
        lines.append(
            f"| {row['config']} | {row['n']} | {row['n_distinct_games']} | {row['status']} | {_pct(row['win_rate'], 1)} | {_money(row['total_net_pnl_usd'])} | "
            f"{_pct(row['roi_net'])} | {'YES' if row['stable'] else 'no'} | {'YES' if row['significant_bonferroni'] else 'no'} |"
        )
    lines += [
        "",
        "## Frozen gate-configuration grid",
        "",
        f"The existing 144-configuration grid is replayed with realized resolutions and the canonical ladder. "
        f"Rows shown: {min(20, len(payload['configuration_grid']))} of {len(payload['configuration_grid'])}. "
        "STABLE requires positive net PnL in both signal-time halves with at least three rows per half; it is only a diagnostic, not out-of-sample validation or a deployment approval. "
        "All configurations use one common median within this grid; Bonferroni significance is calculated across 144 tests.",
        "",
        "| Rank | Config | n | Games | Status | Net PnL $ | Net ROI | Max DD $ | Stable | p (game-clustered) | Sig |",
        "|---:|---|---:|---:|:---:|---:|---:|---:|:---:|:---:|:---:|",
    ]
    if not payload["configuration_grid"]:
        lines.append("| — | grid disabled or no configurations | 0 | 0 | PROVISIONAL | — | — | — | no | — | no |")
    for row in payload["configuration_grid"][:20]:
        lines.append(
            f"| {row['rank']} | `{_md(row['config'])}` | {row['n']} | {row['n_distinct_games']} | {row['status']} | {_money(row['total_net_pnl_usd'])} | "
            f"{_pct(row['roi_net'])} | {_money(row['max_drawdown_usd'])} | {'YES' if row['stable'] else 'no'} | "
            f"{row['p_value'] if row['p_value'] is not None else '—'} | {'YES' if row['significant_bonferroni'] else 'no'} |"
        )
    lines += [
        "",
        "## Actual DEMO trades and hold-to-settlement replay",
        "",
        "These are separate views. Recorded ROI uses stored closed-trade PnL; the replay below assumes every listed position was held to a verified resolution and is not an account result.",
        "",
        "| View | n | Entry cost $ | Net PnL $ | ROI | Status | p | Basis |",
        "|---|---:|---:|---:|---:|:---:|---:|---|",
        f"| Recorded closed/settled | {recorded['n']} | {_money(recorded['cost_usd'], signed=False)} | {_money(recorded['total_net_pnl_usd'])} | {_pct(recorded['roi_net'])} | {recorded['status']} | {recorded['p_value'] if recorded['p_value'] is not None else '—'} | stored `trades.pnl_usd` |",
        f"| Counterfactual hold-to-settlement | {actual['resolution_replay_summary']['n']} | {_money(actual['resolution_replay_summary']['cost_usd'], signed=False)} | {_money(actual['resolution_replay_summary']['total_net_pnl_usd'])} | {_pct(actual['resolution_replay_summary']['roi_net'])} | {actual['resolution_replay_summary']['status']} | {actual['resolution_replay_summary']['p_value'] if actual['resolution_replay_summary']['p_value'] is not None else '—'} | assumed fees; not recorded exits |",
        f"",
        f"Open/resting/executed positions: {len(actual['open_trades'])}; entry cost {_money(actual['open_exposure_usd'], signed=False)} (not current mark-to-market exposure). Synthetic exclusions: {len(actual.get('synthetic_excluded_trades', []))}; closed rows lacking valid recorded PnL: {len(actual.get('audit_only_trades', []))}.",
        "",
        "## Recorded demo-trade detail",
        "",
        "Recorded PnL is read from `trades.pnl_usd`; this report does not recompute or double-subtract its fees. "
        "The optional hold-to-settlement table below is counterfactual and is never substituted for a recorded exit.",
        "",
        "| Trade | Ticker | Strategy | Status | Contracts @ entry | Recorded PnL $ | Recorded ROI | Hold-to-settlement net $ |",
        "|---:|---|---|---|---:|---:|---:|---:|",
    ]
    replay_by_id = {r["trade_id"]: r for r in actual["resolution_replay_trades"]}
    all_trade_rows = actual["recorded_trades"] + actual["open_trades"] + actual.get("audit_only_trades", [])
    if not all_trade_rows:
        lines.append("| — | no demo trades | — | — | — | — | — | — |")
    for row in all_trade_rows:
        replay = replay_by_id.get(row["trade_id"])
        lines.append(
            f"| {row['trade_id']} | `{_md(row['ticker'])}` | `{_md(row['strategy_id'])}` | {row['status']} | "
            f"{row['contracts']} @ ${_as_float(row['entry_price_usd']) or 0:.2f} | "
            f"{_money(row.get('net_pnl_usd'))} | {_pct(row.get('roi_net'))} | "
            f"{_money(replay.get('net_pnl_usd')) if replay else 'unresolved'} |"
        )
    lines += [
        "",
        "## Audit notes and limitations",
        "",
    ]
    lines.extend(f"- {warning}" for warning in payload["warnings"])
    lines += [
        "- Signals can repeat across cycles and both legs of a game. Distinct-game counts are shown because signal-level n can overstate independent evidence.",
        "- A t-test or Bonferroni flag does not make a small, repeatedly sampled backtest out-of-sample. New frozen signals and live DEMO settlements remain the decisive test.",
        "- Optional finals fallback, when enabled, is identified per row by `settlement_source`; the default uses exchange resolutions only.",
        "",
        "_Full machine-readable results: `data/roi_analysis.json`. Full signal audit/ranking: `data/roi_signal_ranking.csv`. Optional immutable run history: `data/roi_analysis_history.jsonl`._",
        "",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Output and CLI
# ---------------------------------------------------------------------------


CSV_FIELDS = [
    "rank", "ranking_included", "exclusion_reason", "duplicate_of_signal_id",
    "signal_id", "signal_ts", "execution_date", "execution_hour_utc", "ticker", "game_id", "source", "strategy_id", "category", "league", "side",
    "decision", "model_prob", "market_prob", "ev_per_contract", "disagreement", "entry_price_usd", "units_stored",
    "gates_passed", "gates_total", "failed_gates", "settlement_status",
    "settlement_source", "evidence_ts", "outcome_yes", "won", "contracts",
    "cost_usd", "payout_usd", "gross_pnl_usd", "fee_usd", "net_pnl_usd",
    "roi_gross", "roi_net", "roi_gross_pct", "roi_net_pct", "ladder_contracts",
    "ladder_units", "ladder_tier", "ladder_entry_price_usd", "ladder_cost_usd",
    "ladder_gross_pnl_usd", "ladder_fee_usd", "ladder_net_pnl_usd", "ladder_roi_net",
]


def write_outputs(payload: dict, *, out_md: str | Path, out_json: str | Path, out_csv: str | Path) -> dict:
    """Write deterministic JSON/CSV and the human Markdown report."""
    written = {}
    if out_md:
        path = Path(out_md)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(render_markdown(payload), encoding="utf-8")
        written["markdown"] = str(path)
    if out_json:
        path = Path(out_json)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")
        written["json"] = str(path)
    if out_csv:
        path = Path(out_csv)
        path.parent.mkdir(parents=True, exist_ok=True)
        rows = sorted(payload["signals"], key=lambda r: (
            r.get("rank") is None, r.get("rank") or 0, _row_id(r),
        ))
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=CSV_FIELDS, extrasaction="ignore")
            writer.writeheader()
            for row in rows:
                writer.writerow({k: row.get(k) for k in CSV_FIELDS})
        written["csv"] = str(path)
    return written


def append_history(payload: dict, written: dict, history_path: str | Path) -> dict | None:
    """Append one immutable, hash-linked ROI snapshot to a JSONL ledger.

    The entry ID makes an exact repeated run idempotent.  This is research
    history only; it never writes to the SQLite database or an order endpoint.
    """
    path = Path(history_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    output_hashes = {
        key: {"path": _display_path(value), "sha256": _file_sha256(value)}
        for key, value in written.items()
    }
    leaderboard = {
        "normalized_signal_by_strategy": payload["rankings"]["normalized_all_settled"]["by_strategy"],
        "emitted_bet_ladder_by_strategy": payload["rankings"]["ladder_emitted_bets"]["by_strategy"],
        "recorded_demo_by_strategy": payload["actual_demo"]["recorded_by_strategy"],
    }
    snapshot_identity = {
        "generated_at": payload["generated_at"],
        "db_sha256": payload["database"]["sha256"],
        "method_spec_sha256": payload["method_spec_sha256"],
        "results_sha256": payload["results_sha256"],
    }
    output_identity = {key: value["sha256"] for key, value in output_hashes.items()}
    # Include output bytes in the ID: a rendering-only change must not be
    # silently hidden behind an unchanged database/result hash.  Paths are
    # excluded so identical content in another checkout has the same identity.
    identity = {**snapshot_identity, "output_sha256": output_identity}
    entry = {
        "entry_id": _hash_value(identity),
        **identity,
        "analysis_version": payload["analysis_version"],
        "coverage": payload["coverage"],
        "recorded_summary": payload["actual_demo"]["recorded_summary"],
        "emitted_bet_ladder_summary": payload["summaries"]["emitted_bets_ladder"],
        "normalized_signal_summary": payload["summaries"]["all_settled_normalized"],
        "strategy_leaderboard": leaderboard,
        "top_signals": [
            {k: row.get(k) for k in ("rank", "signal_id", "ticker", "decision", "roi_net", "net_pnl_usd")}
            for row in payload["signal_ranking"][:10]
        ],
        "outputs": output_hashes,
    }
    existing = []
    if path.exists():
        for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                existing.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"invalid JSONL history at {path}:{line_number}") from exc
    for row in existing:
        if row.get("entry_id") == entry["entry_id"]:
            return None
        # Compatibility with the first local ledger version, whose ID did not
        # include output hashes.  Compare content hashes, not machine paths.
        old_outputs = {
            key: value.get("sha256") for key, value in (row.get("outputs") or {}).items()
        }
        if all(row.get(key) == value for key, value in snapshot_identity.items()) \
                and old_outputs == output_identity:
            return None
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, sort_keys=True, default=str) + "\n")
    return entry


def _parse_sources(value: str) -> tuple[str, ...]:
    if value == "resolutions":
        return ("resolutions",)
    if value == "resolutions+finals":
        return ("resolutions", "finals")
    raise argparse.ArgumentTypeError("choose resolutions or resolutions+finals")


def _spec_output_path(spec: dict, key: str, default: Path) -> Path:
    value = _spec_value(spec, "outputs", key)
    if value is None:
        return default
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--spec", default=str(DEFAULT_SPEC))
    ap.add_argument("--out-md", default=None)
    ap.add_argument("--out-json", default=None)
    ap.add_argument("--out-csv", default=None)
    ap.add_argument("--sources", type=_parse_sources, default=None,
                    help="resolutions (default) or resolutions+finals")
    ap.add_argument("--finals-db", default=None)
    ap.add_argument("--fee-rate", type=float, default=None)
    ap.add_argument("--min-ranked-n", type=int, default=None)
    ap.add_argument("--population", choices=["all", "bets", "rejected"], default=None)
    ap.add_argument("--dedup", choices=["none", "ticker", "ticker_side"], default=None)
    ap.add_argument("--bankroll-usd", type=float, default=None)
    ap.add_argument("--unit-fraction", type=float, default=None)
    ap.add_argument("--generated-at", default=None,
                    help="ISO timestamp or epoch; pin it for byte-for-byte reproduction")
    ap.add_argument("--expect-db-sha256", default=None)
    ap.add_argument("--history", default=None,
                    help="optional JSONL research-history ledger; not written by default")
    ap.add_argument("--no-grid", dest="include_grid", action="store_false", default=None)
    ap.add_argument("--grid", dest="include_grid", action="store_true")
    args = ap.parse_args(argv)
    # Output defaults come from the same frozen spec used for analysis.  CLI
    # paths remain ordinary cwd-relative paths when explicitly supplied.
    output_spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    out_md = args.out_md if args.out_md is not None else _spec_output_path(
        output_spec, "markdown", DEFAULT_OUT_MD,
    )
    out_json = args.out_json if args.out_json is not None else _spec_output_path(
        output_spec, "json", DEFAULT_OUT_JSON,
    )
    out_csv = args.out_csv if args.out_csv is not None else _spec_output_path(
        output_spec, "csv", DEFAULT_OUT_CSV,
    )
    # Only non-secret CLI arguments are included in the audit command.  When
    # main() is called by Python's module runner, argv is None; use sys.argv so
    # the report still contains an exact reproduction command.
    actual_argv = list(argv) if argv is not None else list(sys.argv[1:])
    command = shlex.join(["python", "-m", "savehumanity.roi_analysis", *actual_argv])
    payload = analyze_db(
        args.db, spec_path=args.spec, sources=args.sources, fee_rate=args.fee_rate,
        min_ranked_n=args.min_ranked_n, population=args.population, dedup=args.dedup,
        include_grid=args.include_grid, generated_at=args.generated_at,
        finals_db_path=args.finals_db, bankroll_usd=args.bankroll_usd,
        unit_fraction=args.unit_fraction, expect_db_sha256=args.expect_db_sha256,
        reproduce_command=command,
    )
    written = write_outputs(payload, out_md=out_md, out_json=out_json, out_csv=out_csv)
    history_entry = append_history(payload, written, args.history) if args.history else None
    print(json.dumps({
        "results_sha256": payload["results_sha256"],
        "history_entry_id": history_entry["entry_id"] if history_entry else None,
        "db_sha256": payload["database"]["sha256"],
        "signals": payload["coverage"]["signals_total"],
        "settled_signals": payload["coverage"]["settled_signals"],
        "recorded_closed_trades": payload["actual_demo"]["recorded_summary"]["n"],
        "outputs": written,
    }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

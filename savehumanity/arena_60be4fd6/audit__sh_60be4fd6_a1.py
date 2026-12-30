"""Read-only execution and research-integrity audit (session 60be4fd6).

The canonical pipeline owns writes.  This module owns no writes to the source
 database: it accepts an existing connection and only SELECTs.  The CLI opens
SQLite with ``mode=ro`` and ``PRAGMA query_only=ON`` and verifies the source
file hash before and after the audit.

A local ``resting`` order is not proof of a fill.  Likewise, repeated signal
rows can be legitimate evaluations from different runs; without a run_id they
are a review finding, not automatically duplicate orders.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Use the canonical, read-only gate identity definitions.  No canonical module
# is imported that can place an order or mutate a database.
from savehumanity.validation import EXECUTION_PROFILE_GATES, canonical_gate_key

AUDIT_SCHEMA = "sh-60be4fd6-integrity-v1"
SESSION_ID = "arena/60be4fd6-savehumanity"
OPEN_STATUSES = (
    "pending", "accepted", "open", "resting", "matched", "executed",
    "filled", "placed", "placed_local",
)
# These statuses provide fill evidence in the local recorder.  Other open
# statuses are deliberately treated as unconfirmed until exchange reconciliation.
CONFIRMED_FILL_STATUSES = {"executed", "filled"}
REALIZED_STATUSES = {"closed", "settled"}
ALLOWED_V2_UNITS = {0.0, 0.25, 0.5, 1.0}
MONTHS = {m: i + 1 for i, m in enumerate(
    ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"))}


def _rows(conn: sqlite3.Connection, sql: str, params=()) -> list[dict]:
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def _one(conn: sqlite3.Connection, sql: str, params=()):
    return conn.execute(sql, params).fetchone()


def _tables(conn: sqlite3.Connection) -> set[str]:
    return {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}


def _float(value, default=None):
    try:
        if value is None:
            return default
        out = float(value)
        return out if math.isfinite(out) else default
    except (TypeError, ValueError):
        return default


def _iso(epoch) -> str | None:
    value = _float(epoch)
    if value is None:
        return None
    try:
        return datetime.fromtimestamp(value, timezone.utc).isoformat().replace("+00:00", "Z")
    except (ValueError, OverflowError, OSError):
        return None


def _parse_datetime(value) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        try:
            return datetime.fromtimestamp(float(value), timezone.utc)
        except (ValueError, OverflowError, OSError):
            return None
    text = str(value).strip()
    if not text:
        return None
    # Numeric epoch strings are also accepted for imported fixtures.
    try:
        if re.fullmatch(r"\d+(\.\d+)?", text):
            return datetime.fromtimestamp(float(text), timezone.utc)
    except (ValueError, OverflowError, OSError):
        return None
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc)
    except ValueError:
        return None


def _date(value):
    parsed = _parse_datetime(value)
    if parsed is not None:
        return parsed.date()
    # A bare date is handled by fromisoformat through _parse_datetime, but keep
    # this fallback for imported date-only values with surrounding whitespace.
    try:
        return datetime.strptime(str(value).strip()[:10], "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def _event_ticker_date(ticker: str | None):
    """Parse the date embedded in Kalshi's ``...-26DEC26...`` event ticker."""
    if not ticker:
        return None
    # Team codes may follow the date directly (for example 26DEC26PHILAL),
    # so there is intentionally no trailing delimiter requirement.
    match = re.search(r"-(?P<yy>\d{2})(?P<mon>[A-Za-z]{3})(?P<dd>\d{2})", str(ticker))
    if not match:
        return None
    month = MONTHS.get(match.group("mon").upper())
    if month is None:
        return None
    try:
        return datetime(2000 + int(match.group("yy")), month, int(match.group("dd"))).date()
    except ValueError:
        return None


def _event_date(game: dict | None, market: dict | None, ticker: str | None):
    if game and game.get("date"):
        parsed = _date(game.get("date"))
        if parsed is not None:
            return parsed
    if market and market.get("event_ticker"):
        parsed = _event_ticker_date(market.get("event_ticker"))
        if parsed is not None:
            return parsed
    return _event_ticker_date(ticker)


def _is_v2(strategy_id: str | None) -> bool:
    return "-v2" in str(strategy_id or "").lower()


def _is_market_slate(strategy_id: str | None) -> bool:
    return "market-slate" in str(strategy_id or "").lower() or "market_slate" in str(strategy_id or "").lower()


def _is_synthetic(*values) -> bool:
    """Conservative provenance test used only to exclude fixtures from PnL."""
    for value in values:
        text = str(value or "").upper()
        if not text:
            continue
        if "SEED_SYNTHETIC" in text or "SYNTHETIC" in text or "MOCK_KALSHI" in text:
            return True
        if re.search(r"(^|[-_])SEED([-_]|$)", text) or "-SYN-" in text:
            return True
    return False


def _sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def open_read_only(db_path: str | Path) -> sqlite3.Connection:
    """Open a database without creating, migrating, or writing to it."""
    path = Path(db_path).resolve()
    if not path.exists():
        raise FileNotFoundError(path)
    uri = path.as_uri() + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def _finding(code: str, title: str, severity: str, items: list[dict], impact: str,
             action: str) -> dict:
    return {
        "code": code,
        "title": title,
        "severity": severity,
        "status": "pass" if not items else ("flagged_for_review" if severity != "info" else "review"),
        "count": len(items),
        "items": items,
        "impact": impact,
        "recommended_action": action,
    }


def _hard_gates_for(profile: str | None, strategy_id: str | None) -> set[str]:
    hard = {"provenance", "risk_limits"}
    # The v2 market-slate profile made the edge and agreement checks hard.
    # Historical v1 rows are still checked for the base hard gates, not
    # retrospectively rewritten with v2 rules.
    if profile == "market_slate" and _is_v2(strategy_id) and _is_market_slate(strategy_id):
        hard.update({"edge_vs_market", "edge_ev", "agreement"})
    return hard


def _profile_for_keys(keys: list[str]) -> str | None:
    matches = [name for name, roster in EXECUTION_PROFILE_GATES.items()
               if len(keys) == len(roster) and set(keys) == set(roster)]
    return matches[0] if len(matches) == 1 else None


def _rankings(trades: list[dict]) -> dict:
    realized = [t for t in trades if t["status"] in REALIZED_STATUSES
                and t.get("pnl_usd") is not None and not t["synthetic"]]
    ranked = sorted(realized, key=lambda t: (-float(t["pnl_usd"]), int(t.get("id") or 0)))
    trade_rows = []
    for t in ranked:
        cost = float(t.get("contracts") or 0) * float(t.get("price_usd") or 0)
        pnl = float(t["pnl_usd"])
        trade_rows.append({
            "trade_id": t.get("id"), "ticker": t.get("ticker"),
            "category": t.get("category") or "Other", "status": t.get("status"),
            "outcome": t.get("outcome"), "contracts": t.get("contracts"),
            "entry_price_usd": t.get("price_usd"), "entry_cost_usd": round(cost, 4),
            "realized_pnl_usd": round(pnl, 4),
            "roi_on_entry_cost_pct": round(100 * pnl / cost, 2) if cost else None,
            "small_sample": len(realized) < 5,
        })
    by_category: dict[str, list[dict]] = {}
    for t in realized:
        by_category.setdefault(t.get("category") or "Other", []).append(t)
    category_rows = []
    for category, group in by_category.items():
        cost = sum(float(t.get("contracts") or 0) * float(t.get("price_usd") or 0) for t in group)
        pnl = sum(float(t["pnl_usd"]) for t in group)
        settled = [t for t in group if t["status"] == "settled"]
        wins = sum(1 for t in settled if t.get("outcome") == "win")
        category_rows.append({
            "category": category, "realized_trades": len(group),
            "settled_trades": len(settled), "wins": wins,
            "exited_early": sum(1 for t in group if t["status"] == "closed"),
            "win_rate_settled": round(wins / len(settled), 4) if settled else None,
            "entry_cost_usd": round(cost, 4), "realized_pnl_usd": round(pnl, 4),
            "roi_on_entry_cost_pct": round(100 * pnl / cost, 2) if cost else None,
            "reliable": len(group) >= 5,
        })
    category_rows.sort(key=lambda r: (-r["roi_on_entry_cost_pct"] if r["roi_on_entry_cost_pct"] is not None else 0,
                                      r["category"]))
    return {
        "realized_non_synthetic_count": len(realized),
        "trades": trade_rows,
        "event_types": category_rows,
        "warning": ("Descriptive only: fewer than five realized non-synthetic trades; "
                    "do not infer a profitable strategy. Early exits are not settlement wins."
                    if len(realized) < 5 else
                    "Descriptive ranking; use out-of-sample results before promotion."),
    }


def _signal_rankings(signals: list[dict]) -> list[dict]:
    bets = [s for s in signals if s.get("decision") == "BET" and s.get("ev_per_contract") is not None]
    bets.sort(key=lambda s: (-float(s["ev_per_contract"]), int(s.get("id") or 0)))
    return [{
        "signal_id": s.get("id"), "ticker": s.get("ticker"),
        "strategy_id": s.get("strategy_id"), "model_prob": s.get("model_prob"),
        "price_usd": s.get("price_usd"), "ev_per_contract": s.get("ev_per_contract"),
        "units": s.get("units"), "gates_passed": s.get("gates_passed"),
        "simulation_supported": s.get("simulation_supported"),
        "note": "Selection ranking only; not realized profitability",
    } for s in bets[:25]]


def audit_database(conn: sqlite3.Connection, *, now_ts: float | None = None,
                   source_path: str | Path | None = None,
                   source_sha256: str | None = None) -> dict:
    """Audit a SQLite connection using read-only queries only.

    ``now_ts`` is injectable for reproducible tests and historical snapshots.
    No status, PnL, gate, or ledger row is changed by this function.
    """
    # Accept both sqlite3.Row connections and ordinary sqlite3 connections;
    # this changes only the in-memory row factory, never database contents.
    if conn.row_factory is None:
        conn.row_factory = sqlite3.Row
    now_ts = time.time() if now_ts is None else float(now_ts)
    now_dt = datetime.fromtimestamp(now_ts, timezone.utc)
    tables = _tables(conn)
    signal_columns = {r[1] for r in conn.execute("PRAGMA table_info(signals)")} if "signals" in tables else set()
    trades = _rows(conn, "SELECT * FROM trades ORDER BY id") if "trades" in tables else []
    signals = _rows(conn, "SELECT * FROM signals ORDER BY id") if "signals" in tables else []
    gates = _rows(conn, "SELECT * FROM validation_gates ORDER BY id") if "validation_gates" in tables else []
    simulations = _rows(conn, "SELECT * FROM simulations ORDER BY id") if "simulations" in tables else []
    games = _rows(conn, "SELECT * FROM games") if "games" in tables else []
    preregistrations = _rows(conn, "SELECT * FROM preregistrations") if "preregistrations" in tables else []
    ledger_prereg = _rows(conn, "SELECT seq,ts,payload FROM ledger WHERE kind='preregistration' ORDER BY seq") \
        if "ledger" in tables else []

    # Only the columns needed for joins are loaded from the potentially large
    # market table.  Freshness and tick coverage use aggregate queries.
    market_columns = "ticker,event_ticker,game_id,source,category,close_time,retrieved_at"
    markets = _rows(conn, f"SELECT {market_columns} FROM markets") if "markets" in tables else []
    market_by_ticker = {m.get("ticker"): m for m in markets}
    game_by_id = {g.get("game_id"): g for g in games}
    signal_by_id = {s.get("id"): s for s in signals}
    gates_by_signal: dict[int, list[dict]] = {}
    for gate in gates:
        gates_by_signal.setdefault(gate.get("signal_id"), []).append(gate)
    simulation_game_ids = {s.get("game_id") for s in simulations}

    # Enrich signals with gate/profile/simulation/provenance evidence.
    signal_views: list[dict] = []
    gate_structure_items = []
    gate_decision_items = []
    stake_items = []
    legacy_stake_items = []
    duplicate_groups: dict[tuple, list[dict]] = {}
    for signal in signals:
        sid = signal.get("id")
        signal_gates = gates_by_signal.get(sid, [])
        keys = [canonical_gate_key(g.get("gate_name")) for g in signal_gates]
        profile = _profile_for_keys(keys)
        duplicates = sorted({k for k in keys if keys.count(k) > 1})
        invalid_flags = [g.get("id") for g in signal_gates if g.get("passed") not in (0, 1)]
        passed = sum(1 for g in signal_gates if g.get("passed") == 1)
        structure_ok = (len(signal_gates) == 10 and len(set(keys)) == 10
                        and profile is not None and not duplicates and not invalid_flags)
        if not structure_ok:
            gate_structure_items.append({
                "signal_id": sid, "strategy_id": signal.get("strategy_id"),
                "gate_rows": len(signal_gates), "profile": profile,
                "duplicate_gate_keys": duplicates, "invalid_pass_flag_rows": invalid_flags,
            })
        hard = _hard_gates_for(profile, signal.get("strategy_id"))
        hard_failed = sorted(k for k in hard if k not in keys or
                             not any(canonical_gate_key(g.get("gate_name")) == k and g.get("passed") == 1
                                     for g in signal_gates))
        decision = signal.get("decision")
        if decision == "BET" and (not structure_ok or passed < 8 or hard_failed):
            gate_decision_items.append({
                "signal_id": sid, "ticker": signal.get("ticker"),
                "strategy_id": signal.get("strategy_id"), "gates_passed": passed,
                "profile": profile, "failed_hard_gates": hard_failed,
                "reason": "BET requires a complete profile, >=8/10, and all applicable hard gates",
            })
        elif decision == "REJECT" and structure_ok and passed >= 8 and not hard_failed:
            gate_decision_items.append({
                "signal_id": sid, "ticker": signal.get("ticker"),
                "strategy_id": signal.get("strategy_id"), "gates_passed": passed,
                "profile": profile, "failed_hard_gates": [],
                "reason": "REJECT is inconsistent with the stored gate floor/hard-gate result; review historical spec/context",
            })
        units = _float(signal.get("units"), 0.0)
        if _is_v2(signal.get("strategy_id")) and (units not in ALLOWED_V2_UNITS or units < 0 or units > 1):
            stake_items.append({"kind": "signal", "id": sid, "ticker": signal.get("ticker"),
                                "strategy_id": signal.get("strategy_id"), "units": signal.get("units")})
        if (not _is_v2(signal.get("strategy_id")) and not _is_market_slate(signal.get("strategy_id"))
                and units > 1):
            legacy_stake_items.append({"signal_id": sid, "ticker": signal.get("ticker"),
                                       "strategy_id": signal.get("strategy_id"), "units": units})
        view = dict(signal)
        view.update({
            "gate_rows": len(signal_gates), "gates_passed": passed,
            "gate_profile": profile, "gate_structure_ok": structure_ok,
            "failed_hard_gates": hard_failed,
            "simulation_supported": signal.get("game_id") in simulation_game_ids,
            "synthetic": _is_synthetic(signal.get("game_id"), signal.get("ticker")),
            "category": market_by_ticker.get(signal.get("ticker"), {}).get("category") or "Other",
        })
        signal_views.append(view)
        # Side is part of the business key: YES and NO evaluations of the same
        # market are distinct decisions and must not be reported as duplicates.
        duplicate_groups.setdefault((signal.get("game_id"), signal.get("ticker"),
                                     signal.get("strategy_id"), signal.get("side")), []).append(view)

    # Enrich trades and join them to their signal, market, game, and simulation.
    trade_views: list[dict] = []
    past_event_items = []
    unconfirmed_items = []
    stale_close_items = []
    missing_close_items = []
    final_unverified_items = []
    trade_signal_items = []
    settled_without_final_items = []
    settled_pnl_items = []
    settled_without_pnl_items = []
    settled_without_order_items = []
    closed_without_pnl_items = []
    duplicate_order_items = []
    traded_tick_items = []
    seen_exchange_ids: dict[str, list[int]] = {}
    for trade in trades:
        signal = signal_by_id.get(trade.get("signal_id"))
        market = market_by_ticker.get(trade.get("ticker"), {})
        game = game_by_id.get(market.get("game_id")) or (game_by_id.get(signal.get("game_id")) if signal else None)
        event_date = _event_date(game, market, trade.get("ticker"))
        close_dt = _parse_datetime(market.get("close_time"))
        close_epoch = close_dt.timestamp() if close_dt else None
        status = str(trade.get("status") or "")
        is_open = status in OPEN_STATUSES
        confirmed_fill = status in CONFIRMED_FILL_STATUSES
        synthetic = _is_synthetic(trade.get("source"), market.get("source"),
                                  game.get("source") if game else None,
                                  signal.get("game_id") if signal else None,
                                  trade.get("ticker"))
        flags: list[str] = []
        if is_open and not confirmed_fill:
            unconfirmed_items.append({
                "trade_id": trade.get("id"), "ticker": trade.get("ticker"), "status": status,
                "contracts": trade.get("contracts"), "entry_price_usd": trade.get("price_usd"),
                "recorded_notional_usd": round(float(trade.get("contracts") or 0) * float(trade.get("price_usd") or 0), 4),
                "kalshi_order_id_present": bool(trade.get("kalshi_order_id")),
            })
            flags.append("UNCONFIRMED_FILL")
        if is_open and event_date and event_date < now_dt.date():
            past_event_items.append({
                "trade_id": trade.get("id"), "ticker": trade.get("ticker"), "status": status,
                "event_date": event_date.isoformat(), "close_time": market.get("close_time"),
                "local_game_status": game.get("status") if game else None,
                "local_game_verified": game.get("verified") if game else None,
            })
            flags.append("PAST_EVENT_OPEN_ORDER")
        if is_open and close_epoch is not None and close_epoch < now_ts:
            stale_close_items.append({"trade_id": trade.get("id"), "ticker": trade.get("ticker"),
                                      "status": status, "close_time": market.get("close_time")})
            flags.append("CLOSE_TIME_PASSED")
        if is_open and close_epoch is None:
            missing_close_items.append({"trade_id": trade.get("id"), "ticker": trade.get("ticker"),
                                        "status": status})
            flags.append("CLOSE_TIME_MISSING")
        if is_open and game and game.get("status") == "final" and game.get("verified") != 1:
            final_unverified_items.append({"trade_id": trade.get("id"), "ticker": trade.get("ticker"),
                                           "game_id": game.get("game_id"), "game_status": game.get("status"),
                                           "verified": game.get("verified")})
            flags.append("FINAL_NOT_VERIFIED")
        if signal is None or signal.get("ticker") != trade.get("ticker") \
                or signal.get("strategy_id") != trade.get("strategy_id") \
                or _float(signal.get("units"), -999) != _float(trade.get("units"), -998) \
                or signal.get("decision") != "BET":
            trade_signal_items.append({"trade_id": trade.get("id"), "signal_id": trade.get("signal_id"),
                                       "ticker": trade.get("ticker"), "signal_decision": signal.get("decision") if signal else None})
            flags.append("TRADE_SIGNAL_MISMATCH")
        if status == "settled":
            verified_final = bool(game and game.get("status") == "final" and game.get("verified") == 1)
            if trade.get("pnl_usd") is None:
                settled_without_pnl_items.append({
                    "trade_id": trade.get("id"), "ticker": trade.get("ticker"),
                    "outcome": trade.get("outcome"),
                })
                flags.append("SETTLED_PNL_MISSING")
            if str(trade.get("source") or "") == "kalshi_demo" and not trade.get("kalshi_order_id"):
                settled_without_order_items.append({
                    "trade_id": trade.get("id"), "ticker": trade.get("ticker"),
                    "source": trade.get("source"), "placed_at": trade.get("placed_at"),
                })
                flags.append("SETTLED_WITHOUT_EXCHANGE_ORDER_ID")
            if trade.get("outcome") in ("win", "loss") and not verified_final:
                settled_without_final_items.append({"trade_id": trade.get("id"), "ticker": trade.get("ticker"),
                                                    "game_id": game.get("game_id") if game else None})
                flags.append("SETTLED_WITHOUT_VERIFIED_FINAL")
            if trade.get("outcome") in ("win", "loss") and trade.get("pnl_usd") is not None:
                contracts = float(trade.get("contracts") or 0)
                price = float(trade.get("price_usd") or 0)
                expected = (1 - price) * contracts if trade.get("outcome") == "win" else -price * contracts
                if abs(expected - float(trade["pnl_usd"])) > 0.011:
                    settled_pnl_items.append({"trade_id": trade.get("id"), "ticker": trade.get("ticker"),
                                              "recorded_pnl_usd": trade.get("pnl_usd"),
                                              "expected_pnl_usd": round(expected, 4)})
                    flags.append("SETTLED_PNL_MISMATCH")
        if status == "closed" and trade.get("pnl_usd") is None:
            closed_without_pnl_items.append({"trade_id": trade.get("id"), "ticker": trade.get("ticker")})
            flags.append("CLOSED_PNL_MISSING")
        exchange_id = trade.get("kalshi_order_id")
        if exchange_id:
            seen_exchange_ids.setdefault(str(exchange_id), []).append(int(trade.get("id") or 0))
        view = dict(trade)
        view.update({
            "event_date": event_date.isoformat() if event_date else None,
            "close_time": market.get("close_time"), "game_id": game.get("game_id") if game else None,
            "game_status": game.get("status") if game else None,
            "game_verified": game.get("verified") if game else None,
            "fill_evidence": "confirmed_local_fill_status" if confirmed_fill else
                             ("not_applicable_realized" if status in REALIZED_STATUSES else "unconfirmed_open_status"),
            "simulation_supported": bool(signal and signal.get("game_id") in simulation_game_ids),
            "synthetic": synthetic, "audit_flags": flags,
        })
        trade_views.append(view)

    for exchange_id, ids in seen_exchange_ids.items():
        if len(ids) > 1:
            duplicate_order_items.append({"kalshi_order_id": exchange_id, "trade_ids": ids})

    # Duplicate business keys are evaluation groups, not automatically duplicate orders.
    duplicate_group_items = []
    for key, group in duplicate_groups.items():
        if len(group) > 1:
            duplicate_group_items.append({
                "game_id": key[0], "ticker": key[1], "strategy_id": key[2], "side": key[3],
                "evaluations": len(group), "signal_ids": [s.get("id") for s in group],
                "first_ts": _iso(min(_float(s.get("ts"), float("inf")) for s in group)),
                "last_ts": _iso(max(_float(s.get("ts"), float("-inf")) for s in group)),
                "decisions": sorted({s.get("decision") for s in group}),
            })
    duplicate_group_items.sort(key=lambda x: (-x["evaluations"], str(x["ticker"])))
    # A run_id column alone is not evidence of attribution.  Historical schemas
    # may have added the column but left every value NULL/blank; those groups
    # remain review findings just like schemas without the column.
    run_attribution_items = []
    for group in duplicate_group_items:
        if "run_id" not in signal_columns:
            run_attribution_items.append(group)
            continue
        missing_run_ids = []
        for signal_id in group["signal_ids"]:
            run_id = (signal_by_id.get(signal_id) or {}).get("run_id")
            if run_id is None or not str(run_id).strip():
                missing_run_ids.append(signal_id)
        if missing_run_ids:
            item = dict(group)
            item["missing_run_signal_ids"] = missing_run_ids
            run_attribution_items.append(item)

    simulation_coverage_items = [{
        "signal_id": s.get("id"), "game_id": s.get("game_id"), "ticker": s.get("ticker"),
        "strategy_id": s.get("strategy_id"), "decision": s.get("decision"),
        "trade_ids": [t.get("id") for t in trade_views if t.get("signal_id") == s.get("id")],
    } for s in signal_views if not s["simulation_supported"]]
    bet_without_simulation = [s for s in simulation_coverage_items if s["decision"] == "BET"]
    traded_without_simulation = [s for s in simulation_coverage_items if s["trade_ids"]]

    simulation_arithmetic_items = []
    for sim in simulations:
        a, b, disagreement = _float(sim.get("estimator_a_home_win")), _float(sim.get("estimator_b_home_win")), _float(sim.get("disagreement"))
        problems = []
        if a is None or b is None or disagreement is None:
            problems.append("missing probability")
        else:
            if not (0 <= a <= 1 and 0 <= b <= 1 and 0 <= disagreement <= 1):
                problems.append("probability outside [0,1]")
            if abs(disagreement - abs(a - b)) > 1e-6:
                problems.append("disagreement != |A-B|")
        if problems:
            simulation_arithmetic_items.append({"simulation_id": sim.get("id"), "game_id": sim.get("game_id"),
                                                "problems": problems})

    # Pre-registration hashes and first-freeze evidence.  The current row is
    # allowed to be overwritten; the earliest surviving ledger event is the
    # evidence used for the pre-bet check.
    prereg_hash_items = []
    prereg_row_time_items = []
    prereg_first_freeze_items = []
    prereg_by_strategy = {p.get("strategy_id"): p for p in preregistrations}
    first_freeze: dict[str, dict] = {}
    for entry in ledger_prereg:
        try:
            payload = json.loads(entry.get("payload") or "{}")
        except (TypeError, ValueError):
            continue
        sid = payload.get("strategy_id")
        if not sid:
            continue
        ts = _float(entry.get("ts"))
        if ts is not None and (sid not in first_freeze or ts < first_freeze[sid]["ts"]):
            first_freeze[sid] = {"ts": ts, "seq": entry.get("seq"), "sha256": payload.get("sha256")}
    trades_by_strategy: dict[str, list[dict]] = {}
    for trade in trades:
        trades_by_strategy.setdefault(trade.get("strategy_id"), []).append(trade)
    for sid, prereg in prereg_by_strategy.items():
        payload = prereg.get("payload") or ""
        expected = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        if expected != prereg.get("payload_sha256"):
            prereg_hash_items.append({"strategy_id": sid, "stored_sha256": prereg.get("payload_sha256"),
                                      "computed_sha256": expected})
        strategy_trades = trades_by_strategy.get(sid, [])
        if not strategy_trades:
            continue
        first_trade = min(strategy_trades, key=lambda t: _float(t.get("placed_at"), float("inf")))
        first_trade_ts = _float(first_trade.get("placed_at"))
        row_frozen = _float(prereg.get("frozen_at"))
        if row_frozen is not None and first_trade_ts is not None and row_frozen > first_trade_ts:
            prereg_row_time_items.append({
                "strategy_id": sid, "first_trade_id": first_trade.get("id"),
                "first_trade_at": _iso(first_trade_ts), "row_frozen_at": _iso(row_frozen),
                "earliest_surviving_ledger_freeze_at": _iso(first_freeze.get(sid, {}).get("ts")),
                "note": "Current preregistration row may have been overwritten; inspect earliest ledger event",
            })
        earliest = first_freeze.get(sid)
        if earliest is None:
            prereg_first_freeze_items.append({"strategy_id": sid, "first_trade_id": first_trade.get("id"),
                                              "issue": "no surviving preregistration ledger event"})
        elif first_trade_ts is not None and earliest["ts"] > first_trade_ts:
            prereg_first_freeze_items.append({"strategy_id": sid, "first_trade_id": first_trade.get("id"),
                                              "first_trade_at": _iso(first_trade_ts),
                                              "earliest_ledger_freeze_at": _iso(earliest["ts"]),
                                              "ledger_seq": earliest.get("seq")})

    # Market and tick freshness are snapshot facts, not claims about the live API.
    market_max = _one(conn, "SELECT MAX(retrieved_at) FROM markets") if "markets" in tables else None
    tick_max = _one(conn, "SELECT MAX(ts) FROM price_ticks") if "price_ticks" in tables else None
    market_latest = _float(market_max[0]) if market_max else None
    tick_latest = _float(tick_max[0]) if tick_max else None
    market_age_h = (now_ts - market_latest) / 3600 if market_latest is not None else None
    tick_age_h = (now_ts - tick_latest) / 3600 if tick_latest is not None else None
    freshness_items = []
    if market_age_h is None or market_age_h > 1.0 or tick_age_h is None or tick_age_h > 1.0:
        freshness_items.append({
            "market_retrieved_at": _iso(market_latest), "market_age_hours": round(market_age_h, 3) if market_age_h is not None else None,
            "latest_price_tick": _iso(tick_latest), "price_tick_age_hours": round(tick_age_h, 3) if tick_age_h is not None else None,
            "sla_hours": 1.0,
        })
    traded_tickers = sorted({t.get("ticker") for t in trades if t.get("ticker")})
    if traded_tickers and "price_ticks" in tables:
        # Match the canonical price_tracker convention: an empty/dead book is
        # not a price observation.  Time-price coverage additionally requires
        # a timestamp and seconds-to-close when that column exists.
        tick_columns = {r[1] for r in conn.execute("PRAGMA table_info(price_ticks)")}
        bid = "yes_bid" if "yes_bid" in tick_columns else "NULL"
        ask = "yes_ask" if "yes_ask" in tick_columns else "NULL"
        stc = "seconds_to_close" if "seconds_to_close" in tick_columns else "NULL"
        live_book = f"({bid} > 0 AND {ask} > 0 AND {bid} <= {ask} AND {ask} < 1)"
        usable_time = f"({live_book} AND ts IS NOT NULL AND {stc} IS NOT NULL)"
        placeholders = ",".join("?" for _ in traded_tickers)
        tick_rows = _rows(conn, f"""
            SELECT ticker, COUNT(*) AS raw_count,
                   COALESCE(SUM(CASE WHEN {live_book} THEN 1 ELSE 0 END), 0) AS two_sided_count,
                   COALESCE(SUM(CASE WHEN {usable_time} THEN 1 ELSE 0 END), 0) AS usable_time_price_count,
                   MAX(ts) AS latest,
                   MAX(CASE WHEN {usable_time} THEN ts END) AS latest_usable
            FROM price_ticks WHERE ticker IN ({placeholders}) GROUP BY ticker
        """, traded_tickers)
        tick_by_ticker = {r["ticker"]: r for r in tick_rows}
        for ticker in traded_tickers:
            stat = tick_by_ticker.get(ticker)
            raw_count = int(stat["raw_count"]) if stat else 0
            two_sided_count = int(stat["two_sided_count"]) if stat else 0
            usable_count = int(stat["usable_time_price_count"]) if stat else 0
            if usable_count < 2:
                traded_tick_items.append({
                    "ticker": ticker, "tick_count": raw_count,
                    "two_sided_tick_count": two_sided_count,
                    "usable_time_price_tick_count": usable_count,
                    "latest_tick": _iso(stat["latest"]) if stat else None,
                    "latest_usable_tick": _iso(stat["latest_usable"]) if stat else None,
                })

    # Realized rankings exclude all identifiable synthetic fixtures.
    rankings = _rankings(trade_views)
    signal_rankings = _signal_rankings(signal_views)
    realized_non_synthetic = rankings["realized_non_synthetic_count"]
    small_sample_items = [{"realized_non_synthetic_trades": realized_non_synthetic}] if realized_non_synthetic < 5 else []

    # Gate failures are a learning signal, not a reason to loosen a gate.
    # Keep strategy and gate identity separate so sports and market profiles
    # cannot be blended into a misleading headline pass rate.
    gate_failure_agg: dict[tuple, dict] = {}
    for signal in signal_views:
        for gate in gates_by_signal.get(signal.get("id"), []):
            key = (signal.get("strategy_id"), canonical_gate_key(gate.get("gate_name")), gate.get("gate_name"))
            agg = gate_failure_agg.setdefault(key, {
                "strategy_id": key[0], "gate_key": key[1], "gate_name": key[2],
                "signals": 0, "failed": 0, "bet_blocked": 0,
            })
            agg["signals"] += 1
            failed = gate.get("passed") != 1
            agg["failed"] += int(failed)
            agg["bet_blocked"] += int(failed and signal.get("decision") == "REJECT")
    gate_failure_rankings = []
    for agg in gate_failure_agg.values():
        agg["pass_rate"] = round((agg["signals"] - agg["failed"]) / agg["signals"], 4) if agg["signals"] else None
        agg["reliable_sample"] = agg["signals"] >= 20
        gate_failure_rankings.append(agg)
    gate_failure_rankings.sort(key=lambda r: (-r["failed"], r["pass_rate"] if r["pass_rate"] is not None else 2, r["strategy_id"], r["gate_key"]))

    event_signal_agg: dict[str, dict] = {}
    for signal in signal_views:
        category = signal.get("category") or "Other"
        agg = event_signal_agg.setdefault(category, {"category": category, "signals": 0, "gates": [], "ev": [], "bets": 0, "without_simulation": 0})
        agg["signals"] += 1
        agg["gates"].append(signal.get("gates_passed") or 0)
        if signal.get("ev_per_contract") is not None:
            agg["ev"].append(float(signal["ev_per_contract"]))
        agg["bets"] += int(signal.get("decision") == "BET")
        agg["without_simulation"] += int(not signal["simulation_supported"])
    event_signal_rankings = []
    for agg in event_signal_agg.values():
        event_signal_rankings.append({
            "category": agg["category"], "signals": agg["signals"],
            "median_gates_passed": statistics.median(agg["gates"]) if agg["gates"] else None,
            "mean_ev_per_contract": round(statistics.fmean(agg["ev"]), 6) if agg["ev"] else None,
            "bet_signals": agg["bets"], "without_simulation": agg["without_simulation"],
            "note": "Selection diagnostics only; not realized ROI",
        })
    event_signal_rankings.sort(key=lambda r: (-r["bet_signals"], -r["signals"], r["category"]))

    suggestions = [
        {"id": "SH60-P0-RECONCILE", "priority": "P0", "status": "proposed_not_applied",
         "change": "Reconcile local open records against read-only Kalshi DEMO orders and positions; separate unfilled requested notional from confirmed filled exposure.",
         "requested_owner_scope": "canonical exits/order-status reconciliation owner",
         "validation": "Fake-client fill/cancel/expire cases plus a read-only live reconciliation; no automatic status rewrite from this audit."},
        {"id": "SH60-P0-SIM-RUN", "priority": "P0", "status": "proposed_not_applied",
         "change": "Persist estimator A/B, disagreement, blend, simulation metadata, and an immutable run_id for every emitted signal.",
         "requested_owner_scope": "canonical market-slate simulation and signal persistence owner",
         "validation": "Every BET and traded signal has a same-game simulation row and run_id; duplicate evaluations remain distinguishable."},
        {"id": "SH60-P1-FREEZE", "priority": "P1", "status": "proposed_not_applied",
         "change": "Preserve first_frozen_at separately from latest-run metadata instead of overwriting the visible timestamp on identical specs.",
         "requested_owner_scope": "canonical pre-registration/ledger owner",
         "validation": "Repeated identical freeze calls preserve first timestamp; changed specs require a new strategy version."},
        {"id": "SH60-P1-REPORT", "priority": "P1", "status": "proposed_not_applied",
         "change": "Segment legacy integer-stake history from current v2 rankings and label early exits separately from settlements.",
         "requested_owner_scope": "designated report/dashboard integration agent",
         "validation": "Legacy rows are labelled and excluded from current-policy aggregates; small samples carry explicit warnings."},
        {"id": "SH60-P1-FRESH", "priority": "P1", "status": "proposed_not_applied",
         "change": "Refresh stale market/tick snapshots through the scheduled read-only collector before any new demo decision.",
         "requested_owner_scope": "canonical collection workflow owner",
         "validation": "Freshness and provenance gates pass; no order is placed by the collector itself."},
        {"id": "SH60-P2-PNL", "priority": "P2", "status": "proposed_not_applied",
         "change": "Add explicit fee and exit-fill fields so gross and net ROI, correlations, and out-of-sample performance can be evaluated honestly.",
         "requested_owner_scope": "canonical trade ledger/report owner",
         "validation": "Fee-aware PnL reconciles to fills and settlement; insufficient samples never produce a profitability claim."},
    ]
    correlation_status = {
        "status": "insufficient_sample" if realized_non_synthetic < 3 else "requires_review",
        "realized_non_synthetic_trades": realized_non_synthetic,
        "minimum_for_descriptive_correlation": 3,
        "note": "No cross-category correlation is claimed from this small, non-independent trade sample; fees and exit fills must be verified first.",
    }

    checks = [
        _finding("OPEN_ORDER_UNCONFIRMED_FILL", "Open records without confirmed fill evidence", "high", unconfirmed_items,
                 "Resting/accepted/pending records can overstate positions and exposure; they are not necessarily filled contracts.",
                 "Reconcile read-only Kalshi DEMO orders and positions; separate requested notional from confirmed filled exposure."),
        _finding("OPEN_ORDER_PAST_EVENT", "Open records whose event date has passed", "high", past_event_items,
                 "A past event with a future close_time is inconsistent and needs exchange/schedule review before any further action.",
                 "Verify event date, close_time, order status, and official final through read-only sources; do not auto-settle from this audit."),
        _finding("OPEN_ORDER_CLOSE_PASSED", "Open records with close_time in the past", "high", stale_close_items,
                 "The stored order may be expired, filled, cancelled, or stale; local status alone is insufficient.",
                 "Reconcile the exchange order and position before exit, settlement, or re-entry."),
        _finding("OPEN_ORDER_CLOSE_MISSING", "Open records without a usable close_time", "medium", missing_close_items,
                 "Expiry and stale-order analysis cannot be performed reliably.",
                 "Repair market ingestion and verify the exchange close_time."),
        _finding("OPEN_ORDER_FINAL_UNVERIFIED", "Open records linked to an unverified final", "high", final_unverified_items,
                 "Settlement must wait for verified official finals; exiting from an unverified result would be unsafe.",
                 "Keep settlement blocked until quarter scores and official final are verified."),
        _finding("TRADE_SIGNAL_MISMATCH", "Trade rows inconsistent with their originating signal", "high", trade_signal_items,
                 "Ticker, strategy, units, or BET provenance mismatch can invalidate the audit trail.",
                 "Repair the order-to-signal join before using the row for performance analysis."),
        _finding("DUPLICATE_EXCHANGE_ORDER_ID", "Duplicate exchange order identifiers", "high", duplicate_order_items,
                 "Duplicate exchange IDs can indicate a duplicated order or incorrect reconciliation.",
                 "Reconcile each order ID once; preserve the deterministic client_order_id audit trail."),
        _finding("GATE_STRUCTURE", "Signals without a complete canonical ten-gate profile", "high", gate_structure_items,
                 "A passing percentage is meaningless if gates are missing, duplicated, or from an unknown profile.",
                 "Regenerate gate evidence with the exact sports or market-slate roster; never drop failed rows to improve the ratio."),
        _finding("GATE_DECISION_CONSISTENCY", "Stored decisions inconsistent with gate floor/hard gates", "high", gate_decision_items,
                 "A BET may bypass the 75% rule or a hard gate; a REJECT may hide an executable signal.",
                 "Re-evaluate the signal using its frozen profile and execution context; do not rewrite history silently."),
        _finding("V2_STAKING_VIOLATION", "Versioned v2 signals outside the standardized unit ladder", "high", stake_items,
                 "Current strategies must use only 0, 0.25, 0.5, or 1 units and never exceed one unit.",
                 "Block the affected signal and issue a new pre-registered strategy version for any threshold change."),
        _finding("LEGACY_STAKE_MIXED_IN_REPORTS", "Legacy integer stakes mixed into current signal reporting", "medium", legacy_stake_items,
                 "Historical 2/4/5-unit rows can make the current 1-unit policy look inconsistent or inflate aggregate exposure.",
                 "Segment legacy v1 history from current v2 rankings and label it explicitly; do not alter frozen history."),
        _finding("SIMULATION_COVERAGE", "Signals without a simulation row for their game", "high", simulation_coverage_items,
                 f"{len(bet_without_simulation)} BET signal(s) and {len(traded_without_simulation)} traded signal(s) lack direct simulation evidence.",
                 "Persist estimator A/B, disagreement, blend, and simulation metadata for every emitted signal before the next v2 bet."),
        _finding("SIMULATION_ARITHMETIC", "Simulation probability/disagreement arithmetic errors", "high", simulation_arithmetic_items,
                 "The headline confidence signal is invalid if disagreement is not the absolute estimator difference.",
                 "Recompute and re-register the affected simulation before using it for sizing."),
        _finding("SIGNAL_RUN_ATTRIBUTION", "Repeated signal evaluations lack a run_id", "medium", run_attribution_items,
                 "Repeated rows cannot be reliably attributed to pipeline runs, so deduplication and out-of-sample analysis are ambiguous.",
                 "Add an immutable run_id to future signals/simulations and deduplicate reports by run and business key without deleting history."),
        _finding("PREREGISTRATION_HASH_MISMATCH", "Frozen pre-registration payload hash mismatch", "high", prereg_hash_items,
                 "The frozen strategy specification cannot be proven unchanged.",
                 "Restore the exact payload or create a new versioned strategy; never edit a frozen spec in place."),
        _finding("PREREGISTRATION_ROW_TIMESTAMP", "Current pre-registration row postdates the first trade", "medium", prereg_row_time_items,
                 "The visible frozen_at timestamp is not reliable proof of pre-bet freezing because identical rows are overwritten.",
                 "Preserve first_frozen_at separately and use the earliest ledger event for audit; retain the current row only as latest-run metadata."),
        _finding("PREREGISTRATION_FIRST_FREEZE", "No surviving pre-bet freeze evidence", "high", prereg_first_freeze_items,
                 "A traded strategy lacks proof that its signal, thresholds, universe, and settlement rule were frozen first.",
                 "Reconstruct only from immutable ledger evidence; otherwise block new bets and pre-register a new strategy version."),
        _finding("STALE_MARKET_SNAPSHOT", "Stored market/price snapshot exceeds the one-hour freshness SLA", "high", freshness_items,
                 "The database is not a live market feed; current prices and exits cannot be inferred from it.",
                 "Run the read-only Actions collector and verify freshness before any new demo decision."),
        _finding("TRADED_TICK_COVERAGE", "Traded tickers with fewer than two usable time-price observations", "medium", traded_tick_items,
                 "Raw or dead-book rows can masquerade as time-price evidence; usable observations require a two-sided book, timestamp, and seconds-to-close.",
                 "Collect a two-sided tick series and retain timestamps in seconds-to-close before drawing time-price conclusions."),
        _finding("SETTLED_WITHOUT_VERIFIED_FINAL", "Settled outcomes without a verified official final", "high", settled_without_final_items,
                 "Settlement PnL would be based on an unverified or guessed outcome.",
                 "Reverse only through a reviewed audit process; require official final and quarter-score verification."),
        _finding("SETTLED_PNL_MISSING", "Settled trades without realized PnL", "high", settled_without_pnl_items,
                 "Settled rows with no PnL disappear from realized-performance aggregates.",
                 "Recover the verified settlement and exit evidence; do not infer PnL from an unverified final."),
        _finding("SETTLED_WITHOUT_EXCHANGE_ORDER_ID", "Live-demo settled rows without exchange order evidence", "high", settled_without_order_items,
                 "A settled live-demo row without an exchange order ID can represent a fictitious or unreconciled position.",
                 "Reconcile the exchange order and settlement ledger before including the row in performance totals."),
        _finding("SETTLED_PNL_MISMATCH", "Settled PnL does not match contracts, entry price, and outcome", "high", settled_pnl_items,
                 "Realized ROI and rankings are mathematically inconsistent.",
                 "Reconcile the settlement row and ledger before publishing performance."),
        _finding("CLOSED_PNL_MISSING", "Early-closed trades without realized PnL", "medium", closed_without_pnl_items,
                 "Closed positions disappear from realized-performance totals.",
                 "Recover the confirmed exit price/fill and record realized PnL with its exit reason."),
        _finding("SMALL_SAMPLE_NO_STRATEGY_CLAIM", "Realized sample is too small for strategy ranking", "info", small_sample_items,
                 "A handful of closed trades is not evidence of a profitable or reliable strategy.",
                 "Collect out-of-sample settlements and report confidence intervals before promotion."),
    ]

    # Summary counts are deliberately separate from findings so users can see
    # both clean checks and evidence coverage.
    open_count = sum(1 for t in trade_views if t["status"] in OPEN_STATUSES)
    unconfirmed_count = len(unconfirmed_items)
    counts = {
        "games": len(games), "markets": len(markets), "signals": len(signals),
        "validation_gates": len(gates), "simulations": len(simulations),
        "trades": len(trades), "open_order_records": open_count,
        "unconfirmed_open_records": unconfirmed_count,
        "recorded_unconfirmed_notional_usd": round(sum(i["recorded_notional_usd"] for i in unconfirmed_items), 4),
        "closed_trades": sum(1 for t in trades if t.get("status") == "closed"),
        "settled_trades": sum(1 for t in trades if t.get("status") == "settled"),
        "bet_signals": sum(1 for s in signals if s.get("decision") == "BET"),
        "duplicate_signal_groups": len(duplicate_group_items),
        "signals_without_simulation": len(simulation_coverage_items),
        "bet_signals_without_simulation": len(bet_without_simulation),
        "traded_signals_without_simulation": len(traded_without_simulation),
        "legacy_stake_signals": len(legacy_stake_items),
        "realized_non_synthetic_trades": realized_non_synthetic,
        "market_age_hours": round(market_age_h, 3) if market_age_h is not None else None,
        "price_tick_age_hours": round(tick_age_h, 3) if tick_age_h is not None else None,
        "latest_market_retrieved_at": _iso(market_latest),
        "latest_price_tick": _iso(tick_latest),
        "signal_has_run_id": "run_id" in signal_columns,
    }
    questions = []
    if unconfirmed_items:
        questions.append("Can a read-only Kalshi DEMO orders/positions reconciliation confirm whether every resting record is unfilled, partially filled, filled, expired, or cancelled?")
    if past_event_items or stale_close_items:
        questions.append("Why do some event dates and close_time values disagree, and which official schedule/exchange timestamp is authoritative?")
    if simulation_coverage_items:
        questions.append("Why are market-slate signals missing simulation rows, and what estimator A/B and disagreement evidence will be persisted before the next v2 entry?")
    if duplicate_group_items:
        questions.append("What immutable run_id should be added so repeated evaluations can be deduplicated without deleting historical evidence?")
    if unconfirmed_items:
        questions.append("Should requested notional on unfilled orders be excluded from exposure, with a separate requested-notional metric shown instead?")
    if freshness_items:
        questions.append("Can the scheduled read-only collector refresh the stale market and price snapshots before any new demo decision?")
    if prereg_row_time_items:
        questions.append("Will the pre-registration store preserve first_frozen_at instead of overwriting it on identical later runs?")
    if legacy_stake_items:
        questions.append("Will reports segment frozen legacy integer-stake history from the current 1-unit strategy performance?")
    if realized_non_synthetic < 5:
        questions.append("What out-of-sample sample size and confidence interval are required before calling any event type or strategy profitable?")
    questions.extend([
        "Which fees are included in recorded PnL, and can gross and net ROI be reported separately after fee fields are added?",
        "Which official sources can verify NFL, NCAA football, and NCAA men's/women's basketball inputs and finals for settlement?",
        "How should forecast revisions, actual weather, and unexpected weather events be linked to price moves without inventing news causation?",
    ])
    limitations = [
        "Offline audit only: exchange order/position state, official finals, live prices, fees, and news attribution are not independently verified here.",
        "A resting local status is treated as unconfirmed fill evidence, not as proof that a position exists or does not exist.",
        "Historical v1 strategies are checked for structural integrity and base hard gates; their frozen rules are not retrospectively rewritten.",
        "Repeated signal evaluations are review items, not automatically duplicate orders. No rows are deleted or auto-repaired.",
        "Realized rankings exclude identifiable synthetic fixtures and label early exits separately from settlement wins/losses.",
        "The audit function placed no orders and made no API calls. Any separate read-only connectivity probe is logged as a session artifact, not as account verification.",
    ]
    evidence = [
        {"label": "Session claim and scope (GitHub Issue #209)", "url": "https://github.com/bendiggity33-byte/SaveHumanity/issues/209"},
        {"label": "Canonical market-slate implementation", "url": "https://github.com/bendiggity33-byte/SaveHumanity/blob/main/savehumanity/market_slate.py"},
        {"label": "Canonical pipeline", "url": "https://github.com/bendiggity33-byte/SaveHumanity/blob/main/savehumanity/pipeline.py"},
        {"label": "Canonical report generator", "url": "https://github.com/bendiggity33-byte/SaveHumanity/blob/main/savehumanity/reports.py"},
        {"label": "Source database (repository artifact)", "url": "https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/savehumanity.db"},
    ]
    return {
        "audit_schema": AUDIT_SCHEMA,
        "session_id": SESSION_ID,
        "generated_at": _iso(now_ts),
        "now_ts": now_ts,
        "source": {
            "path": str(source_path) if source_path is not None else None,
            "sha256": source_sha256,
            "read_only_connection": bool(_one(conn, "PRAGMA query_only")[0]),
        },
        "counts": counts,
        "checks": checks,
        "findings": [c for c in checks if c["count"]],
        "trade_evidence": trade_views,
        "signal_evidence": signal_views,
        "duplicate_signal_groups": duplicate_group_items,
        "rankings": rankings,
        "signal_rankings": signal_rankings,
        "gate_failure_rankings": gate_failure_rankings,
        "event_signal_rankings": event_signal_rankings,
        "suggestions": suggestions,
        "correlation_status": correlation_status,
        "open_questions": questions,
        "limitations": limitations,
        "evidence_links": evidence,
    }


__all__ = ["AUDIT_SCHEMA", "audit_database", "open_read_only", "_sha256_file"]

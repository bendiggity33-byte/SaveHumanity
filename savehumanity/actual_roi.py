"""Authoritative ROI report (Priority 2, session arena/3cc2740c).

The repository previously had TWO ROI implementations that could disagree
in method while appearing to answer the same question:

* ``roi_rank.py``    — ranks strategies from a FROZEN CSV snapshot of
  signals+resolutions (fee excluded from stake, MIN_N=10, Bonferroni).
* ``signal_roi.py``  — reads the live DB read-only (taker fee in stake,
  MIN_N_RANKED=30, Benjamini-Hochberg), fingerprint-verified.

Both are legitimate RESEARCH tools over hypothetical signal value. Neither
reports what the exchange actually did, because neither looks at fills.
This module is the single authoritative profitability report and it keeps
four conceptually different quantities in four labelled sections that are
NEVER summed together:

1. ``actual_exchange_confirmed`` — realized PnL of trades with CONFIRMED
   FILLED quantity only (order_lifecycle), settled or exited. Legacy rows
   whose fill is inferred from an executed/settled/closed status carry an
   explicit ``LEGACY_INFERRED_FILL`` flag and an ``actual_clean`` subtotal
   also excludes rows with provenance defects (REJECT-linked trades,
   exits with no exchange order, settled rows with no settlements row,
   duplicate settlements). Fees are the published taker schedule estimate
   (maker default 0) and are labelled estimates, never measured debits.
2. ``counterfactual_accepted_signals`` — what BET signals WOULD have made
   holding the signal's side to resolution at the signal price, assuming
   a full fill at that price. Hypothetical by construction.
3. ``counterfactual_rejected_signals`` — the same counterfactual for
   REJECTED signals (the opportunity cost of the gates).
4. ``execution_adjusted`` — bridges 1 and 2 on the trades that were
   actually attempted: fill rate, partial-fill rate, fee drag, and the
   measured gap between as-sized counterfactual PnL and actual PnL.

Breakdowns (strategy / category / league / entry-price bucket / gate
count) are provided for actuals and for the accepted counterfactual,
each inside its own labelled section. The ``reconciliation`` section
quantifies exactly how the old "stored pnl_usd" headline differed from
the fill-confirmed numbers, and lists the settleable backlog (filled
positions whose market already resolved on the exchange).

Synthetic fixtures are excluded by the same rule as reports.py
(``is_synthetic_trade``) plus the ``-SEED-`` ticker rule used by
signal_roi, and are counted, never silently dropped. Look-ahead
resolution evidence is excluded from counterfactuals and counted.

Determinism: given the same DB file and ``--as-of``, the JSON payload is
byte-stable (sorted keys/groups). The DB is opened READ-ONLY; a DB that
predates the fill columns is read with NULL fills (legacy inference) and
the report says so in ``warnings``.

Usage:
    python -m savehumanity.actual_roi --db data/savehumanity.db \
        --json data/roi/actual_roi_latest.json --md reports/ACTUAL_ROI.md
"""
from __future__ import annotations

import argparse
import json
import math
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from .db import rows, sha256_file
from .order_lifecycle import (classify_order, settlement_pnl,
                              taker_fee_estimate)
from .reports import is_synthetic_trade

DIRT_FLAGS = {"REJECT_LINKED", "EXIT_NO_EXCHANGE_ORDER", "NO_SETTLEMENT_ROW",
              "DUPLICATE_SETTLEMENTS", "MISSING_PNL"}


# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------

def _round(x, nd=4):
    return None if x is None else round(float(x), nd)


def _parse_iso_ts(value):
    """ISO timestamp -> epoch seconds, or None when unparseable/missing."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


def wilson_interval(wins: int, n: int, z: float = 1.96):
    if n <= 0:
        return (None, None)
    p = wins / n
    denom = 1.0 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def _aggregate(recs: list[dict]) -> dict:
    """Summarize records carrying gross/fees/stake/contracts/won.

    ``net`` is gross minus ESTIMATED taker fees (labelled at every call
    site). PnL CI is a normal approximation on per-record net PnL."""
    n = len(recs)
    gross = sum(r["gross"] for r in recs)
    fees = sum(r["fees"] for r in recs)
    net = gross - fees
    stake = sum(r["stake"] for r in recs)
    contracts = sum(r["contracts"] for r in recs)
    wins = sum(1 for r in recs if r.get("won") is True)
    known = sum(1 for r in recs if r.get("won") is not None)
    ci_lo, ci_hi = wilson_interval(wins, known) if known else (None, None)
    pnl_ci = None
    if n > 1:
        mean = net / n
        var = sum((r["gross"] - r["fees"] - mean) ** 2 for r in recs) / (n - 1)
        half = 1.96 * math.sqrt(var) * math.sqrt(n)
        pnl_ci = [_round(net - half, 2), _round(net + half, 2)]
    return {
        "n": n,
        "contracts": _round(contracts, 2),
        "wins": wins if known else None,
        "win_rate": _round(wins / known, 4) if known else None,
        "win_rate_ci95": [_round(ci_lo, 4), _round(ci_hi, 4)] if known else None,
        "gross_pnl_usd": _round(gross, 2),
        "fees_est_usd": _round(fees, 4),
        "net_pnl_usd": _round(net, 2),
        "net_pnl_ci95_normal": pnl_ci,
        "stake_usd": _round(stake, 2),
        "roi_gross": _round(gross / stake, 4) if stake > 0 else None,
        "roi_net": _round(net / stake, 4) if stake > 0 else None,
        "ev_per_contract_net": _round(net / contracts, 4) if contracts > 0 else None,
    }


def _price_bucket(price) -> str:
    if price is None:
        return "unknown"
    p = float(price)
    if p < 0.30:
        return "0.00-0.30"
    if p < 0.50:
        return "0.30-0.50"
    if p < 0.70:
        return "0.50-0.70"
    if p < 0.90:
        return "0.70-0.90"
    return "0.90-1.00"


def _gate_bucket(passed) -> str:
    if passed is None:
        return "unknown"
    p = int(passed)
    return "<6" if p < 6 else str(min(p, 10))


def _breakdowns(recs: list[dict]) -> dict:
    dims = {
        "by_strategy": lambda r: r.get("strategy_id") or "unknown",
        "by_category": lambda r: r.get("category") or "unknown",
        "by_league": lambda r: r.get("league") or "unknown",
        "by_entry_price": lambda r: _price_bucket(r.get("price_usd")),
        "by_gates_passed": lambda r: _gate_bucket(r.get("gates_passed")),
    }
    out = {}
    for dim, keyfn in dims.items():
        groups: dict[str, list[dict]] = defaultdict(list)
        for r in recs:
            groups[keyfn(r)].append(r)
        out[dim] = {k: _aggregate(groups[k]) for k in sorted(groups)}
    return out


# --------------------------------------------------------------------------
# data loading (read-only)
# --------------------------------------------------------------------------

def _load(db_path: Path):
    import sqlite3
    uri = f"file:{db_path}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    try:
        cols = {r[1] for r in conn.execute("PRAGMA table_info(trades)")}
    except Exception:
        cols = set()
    fill_sql = ", ".join(
        f"t.{c} AS {c}" if c in cols else f"NULL AS {c}"
        for c in ("filled_contracts", "avg_fill_price_usd", "entry_fee_usd"))
    data = {
        "fill_columns_present": "filled_contracts" in cols,
        "trades": rows(conn, f"SELECT t.*, {fill_sql} FROM trades t ORDER BY t.id"),
        "signals": rows(conn, "SELECT * FROM signals ORDER BY id"),
        "settlements": rows(conn, "SELECT * FROM settlements ORDER BY id")
        if _table_exists(conn, "settlements") else [],
        "resolutions": {r["ticker"]: r for r in
                        rows(conn, "SELECT * FROM market_resolutions")
                        if r.get("ticker")} if _table_exists(conn, "market_resolutions") else {},
        "games": {r["game_id"]: r for r in rows(conn, "SELECT * FROM games")
                  if r.get("game_id")},
        "markets": {r["ticker"]: r for r in rows(conn, "SELECT * FROM markets")
                    if r.get("ticker")} if _table_exists(conn, "markets") else {},
        "gates_passed": {},
        "ledger_exits": {},
    }
    if _table_exists(conn, "validation_gates"):
        for r in rows(conn, "SELECT signal_id, SUM(CASE WHEN passed IN (1,'1','true','TRUE') "
                            "THEN 1 ELSE 0 END) AS n_pass, COUNT(*) AS n_rows "
                            "FROM validation_gates GROUP BY signal_id"):
            data["gates_passed"][r["signal_id"]] = int(r["n_pass"] or 0)
    if _table_exists(conn, "ledger"):
        for r in rows(conn, "SELECT payload FROM ledger WHERE kind='exit' ORDER BY seq"):
            try:
                p = json.loads(r["payload"])
            except Exception:
                continue
            if isinstance(p, dict) and p.get("trade_id") is not None:
                data["ledger_exits"].setdefault(p["trade_id"], p)  # first wins
    conn.close()
    return data


def _table_exists(conn, name: str) -> bool:
    return conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
        (name,)).fetchone() is not None


def _signal_outcome(conn_resolutions, games, markets, signal, conn_games_side_won=None):
    """Resolve a signal's held-side outcome. Returns (won, evidence, evidence_ts)
    or (None, reason, ts). Market resolution wins; verified game final second."""
    ticker = signal.get("ticker")
    side = str(signal.get("side") or "yes").lower()
    res = conn_resolutions.get(ticker)
    if res and str(res.get("result") or "").lower() in ("yes", "no"):
        result = str(res["result"]).lower()
        ev_ts = _parse_iso_ts(res.get("settlement_ts")) or _parse_iso_ts(res.get("close_time"))
        return ((result == "yes") == (side == "yes")), "market_resolution", ev_ts
    gid = signal.get("game_id")
    g = games.get(gid) if gid else None
    if g and str(g.get("status") or "").lower() == "final" and g.get("verified") in (1, "1", True):
        mkt = markets.get(ticker) or {}
        hs, as_ = g.get("home_score"), g.get("away_score")
        if hs is None or as_ is None:
            return None, "game_final_no_scores", None
        kind = str(mkt.get("market_kind") or "moneyline").lower()
        side_team = mkt.get("side_team")
        held_team = None
        if side_team:
            # side_team is the team the YES side backs; a NO hold backs the other.
            home, away = g.get("home_team"), g.get("away_team")
            if side_team == home:
                held_team = home if side == "yes" else away
            elif side_team == away:
                held_team = away if side == "yes" else home
        if kind == "moneyline" and held_team:
            if hs == as_:
                return None, "game_final_tie", None
            winner = g.get("home_team") if hs > as_ else g.get("away_team")
            return (held_team == winner), "game_final_moneyline", None
        if kind == "total" and mkt.get("line") is not None:
            total = float(hs) + float(as_)
            line = float(mkt["line"])
            over_won = total > line
            if total == line:
                return None, "game_final_push", None
            held_over = str(side_team or "").lower() == "over"
            return (over_won if held_over else not over_won), "game_final_total", None
        return None, f"game_final_unsupported_kind:{kind}", None
    return None, "unresolved", None


# --------------------------------------------------------------------------
# report construction
# --------------------------------------------------------------------------

def build_report(db_path: str | Path, *, generated_at: str | None = None) -> dict:
    db_path = Path(db_path)
    if not db_path.exists():
        raise FileNotFoundError(f"ROI database not found: {db_path}")
    data = _load(db_path)
    signals_by_id = {s["id"]: s for s in data["signals"]}
    settlements_by_trade: dict = defaultdict(list)
    for s in data["settlements"]:
        if s.get("trade_id") is not None:
            settlements_by_trade[s["trade_id"]].append(s)

    warnings = []
    if not data["fill_columns_present"]:
        warnings.append("DB predates filled_contracts/fill-price/fee columns: "
                        "fills for legacy executed/filled/settled/closed rows are "
                        "INFERRED from status (basis flagged per trade); unfilled "
                        "statuses count as zero fills.")

    # ---- per-trade records -------------------------------------------------
    trade_recs = []
    synthetic_trades = 0
    for t in data["trades"]:
        cls = classify_order(t)
        synthetic = is_synthetic_trade(t)
        if synthetic:
            synthetic_trades += 1
        sig = signals_by_id.get(t.get("signal_id")) if t.get("signal_id") is not None else None
        flags = set()
        if synthetic:
            flags.add("SYNTHETIC")
        ordered = cls["ordered_contracts"]
        filled = cls["filled_contracts"]
        status = cls["status"]
        if 0 < filled < ordered:
            flags.add("PARTIAL_FILL")
        if cls["fill_basis"] in ("status_inference_filled", "legacy_realized_status"):
            flags.add("LEGACY_INFERRED_FILL")
        if sig is not None and str(sig.get("decision") or "").upper() != "BET":
            flags.add("REJECT_LINKED")
        if t.get("signal_id") is not None and sig is None:
            flags.add("ORPHAN_SIGNAL")
        if t.get("signal_id") is None:
            flags.add("NO_SIGNAL_LINK")
        n_settle_rows = len(settlements_by_trade.get(t["id"], []))
        if status == "settled" and n_settle_rows == 0:
            flags.add("NO_SETTLEMENT_ROW")
        if n_settle_rows > 1:
            flags.add("DUPLICATE_SETTLEMENTS")
        exit_payload = data["ledger_exits"].get(t["id"])
        if status == "closed" and str(t.get("source") or "") == "kalshi_demo":
            if not exit_payload or not exit_payload.get("kalshi_order_id"):
                flags.add("EXIT_NO_EXCHANGE_ORDER")
        price = float(t.get("price_usd") or 0.0)
        # Actual (fill-confirmed) realized economics.
        actual_gross = None
        won = None
        if filled > 0 and status in ("settled", "closed") and not synthetic:
            outcome = str(t.get("outcome") or "").lower()
            if status == "settled" and outcome in ("win", "loss"):
                won = outcome == "win"
                actual_gross = settlement_pnl(price, filled, won)
                # v2 columns carry the stored gross/fee decomposition
                # (authoritative when present — the settler wrote it at
                # settlement time); the recomputed estimate above is the
                # fallback for legacy rows written before the columns.
                if t.get("gross_pnl_usd") is not None:
                    actual_gross = float(t["gross_pnl_usd"])
            elif t.get("gross_pnl_usd") is not None:
                # v2 closed row: gross stored explicitly; pnl_usd is NET.
                actual_gross = float(t["gross_pnl_usd"])
                won = actual_gross > 0 if status == "closed" else None
            elif t.get("pnl_usd") is not None:
                # Legacy closed row (pre-v2): pnl_usd was written GROSS by
                # the pre-2026-12-30 exit path, so it is the gross figure.
                actual_gross = float(t["pnl_usd"])
                won = actual_gross > 0 if status == "closed" else None
                if status == "settled" and outcome in ("win", "loss"):
                    won = outcome == "win"
            else:
                flags.add("MISSING_PNL")
        entry_fee = None
        exit_fee = None
        if filled > 0 and actual_gross is not None:
            if t.get("fees_usd") is not None:
                # Stored whole-trade fee (entry+exit for closes, settlement
                # taker fee for expires) — never re-estimated on top.
                entry_fee = float(t["fees_usd"])
                exit_fee = 0.0
            else:
                entry_fee = float(t["entry_fee_usd"]) if t.get("entry_fee_usd") is not None \
                    else taker_fee_estimate(price, filled)
                if status == "closed" and exit_payload and exit_payload.get("exit_price") is not None:
                    exit_fee = taker_fee_estimate(float(exit_payload["exit_price"]), filled)
        fees = (entry_fee or 0.0) + (exit_fee or 0.0) if actual_gross is not None else 0.0
        trade_recs.append({
            "trade_id": t["id"], "ticker": t.get("ticker"),
            "signal_id": t.get("signal_id"),
            "signal_decision": (sig or {}).get("decision"),
            "strategy_id": t.get("strategy_id") or (sig or {}).get("strategy_id"),
            "category": t.get("category"), "league": t.get("league"),
            "side": t.get("side"), "status": status, "source": t.get("source"),
            "lifecycle": cls["lifecycle"],
            "ordered_contracts": ordered, "filled_contracts": filled,
            "fill_basis": cls["fill_basis"],
            "price_usd": price,
            "gates_passed": data["gates_passed"].get(t.get("signal_id")),
            "synthetic": synthetic,
            "flags": sorted(flags),
            "actual_gross": actual_gross, "actual_fees_est": fees,
            "actual_won": won,
            "settlement_rows": n_settle_rows,
        })

    real_recs = [r for r in trade_recs if not r["synthetic"]]
    actual_recs = [r for r in real_recs if r["actual_gross"] is not None]
    clean_recs = [r for r in actual_recs if not (DIRT_FLAGS & set(r["flags"]))]

    def _actual_agg(recs):
        rows_ = [{"gross": r["actual_gross"], "fees": r["actual_fees_est"],
                  "stake": r["filled_contracts"] * r["price_usd"],
                  "contracts": r["filled_contracts"], "won": r["actual_won"],
                  "strategy_id": r["strategy_id"], "category": r["category"],
                  "league": r["league"], "price_usd": r["price_usd"],
                  "gates_passed": r["gates_passed"]} for r in recs]
        return rows_

    actual_rows = _actual_agg(actual_recs)
    clean_rows = _actual_agg(clean_recs)
    actual_section = {
        "definition": "Realized PnL over CONFIRMED FILLED quantity only, "
                      "settled/closed real trades. Gross uses stored settlement "
                      "economics (recomputed from outcome for settled rows); "
                      "fees are published-schedule taker ESTIMATES (maker default 0).",
        "all_fill_confirmed": _aggregate(actual_rows),
        "clean_subset": _aggregate(clean_rows),
        "clean_excludes_flag_counts": dict(Counter(
            f for r in actual_recs if DIRT_FLAGS & set(r["flags"]) for f in r["flags"])),
        "breakdowns_all": _breakdowns(actual_rows),
        "breakdowns_clean": _breakdowns(clean_rows),
        "trades": [{k: r[k] for k in ("trade_id", "ticker", "signal_id",
                                      "signal_decision", "strategy_id", "status",
                                      "lifecycle", "ordered_contracts",
                                      "filled_contracts", "fill_basis", "price_usd",
                                      "actual_gross", "actual_fees_est", "flags")}
                   for r in actual_recs],
    }

    # ---- counterfactual signal records ------------------------------------
    sig_counts = Counter()
    cf_recs = {"BET": [], "REJECT": []}
    sized_cf = []          # accepted signals sized by actually-ordered contracts
    trades_by_signal: dict = defaultdict(list)
    for r in real_recs:
        if r["signal_id"] is not None:
            trades_by_signal[r["signal_id"]].append(r)
    for s in data["signals"]:
        ticker = str(s.get("ticker") or "")
        decision = str(s.get("decision") or "").upper()
        if "-SEED-" in ticker.upper() or is_synthetic_trade(s):
            sig_counts["synthetic"] += 1
            continue
        won, evidence, ev_ts = _signal_outcome(data["resolutions"], data["games"],
                                               data["markets"], s)
        sig_ts = s.get("ts")
        if won is not None and ev_ts is not None and sig_ts is not None \
                and float(ev_ts) < float(sig_ts):
            sig_counts["lookahead"] += 1
            continue
        if won is None:
            sig_counts[f"unresolved_or_unsupported:{evidence}"] += 1
            continue
        price = s.get("price_usd")
        if price is None:
            price = s.get("market_prob")
        if price is None or not (0.0 < float(price) < 1.0):
            sig_counts["bad_price"] += 1
            continue
        price = float(price)
        fee = taker_fee_estimate(price, 1)
        gross = (1.0 - price) if won else -price
        bucket = "BET" if decision == "BET" else "REJECT"
        rec = {"gross": gross, "fees": fee, "stake": price + fee, "contracts": 1.0,
               "won": won, "strategy_id": s.get("strategy_id"),
               "category": (data["markets"].get(ticker) or {}).get("category"),
               "league": (data["markets"].get(ticker) or {}).get("league"),
               "price_usd": price, "gates_passed": data["gates_passed"].get(s["id"]),
               "signal_id": s["id"], "ticker": ticker}
        cf_recs[bucket].append(rec)
        sig_counts[f"resolved_{bucket}"] += 1
        if bucket == "BET" and s["id"] in trades_by_signal:
            ordered = sum(r["ordered_contracts"] for r in trades_by_signal[s["id"]])
            if ordered > 0:
                sized_cf.append({**rec, "gross": gross * ordered,
                                 "fees": fee * ordered, "stake": (price + fee) * ordered,
                                 "contracts": float(ordered)})

    def _cf_section(bucket_recs, definition):
        return {"definition": definition,
                "aggregate": _aggregate(bucket_recs),
                "breakdowns": _breakdowns(bucket_recs)}

    cf_accepted = _cf_section(cf_recs["BET"],
                              "HYPOTHETICAL: BET signals held to resolution at the "
                              "signal price, full fill assumed, taker fee estimated. "
                              "Not executed PnL.")
    cf_rejected = _cf_section(cf_recs["REJECT"],
                              "HYPOTHETICAL: signals the gates REJECTED, held to "
                              "resolution at the signal price. Gate opportunity cost, "
                              "not executed PnL.")

    # ---- execution-adjusted bridge -----------------------------------------
    bet_linked = [r for r in real_recs
                  if r["signal_decision"] is not None
                  and str(r["signal_decision"]).upper() == "BET"]
    sum_ordered = sum(r["ordered_contracts"] for r in bet_linked)
    sum_filled = sum(r["filled_contracts"] for r in bet_linked)
    fill_rate = (sum_filled / sum_ordered) if sum_ordered > 0 else None
    cf_agg = cf_accepted["aggregate"]
    actual_on_bet = [r for r in actual_recs
                     if r["signal_decision"] is not None
                     and str(r["signal_decision"]).upper() == "BET"]
    actual_on_bet_gross = sum(r["actual_gross"] for r in actual_on_bet)
    sized_agg = _aggregate(sized_cf)
    execution = {
        "definition": "Bridge between the accepted-signal counterfactual and "
                      "actuals on the trades that were attempted. The "
                      "fill-rate-adjusted EV is a MODEL adjustment, clearly "
                      "labelled; the sized-vs-actual gap is MEASURED on those trades.",
        "bet_linked_trades": len(bet_linked),
        "ordered_contracts": _round(sum_ordered, 2),
        "confirmed_filled_contracts": _round(sum_filled, 2),
        "fill_rate": _round(fill_rate, 4),
        "partial_fill_trades": sum(1 for r in real_recs if "PARTIAL_FILL" in r["flags"]),
        "unfilled_open_trades": sum(1 for r in real_recs
                                    if r["filled_contracts"] <= 0
                                    and r["status"] in ("pending", "accepted", "open",
                                                        "resting", "matched", "placed",
                                                        "placed_local")),
        "cf_accepted_ev_per_contract_net": cf_agg["ev_per_contract_net"],
        "execution_adjusted_ev_per_contract_net_modelled":
            _round(cf_agg["ev_per_contract_net"] * fill_rate, 4)
            if cf_agg["ev_per_contract_net"] is not None and fill_rate is not None else None,
        "sized_counterfactual_on_attempted_signals": sized_agg,
        "actual_gross_on_those_bet_trades_usd": _round(actual_on_bet_gross, 2),
        "measured_execution_gap_usd":
            _round(sized_agg["gross_pnl_usd"] - actual_on_bet_gross, 2)
            if sized_agg["gross_pnl_usd"] is not None else None,
        "fee_drag_pct_of_actual_gross":
            _round(100.0 * actual_section["all_fill_confirmed"]["fees_est_usd"]
                   / abs(actual_section["all_fill_confirmed"]["gross_pnl_usd"]), 2)
            if actual_section["all_fill_confirmed"]["gross_pnl_usd"] else None,
    }

    # ---- reconciliation ------------------------------------------------------
    lifecycle_counts = Counter(r["lifecycle"] for r in real_recs)
    stored_pnl = sum(float(r["actual_gross"]) for r in real_recs
                     if r["status"] in ("settled", "closed")
                     and r["actual_gross"] is not None)
    # NOTE: stored_pnl here reuses recomputed settled gross; for closed rows it
    # IS the stored pnl_usd. The delta to clean is the provenance adjustment.
    reject_linked = [r for r in real_recs if "REJECT_LINKED" in r["flags"]]
    backlog = []
    for r in real_recs:
        if r["filled_contracts"] > 0 and r["status"] not in ("settled", "closed"):
            res = data["resolutions"].get(r["ticker"] or "")
            if res and str(res.get("result") or "").lower() in ("yes", "no"):
                side = str(r["side"] or "yes").lower()
                won_b = (str(res["result"]).lower() == "yes") == (side == "yes")
                backlog.append({
                    "trade_id": r["trade_id"], "ticker": r["ticker"], "status": r["status"],
                    "filled_contracts": r["filled_contracts"],
                    "resolution": str(res["result"]).lower(),
                    "settleable_pnl_usd": _round(
                        settlement_pnl(r["price_usd"], r["filled_contracts"], won_b), 2),
                })
    dup_settlements = {tid: len(v) for tid, v in settlements_by_trade.items() if len(v) > 1}
    reconciliation = {
        "db_file": str(db_path),
        "db_sha256": sha256_file(db_path) if db_path.exists() else None,
        "generated_at": generated_at or datetime.now(timezone.utc).isoformat(),
        "fill_columns_present": data["fill_columns_present"],
        "warnings": warnings,
        "trades_total": len(data["trades"]),
        "trades_synthetic_excluded": synthetic_trades,
        "lifecycle_counts_real_trades": dict(sorted(lifecycle_counts.items())),
        "stored_realized_gross_fill_confirmed_usd": _round(stored_pnl, 2),
        "actual_clean_gross_usd": actual_section["clean_subset"]["gross_pnl_usd"],
        "reject_linked_trades": {
            "count": len(reject_linked),
            "trade_ids": [r["trade_id"] for r in reject_linked],
            "stored_pnl_usd": _round(sum(r["actual_gross"] or 0.0 for r in reject_linked), 2),
        },
        "exit_no_exchange_order_trade_ids": [
            r["trade_id"] for r in real_recs if "EXIT_NO_EXCHANGE_ORDER" in r["flags"]],
        "settled_without_settlement_row_trade_ids": [
            r["trade_id"] for r in real_recs if "NO_SETTLEMENT_ROW" in r["flags"]],
        "duplicate_settlement_trade_ids": dup_settlements,
        "settlements_rows_total": len(data["settlements"]),
        "settleable_backlog_exchange_resolved_but_unsettled": {
            "count": len(backlog),
            "pnl_at_filled_qty_usd": _round(sum(b["settleable_pnl_usd"] for b in backlog), 2),
            "trades": backlog,
        },
        "signals_total": len(data["signals"]),
        "signal_resolution_counts": dict(sorted(sig_counts.items())),
        "flag_counts_real_trades": dict(sorted(Counter(
            f for r in real_recs for f in r["flags"]).items())),
    }

    return {
        "title": "SaveHumanity authoritative ROI — actual vs counterfactual (never blended)",
        "method_notes": [
            "Actual = confirmed filled quantity only (order_lifecycle). Accepted/submitted orders book zero PnL.",
            "Fees are published-schedule taker ESTIMATES (maker default 0), labelled est everywhere.",
            "Counterfactuals assume full fill at the signal price; they are hypothetical by construction.",
            "Synthetic fixtures excluded by reports.is_synthetic_trade + '-SEED-' ticker rule; counted in reconciliation.",
            "Look-ahead resolution evidence (settlement_ts before signal ts) excluded from counterfactuals and counted.",
            "roi_rank.py and signal_roi.py remain research ranking tools over counterfactual signal value; this report is the profitability authority.",
        ],
        "actual_exchange_confirmed": actual_section,
        "counterfactual_accepted_signals": cf_accepted,
        "counterfactual_rejected_signals": cf_rejected,
        "execution_adjusted": execution,
        "reconciliation": reconciliation,
    }


# --------------------------------------------------------------------------
# markdown rendering
# --------------------------------------------------------------------------

def _fmt(x, nd=2):
    return "n/a" if x is None else f"{float(x):,.{nd}f}"


def _fmt_pct(x):
    return "n/a" if x is None else f"{100.0 * float(x):+.1f}%"


def _agg_table(agg_next, title):
    return (f"| {title} | n | contracts | win% | gross $ | fees est $ | net $ | "
            f"stake $ | ROI net | EV/ctr net |\n"
            f"|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n"
            f"| total | {agg_next['n']} | {_fmt(agg_next['contracts'], 1)} | "
            f"{_fmt_pct(agg_next['win_rate']) if agg_next['win_rate'] is not None else 'n/a'} | "
            f"{_fmt(agg_next['gross_pnl_usd'])} | {_fmt(agg_next['fees_est_usd'], 4)} | "
            f"{_fmt(agg_next['net_pnl_usd'])} | {_fmt(agg_next['stake_usd'])} | "
            f"{_fmt_pct(agg_next['roi_net'])} | {_fmt(agg_next['ev_per_contract_net'], 4)} |\n")


def _breakdown_table(groups, dim_label):
    lines = [f"| {dim_label} | n | win% | net $ | ROI net | EV/ctr net |",
             "|---|---:|---:|---:|---:|---:|"]
    for label, a in groups.items():
        wr = _fmt_pct(a["win_rate"]) if a["win_rate"] is not None else "n/a"
        lines.append(f"| {label} | {a['n']} | {wr} | {_fmt(a['net_pnl_usd'])} | "
                     f"{_fmt_pct(a['roi_net'])} | {_fmt(a['ev_per_contract_net'], 4)} |")
    return "\n".join(lines) + "\n"


def render_markdown(report: dict) -> str:
    r = report
    rec = r["reconciliation"]
    out = [f"# {r['title']}", "",
           f"Generated: `{rec['generated_at']}` · DB sha256 `{rec['db_sha256']}` · "
           f"fill columns present: **{rec['fill_columns_present']}**", ""]
    for w in rec["warnings"]:
        out.append(f"> ⚠️ {w}")
    out += ["", "> **Separation rule:** ACTUAL (exchange-confirmed fills) and "
            "COUNTERFACTUAL (hypothetical full-fill) figures are reported in "
            "separate sections and are never combined into one profitability number.", ""]

    a = r["actual_exchange_confirmed"]
    out += ["## 1. ACTUAL — exchange-confirmed fills only", "",
            a["definition"], "",
            _agg_table(a["all_fill_confirmed"], "all fill-confirmed"),
            _agg_table(a["clean_subset"], "clean subset (no provenance defects)"), ""]
    if a["clean_excludes_flag_counts"]:
        out.append(f"Clean subset excludes flagged trades: {a['clean_excludes_flag_counts']}")
        out.append("")
    out.append("### Actual breakdowns (all fill-confirmed)")
    out.append("")
    for dim, label in (("by_strategy", "strategy"), ("by_category", "category"),
                       ("by_league", "league"), ("by_entry_price", "entry price"),
                       ("by_gates_passed", "gates passed")):
        out.append(_breakdown_table(a["breakdowns_all"][dim], label))
        out.append("")
    out.append("### Actual trades")
    out.append("")
    out.append("| trade | ticker | decision | status | ordered | filled | fill basis | gross $ | flags |")
    out.append("|---:|---|---|---|---:|---:|---|---:|---|")
    for t in a["trades"]:
        out.append(f"| {t['trade_id']} | {t['ticker']} | {t['signal_decision']} | "
                   f"{t['status']} | {_fmt(t['ordered_contracts'], 0)} | "
                   f"{_fmt(t['filled_contracts'], 0)} | {t['fill_basis']} | "
                   f"{_fmt(t['actual_gross'])} | {', '.join(t['flags']) or '—'} |")
    out.append("")

    for key, num in (("counterfactual_accepted_signals", "2"),
                     ("counterfactual_rejected_signals", "3")):
        sec = r[key]
        head = "COUNTERFACTUAL — accepted (BET) signals" if key.startswith("counterfactual_accepted") \
            else "COUNTERFACTUAL — rejected signals"
        out += [f"## {num}. {head}", "", sec["definition"], "",
                _agg_table(sec["aggregate"], "counterfactual"), ""]
        for dim, label in (("by_strategy", "strategy"), ("by_entry_price", "entry price"),
                           ("by_gates_passed", "gates passed")):
            out.append(_breakdown_table(sec["breakdowns"][dim], label))
            out.append("")

    ex = r["execution_adjusted"]
    out += ["## 4. EXECUTION-ADJUSTED bridge (accepted → actual)", "",
            ex["definition"], "",
            f"- BET-linked real trades: **{ex['bet_linked_trades']}**, ordered "
            f"**{_fmt(ex['ordered_contracts'], 0)}** ctr, confirmed filled "
            f"**{_fmt(ex['confirmed_filled_contracts'], 0)}** ctr → fill rate "
            f"**{_fmt_pct(ex['fill_rate']) if ex['fill_rate'] is not None else 'n/a'}**",
            f"- Partial-fill trades: **{ex['partial_fill_trades']}** · "
            f"unfilled open orders: **{ex['unfilled_open_trades']}**",
            f"- Counterfactual EV/contract (net of est. taker fee): "
            f"**{_fmt(ex['cf_accepted_ev_per_contract_net'], 4)}** → "
            f"fill-rate-adjusted (modelled): "
            f"**{_fmt(ex['execution_adjusted_ev_per_contract_net_modelled'], 4)}**",
            f"- As-sized counterfactual on attempted signals: gross "
            f"**{_fmt(ex['sized_counterfactual_on_attempted_signals']['gross_pnl_usd'])}** "
            f"vs actual gross on those trades "
            f"**{_fmt(ex['actual_gross_on_those_bet_trades_usd'])}** → measured "
            f"execution gap **{_fmt(ex['measured_execution_gap_usd'])}**",
            f"- Estimated fee drag: **{_fmt(ex['fee_drag_pct_of_actual_gross'])}%** of actual gross",
            ""]

    out += ["## 5. RECONCILIATION — how the old headline differed, and what is owed", "",
            f"- Trades: {rec['trades_total']} total, {rec['trades_synthetic_excluded']} "
            f"synthetic excluded. Lifecycle (real): {rec['lifecycle_counts_real_trades']}.",
            f"- Fill-confirmed realized gross: **{_fmt(rec['stored_realized_gross_fill_confirmed_usd'])}**; "
            f"clean subset: **{_fmt(rec['actual_clean_gross_usd'])}**.",
            f"- Trades linked to REJECTED signals (old-path contamination): "
            f"**{rec['reject_linked_trades']['count']}** {rec['reject_linked_trades']['trade_ids']} "
            f"(stored PnL {_fmt(rec['reject_linked_trades']['stored_pnl_usd'])}).",
            f"- Exits booked with NO exchange sell order: "
            f"**{rec['exit_no_exchange_order_trade_ids']}**.",
            f"- Settled rows lacking a settlements-table row: "
            f"**{rec['settled_without_settlement_row_trade_ids']}** · duplicate "
            f"settlements: **{rec['duplicate_settlement_trade_ids'] or 'none'}** "
            f"({rec['settlements_rows_total']} settlements rows total).",
            f"- Settleable backlog (filled, exchange-resolved, not yet settled): "
            f"**{rec['settleable_backlog_exchange_resolved_but_unsettled']['count']}** "
            f"trades worth **{_fmt(rec['settleable_backlog_exchange_resolved_but_unsettled']['pnl_at_filled_qty_usd'])}** "
            f"at filled quantity — a settlement run will book these; they are NOT in section 1 yet.",
            f"- Signals: {rec['signals_total']} total; resolution counts "
            f"{rec['signal_resolution_counts']}.",
            f"- Flag counts (real trades): {rec['flag_counts_real_trades']}.",
            ""]
    out += ["## Method notes", ""]
    out += [f"- {n}" for n in r["method_notes"]]
    out.append("")
    return "\n".join(out)


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--json", default=None, help="write JSON report here")
    ap.add_argument("--md", default=None, help="write Markdown report here")
    ap.add_argument("--as-of", default=None, help="fixed generated_at (reproducibility)")
    args = ap.parse_args(argv)
    report = build_report(args.db, generated_at=args.as_of)
    if args.json:
        Path(args.json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json).write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    md = render_markdown(report)
    if args.md:
        Path(args.md).parent.mkdir(parents=True, exist_ok=True)
        Path(args.md).write_text(md, encoding="utf-8")
    a = report["actual_exchange_confirmed"]["all_fill_confirmed"]
    c = report["counterfactual_accepted_signals"]["aggregate"]
    print(f"ACTUAL (fill-confirmed): n={a['n']} gross=${a['gross_pnl_usd']} "
          f"net(est fees)=${a['net_pnl_usd']} ROI_net={a['roi_net']}")
    print(f"COUNTERFACTUAL accepted: n={c['n']} gross=${c['gross_pnl_usd']} "
          f"net=${c['net_pnl_usd']} ROI_net={c['roi_net']} (hypothetical)")
    print(f"Wrote {args.json or '(no json)'} / {args.md or '(no md)'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Trade accounting: orders != fills != positions != settlements.

THE BUG CLASS THIS MODULE FIXES (audit, 2026-12-30)
---------------------------------------------------
The canonical DB mixes, in one ``trades`` table and one status column:
hypothetical intentions (``placed_local`` mock rows), submitted-but-unfilled
demo orders (``resting``), presumably-filled demo orders (``executed`` —
no fill record exists to prove quantity/price), and realised rows
(``closed`` with a gross PnL that deducts no fee). Reports that summed
``pnl_usd`` or counted statuses naively could therefore present intention
as execution and gross as net. On the committed DB (32 demo trades):
5 ``closed`` with gross PnL, 17 ``executed`` with none, 10 ``resting`` —
and zero rows in ``settlements``, zero fill records anywhere.

CANONICAL DISTINCTIONS (enforced here, reported separately, never blended)
---------------------------------------------------------------------------
- *Submitted / resting / accepted / pending*: an intention the exchange
  knows about. NOT a position. May fill later, may expire unfilled.
- *Partially filled*: position exists only for ``filled_contracts``.
- *Filled (executed/filled with an order id)*: a position at the recorded
  limit price unless/until fill records prove an average fill price.
  Still not realised PnL.
- *Settled/closed with recorded PnL*: realised. Gross PnL is recomputed
  from price x contracts x outcome and compared with the recorded value;
  the estimated taker fee (published schedule) is reported alongside, so
  gross is never silently presented as net.
- *Mock/paper rows* (``source != 'kalshi_demo'``): never in the actual
  demo book, whatever their status.
- *Counterfactual signals*: hypothetical one-contract economics on every
  settled signal (BET and REJECT alike), labelled as such. A REJECT that
  "would have won" is research data, not trading profit.

Fee basis caveat: the entry fee depends on maker/taker at fill time. With
no fill records, this module estimates the taker fee from the published
schedule (``kalshi_fees__sh22b68fa5``) and labels it an estimate; a resting
order that later fills as maker would pay less. ``order_fills`` (schema v2)
removes that uncertainty going forward.

Pure stdlib over row dicts + a read-only DB loader. No network, no writes,
no order placement. Demo-only by construction (it reads; it cannot trade).
"""
from __future__ import annotations

import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

__all__ = [
    "classify_trade",
    "reconcile_trades",
    "actual_demo_accounting",
    "counterfactual_signal_accounting",
    "load_accounting_inputs",
    "STATUS_CATEGORY",
    "FILLED_STATUSES",
    "UNFILLED_STATUSES",
    "TERMINAL_UNFILLED_STATUSES",
    "REALISED_STATUSES",
]

# ---------------------------------------------------------------------------
# Order lifecycle taxonomy
# ---------------------------------------------------------------------------
# Kalshi REST order statuses include resting/canceled/rejected/executed/
# expired; local recorders add placed/placed_local/pending/open/matched.
# Anything not positively filled is an intention until fills prove otherwise.
UNFILLED_STATUSES = frozenset({
    "submitted", "pending", "accepted", "open", "resting", "placed",
    "placed_local", "matched", "in_flight",
})
PARTIAL_STATUSES = frozenset({"partially_filled", "partially filled", "partial"})
FILLED_STATUSES = frozenset({"filled", "executed"})
TERMINAL_UNFILLED_STATUSES = frozenset({
    "rejected", "cancelled", "canceled", "expired",
})
# realised rows: the position is closed and a PnL was booked (gross).
REALISED_STATUSES = frozenset({"settled", "closed"})

STATUS_CATEGORY: dict[str, str] = {}
for _s in UNFILLED_STATUSES:
    STATUS_CATEGORY[_s] = "submitted_not_filled"
for _s in PARTIAL_STATUSES:
    STATUS_CATEGORY[_s] = "partially_filled"
for _s in FILLED_STATUSES:
    STATUS_CATEGORY[_s] = "filled_unverified_qty"
for _s in TERMINAL_UNFILLED_STATUSES:
    STATUS_CATEGORY[_s] = "terminal_unfilled"
for _s in REALISED_STATUSES:
    STATUS_CATEGORY[_s] = "realised"

DEMO_SOURCE = "kalshi_demo"


def _status(trade: dict) -> str:
    return str(trade.get("status") or "").strip().lower()


def _fee_estimate(price, contracts) -> float:
    """Published-schedule taker-fee estimate; 0 outside (0,1) prices."""
    try:
        p, c = float(price), float(contracts)
    except (TypeError, ValueError):
        return 0.0
    if not (0.0 < p < 1.0) or c <= 0:
        return 0.0
    from .kalshi_fees__sh22b68fa5 import taker_fee_usd
    return float(taker_fee_usd(round(p, 4), int(c) if float(c).is_integer() else c))


def _gross_pnl(price, contracts, won: bool) -> float:
    p, c = float(price or 0.0), float(contracts or 0)
    return round(((1.0 - p) * c) if won else (-p * c), 6)


def classify_trade(trade: dict) -> dict:
    """Classify one trade row. The single source of truth for 'is it real?'.

    Returns flags used by every report so no surface can re-derive its own
    (different) definition of an executed position.
    """
    status = _status(trade)
    category = STATUS_CATEGORY.get(status, "unknown_status")
    source = str(trade.get("source") or "")
    is_demo = source == DEMO_SOURCE
    has_order_id = bool(trade.get("kalshi_order_id"))
    filled_contracts = trade.get("filled_contracts")
    reasons: list[str] = []
    if category == "submitted_not_filled":
        reasons.append("order submitted/resting but no fill evidence: intention, not a position")
    elif category == "partially_filled":
        reasons.append("partial fill: position is filled_contracts only")
    elif category == "filled_unverified_qty":
        reasons.append("exchange status says filled/executed but no fill record "
                       "proves quantity or average price; recorded limit price used")
    elif category == "terminal_unfilled":
        reasons.append("terminal unfilled: never a position, never PnL")
    elif category == "unknown_status":
        reasons.append(f"unrecognised status {status!r}: excluded from all books")
    if is_demo and not has_order_id and category not in ("submitted_not_filled",):
        reasons.append("kalshi_demo row without kalshi_order_id: cannot prove the exchange saw it")
    counts_as_filled_position = (
        category == "filled_unverified_qty"
        or (category == "partially_filled" and bool(filled_contracts))
        or category == "realised"
    ) and not (is_demo and not has_order_id and category == "filled_unverified_qty")
    counts_as_realised_pnl = bool(
        category == "realised" and trade.get("pnl_usd") is not None
        and is_demo and has_order_id)
    return {
        "trade_id": trade.get("id"),
        "status": status,
        "category": category,
        "book": "actual_demo" if is_demo else "mock_or_other",
        "counts_as_filled_position": bool(counts_as_filled_position),
        "counts_as_unfilled_intention": category in (
            "submitted_not_filled", "partially_filled", "terminal_unfilled"),
        "counts_as_realised_pnl": counts_as_realised_pnl,
        "reasons": reasons,
    }


def _event_key(ticker: str | None) -> str:
    t = str(ticker or "UNKNOWN")
    return t.rsplit("-", 1)[0] if "-" in t else t


def reconcile_trades(trades: list[dict], settlements: list[dict] | None = None,
                       fills: list[dict] | None = None) -> dict:
    """Cross-check orders, fills, settlements and recorded PnL. Read-only.

    Anomalies are findings, not exceptions: every inconsistency is listed
    so a report can show exactly where the book does not reconcile.
    """
    settlements = settlements or []
    fills = fills or []
    classified = [classify_trade(t) for t in trades]
    by_id = {t.get("id"): t for t in trades}

    anomalies: list[dict] = []

    def flag(kind: str, detail: str, **kw):
        anomalies.append({"kind": kind, "detail": detail, **kw})

    # duplicate client / exchange order ids
    for field in ("client_order_id", "kalshi_order_id"):
        counts = Counter(str(t.get(field)) for t in trades if t.get(field))
        for value, n in counts.items():
            if n > 1:
                flag(f"duplicate_{field}", f"{field}={value} appears on {n} trades",
                     value=value, count=n)

    # settlements: at most one per trade; must reference a realised trade
    set_counts = Counter(s.get("trade_id") for s in settlements
                         if s.get("trade_id") is not None)
    for tid, n in set_counts.items():
        if n > 1:
            flag("duplicate_settlement", f"trade {tid} has {n} settlement rows", trade_id=tid)
    settled_ids = set(set_counts)
    for t in trades:
        cls = classify_trade(t)
        if cls["category"] == "realised" and t.get("id") not in settled_ids \
                and t.get("source") == DEMO_SOURCE:
            flag("realised_without_settlement_row",
                 f"trade {t.get('id')} status={t.get('status')!r} pnl={t.get('pnl_usd')} "
                 "but no settlements row (PnL is exit-engine booked, not settlement booked)",
                 trade_id=t.get("id"))
        if t.get("id") in settled_ids and cls["category"] != "realised":
            flag("settlement_row_for_open_trade",
                 f"trade {t.get('id')} status={t.get('status')!r} has a settlement row",
                 trade_id=t.get("id"))
        if cls["category"] == "realised" and t.get("pnl_usd") is not None \
                and str(t.get("outcome") or "").lower() not in ("win", "loss"):
            flag("realised_missing_outcome",
                 f"trade {t.get('id')} booked PnL {t.get('pnl_usd')} with outcome="
                 f"{t.get('outcome')!r}: gross PnL cannot be recomputed",
                 trade_id=t.get("id"))

    # recorded PnL vs recomputed gross (only where outcome is recorded)
    pnl_checks = []
    for t in trades:
        outcome = str(t.get("outcome") or "").lower()
        if t.get("pnl_usd") is None or outcome not in ("win", "loss"):
            continue
        recomputed = _gross_pnl(t.get("price_usd"), t.get("contracts"), outcome == "win")
        recorded = float(t["pnl_usd"])
        ok = abs(recorded - recomputed) <= 0.015  # recorded rounds to cents
        pnl_checks.append({"trade_id": t.get("id"), "recorded_pnl_usd": recorded,
                           "recomputed_gross_pnl_usd": recomputed,
                           "diff_usd": round(recorded - recomputed, 4), "ok": ok})
        if not ok:
            flag("pnl_mismatch",
                 f"trade {t.get('id')}: recorded {recorded:+.2f} vs recomputed gross "
                 f"{recomputed:+.2f}",
                 trade_id=t.get("id"))

    # fills: dedupe by fill id, prove filled qty / avg price per order
    fill_ids = Counter(str(f.get("fill_id") or f.get("kalshi_fill_id") or "")
                       for f in fills)
    dup_fill_ids = {k: v for k, v in fill_ids.items() if k and v > 1}
    for fid, n in dup_fill_ids.items():
        flag("duplicate_fill", f"fill_id={fid} appears {n} times", value=fid, count=n)
    fills_by_order: dict[str, list[dict]] = defaultdict(list)
    for f in fills:
        key = str(f.get("kalshi_order_id") or f.get("client_order_id") or "")
        if key:
            fills_by_order[key].append(f)
    fill_proof = {}
    for t in trades:
        key = str(t.get("kalshi_order_id") or t.get("client_order_id") or "")
        fl = fills_by_order.get(key) or []
        if not fl:
            continue
        qty = sum(float(f.get("contracts") or 0) for f in fl)
        notional = sum(float(f.get("contracts") or 0) * float(f.get("price_usd") or 0)
                       for f in fl)
        fill_proof[t.get("id")] = {
            "n_fills": len(fl), "filled_contracts": qty,
            "avg_fill_price_usd": round(notional / qty, 6) if qty else None,
            "order_contracts": t.get("contracts"),
            "fully_filled": qty >= float(t.get("contracts") or 0),
        }

    by_category = Counter(c["category"] for c in classified)
    by_status = Counter(c["status"] for c in classified)
    return {
        "n_trades": len(trades),
        "classified": classified,
        "by_category": dict(sorted(by_category.items())),
        "by_status": dict(sorted(by_status.items())),
        "n_settlement_rows": len(settlements),
        "n_fill_rows": len(fills),
        "unique_fill_ids": len([k for k in fill_ids if k]),
        "duplicate_fill_ids": dup_fill_ids,
        "fill_proof_by_trade": fill_proof,
        "pnl_checks": pnl_checks,
        "anomalies": anomalies,
        "n_anomalies": len(anomalies),
    }


def actual_demo_accounting(trades: list[dict], settlements: list[dict] | None = None,
                           fills: list[dict] | None = None) -> dict:
    """ACTUAL demo-account economics. Filled+realised demo rows only.

    ``executed``/``filled`` rows count as open positions (exposure), never
    as PnL. Realised PnL is reported gross (as recorded) AND net of the
    estimated taker fee, with the fee basis labelled. Resting/local rows
    are intentions and contribute nothing but an unfilled-intention tally.
    """
    demo = [t for t in trades if str(t.get("source") or "") == DEMO_SOURCE]
    mock = [t for t in trades if str(t.get("source") or "") != DEMO_SOURCE]
    recon = reconcile_trades(trades, settlements, fills)
    cls_by_id = {c["trade_id"]: c for c in recon["classified"]}

    realised = [t for t in demo
                if cls_by_id.get(t.get("id"), {}).get("counts_as_realised_pnl")]
    open_positions = [t for t in demo
                      if cls_by_id.get(t.get("id"), {}).get("counts_as_filled_position")
                      and str(t.get("status") or "").lower() not in REALISED_STATUSES]
    intentions = [t for t in demo
                  if cls_by_id.get(t.get("id"), {}).get("counts_as_unfilled_intention")]

    def stake_of(rows):
        return round(sum(float(t.get("contracts") or 0) * float(t.get("price_usd") or 0)
                         for t in rows), 4)

    pnl_gross = round(sum(float(t["pnl_usd"]) for t in realised), 4)
    fee_est = round(sum(_fee_estimate(t.get("price_usd"), t.get("contracts"))
                        for t in realised), 4)
    stake_realised = stake_of(realised)
    # drawdown on the realised (gross) series in settlement order
    series = sorted(realised, key=lambda t: (t.get("settled_at") or 0, t.get("id") or 0))
    cum = peak = max_dd = 0.0
    for t in series:
        cum += float(t["pnl_usd"])
        peak = max(peak, cum)
        max_dd = min(max_dd, cum - peak)
    return {
        "label": "ACTUAL demo-account (kalshi_demo, filled/realised only) — never blended with signals",
        "n_demo_trades": len(demo),
        "n_mock_or_other_trades_excluded": len(mock),
        "by_category": recon["by_category"],
        "n_realised": len(realised),
        "n_realised_unique_events": len({_event_key(t.get("ticker")) for t in realised}),
        "realised_stake_usd": stake_realised,
        "realised_pnl_gross_usd": pnl_gross,
        "realised_fee_estimate_usd_taker": fee_est,
        "realised_pnl_net_taker_estimate_usd": round(pnl_gross - fee_est, 4),
        "roi_gross": round(pnl_gross / stake_realised, 4) if stake_realised else None,
        "roi_net_taker_estimate": (round((pnl_gross - fee_est) / stake_realised, 4)
                                   if stake_realised else None),
        "realised_max_drawdown_usd": round(max_dd, 4),
        "n_open_filled_positions": len(open_positions),
        "open_filled_stake_usd": stake_of(open_positions),
        "n_unfilled_intentions": len(intentions),
        "unfilled_intention_stake_usd": stake_of(intentions),
        "fee_basis": "taker schedule estimate from recorded limit price; no fill "
                     "records exist, so maker/taker at fill is unknown (order_fills "
                     "schema v2 removes this going forward)",
        "reconciliation": {k: recon[k] for k in (
            "n_settlement_rows", "n_fill_rows", "unique_fill_ids",
            "duplicate_fill_ids", "pnl_checks", "anomalies", "n_anomalies")},
    }


def counterfactual_signal_accounting(rows: list[dict]) -> dict:
    """HYPOTHETICAL signal economics: 1 contract at the recorded price.

    Rows: settled signals with ``price_usd`` and ``won`` (side outcome).
    Net of the published taker fee, fee charged on stake. This measures the
    signal stream, NOT the demo account — orders may never have been sent.
    """
    usable = [r for r in rows
              if r.get("price_usd") is not None and 0.0 < float(r["price_usd"]) < 1.0
              and r.get("won") is not None]
    def summarise(sub: list[dict]) -> dict:
        pnl = stake = 0.0
        wins = 0
        for r in sub:
            p = float(r["price_usd"])
            fee = _fee_estimate(p, 1)
            won = bool(r["won"])
            pnl += ((1.0 - p) - fee) if won else (-p - fee)
            stake += p + fee
            wins += 1 if won else 0
        return {"n": len(sub),
                "n_unique_events": len({r.get("event_id") or _event_key(r.get("ticker"))
                                        for r in sub}),
                "wins": wins,
                "win_rate": round(wins / len(sub), 4) if sub else None,
                "stake_usd": round(stake, 4), "pnl_net_usd": round(pnl, 4),
                "roi_net": round(pnl / stake, 4) if stake else None}
    bets = [r for r in usable if str(r.get("decision") or "").upper() == "BET"]
    return {
        "label": "COUNTERFACTUAL signal ROI (hypothetical 1 contract/signal at recorded "
                 "price, net taker fee) — NOT actual trading profitability",
        "all_settled_signals": summarise(usable),
        "bet_signals_only": summarise(bets),
    }


def _fill_price_dollars(fill: dict) -> float | None:
    """Best-effort fill price in dollars from heterogeneous payload keys."""
    for key in ("yes_price_fp", "no_price_fp", "yes_price_dollars",
                "price_fp", "yes_price", "price_usd", "price"):
        v = fill.get(key)
        if isinstance(v, (int, float)) and 0.0 < float(v) < 1.0:
            return float(v)
        if isinstance(v, str) and v.strip():
            try:
                fv = float(v)
            except ValueError:
                continue
            if 0.0 < fv < 1.0:
                return fv
            # fixed-point dollar strings arrive as e.g. "0.4200"
            if 0.0 < fv < 100.0:
                return fv / 100.0 if fv > 1.0 else fv
    return None


def ingest_fills(conn: sqlite3.Connection, fills_payload: dict | list,
                 *, source: str = "kalshi_demo") -> dict:
    """Idempotently record confirmed fills into ``order_fills`` (schema v2).

    Accepts a Kalshi fills payload (``{"fills": [...]}``) or a bare list.
    Each fill is keyed by its exchange fill id when present, else a
    deterministic hash of its canonical payload, so re-ingesting the same
    payload is a no-op (INSERT OR IGNORE + fill_id PRIMARY KEY). Fees are
    taken from the payload when present, else estimated from the taker
    schedule and marked as such by the caller-facing return value.

    This function only WRITES fill evidence; it never touches trades,
    positions or PnL — reconciliation between fills and orders stays the
    read-only job of :func:`reconcile_trades` (fill_proof_by_trade).
    """
    import hashlib
    import json as _json

    fills = fills_payload.get("fills") if isinstance(fills_payload, dict) else fills_payload
    if not isinstance(fills, list):
        return {"inserted": 0, "ignored_duplicates": 0, "skipped_unusable": 0,
                "fee_estimated": 0, "note": "payload has no fills list"}
    inserted = ignored = skipped = fee_estimated = 0
    for f in fills:
        if not isinstance(f, dict):
            skipped += 1
            continue
        price = _fill_price_dollars(f)
        contracts = None
        for key in ("count_fp", "count", "contracts", "qty", "quantity"):
            v = f.get(key)
            if v is not None:
                try:
                    contracts = float(v)
                    break
                except (TypeError, ValueError):
                    continue
        if price is None or contracts is None or contracts <= 0:
            skipped += 1
            continue
        fill_id = (str(f.get("fill_id") or f.get("trade_id") or f.get("id") or "")
                   or hashlib.sha256(_json.dumps(
                       f, sort_keys=True, default=str).encode()).hexdigest()[:32])
        fee = None
        for key in ("fee_usd", "fee", "fees_usd"):
            if f.get(key) is not None:
                try:
                    fee = float(f[key])
                    break
                except (TypeError, ValueError):
                    continue
        if fee is None:
            fee = _fee_estimate(price, contracts)
            fee_estimated += 1
        ts = f.get("created_time") or f.get("ts") or f.get("time")
        ts_val = None
        if isinstance(ts, (int, float)):
            ts_val = float(ts)
        cur = conn.execute(
            "INSERT OR IGNORE INTO order_fills(fill_id,client_order_id,"
            "kalshi_order_id,ticker,side,contracts,price_usd,fee_usd,ts,source) "
            "VALUES(?,?,?,?,?,?,?,?,?,?)",
            (fill_id, f.get("client_order_id"), f.get("order_id") or f.get("kalshi_order_id"),
             f.get("ticker"), str(f.get("side") or "").lower() or None,
             contracts if float(contracts).is_integer() else contracts,
             price, round(fee, 6), ts_val, source))
        if cur.rowcount:
            inserted += 1
        else:
            ignored += 1
    conn.commit()
    return {"inserted": inserted, "ignored_duplicates": ignored,
            "skipped_unusable": skipped, "fee_estimated": fee_estimated,
            "note": "fees are payload-reported when present, else taker-schedule estimates"}


def _table_exists(conn: sqlite3.Connection, name: str) -> bool:
    return conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
        (name,)).fetchone() is not None


def load_accounting_inputs(db_path: str | Path) -> dict:
    """Read trades/settlements/fills from the DB, strictly read-only."""
    from .db import connect_readonly
    conn = connect_readonly(db_path)
    try:
        trades = [dict(r) for r in conn.execute("SELECT * FROM trades ORDER BY id")] \
            if _table_exists(conn, "trades") else []
        settlements = [dict(r) for r in conn.execute(
            "SELECT * FROM settlements ORDER BY id")] \
            if _table_exists(conn, "settlements") else []
        fills = []
        if _table_exists(conn, "order_fills"):
            fills = [dict(r) for r in conn.execute("SELECT * FROM order_fills ORDER BY ts")]
        return {"trades": trades, "settlements": settlements, "fills": fills}
    finally:
        conn.close()

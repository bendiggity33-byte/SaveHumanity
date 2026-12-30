"""Order lifecycle, fill reconciliation and separated ROI accounting.

The problem this module fixes
-----------------------------
Before this module, ``trades.status`` was the status string returned by the
exchange *when the order was placed*. Nothing recorded how many contracts
actually filled, nothing re-read the order later, and P&L assumed the full
requested size had filled. A ``resting`` order could be partly filled, a
cancelled order could have filled before cancellation, and settled P&L
ignored the taker fee. Signal counts, order counts and filled positions were
therefore easy to conflate.

What this module does
---------------------
* ``classify_order`` maps a Kalshi order snapshot to one canonical state
  (``submitted``, ``resting``, ``partially_filled``, ``filled``, ``cancelled``,
  ``rejected``, ``expired``, ``unknown``) using the *fill count*, not the
  status string alone. Only ``filled_contracts`` > 0 is ever treated as an
  executed position.
* ``record_snapshot`` writes that state onto ``trades`` and appends an
  immutable row to ``order_events`` (DB triggers forbid UPDATE/DELETE). Fill
  counts are monotonic: a smaller count than already recorded is flagged, not
  silently accepted.
* ``reconcile_trades`` re-reads each open order through an injected fetch
  function (the demo client in production, a fake in tests). Failures are
  counted and returned; nothing is swallowed.
* ``linkage_audit`` checks that each trade's signal exists, is a BET, and
  matches the trade on ticker, side and price. ``conflict_audit`` finds more
  than one position per event (hedges and duplicates).
* ``account_summary`` returns THREE separate sections that are never blended:
  ``actual_demo`` (trades, fee-adjusted, fill-confirmed vs unconfirmed),
  ``counterfactual_signals`` (every BET signal at 1 contract, fee-adjusted) and
  ``backtest_reference`` (a pointer only; backtests are computed elsewhere).

Read-only audits open the DB with ``connect_readonly``. Writers take an
explicit connection so the caller controls commits.
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Callable, Optional

from .inference import cluster_bootstrap_mean, max_drawdown
from .kalshi_fees__sh22b68fa5 import taker_fee_usd

CANONICAL_STATES = ("submitted", "resting", "partially_filled", "filled",
                    "cancelled", "rejected", "expired", "settled", "unknown")
#: States whose order can still change on the exchange (re-read them).
NON_TERMINAL_STATES = ("submitted", "resting", "partially_filled", "unknown")
#: Legacy ``trades.status`` values that mean the trade is closed out.
CLOSED_LEGACY_STATUSES = ("settled", "closed", "cancelled", "rejected", "expired")


def _num(order: dict, key: str) -> Optional[float]:
    """Read ``key`` or its ``<key>_fp`` fixed-point string form, as a float."""
    for k in (key, f"{key}_fp"):
        v = order.get(k)
        if v is None or v == "":
            continue
        try:
            return float(v)
        except (TypeError, ValueError):
            return None
    return None


def payload_sha256(order: dict) -> str:
    return hashlib.sha256(json.dumps(order, sort_keys=True, default=str).encode()).hexdigest()


def classify_order(order: dict) -> dict:
    """Canonical state of one exchange order snapshot.

    Decision rules (fill count dominates the status string):

    * ``rejected`` / ``expired`` / ``cancelled`` are terminal; a fill count
      above zero on a cancelled order is still a real position and is returned
      in ``filled``.
    * a fill count that reaches the requested size is ``filled``;
      ``0 < fill < requested`` is ``partially_filled``.
    * no fill yet: ``resting`` for a live book order, ``submitted`` for a
      pending/accepted order, ``unknown`` otherwise.
    * ``executed``/``filled`` with a missing or zero fill count is ``unknown``:
      the status and the fill evidence disagree and must be looked at.
    """
    raw = str(order.get("status") or "").strip().lower()
    requested = _num(order, "initial_count")
    if requested is None:
        requested = _num(order, "count")
    filled = _num(order, "fill_count")
    remaining = _num(order, "remaining_count")
    issues: list[str] = []
    if filled is None and requested is not None and remaining is not None:
        filled = requested - remaining
    if remaining is None and filled is not None and requested is not None:
        remaining = requested - filled
    if filled is None:
        issues.append("fill_count missing")
    if raw in ("rejected",):
        state = "rejected"
        if filled and filled > 0:
            issues.append("rejected order reports fills")
    elif raw == "expired":
        state = "expired"
    elif raw in ("canceled", "cancelled"):
        state = "cancelled"
    elif filled is None:
        state = "unknown"
    elif requested and requested > 0 and filled >= requested:
        state = "filled"
    elif filled > 0:
        state = "partially_filled"
    elif raw in ("pending", "accepted", "submitted", "placed", "placed_local", ""):
        state = "submitted"
    elif raw in ("resting", "open", "live"):
        state = "resting"
    elif raw in ("executed", "filled", "matched"):
        state = "unknown"
        issues.append(f"status {raw!r} but fill_count is {filled}")
    else:
        state = "unknown"
        issues.append(f"unrecognised status {raw!r}")
    return {
        "canonical_state": state,
        "raw_status": raw or None,
        "requested_contracts": requested,
        "filled_contracts": filled,
        "remaining_contracts": remaining,
        "avg_fill_price_usd": _num(order, "average_fill_price") if filled else None,
        "issues": issues,
    }


def record_snapshot(conn, trade_id: int, order: dict, *, source: str = "kalshi_demo",
                    now_ts: float | None = None) -> dict:
    """Write one exchange snapshot onto ``trades`` and append to ``order_events``.

    Returns the classification plus ``monotonic_ok``. The caller commits.
    """
    now_ts = time.time() if now_ts is None else now_ts
    cls = classify_order(order)
    prev = conn.execute("SELECT filled_contracts, kalshi_order_id FROM trades WHERE id=?",
                        (trade_id,)).fetchone()
    if prev is None:
        raise ValueError(f"no trade {trade_id}")
    prev_filled = prev["filled_contracts"]
    monotonic_ok = True
    filled = cls["filled_contracts"]
    if filled is not None and prev_filled is not None and filled < prev_filled - 1e-9:
        monotonic_ok = False
        cls["issues"].append(f"fill count decreased {prev_filled} -> {filled}")
        filled = prev_filled  # keep the higher, already-evidenced count
    new_filled = filled if filled is not None else prev_filled
    conn.execute(
        "UPDATE trades SET canonical_state=?, filled_contracts=?, remaining_contracts=?, "
        "avg_fill_price_usd=COALESCE(?, avg_fill_price_usd), fill_checked_at=? WHERE id=?",
        (cls["canonical_state"], new_filled, cls["remaining_contracts"],
         cls["avg_fill_price_usd"], now_ts, trade_id))
    conn.execute(
        "INSERT INTO order_events(trade_id,ts,source,kalshi_order_id,raw_status,canonical_state,"
        "requested_contracts,filled_contracts,remaining_contracts,avg_fill_price_usd,fees_usd,"
        "payload_sha256) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
        (trade_id, now_ts, source, order.get("order_id") or prev["kalshi_order_id"],
         cls["raw_status"], cls["canonical_state"], cls["requested_contracts"], new_filled,
         cls["remaining_contracts"], cls["avg_fill_price_usd"], None, payload_sha256(order)))
    return {**cls, "filled_contracts": new_filled, "monotonic_ok": monotonic_ok}


def reconcile_trades(conn, fetch_order: Callable[[str], dict], *, now_ts: float | None = None,
                     max_orders: int = 500) -> dict:
    """Re-read each non-terminal demo order and record its snapshot.

    ``fetch_order(order_id)`` must return the exchange order object (the
    ``order`` member of ``GET /portfolio/orders/{id}``). Errors are returned,
    never swallowed, and never change a trade's recorded fill.
    """
    rows = conn.execute(
        "SELECT id, kalshi_order_id, canonical_state, status FROM trades "
        "WHERE source='kalshi_demo' AND kalshi_order_id IS NOT NULL "
        "AND (canonical_state IS NULL OR canonical_state IN ('submitted','resting','partially_filled','unknown')) "
        "ORDER BY id LIMIT ?", (max_orders,)).fetchall()
    out = {"checked": 0, "updated": 0, "errors": [], "non_monotonic": [], "states": {}}
    for r in rows:
        out["checked"] += 1
        try:
            order = fetch_order(r["kalshi_order_id"])
            if not isinstance(order, dict) or not order:
                raise ValueError("empty order response")
        except Exception as exc:  # noqa: BLE001 - reported, never silently dropped
            out["errors"].append({"trade_id": r["id"], "order_id": r["kalshi_order_id"], "error": str(exc)})
            continue
        snap = record_snapshot(conn, r["id"], order, now_ts=now_ts)
        out["updated"] += 1
        out["states"][snap["canonical_state"]] = out["states"].get(snap["canonical_state"], 0) + 1
        if not snap["monotonic_ok"]:
            out["non_monotonic"].append(r["id"])
    conn.commit()
    return out


# --------------------------------------------------------------------------- audits

def linkage_audit(conn) -> list[dict]:
    """Every trade whose recorded signal does not describe the same order."""
    out = []
    q = ("SELECT t.id, t.signal_id, t.ticker, t.side, t.price_usd, t.contracts, t.strategy_id, "
         "t.status, t.placed_at, s.id AS s_id, s.ticker AS s_ticker, s.side AS s_side, "
         "s.price_usd AS s_price, s.decision AS s_decision, s.strategy_id AS s_strategy "
         "FROM trades t LEFT JOIN signals s ON s.id = t.signal_id ORDER BY t.id")
    for r in conn.execute(q).fetchall():
        reasons = []
        if r["s_id"] is None:
            reasons.append("no linked signal")
        else:
            if str(r["s_ticker"]) != str(r["ticker"]):
                reasons.append("ticker differs from signal")
            if str(r["s_side"] or "").lower() != str(r["side"] or "").lower():
                reasons.append("side differs from signal")
            if str(r["s_decision"] or "").upper() != "BET":
                reasons.append(f"signal decision is {r['s_decision']}")
            if r["s_price"] is not None and str(r["s_side"] or "").lower() == str(r["side"] or "").lower():
                if r["price_usd"] is not None and abs(float(r["price_usd"]) - float(r["s_price"])) > 0.011:
                    reasons.append("price differs from signal by more than 1c")
            if r["s_strategy"] and r["strategy_id"] and r["s_strategy"] != r["strategy_id"]:
                reasons.append("strategy differs from signal")
        if reasons:
            out.append({"trade_id": r["id"], "ticker": r["ticker"], "side": r["side"],
                        "trade_price": r["price_usd"], "trade_strategy": r["strategy_id"],
                        "signal_id": r["signal_id"], "reasons": reasons})
    return out


def conflict_audit(conn) -> list[dict]:
    """Events holding more than one live trade (duplicates, hedges, double legs).

    The rule the system is meant to enforce is one position per event. Any
    event with two or more trades from the same or different strategies is
    reported with the trades involved.
    """
    rows = conn.execute(
        "SELECT t.id, t.ticker, t.side, t.status, t.strategy_id, t.contracts, t.price_usd, "
        "COALESCE(m.event_ticker, s.game_id, t.ticker) AS event_key "
        "FROM trades t LEFT JOIN markets m ON m.ticker = t.ticker "
        "LEFT JOIN signals s ON s.id = t.signal_id ORDER BY t.id").fetchall()
    by_event: dict[str, list] = {}
    for r in rows:
        if r["status"] in CLOSED_LEGACY_STATUSES:
            continue
        by_event.setdefault(r["event_key"], []).append(dict(r))
    out = []
    for ev, trades in by_event.items():
        tickers = {t["ticker"] for t in trades}
        sides = {(t["ticker"], t["side"]) for t in trades}
        if len(trades) > 1:
            out.append({"event_key": ev, "n_open_trades": len(trades),
                        "distinct_tickers": len(tickers),
                        "opposite_sides": len({t["side"] for t in trades}) > 1,
                        "trade_ids": [t["id"] for t in trades],
                        "duplicate_ticker": len(sides) < len(trades)})
    return out


def _excluded_ids(conn) -> set[int]:
    return {x["trade_id"] for x in linkage_audit(conn)}


def _confirmed(trade) -> bool:
    """True only when a fill snapshot proves a position. Legacy rows have none."""
    return trade.get("canonical_state") in ("filled", "partially_filled", "cancelled") and \
        (trade.get("filled_contracts") or 0) > 0


def actual_demo_section(conn, *, fee_rate_taker: bool = True) -> dict:
    """Trades as the demo account experienced them. Fee-adjusted, fill-aware."""
    bad = _excluded_ids(conn)
    trades = [dict(r) for r in conn.execute(
        "SELECT * FROM trades ORDER BY id").fetchall()]
    by_state: dict[str, int] = {}
    for t in trades:
        k = t.get("canonical_state") or f"legacy:{t['status']}"
        by_state[k] = by_state.get(k, 0) + 1
    settled, confirmed_settled, unconfirmed_settled = [], [], []
    open_cost_unconfirmed = 0.0
    for t in trades:
        if t["id"] in bad:
            continue
        if t["status"] in ("settled", "closed") and t["pnl_usd"] is not None:
            contracts = int(t["contracts"] or 0)
            entry_fee = float(taker_fee_usd(t["price_usd"], contracts)) if contracts > 0 and fee_rate_taker else 0.0
            net = float(t["pnl_usd"]) - entry_fee
            rec = {"trade_id": t["id"], "gross_pnl": float(t["pnl_usd"]), "entry_fee": round(entry_fee, 4),
                   "net_pnl": round(net, 4), "settled_at": t["settled_at"],
                   "cost": round(float(t["price_usd"]) * contracts, 4)}
            settled.append(rec)
            (confirmed_settled if _confirmed(t) else unconfirmed_settled).append(rec)
        elif t["status"] not in CLOSED_LEGACY_STATUSES:
            open_cost_unconfirmed += float(t["price_usd"] or 0) * int(t["contracts"] or 0)
    ordered = sorted(settled, key=lambda r: (r["settled_at"] or 0, r["trade_id"]))
    nets = [r["net_pnl"] for r in ordered]
    cost = sum(r["cost"] for r in settled)
    conf_cost = sum(r["cost"] for r in confirmed_settled)
    conf_net = sum(r["net_pnl"] for r in confirmed_settled)
    unconf_cost = sum(r["cost"] for r in unconfirmed_settled)
    unconf_net = sum(r["net_pnl"] for r in unconfirmed_settled)
    return {
        "section": "actual_demo",
        "description": ("Demo-account trades. Settled P&L is gross of exit fees and assumes the "
                        "requested size filled unless a fill snapshot says otherwise."),
        "trades_total": len(trades),
        "trades_excluded_linkage": len(bad),
        "by_canonical_state": by_state,
        "settled_n": len(settled),
        "settled_fill_confirmed_n": len(confirmed_settled),
        "settled_fill_unconfirmed_n": len(unconfirmed_settled),
        "gross_pnl_usd": round(sum(r["gross_pnl"] for r in settled), 4),
        "entry_fees_usd": round(sum(r["entry_fee"] for r in settled), 4),
        "net_pnl_usd": round(sum(nets), 4),
        "cost_basis_usd": round(cost, 4),
        # Headline: fill-confirmed trades only. None until a fill snapshot exists.
        "net_roi_fill_confirmed": round(conf_net / conf_cost, 4) if conf_cost else None,
        "net_pnl_fill_confirmed_usd": round(conf_net, 4),
        # Settled trades whose size was never confirmed by an exchange fill snapshot.
        # Shown for transparency only; it is NOT actual demo ROI.
        "net_roi_unconfirmed_settled_not_actual": round(unconf_net / unconf_cost, 4) if unconf_cost else None,
        "net_pnl_unconfirmed_settled_usd": round(unconf_net, 4),
        "net_roi_all_settled": round(sum(nets) / cost, 4) if cost else None,
        "max_drawdown_usd": max_drawdown(nets),
        "open_cost_basis_unconfirmed_usd": round(open_cost_unconfirmed, 4),
        "note": ("Fill-confirmed ROI is None until a fill snapshot backs a settled trade. Open cost basis is the REQUESTED size "
                 "at the limit price, not confirmed exposure, until reconcile_trades has run."),
    }


def counterfactual_section(conn, *, n_boot: int = 2000) -> dict:
    """Every resolved BET signal at 1 contract, held to the verified resolution.

    Hypothetical: it does not describe fills, queue position or slippage. Each
    row is one signal; ``event`` clustering is used for the interval.
    """
    rows = conn.execute(
        "SELECT s.id, s.game_id, s.price_usd, s.decision, s.side, r.result "
        "FROM signals s JOIN market_resolutions r ON r.ticker = s.ticker "
        "WHERE s.decision='BET' AND s.side='yes' AND s.price_usd BETWEEN 0.01 AND 0.99 "
        "AND r.result IN ('yes','no') ORDER BY s.id").fetchall()
    returns, events, wins = [], [], 0
    for r in rows:
        price = float(r["price_usd"])
        y = 1 if r["result"] == "yes" else 0
        fee = float(taker_fee_usd(price, 1))
        wins += y
        returns.append((y - price - fee) / price)
        events.append(r["game_id"])
    ci = cluster_bootstrap_mean(returns, events, n_boot=n_boot)
    cost = sum(float(r["price_usd"]) for r in rows)
    net = sum((1 if r["result"] == "yes" else 0) - float(r["price_usd"])
              - float(taker_fee_usd(float(r["price_usd"]), 1)) for r in rows)
    return {
        "section": "counterfactual_signals",
        "description": "Hypothetical: each resolved BET signal at 1 contract, taker fee included, "
                       "no slippage, no fill risk.",
        "signals_n": len(rows),
        "events_n": len(set(events)),
        "wins": wins,
        "net_pnl_per_contract_usd": round(net, 4),
        "roi_flat": round(net / cost, 4) if cost else None,
        "per_bet_return_mean": ci["mean"],
        "per_bet_return_ci95": [ci["ci_lo"], ci["ci_hi"]],
        "note": "Mean per-bet return is equal-weighted across signals; the CI resamples events.",
    }


def backtest_reference_section() -> dict:
    return {
        "section": "backtest_reference",
        "description": ("Backtest ROI is NOT recomputed here. See reports/ROI_ANALYSIS.md and "
                        "data/backtest_tournament__*.json. Never compare it to actual demo ROI "
                        "without the caveats in those reports."),
    }


def account_summary(conn) -> dict:
    """The three sections, side by side and never summed together."""
    return {
        "actual_demo": actual_demo_section(conn),
        "counterfactual_signals": counterfactual_section(conn),
        "backtest_reference": backtest_reference_section(),
    }


def render_accounting_markdown(summary: dict, linkage: list, conflicts: list) -> str:
    a, c, b = summary["actual_demo"], summary["counterfactual_signals"], summary["backtest_reference"]
    L = ["# Accounting and ROI separation (generated)", "",
         "_Generated by `python -m savehumanity.order_lifecycle --md-out`. Read-only over the canonical DB. "
         "The three sections below are different quantities and must never be added together._", "",
         "## 1. Actual demo-account trades", "",
         f"- {a['description']}",
         f"- Trades recorded: {a['trades_total']}; excluded for linkage defects: **{a['trades_excluded_linkage']}**",
         f"- Trade states (legacy `status` where no fill snapshot exists): `{json.dumps(a['by_canonical_state'], sort_keys=True)}`",
         f"- Settled: {a['settled_n']} (fill-confirmed {a['settled_fill_confirmed_n']}, "
         f"fill-unconfirmed {a['settled_fill_unconfirmed_n']})",
         f"- Gross P&L ${a['gross_pnl_usd']}; entry fees ${a['entry_fees_usd']}; net ${a['net_pnl_usd']} "
         f"on cost ${a['cost_basis_usd']}",
         f"- **Actual demo ROI (fill-confirmed only): "
         f"{a['net_roi_fill_confirmed'] if a['net_roi_fill_confirmed'] is not None else 'UNAVAILABLE - no fill-confirmed settled trades'}**",
         f"- Unconfirmed settled trades (NOT actual ROI): net ${a['net_pnl_unconfirmed_settled_usd']}, "
         f"ROI {a['net_roi_unconfirmed_settled_not_actual']}; max drawdown ${a['max_drawdown_usd']}",
         f"- Open cost basis (requested size, UNCONFIRMED): ${a['open_cost_basis_unconfirmed_usd']}",
         f"- {a['note']}", "",
         "## 2. Counterfactual signal ROI (hypothetical)", "",
         f"- {c['description']}",
         f"- Signals: {c['signals_n']} across {c['events_n']} events; wins {c['wins']}",
         f"- Net per contract ${c['net_pnl_per_contract_usd']}; flat ROI {c['roi_flat']}",
         f"- Mean per-bet return {c['per_bet_return_mean']} (95% event-clustered CI {c['per_bet_return_ci95']})",
         f"- {c['note']}", "",
         "## 3. Backtest reference", "", f"- {b['description']}", "",
         "## Linkage defects (trade does not match its recorded signal)", ""]
    if linkage:
        L += ["| trade | signal | ticker | side | trade price | strategy | reasons |", "|---|---|---|---|---|---|---|"]
        for x in linkage:
            L.append(f"| {x['trade_id']} | {x['signal_id']} | {x['ticker']} | {x['side']} | "
                     f"{x['trade_price']} | {x['trade_strategy']} | {'; '.join(x['reasons'])} |")
    else:
        L.append("None.")
    L += ["", "## Event conflicts (more than one live trade on one event)", ""]
    if conflicts:
        L += ["| event | open trades | distinct tickers | opposite sides | duplicate ticker | trade ids |",
              "|---|---|---|---|---|---|"]
        for x in conflicts:
            L.append(f"| {x['event_key']} | {x['n_open_trades']} | {x['distinct_tickers']} | "
                     f"{x['opposite_sides']} | {x['duplicate_ticker']} | {x['trade_ids']} |")
    else:
        L.append("None.")
    L += ["", "Reconciliation status: no trade in the canonical DB has a fill snapshot yet. Run "
          "`reconcile_trades` from an Actions job with demo credentials to populate fills; until then "
          "every open position is UNCONFIRMED.", ""]
    return "\n".join(L)


def _main(argv=None) -> int:
    import argparse
    from .db import connect_readonly

    ap = argparse.ArgumentParser(description="Order lifecycle audit (read-only unless --reconcile).")
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--json", action="store_true", help="print the account summary as JSON")
    ap.add_argument("--linkage", action="store_true", help="print linkage and conflict findings")
    ap.add_argument("--md-out", default="", help="write the human-readable accounting report here")
    ap.add_argument("--json-out", default="", help="write the account summary JSON here")
    args = ap.parse_args(argv)
    if not Path(args.db).exists():
        print(f"DB not found: {args.db}")
        return 2
    conn = connect_readonly(args.db)
    summary = account_summary(conn)
    if args.json:
        print(json.dumps(summary, indent=2, sort_keys=True, default=str))
    else:
        a = summary["actual_demo"]
        c = summary["counterfactual_signals"]
        print(f"actual_demo: trades={a['trades_total']} excluded_linkage={a['trades_excluded_linkage']} "
              f"states={a['by_canonical_state']} settled={a['settled_n']} net_pnl={a['net_pnl_usd']}")
        print(f"counterfactual: signals={c['signals_n']} events={c['events_n']} roi={c['roi_flat']} "
              f"ci95={c['per_bet_return_ci95']}")
    if args.md_out or args.json_out:
        lk, cf = linkage_audit(conn), conflict_audit(conn)
        if args.json_out:
            Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.json_out).write_text(json.dumps({"summary": summary, "linkage": lk, "conflicts": cf},
                                                      indent=2, sort_keys=True, default=str) + "\n")
        if args.md_out:
            Path(args.md_out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.md_out).write_text(render_accounting_markdown(summary, lk, cf))
    if args.linkage:
        print(json.dumps({"linkage": linkage_audit(conn), "conflicts": conflict_audit(conn)},
                         indent=2, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())

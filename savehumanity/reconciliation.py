"""Demo-account reconciliation & the three ROI books (2026-12-30) — Priority 2.

One root confusion this module eliminates: three different things were all
called "ROI". They are now computed and labelled separately, always:

1. **actual demo-account ROI** — ``trades`` rows with
   ``source='kalshi_demo'`` whose order was actually SENT
   (``settlement.was_order_sent``), status settled/closed, with recorded
   ``pnl_usd``. Gross (as booked) and net (minus recorded/estimated fee)
   are both shown; a resting/executed-but-unsettled order is EXPOSURE,
   never a zero-PnL result. Fill price/quantity are the locally recorded
   limit price/contract count — the sandbox cannot reach the Kalshi fills
   API, so fills are labelled UNVERIFIED rather than fabricated.
2. **counterfactual signal ROI** — 1 contract at the recorded signal
   price held to resolution, net of the published fee (the signal_roi
   rule), over the SAME resolved set the probability audit scores.
   Hypothetical: no order was (necessarily) sent.
3. **backtest ROI** — gate-configuration counterfactuals on historical
   signals (authoritative_report's realized tournament). Model-implied
   EV sweeps are NOT backtest ROI and are never reported as such here.

Order lifecycle buckets: settled / closed-no-pnl (anomaly) / filled-
assumed (exchange status executed|filled|matched, unsettled) / resting /
submitted-unsent (kalshi_demo row that never reached the exchange) /
mock-local / rejected-cancelled-expired. Discrepancies surfaced: duplicate
kalshi_order_ids, duplicate open positions on one ticker/side, both-side
(hedged) open events, trades still open after their market resolved,
settlements rows duplicated or mismatching trades.pnl_usd.

Read-only (mode=ro). CLI:
  python3 -m savehumanity.reconciliation --db data/savehumanity.db \
      --out-md reports/RECONCILIATION.md --out-json data/reconciliation_latest.json
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from .db import connect_readonly, table_columns
from .settlement import _settlement_fee, was_order_sent

OPEN_LIKE = ("pending", "accepted", "open", "resting", "matched", "executed",
             "filled", "placed", "placed_local")
FILLED_LIKE = ("executed", "filled", "matched")
RESTING_LIKE = ("pending", "accepted", "open", "resting")
LOCAL_LIKE = ("placed_local", "placed", "")


def _epoch(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip()
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        pass
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


def classify_trade(t: dict) -> str:
    """Lifecycle bucket for one trades row (see module docstring)."""
    status = str(t.get("status") or "").lower()
    source = str(t.get("source") or "")
    if status in ("rejected", "cancelled", "expired"):
        return "rejected_cancelled_expired"
    if source != "kalshi_demo":
        return "mock_local"
    if status in ("settled", "closed"):
        return "settled_realized" if t.get("pnl_usd") is not None else "closed_no_pnl_ANOMALY"
    if status in LOCAL_LIKE and not t.get("kalshi_order_id"):
        return "submitted_unsent"
    if status in FILLED_LIKE:
        return "open_filled_assumed"
    if status in RESTING_LIKE:
        return "open_resting"
    if status in OPEN_LIKE:
        return "open_other"
    return "unknown_status_ANOMALY"


def _max_drawdown(pnls: list[float]) -> float:
    """Largest peak-to-trough decline of cumulative PnL (>= 0)."""
    peak = 0.0
    worst = 0.0
    cum = 0.0
    for p in pnls:
        cum += p
        peak = max(peak, cum)
        worst = max(worst, peak - cum)
    return round(worst, 4)


def build(db_path, *, backtest_book: dict | None = None) -> dict:
    conn = connect_readonly(db_path)
    try:
        return _build(conn, db_path, backtest_book=backtest_book)
    finally:
        conn.close()


def _build(conn, db_path, *, backtest_book=None) -> dict:
    has_fee = "fee_usd" in table_columns(conn, "trades")
    trades = [dict(r) for r in conn.execute("SELECT * FROM trades ORDER BY id")]
    markets = {r["ticker"]: dict(r) for r in conn.execute(
        "SELECT ticker, event_ticker, close_time FROM markets")}
    resolutions = {r["ticker"]: dict(r) for r in conn.execute(
        "SELECT ticker, result, settlement_ts FROM market_resolutions "
        "WHERE result IN ('yes','no')")}
    settlements = [dict(r) for r in conn.execute("SELECT * FROM settlements ORDER BY id")]

    for t in trades:
        t["_bucket"] = classify_trade(t)
        t["_sent"] = was_order_sent(t)
        m = markets.get(t["ticker"], {})
        t["_event_ticker"] = m.get("event_ticker")
        t["_close_epoch"] = _epoch(m.get("close_time"))
        res = resolutions.get(t["ticker"])
        t["_resolved"] = bool(res)
        t["_evidence_epoch"] = _epoch(res.get("settlement_ts")) if res else None

    buckets: dict[str, list[dict]] = {}
    for t in trades:
        buckets.setdefault(t["_bucket"], []).append(t)

    # --- Book 1: actual demo-account ROI (sent + settled + booked pnl) ---
    realized = [t for t in trades if t["_bucket"] == "settled_realized" and t["_sent"]]
    fee_source_counts = {"recorded_fee_usd": 0, "estimated_no_record": 0}
    gross = stake_total = fee_total = 0.0
    for t in realized:
        c = int(t.get("contracts") or 0)
        p = float(t.get("price_usd") or 0)
        gross += float(t["pnl_usd"])
        stake_total += c * p
        if has_fee and t.get("fee_usd") is not None:
            fee_total += float(t["fee_usd"])
            fee_source_counts["recorded_fee_usd"] += 1
        else:
            fee_total += _settlement_fee(p, c)
            fee_source_counts["estimated_no_record"] += 1
    realized_sorted = sorted(realized, key=lambda t: (t.get("settled_at") or t.get("placed_at") or 0))
    demo_book = {
        "n_trades": len(realized),
        "n_events": len({t["_event_ticker"] or t["ticker"] for t in realized}),
        "stake_usd": round(stake_total, 4),
        "gross_pnl_usd": round(gross, 4),
        "fee_usd_total": round(fee_total, 4),
        "fee_source_counts": fee_source_counts,
        "net_pnl_usd": round(gross - fee_total, 4),
        "roi_gross": round(gross / stake_total, 4) if stake_total > 0 else None,
        "roi_net": round((gross - fee_total) / stake_total, 4) if stake_total > 0 else None,
        "wins": sum(1 for t in realized if float(t["pnl_usd"]) > 0),
        "max_drawdown_usd": _max_drawdown([float(t["pnl_usd"]) for t in realized_sorted]),
        "fill_verification": "UNVERIFIED_LOCAL_LIMIT_PRICE (fills API unreachable from sandbox)",
    }

    # --- Book 2: counterfactual signal ROI (same resolved set as audit) ---
    from . import probability_audit as pa
    from .signal_roi import net_contract_pnl
    loaded = pa.load_rows(conn)
    cf_rows = []
    for r in loaded["rows"]:
        price = r.get("price_usd")
        if price is None or not (0.0 < float(price) < 1.0):
            continue
        won = (r["y_yes"] == 1) if r["side"] == "yes" else (r["y_yes"] == 0)
        pnl, fee = net_contract_pnl(round(float(price), 4), bool(won))
        cf_rows.append({**r, "won": bool(won), "cf_pnl": pnl, "cf_fee": fee,
                        "cf_stake": round(float(price), 4) + fee})
    cf_pnl = sum(r["cf_pnl"] for r in cf_rows)
    cf_stake = sum(r["cf_stake"] for r in cf_rows)
    cf_book = {
        "n_signals": len(cf_rows),
        "n_events": len({r["cluster"] for r in cf_rows}),
        "stake_usd": round(cf_stake, 4),
        "net_pnl_usd": round(cf_pnl, 4),
        "roi_net": round(cf_pnl / cf_stake, 4) if cf_stake > 0 else None,
        "wins": sum(1 for r in cf_rows if r["won"]),
        "method": "1 contract at recorded price to resolution, net published fee (signal_roi rule); hypothetical — no order implied",
    }

    # --- Discrepancies ---
    discrepancies: list[dict] = []

    def flag(kind, detail):
        discrepancies.append({"kind": kind, "detail": detail})

    oid_counts: dict[str, list[int]] = {}
    for t in trades:
        if t.get("kalshi_order_id"):
            oid_counts.setdefault(str(t["kalshi_order_id"]), []).append(t["id"])
    for oid, ids in sorted(oid_counts.items()):
        if len(ids) > 1:
            flag("duplicate_kalshi_order_id", f"order_id {oid} on trades {ids}")

    open_trades = [t for t in trades if t["_bucket"].startswith("open_")]
    by_ticker_side: dict[tuple, list[int]] = {}
    by_event_sides: dict[str, dict[str, list[int]]] = {}
    for t in open_trades:
        by_ticker_side.setdefault((t["ticker"], str(t.get("side") or "").lower()), []).append(t["id"])
        ev = t["_event_ticker"] or t["ticker"]
        by_event_sides.setdefault(ev, {}).setdefault(
            str(t.get("side") or "").lower(), []).append(t["id"])
    for (ticker, side), ids in sorted(by_ticker_side.items()):
        if len(ids) > 1:
            flag("duplicate_open_same_ticker_side", f"{ticker} side={side} trades {ids}")
    for ev, sides in sorted(by_event_sides.items()):
        if len(sides) > 1:
            flag("hedged_event_both_sides_open",
                 f"event {ev} open both sides: " +
                 "; ".join(f"{s}={ids}" for s, ids in sorted(sides.items())))

    now = datetime.now(timezone.utc).timestamp()
    for t in open_trades:
        if t["_resolved"]:
            flag("open_after_resolution",
                 f"trade {t['id']} {t['ticker']} status={t['status']} bucket={t['_bucket']} "
                 f"but market resolved (result in market_resolutions) — unsettled past resolution")
        elif t["_close_epoch"] is not None and t["_close_epoch"] < now:
            flag("open_past_close_time",
                 f"trade {t['id']} {t['ticker']} status={t['status']} still open past close_time")

    sett_by_trade: dict[int, list[dict]] = {}
    for s in settlements:
        sett_by_trade.setdefault(s["trade_id"], []).append(s)
    for tid, rows_ in sorted(sett_by_trade.items()):
        if len(rows_) > 1:
            flag("duplicate_settlement_rows", f"trade {tid} has {len(rows_)} settlements rows")
    trade_by_id = {t["id"]: t for t in trades}
    for s in settlements:
        t = trade_by_id.get(s["trade_id"])
        if t is None:
            flag("settlement_without_trade", f"settlements row {s['id']} trade_id={s['trade_id']} missing from trades")
        elif t.get("pnl_usd") is not None and s.get("pnl_usd") is not None \
                and abs(float(s["pnl_usd"]) - float(t["pnl_usd"])) > 0.005:
            flag("settlement_pnl_mismatch",
                 f"trade {t['id']} trades.pnl_usd={t['pnl_usd']} vs settlements.pnl_usd={s['pnl_usd']}")
    for t in realized:
        if t["id"] not in sett_by_trade and str(t.get("status")) == "settled":
            flag("settled_trade_without_settlement_row",
                 f"trade {t['id']} status=settled with pnl but no settlements row (closed-by-exit path may explain)")

    exposure = 0.0
    for t in trades:
        if t["_sent"] and t["_bucket"].startswith("open_"):
            exposure += int(t.get("contracts") or 0) * float(t.get("price_usd") or 0)

    return {
        "generated_from": str(db_path),
        "n_trades_total": len(trades),
        "buckets": {k: len(v) for k, v in sorted(buckets.items())},
        "bucket_trade_ids": {k: [t["id"] for t in v] for k, v in sorted(buckets.items())},
        "open_exposure_usd_sent_only": round(exposure, 4),
        "demo_account_book": demo_book,
        "counterfactual_signal_book": cf_book,
        "backtest_book": backtest_book if backtest_book is not None else {
            "status": "NOT_COMPUTED_HERE",
            "detail": "see authoritative_report realized gate tournament; model-implied EV sweeps are not ROI",
        },
        "n_settlements_rows": len(settlements),
        "n_trades_with_multiple_settlements": sum(1 for v in sett_by_trade.values() if len(v) > 1),
        "discrepancies": discrepancies,
        "n_discrepancies": len(discrepancies),
    }


def render_markdown(payload: dict) -> str:
    d = payload["demo_account_book"]
    cf = payload["counterfactual_signal_book"]
    L = ["# Trade reconciliation — three separate books", "",
         "> Hypothetical profitability is never actual trading profitability. "
         "Book 1 is the only realised demo-account money; Book 2 is "
         "counterfactual (1 contract, no order implied); Book 3 is a "
         "historical backtest. Fill prices are locally recorded limit "
         "prices — fills-API verification is unavailable from the sandbox "
         "and labelled UNVERIFIED, not fabricated.", "",
         f"- Trades total: {payload['n_trades_total']}; buckets: "
         + ", ".join(f"{k}={v}" for k, v in payload["buckets"].items()) + ".",
         f"- Open exposure (sent orders only): ${payload['open_exposure_usd_sent_only']:.2f}.",
         f"- Settlements rows: {payload['n_settlements_rows']} "
         f"({payload['n_trades_with_multiple_settlements']} trades duplicated).", "",
         "## Book 1 — ACTUAL demo-account (settled, sent, booked)", "",
         f"- n={d['n_trades']} trades across {d['n_events']} events; wins={d['wins']}.",
         f"- stake=${d['stake_usd']:.2f}; gross PnL=${d['gross_pnl_usd']:+.2f} "
         f"(ROI {d['roi_gross']}); fees=${d['fee_usd_total']:.2f} "
         f"{d['fee_source_counts']}; net PnL=${d['net_pnl_usd']:+.2f} (ROI {d['roi_net']}).",
         f"- max drawdown=${d['max_drawdown_usd']:.2f}; fills: {d['fill_verification']}.",
         "- Resting/executed-but-unsettled orders are exposure above, NOT "
         "zero-PnL results, and contribute nothing to this book.", "",
         "## Book 2 — COUNTERFACTUAL signal ROI (hypothetical)", "",
         f"- n={cf['n_signals']} resolved signals across {cf['n_events']} events; wins={cf['wins']}.",
         f"- stake=${cf['stake_usd']:.2f}; net PnL=${cf['net_pnl_usd']:+.2f}; "
         f"ROI={cf['roi_net']}. Method: {cf['method']}.", "",
         "## Book 3 — Backtest", "",
         f"- {payload['backtest_book']}", "",
         "## Discrepancies", ""]
    if not payload["discrepancies"]:
        L.append("- None found.")
    for dsc in payload["discrepancies"]:
        L.append(f"- **{dsc['kind']}**: {dsc['detail']}")
    L.append("")
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Demo trade reconciliation (read-only)")
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out-md", default=None)
    ap.add_argument("--out-json", default=None)
    args = ap.parse_args(argv)
    payload = build(args.db)
    md = render_markdown(payload)
    if args.out_md:
        p = Path(args.out_md)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(md + "\n", encoding="utf-8")
    if args.out_json:
        p = Path(args.out_json)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n",
                     encoding="utf-8")
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

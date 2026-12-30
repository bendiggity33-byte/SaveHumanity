"""Authoritative ROI: ACTUAL demo results vs counterfactuals, never blended.

Priority 2/7 (2026-12-30), canonical port of the PR #420 ``actual_roi``
idea against the current schema. The historical headline ("+$5.95")
mixed three different things: clean filled/realised demo trades, a
locally-closed exit with no confirmed sell fill, and REJECT-linked
trades. This module separates them permanently:

* ``actual_confirmed`` — ``kalshi_demo`` trades in a realised state
  (``settled``/``closed``) whose CONFIRMED filled quantity (see
  :mod:`savehumanity.order_lifecycle`) is > 0, linked to a BET signal
  (or no signal link at all). Mock/seed rows never count.
* ``actual_uncertain_legacy`` — realised ``kalshi_demo`` trades with NO
  fill evidence (basis ``no_fill_evidence:*``). Their recorded PnL is
  listed for audit but EXCLUDED from actual totals: it may be a
  fictitious local close.
* ``anomalies`` — REJECT-linked realised trades (excluded from actual,
  listed separately), duplicate settlements, demo trades with no
  exchange order id.
* ``counterfactual_accepted`` / ``counterfactual_rejected`` — HYPOTHETICAL
  1-contract replay of settled BET / REJECT signals against recorded
  market resolutions. Labelled hypothetical everywhere; one row per
  ticker (first signal) so repeated emissions cannot inflate n.
* ``open_unfilled`` — currently open demo trades with zero confirmed
  fill: real orders may exist on the exchange, but they are NOT
  positions and must never appear in PnL.

Fees: recorded trade PnL is taken as stored; an *estimated* taker-fee
line (``0.07 * p * (1-p)`` per contract, the project assumption,
labelled ASSUMED) is reported alongside, never silently netted into a
headline. When captured fee evidence exists it is used for the
confirmed subset's fee estimate.

Verdict discipline: with <10 confirmed actual trades the verdict is
``NO EVIDENCE`` regardless of sign. Nothing here promotes a strategy.

Read-only: opens the DB with ``mode=ro``; writes only the two report
artifacts when run with ``--write``.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .db import connect_readonly
from .order_lifecycle import fill_evidence_for_trade

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / "data" / "savehumanity.db"
DEFAULT_JSON = ROOT / "data" / "roi" / "actual_roi_latest.json"
DEFAULT_MD = ROOT / "reports" / "ACTUAL_ROI.md"

FEE_RATE_ASSUMED = 0.07  # project assumption; labelled ASSUMED in outputs
REALISED_STATUSES = ("settled", "closed")
_CONFIRMED_BASES = ("exchange_fills", "explicit_fill_evidence",
                    "order_fills_table", "status_inference_filled")


def _fee_est(qty: float, price: float) -> float:
    return FEE_RATE_ASSUMED * price * (1.0 - price) * qty


def compute_actual_roi(db_path: str | Path = DEFAULT_DB) -> dict:
    conn = connect_readonly(db_path)
    try:
        trades = [dict(r) for r in conn.execute("SELECT * FROM trades ORDER BY id")]
        signals = {}
        for r in conn.execute("SELECT id, decision, ticker, side, price_usd FROM signals"):
            signals[r["id"]] = dict(r)
        resolutions = {}
        try:
            for r in conn.execute("SELECT ticker, result FROM market_resolutions"):
                if str(r["result"] or "").lower() in ("yes", "no"):
                    resolutions[r["ticker"]] = str(r["result"]).lower()
        except Exception:
            resolutions = {}
        dup_settlements = []
        try:
            dup_settlements = [dict(r) for r in conn.execute(
                "SELECT trade_id, COUNT(*) n FROM settlements "
                "WHERE trade_id IS NOT NULL GROUP BY trade_id HAVING n > 1")]
        except Exception:
            dup_settlements = []

        actual, uncertain, reject_linked, open_unfilled = [], [], [], []
        mock_excluded = 0
        no_order_id = []
        for t in trades:
            if str(t.get("source") or "") != "kalshi_demo":
                mock_excluded += 1
                continue
            sig = signals.get(t.get("signal_id")) if t.get("signal_id") else None
            sig_decision = (sig or {}).get("decision")
            ev = None
            try:
                ev = fill_evidence_for_trade(conn, t)
            except Exception:
                ev = None  # unreadable evidence -> uncertain, never actual
            qty = float(ev.quantity) if ev else 0.0
            basis = ev.basis if ev else "evidence_unreadable"
            price = float(ev.avg_price_usd) if ev and ev.avg_price_usd is not None \
                else float(t.get("price_usd") or 0.0)
            rec = {
                "trade_id": t["id"], "ticker": t["ticker"], "status": t["status"],
                "signal_id": t.get("signal_id"), "signal_decision": sig_decision,
                "contracts": t.get("contracts"), "filled_contracts": qty,
                "fill_basis": basis, "price_usd": price,
                "recorded_pnl_usd": t.get("pnl_usd"),
                "fee_est_usd": round(float(ev.fee_usd), 4) if ev and ev.fee_usd is not None
                               else round(_fee_est(qty, price), 4),
                "fee_basis": "captured" if ev and ev.fee_usd is not None else "ASSUMED_0.07",
            }
            if t["status"] in REALISED_STATUSES:
                if sig_decision is not None and str(sig_decision).upper() != "BET":
                    reject_linked.append(rec)
                elif qty > 0 and basis in _CONFIRMED_BASES:
                    actual.append(rec)
                else:
                    uncertain.append(rec)
            elif qty <= 0:
                open_unfilled.append(rec)
            if not t.get("kalshi_order_id"):
                no_order_id.append(rec["trade_id"])

        # Counterfactuals: settled signals vs recorded resolutions, deduped
        # to the first signal per ticker (repeats must not inflate n).
        seen_tickers: set[str] = set()
        cf = {"BET": [], "REJECT": []}
        for sid in sorted(signals):
            s = signals[sid]
            tk = s.get("ticker") or ""
            res = resolutions.get(tk)
            if res is None or tk in seen_tickers:
                continue
            px = s.get("price_usd")
            if px is None or not (0.0 < float(px) < 1.0):
                continue
            seen_tickers.add(tk)
            side = str(s.get("side") or "yes").lower()
            win = (res == "yes") if side == "yes" else (res == "no")
            gross = (1.0 - float(px)) if win else -float(px)
            cf.setdefault(str(s.get("decision") or "REJECT").upper(), []).append({
                "signal_id": sid, "ticker": tk, "side": side, "price_usd": float(px),
                "win": win, "gross_usd_1ct": round(gross, 4),
                "net_est_usd_1ct": round(gross - _fee_est(1.0, float(px)), 4)})

        def _sum(rows, key):
            return round(sum(float(r[key] or 0.0) for r in rows), 2)

        def _cf_block(rows):
            return {"n_tickers": len(rows), "wins": sum(1 for r in rows if r["win"]),
                    "gross_usd_1ct_each": _sum(rows, "gross_usd_1ct"),
                    "net_est_usd_1ct_each": _sum(rows, "net_est_usd_1ct"),
                    "label": "HYPOTHETICAL counterfactual — not demo-account results"}

        actual_cost = round(sum(r["filled_contracts"] * r["price_usd"] for r in actual), 2)
        actual_pnl = _sum(actual, "recorded_pnl_usd")
        actual_fees = _sum(actual, "fee_est_usd")
        verdict = ("NO EVIDENCE — fewer than 10 confirmed actual trades; "
                   "no edge claim is supported" if len(actual) < 10
                   else "confirmed actuals exist but remain subject to clustered-uncertainty review")
        return {
            "report": "ACTUAL_ROI",
            "db_path": str(db_path),
            "fee_assumption": "ASSUMED 0.07 * p * (1-p) per contract unless captured fee evidence exists",
            "actual_confirmed": {
                "n": len(actual), "cost_usd": actual_cost,
                "recorded_pnl_usd": actual_pnl,
                "fee_est_usd": actual_fees,
                "net_est_usd": round(actual_pnl - actual_fees, 2),
                "roi_pct_on_cost": round(100.0 * actual_pnl / actual_cost, 2) if actual_cost > 0 else None,
                "trades": actual},
            "actual_uncertain_legacy": {
                "n": len(uncertain), "recorded_pnl_usd_excluded_from_actual": _sum(uncertain, "recorded_pnl_usd"),
                "note": "realised kalshi_demo rows with NO confirmed-fill evidence; PnL may be fictitious — audit against exchange fills before trusting",
                "trades": uncertain},
            "anomalies": {
                "reject_linked_realised": {"n": len(reject_linked),
                                           "recorded_pnl_usd": _sum(reject_linked, "recorded_pnl_usd"),
                                           "trades": reject_linked},
                "duplicate_settlements": dup_settlements,
                "demo_trades_without_order_id": no_order_id,
                "mock_or_seed_trades_excluded": mock_excluded},
            "open_unfilled": {"n": len(open_unfilled),
                              "note": "open demo orders with zero confirmed fill — NOT positions, zero PnL",
                              "trades": open_unfilled},
            "counterfactual_accepted_BET": _cf_block(cf.get("BET", [])),
            "counterfactual_rejected_REJECT": _cf_block(cf.get("REJECT", [])),
            "verdict": verdict,
        }
    finally:
        conn.close()


def render_markdown(payload: dict) -> str:
    a = payload["actual_confirmed"]
    u = payload["actual_uncertain_legacy"]
    cf_b = payload["counterfactual_accepted_BET"]
    cf_r = payload["counterfactual_rejected_REJECT"]
    lines = [
        "# Actual ROI — confirmed demo results only (never blended)",
        "",
        "Generated by `savehumanity.actual_roi` from the committed DB (read-only). "
        "Actual, uncertain-legacy, and hypothetical counterfactual numbers are "
        "reported in separate sections and are never summed together.",
        "",
        f"- **Verdict:** {payload['verdict']}",
        f"- **Fee assumption:** {payload['fee_assumption']}",
        "",
        "## Actual confirmed demo results",
        "",
        f"- trades: **{a['n']}**, cost ${a['cost_usd']:.2f}, recorded PnL ${a['recorded_pnl_usd']:+.2f}, "
        f"estimated fees ${a['fee_est_usd']:.2f} → net-est ${a['net_est_usd']:+.2f}"
        + (f", ROI {a['roi_pct_on_cost']:+.1f}% on cost" if a["roi_pct_on_cost"] is not None else ""),
        "",
        "## Uncertain legacy (excluded from actual)",
        "",
        f"- trades: **{u['n']}**, recorded PnL ${u['recorded_pnl_usd_excluded_from_actual']:+.2f} "
        "EXCLUDED — no confirmed-fill evidence. Audit against exchange fills.",
        "",
        "## Hypothetical counterfactuals (NOT demo-account results)",
        "",
        f"- BET signals replayed: {cf_b['n_tickers']} tickers, net-est "
        f"${cf_b['net_est_usd_1ct_each']:+.2f} at 1 contract each.",
        f"- REJECT signals replayed: {cf_r['n_tickers']} tickers, net-est "
        f"${cf_r['net_est_usd_1ct_each']:+.2f} at 1 contract each.",
        "",
        "## Anomalies / reconciliation",
        "",
        f"- REJECT-linked realised trades: {payload['anomalies']['reject_linked_realised']['n']}",
        f"- Duplicate settlements: {len(payload['anomalies']['duplicate_settlements'])}",
        f"- Demo trades without an exchange order id: {len(payload['anomalies']['demo_trades_without_order_id'])}",
        f"- Open orders with zero confirmed fill (not positions): {payload['open_unfilled']['n']}",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Authoritative actual-vs-counterfactual ROI (read-only)")
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--write", action="store_true",
                    help="write reports/ACTUAL_ROI.md + data/roi/actual_roi_latest.json")
    args = ap.parse_args(argv)
    payload = compute_actual_roi(args.db)
    if args.write:
        DEFAULT_JSON.parent.mkdir(parents=True, exist_ok=True)
        DEFAULT_MD.parent.mkdir(parents=True, exist_ok=True)
        DEFAULT_JSON.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n")
        DEFAULT_MD.write_text(render_markdown(payload))
        print(f"wrote {DEFAULT_MD} and {DEFAULT_JSON}")
    a = payload["actual_confirmed"]
    print(f"actual_confirmed n={a['n']} pnl=${a['recorded_pnl_usd']:+.2f} "
          f"uncertain_legacy n={payload['actual_uncertain_legacy']['n']} "
          f"verdict={payload['verdict']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

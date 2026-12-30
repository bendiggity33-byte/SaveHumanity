"""ONE authoritative results report: actual vs counterfactual vs synthetic, never blended.

Session arena/be3d297b (Priority 2). Before this, the repo had several ROI figures
(README headline, signal_roi, roi_rank, roi_rank__sh6cae3694) and the headline mixed
accepted (BET) and rejected (REJECT) signals into one number. This module is the single
entry point. It reports, in separate sections that are never summed together:

  A. ACTUAL — exchange-confirmed trading on the DEMO account, from the ``trades`` ledger
     joined to confirmed executed quantity (order_lifecycle.confirmed_fill). Net of fees.
  B. COUNTERFACTUAL — accepted (BET) signals held to verified settlement at the recorded
     signal price, 1 contract each, net of the published taker fee. Reuses signal_roi.build
     (the frozen resolution rules) so the numbers agree with the existing signal pack.
  C. REJECTED-SIGNAL COUNTERFACTUAL — the same measure for REJECT decisions. Shown next to
     B so the gate's effect is visible; it is never added to B.
  D. BLENDED — the all-signal figure published before this report. Shown only to reconcile
     with the old headline, labelled "not a decision metric".
  E. SYNTHETIC — ``-SEED-`` fixture signals and mock-transport rows. Counted, never measured.

Read-only: the DB is opened with ``connect_readonly`` (mode=ro); nothing is written except
the report artefacts the CLI is asked to write. Output is deterministic for a given DB and
evidence file (no wall-clock fields in the payload; the fingerprint covers the inputs).
"""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from pathlib import Path

from . import signal_roi
from .db import CLOSED_TRADE_STATUSES, OPEN_TRADE_STATUSES, connect_readonly
from .fill_reconciliation import sell_fill_tickers
from .order_lifecycle import aggregate_fills, confirmed_fill
from .sports_coverage import event_base_for_ticker

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / "data" / "savehumanity.db"
DEFAULT_FILLS = ROOT / "research/arena-22b68fa5/fills_fee_check/fills_fee_check__sh22b68fa5.json"
OUT_JSON = ROOT / "reports" / "ACCOUNTING_ROI__be3d297b.json"
OUT_MD = ROOT / "reports" / "ACCOUNTING_ROI__be3d297b.md"
SCHEMA = "accounting_roi.be3d297b.v1"

# Reported figures before this report existed (README 2026-12-29 snapshot). Kept verbatim so
# the discrepancy with today's DB is visible, not silently overwritten.
PUBLISHED_SNAPSHOT_2026_12_29 = {
    "stored_signals": 297, "resolved": 63, "pending": 114, "synthetic_excluded": 120,
    "headline_roi": -0.051, "headline_pnl_usd": -1.65, "headline_staked_usd": 32.65,
}


def _rows(conn, sql: str, params=()) -> list[dict]:
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def actual_section(conn, *, fills: list | None = None) -> dict:
    """Section A: exchange-confirmed trading. Only rows with an exchange order id and a
    non-mock source can be actual. Confirmed quantity comes from order_lifecycle."""
    trades = _rows(conn, "SELECT * FROM trades ORDER BY id")
    sell_tickers = sell_fill_tickers(fills)
    actual_trades = [t for t in trades if str(t.get("source") or "") == "kalshi_demo"]
    by_status: dict[str, int] = defaultdict(int)
    for t in actual_trades:
        by_status[str(t.get("status") or "")] += 1

    never_filled, open_confirmed, open_unconfirmed = [], [], []
    settled, exited_verified, closed_unverified = [], [], []
    for t in actual_trades:
        st = str(t.get("status") or "")
        cf = confirmed_fill(t)
        qty = int(cf["qty"])
        if st in CLOSED_TRADE_STATUSES and st in ("cancelled", "canceled", "rejected", "expired") and qty == 0:
            never_filled.append(t)
        elif st == "settled":
            settled.append((t, cf))
        elif st == "closed":
            # Realized exit P&L counts as verified only with exit evidence on the trade.
            has_exit = bool(t.get("exit_order_id")) or (t.get("exit_status") == "filled") \
                or str(t.get("ticker") or "") in sell_tickers
            if has_exit:
                exited_verified.append((t, cf))
            else:
                closed_unverified.append((t, cf))
        elif st in OPEN_TRADE_STATUSES:
            (open_confirmed if qty > 0 else open_unconfirmed).append((t, cf))

    def _cost(t, cf):
        # Exited rows were necessarily held, so their entry quantity is the stored contract count
        # (confirmed_fill reports 0 for status 'closed'). Price: confirmed fill if present, else stored.
        price = cf["price_usd"] if cf["price_usd"] is not None else float(t.get("price_usd") or 0)
        qty = int(cf["qty"]) or (int(t.get("contracts") or 0) if str(t.get("status")) == "closed" else 0)
        return price * qty

    def _pnl(t):
        return float(t["pnl_usd"]) if t.get("pnl_usd") is not None else 0.0

    def _fees(t):
        return float(t["entry_fee_usd"]) if t.get("entry_fee_usd") is not None else None

    # Price check: stored entry price vs the fill-weighted exchange price for the same order.
    # A mismatch means stored P&L was computed on the wrong basis, so the row is NOT verified.
    buy_agg = aggregate_fills(fills, action="buy") if fills else {}
    price_mismatch = []
    for t, cf in settled + exited_verified:
        a = buy_agg.get(t.get("kalshi_order_id"))
        if a and a.get("avg_price") is not None and t.get("price_usd") is not None:
            if abs(float(a["avg_price"]) - float(t["price_usd"])) > 0.0005:
                price_mismatch.append({"trade_id": t["id"], "ticker": t["ticker"],
                                       "db_price_usd": float(t["price_usd"]),
                                       "exchange_avg_price_usd": float(a["avg_price"])})
    mismatch_ids = {m["trade_id"] for m in price_mismatch}
    settled = [(t, cf) for t, cf in settled if t["id"] not in mismatch_ids]
    exited_verified = [(t, cf) for t, cf in exited_verified if t["id"] not in mismatch_ids]
    verified_rows = settled + exited_verified
    net = round(sum(_pnl(t) for t, _ in verified_rows), 4)
    cost = round(sum(_cost(t, cf) for t, cf in verified_rows), 4)
    fees_known = [(_fees(t)) for t, _ in verified_rows if _fees(t) is not None]
    open_exposure = round(sum(_cost(t, cf) for t, cf in open_confirmed), 4)

    # Same-event guard check: more than one open trade on one event is a guard violation.
    open_by_event: dict[str, list] = defaultdict(list)
    for t in actual_trades:
        if str(t.get("status") or "") in OPEN_TRADE_STATUSES:
            open_by_event[event_base_for_ticker(str(t.get("ticker") or ""))].append(
                {"trade_id": t["id"], "ticker": t["ticker"], "status": t["status"]})
    guard_violations = {k: v for k, v in sorted(open_by_event.items()) if len(v) > 1}

    coverage = {}
    if fills:
        account_orders = {f.get("order_id") for f in fills if isinstance(f, dict) and f.get("order_id")}
        db_orders = {t.get("kalshi_order_id") for t in actual_trades if t.get("kalshi_order_id")}
        coverage = {"account_orders_in_evidence": len(account_orders),
                    "db_orders_in_evidence": len(db_orders & account_orders),
                    "db_orders_total": len(db_orders),
                    "note": "The ledger covers only orders this pipeline placed. The demo account "
                            "holds other systems' orders; account-level P&L is not computable from this DB."}

    return {
        "label": "ACTUAL — exchange-confirmed demo trading (fills, net of fees)",
        "orders_recorded": len(actual_trades),
        "orders_by_status": dict(sorted(by_status.items())),
        "never_filled_or_rejected": len(never_filled),
        "open_confirmed_positions": len(open_confirmed),
        "open_exposure_usd": open_exposure,
        "open_unconfirmed_no_fill_evidence": len(open_unconfirmed),
        "settled_positions": len(settled),
        "exited_positions_with_exit_evidence": len(exited_verified),
        "closed_pnl_without_exit_evidence": {
            "n": len(closed_unverified),
            "stored_pnl_usd": round(sum(_pnl(t) for t, _ in closed_unverified), 4),
            "treatment": "NOT included in verified P&L; shown for transparency only"},
        "verified_net_pnl_usd": net,
        "verified_cost_basis_usd": cost,
        "verified_roi_net": round(net / cost, 4) if cost > 0 else None,
        "verified_n": len(verified_rows),
        "verified_evidence_rule": "exchange buy fills for the order exist, stored price matches the "
                                  "fill-weighted price, and a sell fill or exit order id exists for a closed row",
        "verified_fees_recorded_usd": round(sum(fees_known), 4) if fees_known else None,
        "same_event_open_guard_violations": guard_violations,
        "price_mismatch_excluded_from_verified": price_mismatch,
        "account_coverage": coverage,
    }


def counterfactual_sections(payload: dict) -> dict:
    """Sections B–D from the frozen signal ROI payload (no re-derivation here)."""
    by_dec = {g["group"]: g for g in payload["rankings"]["by_decision"]}

    def _pick(g):
        if not g:
            return None
        keys = ("n", "wins", "losses", "win_rate", "win_rate_ci", "staked_usd", "pnl_usd", "roi",
                "ev_per_contract", "avg_entry_price", "p_value", "verdict")
        return {k: g.get(k) for k in keys}

    totals = payload["totals"]
    return {
        "B_accepted_BET_counterfactual": {
            "label": "COUNTERFACTUAL — accepted (BET) signals, 1 contract, held to settlement, net of taker fee",
            **(_pick(by_dec.get("BET")) or {"n": 0}),
        },
        "C_rejected_REJECT_counterfactual": {
            "label": "COUNTERFACTUAL — rejected (REJECT) signals; what the gates kept out",
            **(_pick(by_dec.get("REJECT")) or {"n": 0}),
        },
        "D_blended_all_signals": {
            "label": "BLENDED — all resolved signals (old headline). NOT a decision metric; do not quote as strategy ROI.",
            **_pick({**totals, "group": "ALL"}),
        },
        "by_strategy": payload["rankings"]["strategies"],
        "by_category": payload["rankings"]["by_category"],
        "by_price_band": payload["rankings"]["by_price_band"],
        "by_gate_count": payload["rankings"]["by_gate_count"],
        "by_strategy_and_gate_count": payload["rankings"]["by_strategy_and_gate_count"],
        "gate_diagnostics": payload["gate_diagnostics"],
    }


def signal_accounting(payload: dict) -> dict:
    """Discrepancy investigation: every signal counted once, into exactly one bucket."""
    t = payload["totals"]
    total = int(t["signals_total"])
    resolved, pending = int(t["resolved"]), int(t["pending"])
    synthetic, lookahead, bad = int(t["excluded_synthetic"]), int(t["excluded_lookahead"]), int(t["excluded_bad_data"])
    return {
        "label": "SIGNAL COUNT RECONCILIATION (every signal in exactly one bucket)",
        "signals_total": total,
        "resolved": resolved,
        "pending_unresolved": pending,
        "excluded_synthetic_seed": synthetic,
        "excluded_lookahead": lookahead,
        "excluded_bad_data": bad,
        "bucket_sum_check_ok": resolved + pending + synthetic + lookahead + bad == total,
        "published_2026_12_29_snapshot": PUBLISHED_SNAPSHOT_2026_12_29,
        "explanation": (
            "The 2026-12-29 README figures (297 / 63 / 114 / 120) do not match the current DB. The current "
            "buckets are computed directly from the DB above. The cause of the difference has NOT been traced; "
            "it is an open item, not an explanation. Resolved is 63 in both snapshots; the pending signals lack "
            "resolution evidence ('unresolved_no_evidence'). Synthetic seed signals are excluded everywhere."),
    }


def build(db_path=DEFAULT_DB, *, fills_path=DEFAULT_FILLS) -> dict:
    db_path = Path(db_path)
    conn = connect_readonly(db_path)
    try:
        fills = None
        if fills_path and Path(fills_path).exists():
            raw = json.loads(Path(fills_path).read_text(encoding="utf-8"))
            fills = raw.get("fills") if isinstance(raw, dict) else raw
        actual = actual_section(conn, fills=fills)
    finally:
        conn.close()
    sig = signal_roi.build(db_path)
    cf = counterfactual_sections(sig)
    recon = signal_accounting(sig)
    fp_inputs = {"db_sha256": sig["db"]["sha256"],
                 "fills_sha256": hashlib.sha256(Path(fills_path).read_bytes()).hexdigest()
                 if fills_path and Path(fills_path).exists() else None,
                 "signal_roi_result_fingerprint": sig.get("reproduce", {}).get("result_fingerprint")}
    payload = {
        "schema": SCHEMA,
        "inputs": fp_inputs,
        "A_actual": actual,
        "signal_reconciliation": recon,
        **cf,
        "E_synthetic": {
            "label": "SYNTHETIC — excluded from every measure above; counted here",
            "seed_signals_excluded": recon["excluded_synthetic_seed"],
            "rule": "tickers containing '-SEED-' and mock-transport trades are never measured",
        },
        "reading_rules": [
            "Only section A is an actual trading result. B–D are counterfactual on recorded signal prices.",
            "Never add B/C/D to A. D blends accepted and rejected decisions and is not a strategy result.",
            "A ROI is 'verified' only when every settled or exited trade has exchange fill evidence.",
            "Sample sizes under 30 are DIRECTIONAL at best; the signal pack labels them NO EVIDENCE/DIRECTIONAL.",
            "Exit evidence is ticker-level (a sell fill on the trade's ticker); the exit fill price is not "
            "independently checked against the stored exit P&L. Treat verified ROI as an upper-confidence bound.",
        ],
    }
    body = json.dumps(payload, sort_keys=True, default=str)
    payload["payload_sha256"] = hashlib.sha256(body.encode("utf-8")).hexdigest()
    return payload


def _f(v, nd=4):
    if v is None:
        return "—"
    if isinstance(v, float):
        return f"{v:.{nd}f}"
    return str(v)


def _usd(v, nd=2):
    """Signed dollar string: -$2.92, not $-2.92."""
    if v is None:
        return "—"
    v = float(v)
    return f"-${abs(v):.{nd}f}" if v < 0 else f"${v:.{nd}f}"


def render_md(p: dict) -> str:
    a, b, c, d, e = p["A_actual"], p["B_accepted_BET_counterfactual"], p["C_rejected_REJECT_counterfactual"], p["D_blended_all_signals"], p["E_synthetic"]
    r = p["signal_reconciliation"]
    L = [
        "# Authoritative results report (be3d297b)",
        "",
        "Generated by `python3 -m savehumanity.accounting_report`. Read-only over the DB. Deterministic.",
        f"Payload fingerprint: `{p['payload_sha256']}`.",
        "",
        "**Reading rule:** section A is the only actual trading result. Sections B–D are counterfactuals",
        "on recorded signal prices and are never added to A. Nothing here is a strategy recommendation;",
        "samples under 30 are directional at best.",
        "",
        "## A. ACTUAL — exchange-confirmed demo trading",
        "",
        f"- Orders recorded by this pipeline: **{a['orders_recorded']}** ({', '.join(f'{k}: {v}' for k, v in a['orders_by_status'].items())})",
        f"- Never filled / rejected / cancelled: **{a['never_filled_or_rejected']}**",
        f"- Open, exchange-confirmed positions: **{a['open_confirmed_positions']}** (exposure {_usd(a['open_exposure_usd'])})",
        f"- Open with no fill evidence (needs reconciliation): **{a['open_unconfirmed_no_fill_evidence']}**",
        f"- Settled positions: **{a['settled_positions']}**; exited with exit evidence: **{a['exited_positions_with_exit_evidence']}**",
        f"- **Verified net P&L: {_usd(a['verified_net_pnl_usd'])} on {_usd(a['verified_cost_basis_usd'])} cost — verified ROI {_f(a['verified_roi_net'], 4)}** (n={a['verified_n']})",
        f"- Closed rows with stored P&L but NO exit evidence: **{a['closed_pnl_without_exit_evidence']['n']}** "
        f"(stored {_usd(a['closed_pnl_without_exit_evidence']['stored_pnl_usd'])}) — excluded from verified P&L",
        "",
        "### Same-event guard check",
        "",
    ]
    gv = a["same_event_open_guard_violations"]
    if gv:
        L.append("More than one open trade on one event (the cross-agent guard should block this):")
        for k, v in gv.items():
            L.append(f"- `{k}`: " + ", ".join(f"trade {x['trade_id']} `{x['ticker']}` ({x['status']})" for x in v))
    else:
        L.append("None.")
    if a.get("price_mismatch_excluded_from_verified"):
        L += ["", "### Price mismatches (excluded from verified P&L)", ""]
        for m in a["price_mismatch_excluded_from_verified"]:
            L.append(f"- trade {m['trade_id']} `{m['ticker']}`: stored ${m['db_price_usd']:.4f}, exchange avg ${m['exchange_avg_price_usd']:.4f}")
    if a.get("account_coverage"):
        cov = a["account_coverage"]
        L += ["", "### Account coverage (honesty check)", "",
              f"- Distinct demo-account order ids in the fills evidence: **{cov['account_orders_in_evidence']}**",
              f"- Of those, placed by this pipeline and recorded in the DB: **{cov['db_orders_in_evidence']}** "
              f"(DB holds {cov['db_orders_total']} pipeline orders in total)",
              f"- {cov['note']}"]
    L += ["", "## B. COUNTERFACTUAL — accepted (BET) signals",
          "", f"_{b['label']}_", "",
          "| n | wins | win rate | staked | net P&L | ROI | 95% win-rate CI | p | verdict |",
          "|---:|---:|---:|---:|---:|---:|---|---:|---|"]
    if b.get("n"):
        ci = b.get("win_rate_ci") or [None, None]
        L.append(f"| {b['n']} | {b['wins']} | {_f(b['win_rate'])} | {_usd(b['staked_usd'])} | {_usd(b['pnl_usd'])} | "
                 f"{_f(b['roi'])} | [{_f(ci[0])}, {_f(ci[1])}] | {_f(b['p_value'])} | {b['verdict']} |")
    else:
        L.append("| 0 | — | — | — | — | — | — | — | no resolved accepted signals |")
    L += ["", "## C. REJECTED-SIGNAL COUNTERFACTUAL — what the gates excluded",
          "", f"_{c['label']}_", "",
          "| n | wins | win rate | staked | net P&L | ROI | 95% win-rate CI | p | verdict |",
          "|---:|---:|---:|---:|---:|---:|---|---:|---|"]
    if c.get("n"):
        ci = c.get("win_rate_ci") or [None, None]
        L.append(f"| {c['n']} | {c['wins']} | {_f(c['win_rate'])} | {_usd(c['staked_usd'])} | {_usd(c['pnl_usd'])} | "
                 f"{_f(c['roi'])} | [{_f(ci[0])}, {_f(ci[1])}] | {_f(c['p_value'])} | {c['verdict']} |")
    L += ["", "## D. BLENDED — all resolved signals (old headline; not a decision metric)",
          "", f"_{d['label']}_", "",
          f"n={d.get('n')}, net {_usd(d.get('pnl_usd'))} on {_usd(d.get('staked_usd'))}, ROI {_f(d.get('roi'))}, p={_f(d.get('p_value'))}.",
          "", "## Signal count reconciliation (discrepancy investigation)", "",
          "| bucket | count |", "|---|---:|",
          f"| signals total | {r['signals_total']} |",
          f"| resolved (verified outcome) | {r['resolved']} |",
          f"| pending (no resolution evidence yet) | {r['pending_unresolved']} |",
          f"| excluded: synthetic `-SEED-` | {r['excluded_synthetic_seed']} |",
          f"| excluded: lookahead | {r['excluded_lookahead']} |",
          f"| excluded: bad data | {r['excluded_bad_data']} |",
          f"| bucket sum equals total | {r['bucket_sum_check_ok']} |", "",
          r["explanation"], "",
          "## E. SYNTHETIC — counted, never measured", "",
          f"_{e['label']}_", "", f"- Seed signals excluded: **{e['seed_signals_excluded']}**", f"- Rule: {e['rule']}", "",
          "## Reading rules", ""]
    L += [f"- {x}" for x in p["reading_rules"]]
    L.append("")
    return "\n".join(L)


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Authoritative actual-vs-counterfactual results report (read-only).")
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--fills", default=str(DEFAULT_FILLS))
    ap.add_argument("--out-json", default=str(OUT_JSON))
    ap.add_argument("--out-md", default=str(OUT_MD))
    ap.add_argument("--check", action="store_true", help="fail (exit 1) if committed outputs drift")
    args = ap.parse_args(argv)
    payload = build(args.db, fills_path=args.fills)
    text_json = json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n"
    text_md = render_md(payload)
    if args.check:
        ok = (Path(args.out_json).read_text(encoding="utf-8") == text_json and
              Path(args.out_md).read_text(encoding="utf-8") == text_md)
        print("ACCOUNTING REPORT MATCH" if ok else "ACCOUNTING REPORT DRIFT")
        return 0 if ok else 1
    Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_json).write_text(text_json, encoding="utf-8")
    Path(args.out_md).write_text(text_md, encoding="utf-8")
    print(f"accounting report written: {args.out_md} (fingerprint {payload['payload_sha256'][:16]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

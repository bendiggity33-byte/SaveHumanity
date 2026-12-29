#!/usr/bin/env python3
"""Audit trades↔positions correlation (session b682dfa8, claim #377).

Read-only by construction:
  * DB is opened with sqlite ``mode=ro`` — this script cannot write the
    ledger DB (unlike ``savehumanity.db.connect``, which runs DDL).
  * Optional ``--exchange-check`` performs ONE read-only DEMO
    ``GET /portfolio/positions`` when KALSHI_KEY_ID/KALSHI_PRIVATE_KEY are in
    the environment (GitHub Actions secrets). It never places, cancels, or
    hedges an order, and never prints key material. Without secrets the
    exchange half is reported as SKIPPED — locally there is no way to prove
    exchange-side correlation, only DB-side.

Exit codes: 0 = no ERROR (and no WARN unless --allow-warnings), 1 = findings
at/above the failing level, 2 = usage/DB error.
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from savehumanity.position_guard_b682dfa8 import FILLED_LIKE_STATUSES, audit_trades  # noqa: E402


def _exchange_positions() -> tuple[list[dict] | None, str]:
    """Read-only DEMO positions fetch. Returns (positions, status_note)."""
    key_id = os.environ.get("KALSHI_KEY_ID")
    pem = os.environ.get("KALSHI_PRIVATE_KEY")
    if not key_id or not pem:
        return None, "SKIPPED (KALSHI_KEY_ID/KALSHI_PRIVATE_KEY not set in environment)"
    try:
        from savehumanity.kalshi_client import KalshiClient
        client = KalshiClient(key_id=key_id, private_key_pem=pem)  # demo allowlist asserted inside
        raw = client.get_positions()
    except Exception as exc:  # network/auth — report, never crash the audit
        return None, f"FAILED ({type(exc).__name__}: {exc})"
    positions = []
    for row in (raw or {}).get("market_positions") or []:
        if not isinstance(row, dict):
            continue
        def _qty(v):
            try:
                return int(float(v or 0))
            except (TypeError, ValueError):
                return 0
        yes, no = _qty(row.get("yes")), _qty(row.get("no"))
        if yes or no:
            positions.append({"ticker": row.get("market_ticker") or row.get("ticker"),
                              "yes": yes, "no": no})
    return positions, f"OK ({len(positions)} held market(s))"


def exchange_audit(conn, positions: list[dict]) -> list[dict]:
    """Correlate open local trades against exchange-held positions."""
    findings = []
    held = {p["ticker"]: p for p in positions if p.get("ticker")}
    covered: set[str] = set()
    rows = conn.execute(
        "SELECT id, ticker, side, status FROM trades").fetchall()
    for r in rows:
        tid, ticker, side, status = r["id"], r["ticker"], r["side"], r["status"]
        pos = held.get(ticker)
        has_qty = bool(pos and pos["yes" if side == "yes" else "no"] > 0)
        if has_qty:
            covered.add(ticker)
            continue
        if status in FILLED_LIKE_STATUSES:
            findings.append({
                "level": "ERROR", "code": "EXCHANGE_MISSING_POSITION",
                "detail": f"trade {tid} ({ticker} {side}) is '{status}' locally "
                          "but the DEMO exchange holds no such position",
                "trade_id": tid, "ticker": ticker})
        elif status in ("resting", "accepted", "pending", "open", "placed", "placed_local"):
            findings.append({
                "level": "INFO", "code": "EXCHANGE_UNFILLED",
                "detail": f"trade {tid} ({ticker}) is '{status}' with no exchange "
                          "position yet (resting/unfilled is expected)",
                "trade_id": tid, "ticker": ticker})
    for ticker, pos in sorted(held.items()):
        if ticker not in covered:
            findings.append({
                "level": "WARN", "code": "EXCHANGE_ORPHAN_POSITION",
                "detail": f"exchange holds {ticker} {pos} with no correlating "
                          "filled local trade (placed by another cycle/agent?)",
                "ticker": ticker})
    return findings


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", default=str(ROOT / "data" / "savehumanity.db"))
    ap.add_argument("--exchange-check", action="store_true",
                    help="also correlate against live DEMO positions (read-only)")
    ap.add_argument("--allow-warnings", action="store_true",
                    help="WARN findings do not fail the audit")
    ap.add_argument("--json", action="store_true", help="print JSON report")
    args = ap.parse_args(argv)

    try:
        conn = sqlite3.connect(f"file:{Path(args.db).resolve()}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
    except Exception as exc:
        print(f"cannot open DB read-only: {exc}", file=sys.stderr)
        return 2

    report = audit_trades(conn)
    exchange_note = "not requested"
    if args.exchange_check:
        positions, exchange_note = _exchange_positions()
        if positions is not None:
            report["findings"] += exchange_audit(conn, positions)
            counts: dict[str, int] = {}
            for f in report["findings"]:
                counts[f["level"]] = counts.get(f["level"], 0) + 1
            report["finding_counts_by_level"] = counts
    report["exchange_check"] = exchange_note

    if args.json:
        print(json.dumps(report, indent=2, default=str))
    else:
        print(f"Trades: {report['trades_total']} total, {report['open_trades']} open")
        print(f"Exchange correlation: {exchange_note}")
        for f in report["findings"]:
            print(f"[{f['level']}] {f['code']}: {f['detail']}")
        if not report["findings"]:
            print("No findings.")
        print(f"Counts by level: {report['finding_counts_by_level'] or 'none'}")

    if report["finding_counts_by_level"].get("ERROR"):
        return 1
    if report["finding_counts_by_level"].get("WARN") and not args.allow_warnings:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

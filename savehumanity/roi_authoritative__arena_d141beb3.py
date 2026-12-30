"""Single authoritative ROI report (Priority 2, session arena/d141beb3).

This module does NOT compute a new headline. It reuses the classifier, fee
model and statistics in ``signal_roi`` and adds the three things that report
does not separate:

  A. EXCHANGE-CONFIRMED  - realized P&L from trades whose fills are recorded
     in ``trade_fills`` (filled contracts only, confirmed fees). Nothing else.
  B. ACCEPTED COUNTERFACTUAL - every resolved signal the strategy decided to
     BET, priced as if 1 contract were taken at the signal price. Hypothetical.
  C. REJECTED COUNTERFACTUAL - resolved signals the strategy REJECTED, same
     pricing. Hypothetical; shows whether the gates removed winners or losers.

The three are NEVER summed into one figure. Synthetic fixture tickers
(``-SEED-``) are excluded from B and C and counted separately. Pending
signals are reported as a count only. Every table states its source.

Read-only: the DB is opened with ``mode=ro``.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from . import signal_roi as sr

SCHEMA = "roi-authoritative-v1"


def _open_ro(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _has_table(conn, name: str) -> bool:
    return conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)
    ).fetchone() is not None


def exchange_confirmed(conn) -> dict:
    """Section A. Only trades with a recorded fill are counted, and only the
    filled quantity. Unfilled, resting, cancelled and rejected orders are
    excluded and counted separately so nothing is hidden."""
    base = {"source": "trade_fills (exchange-confirmed)", "trades_with_fill_record": 0,
            "realized_trades": 0, "contracts_filled": 0, "fees_usd": None,
            "realized_pnl_usd": None, "roi": None, "note": None}
    if not _has_table(conn, "trade_fills"):
        base["note"] = ("trade_fills table absent: schema predates the order/fill layer. "
                        "No exchange-confirmed P&L can be stated.")
        return base
    rows = conn.execute(
        "SELECT t.id, t.status, f.filled_contracts, f.avg_fill_price_usd, f.fees_usd, "
        "f.exit_filled_contracts, f.exit_avg_price_usd, f.exit_fees_usd, f.exit_realized_usd "
        "FROM trades t JOIN trade_fills f ON f.trade_id = t.id").fetchall()
    base["trades_with_fill_record"] = len(rows)
    filled = [r for r in rows if (r["filled_contracts"] or 0) > 0]
    realized = [r for r in filled if r["exit_realized_usd"] is not None]
    base["contracts_filled"] = sum(int(r["filled_contracts"] or 0) for r in filled)
    base["realized_trades"] = len(realized)
    if realized:
        pnl = sum(float(r["exit_realized_usd"]) for r in realized)
        staked = sum(float(r["filled_contracts"]) * float(r["avg_fill_price_usd"] or 0)
                     + float(r["fees_usd"] or 0) for r in realized)
        base["realized_pnl_usd"] = round(pnl, 4)
        base["fees_usd"] = round(sum(float(r["fees_usd"] or 0) for r in realized), 4)
        base["roi"] = round(pnl / staked, 4) if staked else None
    return base


def order_outcomes(conn) -> dict:
    """Every order, grouped by lifecycle state, so accepted-but-unfilled orders
    are visible and never mistaken for executed trades."""
    out = {"source": "trades.status", "by_status": {}}
    for r in conn.execute("SELECT status, COUNT(*) n FROM trades GROUP BY status ORDER BY n DESC"):
        out["by_status"][r["status"] or "NULL"] = r["n"]
    out["total_trades"] = sum(out["by_status"].values())
    return out


def _counterfactual(rows: list[dict]) -> dict:
    return sr.stats(rows)


def build(db_path: str, finals_db: str | None = None) -> dict:
    conn = _open_ro(db_path)
    try:
        signals = sr.load_universe(conn)
        use_finals = bool(finals_db) and Path(finals_db).exists()
        ctx = sr.build_settlement_index(conn, Path(finals_db) if use_finals else None,
                                        want_finals=use_finals)
        sources = ("resolutions", "finals") if use_finals else ("resolutions",)
        rows = sr.classify(signals, ctx, sources=sources)
        exchange = exchange_confirmed(conn)
        orders = order_outcomes(conn)
    finally:
        conn.close()

    resolved = [r for r in rows if r["bucket"] == sr.BUCKET_RESOLVED]
    pending = [r for r in rows if r["bucket"] == sr.BUCKET_PENDING]
    synthetic = [r for r in rows if r["bucket"] == sr.BUCKET_SYNTHETIC]
    lookahead = [r for r in rows if r["bucket"] == sr.BUCKET_LOOKAHEAD]
    bad = [r for r in rows if r["bucket"] == sr.BUCKET_BAD]

    accepted = [r for r in resolved if (r.get("decision") or "").upper() == "BET"]
    rejected = [r for r in resolved if (r.get("decision") or "").upper() != "BET"]

    def block(rs):
        s = _counterfactual(rs)
        return {k: s.get(k) for k in ("n", "wins", "losses", "win_rate", "win_rate_ci",
                                      "staked_usd", "pnl_usd", "roi", "p_value", "verdict")}

    reconciliation = {
        "signals_total": len(rows),
        "resolved": len(resolved),
        "pending": len(pending),
        "excluded_synthetic": len(synthetic),
        "excluded_lookahead": len(lookahead),
        "excluded_bad_data": len(bad),
        "sums_to_total": (len(resolved) + len(pending) + len(synthetic)
                          + len(lookahead) + len(bad)) == len(rows),
        "accepted_resolved": len(accepted),
        "rejected_resolved": len(rejected),
        "accepted_plus_rejected_equals_resolved": len(accepted) + len(rejected) == len(resolved),
    }

    return {
        "schema": SCHEMA,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "db": Path(db_path).name,
        "sources_used": list(sources),
        "reconciliation": reconciliation,
        "A_exchange_confirmed": exchange,
        "order_lifecycle": orders,
        "B_accepted_counterfactual_hypothetical": block(accepted),
        "C_rejected_counterfactual_hypothetical": block(rejected),
        "D_pending": {"count": len(pending), "note": "unsettled; no P&L stated"},
        "E_synthetic_excluded": {"count": len(synthetic),
                                 "note": "fixture tickers (-SEED-); never settle; not evidence"},
        "breakdowns": {
            "by_strategy_accepted": _groups(accepted, lambda r: r.get("strategy_id") or "UNKNOWN"),
            "by_category_accepted": _groups(accepted, lambda r: r.get("category") or "Other"),
            "by_entry_price_accepted": _groups(accepted, _price_band),
            "by_gate_count_accepted": _groups(accepted, lambda r: f"{r['gates_passed']}/{r['gates_total'] or 10}"),
        },
        "warnings": [
            "Sections B and C are HYPOTHETICAL counterfactuals at 1 contract per signal. "
            "They are not exchange-confirmed and must not be added to section A.",
            "Section A is empty until trade_fills is populated from a read-only exchange pull."
            if exchange["realized_trades"] == 0 else "",
        ],
    }


def _price_band(r):
    p = float(r.get("price_usd") or 0)
    lo = int(p * 10) / 10
    return f"{lo:.1f}-{lo + 0.1:.1f}"


def _groups(rows, key):
    buckets: dict[str, list] = {}
    for r in rows:
        buckets.setdefault(str(key(r)), []).append(r)
    out = []
    for k, rs in sorted(buckets.items()):
        s = sr.stats(rs)
        out.append({"group": k, "n": s["n"], "roi": s["roi"], "pnl_usd": s["pnl_usd"],
                    "verdict": s["verdict"]})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--finals-db", default=None)
    ap.add_argument("--out", default="data/roi/authoritative_roi_latest.json")
    args = ap.parse_args(argv)
    payload = build(args.db, args.finals_db)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n")
    print(json.dumps({"out": str(out), "reconciliation": payload["reconciliation"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

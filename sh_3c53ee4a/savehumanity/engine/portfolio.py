"""Portfolio tracking (READ-ONLY): demo balance/positions when credentials
work, merged with our own store (orders placed, gate decisions, exposure).

This module never writes orders. It produces the portfolio section of the
trade-analysis report: cash, positions, our recorded exposure in 1-unit
terms, and realised/unrealised P&L where outcomes are known.
"""
from __future__ import annotations

from ..timeutil import now_iso


def summarize_store(store, *, unit_usd: float) -> dict:
    """Store-derived exposure from recorded idempotent orders."""
    rows = [dict(r) for r in store.db.execute("SELECT * FROM orders_idem ORDER BY created_iso")]
    by_ticker: dict[str, dict] = {}
    for r in rows:
        t = by_ticker.setdefault(r["ticker"], {"ticker": r["ticker"], "orders": 0,
                                               "contracts": 0.0, "notional_usd": 0.0})
        t["orders"] += 1
        t["contracts"] += float(r["count_contracts"] or 0)
        t["notional_usd"] += float(r["count_contracts"] or 0) * float(r["price"] or 0)
    gates = store.gate_reports()
    return {
        "generated_at": now_iso(),
        "recorded_orders": len(rows),
        "exposure_by_ticker": sorted(by_ticker.values(), key=lambda x: -x["notional_usd"]),
        "total_notional_usd": round(sum(t["notional_usd"] for t in by_ticker.values()), 4),
        "total_units_exposure": round(sum(t["notional_usd"] for t in by_ticker.values()) / unit_usd, 3) if unit_usd else None,
        "gate_reports_stored": len(gates),
        "gate_passed": sum(1 for g in gates if g.get("allows_trade")),
    }


def fetch_demo_portfolio(client) -> dict:
    """READ-ONLY demo account snapshot (balance + positions + open orders)."""
    return {
        "balance": client.get_balance(),
        "positions": client.get_positions(),
        "recent_orders": client.list_orders(limit=20),
        "fetched_at": now_iso(),
        "note": "demo account, read-only GETs only",
    }

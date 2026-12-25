"""Live tracking: poll Kalshi demo markets into price(t) ticks and settle
tracked events when they resolve ('yes'/'no'), joining official finals
where a game mapping exists. Runs are idempotent (INSERT OR IGNORE ticks).
"""
from __future__ import annotations

from ..collectors.kalshi_public import normalize_markets
from ..timeutil import epoch_s, now_iso, now_utc


def poll_once(client, store, *, categories: list[str] | None = None, limit: int = 100) -> dict:
    """One polling pass. Returns counts; failures are raised to caller logs."""
    quotes = []
    queried = categories or [None]
    for cat in queried:
        payload = client.list_markets(category=cat, limit=limit) if cat else client.list_markets(limit=limit)
        quotes.extend(normalize_markets(payload))
    ts = epoch_s(now_utc())
    added = 0
    resolved = []
    seen = set()
    for q in quotes:
        if q.ticker in seen:
            continue
        seen.add(q.ticker)
        price = q.yes_ask if q.yes_ask is not None else (q.mid if q.mid is not None else q.last_price)
        if q.ticker and price is not None:
            if store.add_tick(q.ticker, ts, now_iso(), float(price), q.yes_bid, q.yes_ask, source="kalshi-poll"):
                added += 1
        if q.result in ("yes", "no"):
            resolved.append({"ticker": q.ticker, "result": q.result, "status": q.status})
    store.log_finding(now_iso(), "poll", f"quotes={len(seen)} ticks_added={added} resolved={len(resolved)}")
    return {"quotes": len(seen), "ticks_added": added, "resolved": resolved}


def time_price_relationship(ticks: list[dict]) -> dict:
    """Descriptive relationship between price and time for one ticker series:
    price now vs at fixed horizons before expiry, and drift per hour.
    (Fitted relationships live in backtest; this stays descriptive.)"""
    if len(ticks) < 2:
        return {"n": len(ticks)}
    t0, t1 = ticks[0], ticks[-1]
    dt_h = (t1["ts_epoch_s"] - t0["ts_epoch_s"]) / 3600.0
    return {
        "n": len(ticks),
        "span_hours": round(dt_h, 3),
        "first_price": t0["price_usd"], "last_price": t1["price_usd"],
        "drift_usd_per_hour": round((t1["price_usd"] - t0["price_usd"]) / dt_h, 6) if dt_h > 0 else None,
        "min_price": min(t["price_usd"] for t in ticks),
        "max_price": max(t["price_usd"] for t in ticks),
    }

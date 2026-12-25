"""Kalshi public-market polling -> MarketQuote rows + price(t) ticks.

Categories required by the user (weather, culture, crypto, elections,
politics, tech/science, mentions, economics, commodities, finance,
companies, perps, invest, sports) are DISCOVERED from the market payloads
(category / series_ticker fields as returned), not hard-coded: whatever
the demo API returns is stored verbatim with provenance. Ticker-prefix
sports matching (e.g. KXNRA... style series) is a mapping heuristic kept
in one place below and flagged as such.
"""
from __future__ import annotations

from ..models import MarketQuote
from ..timeutil import now_iso

USER_CATEGORIES = ["weather", "culture", "crypto", "elections", "politics",
                   "tech and science", "mentions", "economics", "commodities",
                   "finance", "companies", "perps", "invest", "sports"]


def _f(v):
    try:
        return float(v) if v is not None else None
    except (TypeError, ValueError):
        return None


def dollars_or_cents(v) -> float | None:
    """Kalshi payloads historically mixed cents ints and *_dollars strings.
    Normalise conservatively: values > 1.5 are treated as cents."""
    x = _f(v)
    if x is None:
        return None
    return x / 100.0 if x > 1.5 else x


def normalize_market(m: dict, retrieved_iso: str | None = None) -> MarketQuote:
    q = MarketQuote(
        ticker=str(m.get("ticker", "")),
        event_ticker=str(m.get("event_ticker", "")),
        title=str(m.get("title") or m.get("yes_sub_title") or ""),
        category=str(m.get("category", "")),
        series_ticker=str(m.get("series_ticker", "")),
        yes_bid=dollars_or_cents(m.get("yes_bid_dollars", m.get("yes_bid"))),
        yes_ask=dollars_or_cents(m.get("yes_ask_dollars", m.get("yes_ask"))),
        last_price=dollars_or_cents(m.get("last_price_dollars", m.get("last_price"))),
        result=(str(m["result"]).lower() if m.get("result") else None),
        status=str(m.get("status", "")),
        expires_iso=m.get("expiration_time") or m.get("close_time"),
        retrieved_iso=retrieved_iso or now_iso(),
        rules_primary=str(m.get("rules_primary", "") or ""),
        subtitle=str(m.get("yes_sub_title", "") or ""),
    )
    return q


def normalize_markets(payload: dict, retrieved_iso: str | None = None) -> list[MarketQuote]:
    rows = payload.get("markets") or payload.get("market") or []
    if isinstance(rows, dict):
        rows = [rows]
    return [normalize_market(m, retrieved_iso) for m in rows if isinstance(m, dict) and m.get("ticker")]

"""Live price-time tracking helpers: sharp-move news links + resolution watch."""
from __future__ import annotations

import urllib.parse


def news_search_url(query: str) -> str:
    """A *search* link (honest: not a verified article). Analyst opens it to
    find what news moved the contract >= $0.10."""
    return "https://news.google.com/search?q=" + urllib.parse.quote(query)


def sharp_move_cards(store, min_move=0.10):
    cards = []
    for mv in store.sharp_moves(min_move):
        q = f"{mv['ticker']} Kalshi price move"
        cards.append({**mv, "news_search": news_search_url(q),
                      "note": "Open the search link to identify the news catalyst; verify in primary sources before acting."})
    return cards


def poll_ticker(client, store, ticker, series=None, source="rest-poll"):
    m = client.get_market(ticker)
    market = m.get("market", m)
    def cents(k):
        v = market.get(k)
        return (v / 100.0) if isinstance(v, (int, float)) and v and v > 1 else v
    store.insert_tick(
        ticker=ticker, series=series or market.get("series_ticker"),
        yes_bid=cents("yes_bid"), yes_ask=cents("yes_ask"), yes_last=cents("yes_last") or cents("last_price"),
        no_bid=cents("no_bid"), no_ask=cents("no_ask"),
        volume=market.get("volume"), source=source)
    return market

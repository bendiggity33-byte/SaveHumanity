"""Sharp-move detection: |price change| >= $0.10 within a window.

For each detected move we record ticker, window (seconds), from/to USD
prices and a NEWS SEARCH link (a constructed search URL, clearly a search
— never a fabricated article URL). A human/agent can then attach the
actual article found. Moves are also the input to the 'what caused this?'
section of the trade-analysis report.
"""
from __future__ import annotations

import urllib.parse


def news_search_url(query: str) -> str:
    return "https://news.google.com/search?q=" + urllib.parse.quote(query)


def detect_sharp_moves(ticks: list[dict], *, threshold: float = 0.10, window_s: int = 3600) -> list[dict]:
    """ticks: rows with ticker, ts_epoch_s, price_usd (sorted by time)."""
    moves = []
    by_ticker: dict[str, list[dict]] = {}
    for t in ticks:
        by_ticker.setdefault(t["ticker"], []).append(t)
    for ticker, rows in by_ticker.items():
        rows = sorted(rows, key=lambda r: r["ts_epoch_s"])
        for i, r in enumerate(rows):
            for j in range(i + 1, len(rows)):
                dt = rows[j]["ts_epoch_s"] - r["ts_epoch_s"]
                if dt > window_s:
                    break
                mv = rows[j]["price_usd"] - r["price_usd"]
                if abs(mv) >= threshold:
                    moves.append({
                        "ticker": ticker, "window_s": int(dt),
                        "from_price": r["price_usd"], "to_price": rows[j]["price_usd"],
                        "move_usd": round(mv, 4), "ts_epoch_s": rows[j]["ts_epoch_s"],
                        "news_search_url": news_search_url(f"{ticker} kalshi price move"),
                        "note": "search link (not a verified article); attach cause after review",
                    })
                    break  # one event per anchor tick
    return moves

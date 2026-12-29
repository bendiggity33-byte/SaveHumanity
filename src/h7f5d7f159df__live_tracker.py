"""24/7 live event tracking: price as a function of time.

Tracks every event until resolution (yes/no), records price snapshots
with timestamps, detects sharp jumps (>= $0.10 either direction) and
attaches official-source links for news that may have caused them.
"""
from __future__ import annotations

import time
from typing import Any, Optional

from h3ddd1ed648b__config import JUMP_THRESHOLD_USD

# Official sources consulted when a sharp jump is detected.
NEWS_SOURCES = {
    "weather": ["https://www.weather.gov", "https://www.noaa.gov"],
    "sports": ["https://www.nba.com", "https://www.nfl.com", "https://www.espn.com"],
    "finance": ["https://www.federalreserve.gov", "https://www.sec.gov"],
    "default": ["https://www.reuters.com", "https://www.apnews.com"],
}


def record_snapshot(series: dict[str, list], event_id: str, price: float, ts: Optional[float] = None) -> dict:
    """Append one price-time snapshot. Returns the snapshot row."""
    row = {"event_id": event_id, "price": price, "ts": ts or time.time()}
    series.setdefault(event_id, []).append(row)
    return row


def detect_jumps(series: dict[str, list], category: str = "default") -> list[dict]:
    """Find consecutive-snapshot moves >= $0.10. Attach news links."""
    jumps = []
    for event_id, rows in series.items():
        for prev, curr in zip(rows, rows[1:]):
            move = curr["price"] - prev["price"]
            if abs(move) >= JUMP_THRESHOLD_USD:
                jumps.append({
                    "event_id": event_id,
                    "from_price": prev["price"],
                    "to_price": curr["price"],
                    "move": round(move, 4),
                    "ts": curr["ts"],
                    "news_links": NEWS_SOURCES.get(category, NEWS_SOURCES["default"]),
                    "note": "Sharp move detected; review linked official sources for the cause.",
                })
    return jumps


def resolution_status(event: dict) -> str:
    """'yes' | 'no' | 'open' — events are tracked until resolved."""
    if event.get("resolved") is True:
        return "yes"
    if event.get("resolved") is False:
        return "no"
    return "open"

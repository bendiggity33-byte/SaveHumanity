"""Kalshi demo WebSocket support.

Endpoint: wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2
The handshake is signed like REST (GET, path /trade-api/ws/v2, headers
KALSHI-ACCESS-*). The pure parser (parse_message) is unit-tested without
any network; the live loop is optional (requires the `websockets`
package) and is used only by long-running trackers — scheduled GitHub
Actions polling covers the price(t) series requirement on a cron cadence,
and the always-on WS tracker is documented as a deployment option in
LIMITATIONS (GitHub-hosted runners cannot hold a 24/7 socket).
"""
from __future__ import annotations

import json


def parse_message(raw: str | bytes) -> dict | None:
    """Parse one WS frame defensively. Returns None for non-JSON/heartbeat."""
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8", "replace")
    try:
        msg = json.loads(raw)
    except (ValueError, TypeError):
        return None
    if not isinstance(msg, dict):
        return None
    return msg


def tick_from_message(msg: dict) -> dict | None:
    """Extract a price tick from a ticker-channel message, if present.

    Kalshi ticker messages carry market_ticker and yes_bid/yes_ask (or
    price-like fields depending on channel/options). We accept the common
    shapes and return None otherwise — never guess a price.
    """
    if msg.get("type") != "ticker":
        return None
    d = msg.get("msg") or {}
    ticker = d.get("market_ticker") or msg.get("market_ticker")
    def _dollars(v):
        if v is None:
            return None
        try:
            f = float(v)
        except (TypeError, ValueError):
            return None
        return f / 100.0 if f > 1.0 else f  # cents -> dollars when clearly cents
    yes_bid = _dollars(d.get("yes_bid") if d.get("yes_bid") is not None else d.get("yes_bid_dollars"))
    yes_ask = _dollars(d.get("yes_ask") if d.get("yes_ask") is not None else d.get("yes_ask_dollars"))
    last = _dollars(d.get("price") if d.get("price") is not None else d.get("yes_price_dollars"))
    if ticker is None or (yes_bid is None and yes_ask is None and last is None):
        return None
    mid = None
    if yes_bid is not None and yes_ask is not None:
        mid = (yes_bid + yes_ask) / 2.0
    return {"ticker": ticker, "yes_bid": yes_bid, "yes_ask": yes_ask,
            "price_usd": mid if mid is not None else last}


async def run_tracker(tickers: list[str], cfg, on_tick, *, duration_s: float | None = None) -> None:
    """Live loop (requires `websockets`). Signs the handshake per Kalshi docs."""
    import asyncio
    import time

    import websockets  # type: ignore

    from ..timeutil import epoch_ms
    from .signing import build_auth_headers, load_private_key

    key = load_private_key(cfg.private_key_pem)
    headers = build_auth_headers(cfg.key_id, key, "GET", "/trade-api/ws/v2", epoch_ms())
    start = time.time()
    async with websockets.connect(cfg.kalshi_ws_url, additional_headers=headers) as ws:
        await ws.send(json.dumps({
            "id": 1, "cmd": "subscribe",
            "params": {"channels": ["ticker"], "market_tickers": tickers},
        }))
        while duration_s is None or (time.time() - start) < duration_s:
            raw = await asyncio.wait_for(ws.recv(), timeout=30)
            msg = parse_message(raw)
            if msg:
                tick = tick_from_message(msg)
                if tick:
                    on_tick(tick)

"""Kalshi demo WebSocket price tracker (optional dependency: `websockets`).

Official WS: wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2 (docs: API Environments).
Public ticker channel messages carry market_ticker + yes_price/no_price style fields whose
exact names have changed across API revisions (fixed-point migration moved to dollar strings);
this parser therefore accepts several historical field spellings and always records
(price USD float, epoch seconds) derived from whatever YES price field is present.
Without the `websockets` package the tracker degrades to a clear error and callers fall
back to REST polling (scripts/collect_ticks.py) — the 24/7 persistent host is issue #39.
This module never places orders.
"""
from __future__ import annotations
import json, sqlite3, time
from .config import KALSHI_DEMO_WS

def ws_url() -> str:
    return KALSHI_DEMO_WS

def parse_ticker_message(msg: dict, ts_epoch: float | None = None) -> dict | None:
    """Normalize one WS message -> {ticker, yes_mid_usd, ts_epoch} or None if not a ticker tick."""
    if not isinstance(msg, dict): return None
    body = msg.get("msg") if isinstance(msg.get("msg"), dict) else msg
    if not isinstance(body, dict): return None
    ticker = body.get("market_ticker") or body.get("ticker")
    if not ticker: return None
    yes = None
    for key in ("yes_price_dollars", "yes_mid_dollars", "yes_price", "price_dollars", "price"):
        if body.get(key) is not None:
            try: yes = float(body[key]); break
            except Exception: continue
    if yes is None:
        # last-trade price fields
        for key in ("last_price_dollars", "last_price"):
            if body.get(key) is not None:
                try: yes = float(body[key]); break
                except Exception: continue
    if yes is None: return None
    if yes > 1.5: yes = yes / 100.0  # legacy integer cents -> dollars
    return {"ticker": ticker, "yes_mid_usd": yes, "ts_epoch": ts_epoch or time.time()}

def store_tick(c: sqlite3.Connection, tick: dict, source: str = "kalshi-demo-ws"):
    c.execute("INSERT INTO price_ticks(ts_epoch,ticker,series_ticker,category,yes_bid,yes_ask,yes_mid,last_price,source) VALUES(?,?,?,?,?,?,?,?,?)",
              (tick["ts_epoch"], tick["ticker"], "", "", None, None, tick["yes_mid_usd"], tick["yes_mid_usd"], source))
    c.commit()

async def run_stream(tickers: list[str], duration_seconds: float = 60.0, db_path=None, sign_headers_fn=None) -> dict:
    """Stream ticker updates for duration_seconds, checkpointing ticks to SQLite.
    sign_headers_fn: optional callable() -> headers dict (Kalshi WS requires signed handshake)."""
    try:
        import websockets  # type: ignore
    except Exception as e:
        return {"ok": False, "error": f"websockets package unavailable: {e}", "fallback": "REST polling via scripts/collect_ticks.py"}
    from .db import connect
    c = connect(db_path) if db_path else None
    headers = sign_headers_fn() if sign_headers_fn else None
    n = 0; deadline = time.time() + duration_seconds
    kw = {"additional_headers": headers} if headers else {}
    try:
        async with websockets.connect(ws_url(), **kw) as ws:
            await ws.send(json.dumps({"id": 1, "cmd": "subscribe", "params": {"channels": ["ticker"], "market_tickers": tickers}}))
            while time.time() < deadline:
                try:
                    raw = await asyncio_wait(ws, max(0.1, min(5.0, deadline - time.time())))
                except Exception:
                    break
                if raw is None: continue
                try: msg = json.loads(raw)
                except Exception: continue
                tick = parse_ticker_message(msg)
                if tick and c: store_tick(c, tick); n += 1
    except Exception as e:
        return {"ok": False, "error": f"{type(e).__name__}: {e}", "ticks_stored": n}
    return {"ok": True, "ticks_stored": n, "duration_seconds": duration_seconds}

async def asyncio_wait(ws, timeout):
    import asyncio
    try: return await asyncio.wait_for(ws.recv(), timeout=timeout)
    except Exception: return None

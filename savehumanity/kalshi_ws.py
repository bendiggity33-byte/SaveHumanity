"""Kalshi DEMO WebSocket recorder (price-as-function-of-time at tick level).

Endpoint: wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2
(fallback wss://demo-api.kalshi.co/trade-api/ws/v2). GitHub Actions cannot
hold a socket open 24/7 (job time limits), so this recorder is designed to
run (a) locally/foreground and (b) as a bounded Actions job that records
ticks for a fixed window, then exits and commits the tick file. Every
message is appended verbatim (ticker, ts) into price_ticks — the same
schema the REST poller uses — so REST and WS series merge seamlessly.

`websockets` is optional: without it, `record()` logs a limitation and
returns so research continues on REST ticks.
"""
from __future__ import annotations

import json
import time

from .config import KALSHI_DEMO_WS_URLS


async def _run(url, tickers, seconds, db_path, key_id=None, private_key_pem=None):
    import websockets

    from .db import connect
    from .kalshi_client import load_signer
    headers = {}
    if key_id and private_key_pem:
        ts = str(int(time.time() * 1000))
        sign = load_signer(private_key_pem)
        headers = {"KALSHI-ACCESS-KEY": key_id, "KALSHI-ACCESS-TIMESTAMP": ts,
                   "KALSHI-ACCESS-SIGNATURE": sign(f"{ts}GET/trade-api/ws/v2".encode())}
    conn = connect(db_path)
    deadline = time.time() + seconds
    async with websockets.connect(url, additional_headers=headers) as ws:
        await ws.send(json.dumps({"id": 1, "cmd": "subscribe",
                                  "params": {"channels": ["ticker"],
                                             "market_tickers": tickers}}))
        while time.time() < deadline:
            try:
                raw = await ws.recv()
            except Exception:
                break
            try:
                msg = json.loads(raw)
            except Exception:
                continue
            m = msg.get("msg") or {}
            ticker = m.get("market_ticker")
            if not ticker:
                continue
            yes_bid = (m.get("yes_bid") or 0) / 100.0
            yes_ask = (m.get("yes_ask") or 0) / 100.0
            conn.execute("INSERT INTO price_ticks(ticker,ts,yes_bid,yes_ask,yes_mid,last_price,source) VALUES(?,?,?,?,?,?,?)",
                         (ticker, time.time(), yes_bid, yes_ask, (yes_bid + yes_ask) / 2, None, "kalshi_demo_ws"))
            conn.commit()
    conn.close()


def record(tickers, seconds=300, db_path="data/savehumanity.db", key_id=None, private_key_pem=None):
    """Record WS ticks for `seconds`. Returns count-or-error dict; never raises."""
    try:
        import asyncio

        import websockets  # noqa: F401
    except ImportError:
        return {"ok": False, "error": "websockets package not installed; REST polling continues"}
    last_err = None
    for url in KALSHI_DEMO_WS_URLS:
        try:
            asyncio.run(_run(url, tickers, seconds, db_path, key_id, private_key_pem))
            return {"ok": True, "url": url}
        except Exception as e:
            last_err = e
    return {"ok": False, "error": f"all demo WS hosts failed: {last_err}"}

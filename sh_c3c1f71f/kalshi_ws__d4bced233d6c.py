"""kalshi_ws — Kalshi demo WebSocket v2 client (ticker / orderbook_delta).

Verified protocol shape from the official Kalshi starter code
(github.com/Kalshi/kalshi-starter-code-python):
  - connect to wss://<demo-host>/trade-api/ws/v2 passing the SAME signed
    headers used for REST (method GET, path /trade-api/ws/v2) on the
    handshake;
  - subscribe with {"id": n, "cmd": "subscribe",
                    "params": {"channels": [...], "market_tickers": [...]}}.

The sandbox cannot reach the demo WS host (audit LIM-EGRESS-KALSHI); this
module is exercised live only from GitHub Actions. REST polling remains the
primary price-time source; WS is the low-latency enhancement.
"""
from __future__ import annotations

import json
import os
import time
from typing import Any, Callable, Dict, List, Optional

from . import audit

WS_PATH = "/trade-api/ws/v2"
DEMO_WS_URLS = [
    "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2",
    "wss://demo-api.kalshi.co/trade-api/ws/v2",
]
SUBSCRIBE_CHANNELS = ["ticker", "orderbook_delta", "trade"]


def subscribe(client, tickers: Optional[List[str]] = None,
              on_message: Optional[Callable[[Dict[str, Any]], None]] = None,
              max_seconds: float = 30.0,
              url: Optional[str] = None) -> Dict[str, Any]:
    """Open an authenticated WS subscription and collect messages.

    client: a kalshi_api.KalshiClient (live backend only; mock backends are
    skipped with a logged note). Returns {"messages": [...], "error": ...}.
    """
    if getattr(client, "backend", "live") == "mock":
        audit.log_failure("kalshi_ws", "ws subscription skipped: backend=mock (no egress)")
        return {"messages": [], "skipped": "mock-backend"}
    try:
        import websocket  # websocket-client
    except ImportError:
        audit.log_failure("kalshi_ws", "websocket-client not installed")
        return {"messages": [], "error": "websocket-client unavailable"}

    ws_url = url or os.environ.get("KALSHI_DEMO_WS", DEMO_WS_URLS[0])
    headers = [f"{k}: {v}" for k, v in client.signed_headers("GET", WS_PATH).items()]
    messages: List[Dict[str, Any]] = []
    summary = {"messages": messages, "url": ws_url, "subscribed": False}

    def _on_msg(_ws, raw: str):
        try:
            msg = json.loads(raw)
        except ValueError:
            msg = {"raw": raw}
        messages.append(msg)
        if on_message:
            on_message(msg)

    def _on_open(ws):
        sub = {"id": 1, "cmd": "subscribe",
               "params": {"channels": SUBSCRIBE_CHANNELS}}
        if tickers:
            sub["params"]["market_tickers"] = list(tickers)
        ws.send(json.dumps(sub))
        summary["subscribed"] = True

    def _on_err(_ws, err):
        audit.log_failure("kalshi_ws", f"ws error: {err}")

    try:
        ws = websocket.WebSocketApp(
            ws_url, header=headers,
            on_open=_on_open, on_message=_on_msg, on_error=_on_err)
        ws.timeout = 5
        import threading
        th = threading.Thread(target=ws.run_forever, kwargs={"ping_interval": 20}, daemon=True)
        th.start()
        deadline = time.time() + max_seconds
        while time.time() < deadline and th.is_alive():
            time.sleep(0.2)
        try:
            ws.close()
        except Exception:  # noqa: BLE001
            pass
        th.join(timeout=3)
    except Exception as e:  # noqa: BLE001
        audit.log_failure("kalshi_ws", f"ws connect failed: {e}")
        summary["error"] = str(e)[:300]
    return summary


def extract_price_points(messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Normalize ticker/orderbook_delta messages into price x time samples."""
    pts = []
    for m in messages:
        if not isinstance(m, dict):
            continue
        payload = m.get("msg", m) if isinstance(m.get("msg"), dict) else m
        t = payload.get("market_ticker") or payload.get("ticker")
        ts = payload.get("ts") or int(time.time())
        if not t:
            continue
        px = None
        if payload.get("price") is not None:
            try:
                px = int(round(float(payload["price"]) * 100))
            except (TypeError, ValueError):
                px = None
        if px is None and isinstance(payload.get("yes_price"), (int, float)):
            px = int(payload["yes_price"])
        if px is not None:
            pts.append({"ticker": t, "t_s": int(ts), "price_c": px})
    return pts

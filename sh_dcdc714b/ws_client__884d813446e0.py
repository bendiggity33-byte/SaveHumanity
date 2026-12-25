"""ws_client — Kalshi demo WebSocket v2 streaming client.

Endpoint: wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2
(fallback wss://demo-api.kalshi.co/trade-api/ws/v2).

Handshake auth (verified against Kalshi's official starter code in session
arena-c3c1f71f): the WS connect reuses the REST signing scheme —
signature = Ed25519(ts_ms + "GET" + "/trade-api/ws/v2"), headers
KALSHI-ACCESS-KEY / KALSHI-ACCESS-TIMESTAMP / KALSHI-ACCESS-SIGNATURE.

Subscribe frame:
    {"id": <n>, "cmd": "subscribe",
     "params": {"channels": ["ticker"], "market_tickers": [...]}}

Message parsing is deliberately defensive: the live demo message schema is
still flagged (FLAG-WS-AUTH — not yet exercised against the live host from
this repo), so parse_message() accepts both the documented envelope
({"msg": {...}}) and a bare payload, and extracts whichever price fields
are present. Unparsed messages count as 'received' but not 'events'; the
first raw messages of each day are captured by the state store for schema
verification.

This module performs network I/O only inside stream().
"""
from __future__ import annotations

import asyncio
import json
import time

WS_URLS = [
    "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2",
    "wss://demo-api.kalshi.co/trade-api/ws/v2",
]

WS_SIGN_PATH = "/trade-api/ws/v2"

PRICE_FIELDS = ("price", "yes_price", "last_price", "price_cents")
SIDE_FIELDS = ("yes_bid", "yes_ask", "bid", "ask")


def build_headers(key_id: str, private_key_pem: str,
                  signer=None) -> dict | None:
    """Signed handshake headers; None if inputs are missing/unusable."""
    if not key_id or not private_key_pem:
        return None
    try:
        if signer is None:
            from . import uids  # noqa: F401 — not used here; see _sign below
        ts = str(int(time.time() * 1000))
        payload = f"{ts}GET{WS_SIGN_PATH}".encode()
        signature = _sign(private_key_pem, payload)
        return {
            "KALSHI-ACCESS-KEY": key_id,
            "KALSHI-ACCESS-TIMESTAMP": ts,
            "KALSHI-ACCESS-SIGNATURE": signature,
        }
    except Exception:
        return None


def _sign(private_key_pem: str, payload: bytes) -> str:
    import base64
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import (
        Ed25519PrivateKey)
    key = serialization.load_pem_private_key(private_key_pem.encode(),
                                            password=None)
    if not isinstance(key, Ed25519PrivateKey):
        raise TypeError("expected an Ed25519 private key")
    raw = key.sign(payload)
    return base64.b64encode(raw).decode()


def parse_message(raw: str) -> dict | None:
    """Parse one server frame into a tick event (or None if not a tick).

    Event: {"t": epoch_s receive time, "ticker": str, "price": cents-ish,
            "bid": ..., "ask": ..., "srv_ts": server ts if present}.
    """
    try:
        msg = json.loads(raw)
    except (ValueError, TypeError):
        return None
    body = msg
    if isinstance(msg, dict) and isinstance(msg.get("msg"), dict):
        body = msg["msg"]
    if not isinstance(body, dict) or not body.get("market_ticker"):
        return None
    evt = {"t": int(time.time()), "ticker": body["market_ticker"],
           "src": "ws"}
    for f in PRICE_FIELDS:
        if body.get(f) is not None:
            evt["price"] = body[f]
            break
    for f in SIDE_FIELDS:
        if body.get(f) is not None:
            evt.setdefault(f, body[f])
    if body.get("ts") is not None:
        evt["srv_ts"] = body["ts"]
    return evt


async def stream(url: str, tickers: list[str], on_event,
                 should_stop, headers: dict | None = None,
                 heartbeat_timeout: float = 30.0,
                 subscribe_id: int = 1) -> dict:
    """Connect, subscribe, deliver tick events to on_event until stop.

    Returns a segment summary: {"connected_at", "received", "events",
    "close_reason", "error"?}. Never raises for connection-level problems
    (the daemon decides retry policy) — programming errors propagate.
    """
    stats = {"url": url, "connected_at": None, "received": 0, "events": 0,
             "close_reason": None}
    try:
        from websockets.asyncio.client import connect
    except ImportError:
        stats["error"] = "websockets library not installed"
        return stats
    try:
        async with connect(url, additional_headers=headers,
                           ping_interval=20, ping_timeout=20,
                           close_timeout=5) as ws:
            stats["connected_at"] = round(time.time(), 3)
            await ws.send(json.dumps({
                "id": subscribe_id, "cmd": "subscribe",
                "params": {"channels": ["ticker"],
                           "market_tickers": tickers}}))
            while not should_stop():
                try:
                    raw = await asyncio.wait_for(ws.recv(),
                                                 timeout=heartbeat_timeout)
                except asyncio.TimeoutError:
                    stats["close_reason"] = "heartbeat_timeout"
                    break
                stats["received"] += 1
                evt = parse_message(raw if isinstance(raw, str)
                                    else raw.decode("utf-8", "replace"))
                if evt is not None:
                    on_event(evt)
                    stats["events"] += 1
            if stats["close_reason"] is None:
                stats["close_reason"] = "stop_requested"
    except Exception as exc:  # connection-level: recorded, not raised
        stats["error"] = f"{type(exc).__name__}: {exc}"
        if stats["close_reason"] is None:
            stats["close_reason"] = "error"
    return stats

"""Kalshi demo WebSocket helpers: auth headers + message parsing.
The transport needs a websocket library (`websockets`) in CI; parsing/tick
extraction here is transport-agnostic and unit-tested without a live socket.
24/7 note: a single Actions job cannot run forever (6h job cap) — the
workflow runs bounded collection windows frequently; flagged in docs/13.
"""
from __future__ import annotations
from .config import DEMO_WS_URL
from .kalshi_client import sign_request

def ws_auth_headers(key_id, pem):
    return sign_request(key_id, pem, "GET", "/trade-api/ws/v2")

def subscribe_payload(channels: list[str], market_tickers: list[str] | None = None) -> dict:
    p = {"id": 1, "cmd": "subscribe", "params": {"channels": channels}}
    if market_tickers: p["params"]["market_tickers"] = market_tickers
    return p

def parse_ws_message(msg: dict) -> dict | None:
    """Normalize ticker/heartbeat messages into a price tick {ticker, price_usd, ts, seconds_to_close?}."""
    if not isinstance(msg, dict): return None
    mtype = msg.get("type", "")
    if mtype in ("ticker", "trade"):
        d = msg.get("msg", msg)
        price = d.get("yes_price_dollars") or d.get("price_dollars") or d.get("yes_price") or d.get("last_price_dollars")
        return {"kind": mtype, "ticker": d.get("market_ticker") or d.get("ticker"),
                "price_usd": float(price) if price is not None else None,
                "yes_bid_usd": d.get("yes_bid_dollars"), "yes_ask_usd": d.get("yes_ask_dollars"),
                "volume_fp": d.get("volume_fp"), "ts_utc": d.get("ts") or msg.get("ts")}
    if mtype == "heartbeat":
        return {"kind": "heartbeat"}
    return {"kind": mtype or "unknown", "raw_keys": sorted(msg.keys())}

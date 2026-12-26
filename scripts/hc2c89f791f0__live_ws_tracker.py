#!/usr/bin/env python3
"""24/7 live price tracker over the Kalshi demo WebSocket.

Records price-as-a-function-of-time snapshots for every subscribed market,
flags moves >= $0.10 with official news links, and never stops on failure:
if the socket or credentials are unavailable it logs a limitation and exits 0
so the rest of the autonomous cycle continues.

Usage:
    python3 scripts/hc2c89f791f0__live_ws_tracker.py --minutes 55
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from h3ddd1ed648b__config import KALSHI_DEMO_WS, data_path  # noqa: E402
from h265218fff19__kalshi_client import KalshiDemoClient  # noqa: E402
from h7f5d7f159df__live_tracker import detect_jumps  # noqa: E402


STATUS_PATH = ROOT / "data" / "live_tracker_status.json"


def _emit(payload: dict) -> None:
    """Print the run outcome and persist it so it is visible in the repo
    even when Actions run logs are unavailable (logged in reports/LIMITATIONS.md)."""
    payload = {**payload, "ts_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    print(json.dumps(payload, indent=2))
    STATUS_PATH.write_text(json.dumps(payload, indent=2) + "\n")


def _load(key: str, default):
    p = data_path(key)
    try:
        return json.loads(p.read_text()) if p.exists() else default
    except Exception:
        return default


def _save_snapshot(event_id: str, price: float, ts: float | None = None) -> None:
    store = _load("market_snapshots", {"series": {}})
    store.setdefault("series", {}).setdefault(event_id, []).append(
        {"ts": ts or time.time(), "price": price}
    )
    # keep the series bounded so the repo does not grow without limit
    store["series"][event_id] = store["series"][event_id][-5000:]
    store["_provenance"] = {
        "source": "kalshi_demo_ws",
        "note": "Live demo WebSocket ticker snapshots (price vs time, seconds).",
        "retrieved_at": time.time(),
    }
    data_path("market_snapshots").write_text(json.dumps(store, indent=2))


def ws_auth_headers(client) -> dict:
    """WebSocket handshake headers. Kalshi signs the WS path exactly as
    '/trade-api/ws/v2'. Going through client._headers() would prefix the
    REST base path and sign '/trade-api/v2/trade-api/ws/v2' -> HTTP 401
    (the cause of the 2026-12-26 scheduled-run failures)."""
    ts = int(time.time() * 1000)
    return {
        "KALSHI-ACCESS-KEY": client.key_id,
        "KALSHI-ACCESS-TIMESTAMP": str(ts),
        "KALSHI-ACCESS-SIGNATURE": client._sign(ts, "GET", "/trade-api/ws/v2"),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutes", type=float, default=55.0)
    ap.add_argument("--tickers", nargs="*", default=[])
    args = ap.parse_args()

    client = KalshiDemoClient()
    if client.simulated:
        _emit({
            "status": "skipped",
            "reason": "no KALSHI_KEY_ID / KALSHI_PRIVATE_KEY in this runtime",
            "ws_url": KALSHI_DEMO_WS,
            "note": "Scheduled workflow injects secrets; local runs record the limitation only.",
        })
        return 0

    try:
        import asyncio

        import websockets
    except Exception as exc:
        _emit({"status": "skipped", "reason": f"websockets unavailable: {exc}"})
        return 0

    try:
        tickers = args.tickers or [m.get("ticker") for m in client.list_markets(limit=50).get("markets", []) if m.get("ticker")]
    except Exception as exc:  # record the limitation; never fail the cycle
        _emit({"status": "skipped", "reason": f"demo REST market list failed: {type(exc).__name__}: {exc}"[:500]})
        return 0
    if not tickers:
        _emit({"status": "skipped", "reason": "no markets returned by demo API"})
        return 0

    deadline = time.time() + args.minutes * 60

    async def run() -> int:
        count = 0
        async for ws in websockets.connect(KALSHI_DEMO_WS, additional_headers=ws_auth_headers(client)):
            await ws.send(json.dumps({"id": 1, "cmd": "subscribe", "params": {"channels": ["ticker"], "market_tickers": tickers[:50]}}))
            while time.time() < deadline:
                try:
                    raw = await asyncio.wait_for(ws.recv(), timeout=max(5.0, deadline - time.time()))
                except asyncio.TimeoutError:
                    break
                msg = json.loads(raw)
                data = (msg.get("msg") or {})
                if msg.get("type") == "ticker" and data.get("market_ticker") and data.get("price") is not None:
                    _save_snapshot(data["market_ticker"], float(data["price"]) / 100.0)
                    count += 1
            break
        return count

    try:
        count = asyncio.run(run())
    except Exception as exc:  # e.g. HTTP 401 on WebSocket handshake; keep the cycle alive
        _emit({"status": "skipped", "reason": f"demo WebSocket failed: {type(exc).__name__}: {exc}"[:500], "ws_url": KALSHI_DEMO_WS})
        return 0
    series = _load("market_snapshots", {"series": {}}).get("series", {})
    jumps = detect_jumps(series)
    jump_path = data_path("jump_events")
    store = json.loads(jump_path.read_text()) if jump_path.exists() else {"jumps": []}
    store["jumps"] = jumps
    store["updated_at"] = time.time()
    jump_path.write_text(json.dumps(store, indent=2))
    _emit({"status": "ok", "snapshots": count, "markets": len(series), "jumps": len(jumps)})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

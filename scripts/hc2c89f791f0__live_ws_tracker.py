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


def _vol24(m: dict) -> float:
    """Trailing 24h volume (docs.kalshi.com market data: volume_24h). Accepts the
    fixed-point string or numeric form; missing -> 0."""
    for key in ("volume_24h_fp", "volume_24h"):
        try:
            if m.get(key) not in (None, ""):
                return float(m[key])
        except (TypeError, ValueError):
            continue
    return 0.0


def select_tickers(markets: list, limit: int = 50) -> list:
    """Top open, non-combo markets by 24h volume. Quiet markets send no ticker
    frames, so an arbitrary first-50 subscription collected ~1 tick per 12 min."""
    ranked = sorted((m for m in markets if m.get("ticker")), key=_vol24, reverse=True)
    return [m["ticker"] for m in ranked[:limit]]


def ticker_price_dollars(data: dict):
    """Extract a YES-side price in dollars from a ticker frame.

    Current Kalshi schema (docs.kalshi.com/websockets/market-ticker): fixed-point
    dollar strings `price_dollars` (last trade), `yes_bid_dollars`, `yes_ask_dollars`.
    Legacy integer cents `price` is kept only as a last-resort fallback.
    Returns None when no usable price is present.
    """
    from decimal import Decimal, InvalidOperation

    def _d(key):
        try:
            return Decimal(str(data[key])) if data.get(key) not in (None, "") else None
        except (InvalidOperation, ValueError):
            return None

    last = _d("price_dollars")
    if last is not None and last > 0:
        return float(last)
    bid, ask = _d("yes_bid_dollars"), _d("yes_ask_dollars")
    if bid is not None and ask is not None and ask > 0:
        return float((bid + ask) / 2)
    if data.get("price") is not None:
        try:
            return float(data["price"]) / 100.0
        except (TypeError, ValueError):
            return None
    return None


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
        # status=open: unfiltered /markets returns markets of any status (incl. settled),
        # which subscribe silently with no ticker frames. Source: docs.kalshi.com/api-reference/market/get-markets
        tickers = args.tickers or select_tickers(client._request("GET", "/markets?limit=1000&status=open&mve_filter=exclude").get("markets", []))
    except Exception as exc:  # record the limitation; never fail the cycle
        _emit({"status": "skipped", "reason": f"demo REST market list failed: {type(exc).__name__}: {exc}"[:500]})
        return 0
    if not tickers:
        _emit({"status": "skipped", "reason": "no markets returned by demo API"})
        return 0

    deadline = time.time() + args.minutes * 60

    stats = {"snapshots": 0, "connects": 0, "last_error": "", "msg_types": {}, "server_error": "", "tickers_subscribed": len(tickers[:50])}

    async def run() -> int:
        """Stay subscribed until the deadline. The server may close idle or
        long sessions (observed: 1000 OK after ~10 min), so reconnect with a
        short backoff instead of ending the cycle early."""
        while time.time() < deadline:
            try:
                stats["connects"] += 1
                async with websockets.connect(KALSHI_DEMO_WS, additional_headers=ws_auth_headers(client)) as ws:
                    await ws.send(json.dumps({"id": 1, "cmd": "subscribe", "params": {"channels": ["ticker"], "market_tickers": tickers[:50]}}))
                    while time.time() < deadline:
                        try:
                            raw = await asyncio.wait_for(ws.recv(), timeout=min(30.0, max(1.0, deadline - time.time())))
                        except asyncio.TimeoutError:
                            continue
                        msg = json.loads(raw)
                        mtype = str(msg.get("type"))
                        stats["msg_types"][mtype] = stats["msg_types"].get(mtype, 0) + 1
                        if mtype == "ticker" and not stats.get("sample"):
                            stats["sample"] = json.dumps(msg)[:400]
                        if mtype == "error" and not stats["server_error"]:
                            stats["server_error"] = json.dumps(msg)[:300]
                        data = (msg.get("msg") or {})
                        if msg.get("type") == "ticker" and data.get("market_ticker"):
                            px = ticker_price_dollars(data)
                            if px is None:
                                stats["unpriced_frames"] = stats.get("unpriced_frames", 0) + 1
                            else:
                                _save_snapshot(data["market_ticker"], px)
                                stats["snapshots"] += 1
            except websockets.ConnectionClosed as exc:
                stats["last_error"] = f"ConnectionClosed: {exc}"[:300]
                await asyncio.sleep(2.0)
            except Exception as exc:  # handshake 401 etc.: record and stop
                stats["last_error"] = f"{type(exc).__name__}: {exc}"[:300]
                raise
        return stats["snapshots"]

    try:
        count = asyncio.run(run())
    except Exception as exc:  # e.g. HTTP 401 on WebSocket handshake; keep the cycle alive
        _emit({"status": "skipped", "reason": f"demo WebSocket failed: {type(exc).__name__}: {exc}"[:500],
               "ws_url": KALSHI_DEMO_WS, "snapshots_before_failure": stats["snapshots"], "connects": stats["connects"]})
        return 0
    series = _load("market_snapshots", {"series": {}}).get("series", {})
    jumps = detect_jumps(series)
    jump_path = data_path("jump_events")
    store = json.loads(jump_path.read_text()) if jump_path.exists() else {"jumps": []}
    store["jumps"] = jumps
    store["updated_at"] = time.time()
    jump_path.write_text(json.dumps(store, indent=2))
    _emit({"status": "ok", "snapshots": count, "connects": stats["connects"], "last_error": stats["last_error"], "msg_types": stats["msg_types"], "server_error": stats["server_error"], "tickers_subscribed": stats["tickers_subscribed"], "unpriced_frames": stats.get("unpriced_frames", 0), "sample_ticker_frame": stats.get("sample", ""), "markets": len(series), "jumps": len(jumps)})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

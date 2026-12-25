"""mock_ws_server — in-process Kalshi-like WS exchange for testing.

Publishes synthetic ticker frames in the documented envelope
({"msg": {"market_ticker": ..., "price": <cents>, "ts": <epoch_ms>}})
every `interval` seconds. Supports a flaky mode that closes all client
connections after N published frames — used to exercise the daemon's
reconnect path. The sandbox cannot reach Kalshi (LIM-EGRESS-KALSHI), so
every client behavior is verified against this server.
"""
from __future__ import annotations

import asyncio
import json
import random
import time


class MockExchange:
    def __init__(self, tickers: list[str], interval: float = 0.2,
                 seed: int = 7, flaky_after: int | None = None):
        self.tickers = tickers
        self.interval = interval
        self.rng = random.Random(seed)
        self.price = {t: 50 for t in tickers}
        self.flaky_after = flaky_after
        self.published = 0
        self.disconnects = 0
        self.clients: set = set()
        self._stop = asyncio.Event()

    async def handler(self, ws) -> None:
        self.clients.add(ws)
        try:
            async for raw in ws:
                try:
                    frame = json.loads(raw)
                except ValueError:
                    continue
                if frame.get("cmd") == "subscribe":
                    await ws.send(json.dumps({
                        "id": frame.get("id"),
                        "cmd": "subscribe",
                        "status": "ok",
                        "params": frame.get("params", {}),
                    }))
        except Exception:
            # Flaky-mode force-close (and normal client drops) are part of
            # the test design — not errors to log.
            pass
        finally:
            self.clients.discard(ws)

    async def publish_loop(self) -> None:
        while not self._stop.is_set():
            msgs = []
            for t in self.tickers:
                self.price[t] = max(1, min(99,
                                           self.price[t] +
                                           self.rng.choice((-1, 0, 0, 1))))
                msgs.append({"msg": {"market_ticker": t,
                                     "price": self.price[t],
                                     "ts": int(time.time() * 1000)}})
            for ws in list(self.clients):
                try:
                    for m in msgs:
                        await ws.send(json.dumps(m))
                except Exception:
                    self.clients.discard(ws)
            self.published += 1
            if (self.flaky_after is not None
                    and self.published >= self.flaky_after):
                for ws in list(self.clients):
                    try:
                        await ws.close(code=1011, reason="mock flake")
                    except Exception:
                        pass
                self.disconnects += 1
                self.flaky_after = None  # flake once per server lifetime
            try:
                await asyncio.wait_for(self._stop.wait(), self.interval)
            except asyncio.TimeoutError:
                pass

    def stop(self) -> None:
        self._stop.set()


async def serve_mock(tickers: list[str], host: str = "127.0.0.1",
                     port: int = 0, **kwargs) -> tuple[MockExchange, str,
                                                        asyncio.Task, object]:
    """Start a mock exchange; returns (exchange, ws_url, server_task, server).

    Caller must keep the event loop running and eventually stop the
    exchange + server.
    """
    from websockets.asyncio.server import serve
    ex = MockExchange(tickers, **kwargs)
    server = await serve(ex.handler, host, port)
    port = server.sockets[0].getsockname()[1] if server.sockets else port
    task = asyncio.ensure_future(ex.publish_loop())
    return ex, f"ws://{host}:{port}", task, server

import asyncio
import json
import time

from sh_dcdc714b import mock_ws_server, ws_client


def test_parse_message_envelope_and_bare():
    raw_env = json.dumps({"msg": {"market_ticker": "KXDWX-HOU-HIGH",
                                  "price": 63, "ts": 1767000000000}})
    evt = ws_client.parse_message(raw_env)
    assert evt["ticker"] == "KXDWX-HOU-HIGH"
    assert evt["price"] == 63
    assert evt["srv_ts"] == 1767000000000
    assert evt["src"] == "ws"
    assert isinstance(evt["t"], int) and abs(evt["t"] - time.time()) < 5

    bare = json.dumps({"market_ticker": "KXDNBA-X", "yes_price": 41,
                       "yes_bid": 40, "yes_ask": 42})
    evt2 = ws_client.parse_message(bare)
    assert evt2["price"] == 41 and evt2["yes_bid"] == 40 and evt2["yes_ask"] == 42

    assert ws_client.parse_message("not json") is None
    assert ws_client.parse_message(json.dumps({"other": 1})) is None
    assert ws_client.parse_message(json.dumps(
        {"id": 1, "cmd": "subscribe", "status": "ok"})) is None


def test_build_headers_requires_both_inputs():
    assert ws_client.build_headers("", "") is None
    assert ws_client.build_headers("key", "") is None
    assert ws_client.build_headers("", "pem") is None


def test_build_headers_signs_ed25519():
    import base64
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    key = Ed25519PrivateKey.generate()
    pem_str = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption()).decode()
    headers = ws_client.build_headers("KEYID", pem_str)
    assert headers is not None
    assert headers["KALSHI-ACCESS-KEY"] == "KEYID"
    assert headers["KALSHI-ACCESS-TIMESTAMP"].isdigit()
    # Signature verifies against the documented payload:
    # ts + "GET" + "/trade-api/ws/v2"
    payload = (headers["KALSHI-ACCESS-TIMESTAMP"]
               + "GET" + ws_client.WS_SIGN_PATH).encode()
    loaded = serialization.load_pem_private_key(pem_str.encode(),
                                                password=None)
    assert isinstance(loaded, Ed25519PrivateKey)
    loaded.public_key().verify(
        base64.b64decode(headers["KALSHI-ACCESS-SIGNATURE"]), payload)


def _stream_for(url, seconds, tickers=("KXDTEST-A",)):
    events = []

    async def _go():
        def should_stop():
            return time.monotonic() >= _go.deadline
        _go.deadline = time.monotonic() + seconds
        return await ws_client.stream(url, list(tickers), events.append,
                                      should_stop, heartbeat_timeout=2.0)
    return _go(), events


def test_stream_records_events_from_mock():
    async def _scenario():
        ex, url, task, server = await mock_ws_server.serve_mock(
            ["KXDTEST-A", "KXDTEST-B"], interval=0.05)
        try:
            events = []
            deadline = time.monotonic() + 0.8

            async def _go():
                return await ws_client.stream(
                    url, ["KXDTEST-A", "KXDTEST-B"], events.append,
                    lambda: time.monotonic() >= deadline,
                    heartbeat_timeout=2.0)
            stats = await _go()
            return stats, events
        finally:
            ex.stop()
            task.cancel()
            server.close()

    stats, events = asyncio.run(_scenario())
    assert stats["connected_at"] is not None
    assert stats["close_reason"] == "stop_requested"
    assert stats["received"] >= 5
    assert len(events) >= 5
    assert all(e["ticker"] in ("KXDTEST-A", "KXDTEST-B") for e in events)
    assert all(isinstance(e["price"], int) for e in events)


def test_stream_unreachable_endpoint_is_recorded_not_raised():
    async def _go():
        events = []
        return await ws_client.stream(
            "ws://127.0.0.1:1/nothing", ["X"], events.append,
            lambda: False, heartbeat_timeout=1.0)
    stats = asyncio.run(_go())
    assert stats["connected_at"] is None
    assert stats["error"]
    assert stats["events"] == 0


def test_stream_heartbeat_timeout_on_silent_server():
    from websockets.asyncio.server import serve

    async def _scenario():
        async def silent(ws):
            await ws.send(json.dumps({"id": 1, "cmd": "subscribe",
                                      "status": "ok"}))
            async for _ in ws:
                pass
        server = await serve(silent, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        try:
            events = []
            stats = await ws_client.stream(
                f"ws://127.0.0.1:{port}", ["X"], events.append,
                lambda: False, heartbeat_timeout=0.3)
            return stats
        finally:
            server.close()

    stats = asyncio.run(_scenario())
    assert stats["close_reason"] == "heartbeat_timeout"
    assert stats["events"] == 0

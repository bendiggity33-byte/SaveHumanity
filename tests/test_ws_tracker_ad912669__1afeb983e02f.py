"""Offline regressions for the ad912669 demo-WebSocket integrity repair.

All network activity in these tests is loopback-only and uses the repository's
in-process mock server.  No credentials are read and no order method exists in
this scope.
"""
from __future__ import annotations

import asyncio
import json
import os

import pytest

from sh_dcdc714b import cli, mock_ws_server, state_store, ws_client


def test_dollar_ticker_fields_are_normalized_without_losing_legacy_fields():
    raw = json.dumps({
        "type": "ticker", "seq": 41, "sid": "demo",
        "msg": {
            "market_ticker": "KXTEST-DOLLAR",
            "yes_bid_dollars": "0.40", "yes_ask_dollars": "0.42",
            "last_price_dollars": "0.41", "volume_fp": "12",
        },
    })
    event = ws_client.parse_message(raw, received_at=1000.25)
    assert event["price"] == 0.41
    assert event["price_usd"] == 0.41
    assert event["price_unit"] == "usd"
    assert event["yes_bid_usd"] == 0.40
    assert event["yes_ask_usd"] == 0.42
    assert event["seq"] == 41 and event["sid"] == "demo"
    assert event["received_at"] == 1000.25


def test_legacy_cent_price_is_preserved_and_explicitly_normalized():
    event = ws_client.parse_message(json.dumps({
        "msg": {"market_ticker": "KXTEST-CENT", "price": 63, "ts": 123},
    }), received_at=1000.0)
    assert event["price"] == 63
    assert event["price_usd"] == 0.63
    assert event["price_unit"] == "cents"
    assert event["srv_ts"] == 123


def test_trade_and_lifecycle_metadata_are_retained():
    trade = ws_client.parse_message(json.dumps({
        "type": "trade",
        "msg": {"market_ticker": "KXTEST-TRADE", "price_dollars": "0.55",
                "trade_id": "trade-1", "count_fp": "2"},
    }))
    assert trade["kind"] == "trade"
    assert trade["trade_id"] == "trade-1"
    assert trade["price_usd"] == 0.55
    lifecycle = ws_client.parse_message(json.dumps({
        "type": "market_lifecycle_v2",
        "msg": {"market_ticker": "KXTEST-TRADE", "status": "settled",
                "result": "yes"},
    }))
    assert lifecycle["kind"] == "lifecycle"
    assert lifecycle["result"] == "yes"


def test_same_second_and_price_are_not_collapsed_without_identity(tmp_path):
    store = state_store.TickStore(str(tmp_path), today="20261228")
    first = {"t": 1000, "ticker": "KXTEST", "price": 50,
             "seq": 1, "raw_sha256": "a"}
    second = {"t": 1000, "ticker": "KXTEST", "price": 50,
              "seq": 2, "raw_sha256": "b"}
    assert store.append(first)
    assert store.append(second)
    assert not store.append(first)  # exact duplicate is still idempotent
    store.flush()
    assert store.day_summary()["rows"] == 2
    assert store.stats["deduped"] == 1

    resumed = state_store.TickStore(str(tmp_path), today="20261228")
    assert not resumed.append(first)
    assert resumed.append({"t": 1001, "ticker": "KXTEST", "price": 50,
                           "seq": 3, "raw_sha256": "c"})
    assert resumed.stats["new_kept"] == 1
    resumed.flush()
    assert resumed.day_summary()["rows"] == 3


def test_private_raw_field_is_captured_with_normalized_event(tmp_path):
    store = state_store.TickStore(str(tmp_path), today="20261228", raw_sample_cap=2)
    event = {"t": 1, "ticker": "KXTEST", "price": 50,
             "_raw": '{"msg":{"market_ticker":"KXTEST","price":50}}'}
    assert store.append(event)
    store.flush()
    with open(store.raw_path(), encoding="utf-8") as fh:
        raw_lines = fh.read().splitlines()
    assert len(raw_lines) == 1
    assert "KXTEST" in raw_lines[0]
    with open(store.ticks_path(), encoding="utf-8") as fh:
        saved = json.loads(fh.readline())
    assert "_raw" not in saved


def test_stream_captures_raw_frames_and_persists_them(tmp_path):
    async def scenario():
        exchange, url, task, server = await mock_ws_server.serve_mock(
            ["KXTEST-RAW"], interval=0.03)
        try:
            store = state_store.TickStore(str(tmp_path), today="20261228")
            deadline = asyncio.get_running_loop().time() + 0.45
            stats = await ws_client.stream(
                url, ["KXTEST-RAW"], store.append,
                lambda: asyncio.get_running_loop().time() >= deadline,
                heartbeat_timeout=1.0, on_raw=store.append_raw)
            store.flush()
            return stats, store
        finally:
            exchange.stop()
            task.cancel()
            server.close()

    stats, store = asyncio.run(scenario())
    assert stats["connected_at"] is not None
    assert stats["raw_frames"] == stats["received"]
    assert stats["raw_frames"] > 0
    assert store.day_summary()["raw_rows"] > 0
    assert store.day_summary()["rows"] == stats["events"]


def test_sequence_gap_is_flagged_without_dropping_the_frame():
    async def scenario():
        from websockets.asyncio.server import serve

        async def handler(ws):
            async for raw in ws:
                try:
                    command = json.loads(raw)
                except ValueError:
                    continue
                if command.get("cmd") != "subscribe":
                    continue
                for sequence in (10, 12):
                    await ws.send(json.dumps({
                        "type": "ticker", "seq": sequence,
                        "msg": {"market_ticker": "KXTEST-GAP", "price": 50},
                    }))
                # Let the client consume both frames before closing.
                await asyncio.sleep(0.1)

        server = await serve(handler, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        events = []
        try:
            stats = await ws_client.stream(
                f"ws://127.0.0.1:{port}/mock", ["KXTEST-GAP"], events.append,
                lambda: False, heartbeat_timeout=0.5)
            return stats, events
        finally:
            server.close()
            await server.wait_closed()

    stats, events = asyncio.run(scenario())
    assert len(events) == 2
    assert stats["sequence_gaps"] == 1
    assert events[1]["sequence_gap"] == {"previous": 10, "current": 12}


def test_url_allowlist_rejects_lookalike_and_production_hosts():
    assert ws_client.validate_ws_url(ws_client.WS_URLS[0]) == ws_client.WS_URLS[0]
    assert ws_client.validate_ws_url("ws://127.0.0.1:8765/mock") == "ws://127.0.0.1:8765/mock"
    for bad in (
        "wss://demo-api.kalshi.co.evil.invalid/trade-api/ws/v2",
        "wss://api.elections.kalshi.com/trade-api/ws/v2",
        "wss://demo-api.kalshi.co/trade-api/ws/v2?next=evil",
    ):
        with pytest.raises(ValueError):
            ws_client.validate_ws_url(bad)


def test_injected_signer_uses_exact_ws_path_and_strict_mode_fails_closed():
    seen = []

    def signer(payload):
        seen.append(payload)
        return "signature"

    headers = ws_client.build_headers(
        "key-id", "not-a-real-key", signer=signer, timestamp_ms=123456)
    assert headers["KALSHI-ACCESS-TIMESTAMP"] == "123456"
    assert headers["KALSHI-ACCESS-SIGNATURE"] == "signature"
    assert seen == [b"123456GET/trade-api/ws/v2"]
    with pytest.raises(Exception):
        ws_client.build_headers("key-id", "not-a-real-key", strict=True)


def test_cli_does_not_fallback_to_unauthenticated_on_bad_supplied_key(monkeypatch):
    monkeypatch.setenv("KALSHI_KEY_ID", "key-id")
    monkeypatch.setenv("KALSHI_PRIVATE_KEY", "not-a-real-key")
    with pytest.raises(RuntimeError, match="unauthenticated fallback disabled"):
        cli._demo_headers()


def test_invalid_remote_url_returns_before_any_socket(tmp_path):
    async def scenario():
        events = []
        return await ws_client.stream(
            "wss://demo-api.kalshi.co.evil.invalid/trade-api/ws/v2",
            ["KXTEST"], events.append, lambda: False)
    stats = asyncio.run(scenario())
    assert stats["connected_at"] is None
    assert stats["close_reason"] == "invalid_url"
    assert stats["events"] == 0

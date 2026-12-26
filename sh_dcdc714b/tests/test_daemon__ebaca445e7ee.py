import asyncio
import json
import os
import time

from sh_dcdc714b import daemon, mock_ws_server, state_store


def test_run_tracker_records_ticks_and_hits_budget(tmp_path):
    async def _go():
        ex, url, task, server = await mock_ws_server.serve_mock(
            ["KXDT-1", "KXDT-2"], interval=0.05)
        try:
            store = state_store.TickStore(str(tmp_path), today="20261225")
            totals = await daemon.run_tracker(
                url, ["KXDT-1", "KXDT-2"], 1.5, store,
                max_failures=6, min_backoff=0.05, max_backoff=0.2,
                heartbeat_timeout=1.0, log=lambda m: None)
            return totals, store
        finally:
            ex.stop()
            task.cancel()
            server.close()

    totals, store = asyncio.run(_go())
    assert totals["attempts"] >= 1
    assert totals["connects"] >= 1
    assert totals["new_rows"] >= 5
    assert totals["elapsed_s"] >= 1.0
    assert totals["stopped_early"] is None
    assert len(store.day_summary()["tickers"]) == 2


def test_run_tracker_reconnects_after_flake(tmp_path):
    async def _go():
        # Server closes every client after 10 published frames once.
        ex, url, task, server = await mock_ws_server.serve_mock(
            ["KXDT-1"], interval=0.05, flaky_after=10)
        try:
            store = state_store.TickStore(str(tmp_path), today="20261225")
            totals = await daemon.run_tracker(
                url, ["KXDT-1"], 2.0, store,
                max_failures=6, min_backoff=0.05, max_backoff=0.2,
                heartbeat_timeout=1.0, log=lambda m: None)
            return totals, store, ex
        finally:
            ex.stop()
            task.cancel()
            server.close()

    totals, store, ex = asyncio.run(_go())
    assert ex.disconnects >= 1
    assert totals["attempts"] >= 2
    assert totals["connects"] >= 2
    assert totals["new_rows"] >= 5
    # Dedup kept the day file consistent across the reconnect.
    assert store.day_summary()["rows"] == totals["new_rows"]


def test_run_tracker_stops_early_on_unreachable_endpoint(tmp_path):
    async def _go():
        store = state_store.TickStore(str(tmp_path), today="20261225")
        return await daemon.run_tracker(
            "ws://127.0.0.1:1/void", ["KXDT-1"], 5.0, store,
            max_failures=3, min_backoff=0.05, max_backoff=0.1,
            log=lambda m: None)
    totals = asyncio.run(_go())
    assert totals["attempts"] == 3
    assert totals["connects"] == 0
    assert "max consecutive connect failures" in totals["stopped_early"]
    assert totals["elapsed_s"] < 4.0  # did NOT burn the full budget


def test_run_tracker_no_tickers_refuses_to_fabricate(tmp_path):
    async def _go():
        store = state_store.TickStore(str(tmp_path), today="20261225")
        return await daemon.run_tracker(None, [], 1.0, store,
                                        log=lambda m: None)
    totals = asyncio.run(_go())
    assert "no tickers" in totals["stopped_early"]
    assert totals["new_rows"] == 0
    assert totals["attempts"] == 0


def test_write_run_record(tmp_path):
    async def _go():
        store = state_store.TickStore(str(tmp_path), today="20261225")
        return await daemon.run_tracker(
            "ws://127.0.0.1:1/void", ["X"], 0.2, store,
            max_failures=1, min_backoff=0.01, max_backoff=0.02,
            log=lambda m: None)
    totals = asyncio.run(_go())
    path = daemon.write_limitation_record(str(tmp_path), totals)
    assert os.path.exists(path)
    from sh_dcdc714b import uids
    assert uids.is_hashed_name(os.path.basename(path))
    with open(path, encoding="utf-8") as fh:
        assert json.load(fh)["session"] == "arena-dcdc714b-savehumanity"

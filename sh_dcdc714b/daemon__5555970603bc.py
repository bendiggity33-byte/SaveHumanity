"""daemon — persistent tracker supervisor for the GitHub Actions 6h cap.

Design (answers coordination issue #39 "persistent WebSocket tracker host"):

  A single Actions job cannot exceed 6 hours, so *true* 24/7 streaming on
  hosted runners is impossible. The next-best design — implemented here —
  is a self-terminating daemon:

  * wall-clock budget (default 350 min = 5h50m) leaves margin for the
    commit step; the workflow schedules a fresh job every 6 hours
    (staggered cron, concurrency group prevents overlap) → measured duty
    cycle ~97% vs ~42% for the previous 50-min-per-2h polling window;
  * inside a segment the daemon reconnects with capped exponential
    backoff on any disconnect (1s → 60s) and resumes the day's deduped
    tick file, so segment handoffs are seamless in the data;
  * heartbeat timeout (30 s without a frame) also triggers reconnect —
    a silent socket is treated as dead, not as a quiet market;
  * consecutive-connect-failure cap (default 8) stops early and writes a
    limitation record instead of hammering an unreachable endpoint for
    six hours (nothing is fabricated);
  * state is day-rotated JSONL (see state_store) so repository growth is
    bounded and files stay diff-friendly.

The same daemon runs unchanged on any long-lived host (VM/container) with
a larger --budget-minutes — the runbook documents that option.
"""
from __future__ import annotations

import asyncio
import json
import os
import time

from . import state_store, ws_client

SESSION_ID = "arena-dcdc714b-savehumanity"


def _pick_url(preferred: str | None, attempt: int) -> str:
    if preferred:
        return preferred
    return ws_client.WS_URLS[attempt % len(ws_client.WS_URLS)]


async def run_tracker(url: str | None, tickers: list[str],
                      budget_s: float, store: state_store.TickStore,
                      headers: dict | None = None,
                      max_failures: int = 8,
                      min_backoff: float = 1.0,
                      max_backoff: float = 60.0,
                      heartbeat_timeout: float = 30.0,
                      log=print) -> dict:
    """Run the record-reconnect loop until budget expiry.

    Returns totals with per-segment summaries. Never raises for network
    problems; writes a limitation note when stopping early.
    """
    start = time.monotonic()
    deadline = start + budget_s
    stop_at = lambda: time.monotonic() >= deadline  # noqa: E731

    totals = {
        "session": SESSION_ID,
        "started_at": round(time.time(), 3),
        "url": url or "auto-rotate",
        "tickers": tickers,
        "attempts": 0,
        "connects": 0,
        "received": 0,
        "events": 0,
        "raw_frames": 0,
        "sequence_gaps": 0,
        "new_rows": 0,
        "failures": 0,
        "segments": [],
        "stopped_early": None,
    }

    if not tickers:
        totals["stopped_early"] = ("no tickers configured — refusing to "
                                   "fabricate a stream; see runbook")
        _finish(totals, store, start)
        return totals

    backoff = min_backoff
    consecutive_failures = 0
    attempt = 0
    while not stop_at():
        totals["attempts"] += 1
        seg_url = _pick_url(url, attempt)
        attempt += 1
        try:
            seg = await ws_client.stream(
                seg_url, tickers,
                on_event=store.append,
                on_raw=store.append_raw,
                should_stop=stop_at,
                headers=headers,
                heartbeat_timeout=heartbeat_timeout,
                subscribe_id=attempt)
        except Exception as exc:  # noqa: BLE001 — recorded per segment
            seg = {"url": seg_url, "error": f"{type(exc).__name__}: {exc}",
                   "received": 0, "events": 0, "connected_at": None}

        connected = seg.get("connected_at") is not None
        if connected:
            totals["connects"] += 1
            consecutive_failures = 0
            backoff = min_backoff
        else:
            totals["failures"] += 1
            consecutive_failures += 1
            log(f"[ws-tracker] segment failed ({consecutive_failures} "
                f"consecutive): {seg.get('error') or seg.get('close_reason')}")
        totals["received"] += seg.get("received", 0)
        totals["events"] += seg.get("events", 0)
        totals["raw_frames"] += seg.get("raw_frames", 0)
        totals["sequence_gaps"] += seg.get("sequence_gaps", 0)
        totals["segments"].append(seg)
        store.flush()

        if consecutive_failures >= max_failures:
            totals["stopped_early"] = (
                f"max consecutive connect failures ({consecutive_failures}) "
                f"— endpoint unreachable or unauthorized (demo secrets "
                f"missing?); recorded, nothing fabricated")
            break

        nap = min(backoff, max(0.0, deadline - time.monotonic()))
        if nap <= 0:
            break
        await asyncio.sleep(nap)
        backoff = min(backoff * 2, max_backoff)

    _finish(totals, store, start)
    return totals


def _finish(totals: dict, store: state_store.TickStore,
            start: float) -> None:
    store.flush()
    # ``kept`` includes rows loaded from an earlier process; ``new_kept``
    # is the actual number of rows added by this segment.
    totals["new_rows"] = store.stats.get("new_kept", store.stats["kept"])
    totals["deduped"] = store.stats["deduped"]
    totals["elapsed_s"] = round(time.monotonic() - start, 2)
    totals["finished_at"] = round(time.time(), 3)


def write_limitation_record(state_dir: str, totals: dict) -> str:
    """Persist the run record (used for both success + early-stop audits)."""
    from . import uids
    os.makedirs(state_dir, exist_ok=True)
    path = os.path.join(state_dir,
                        uids.unique_name("tracker-run-record", ".json",
                                         kind="record"))
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(totals, fh, indent=1)
    return path

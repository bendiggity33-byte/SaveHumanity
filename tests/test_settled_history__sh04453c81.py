"""Offline tests for the settled-market collector (issue #280, session arena/04453c81).

No network: every test uses an in-memory fake transport.
"""
from __future__ import annotations

import gzip
import json

import pytest

from savehumanity import settled_history__sh04453c81 as sh
from savehumanity.kalshi_client import KalshiError


class FakeTransport:
    """Routes GET paths to canned (status, payload) responses and records calls."""

    def __init__(self, routes, base_url="https://demo-api.kalshi.co/trade-api/v2"):
        self.routes = routes  # list of (predicate, status, payload)
        self.calls = []
        self.requests_made = 0
        self.base_url = base_url

    def get(self, path):
        sh._guard_path(path)
        self.calls.append(path)
        self.requests_made += 1
        for pred, status, payload in self.routes:
            if pred(path):
                raw = json.dumps(payload).encode() if payload is not None else b""
                return status, payload, raw
        return 404, {"message": "not found"}, b'{"message":"not found"}'


# ---------- guard -------------------------------------------------------------

@pytest.mark.parametrize("path", [
    "/portfolio/balance",
    "/portfolio/positions?limit=1",
    "/portfolio/orders",
    "/orders?limit=1",
    "/markets/orders",
    "/order_groups",
    "/api_keys",
    "/account/limits",
    "/exchange/status/../orders",
])
def test_guard_refuses_signed_or_order_paths(path):
    with pytest.raises(PermissionError):
        sh._guard_path(path)


def test_guard_refuses_unlisted_public_path():
    with pytest.raises(PermissionError):
        sh._guard_path("/communications/id")


def test_guard_allows_only_public_reads():
    for path in ["/markets?status=settled&limit=1000", "/events?status=settled",
                 "/exchange/status", "/series/KXA/markets/KXA-1/candlesticks?period_interval=60",
                 "/historical/markets/KXA-1/candlesticks?period_interval=60"]:
        assert sh._guard_path(path) == path


def test_transport_refuses_production_and_lookalike_hosts():
    from savehumanity.settled_history__sh04453c81 import PublicTransport
    for bad in ["https://api.elections.kalshi.com/trade-api/v2",
                "https://api.kalshi.com/trade-api/v2",
                "https://demo-api.kalshi.co.evil.invalid/trade-api/v2",
                "http://demo-api.kalshi.co/trade-api/v2"]:
        with pytest.raises(KalshiError):
            PublicTransport(base_url=bad)


def test_default_base_is_demo_host():
    assert sh._demo_base().startswith("https://") and "demo" in sh._demo_base()


# ---------- pagination ----------------------------------------------------------

def test_paginate_follows_cursor_and_records_hashes():
    pages = {
        None: {"markets": [{"ticker": "A"}], "cursor": "c1"},
        "c1": {"markets": [{"ticker": "B"}], "cursor": ""},
    }

    class T(FakeTransport):
        def get(self, path):
            sh._guard_path(path)
            self.requests_made += 1
            cursor = None
            if "cursor=" in path:
                cursor = path.split("cursor=")[1].split("&")[0]
            payload = pages[cursor]
            return 200, payload, json.dumps(payload).encode()

    items, meta, truncated = sh.paginate(T([]), "/markets", "markets", 1000, 10,
                                         {"status": "settled"})
    assert [i["ticker"] for i in items] == ["A", "B"]
    assert truncated is False
    assert len(meta) == 2 and all(len(m["sha256"]) == 64 for m in meta)


def test_paginate_flags_truncation_at_page_cap():
    t = FakeTransport([(lambda p: p.startswith("/markets"), 200,
                        {"markets": [{"ticker": "A"}], "cursor": "more"})])
    items, meta, truncated = sh.paginate(t, "/markets", "markets", 1000, 3, {"status": "settled"})
    assert truncated is True and len(items) == 3


def test_paginate_stops_on_error_and_records_status():
    t = FakeTransport([(lambda p: True, 503, None)])
    items, meta, truncated = sh.paginate(t, "/markets", "markets", 1000, 3, {})
    assert items == [] and meta[0]["status"] == 503 and truncated is False


# ---------- normalisation ---------------------------------------------------------

MARKET_YES = {
    "ticker": "KXA-26DEC28-1", "event_ticker": "KXA-26DEC28", "market_type": "binary",
    "status": "finalized", "result": "yes", "settlement_value_dollars": "1.0000",
    "last_price_dollars": "0.6200", "open_time": "2026-12-28T10:00:00Z",
    "close_time": "2026-12-28T12:00:00Z", "volume_fp": "15.00", "open_interest_fp": "2.00",
    "title": "Will A happen?", "strike_type": "greater_or_equal",
}
MARKET_NO = {**MARKET_YES, "ticker": "KXB-26DEC28-2", "event_ticker": "KXB-26DEC28", "result": "no",
             "settlement_value_dollars": "0.0000", "volume_fp": "0.00"}
EVENTS = [{"event_ticker": "KXA-26DEC28", "series_ticker": "KXA", "category": "Crypto"}]


def test_build_rows_joins_category_and_series_from_event():
    rows = {r["ticker"]: r for r in sh.build_market_rows([MARKET_YES, MARKET_NO], EVENTS)}
    a = rows["KXA-26DEC28-1"]
    assert a["category"] == "Crypto" and a["series_ticker"] == "KXA" and a["series_source"] == "events"
    assert a["result"] == "yes" and a["settlement_value"] == 1.0 and a["volume"] == 15.0
    assert a["close_epoch"] == 1798459200  # 2026-12-28T12:00:00Z
    b = rows["KXB-26DEC28-2"]
    assert b["category"] == "unknown" and b["series_source"] == "ticker_prefix" and b["series_ticker"] == "KXB"


def test_build_rows_skips_non_dict_and_missing_ticker():
    rows = sh.build_market_rows([None, {"title": "x"}, MARKET_YES], [None])
    assert [r["ticker"] for r in rows] == ["KXA-26DEC28-1"]


# ---------- entry candle rule ------------------------------------------------------

CLOSE = 1798459200  # 2026-12-28T12:00:00Z (UTC)


def _candle(end_ts, bid, ask):
    return {"end_ts": end_ts, "yes_bid_close": bid, "yes_ask_close": ask,
            "price_close": None, "volume": 1.0, "open_interest": 1.0}


def test_pick_entry_candle_is_last_at_or_before_horizon():
    candles = [_candle(CLOSE - 7200, 0.40, 0.42), _candle(CLOSE - 3600, 0.50, 0.52),
               _candle(CLOSE - 1800, 0.60, 0.62)]
    # 60-minute horizon: cutoff = CLOSE-3600 -> the candle ending exactly at cutoff qualifies
    assert sh.pick_entry_candle(candles, CLOSE, 60)["end_ts"] == CLOSE - 3600
    # 15-minute horizon: cutoff = CLOSE-900 -> the -1800 candle is the last one before it
    assert sh.pick_entry_candle(candles, CLOSE, 15)["end_ts"] == CLOSE - 1800
    assert sh.pick_entry_candle(candles, CLOSE, 24 * 60) is None


def test_entry_row_ok_when_two_sided_and_records_executable_quotes():
    row = sh.build_market_rows([MARKET_YES], EVENTS)[0]
    rec = sh.entry_row(row, 60, 1, [_candle(CLOSE - 3600, 0.50, 0.52)], "live", {"sha256": "x"})
    assert rec["status"] == "ok" and rec["entry"]["yes_ask"] == 0.52 and rec["entry"]["yes_bid"] == 0.50
    assert rec["entry"]["age_s"] == 0 and rec["candle_period_min"] == 1


def test_entry_row_excludes_dead_book():
    row = sh.build_market_rows([MARKET_YES], EVENTS)[0]
    rec = sh.entry_row(row, 60, 60, [_candle(CLOSE - 3600, 0.0, 1.0)], "live", {})
    assert rec["status"] == "excluded" and rec["reason"] == "not_two_sided_at_entry"


def test_entry_row_no_candles_is_recorded_not_dropped():
    row = sh.build_market_rows([MARKET_YES], EVENTS)[0]
    rec = sh.entry_row(row, 60, 60, [], None, {"status": 404})
    assert rec["status"] == "no_candles" and rec["entry"] is None


def test_entry_row_excludes_when_no_candle_before_horizon():
    row = sh.build_market_rows([MARKET_YES], EVENTS)[0]
    rec = sh.entry_row(row, 1440, 60, [_candle(CLOSE - 60, 0.5, 0.52)], "live", {})
    assert rec["status"] == "excluded" and rec["reason"] == "no_candle_before_horizon"


def test_candle_period_switches_at_3_4_days():
    assert sh.candle_period_for(CLOSE - 3600, CLOSE) == 1
    assert sh.candle_period_for(CLOSE - 10 * 86400, CLOSE) == 60


def test_parse_candles_handles_missing_fields_and_sorts():
    payload = {"ticker": "x", "candlesticks": [
        {"end_period_ts": 200, "yes_bid": {"close_dollars": "0.3000"},
         "yes_ask": {"close_dollars": "0.3200"}, "price": {}, "volume_fp": "2.00"},
        {"end_period_ts": 100, "yes_bid": {}, "yes_ask": {}, "price": {}},
        {"no_end": True},
    ]}
    out = sh.parse_candles(payload)
    assert [c["end_ts"] for c in out] == [100, 200]
    assert out[1]["yes_bid_close"] == 0.3 and out[0]["yes_bid_close"] is None


# ---------- candle route fallback --------------------------------------------------

def test_fetch_candles_falls_back_to_historical_route():
    row = sh.build_market_rows([MARKET_YES], EVENTS)[0]
    candles_payload = {"ticker": row["ticker"], "candlesticks": [
        {"end_period_ts": CLOSE - 3600, "yes_bid": {"close_dollars": "0.5"},
         "yes_ask": {"close_dollars": "0.52"}, "price": {}, "volume_fp": "1"}]}
    t = FakeTransport([
        (lambda p: p.startswith("/series/"), 404, {"message": "cutoff"}),
        (lambda p: p.startswith("/historical/markets/"), 200, candles_payload),
    ])
    endpoint, candles, meta = sh.fetch_candles(t, row, 60)
    assert endpoint == "historical" and len(candles) == 1
    assert meta["route"] == "historical" and t.calls[0].startswith("/series/KXA/markets/")


def test_fetch_candles_uses_exact_seconds_and_period_params():
    row = sh.build_market_rows([MARKET_YES], EVENTS)[0]
    t = FakeTransport([(lambda p: True, 200, {"ticker": "x", "candlesticks": []})])
    sh.fetch_candles(t, row, 1)
    q = t.calls[0].split("?")[1]
    assert "period_interval=1" in q and f"end_ts={CLOSE}" in q
    assert "start_ts=" in q and "start_ts=0" not in q


# ---------- candle target selection -------------------------------------------------

def _three_rows():
    rows = sh.build_market_rows([MARKET_YES, MARKET_NO], EVENTS)
    extra = {**MARKET_YES, "ticker": "KXC-26DEC27-1", "event_ticker": "KXC-26DEC27",
             "close_time": "2026-12-27T12:00:00Z", "result": "yes", "volume_fp": "40.00"}
    rows += sh.build_market_rows([extra], EVENTS)
    rows.append({**rows[0], "ticker": "KXU-undecided", "result": ""})
    return rows


def test_select_targets_recent_order_replays_v1():
    rows = _three_rows()
    picked = sh.select_candle_targets(rows, attempted=set(), limit=10, order="recent")
    assert [r["ticker"] for r in picked] == ["KXA-26DEC28-1", "KXC-26DEC27-1"]  # recent first, zero-volume excluded
    assert sh.select_candle_targets(rows, attempted={"KXA-26DEC28-1"}, limit=10, order="recent")[0]["ticker"] == "KXC-26DEC27-1"


def test_select_targets_v2_is_volume_first_and_deterministic():
    rows = _three_rows()
    picked = sh.select_candle_targets(rows, attempted=set(), limit=10)  # default = v2 volume order
    assert [r["ticker"] for r in picked] == ["KXC-26DEC27-1", "KXA-26DEC28-1"]  # 40 > 15 volume
    assert sh.select_candle_targets(rows, attempted=set(), limit=10) == picked
    with pytest.raises(ValueError):
        sh.select_candle_targets(rows, attempted=set(), limit=1, order="random")


def test_aggregates_count_untraded_markets_that_are_not_persisted():
    rows = sh.build_market_rows([MARKET_YES, MARKET_NO], EVENTS)
    agg = sh._aggregates(rows)
    assert agg["listed_total"] == 2 and agg["listed_with_volume"] == 1
    assert agg["listed_result_counts"] == {"no": 1, "yes": 1}


# ---------- end-to-end run with checkpoint/resume ----------------------------------

def _e2e_transport():
    candles_for = {
        "KXA-26DEC28-1": [{"end_period_ts": CLOSE - 3600, "yes_bid": {"close_dollars": "0.5"},
                           "yes_ask": {"close_dollars": "0.52"}, "price": {"close_dollars": "0.51"},
                           "volume_fp": "3"}],
    }

    def market_page(path):
        return path.startswith("/markets?")

    def events_page(path):
        return path.startswith("/events?")

    def candle(path):
        return path.startswith("/series/") or path.startswith("/historical/")

    class E2E(FakeTransport):
        def get(self, path):
            sh._guard_path(path)
            self.calls.append(path)
            self.requests_made += 1
            if events_page(path):
                return 200, {"events": EVENTS, "cursor": ""}, b"{}"
            if market_page(path):
                return 200, {"markets": [MARKET_YES, MARKET_NO], "cursor": ""}, b"{}"
            if candle(path):
                ticker = path.split("/markets/")[1].split("/")[0] if "/markets/" in path else path.split("/markets/")[1].split("/")[0]
                ticker = ticker.split("/")[0].split("?")[0]
                payload = {"ticker": ticker, "candlesticks": candles_for.get(ticker, [])}
                return 200, payload, json.dumps(payload).encode()
            return 404, {}, b"{}"

    return E2E([])


def test_run_end_to_end_writes_snapshot_entries_and_log(tmp_path):
    t = _e2e_transport()
    s1 = sh.run(5, 5, 50, 600, transport=t, data_root=str(tmp_path))
    assert s1["markets_seen"] == 2 and s1["events_seen"] == 1
    assert s1["candle_markets_attempted_this_run"] == 1  # only the traded market (volume>0)
    assert s1["entry_rows_written"] == 3  # one per horizon
    assert s1["sampler_version"] == "v2_volume_desc" and s1["run_listed_total"] == 2
    snap = sh._read_gz_jsonl(str(tmp_path / sh.MARKETS_PATH))
    assert {r["ticker"] for r in snap} == {"KXA-26DEC28-1"}  # addendum C3: traded rows only
    entries = sh._read_gz_jsonl(str(tmp_path / sh.ENTRIES_PATH))
    assert len(entries) == 3 and {e["horizon_min"] for e in entries} == {15, 60, 1440}
    assert {e["sampler_version"] for e in entries} == {"v2_volume_desc"}
    log_lines = (tmp_path / sh.RUN_LOG_PATH).read_text().strip().splitlines()
    assert len(log_lines) == 1 and json.loads(log_lines[0])["stopped_reason"] == "completed_targets"

    # Second run resumes: the attempted market is not refetched, rows are not duplicated.
    t2 = _e2e_transport()
    s2 = sh.run(5, 5, 50, 600, transport=t2, data_root=str(tmp_path))
    assert s2["candle_markets_attempted_this_run"] == 0
    assert not any(c.startswith("/series/") or c.startswith("/historical/") for c in t2.calls)
    assert len(sh._read_gz_jsonl(str(tmp_path / sh.ENTRIES_PATH))) == 3


def test_snapshot_gzip_is_byte_stable_for_identical_content(tmp_path):
    rows = [{"ticker": "A", "x": 1}, {"ticker": "B", "x": 2}]
    p1, p2 = tmp_path / "a.gz", tmp_path / "b.gz"
    sh._write_gz_jsonl(str(p1), rows)
    sh._write_gz_jsonl(str(p2), rows)
    assert p1.read_bytes() == p2.read_bytes()
    with gzip.open(p1, "rt") as fh:
        assert [json.loads(line)["ticker"] for line in fh] == ["A", "B"]


def test_run_honours_time_budget_and_records_reason(tmp_path):
    t = _e2e_transport()
    s = sh.run(5, 5, 50, -1.0, transport=t, data_root=str(tmp_path))  # budget already exhausted
    assert s["stopped_reason"] == "time_budget" and s["candle_markets_attempted_this_run"] == 0


def test_compaction_drops_untraded_rows_already_in_snapshot(tmp_path):
    """Regression: v1 wrote every listed market. The first v2 run must compact those away too."""
    legacy_untraded = {"ticker": "OLD-UNTRADED", "volume": 0.0, "result": "no", "category": "Sports",
                       "series_ticker": "KXOLD", "open_epoch": 1, "close_epoch": 2}
    sh._write_gz_jsonl(str(tmp_path / sh.MARKETS_PATH), [legacy_untraded])
    t = _e2e_transport()
    sh.run(5, 5, 50, 600, transport=t, data_root=str(tmp_path))
    snap = sh._read_gz_jsonl(str(tmp_path / sh.MARKETS_PATH))
    assert {r["ticker"] for r in snap} == {"KXA-26DEC28-1"}

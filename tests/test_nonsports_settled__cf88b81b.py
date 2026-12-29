"""Offline tests for the series-scoped non-sports collector (issue #302, session cf88b81b).

No network: a fake transport replays listing and candlestick payloads.
"""
import gzip
import json
import os
from urllib.parse import parse_qs, urlparse

import pytest

from savehumanity import category_research__cf88b81b as cr
from savehumanity import nonsports_settled__cf88b81b as ns

PROBE = os.path.join(os.path.dirname(__file__), "..", "data", "category_probe",
                     "category_probe__sh41d75d7f.json")


class FakeTransport:
    def __init__(self, markets_by_series, candles_by_ticker=None, live_refuses=()):
        self.markets_by_series = markets_by_series      # series -> list of raw market dicts
        self.candles_by_ticker = candles_by_ticker or {}  # ticker -> list of candle dicts
        self.live_refuses = set(live_refuses)           # tickers whose live route returns 404
        self.requests_made = 0
        self.paths = []

    def get(self, path):
        ns.guard_path(path)
        self.requests_made += 1
        self.paths.append(path)
        u = urlparse(path)
        q = parse_qs(u.query)
        if u.path == "/markets":
            ser = q["series_ticker"][0]
            items = self.markets_by_series.get(ser, [])
            start = int(q.get("cursor", ["0"])[0] or 0)
            limit = int(q["limit"][0])
            page = items[start:start + limit]
            nxt = str(start + limit) if start + limit < len(items) else ""
            return 200, {"markets": page, "cursor": nxt}, json.dumps({"n": len(page)}).encode()
        if "/candlesticks" in u.path:
            parts = u.path.split("/")
            ticker = parts[-2]
            live = u.path.startswith("/series/")
            if live and ticker in self.live_refuses:
                return 404, {"message": "not found"}, b"{}"
            if ticker not in self.candles_by_ticker:
                return 404, {"message": "no data"}, b"{}"
            return 200, {"candlesticks": self.candles_by_ticker[ticker]}, b"{}"
        return 404, None, b""


def _raw(ticker, series, close="2033-05-17T00:00:00Z", result="yes", volume=10.0, open_="2026-12-01T00:00:00Z"):
    return {"ticker": ticker, "event_ticker": ticker.rsplit("-", 1)[0], "series_ticker": series,
            "title": f"t {ticker}", "status": "finalized", "result": result,
            "close_time": close, "open_time": open_, "volume_fp": volume, "last_price_dollars": "0.40"}


def _candle(end_ts, bid, ask):
    return {"end_period_ts": end_ts,
            "yes_bid": {"close_dollars": str(bid)}, "yes_ask": {"close_dollars": str(ask)},
            "price": {"close_dollars": str((bid + ask) / 2)}, "volume_fp": "5"}


# --- allow-list ------------------------------------------------------------------
@pytest.mark.parametrize("path", [
    "/portfolio/balance", "/orders", "/portfolio/events/orders", "/account/limits",
    "/api_keys", "/events?status=settled", "/exchange/status/../orders",
])
def test_guard_refuses_forbidden_or_unlisted_paths(path):
    with pytest.raises(PermissionError):
        ns.guard_path(path)


@pytest.mark.parametrize("path", [
    "/markets?status=settled&series_ticker=KXHOUSERACE&limit=1000",
    "/series/KXHOUSERACE/markets/KXHOUSERACE-X/candlesticks?start_ts=1&end_ts=2&period_interval=60",
    "/historical/markets/KXHOUSERACE-X/candlesticks?start_ts=1&end_ts=2&period_interval=60",
])
def test_guard_allows_public_reads(path):
    assert ns.guard_path(path) == path


@pytest.mark.parametrize("url", [
    "https://api.elections.kalshi.com/trade-api/v2",
    "https://trading-api.kalshi.com/trade-api/v2",
    "https://external-api.demo.kalshi.co/trade-api/v2",   # legacy host: 410 read_endpoint_moved
    "http://external-api-read.demo.kalshi.co/trade-api/v2",
    "https://external-api-read.demo.kalshi.co/v2",
])
def test_transport_refuses_non_read_or_non_demo_hosts(url):
    with pytest.raises(PermissionError):
        ns.PublicTransport(base_url=url)


def test_transport_default_is_demo_read_host():
    assert ns.PublicTransport().base_url == "https://external-api-read.demo.kalshi.co/trade-api/v2"


# --- frame -----------------------------------------------------------------------
def test_load_frame_from_real_probe_snapshot():
    if not os.path.exists(PROBE):
        pytest.skip("probe snapshot not present")
    frame = ns.load_frame(PROBE)
    cats = {f["category"] for f in frame}
    assert cats == set(ns.FRAME_CATEGORIES)
    series = [f["series"] for f in frame]
    assert len(series) == len(set(series))          # no duplicate series
    assert "Sports" not in cats and "Crypto" not in cats
    assert all(f["category"] for f in frame)
    assert len(frame) <= 25 * len(ns.FRAME_CATEGORIES)


# --- listing ---------------------------------------------------------------------
def test_paginate_collects_all_pages():
    items = [_raw(f"KXS-{i}", "KXS") for i in range(2500)]
    t = FakeTransport({"KXS": items})
    got, pages, truncated = ns.paginate_markets(t, "KXS", max_pages=20)
    assert len(got) == 2500 and truncated is False
    assert [p["count"] for p in pages] == [1000, 1000, 500]


def test_paginate_reports_truncation_when_page_cap_hit():
    items = [_raw(f"KXS-{i}", "KXS") for i in range(2500)]
    got, pages, truncated = ns.paginate_markets(FakeTransport({"KXS": items}), "KXS", max_pages=2)
    assert len(got) == 2000 and truncated is True


def test_build_market_rows_fields_and_volume_fallback():
    raw = [_raw("KXS-A-1", "KXS", "2026-12-20T00:00:00Z", result="YES", volume=7.5),
           {"ticker": "KXS-B-1", "result": "no", "close_time": "2026-12-20T00:00:00Z", "volume": 3}]
    rows = ns.build_market_rows(raw, "KXS", "Elections")
    by = {r["ticker"]: r for r in rows}
    assert by["KXS-A-1"]["result"] == "yes"
    assert by["KXS-A-1"]["category"] == "Elections"
    assert by["KXS-A-1"]["series_ticker"] == "KXS"
    assert by["KXS-A-1"]["close_epoch"] == ns._epoch("2026-12-20T00:00:00Z")
    assert by["KXS-B-1"]["volume"] == 3.0


# --- candle targets & entry rule ------------------------------------------------------
def test_select_targets_volume_desc_cap_and_filters():
    rows = [
        {"ticker": "A", "result": "yes", "close_epoch": 2, "open_epoch": 1, "volume": 5.0},
        {"ticker": "B", "result": "no", "close_epoch": 2, "open_epoch": 1, "volume": 50.0},
        {"ticker": "C", "result": "scalar", "close_epoch": 2, "open_epoch": 1, "volume": 99.0},
        {"ticker": "D", "result": "yes", "close_epoch": 2, "open_epoch": 1, "volume": 0.0},
        {"ticker": "E", "result": "no", "close_epoch": 2, "open_epoch": 1, "volume": 20.0},
    ]
    targets, not_attempted = ns.select_candle_targets(rows, cap=2)
    assert [t["ticker"] for t in targets] == ["B", "E"]
    assert not_attempted == 1  # only A remains beyond the cap (C scalar and D zero-volume excluded)


def test_entry_rule_picks_last_candle_before_horizon():
    close = 10_000_000
    row = {"ticker": "T", "result": "yes", "open_epoch": close - 10 * 86400, "close_epoch": close,
           "category": "Politics", "series_ticker": "S", "volume": 1.0, "close_time": "x"}
    candles = ns.parse_candles({"candlesticks": [
        _candle(close - 3600 - 600, 0.40, 0.42),   # ends before 60m cutoff -> eligible
        _candle(close - 3600 + 300, 0.50, 0.52),   # after cutoff -> not eligible for 60m
    ]})
    e60 = ns.entry_row(row, 60, 60, candles, "live", {})
    assert e60["status"] == "ok" and e60["entry"]["yes_bid"] == 0.40 and e60["entry"]["yes_ask"] == 0.42
    # 15m cutoff is close-900: the second candle (ends close-3300) is eligible there
    e15 = ns.entry_row(row, 15, 60, candles, "live", {})
    assert e15["status"] == "ok" and e15["entry"]["yes_ask"] == 0.52


def test_entry_rule_excludes_dead_book():
    close = 10_000_000
    row = {"ticker": "T", "result": "no", "open_epoch": close - 86400, "close_epoch": close,
           "category": "Politics", "series_ticker": "S", "volume": 1.0, "close_time": "x"}
    candles = ns.parse_candles({"candlesticks": [_candle(close - 7200, 0.0, 0.0)]})
    e = ns.entry_row(row, 60, 60, candles, "live", {})
    assert e["status"] == "excluded" and e["reason"] == "not_two_sided_at_entry"


def test_period_rule_one_minute_only_for_short_life():
    assert ns.candle_period_for(0, 3 * 86400) == 1
    assert ns.candle_period_for(0, 30 * 86400) == 60


def test_candle_fetch_falls_back_to_historical_route():
    row = {"ticker": "KXS-A-1", "series_ticker": "KXS", "open_epoch": 1_000, "close_epoch": 90_000}
    t = FakeTransport({}, {"KXS-A-1": [_candle(80_000, 0.3, 0.32)]}, live_refuses={"KXS-A-1"})
    endpoint, candles, meta = ns.fetch_candles(t, row, 60)
    assert endpoint == "historical" and len(candles) == 1
    assert any(p.startswith("/historical/markets/KXS-A-1/") for p in t.paths)


# --- end-to-end ----------------------------------------------------------------------
def test_run_end_to_end_writes_schema_read_by_calibration(tmp_path):
    close_iso = "2033-05-17T00:00:00Z"
    close = ns._epoch(close_iso)
    markets = {"KXHOUSERACE": [_raw(f"KXHOUSERACE-{i}", "KXHOUSERACE", close_iso,
                                    result="yes" if i % 3 == 0 else "no", volume=100 - i)
                               for i in range(30)]}
    # one candle 3h before close: eligible for the 15m and 60m horizons, not 1440m
    candles = {}
    for i in range(30):
        candles[f"KXHOUSERACE-{i}"] = [_candle(close - 3 * 3600, 0.29, 0.31)]
    t = FakeTransport(markets, candles, live_refuses=())
    frame = [{"series": "KXHOUSERACE", "category": "Elections"}]
    out = tmp_path / "out"
    summary = ns.run(t, PROBE, str(out), candle_cap=20, max_market_pages=5, frame=frame, run_id="test")
    assert summary["markets_listed"] == 30
    assert summary["candle_targets"] == 20
    assert summary["not_attempted_due_to_cap"] == 10
    assert summary["entries_written"] == 20 * 3

    entries = [json.loads(l) for l in gzip.open(out / ns.ENTRIES_NAME, "rt")]
    assert sum(1 for e in entries if e["horizon_min"] == 1440 and e["status"] == "excluded") == 20
    mkts = [json.loads(l) for l in gzip.open(out / ns.MARKETS_NAME, "rt")]
    assert {e["horizon_min"] for e in entries} == {15, 60, 1440}
    # The calibration code reads these rows unchanged.
    cal = cr.settled_calibration(entries, mkts)
    el = cal["Elections"]
    assert el["entries_usable_by_horizon"]["60"] == 20
    assert el["settled_markets_listed"] == 30
    assert el["hypotheses"]["H-C4"]["two_sided_share_60m"] == 1.0

    log = (out / ns.RUN_LOG_NAME).read_text().strip().splitlines()
    assert json.loads(log[-1])["summary"]["run_id"] == "test"


def test_run_records_listing_error_without_crashing(tmp_path):
    class Broken(FakeTransport):
        def get(self, path):
            ns.guard_path(path)
            return 503, {"message": "down"}, b"{}"
    frame = [{"series": "KXBAD", "category": "Mentions"}]
    summary = ns.run(Broken({}), PROBE, str(tmp_path), candle_cap=5, max_market_pages=2,
                     frame=frame, run_id="err")
    assert summary["markets_listed"] == 0
    assert summary["series"][0]["error"] == "down"

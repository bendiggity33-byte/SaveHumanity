"""Kalshi market ingest: official dollar-string schema, cursor paging, dedupe, failure logging."""
from savehumanity.config import Config
from savehumanity.db import connect
from savehumanity.kalshi_markets import (fetch_open_markets, ingest_kalshi_markets,
                                         league_for, price_usd, row_from_market)


class FakeClient:
    def __init__(self, pages, fail=False):
        self.pages = pages  # list of response dicts
        self.fail = fail
        self.calls = []

    def get_markets(self, *, status="open", limit=100, cursor=None, **kw):
        self.calls.append((status, limit, cursor, kw.get("mve_filter")))
        if self.fail:
            raise RuntimeError("boom")
        idx = 0 if cursor is None else int(cursor)
        page = self.pages[idx]
        nxt = str(idx + 1) if idx + 1 < len(self.pages) else ""
        return {"markets": page, "cursor": nxt}


def _m(ticker, **extra):
    base = {"ticker": ticker, "event_ticker": ticker.rsplit("-", 1)[0],
            "title": f"title {ticker}", "status": "active",
            "yes_bid_dollars": "0.5600", "yes_ask_dollars": "0.6000",
            "last_price_dollars": "0.5800", "volume_fp": "10.00", "open_interest_fp": "5.00",
            "close_time": "2026-12-29T00:00:00Z"}
    base.update(extra)
    return base


def test_dollar_strings_parsed_as_usd():
    assert price_usd(_m("KXNBA-A-B"), "yes_bid") == 0.56
    assert price_usd(_m("KXNBA-A-B"), "yes_ask") == 0.60


def test_legacy_cents_fallback_only_when_dollars_absent():
    assert price_usd({"yes_bid": 45}, "yes_bid") == 0.45
    assert price_usd({"yes_bid_dollars": "0.30", "yes_bid": 99}, "yes_bid") == 0.30


def test_out_of_range_prices_rejected():
    assert price_usd({"yes_bid_dollars": "1.5"}, "yes_bid") is None
    assert price_usd({"yes_bid_dollars": "abc"}, "yes_bid") is None


def test_league_prefix_is_conservative():
    assert league_for("KXNBAGAME", "KXNBAGAME-X") == "NBA"
    assert league_for(None, "KXNCAAWB-1") == "NCAA-WB"  # longest-prefix match
    assert league_for("KXWEATHER", "KXWEATHER-1") is None


def test_row_has_source_and_mid():
    cfg = Config()
    r = row_from_market(_m("KXNBAGAME-26DEC26-LAL"), cfg, 123.0)
    assert r["source"] == "kalshi_demo" and r["retrieved_at"] == 123.0
    assert r["yes_mid"] == 0.58 and r["league"] == "NBA"
    assert r["volume"] == 10.0 and r["open_interest"] == 5.0


def test_paging_follows_cursor_and_dedupes():
    client = FakeClient([[_m("A-1"), _m("B-1")], [_m("B-1"), _m("C-1")]])
    rows, pages, truncated = fetch_open_markets(client, max_pages=5)
    assert [m["ticker"] for m in rows] == ["A-1", "B-1", "C-1"]
    assert pages == 2 and truncated is False
    assert client.calls[0] == ("open", 200, None, "exclude")  # combos excluded by default


def test_truncation_reported_when_pages_exhausted():
    client = FakeClient([[_m("A-1")], [_m("B-1")], [_m("C-1")]])
    rows, pages, truncated = fetch_open_markets(client, max_pages=2)
    assert pages == 2 and truncated is True and len(rows) == 2


def test_ingest_writes_rows_and_summary(tmp_path):
    conn = connect(str(tmp_path / "t.sqlite3"))
    summary = {"errors": []}
    n = ingest_kalshi_markets(conn, FakeClient([[_m("KXNBAGAME-26DEC26-LAL-X")]]), Config(), summary)
    assert n == 1 and summary["kalshi_markets_fetched"] == 1
    row = conn.execute("SELECT yes_bid, yes_ask, source, league FROM markets").fetchone()
    assert tuple(row) == (0.56, 0.60, "kalshi_demo", "NBA")


def test_ingest_failure_is_logged_not_raised(tmp_path):
    conn = connect(str(tmp_path / "t.sqlite3"))
    summary = {"errors": []}
    assert ingest_kalshi_markets(conn, FakeClient([], fail=True), Config(), summary) == 0
    assert summary["errors"] and "market fetch failed" in summary["errors"][0]
    assert conn.execute("SELECT COUNT(*) FROM limitations_log WHERE area='kalshi'").fetchone()[0] >= 1

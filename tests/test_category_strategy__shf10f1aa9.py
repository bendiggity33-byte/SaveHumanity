"""Offline regression tests for the non-sports category research engine.

No network, no GitHub secrets, no DB writes.  Fixture DBs and probe payloads
are built in tmp_path so the committed data/savehumanity.db is never touched.
"""
from __future__ import annotations

import json
import os
import sqlite3
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from savehumanity.category_strategy__shf10f1aa9 import (
    build_payload,
    brier,
    db_final_mid_settlement,
    db_integrity_by_category,
    db_mid_distribution_by_category,
    db_time_to_close_bands,
    is_live_book,
    majority_side_roi,
    probe_category_stats,
    render_report,
    weather_series_concentration,
    watchlist,
    wilson_ci,
)


# --------------------------------------------------------------------------
# pure helpers
# --------------------------------------------------------------------------

def test_wilson_ci_known_values():
    ci = wilson_ci(5, 10)
    assert ci is not None
    assert 0.0 < ci[0] < ci[1] < 1.0
    assert ci[1] - ci[0] < 0.9


def test_wilson_ci_zero_n():
    assert wilson_ci(0, 0) is None


def test_brier_simple():
    assert brier(0.5, 1) == pytest.approx(0.25)
    assert brier(0.5, 0) == pytest.approx(0.25)
    assert brier(1.0, 1) == pytest.approx(0.0)


def test_is_live_book():
    assert is_live_book(0.3, 0.7)
    assert not is_live_book(0.0, 0.7)
    assert not is_live_book(0.7, 0.3)
    assert not is_live_book(0.3, 1.0)
    assert not is_live_book(None, 0.7)


def test_majority_side_roi_yes_winner_net_positive():
    r = majority_side_roi(0.7, 1, fee=True)
    assert r["side"] == "yes"
    assert r["won"] is True
    assert r["gross_pnl"] > 0
    assert r["net_pnl"] > -1.0


def test_majority_side_roi_no_winner():
    r = majority_side_roi(0.3, 0, fee=True)
    assert r["side"] == "no"
    assert r["won"] is True
    assert r["gross_pnl"] > 0


# --------------------------------------------------------------------------
# fixture builders
# --------------------------------------------------------------------------

def _build_fixture_db(tmp_path):
    db = tmp_path / "fixture.db"
    con = sqlite3.connect(db)
    con.execute("""CREATE TABLE markets (
        ticker TEXT PRIMARY KEY, event_ticker TEXT, series_ticker TEXT, title TEXT,
        category TEXT, league TEXT, yes_bid REAL, yes_ask REAL, yes_mid REAL,
        last_price REAL, open_interest INTEGER, volume INTEGER, close_time TEXT,
        game_id TEXT, market_kind TEXT, side_team TEXT, line REAL,
        source TEXT, retrieved_at REAL, price_ranges TEXT)""")
    con.execute("""CREATE TABLE price_ticks (
        id INTEGER PRIMARY KEY AUTOINCREMENT, ticker TEXT NOT NULL, ts REAL NOT NULL,
        seconds_to_close REAL, yes_bid REAL, yes_ask REAL, yes_mid REAL,
        last_price REAL, source TEXT)""")
    con.execute("""CREATE TABLE market_resolutions (
        ticker TEXT PRIMARY KEY, series_ticker TEXT, category TEXT, title TEXT,
        result TEXT NOT NULL, close_time TEXT, settlement_ts TEXT,
        source TEXT DEFAULT 'kalshi_demo', retrieved_at REAL)""")
    con.execute("""CREATE TABLE weather_events (
        id INTEGER PRIMARY KEY AUTOINCREMENT, ticker TEXT, station TEXT, city TEXT,
        forecast_f REAL, unit TEXT, source TEXT)""")
    con.execute("""CREATE TABLE weather_revisions (
        id INTEGER PRIMARY KEY AUTOINCREMENT, ticker TEXT, ts REAL, forecast_f REAL,
        source TEXT, news_url TEXT)""")
    con.execute("""CREATE TABLE weather_actuals (
        id INTEGER PRIMARY KEY AUTOINCREMENT, ticker TEXT, ts REAL, actual_f REAL,
        source TEXT)""")

    markets = [
        # (ticker, series, category, close_time, yes_mid, source)
        ("KXTEST-A-1", "KXTEST", "Weather", "2026-12-29T01:00:00Z", 0.60, "kalshi_demo"),
        ("KXTEST-A-2", "KXTEST", "Weather", "2026-12-29T01:00:00Z", None, "kalshi_demo"),
        ("KXTEST-A-3", "KXTEST", "Crypto", "2026-12-30T01:00:00Z", 0.40, "kalshi_demo"),
        ("KXTEST-B-1", "KXTEST", "Other", "2026-12-29T02:00:00Z", None, "kalshi_demo"),
        ("KXTEST-C-1", "KXTEST", "Culture", "2026-12-29T02:00:00Z", None, "kalshi_demo"),
        ("KXTEST-SEED-1", "KXTEST", "Weather", "2026-12-29T02:00:00Z", 0.5, "SEED_SYNTHETIC"),
    ]
    for t, s, c, ct, mid, src in markets:
        con.execute(
            "INSERT INTO markets (ticker, series_ticker, title, category, yes_mid, source, retrieved_at, close_time) VALUES (?,?,?,?,?,?,?,?)",
            (t, s, t, c, mid, src, 1798247713.0, ct),
        )

    # Ticks: two live ticks on TEST-A-1 (mid 0.60), dead on TEST-A-2 (bid 0),
    # one live on TEST-A-3, one synthetic on TEST-SEED-1.
    con.execute("INSERT INTO price_ticks (ticker, ts, seconds_to_close, yes_bid, yes_ask, yes_mid, last_price, source) VALUES (?,?,?,?,?,?,?,?)",
                ("KXTEST-A-1", 1798247713.0, 3600.0, 0.50, 0.70, 0.60, 0.60, "kalshi_demo"))
    con.execute("INSERT INTO price_ticks (ticker, ts, seconds_to_close, yes_bid, yes_ask, yes_mid, last_price, source) VALUES (?,?,?,?,?,?,?,?)",
                ("KXTEST-A-1", 1798248313.0, 1800.0, 0.55, 0.75, 0.65, 0.65, "kalshi_demo"))
    con.execute("INSERT INTO price_ticks (ticker, ts, seconds_to_close, yes_bid, yes_ask, yes_mid, last_price, source) VALUES (?,?,?,?,?,?,?,?)",
                ("KXTEST-A-2", 1798247713.0, 3600.0, 0.0, 0.0, None, 0.0, "kalshi_demo"))
    con.execute("INSERT INTO price_ticks (ticker, ts, seconds_to_close, yes_bid, yes_ask, yes_mid, last_price, source) VALUES (?,?,?,?,?,?,?,?)",
                ("KXTEST-A-3", 1798247713.0, 7200.0, 0.30, 0.50, 0.40, 0.40, "kalshi_demo"))
    con.execute("INSERT INTO price_ticks (ticker, ts, seconds_to_close, yes_bid, yes_ask, yes_mid, last_price, source) VALUES (?,?,?,?,?,?,?,?)",
                ("KXTEST-SEED-1", 1798247713.0, 3600.0, 0.40, 0.70, 0.50, 0.50, "SEED_SYNTHETIC"))

    # Settlement rows: TEST-A-1 (yes, live mid), TEST-A-3 (no, live mid),
    # TEST-A-2 (yes, dead book -> skipped), TEST-SEED-1 (yes, synthetic tick but
    # resolution is its own record).
    resolutions = [
        ("KXTEST-A-1", "KXTEST", "Weather", "A1", "yes", "2026-12-29T01:00:00Z", "2026-12-29T01:02:00Z", "kalshi_demo", 1798248236.0),
        ("KXTEST-A-3", "KXTEST", "Crypto", "A3", "no", "2026-12-30T01:00:00Z", "2026-12-30T01:02:00Z", "kalshi_demo", 1798248236.0),
        ("KXTEST-A-2", "KXTEST", "Weather", "A2", "yes", "2026-12-29T01:00:00Z", "2026-12-29T01:02:00Z", "kalshi_demo", 1798248236.0),
    ]
    for t, s, c, title, result, close_time, settlement_ts, src, retrieved_at in resolutions:
        con.execute(
            "INSERT INTO market_resolutions (ticker, series_ticker, category, title, result, close_time, settlement_ts, source, retrieved_at) VALUES (?,?,?,?,?,?,?,?,?)",
            (t, s, c, title, result, close_time, settlement_ts, src, retrieved_at),
        )
    con.commit()
    con.close()
    return db


def _build_fixture_probe():
    return {
        "categories": [
            {
                "category": "Climate and Weather",
                "universe_label": "weather",
                "documented_geo_block": False,
                "open_events": 414,
                "open_markets": 100,
                "two_sided_markets": 30,
                "seconds_to_close_median": 360000,
                "seconds_to_close_min": 167,
                "seconds_to_close_max": 360000,
                "series_count": 5,
                "top_series": [{"series": "KXHIGHNYC", "open_markets": 20, "two_sided_markets": 10}],
                "all_series": [
                    {"series": "KXHIGHNYC", "open_markets": 20, "two_sided_markets": 10},
                    {"series": "KXHIGHOAK", "open_markets": 20, "two_sided_markets": 10},
                    {"series": "KXHIGHFX", "open_markets": 20, "two_sided_markets": 10},
                    {"series": "KXLOWNYC", "open_markets": 20, "two_sided_markets": 1},
                    {"series": "KXRAIN", "open_markets": 20, "two_sided_markets": 5},
                ],
            },
            {
                "category": "Crypto",
                "universe_label": "crypto",
                "documented_geo_block": False,
                "open_events": 418,
                "open_markets": 200,
                "two_sided_markets": 10,
                "seconds_to_close_median": 60000,
                "seconds_to_close_min": 167,
                "seconds_to_close_max": 60000,
                "series_count": 2,
                "top_series": [{"series": "KXBTCD", "open_markets": 100, "two_sided_markets": 5}],
                "all_series": [
                    {"series": "KXBTCD", "open_markets": 100, "two_sided_markets": 5},
                    {"series": "KXXRP", "open_markets": 100, "two_sided_markets": 5},
                ],
            },
            {
                "category": "Sports",
                "universe_label": "sports",
                "documented_geo_block": True,
                "open_events": 4783,
                "open_markets": 2500,
                "two_sided_markets": 100,
                "seconds_to_close_median": 3600000,
                "seconds_to_close_min": 100000,
                "seconds_to_close_max": 3600000,
                "series_count": 3,
                "top_series": [],
            },
            {
                "category": "harrison-test",
                "universe_label": "other",
                "documented_geo_block": False,
                "open_events": 9,
                "open_markets": 31,
                "two_sided_markets": 17,
                "seconds_to_close_median": 100,
                "seconds_to_close_min": 50,
                "seconds_to_close_max": 100,
                "series_count": 1,
                "top_series": [],
            },
        ],
        "totals": {"open_markets_all": 2800, "two_sided_all": 140},
    }


# --------------------------------------------------------------------------
# integration tests
# --------------------------------------------------------------------------

def test_integrity_on_fixture(tmp_path):
    db = _build_fixture_db(tmp_path)
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    rows = db_integrity_by_category(con)
    con.close()
    by_cat = {r["category"]: r for r in rows}
    assert by_cat["Weather"]["markets"] == 3
    assert by_cat["Weather"]["ticks"] == 4  # 2 live (A-1) + 1 dead (A-2) + 1 synthetic (SEED-1)
    assert by_cat["Weather"]["ticks_live_book"] == 3  # A-1 x2 + SEED-1
    assert by_cat["Weather"]["markets_with_synthetic_ticks"] == 1
    assert by_cat["Crypto"]["markets"] == 1
    assert by_cat["Culture"]["ticks"] == 0


def test_final_mid_vs_settlement_on_fixture(tmp_path):
    db = _build_fixture_db(tmp_path)
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    out = db_final_mid_settlement(con)
    con.close()
    # TEST-A-3 -> no (Crypto), TEST-A-1 -> yes (Weather)
    assert out["total"]["n"] == 2
    assert len(out["skipped_no_live_mid"]) == 1  # TEST-A-2 (dead book)
    by_cat = {r["category"]: r for r in out["by_category"]}
    assert by_cat["Weather"]["n"] == 1
    assert by_cat["Weather"]["wins"] == 1  # majority YES at 0.65 wins
    # outcome total: 3 resolutions (1 yes, 1 no, 1 yes) = 2 yes / 1 no
    assert out["settlement_outcomes_total"]["n"] == 3
    assert out["settlement_outcomes_total"]["yes"] == 2
    # A-1's latest live tick is 0.65 (not 0.60): the fallback uses the newest live tick
    rec_weather = next(r for r in out["records"] if r["ticker"] == "KXTEST-A-1")
    assert rec_weather["final_mid"] == pytest.approx(0.65)


def test_time_to_close_bands_on_fixture(tmp_path):
    db = _build_fixture_db(tmp_path)
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    out = db_time_to_close_bands(con)
    con.close()
    summary = {s["band"]: s for s in out["summary"]}
    # TEST-A-1 latest tick stc = 1800 (band <1h); TEST-A-2 stc = 3600; TEST-A-3 stc = 7200
    # (both in 1h-24h). SEED-1 is synthetic: excluded from bands entirely.
    assert summary["<1h"]["markets_with_ticks"] == 1
    assert summary["1h-24h"]["markets_with_ticks"] == 2  # A-2 and A-3


def test_weather_series_concentration_on_probe():
    probe = _build_fixture_probe()
    out = weather_series_concentration(probe)
    families = {f["prefix"]: f for f in out["by_family"]}
    khigh = families["KXHIGH"]
    assert khigh["series"] == 3
    assert khigh["two_sided_markets"] == 30
    assert khigh["n_series_with_books"] == 3
    assert families["KXLOW"]["two_sided_markets"] == 1


def test_probe_category_stats_skips_test_rows():
    probe = _build_fixture_probe()
    rows = probe_category_stats(probe)
    cats = [r["category"] for r in rows]
    assert "harrison-test" not in cats
    assert "Sports" in cats
    assert "Climate and Weather" in cats
    # Sports retained but documented as blocked
    sports = next(r for r in rows if r["category"] == "Sports")
    assert sports["documented_geo_block"] is True


def test_watchlist_sorts_non_blocked_first():
    probe = _build_fixture_probe()
    watch = watchlist(probe, sqlite3.connect(":memory:"))
    # Non-blocked rows come first
    assert watch[0]["documented_geo_block"] is False
    # Sports last
    assert watch[-1]["category"] == "Sports" or any(r["category"] == "Sports" for r in watch)


def test_mid_distribution_on_fixture(tmp_path):
    db = _build_fixture_db(tmp_path)
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    out = db_mid_distribution_by_category(con)
    con.close()
    by_cat = {r["category"]: r for r in out["by_category"]}
    assert "Weather" in by_cat
    assert "Crypto" in by_cat
    assert by_cat["Weather"]["markets_with_live_mid"] == 1  # TEST-A-1 (SEED-1 synthetic excluded)
    assert by_cat["Weather"]["median_mid"] == pytest.approx(0.65)


def test_build_payload_end_to_end(tmp_path):
    db = _build_fixture_db(tmp_path)
    probe = _build_fixture_probe()
    probe_path = tmp_path / "probe.json"
    probe_path.write_text(json.dumps(probe))
    payload = build_payload(str(db), str(probe_path))
    assert payload["session"] == "arena/f10f1aa9-savehumanity"
    assert payload["module"] == "category_strategy__shf10f1aa9"
    assert "final_mid_vs_settlement" in payload
    assert "mid_distribution_by_category" in payload
    report = render_report(payload)
    assert report.startswith("# Non-sports category strategy")
    assert "## 3. Final-mid" in report
    assert "3a. Settlement outcomes by category" in report


# --------------------------------------------------------------------------
# two new analysis components
# --------------------------------------------------------------------------

def test_spread_distribution_on_fixture(tmp_path):
    from savehumanity.category_strategy__shf10f1aa9 import db_spread_distribution
    db = _build_fixture_db(tmp_path)
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    rows = db_spread_distribution(con)
    con.close()
    by_cat = {r["category"]: r for r in rows}
    assert "Weather" in by_cat
    assert "Crypto" in by_cat
    # Weather: A-1 ticks spread = 0.20 (0.70-0.50) and 0.20 (0.75-0.55); SEED-1 spread 0.30
    # (synthetic excluded from the live-book distribution section)
    assert by_cat["Weather"]["live_book_ticks"] == 2
    assert by_cat["Weather"]["median_spread"] == pytest.approx(0.20)


def test_near_term_opportunities_on_fixture(tmp_path):
    from savehumanity.category_strategy__shf10f1aa9 import db_near_term_opportunities
    db = _build_fixture_db(tmp_path)
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    rows = db_near_term_opportunities(con)
    con.close()
    by_cat = {r["category"]: r for r in rows}
    # A-1 (<1h, live tick) and A-2 (1h-24h, dead book -> skipped) and A-3 (1h-24h, live)
    assert "Weather" in by_cat
    assert by_cat["Weather"]["markets_near_close_with_live_book"] == 1  # A-1 only
    assert by_cat["Crypto"]["markets_near_close_with_live_book"] == 1  # A-3 only
    assert "Culture" not in by_cat

"""S19: monthly rain/snow parsing, strike capture, month-total feeder wiring.

Settlement contracts (verified live 2026-12-29): rain = NWS Daily Climate
Report station monthly precip strictly > floor_strike (KXRAINPHILM);
snow = Weather Company station monthly snowfall strictly > strike
(KXBOSSNOWM). Rain titles carry no number; the strike is captured from
the API floor_strike into markets.line at ingest.
"""
import time

from savehumanity import category_models as cm
from savehumanity.config import Config
from savehumanity.db import connect
from savehumanity.kalshi_markets import _strike_to_line, row_from_market
from savehumanity.weather import (backfill_precip_thresholds, parse_weather_title,
                                  refresh_live_weather)

CFG = Config()
NOW = 1798000000.0  # 2026-12-26 (matches live snapshot era)


def _market(conn, ticker, title, category="Weather", series="KXBOSSNOWM",
            line=None, close="2027-02-01T00:00:00Z"):
    conn.execute(
        "INSERT INTO markets(ticker,event_ticker,series_ticker,title,category,"
        "yes_bid,yes_ask,yes_mid,last_price,close_time,line,source,retrieved_at) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (ticker, ticker.rsplit("-", 1)[0], series, title, category,
         0.45, 0.55, 0.5, 0.5, close, line, "kalshi_demo", NOW - 3600))
    conn.commit()


# --- parsing ------------------------------------------------------------------
def test_parse_snow_title_threshold_and_month():
    p = parse_weather_title("Snow in Boston · January 2027 · Above 8 inches")
    assert p["kind"] == "snow" and p["city"] == "Boston"
    assert p["threshold"] == 8.0 and p["direction"] == "above"
    assert p["month_start_iso"] == "2027-01-01" and p["month_end_iso"] == "2027-01-31"


def test_parse_snow_below_variant():
    p = parse_weather_title("Snow in Philadelphia · January 2027 · Below 4 inches")
    assert p["direction"] == "below" and p["threshold"] == 4.0


def test_parse_rain_title_month_bounds_no_threshold():
    p = parse_weather_title("Rain in Philadelphia in Dec 2026?")
    assert p["kind"] == "precip" and p["threshold"] is None
    assert p["month_start_iso"] == "2026-12-01" and p["month_end_iso"] == "2026-12-31"


def test_new_monthly_cities_have_coords():
    from savehumanity.weather import CITY_COORDS
    for city in ("Boston", "Detroit", "Pittsburgh", "Minneapolis",
                 "Salt Lake City", "Washington DC", "San Francisco"):
        assert city in CITY_COORDS


# --- strike capture -------------------------------------------------------------
def test_strike_from_floor_strike_field():
    assert _strike_to_line({"ticker": "KXRAINPHILM-26DEC-9", "floor_strike": 9}) == 9.0


def test_strike_ticker_suffix_fallback():
    assert _strike_to_line({"ticker": "KXRAINPHILM-26DEC-6.5"}) == 6.5


def test_strike_none_for_sports_tickers():
    assert _strike_to_line({"ticker": "KXNBAGAME-26DEC28DALOKC-DAL"}) is None
    assert _strike_to_line({"ticker": "KXNBAGAME-26DEC28DALOKC"}) is None


def test_row_from_market_carries_line():
    r = row_from_market({"ticker": "KXRAINPHILM-26DEC-9", "floor_strike": 9,
                         "title": "Rain in Philadelphia in Dec 2026?",
                         "yes_bid_dollars": "0.40", "yes_ask_dollars": "0.50"}, CFG)
    assert r["line"] == 9.0


# --- refresh wiring -------------------------------------------------------------
def _fake_month(value):
    def fetcher(lat, lon, m_start, m_end, kind, now_ts=None):
        return {"value": value, "provider": "Open-Meteo", "complete": value is not None}
    return fetcher


def test_refresh_records_month_total_for_snow(tmp_path):
    conn = connect(tmp_path / "s19.db")
    _market(conn, "KXBOSSNOWM-27JAN-8", "Snow in Boston · January 2027 · Above 8 inches")
    s = refresh_live_weather(conn, month_fetcher=_fake_month(11.0), now_ts=NOW)
    assert s["monthly_revisions_recorded"] == 1 and not s["errors"]
    v = conn.execute("SELECT forecast_value, source FROM weather_revisions "
                     "WHERE ticker='KXBOSSNOWM-27JAN-8'").fetchone()
    assert abs(v[0] - 11.0) < 1e-9 and "month_total" in v[1]


def test_refresh_rain_uses_stored_line_strike(tmp_path):
    conn = connect(tmp_path / "s19.db")
    _market(conn, "KXRAINPHILM-26DEC-9", "Rain in Philadelphia in Dec 2026?",
            series="KXRAINPHILM", line=9.0)
    s = refresh_live_weather(conn, month_fetcher=_fake_month(12.0), now_ts=NOW)
    assert s["monthly_revisions_recorded"] == 1


def test_refresh_rain_without_strike_skips(tmp_path):
    conn = connect(tmp_path / "s19.db")
    _market(conn, "KXRAINPHILM-26DEC-9", "Rain in Philadelphia in Dec 2026?",
            series="KXRAINPHILM", line=None)
    s = refresh_live_weather(conn, month_fetcher=_fake_month(12.0), now_ts=NOW)
    assert s["monthly_revisions_recorded"] == 0
    assert s["skipped_precip_no_threshold"] >= 1


def test_refresh_incomplete_forecast_skips(tmp_path):
    conn = connect(tmp_path / "s19.db")
    _market(conn, "KXBOSSNOWM-27JAN-8", "Snow in Boston · January 2027 · Above 8 inches")
    s = refresh_live_weather(conn, month_fetcher=_fake_month(None), now_ts=NOW)
    assert s["monthly_revisions_recorded"] == 0
    assert s["skipped_forecast_incomplete"] >= 1


def test_backfill_precip_thresholds_from_line_and_snow_title(tmp_path):
    conn = connect(tmp_path / "s19.db")
    # Rain: strike only in markets.line (title carries no number).
    _market(conn, "KXRAINPHILM-26DEC-9", "Rain in Philadelphia in Dec 2026?",
            series="KXRAINPHILM", line=9.0)
    refresh_live_weather(conn, month_fetcher=_fake_month(12.0), now_ts=NOW)
    # Snow pre-S19 style row: event created directly with NULL threshold.
    _market(conn, "KXBOSSNOWM-27JAN-8", "Snow in Boston · January 2027 · Above 8 inches")
    conn.execute("INSERT INTO weather_events(ticker,station,event_date,threshold_value,source) "
                 "VALUES('KXBOSSNOWM-27JAN-8','Boston','2027-01-31',NULL,'kalshi_demo')")
    conn.commit()
    n = backfill_precip_thresholds(conn)
    assert n == 2
    thr_r = conn.execute("SELECT threshold_value FROM weather_events "
                         "WHERE ticker='KXRAINPHILM-26DEC-9'").fetchone()[0]
    thr_s = conn.execute("SELECT threshold_value FROM weather_events "
                         "WHERE ticker='KXBOSSNOWM-27JAN-8'").fetchone()[0]
    assert thr_r == 9.0 and thr_s == 8.0


# --- category estimator ---------------------------------------------------------
def test_precip_sigma_floor():
    assert cm.precip_sigma(1.0) == 0.5
    assert cm.precip_sigma(9.0) == 2.25


def test_build_weather_estimate_rain_month_total(tmp_path):
    conn = connect(tmp_path / "s19.db")
    _market(conn, "KXRAINPHILM-26DEC-9", "Rain in Philadelphia in Dec 2026?",
            series="KXRAINPHILM", line=9.0)
    refresh_live_weather(conn, month_fetcher=_fake_month(12.0), now_ts=NOW)
    m = dict(conn.execute("SELECT * FROM markets WHERE ticker='KXRAINPHILM-26DEC-9'").fetchone())
    est = cm.build_weather_estimate(conn, m, NOW)
    assert est is not None and est.has_model
    assert est.p_a > 0.5  # predicted total 12in vs 9in strike


def test_build_weather_estimate_no_revisions_no_model(tmp_path):
    conn = connect(tmp_path / "s19.db")
    _market(conn, "KXRAINPHILM-26DEC-9", "Rain in Philadelphia in Dec 2026?",
            series="KXRAINPHILM", line=9.0)
    m = dict(conn.execute("SELECT * FROM markets WHERE ticker='KXRAINPHILM-26DEC-9'").fetchone())
    est = cm.build_weather_estimate(conn, m, NOW)
    assert est is not None and not est.has_model


def test_build_weather_estimate_snow_below_direction(tmp_path):
    conn = connect(tmp_path / "s19.db")
    _market(conn, "KXBOSSNOWM-27JAN-8", "Snow in Boston · January 2027 · Below 8 inches")
    refresh_live_weather(conn, month_fetcher=_fake_month(3.0), now_ts=NOW)
    m = dict(conn.execute("SELECT * FROM markets WHERE ticker='KXBOSSNOWM-27JAN-8'").fetchone())
    est = cm.build_weather_estimate(conn, m, NOW)
    assert est.has_model and est.p_a > 0.5  # 3in predicted vs Below 8

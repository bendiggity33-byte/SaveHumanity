"""Tests: ERA5 climatology -> rain-month probabilities, honest failure modes.

Session arena/00b08ac8, 2026-12-29. UID h5d2e9b17a4.

Every test here exists because the corresponding silent-failure mode was real
somewhere in this repo's history: a missing input producing a confident
probability, a thin sample producing a tight-looking SE, a missing settlement
rule producing a trade, or an ambiguous city being resolved by guessing.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from savehumanity import db as dbmod
from savehumanity.category_signals import (climatology_estimate,
                                          evaluate_rain_month,
                                          forecast_blend_estimate)
from savehumanity.config import Config
from savehumanity.weather import parse_weather_title
from savehumanity.weather_normals import (RAIN_DAY_MM, at_least_one_rain_day,
                                          load_normals, month_normals,
                                          parse_openmeteo_daily, store_daily,
                                          store_normals)


def _seed_daily(conn, city, month, years, wet_days_by_year, days=31):
    for year, wet in zip(years, wet_days_by_year):
        series = []
        for d in range(1, days + 1):
            mm = 3.0 if d <= wet else 0.0
            series.append((f"{year}-{month:02d}-{d:02d}", mm))
        store_daily(conn, city, series)


def test_parse_keeps_missing_days_missing():
    payload = {"daily": {"time": ["2024-01-01", "2024-01-02", "2024-01-03"],
                         "precipitation_sum": [0.0, None, 4.5]}}
    series = parse_openmeteo_daily(payload)
    assert series == [("2024-01-01", 0.0), ("2024-01-02", None), ("2024-01-03", 4.5)]
    # JSON text is accepted too (that is what the collector stores).
    assert parse_openmeteo_daily('{"daily":{"time":["2024-01-01"],'
                                 '"precipitation_sum":[1.0]}}') == [("2024-01-01", 1.0)]


def test_normals_refuse_thin_history(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    _seed_daily(conn, "Trenton", 1, [2016, 2017, 2018], [5, 6, 7])
    assert month_normals(conn, "Trenton", 1) is None, "3 years must not be modelled"
    _seed_daily(conn, "Trenton", 1, [2019, 2020, 2021, 2022, 2023], [5, 6, 7, 6, 5])
    norm = month_normals(conn, "Trenton", 1)
    assert norm is not None and norm["n_years"] == 8
    assert norm["p_rain_day"] == pytest.approx(47 / (8 * 31), rel=1e-9)


def test_normals_are_deterministic_and_bootstrap_se_positive(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    _seed_daily(conn, "Tampa", 1, list(range(2016, 2024)), [3, 9, 1, 7, 4, 11, 2, 6])
    a = month_normals(conn, "Tampa", 1)
    b = month_normals(conn, "Tampa", 1)
    assert a["p_rain_day"] == b["p_rain_day"]
    assert a["se_boot"] == b["se_boot"] > 0, "year-to-year spread must widen the SE"


def test_window_probability_monotone_and_bounded(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    _seed_daily(conn, "Seattle", 1, list(range(2016, 2024)), [20, 22, 19, 21, 23, 18, 20, 24])
    norm = month_normals(conn, "Seattle", 1)
    store_normals(conn, norm)
    short = at_least_one_rain_day(norm, 7)
    long = at_least_one_rain_day(norm, 31)
    assert 0.0 < short["p"] < long["p"] <= 1.0
    assert short["se"] > 0 and long["se"] > 0


def test_store_load_roundtrip_requires_payload_for_provenance(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    _seed_daily(conn, "Miami", 1, list(range(2016, 2024)), [4] * 8)
    norm = month_normals(conn, "Miami", 1)
    store_normals(conn, norm, payload_sha256="deadbeef")
    rec = load_normals(conn, "Miami", 1)
    assert rec["payload_sha256"] == "deadbeef"
    # A row stored without a hash cannot satisfy the provenance gate.
    store_normals(conn, dict(norm, city="Orlando"), payload_sha256="")
    assert load_normals(conn, "Orlando", 1)["payload_sha256"] == ""


def test_monthly_rain_title_parses_to_city_month_year():
    p = parse_weather_title("Rain in Tampa in Jan 2027?")
    assert p["kind"] == "precip" and p["interval"] == "month"
    assert (p["city"], p["month"], p["year"]) == ("Tampa", 1, 2027)
    assert p["coords"] is not None and 25 < p["coords"][0] < 29


def test_ambiguous_city_is_refused_not_guessed():
    p = parse_weather_title("Rain in Springfield in Jan 2027?")
    assert p["ambiguous"] is True and p["coords"] is None


def test_daily_rain_title_parses_with_date():
    p = parse_weather_title("Will it rain in West Palm Beach on Dec 27, 2026?")
    assert p["interval"] == "day" and p["event_date_iso"] == "2026-12-27"
    assert p["month"] == 12 and p["year"] == 2026


def test_climatology_without_normals_is_none(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    assert climatology_estimate(conn, city="Trenton", year=2027, month=1) is None


def test_forecast_blend_requires_real_horizon(tmp_path):
    clim = {"p_rain_day": 0.2, "n_days": 31}
    assert forecast_blend_estimate(clim, {3: 0.5, 4: 0.6}) is None, \
        "2 forecast days is not an independent estimator"
    est = forecast_blend_estimate(clim, {d: 0.0 for d in range(1, 11)})
    assert est is not None and est["horizon_days"] == 10
    # Ten certain-dry days plus climatology for the rest must beat pure climatology.
    base = 1 - (1 - 0.2) ** 31
    assert est["p"] < base


def _insert_market(conn, ticker, title, *, bid=0.48, ask=0.52, oi=500, rules="Rain rule"):
    conn.execute(
        "INSERT INTO markets(ticker,series_ticker,title,category,yes_bid,yes_ask,yes_mid,"
        "last_price,open_interest,volume,close_time,source,retrieved_at,rules_primary) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (ticker, "KXRAINSHARD2", title, "Weather", bid, ask, (bid + ask) / 2, ask,
         oi, 500, "2027-02-01T07:59:00Z", "kalshi_demo", 1.0, rules))
    conn.commit()


def test_no_climatology_means_no_signal(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    _insert_market(conn, "KXRAINSHARD2-27JAN-TPA", "Rain in Tampa in Jan 2027?")
    cfg = Config()
    summary = evaluate_rain_month(conn, cfg, mode="live")
    assert conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0] == 0
    assert summary["weather_rain_month_skipped"]["no_climatology"] == 1


def test_signal_emitted_but_agreement_fails_without_second_estimator(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    _insert_market(conn, "KXRAINSHARD2-27JAN-TPA", "Rain in Tampa in Jan 2027?",
                   rules="Settles YES if it rains on any day of the month.")
    # Dry-ish January: 1-(1-0.0113)^31 = 0.30, so the any-rain window does not
    # saturate and the signal is actually priced.
    _seed_daily(conn, "Tampa", 1, list(range(2016, 2024)), [1, 2, 1, 0, 2, 1, 1, 1])
    norm = month_normals(conn, "Tampa", 1)
    store_normals(conn, norm, lat=28.0879, lon=-82.4593, payload_sha256="abc123")
    cfg = Config()
    summary = evaluate_rain_month(conn, cfg, mode="live")
    assert summary["weather_rain_month_signals"] == 1
    sig = conn.execute("SELECT * FROM signals").fetchone()
    gates = {r["gate_name"]: r["passed"] for r in
             conn.execute("SELECT gate_name,passed FROM validation_gates WHERE signal_id=?",
                          (sig["id"],))}
    assert len(gates) == 10, "the market_slate roster is exactly ten weighted gates"
    assert gates["AGREEMENT"] == 0, "no forecast estimator -> agreement must fail closed"
    assert sig["decision"] != "BET"


def test_missing_settlement_rule_refuses_to_price(tmp_path):
    """Without rules_primary we cannot tell an any-rain contract from a
    '>= 2 inches' contract, and an any-rain model would answer ~1.0 for either.
    The pass therefore refuses to price at all (stricter than gate failure)."""
    conn = dbmod.connect(tmp_path / "t.db")
    _insert_market(conn, "KXRAINSHARD2-27JAN-MIA", "Rain in Miami in Jan 2027?", rules="")
    _seed_daily(conn, "Miami", 1, list(range(2016, 2024)), [4] * 8)
    store_normals(conn, month_normals(conn, "Miami", 1), payload_sha256="abc")
    summary = evaluate_rain_month(conn, Config(), mode="live")
    assert conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0] == 0
    assert summary["weather_rain_month_skipped"]["rule_uninterpretable"] == 1


def test_saturated_any_rain_month_is_skipped(tmp_path):
    """A wet city in a winter month saturates 1-(1-p)^31 ~ 1.0: no information."""
    conn = dbmod.connect(tmp_path / "t.db")
    _insert_market(conn, "KXRAINSHARD2-27JAN-SEA", "Rain in Seattle in Jan 2027?",
                   rules="Settles YES if it rains on any day of the month.")
    _seed_daily(conn, "Seattle", 1, list(range(2016, 2024)), [20, 22, 19, 21, 23, 18, 20, 24])
    store_normals(conn, month_normals(conn, "Seattle", 1), payload_sha256="abc")
    summary = evaluate_rain_month(conn, Config(), mode="live")
    assert summary["weather_rain_month_skipped"]["saturated_any_rain"] == 1
    assert conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0] == 0


def test_ambiguous_and_dead_book_markets_are_skipped(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    _insert_market(conn, "KXRAINSHARD2-27JAN-SGF", "Rain in Springfield in Jan 2027?")
    _insert_market(conn, "KXRAINSHARD2-27JAN-DEN", "Rain in Denver in Jan 2027?",
                   bid=0.0, ask=1.0)
    summary = evaluate_rain_month(conn, Config(), mode="live")
    assert summary["weather_rain_month_skipped"]["ambiguous_city"] == 1
    assert conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0] == 0


def test_market_row_captures_settlement_rules():
    from savehumanity.kalshi_markets import row_from_market
    row = row_from_market({
        "ticker": "KXRAINSHARD2-27JAN-TPA", "event_ticker": "KXRAINSHARD2-27JAN",
        "title": "Rain in Tampa in Jan 2027?", "yes_bid_dollars": "0.4800",
        "yes_ask_dollars": "0.5200", "status": "active",
        "rules_primary": "Settles YES if >= 0.01in at TPA.",
        "rules_secondary": "NWS source", "settlement_sources": ["NWS"],
    }, Config(), 1.0)
    assert row["rules_primary"].startswith("Settles YES")
    assert row["market_status"] == "active"
    assert row["settlement_sources"] and "NWS" in row["settlement_sources"]


def test_rain_day_threshold_is_measurable_precipitation():
    assert RAIN_DAY_MM == pytest.approx(0.254)


def test_pipeline_summary_stays_json_serializable(tmp_path):
    """Regression (2026-12-29 CI): the category pass must not hand the shared
    run summary back, or json.dump(summary) raises "Circular reference"."""
    import json
    conn = dbmod.connect(tmp_path / "t.db")
    _insert_market(conn, "KXRAINSHARD2-27JAN-TPA", "Rain in Tampa in Jan 2027?")
    summary = {"errors": [], "signals": 0}
    res = evaluate_rain_month(conn, Config(), mode="live", summary=summary)
    summary["category_weather"] = res
    assert json.dumps(summary)  # must not raise


def test_resolution_sweep_keeps_the_settlement_price(tmp_path):
    """L30: the sweep must not throw the quote away with the outcome."""
    from savehumanity.kalshi_markets import ingest_resolutions

    class _Client:
        base_url = "https://api.elections.kalshi.com/trade-api/v2"

    import savehumanity.kalshi_markets as km
    payload = [{
        "ticker": "KXRAINSHARD2-26DEC27-TPA", "event_ticker": "KXRAINSHARD2-26DEC27",
        "series_ticker": "KXRAINSHARD2", "title": "Will it rain in Tampa on Dec 27, 2026?",
        "yes_bid_dollars": "0.9800", "yes_ask_dollars": "0.9900",
        "last_price_dollars": "0.9900", "volume_fp": 500, "open_interest_fp": 120,
        "close_time": "2026-12-28T05:00:00Z", "settlement_ts": "2026-12-28T05:05:00Z",
        "result": "yes", "status": "settled", "expiration_value": "1",
    }]
    orig = km.fetch_open_markets
    km.fetch_open_markets = lambda *a, **k: (payload, 1, False)
    try:
        conn = dbmod.connect(tmp_path / "t.db")
        summary = {"errors": []}
        n = ingest_resolutions(conn, _Client(), Config(), summary)
        row = conn.execute("SELECT * FROM market_resolutions WHERE ticker=?",
                           ("KXRAINSHARD2-26DEC27-TPA",)).fetchone()
        assert n == 1 and row["result"] == "yes"
        assert row["last_price"] == pytest.approx(0.99)
        assert row["yes_bid"] == pytest.approx(0.98)
        assert row["expiration_value"] == "1"
        assert row["first_seen_ts"] is not None
    finally:
        km.fetch_open_markets = orig

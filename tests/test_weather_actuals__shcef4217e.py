"""Weather actuals + surprise study (session cef4217e).

Forecasts and revisions were captured but `weather_actuals` was empty, so the
brief's "unexpected weather" leg could not be measured. These tests pin the
adapter (fail-soft, provenance-labelled, °C→°F), the surprise study, and that an
offline run records nothing rather than fabricating an observation.
"""
import time

from savehumanity.db import connect
from savehumanity.weather import (forecast_error_study, ingest_nws_actuals,
                                  record_actual)


def _revision(conn, ticker, ts, value):
    conn.execute("INSERT INTO weather_revisions(ticker,ts,forecast_value,source) "
                 "VALUES(?,?,?, 'test')", (ticker, ts, value))


def _tick(conn, ticker, ts, mid):
    conn.execute("INSERT INTO price_ticks(ticker,ts,yes_bid,yes_ask,yes_mid,source) "
                 "VALUES(?,?,?,?,?,'test')", (ticker, ts, mid - 0.02, mid + 0.02, mid))


def test_actuals_feed_surprise_study(tmp_path):
    conn = connect(tmp_path / "t.db")
    now = time.time()
    _revision(conn, "KXHIGH-NYC", now - 7200, 80.0)
    _tick(conn, "KXHIGH-NYC", now - 3700, 0.40)
    _tick(conn, "KXHIGH-NYC", now + 60, 0.55)
    record_actual(conn, "KXHIGH-NYC", 88.0, "nws_observations:KNYC", now)
    conn.commit()
    st = forecast_error_study(conn, "KXHIGH-NYC")
    assert st["actuals"] == 1 and len(st["events"]) == 1
    ev = st["events"][0]
    assert ev["surprise"] == 8.0, "surprise = actual - last forecast at/before the observation"
    assert ev["d_price"] == 0.15
    assert "nws_observations:KNYC" in ev["source"]
    assert st["mean_surprise"] == 8.0 and st["max_surprise"] == 8.0


def test_ingest_is_fail_soft_and_never_fabricates(tmp_path):
    conn = connect(tmp_path / "t.db")
    summary = {"errors": []}

    def boom(_station):
        raise RuntimeError("no network")

    out = ingest_nws_actuals(conn, "KXHIGH-NYC", "KNYC", fetch=boom, summary=summary)
    assert out == [] and conn.execute("SELECT COUNT(*) FROM weather_actuals").fetchone()[0] == 0
    assert any("no network" in e for e in summary["errors"])
    assert summary["weather_actuals"] == 0


def test_ingest_converts_celsius_and_labels_source(tmp_path):
    conn = connect(tmp_path / "t.db")
    payload = {"features": [{"properties": {
        "timestamp": "2026-12-26T18:00:00+00:00",
        "temperature": {"unitCode": "wmoUnit:degC", "value": 10.0}}}]}
    summary = {}
    out = ingest_nws_actuals(conn, "KXHIGH-NYC", "KNYC", fetch=lambda _s: payload,
                             summary=summary)
    assert len(out) == 1 and abs(out[0]["value"] - 50.0) < 1e-6, "10C -> 50F"
    row = conn.execute("SELECT * FROM weather_actuals").fetchone()
    assert row["source"] == "nws_observations:KNYC"
    assert summary["weather_actuals"] == 1

"""Turn 10 (IMP-06): NWS station observations parsing, same-run forecast-vs-
observed daily-extreme calibration joins (completed dates only, deduped),
and per-city calibration statistics."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import savehumanity.collectors.weather_nws as nws
from savehumanity.collectors.provenance import Provenance
from savehumanity.engine.weather_live import track_weather
from savehumanity.engine.weather_strategy import calibration_stats
from savehumanity.models import MarketQuote


def _prov(url="https://api.weather.gov/stations/KMDW/observations"):
    return Provenance(source_url=url, retrieved_at="2026-12-26T12:00:00Z",
                      sha256="x", http_status=200, official=True)


class TestObservationsParsing(unittest.TestCase):
    def test_celsius_conversion_and_pagination(self):
        pages = [
            ({"features": [
                {"properties": {"timestamp": "2026-12-26T18:00:00-06:00",
                                "temperature": {"value": 20.0, "unitCode": "unit:degC"}}},
                {"properties": {"timestamp": "2026-12-26T12:00:00-06:00",
                                "temperature": {"value": 0.0, "unitCode": "unit:degC"}}},
                {"properties": {"timestamp": "2026-12-26T06:00:00-06:00",
                                "temperature": {"value": None}}},
            ], "pagination": {"next": "https://api.weather.gov/stations/KMDW/observations?page=2"}},
             _prov("page1")),
            ({"features": [
                {"properties": {"timestamp": "2026-12-26T00:00:00-06:00",
                                "temperature": {"value": 10.0, "unitCode": "unit:degC"}}},
            ], "pagination": {}}, _prov("page2")),
        ]
        orig = nws.fetch_json
        nws.fetch_json = lambda url: pages.pop(0)
        try:
            rows, prov = nws.fetch_station_observations("KMDW")
        finally:
            nws.fetch_json = orig
        self.assertEqual([r["temperature_f"] for r in rows], [50.0, 32.0, 68.0])  # sorted by ts
        self.assertEqual(prov.source_url, "page2")


class TestCalibrationStats(unittest.TestCase):
    def test_math(self):
        rows = [
            {"city": "chicago", "err_max_f": 2.0, "err_min_f": 1.0},
            {"city": "chicago", "err_max_f": -2.0, "err_min_f": 1.0},
            {"city": "chicago", "err_max_f": 0.0, "err_min_f": 1.0},
            {"city": "miami", "err_max_f": 5.0, "err_min_f": -1.0},
        ]
        s = calibration_stats(rows)
        self.assertEqual(s["chicago"]["n"], 3)
        self.assertEqual(s["chicago"]["bias_max_f"], 0.0)
        self.assertAlmostEqual(s["chicago"]["sd_max_f"], 1.63, places=2)  # sqrt(8/3)
        self.assertEqual(s["chicago"]["sd_min_f"], 0.0)
        self.assertIsNone(s["miami"]["sd_max_f"])  # n=1: too thin to quote sd


def _hourly():
    return [
        {"start_iso": "2026-12-24T00:00:00-06:00", "temperature_f": 20, "pop_pct": 0},
        {"start_iso": "2026-12-24T12:00:00-06:00", "temperature_f": 35, "pop_pct": 0},
        {"start_iso": "2026-12-25T00:00:00-06:00", "temperature_f": 22, "pop_pct": 0},
        {"start_iso": "2026-12-25T12:00:00-06:00", "temperature_f": 40, "pop_pct": 0},
        {"start_iso": "2026-12-26T12:00:00-06:00", "temperature_f": 33, "pop_pct": 0},
    ]


def _obs_rows():
    rows = []
    # Dec 24: 24 hourly obs, max 34 / min 18. Dec 25: 24 obs, max 38 / min 21.
    # Dec 26: only 3 obs (latest date -> incomplete, must be excluded).
    for h in range(24):
        rows.append({"timestamp_iso": f"2026-12-24T{h:02d}:00:00-06:00",
                     "temperature_f": 34.0 if h == 15 else (18.0 if h == 5 else 26.0)})
        rows.append({"timestamp_iso": f"2026-12-25T{h:02d}:00:00-06:00",
                     "temperature_f": 38.0 if h == 15 else (21.0 if h == 5 else 30.0)})
    for h in (6, 12, 18):
        rows.append({"timestamp_iso": f"2026-12-26T{h:02d}:00:00-06:00", "temperature_f": 33.0})
    return rows


class TestCalibrationJoin(unittest.TestCase):
    def test_completed_dates_only_and_dedupe(self):
        q = MarketQuote(ticker="HIGHCHI-26DEC26-T32",
                        title="Will Chicago high temperature be above 32° on Dec 26?",
                        category="Weather", series_ticker="HIGHCHI",
                        yes_bid=0.40, yes_ask=0.44)
        seen_stations = []
        def fake_obs(station):
            seen_stations.append(station)
            return (_obs_rows(), _prov())
        fetch = lambda lat, lon: (_hourly(), _prov())
        with tempfile.TemporaryDirectory() as d:
            base = Path(d) / "weather"
            snap = base / "snapshots"
            s1 = track_weather([q], {}, snap, fetch_fn=fetch, obs_fn=fake_obs)
            self.assertEqual(seen_stations, ["KMDW"])
            self.assertEqual(s1["calibration_rows_added"], 2)  # Dec24 + Dec25; Dec26 excluded
            rows = [json.loads(x) for x in
                    (base / "calibration.jsonl").read_text(encoding="utf-8").strip().splitlines()]
            by_date = {r["local_date"]: r for r in rows}
            self.assertEqual(set(by_date), {"2026-12-24", "2026-12-25"})
            self.assertEqual(by_date["2026-12-24"]["err_max_f"], 1.0)   # fc35 - obs34
            self.assertEqual(by_date["2026-12-24"]["err_min_f"], 2.0)   # fc20 - obs18
            self.assertEqual(by_date["2026-12-25"]["err_max_f"], 2.0)   # fc40 - obs38
            self.assertEqual(by_date["2026-12-25"]["err_min_f"], 1.0)   # fc22 - obs21
            s2 = track_weather([q], {}, snap, fetch_fn=fetch, obs_fn=fake_obs)
            self.assertEqual(s2["calibration_rows_added"], 0)  # deduped by (city, date)


if __name__ == "__main__":
    unittest.main()

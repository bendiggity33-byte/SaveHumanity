"""Turn 9: forecast day-max/min aggregates, persisted outcomes, OOS variant
diagnosis (all-rows vs latest-per-market vs daily-extreme recomputation)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from savehumanity.collectors.provenance import Provenance
from savehumanity.engine.weather_live import _day_aggregates, track_weather
from savehumanity.engine.weather_strategy import diagnose_oos
from savehumanity.models import MarketQuote


def _prov():
    return Provenance(source_url="https://api.weather.gov/gridpoints/LOT/1,1/forecast/hourly",
                      retrieved_at="2026-12-26T00:00:00Z", sha256="x", http_status=200, official=True)


class TestDayAggregates(unittest.TestCase):
    def test_local_day_max_min(self):
        hourly = [
            {"start_iso": "2026-12-26T06:00:00Z", "temperature_f": 30},
            {"start_iso": "2026-12-26T12:00:00Z", "temperature_f": 38},
            {"start_iso": "2026-12-26T18:00:00Z", "temperature_f": 35},
            {"start_iso": "2026-12-27T12:00:00Z", "temperature_f": 99},  # next day: excluded
        ]
        self.assertEqual(_day_aggregates(hourly, "2026-12-26T18:00:00Z"), (38.0, 30.0))
        self.assertEqual(_day_aggregates(hourly, "2026-12-27T12:00:00Z"), (99.0, 99.0))
        self.assertEqual(_day_aggregates(hourly, None), (None, None))


class TestDiagnoseOos(unittest.TestCase):
    def _rows(self):
        # Market A: interval 50-51. Tracked hourpoint prob ~0 (forecast_f=40 at
        # the expiry hour) but the forecast DAY MAX was 50.5 (prob 0.114).
        a1 = {"ticker": "A", "kind": "interval", "lo_f": 50.0, "hi_f": 51.0,
              "forecast_f": 40.0, "forecast_day_max_f": 50.5, "forecast_day_min_f": 39.0,
              "prob_model": 0.001, "price_mid": 0.10,
              "ts_iso": "2026-12-26T00:00:00Z", "valid_iso": "2026-12-26T18:00:00Z"}
        a2 = dict(a1, ts_iso="2026-12-26T06:00:00Z")  # repeat tracking of same market
        b = {"ticker": "B", "kind": "threshold", "threshold_f": 32.0, "threshold_above": True,
             "forecast_f": 38.0, "forecast_day_max_f": 39.0, "forecast_day_min_f": 30.0,
             "prob_model": 0.957, "price_mid": 0.90,
             "ts_iso": "2026-12-26T00:00:00Z", "valid_iso": "2026-12-26T18:00:00Z"}
        return [a1, a2, b]

    def test_variants(self):
        d = diagnose_oos(self._rows(), {"A": "yes", "B": "yes"})
        self.assertEqual(d["all_rows"]["n"], 3)
        self.assertEqual(d["latest_per_market"]["n"], 2)
        self.assertEqual(d["daymax_latest"]["n"], 2)
        # Daily-extreme recomputation massively improves market A (0.001 -> 0.114 vs outcome yes).
        self.assertLess(d["daymax_latest"]["model_logloss"], d["latest_per_market"]["model_logloss"])
        self.assertIn("interval", d["by_direction"])
        self.assertIn("above", d["by_direction"])

    def test_empty(self):
        d = diagnose_oos([], {})
        self.assertEqual(d["all_rows"]["n"], 0)
        self.assertIsNone(d["all_rows"]["model_logloss"])


class TestOutcomePersistence(unittest.TestCase):
    def _market(self, **kw):
        base = dict(ticker="HIGHCHI-26DEC26-T32",
                    title="Will Chicago high temperature be above 32° on Dec 26?",
                    category="Weather", series_ticker="HIGHCHI",
                    yes_bid=0.40, yes_ask=0.44)
        base.update(kw)
        return MarketQuote(**base)

    def _hourly(self):
        return [
            {"start_iso": "2026-12-26T06:00:00Z", "temperature_f": 30, "pop_pct": 10},
            {"start_iso": "2026-12-26T12:00:00Z", "temperature_f": 38, "pop_pct": 10},
            {"start_iso": "2026-12-26T18:00:00Z", "temperature_f": 35, "pop_pct": 10},
        ]

    def test_outcomes_persisted_once_and_day_fields_present(self):
        fetch = lambda lat, lon: (self._hourly(), _prov())
        with tempfile.TemporaryDirectory() as d:
            base = Path(d) / "weather"
            snap = base / "snapshots"
            q = self._market()
            s1 = track_weather([q], {}, snap, fetch_fn=fetch)
            self.assertEqual(s1["outcomes_total"], 0)
            prob_row = json.loads((base / "model_probs.jsonl").read_text(encoding="utf-8").strip())
            self.assertEqual(prob_row["forecast_day_max_f"], 38.0)
            self.assertEqual(prob_row["forecast_day_min_f"], 30.0)
            settled = self._market(result="yes", status="settled")
            s2 = track_weather([], {}, snap, fetch_fn=fetch, outcome_markets=[settled])
            self.assertEqual(s2["outcomes_total"], 1)
            s3 = track_weather([], {}, snap, fetch_fn=fetch, outcome_markets=[settled])
            self.assertEqual(s3["outcomes_total"], 1)  # deduped, not re-appended
            lines = (base / "outcomes.jsonl").read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(len(lines), 1)
            self.assertEqual(json.loads(lines[0])["result"], "yes")


if __name__ == "__main__":
    unittest.main()

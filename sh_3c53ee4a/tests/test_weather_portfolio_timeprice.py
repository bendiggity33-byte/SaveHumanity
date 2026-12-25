import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from savehumanity.engine.portfolio import summarize_store
from savehumanity.engine.timeprice import analyze_series, build_timeprice_report
from savehumanity.engine.weather_strategy import (half_reaction_minutes, measure_lags,
                                                  prob_threshold_cross, revision_events)
from savehumanity.store import Store


class TestWeather(unittest.TestCase):
    def test_threshold_prob_monotone(self):
        self.assertGreater(prob_threshold_cross(70, 60), prob_threshold_cross(55, 60))
        self.assertAlmostEqual(prob_threshold_cross(60, 60), 0.5, places=6)

    def test_revision_events_shift(self):
        old = [{"start_iso": "2026-12-26T18:00:00Z", "temperature_f": 68}]
        new = [{"start_iso": "2026-12-26T18:00:00Z", "temperature_f": 74}]
        evs = revision_events(old, new, threshold_value=70)
        self.assertEqual(len(evs), 1)
        self.assertGreater(evs[0].shift, 0.1)

    def test_half_reaction_and_lag_median(self):
        t0 = 1766700000
        ticks = [{"ts_epoch_s": t0 - 60, "price_usd": 0.40},
                 {"ts_epoch_s": t0 + 600, "price_usd": 0.45},    # halfway at +10min
                 {"ts_epoch_s": t0 + 1800, "price_usd": 0.50}]
        lag = half_reaction_minutes(ticks, t0, pre_price=0.40, post_price=0.50)
        self.assertEqual(lag, 10.0)
        res = measure_lags([{"event_epoch_s": t0, "old_prob": 0.4, "new_prob": 0.5}], ticks)
        self.assertEqual(res["n_with_lag"], 1)
        self.assertEqual(res["median_half_reaction_minutes"], 10.0)

    def test_no_reaction_returns_none(self):
        t0 = 1766700000
        ticks = [{"ts_epoch_s": t0 + 3600, "price_usd": 0.41}]
        self.assertIsNone(half_reaction_minutes(ticks, t0, pre_price=0.40, post_price=0.50, max_minutes=30))


class TestPortfolioAndTimePrice(unittest.TestCase):
    def test_store_exposure_units(self):
        with tempfile.TemporaryDirectory() as d:
            st = Store(Path(d) / "p.db")
            st.record_order("id1", "KX1", "yes", 0.50, 20, "placed", "{}", "2026-12-25T00:00:00Z")
            st.record_order("id2", "KX2", "yes", 0.25, 40, "placed", "{}", "2026-12-25T00:00:00Z")
            s = summarize_store(st, unit_usd=100.0)
            self.assertEqual(s["recorded_orders"], 2)
            self.assertAlmostEqual(s["total_notional_usd"], 20.0)
            self.assertAlmostEqual(s["total_units_exposure"], 0.2)
            st.close()

    def test_timeprice_series(self):
        ticks = [{"ts_epoch_s": 1000 + i * 3600, "price_usd": 0.40 + i * 0.01} for i in range(10)]
        a = analyze_series(ticks, expiry_epoch_s=1000 + 20 * 3600)
        self.assertEqual(a["n"], 10)
        self.assertGreater(a["corr_price_vs_time"], 0.9)
        self.assertLess(a["corr_price_vs_hours_to_expiry"], -0.9)
        md = build_timeprice_report({"KX1": ticks}, {"KX1": 1000 + 20 * 3600},
                                    generated_at="2026-12-25T00:00:00Z", data_label="TEST")
        self.assertIn("KX1", md)


if __name__ == "__main__":
    unittest.main()

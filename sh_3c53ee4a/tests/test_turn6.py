"""Turn 6: weather revision persistence, material lag events, model-prob
tracking + OOS scoring (the gate-G5 feeder for STRAT-WEATHER-REV)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from savehumanity.collectors.provenance import Provenance
from savehumanity.engine.weather_live import parse_interval, parse_threshold, track_weather
from savehumanity.engine.weather_strategy import prob_interval_cross, score_weather_probs
from savehumanity.models import MarketQuote


def _prov():
    return Provenance(source_url="https://api.weather.gov/gridpoints/LOT/1,1/forecast/hourly",
                      retrieved_at="2026-12-26T00:00:00Z", sha256="x", http_status=200, official=True)


def _market(**kw):
    base = dict(ticker="HIGHCHI-26DEC26-T32",
                title="Will Chicago high temperature be above 32° on Dec 26?",
                category="Weather", series_ticker="HIGHCHI",
                yes_bid=0.40, yes_ask=0.44)
    base.update(kw)
    return MarketQuote(**base)


def _hourly(temp):
    return [{"start_iso": "2026-12-26T18:00:00Z", "temperature_f": temp, "pop_pct": 10}]


class TestScoreWeatherProbs(unittest.TestCase):
    def test_known_values(self):
        s = score_weather_probs([(0.9, 0.5, True), (0.1, 0.5, False)])
        self.assertEqual(s["n"], 2)
        self.assertAlmostEqual(s["model_logloss"], 0.1054, places=3)   # -ln(0.9)
        self.assertAlmostEqual(s["market_logloss"], 0.6931, places=3)  # ln(2)
        self.assertLess(s["model_logloss"], s["market_logloss"])

    def test_empty(self):
        self.assertEqual(score_weather_probs([])["n"], 0)


class TestWeatherPersistence(unittest.TestCase):
    def _run_series(self, snap, q, temps):
        """Run track_weather once per temp in `temps`; returns summaries."""
        state = {"i": 0}
        def fake_fetch(lat, lon):
            t = temps[state["i"]]
            state["i"] += 1
            return (_hourly(t), _prov())
        out = []
        for _ in temps:
            out.append(track_weather([q], {}, snap, fetch_fn=fake_fetch))
        return out

    def test_revision_log_and_material_events(self):
        q = _market()
        with tempfile.TemporaryDirectory() as d:
            base = Path(d) / "weather"
            snap = base / "snapshots"
            s1, s2 = self._run_series(snap, q, [30, 38])
            self.assertEqual(s1["material_revision_events"], 0)  # no prev issue yet
            self.assertGreaterEqual(s2["material_revision_events"], 1)
            rev_lines = (base / "revisions.jsonl").read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(len(rev_lines), 1)
            self.assertEqual(json.loads(rev_lines[0])["diffs"][0]["temp_revision_f"], 8)
            ev_rows = [json.loads(x) for x in
                       (base / "revision_events.jsonl").read_text(encoding="utf-8").strip().splitlines()]
            self.assertTrue(ev_rows)
            self.assertTrue(all(abs(r["shift"]) >= 0.08 for r in ev_rows))
            self.assertTrue(all(r["ticker"] == q.ticker for r in ev_rows))
            prob_rows = [json.loads(x) for x in
                         (base / "model_probs.jsonl").read_text(encoding="utf-8").strip().splitlines()]
            self.assertEqual(len(prob_rows), 2)  # one per run
            self.assertTrue(all(0.0 < r["prob_model"] < 1.0 for r in prob_rows))
            self.assertEqual(s2["model_probs_total"], 2)

    def test_lag_measured_once_window_elapsed(self):
        q = _market()
        with tempfile.TemporaryDirectory() as d:
            base = Path(d) / "weather"
            snap = base / "snapshots"
            self._run_series(snap, q, [30, 38])
            ev = json.loads((base / "revision_events.jsonl").read_text(encoding="utf-8").splitlines()[0])
            e0 = int(ev["event_epoch_s"])
            ticks = [{"ts_epoch_s": e0 - 60, "price_usd": 0.42},
                     {"ts_epoch_s": e0 + 1800, "price_usd": 0.70},   # past halfway -> 30 min
                     {"ts_epoch_s": e0 + 20000, "price_usd": 0.85}]  # 6h-post reference level
            # Third run: unchanged forecast (no new revision), ticks now span window.
            s3 = track_weather([q], {q.ticker: ticks}, snap,
                               fetch_fn=lambda lat, lon: (_hourly(38), _prov()))
            self.assertEqual(s3["material_revision_events"], 0)
            self.assertEqual(len(s3["lag_events"]), 1)
            lag = s3["lag_events"][0]
            self.assertEqual(lag["measured"], 1)
            self.assertEqual(lag["median_half_reaction_minutes"], 30.0)

    def test_oos_scoring_joins_resolved_outcomes(self):
        q = _market()
        with tempfile.TemporaryDirectory() as d:
            base = Path(d) / "weather"
            snap = base / "snapshots"
            self._run_series(snap, q, [30, 38])
            q.result = "yes"  # market now shows resolved in the scan
            s3 = track_weather([q], {}, snap,
                               fetch_fn=lambda lat, lon: (_hourly(38), _prov()))
            oos = s3["oos_weather"]
            self.assertEqual(oos["n"], 3)  # 2 prior rows + this run's row, all resolved yes
            self.assertIn("model_logloss", oos)

    def test_no_threshold_market_skipped_honestly(self):
        q = _market(ticker="RAINCHI-26DEC26",
                    title="Will Chicago see rain on Dec 26?")
        with tempfile.TemporaryDirectory() as d:
            base = Path(d) / "weather"
            snap = base / "snapshots"
            s = track_weather([q], {}, snap,
                              fetch_fn=lambda lat, lon: (_hourly(38), _prov()))
            self.assertEqual(s["probs_skipped_no_threshold"], 1)
            self.assertEqual(s["model_probs_tracked"], 0)
            self.assertFalse((base / "model_probs.jsonl").exists())


class TestThresholdParsing(unittest.TestCase):
    def test_directions(self):
        self.assertEqual(parse_threshold("Will Chicago be above 32°?"), (32.0, True))
        self.assertEqual(parse_threshold("32° or above"), (32.0, True))
        self.assertEqual(parse_threshold("Will Chicago be below 32°?"), (32.0, False))
        self.assertEqual(parse_threshold("32° or below"), (32.0, False))
        self.assertEqual(parse_threshold("at least 85 degrees"), (85.0, True))
        self.assertEqual(parse_threshold("under 40 degrees"), (40.0, False))

    def test_ranges_refused(self):
        self.assertIsNone(parse_threshold("Between 30° and 32°"))
        self.assertIsNone(parse_threshold("Will Chicago see rain on Dec 26?"))

    def test_below_market_tracks_with_direction(self):
        q = _market(ticker="LOWCHI-26DEC26-T32",
                    title="Will Chicago low temperature be below 32° on Dec 26?",
                    subtitle="")
        with tempfile.TemporaryDirectory() as d:
            base = Path(d) / "weather"
            snap = base / "snapshots"
            state = {"i": 0}
            def fake_fetch(lat, lon):
                t = [30, 38][state["i"]]
                state["i"] += 1
                return (_hourly(t), _prov())
            track_weather([q], {}, snap, fetch_fn=fake_fetch)
            s2 = track_weather([q], {}, snap, fetch_fn=fake_fetch)
            self.assertGreaterEqual(s2["material_revision_events"], 1)
            ev = json.loads((base / "revision_events.jsonl").read_text(encoding="utf-8").splitlines()[0])
            self.assertFalse(ev["threshold_above"])
            self.assertLess(ev["shift"], 0)  # warming forecast -> below-prob falls
            probs = [json.loads(x) for x in
                     (base / "model_probs.jsonl").read_text(encoding="utf-8").strip().splitlines()]
            self.assertFalse(probs[0]["threshold_above"])
            self.assertGreater(probs[0]["prob_model"], probs[1]["prob_model"])


class TestIntervalMarkets(unittest.TestCase):
    def test_parse_interval(self):
        self.assertEqual(parse_interval("50° to 51°"), (50.0, 51.0))
        self.assertEqual(parse_interval("50°-51°"), (50.0, 51.0))
        self.assertIsNone(parse_interval("52° or above"))
        self.assertIsNone(parse_interval("51° to 50°"))  # lo>=hi refused
        self.assertIsNone(parse_interval("no numbers here"))

    def test_prob_interval_value(self):
        # f=50.5, sd=3.5: Phi(0.143)-Phi(-0.143) ~= 0.1136
        self.assertAlmostEqual(prob_interval_cross(50.5, 50, 51), 0.1136, places=3)

    def test_interval_market_tracks_and_revises(self):
        q = _market(ticker="KXHIGHNY-26DEC26-B50.5",
                    title="Will New York City high temperature be in the 50s on Dec 26?",
                    subtitle="50° to 51°")
        with tempfile.TemporaryDirectory() as d:
            base = Path(d) / "weather"
            snap = base / "snapshots"
            state = {"i": 0}
            def fake_fetch(lat, lon):
                t = [44, 50.5][state["i"]]
                state["i"] += 1
                return ([{"start_iso": "2026-12-26T18:00:00Z", "temperature_f": t,
                          "pop_pct": 0}], _prov())
            s1 = track_weather([q], {}, snap, fetch_fn=fake_fetch)
            self.assertEqual(s1["model_probs_tracked"], 1)
            s2 = track_weather([q], {}, snap, fetch_fn=fake_fetch)
            self.assertGreaterEqual(s2["material_revision_events"], 1)
            ev = json.loads((base / "revision_events.jsonl").read_text(encoding="utf-8").splitlines()[0])
            self.assertEqual(ev["kind"], "interval")
            self.assertEqual((ev["lo_f"], ev["hi_f"]), (50.0, 51.0))
            probs = [json.loads(x) for x in
                     (base / "model_probs.jsonl").read_text(encoding="utf-8").strip().splitlines()]
            self.assertEqual(probs[1]["kind"], "interval")
            self.assertGreater(probs[1]["prob_model"], probs[0]["prob_model"])


if __name__ == "__main__":
    unittest.main()

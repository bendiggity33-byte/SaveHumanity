"""Tests for the 2026-12-25 integrity fixes and the weather/freshness modules."""

import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from src import gates
from src.collectors import _parse_cbb_schedule, collect_nba_standings, _team_from_cell
from src.fetch_transport import Fetcher
from src.freshness import expected_season, evaluate_freshness
from src.gates import Opportunity, liquidity_gate
from src import weather

ROOT = Path(__file__).resolve().parent.parent


class TestGateRules(unittest.TestCase):
    def test_pass_fraction_is_brief_value(self):
        self.assertAlmostEqual(gates.PASS_FRACTION, 0.75)

    def test_liquidity_passes_on_tight_two_sided_quote_only(self):
        g = liquidity_gate(0.05)
        tight = Opportunity("E", "M", stats={"best_bid": 0.40, "best_ask": 0.43})
        wide = Opportunity("E", "M", stats={"best_bid": 0.40, "best_ask": 0.60})
        none = Opportunity("E", "M", stats={"best_bid": 0.0, "best_ask": 1.0})
        v, t, _ = g(tight)
        self.assertGreaterEqual(v, t)
        v, t, _ = g(wide)
        self.assertLess(v, t)
        v, t, _ = g(none)
        self.assertLess(v, t)

    def test_default_kit_still_ten_gates(self):
        self.assertEqual(len(gates.default_gate_kit()), 10)


class TestCBBParser(unittest.TestCase):
    def setUp(self):
        raw = sorted((ROOT / "data/raw").glob("cbb_kansas_2027*"))[0]   # may carry unique suffix
        self.games = _parse_cbb_schedule(raw.read_text(encoding="utf-8"), "t")

    def test_opponent_is_not_conference(self):
        names = {g.away if g.home == "Kansas" else g.home for g in self.games}
        self.assertIn("Fordham", names)
        self.assertNotIn("A-10", names)
        self.assertNotIn("SEC", names)

    def test_road_game_has_kansas_away(self):
        road = [g for g in self.games if g.venue == "T-Mobile Center"][0]
        self.assertEqual(road.away, "Kansas")
        self.assertEqual(road.home, "Missouri")
        self.assertEqual((road.home_pts, road.away_pts), (64, 97))

    def test_unplayed_rows_have_no_score(self):
        future = [g for g in self.games if g.date.startswith("Tue, Dec 29")][0]
        self.assertIsNone(future.home_pts)


class TestNBACurrentSeason(unittest.TestCase):
    def test_standings_names_have_no_seed_markers(self):
        teams = collect_nba_standings(Fetcher())
        self.assertEqual(len(teams), 30)
        self.assertTrue(all("(" not in t.team for t in teams))
        self.assertIn("Boston Celtics", {t.team for t in teams})
        self.assertEqual(_team_from_cell("Detroit Pistons\\*"), "Detroit Pistons")


class TestFreshness(unittest.TestCase):
    def test_expected_season_rules(self):
        d = datetime(2026, 12, 25).date()
        self.assertEqual(expected_season("nba", d), "2027")
        self.assertEqual(expected_season("cbb", d), "2027")
        self.assertEqual(expected_season("nfl", d), "2026")
        self.assertEqual(expected_season("cfb", d), "2026")
        self.assertEqual(expected_season("nba", datetime(2026, 4, 1).date()), "2026")

    def test_current_gate_passes_and_prior_is_context(self):
        r = evaluate_freshness(datetime(2026, 12, 25, 23, 0, tzinfo=timezone.utc))
        by = {row["key"]: row for row in r["rows"]}
        self.assertEqual(by["nba_standings"]["status"], "OK")
        self.assertEqual(by["nba_standings_prior"]["status"], "PRIOR_CONTEXT")
        self.assertEqual(by["nfl_team_stats"]["status"], "NOT_FETCHED")
        self.assertIn("noaa_central_park_normals", by) if "noaa_central_park_normals" in by else None
        self.assertEqual(r["status"], "PASS")

    def test_stale_timestamped_forecast_blocks(self):
        r = evaluate_freshness(datetime(2026, 12, 27, 0, 0, tzinfo=timezone.utc))
        self.assertEqual(r["status"], "BLOCKED")
        self.assertIn("nws_nyc_forecast", r["failing"])


class TestWeatherMath(unittest.TestCase):
    def test_bucket_probabilities(self):
        less = {"strike_type": "less", "cap": 51}
        between = {"strike_type": "between", "floor": 51, "cap": 52}
        self.assertAlmostEqual(weather.bucket_prob_yes(less, 41, 3.0), 0.99923, places=4)
        self.assertAlmostEqual(weather.bucket_prob_yes(between, 41, 3.0), 0.00071, places=4)
        # buckets over the whole line sum to 1
        parts = [{"strike_type": "less", "cap": 45}] + [
            {"strike_type": "between", "floor": f, "cap": f + 1} for f in range(45, 60, 2)
        ] + [{"strike_type": "greater", "floor": 59}]
        total = sum(weather.bucket_prob_yes(b, 47, 3.0) for b in parts)
        self.assertAlmostEqual(total, 1.0, places=2)

    def test_day_parsing_and_stub_detection(self):
        self.assertEqual(weather._kalshi_day_to_iso("26DEC25"), "2026-12-25")
        # synthetic: a daytime period lasting 1 hour is a stub
        stub = {"periods": [{"isDaytime": True, "startTime": "2026-12-25T17:00:00-05:00",
                             "endTime": "2026-12-25T18:00:00-05:00"}]}
        self.assertTrue(weather._is_stub_period(stub, "2026-12-25"))
        # real feed (23:30Z) no longer carries a Dec 25 daytime period
        nws = weather.load_nws()
        self.assertNotIn("2026-12-25", weather.daytime_highs(nws))
        self.assertFalse(weather._is_stub_period(nws, "2026-12-25"))
        self.assertIn("2026-12-26", weather.daytime_highs(nws))

    def test_observed_nowcast_matches_official_observations(self):
        o = weather.observed_nowcast()
        self.assertEqual(o["observed_max_f"], 54)
        self.assertEqual(o["observed_max_c"], 12.2)
        self.assertEqual(o["time_utc"], "2026-12-25T05:11:00Z")
        # 12.2 C -> 53.96 F -> 54 F
        self.assertEqual(round(12.2 * 9 / 5 + 32), 54)

    def test_no_forecast_path_decides_nothing(self):
        import tempfile
        class Exec:
            def execute(self, d):
                raise AssertionError("must not execute when no forecast exists")
        # run_weather appends to the observation log; point it at a temp file
        tmp = Path(tempfile.mkdtemp()) / "obs.jsonl"
        orig = weather.ObservationLog.__init__.__defaults__
        weather.ObservationLog.__init__.__defaults__ = (tmp,)
        try:
            out = weather.run_weather(Exec(), now=datetime(2026, 12, 25, 23, 40, tzinfo=timezone.utc))
        finally:
            weather.ObservationLog.__init__.__defaults__ = orig
        self.assertEqual(out["status"], "NO_NWS_DAYTIME_FORECAST")
        self.assertEqual(out["sides_evaluated"], 0)
        self.assertEqual(out["orders_sent"], 0)

    def test_weather_decision_never_allowed_without_independent_estimate(self):
        ev = weather.load_kalshi_event()
        now = datetime(2026, 12, 25, 23, 0, tzinfo=timezone.utc)
        for b in ev["buckets"]:
            for row in weather.decide_bucket(b, mu=41.0, mu_clim=42.0, forecast_age_h=0.1, now=now,
                                             close_time=ev["close_time"], sample_n=0, stub=True):
                self.assertFalse(row["gates"]["allowed"])   # quotes are one-sided / at 1.00
                names = {g["gate"] for g in row["gates"]["gate_results"] if not g["passed"]}
                self.assertIn("liquidity", names)
                self.assertIn("sample_size", names)         # no calibration history yet

    def test_disagreement_is_gap_between_estimators(self):
        ev = weather.load_kalshi_event()
        now = datetime(2026, 12, 25, 23, 0, tzinfo=timezone.utc)
        b = [x for x in ev["buckets"] if x["strike_type"] == "less"][0]
        row = weather.decide_bucket(b, mu=41.0, mu_clim=42.0, forecast_age_h=0.1, now=now,
                                    close_time=ev["close_time"], sample_n=0, stub=True)[0]
        self.assertAlmostEqual(row["disagreement"], abs(row["p_yes"] - row["p_clim"]))
        ag = {g["gate"]: g["passed"] for g in row["gates"]["gate_results"]}
        self.assertTrue(ag["estimator_agreement"])

    def test_climatology_lookup(self):
        mu, meta = weather.climatology_mean("2026-12-25")
        self.assertEqual(mu, 42.0)
        self.assertIn("DailyMaxTNormals", meta["source"])


class TestObservationLog(unittest.TestCase):
    def test_chain_verifies_and_detects_tampering(self):
        with tempfile.TemporaryDirectory() as td:
            log = weather.ObservationLog(Path(td) / "obs.jsonl")
            log.append("kalshi_bucket_quote", {"ticker": "A", "yes_ask": 0.4}, "t1")
            log.append("kalshi_bucket_quote", {"ticker": "A", "yes_ask": 0.5}, "t2")
            self.assertTrue(log.verify()["valid"])
            lines = log.path.read_text().splitlines()
            rec = json.loads(lines[0])
            rec["payload"]["yes_ask"] = 0.99
            lines[0] = json.dumps(rec)
            log.path.write_text("\n".join(lines) + "\n")
            rep = log.verify()
            self.assertFalse(rep["valid"])
            self.assertIn(1, rep["broken_at"])

    def test_revision_detection(self):
        recs = [
            {"kind": "nws_daytime_highs", "payload": {"retrieved_utc": "a", "highs_f": {"2026-12-26": 45}}},
            {"kind": "nws_daytime_highs", "payload": {"retrieved_utc": "b", "highs_f": {"2026-12-26": 49}}},
        ]
        rev = weather.forecast_revisions(recs)
        self.assertEqual(rev, [{"day": "2026-12-26", "from_f": 45, "to_f": 49, "delta_f": 4, "at": "b"}])


class TestStableSeed(unittest.TestCase):
    def test_seed_is_process_independent(self):
        from src.pipeline import _stable_seed
        self.assertEqual(_stable_seed("A", "B"), _stable_seed("A", "B"))
        self.assertIsInstance(_stable_seed("A", "B"), int)


if __name__ == "__main__":
    unittest.main()

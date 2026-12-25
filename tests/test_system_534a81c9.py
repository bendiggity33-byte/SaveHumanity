"""Unit tests (stdlib unittest — no pytest needed).

Run: python3 -m unittest discover -s tests -v
"""
import hashlib
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from savehumanity_534a81c9 import collectors, sample_data
from savehumanity_534a81c9.config import KalshiConfig, RiskConfig, assert_demo_url
from savehumanity_534a81c9.gates import evaluate_gates, fee_estimate
from savehumanity_534a81c9.kalshi_client import KalshiDemoClient
from savehumanity_534a81c9.ledger import Ledger, deterministic_client_order_id
from savehumanity_534a81c9.models import (LeagueContext, TeamSeason, luck_z_scores,
                                 log_loss, pinned_home_court_points,
                                 price_parlay_copula, simulate_game)
from savehumanity_534a81c9.signing import load_private_key, sign_message
from savehumanity_534a81c9.simulator import (prop_clear_rate, redistributed_minutes,
                                     simulate_player_prop)
from savehumanity_534a81c9.strategies import (build_daily_parlays, confidence_units,
                                     contracts_for_units, freeze_preregistrations,
                                     DEFAULT_STRATEGIES)
from savehumanity_534a81c9.tracking import detect_jumps, price_time_statistics
from savehumanity_534a81c9.unique_names import uid_for, unique_name, sanitise
from savehumanity_534a81c9.weather import forecast_revision_series, ForecastPoint, revision_deltas


def bb(name, pf, pa):
    return TeamSeason(name=name, games=40, points_for_per_game=pf,
                      points_against_per_game=pa, p_two_pt_make=0.36,
                      p_three_pt_make=0.13, p_free_throw_trip_pts=0.18,
                      possessions_per_game=100.0)


LEAGUE = LeagueContext(112.0, 12.0, 0.60, "test")


class TestSigning(unittest.TestCase):
    def test_ed25519_roundtrip(self):
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric import ed25519
        key = ed25519.Ed25519PrivateKey.generate()
        pem = key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption()).decode()
        loaded = load_private_key(pem)
        sig = sign_message(loaded, "1700000000000", "GET", "/trade-api/v2/portfolio/balance")
        self.assertTrue(sig)
        # Ed25519 is deterministic: same input -> same signature
        self.assertEqual(sig, sign_message(loaded, "1700000000000", "GET",
                                           "/trade-api/v2/portfolio/balance"))

    def test_demo_host_enforcement(self):
        assert_demo_url("https://external-api.demo.kalshi.co/trade-api/v2/markets")
        assert_demo_url("wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2")
        assert_demo_url("/portfolio/balance")
        with self.assertRaises(ValueError):
            assert_demo_url("https://api.elections.kalshi.com/trade-api/v2/markets")
        with self.assertRaises(ValueError):
            assert_demo_url("https://external-api.kalshi.com/trade-api/v2/markets")
        with self.assertRaises(ValueError):
            assert_demo_url("https://example.com/trade-api/v2/markets")


class TestModels(unittest.TestCase):
    def test_pinned_home_court_monotonic(self):
        h60 = pinned_home_court_points(12.0, 0.60)
        h55 = pinned_home_court_points(12.0, 0.55)
        self.assertGreater(h60, h55)
        self.assertAlmostEqual(h60, 12.0 * 0.2533, places=2)

    def test_stronger_home_team_favoured(self):
        sim = simulate_game(bb("H", 121, 109), bb("A", 113, 111), LEAGUE, "NBA",
                            n_sims=800, seed=1)
        self.assertGreater(sim["p_home_a"], 0.5)
        self.assertGreater(sim["p_home_b"], 0.5)
        self.assertEqual(sim["disagreement"], abs(sim["p_home_a"] - sim["p_home_b"]))
        self.assertIn(sim["confidence_tier"],
                      ("HIGH_AGREEMENT", "MODERATE_AGREEMENT", "LOW_AGREEMENT",
                       "CONFLICTING_ESTIMATORS"))

    def test_equal_teams_home_edge_only(self):
        sim = simulate_game(bb("H", 112, 112), bb("A", 112, 112), LEAGUE, "NBA",
                            n_sims=800, seed=2)
        self.assertAlmostEqual(sim["p_home_a"], 0.60, delta=0.03)

    def test_luck_z(self):
        rows = []
        for i in range(10):  # home team keeps squeaking out wins vs margin
            rows.append({"home": "H", "away": "A", "home_score": 111, "away_score": 110})
        z = luck_z_scores(rows, LEAGUE)
        self.assertGreater(z["H"], 0)

    def test_logloss_and_copula(self):
        self.assertAlmostEqual(log_loss([0.9, 0.1], [1, 0]), 0.10536, places=3)
        zero = price_parlay_copula([0.7, 0.7], [[1, 0], [0, 1]], n_sims=6000, seed=3)
        self.assertAlmostEqual(zero["p_copula"], 0.49, delta=0.03)
        self.assertAlmostEqual(zero["p_naive_product"], 0.49, places=6)
        corr = price_parlay_copula([0.7, 0.7], [[1, 0.6], [0.6, 1]], n_sims=6000, seed=3)
        self.assertGreater(corr["p_copula"], corr["p_naive_product"])

    def test_football_sim(self):
        def fb(name, pf, pa):
            return TeamSeason(name=name, games=16, points_for_per_game=pf,
                              points_against_per_game=pa, drives_per_game=11.0,
                              p_td_per_drive=pf / 77 * 0.85, p_fg_per_drive=0.16)
        lg = LeagueContext(22.5, 13.5, 0.545, "t")
        sim = simulate_game(fb("H", 27, 20), fb("A", 20, 24), lg, "NFL", n_sims=800, seed=4)
        self.assertGreater(sim["p_home_a"], 0.5)


class TestGates(unittest.TestCase):
    def _ctx(self, **kw):
        now = datetime.now(timezone.utc)
        base = {
            "retrieved_at_iso": now.isoformat(), "provenance_ok": True,
            "edge": 0.08, "ev_per_contract": 0.05, "estimator_disagreement": 0.05,
            "luck_z_home": 0.5, "luck_z_away": -0.4, "injury_status_known": True,
            "rest_diff_days": 0, "travel_miles_diff": 100.0,
            "spread_dollars": 0.04, "open_interest": 100.0,
            "daily_risk_units_after": 2.0,
            "demo_only_confirmed": True, "duplicate_client_order_id": False,
        }
        base.update(kw)
        return base

    def test_all_pass(self):
        r = evaluate_gates(self._ctx())
        self.assertEqual(r["decision"], "TRADE")
        self.assertEqual(r["applicable_gates"], 10)
        self.assertEqual(r["passed_gates"], 10)

    def test_threshold_math(self):
        # Spec: >=75% of applicable gates. With 10 applicable: 8/10=0.8 passes, 7/10=0.7 fails.
        # 2 fails -> 8/10=0.8 passes threshold; 3 fails -> 7/10=0.7 fails threshold
        r2 = evaluate_gates(self._ctx(edge=0.0, ev_per_contract=-0.01))
        self.assertEqual(r2["pass_fraction"], 0.8)
        self.assertEqual(r2["decision"], "TRADE")
        r3 = evaluate_gates(self._ctx(edge=0.0, ev_per_contract=-0.01,
                                      estimator_disagreement=0.5))
        self.assertEqual(r3["pass_fraction"], 0.7)
        self.assertEqual(r3["decision"], "NO_TRADE")

    def test_g10_hard_blocks(self):
        r = evaluate_gates(self._ctx(daily_risk_units_after=999))
        self.assertEqual(r["decision"], "NO_TRADE")
        self.assertTrue(r["hard_block_g10"])

    def test_missing_inputs_are_na_not_pass(self):
        r = evaluate_gates({})
        self.assertEqual(r["applicable_gates"], 1)  # only G10 counts (FAIL by default)
        self.assertEqual(r["decision"], "NO_TRADE")

    def test_stale_data_fails_freshness(self):
        old = (datetime.now(timezone.utc) - timedelta(hours=100)).isoformat()
        r = evaluate_gates(self._ctx(retrieved_at_iso=old))
        g01 = [g for g in r["gates"] if g["gate_id"] == "G01"][0]
        self.assertEqual(g01["status"], "FAIL")

    def test_fee_estimate(self):
        self.assertAlmostEqual(fee_estimate(0.5, 100), 0.07 * 100 * 0.25, places=6)
        self.assertEqual(fee_estimate(0.0, 100), 0.0)


class TestLedgerAndStrategies(unittest.TestCase):
    def test_hash_chain_and_tamper_detection(self):
        with tempfile.TemporaryDirectory() as d:
            led = Ledger(Path(d))
            e1 = led.publish_pick({"event_label": "X", "side": "yes"})
            led.append("FINDING", {"note": "ok"})
            self.assertTrue(led.verify()["ok"])
            # tamper with the file
            lines = led.path.read_text().splitlines()
            obj = json.loads(lines[0])
            obj["payload"]["side"] = "no"
            lines[0] = json.dumps(obj, sort_keys=True)
            led.path.write_text("\n".join(lines) + "\n")
            led2 = Ledger(Path(d))
            self.assertFalse(led2.verify()["ok"])

    def test_deterministic_client_order_id(self):
        a = deterministic_client_order_id("S", "T", "buy_yes", "0.5000", "k1")
        b = deterministic_client_order_id("S", "T", "buy_yes", "0.5000", "k1")
        c = deterministic_client_order_id("S", "T", "buy_yes", "0.5000", "k2")
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)

    def test_prereg_freeze_and_immutability(self):
        with tempfile.TemporaryDirectory() as d:
            led = Ledger(Path(d) / "data")
            paths = freeze_preregistrations(DEFAULT_STRATEGIES, Path(d), ledger=led)
            self.assertEqual(len(paths), len(DEFAULT_STRATEGIES))
            for p in paths:
                body = json.loads(p.read_text())
                core = {k: v for k, v in body.items()
                        if k not in ("preregistration_sha256", "frozen_at")}
                expect = hashlib.sha256(json.dumps(core, sort_keys=True).encode()).hexdigest()
                self.assertEqual(body["preregistration_sha256"], expect)
            # second freeze is idempotent (same content)
            freeze_preregistrations(DEFAULT_STRATEGIES, Path(d), ledger=None)

    def test_unit_sizing_respects_caps(self):
        risk = RiskConfig()
        s = confidence_units(0.90, 0.50, 0.02, risk)
        self.assertLessEqual(s["units"], 2.0)
        self.assertGreater(s["units"], 0)
        c = contracts_for_units(s["units"], 10000.0, 0.5, risk)
        self.assertLessEqual(c["actual_risk_dollars"],
                             s["units"] * c["unit_dollars"] + 0.01)
        self.assertEqual(confidence_units(0.40, 0.60, 0.4, risk)["units"], 0.0)

    def test_9_of_10_parlay_builder(self):
        props = [{"player": "P1", "stat": "pts", "line": 20.5,
                  "last_n_values": [21, 22, 23, 24, 25, 26, 27, 28, 29, 30],
                  "sim_p_over": 0.8, "market_price": 0.6},
                 {"player": "P2", "stat": "pts", "line": 20.5,
                  "last_n_values": [21, 10, 22, 10, 23, 10, 24, 25, 26, 27],
                  "sim_p_over": 0.7, "market_price": 0.6}]
        out = build_daily_parlays(props)
        players = [l["player"] for l in out[0]["legs"]]
        self.assertIn("P1", players)
        self.assertNotIn("P2", players)  # 7/10 does not clear the 9/10 bar


class TestKalshiClientBodies(unittest.TestCase):
    def test_buy_no_maps_to_ask(self):
        body = KalshiDemoClient.build_order_body("T-1", "uuid-1", "buy_no", 0.40, 10)
        self.assertEqual(body["side"], "ask")
        self.assertEqual(body["price"], "0.6000")
        self.assertEqual(body["count"], "10")

    def test_buy_yes_maps_to_bid_and_dry_run_default(self):
        client = KalshiDemoClient(KalshiConfig(key_id="k", private_key_pem="x",
                                                live_demo=False))
        body = client.build_order_body("T-1", "uuid-2", "buy_yes", 0.55, 3)
        self.assertEqual(body["side"], "bid")
        resp = client.place_order(body)  # dry-run: must not hit network
        self.assertTrue(resp["dry_run"])


class TestCollectorsAndTracking(unittest.TestCase):
    def test_rest_and_b2b(self):
        sched = [{"date": "2026-12-24", "home_team": "A", "away_team": "B"},
                 {"date": "2026-12-25", "home_team": "B", "away_team": "A"},
                 {"date": "2026-12-22", "home_team": "A", "away_team": "C"}]
        r = collectors.compute_rest_and_travel(sched, {}, "A", "2026-12-25")
        self.assertTrue(r["back_to_back"])  # played 12-24 and 12-25

    def test_parse_espn_lines(self):
        # Mirrors the VERIFIED live ESPN schema (2026-12-25): entries under
        # children[*].standings, avgPointsFor/Against, games = wins+losses.
        standings = {"children": [
            {"standings": {"entries": [
                {"team": {"displayName": "Boston Celtics"},
                 "stats": [{"name": "wins", "value": 30}, {"name": "losses", "value": 10},
                           {"name": "avgPointsFor", "value": 121.0},
                           {"name": "avgPointsAgainst", "value": 109.0}]}]}},
            {"standings": {"entries": [
                {"team": {"displayName": "Denver Nuggets"},
                 "stats": [{"name": "wins", "value": 28}, {"name": "losses", "value": 12},
                           {"name": "avgPointsFor", "value": 118.0},
                           {"name": "avgPointsAgainst", "value": 110.0}]}]}}]}
        lines = collectors.parse_espn_team_lines(standings, "NBA")
        self.assertEqual(lines["Boston Celtics"]["pf"], 121.0)
        self.assertEqual(lines["Boston Celtics"]["games"], 40)
        self.assertIn("Denver Nuggets", lines)  # second conference not dropped

    def test_jump_detection(self):
        s = [{"ts_s": 1000, "ts": "t", "price": 0.50, "ticker": "X"},
             {"ts_s": 1100, "ts": "t", "price": 0.55, "ticker": "X"},
             {"ts_s": 1150, "ts": "t", "price": 0.68, "ticker": "X"}]
        jumps = detect_jumps(s)
        self.assertEqual(len(jumps), 1)
        self.assertEqual(jumps[0]["direction"], "UP")
        stats = price_time_statistics(s)
        self.assertEqual(stats["ticks"], 3)

    def test_results_feed_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "feed.csv"
            rows = sample_data.sample_results()
            n = collectors.append_results_feed(rows, p)
            self.assertEqual(n, len(rows))
            self.assertEqual(collectors.append_results_feed(rows, p), 0)  # dedupe
            back = collectors.read_results_feed(p)
            self.assertEqual(len(back), len(rows))
            self.assertIn("home_score", back[0])

    def test_injury_diff_heuristic(self):
        old = "John Doe - Questionable Jane Roe - Probable"
        new = "John Doe - Out Jane Roe - Probable"
        d = collectors.diff_injury_reports(old, new)
        self.assertEqual(d["status_changes"][0]["to"], "Out")


class TestSimulatorAndWeather(unittest.TestCase):
    def test_prop_sim_and_redistribution(self):
        from savehumanity_534a81c9.simulator import PlayerSeasonLine
        p = PlayerSeasonLine(name="P", team="T", minutes_per_game=30,
                             pts_per_game=24.0, reb_per_game=6.0, ast_per_game=5.0)
        out = simulate_player_prop(p, "pts", 24.5, n_sims=600, seed=5)
        self.assertTrue(0.2 < out["p_over"] < 0.8)
        roster = [p, PlayerSeasonLine(name="Q", team="T", minutes_per_game=20, pts_per_game=10)]
        red = redistributed_minutes(roster, p, 1.0)
        self.assertAlmostEqual(sum(red.values()), 30.0, places=3)
        self.assertEqual(prop_clear_rate([30, 10, 26], 24.5)["clears"], 2)

    def test_weather_revisions(self):
        iss1 = [ForecastPoint("2026-12-24T00:00:00Z", "2026-12-25T18:00:00Z", 45.0)]
        iss2 = [ForecastPoint("2026-12-24T12:00:00Z", "2026-12-25T18:00:00Z", 47.0)]
        revs = forecast_revision_series([iss1, iss2], "2026-12-25T18:00:00Z")
        deltas = revision_deltas(revs)
        self.assertEqual(deltas[0]["delta_f"], 2.0)


class TestLiveQuoteMatching(unittest.TestCase):
    def test_away_market_price_semantics(self):
        # Matched market is the AWAY team's (suffix -OKC): its YES mid is
        # P(away)=0.385, so p_home=0.615 and price_dollars=0.385 (the matched
        # YES price) — NO-side sizing must use side price 0.385, not 0.615.
        from savehumanity_534a81c9.pipeline import _kalshi_game_quote
        cache = {"KXNBAGAME": [{
            "ticker": "KXNBAGAME-26DEC26OKCMIN-OKC",
            "event_ticker": "KXNBAGAME-26DEC26OKCMIN",
            "yes_bid_dollars": "0.37", "yes_ask_dollars": "0.40",
            "last_price_dollars": "0.38", "open_interest_fp": "120",
            "close_time": "2099-01-01T00:00:00Z"}]}
        q = _kalshi_game_quote(None, "NBA", "MIN", "OKC", cache)
        self.assertIsNotNone(q)
        self.assertAlmostEqual(q["p_home"], 0.615, places=3)
        self.assertAlmostEqual(q["price_dollars"], 0.385, places=3)

    def test_closed_market_skipped(self):
        from savehumanity_534a81c9.pipeline import _kalshi_game_quote
        cache = {"KXNBAGAME": [{
            "ticker": "KXNBAGAME-26DEC25BOSMIA-BOS",
            "event_ticker": "KXNBAGAME-26DEC25MIABOS",
            "yes_bid_dollars": "0.98", "yes_ask_dollars": "0.99",
            "last_price_dollars": "0.99", "open_interest_fp": "10",
            "close_time": "2020-01-01T00:00:00Z"}]}
        self.assertIsNone(_kalshi_game_quote(None, "NBA", "BOS", "MIA", cache))


class TestLiveParsers(unittest.TestCase):
    def test_team_statistics_flatten_and_profile(self):
        payload = {"results": {"stats": {"categories": [
            {"name": "offensive", "stats": [
                {"name": "avgFieldGoalsAttempted", "value": 85.0},
                {"name": "avgFieldGoalsMade", "value": 41.0},
                {"name": "avgThreePointFieldGoalsMade", "value": 14.0},
                {"name": "avgFreeThrowsAttempted", "value": 28.0},
                {"name": "avgFreeThrowsMade", "value": 22.0},
                {"name": "avgOffensiveRebounds", "value": 12.0},
                {"name": "avgTurnovers", "value": 15.0},
                {"name": "avgPoints", "value": 117.0}]}]}}}
        flat = collectors.parse_team_statistics(payload)
        self.assertEqual(flat["avgPoints"], 117.0)
        prof = collectors.derive_possession_profile(flat)
        self.assertIsNotNone(prof)
        # poss = 85-12+15+0.44*28 = 100.32
        self.assertAlmostEqual(prof["possessions_per_game"], 100.32, places=1)
        self.assertAlmostEqual(prof["p_three_pt_make"], 14 / 100.32, places=3)
        self.assertIsNone(collectors.derive_possession_profile({}))

    def test_summary_player_lines(self):
        payload = {"header": {"competitions": [{"date": "2026-12-24T03:00Z"}]},
                   "boxscore": {"players": [{"statistics": [{
                       "labels": ["MIN", "PTS", "REB", "AST"],
                       "athletes": [
                           {"athlete": {"id": "9", "displayName": "Test Player"},
                            "stats": ["34:30", "28", "7", "9"]}]}]}]}}
        lines = collectors.parse_summary_player_lines(payload)
        self.assertEqual(lines["Test Player"]["PTS"], 28.0)
        self.assertAlmostEqual(lines["Test Player"]["MIN"], 34.5)
        self.assertEqual(lines["Test Player"]["date"], "2026-12-24")

    def test_roster_and_schedule_parsers(self):
        roster = collectors.parse_roster({"athletes": [{"id": "5", "displayName": "A B"}]})
        self.assertEqual(roster, {"A B": "5"})
        sched = collectors.parse_schedule({"events": [
            {"id": "111", "date": "2026-12-24T03:00Z",
             "competitions": [{"status": {"type": {"name": "STATUS_FINAL"}},
                               "competitors": [
                                   {"homeAway": "home", "team": {"displayName": "Home T"}},
                                   {"homeAway": "away", "team": {"displayName": "Away T"}}]}]}]})
        self.assertEqual(sched[0]["event_id"], "111")
        self.assertEqual(sched[0]["home_team"], "Home T")

    def test_match_final_outcome(self):
        from savehumanity_534a81c9.pipeline import match_final_outcome
        rows = [{"home_team": "Boston Celtics", "away_team": "Miami Heat", "date": "2026-12-25",
                 "home_score": "110", "away_score": "100"}]
        self.assertTrue(match_final_outcome(
            "NBA: Miami Heat @ Boston Celtics (2026-12-25)", rows))
        self.assertIsNone(match_final_outcome(
            "NBA: Miami Heat @ Boston Celtics (2026-12-26)", rows))
        self.assertIsNone(match_final_outcome("garbage label", rows))


class TestPriceSnapping(unittest.TestCase):
    def test_centi_grid_default(self):
        # Live-verified 2026-12-25: 0.5450 rejected (invalid_price), 0.55 fills.
        self.assertEqual(KalshiDemoClient.snap_price(0.545), 0.55)
        self.assertEqual(KalshiDemoClient.snap_price(0.615), 0.62)
        self.assertEqual(KalshiDemoClient.snap_price(0.50), 0.50)
        self.assertEqual(KalshiDemoClient.snap_price(0.001), 0.01)
        self.assertEqual(KalshiDemoClient.snap_price(0.999), 0.99)

    def test_range_aware_subpenny_center(self):
        ranges = [{"start": "0.0000", "end": "0.0100", "step": "0.0001"},
                  {"start": "0.0100", "end": "0.9900", "step": "0.0010"},
                  {"start": "0.9900", "end": "1.0000", "step": "0.0001"}]
        self.assertEqual(KalshiDemoClient.snap_price(0.5454, ranges), 0.545)
        self.assertEqual(KalshiDemoClient.snap_price(0.00504, ranges), 0.005)

    def test_order_body_snaps(self):
        body = KalshiDemoClient.build_order_body("T", "cid", "buy_yes", 0.545, 5)
        self.assertEqual(body["price"], "0.5500")


class TestOrderErrorClassification(unittest.TestCase):
    def test_jurisdiction_block(self):
        from savehumanity_534a81c9.pipeline import _classify_order_error
        self.assertEqual(
            _classify_order_error('HTTP 403 Trading_is_not_currently_allowed_in_Washington_on_markets_in_Sports'),
            "JURISDICTION_BLOCKED_LOGGED")
        self.assertEqual(_classify_order_error("invalid_price"), "INVALID_PRICE_LOGGED")
        self.assertEqual(_classify_order_error("boom"), "FAILED_LOGGED")


class TestUniqueNames(unittest.TestCase):
    def test_windows_safe_and_unique(self):
        n1, n2 = unique_name("reports/A B:TEST?.md"), unique_name("reports/other.md")
        for n in (n1, n2):
            self.assertTrue(all(c not in '<>:"/\\|?*' for c in n))
            self.assertTrue(n.split("__")[0])
        self.assertNotEqual(n1, n2)
        self.assertEqual(uid_for("a/b.md"), uid_for("a/b.md"))
        self.assertNotEqual(uid_for("a/b.md"), uid_for("a/c.md"))
        self.assertEqual(sanitise("x y.pdf"), "x_y.pdf")


if __name__ == "__main__":
    unittest.main()

# SH-UID:unique_id('tests/test_system.py') — unittest/pytest compatible.
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sh8c4f2a9e1b7d6c.config import GateConfig, SimConfig, StakingConfig, SystemConfig
from sh8c4f2a9e1b7d6c.core import EstimatorResult, GameInput, MarketQuote, PlayerInput, TeamInput, utcnow
from sh8c4f2a9e1b7d6c.gates import ALL_GATES, GateContext, evaluate_gates
from sh8c4f2a9e1b7d6c.kalshi import KalshiDemoClient, ed25519_sign
from sh8c4f2a9e1b7d6c.ledger import Ledger
from sh8c4f2a9e1b7d6c.parlay import copula_joint_probability, measured_rho, price_parlay
from sh8c4f2a9e1b7d6c.schedule import luck_zscore, measured_home_court_points, rest_features
from sh8c4f2a9e1b7d6c.staking import kelly_fraction, size_bet
from sh8c4f2a9e1b7d6c.tracker import detect_jumps
from sh8c4f2a9e1b7d6c.uid import is_windows_safe, suffixed_name, unique_id
from sh8c4f2a9e1b7d6c.weather import weather_probability


def make_ctx(**over):
    now = datetime(2026, 12, 25, 14, tzinfo=timezone.utc)
    game = GameInput(
        league="NBA", game_id="T1", tip_time=now + timedelta(hours=6),
        source="official", source_url="https://stats.nba.com/x",
        data_retrieved_at=now - timedelta(hours=2), retrieved_at=now - timedelta(hours=2),
        injury_revision_at=now - timedelta(hours=3),
        home=TeamInput("H", 5.0, wins=20, losses=10, point_diff_per_game=5.0, home_wins=12, home_games=15),
        away=TeamInput("A", 2.0, wins=15, losses=15, point_diff_per_game=0.0, home_wins=8, home_games=15),
        market=MarketQuote("TICK-1", "sports", 0.45, yes_bid=0.44, yes_ask=0.46, source="exchange",
                           source_url="https://external-api.demo.kalshi.co/trade-api/v2/markets/TICK-1"),
    )
    kw = dict(
        game=game,
        est_a=EstimatorResult("A", 0.60, 4.0), est_b=EstimatorResult("B", 0.58, 3.0),
        blended_p=0.59, anchored_p=0.59, disagreement=0.02,
        luck={"home": luck_zscore(game.home), "away": luck_zscore(game.away)},
        rest_home={"rest_days": 2, "third_game_in_four": False},
        rest_away={"rest_days": 1, "third_game_in_four": False},
        travel_home_km=100.0, travel_away_km=900.0,
        max_minutes_impact=0.0, now=now, p_side=0.59, price_side=0.45,
    )
    kw.update(over)
    return GateContext(**kw)


class TestUID(unittest.TestCase):
    def test_unique_and_windows_safe(self):
        self.assertNotEqual(unique_id("a/b.py"), unique_id("a/c.py"))
        self.assertNotEqual(unique_id("data/x.json"), unique_id("other/data/x.json"))
        self.assertTrue(is_windows_safe(suffixed_name("data/sample_slate.json")))
        self.assertFalse(is_windows_safe("CON.txt"))
        self.assertFalse(is_windows_safe("bad:name.json"))


class TestEd25519(unittest.TestCase):
    def test_rfc8032_vector(self):
        seed = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
        sig = ed25519_sign(b"", seed)
        self.assertTrue(sig.hex().startswith("e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"))

    def test_demo_host_only(self):
        with self.assertRaises(ValueError):
            KalshiDemoClient(base_url="https://api.elections.kalshi.com/trade-api/v2")


class TestGates(unittest.TestCase):
    def test_ten_gates_and_threshold(self):
        self.assertEqual(len(ALL_GATES), 10)
        v = evaluate_gates(make_ctx(), GateConfig())
        self.assertGreaterEqual(v.passed_fraction, 0.75)
        self.assertTrue(v.trade_allowed)

    def test_threshold_capped_at_75(self):
        with self.assertRaises(ValueError):
            GateConfig(required_fraction=0.90).validate()

    def test_duplicate_blocked(self):
        v = evaluate_gates(make_ctx(open_tickers={"TICK-1"}), GateConfig())
        self.assertIn("duplicate_order_prevented", v.blockers)
        self.assertFalse(v.trade_allowed)

    def test_negative_ev_blocked(self):
        v = evaluate_gates(make_ctx(p_side=0.40, price_side=0.45), GateConfig())
        self.assertIn("negative_expected_value", v.blockers)

    def test_luck_outside_band_fails_gate5(self):
        lucky = TeamInput("Lucky", 0.0, wins=29, losses=1, point_diff_per_game=0.1)
        ctx = make_ctx(luck={"home": luck_zscore(lucky), "away": luck_zscore(lucky)})
        res = {r.name: r for r in evaluate_gates(ctx, GateConfig()).results}
        self.assertFalse(res["5_luck_band"].passed)


class TestSchedule(unittest.TestCase):
    def test_rest_b2b_and_3in4(self):
        tip = datetime(2026, 12, 25, 20, tzinfo=timezone.utc)
        sched = [tip - timedelta(days=1), tip - timedelta(days=3), tip - timedelta(days=4)]
        r = rest_features(sched, tip)
        self.assertTrue(r["back_to_back"])
        self.assertTrue(r["third_game_in_four"])

    def test_hca_pinned_between_bounds(self):
        hca = measured_home_court_points(60, 100)
        self.assertTrue(0.5 < hca < 10.0)

    def test_luck_z_sign(self):
        # 20-10 record with ~0 point diff => wins far above expectation => positive z
        z = luck_zscore(TeamInput("X", 0, wins=20, losses=10, point_diff_per_game=0.5))["z"]
        self.assertGreater(z, 1.5)


class TestLedger(unittest.TestCase):
    def test_chain_and_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "led.jsonl"
            led = Ledger(path)
            led.freeze_preregistration("S1", {"signal": "x"})
            with self.assertRaises(ValueError):
                led.freeze_preregistration("S1", {"signal": "CHANGED"})
            e = led.publish_pick("S1", {"ticker": "T", "side": "yes"})
            led.settle_pick(e["hash"], 1, "official feed")
            ok, _ = led.verify_chain()
            self.assertTrue(ok)
            # tamper with disk copy
            lines = path.read_text().splitlines()
            lines[1] = lines[1].replace("yes", "no")
            path.write_text("\n".join(lines))
            ok2, msg = Ledger(path).verify_chain()
            self.assertFalse(ok2)
            self.assertIn("TAMPERED", msg)


class TestParlayStakingWeatherTracker(unittest.TestCase):
    def test_copula_vs_naive(self):
        rho = 0.5
        cop = copula_joint_probability([0.7, 0.7], rho)
        self.assertGreater(cop, 0.49)  # above naive 0.49
        out = price_parlay([("a", 0.7), ("b", 0.7)], rho)
        self.assertGreater(out["p_all_hit_copula"], out["p_all_hit_naive"])

    def test_measured_rho_identical_series(self):
        s = [10, 20, 30, 40, 50, 60]
        self.assertGreaterEqual(measured_rho(s, s), 0.99)

    def test_staking_units_bounded(self):
        st = size_bet(0.85, 0.50, 0.35, 0.01, 1.0, StakingConfig())
        self.assertLessEqual(st.units, 2.0)
        self.assertGreaterEqual(st.units, 0.5)
        self.assertAlmostEqual(kelly_fraction(0.5, 0.5), 0.0, places=9)

    def test_weather_probability(self):
        self.assertAlmostEqual(weather_probability(88, 88, 2.5), 0.5, places=9)
        self.assertGreater(weather_probability(92, 88, 2.5), 0.9)

    def test_jump_detection_10c(self):
        series = {"T": [
            {"ticker": "T", "epoch_seconds": 1, "price_cents": 50},
            {"ticker": "T", "epoch_seconds": 2, "price_cents": 61},
            {"ticker": "T", "epoch_seconds": 3, "price_cents": 62},
        ]}
        jumps = detect_jumps(series, 10.0)
        self.assertEqual(len(jumps), 1)
        self.assertIn("google.com/search", jumps[0]["candidate_cause_search_alt"])

    def test_injury_minutes_propagation(self):
        from sh8c4f2a9e1b7d6c.simulation import adjusted_player_mean, prop_over_probability
        p = PlayerInput("P", "T", season_mean=25.0, season_sd=5.0, career_mean=25.0,
                        replacement_mean=5.0, status="out", line=20.0)
        self.assertLess(prop_over_probability(p, SimConfig()), 0.05)
        p2 = PlayerInput("P", "T", season_mean=25.0, season_sd=5.0, career_mean=25.0,
                         replacement_mean=5.0, status="active", line=20.0)
        self.assertGreater(prop_over_probability(p2, SimConfig()), 0.7)


if __name__ == "__main__":
    unittest.main()


class TestInGameSwing(unittest.TestCase):
    def test_star_exit_swings_win_prob_down(self):
        from sh8c4f2a9e1b7d6c.ingame import simulate_player_exit
        star = PlayerInput("Star", "H", season_mean=28.0, season_sd=6.0, career_mean=27.0,
                           minutes_per_game=36, replacement_mean=8.0, status="active", line=27.5)
        s = simulate_player_exit(star, True, 4.0, 2.0, 2, SimConfig(), n_sims=2000)
        self.assertLess(s.swing_probability_points, -0.05)
        self.assertLess(s.swing_cents_at_fair, -5.0)
        self.assertEqual(len(s.path_after_exit), 2)

    def test_away_star_exit_helps_home(self):
        from sh8c4f2a9e1b7d6c.ingame import simulate_player_exit
        star = PlayerInput("AwayStar", "A", season_mean=28.0, season_sd=6.0, career_mean=27.0,
                           minutes_per_game=36, replacement_mean=8.0, status="active")
        s = simulate_player_exit(star, False, 0.0, 0.0, 3, SimConfig(), n_sims=2000)
        self.assertLess(s.swing_probability_points, 0.0)  # away team's win prob falls


class TestPdfExtraction(unittest.TestCase):
    def test_tj_and_tj_array(self):
        import zlib as _z
        from sh8c4f2a9e1b7d6c.ingest import extract_pdf_text
        content = b"BT (A. Reaves - Questionable) Tj [(B. Adebayo - Active)] TJ ET"
        stream = _z.compress(content)
        pdf = b"%PDF-1.4\nstream\n" + stream + b"\nendstream\n%%EOF"
        text = extract_pdf_text(pdf)
        self.assertIn("A. Reaves - Questionable", text)
        self.assertIn("B. Adebayo - Active", text)


class TestClvAndAblation(unittest.TestCase):
    def test_clv_captured_at_settlement(self):
        import tempfile as _tf
        from sh8c4f2a9e1b7d6c.engine import settle_from_official_results
        with _tf.TemporaryDirectory() as d:
            led = Ledger(Path(d) / "l.jsonl")
            led.freeze_preregistration("S", {"signal": "x"})
            e = led.publish_pick("S", {"ticker": "T", "side": "yes"})
            trade = {"ticker": "T", "pick_hash": e["hash"], "side": "yes", "price": 0.50,
                     "contracts": 10, "matchup": "Away @ Home", "outcome": None}
            results = [{"date": "2026-12-25", "home_team": "Home", "away_team": "Away",
                        "final_home": "110", "final_away": "100", "status": "verified_official",
                        "closing_yes_price": "0.97"}]
            out = settle_from_official_results([trade], results, led)
            self.assertEqual(len(out), 1)
            self.assertAlmostEqual(out[0]["clv_cents"], 47.0, places=2)

    def test_tie_never_settles(self):
        import tempfile as _tf
        from sh8c4f2a9e1b7d6c.engine import settle_from_official_results
        with _tf.TemporaryDirectory() as d:
            led = Ledger(Path(d) / "l.jsonl")
            led.freeze_preregistration("S", {"signal": "x"})
            e = led.publish_pick("S", {"ticker": "T", "side": "yes"})
            trade = {"ticker": "T", "pick_hash": e["hash"], "side": "yes", "price": 0.50,
                     "contracts": 10, "matchup": "Away @ Home", "outcome": None}
            results = [{"date": "2026-12-25", "home_team": "Home", "away_team": "Away",
                        "final_home": "100", "final_away": "100", "status": "verified_official"}]
            self.assertEqual(settle_from_official_results([trade], results, led), [])

    def test_ablation_report_renders(self):
        from sh8c4f2a9e1b7d6c.reports import gate_ablation_markdown
        trades = [{"outcome": 1, "pnl_demo_usd": 5.0, "contracts": 10, "price": 0.5,
                   "gate_fraction": 0.9, "clv_cents": 3.0,
                   "gates": [{"gate": "1_freshness", "passed": True}]}]
        md = gate_ablation_markdown([], trades)
        self.assertIn("Counterfactual ROI", md)
        self.assertIn("Small-n warning", md)


class TestWsFeed(unittest.TestCase):
    def test_frame_roundtrip_masked(self):
        from sh8c4f2a9e1b7d6c.wsfeed import decode_server_frames, encode_client_frame, OP_TEXT
        payload = b'{"hello": "world", "n": 42}'
        wire = encode_client_frame(payload, OP_TEXT, mask_key=b"\x01\x02\x03\x04")
        frames, rest = decode_server_frames(wire)
        self.assertEqual(rest, b"")
        self.assertEqual(len(frames), 1)
        self.assertEqual(frames[0][1], payload)
        self.assertTrue(frames[0][2])

    def test_frame_partial_buffer(self):
        from sh8c4f2a9e1b7d6c.wsfeed import decode_server_frames, encode_client_frame, OP_TEXT
        wire = encode_client_frame(b"x" * 300, OP_TEXT, mask_key=b"\x09\x09\x09\x09")
        frames, rest = decode_server_frames(wire[:10])
        self.assertEqual(frames, [])
        frames, rest = decode_server_frames(rest + wire[10:])
        self.assertEqual(frames[0][1], b"x" * 300)

    def test_rows_from_message_cents_and_dollars(self):
        import json as _j
        from sh8c4f2a9e1b7d6c.wsfeed import rows_from_message
        rows = rows_from_message(_j.dumps({"market_ticker": "T1", "yes_ask": 55}).encode())
        self.assertEqual(rows[0]["price_cents"], 55)
        rows = rows_from_message(_j.dumps({"market_ticker": "T2", "yes_ask_dollars": 0.61}).encode())
        self.assertAlmostEqual(rows[0]["price_cents"], 61.0, places=6)
        self.assertEqual(rows_from_message(b"not json"), [])


class TestExitReviewAndDiscovery(unittest.TestCase):
    def test_exit_review_against(self):
        from sh8c4f2a9e1b7d6c.tracker import evaluate_exit_review
        trades = [{"ticker": "T", "side": "yes", "price": 0.60, "outcome": None}]
        series = {"T": [{"price_cents": 48}]}
        out = evaluate_exit_review(trades, series)
        self.assertEqual(len(out), 1)
        self.assertIn("EXIT-REVIEW", out[0]["flag"])
        self.assertAlmostEqual(out[0]["move_cents"], -12.0, places=2)

    def test_exit_review_none_when_flat_or_settled(self):
        from sh8c4f2a9e1b7d6c.tracker import evaluate_exit_review
        trades = [{"ticker": "T", "side": "yes", "price": 0.60, "outcome": None},
                  {"ticker": "U", "side": "yes", "price": 0.50, "outcome": 1}]
        series = {"T": [{"price_cents": 58}], "U": [{"price_cents": 10}]}
        self.assertEqual(evaluate_exit_review(trades, series), [])

    def test_extract_market_rows(self):
        from sh8c4f2a9e1b7d6c.tracker import extract_market_rows
        data = {"markets": [
            {"ticker": "A", "yes_ask": 55},
            {"ticker": "B", "yes_ask_dollars": 0.61},
            {"ticker": "C"},
            {"yes_ask": 50},
        ]}
        self.assertEqual(extract_market_rows(data), [("A", 55), ("B", 61.0)])

    def test_ablation_logloss_section(self):
        from sh8c4f2a9e1b7d6c.reports import gate_ablation_markdown
        trades = [{"outcome": 1, "side": "yes", "pnl_demo_usd": 5.0, "contracts": 10, "price": 0.5,
                   "gate_fraction": 0.9, "anchored_p": 0.6, "est_a_p_home": 0.55, "est_b_p_home": 0.65,
                   "gates": [{"gate": "1_freshness", "passed": True}]}]
        md = gate_ablation_markdown([], trades)
        self.assertIn("Out-of-sample log-loss", md)
        self.assertIn("A_team_rating", md)


class TestTimePriceAndWeatherLag(unittest.TestCase):
    def test_drift_detection(self):
        from sh8c4f2a9e1b7d6c.tracker import time_price_relationship
        series = {"KXTEST-A": [{"epoch_seconds": 1000 * i, "price_cents": 50 + 2 * i} for i in range(10)]}
        out = time_price_relationship(series)
        self.assertEqual(len(out), 1)
        self.assertGreater(out[0]["corr_price_vs_time"], 0.9)
        self.assertEqual(out[0]["group"], "KXTEST")

    def test_revision_lag_capture_decays(self):
        from sh8c4f2a9e1b7d6c.weather import revision_lag_backtest
        rows = [
            {"ts": "2026-12-25T12:00:00+00:00", "threshold": 88, "forecast_mean": 85.0, "forecast_sd": 2.5, "price_cents": 15},
            {"ts": "2026-12-25T15:00:00+00:00", "threshold": 88, "forecast_mean": 90.0, "forecast_sd": 2.5, "price_cents": 16},
            {"ts": "2026-12-25T18:00:00+00:00", "threshold": 88, "forecast_mean": 90.0, "forecast_sd": 2.5, "price_cents": 70},
        ]
        out = revision_lag_backtest(rows, lags_minutes=(0, 180))
        self.assertEqual(out[0]["lag_minutes"], 0)
        self.assertGreater(out[0]["mean_edge_capture"], out[1]["mean_edge_capture"])


class TestTotalsAndExitPrereg(unittest.TestCase):
    def test_total_over_probability(self):
        from sh8c4f2a9e1b7d6c.simulation import total_over_probability
        self.assertAlmostEqual(total_over_probability(224.0, 18.0, 224.0), 0.5, places=9)
        self.assertGreater(total_over_probability(224.0, 18.0, 210.0), 0.75)

    def test_second_strategy_prereg_coexists(self):
        import tempfile as _tf
        with _tf.TemporaryDirectory() as d:
            led = Ledger(Path(d) / "l.jsonl")
            led.freeze_preregistration("S1", {"signal": "a"})
            led.freeze_preregistration("S2", {"signal": "b", "thresholds": "15c"})
            ok, _ = led.verify_chain()
            self.assertTrue(ok)
            self.assertIsNotNone(led.preregistration("S2"))


class TestSpread(unittest.TestCase):
    def test_cover_probability(self):
        from sh8c4f2a9e1b7d6c.simulation import cover_probability, margin_from_p
        self.assertAlmostEqual(cover_probability(0.0, 12.0, 0.0), 0.5, places=9)
        self.assertGreater(cover_probability(6.0, 12.0, -2.5), 0.7)
        # roundtrip: margin_from_p inverts the normal CDF at sd
        self.assertAlmostEqual(margin_from_p(0.75, 12.0), 8.09, delta=0.05)

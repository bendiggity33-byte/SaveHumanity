"""Stdlib unittest suite — run: python3 -m unittest discover -s tests -v"""
import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "system"))
import sh8b3f2a9c_0b133c93_config as cfg
import sh8b3f2a9c_b704e61f_ledger as led
import sh8b3f2a9c_7ddec100_estimators as est
import sh8b3f2a9c_79264872_simulation as sim
import sh8b3f2a9c_692d2007_validation as val
import sh8b3f2a9c_904d1cbe_strategies as strat
import sh8b3f2a9c_8b1d5ef1_trading_engine as eng
import sh8b3f2a9c_7a1e180c_data_collectors as coll

RESULTS = [
    {"league":"NBA","date":"2026-12-20","home":"NY","away":"SA","home_score":104,"away_score":101},
    {"league":"NBA","date":"2026-12-21","home":"SA","away":"NY","home_score":110,"away_score":99},
    {"league":"NBA","date":"2026-12-22","home":"BOS","away":"NY","home_score":108,"away_score":105},
    {"league":"NBA","date":"2026-12-23","home":"HOU","away":"SA","home_score":97,"away_score":112},
    {"league":"NBA","date":"2026-12-24","home":"NY","away":"BOS","home_score":102,"away_score":100},
    {"league":"NBA","date":"2026-12-25","home":"NY","away":"SA","home_score":91,"away_score":93},
]

class TestEstimators(unittest.TestCase):
    def test_home_edge_pinned_to_measured_rate(self):
        e = est.measured_home_edge_pts(RESULTS, "NBA")
        self.assertTrue(e["measured"]); self.assertGreater(e["n_games"], 0)
        # Phi(edge/sd) should recover (shrunk) home win rate
        p = est.Phi(e["home_edge_pts"] / cfg.LEAGUE["NBA"]["margin_sd"])
        self.assertAlmostEqual(p, e["home_win_rate"], places=5)

    def test_two_estimators_and_disagreement(self):
        a = est.EloEstimator().predict(RESULTS, "NBA", "NY", "SA")
        b = est.StatsEstimator().predict(RESULTS, "NBA", "NY", "SA")
        self.assertTrue(0 < a["p_home_win"] < 1 and 0 < b["p_home_win"] < 1)
        self.assertAlmostEqual(est.disagreement(a["p_home_win"], b["p_home_win"]), abs(a["p_home_win"]-b["p_home_win"]))

    def test_luck_z_computes(self):
        z = est.luck_zscores(RESULTS, "NBA")
        self.assertIn("NY", z); self.assertIn("luck_z", z["NY"])

    def test_rest_b2b_and_travel(self):
        sched = RESULTS + []
        r = est.rest_and_travel(sched, "NY", "2026-12-26", {})
        self.assertIn("back_to_back", r)
        miles = est.haversine(40.7, -74.0, 29.4, -98.5)
        self.assertTrue(1400 < miles < 1700)

    def test_injury_unquantified_not_guessed(self):
        out = est.injury_adjustment(0.5, [{"team":"SA","player":"X","status":"Questionable"}], "NY", "SA", 12.0, "NBA")
        self.assertEqual(out["delta_pts"], 0.0)
        self.assertTrue(out["flags"])

class TestSimulation(unittest.TestCase):
    def test_mc_reproducible(self):
        a = sim.simulate_game("g1", "NBA", 3.0, 0.6, n_sims=2000)
        b = sim.simulate_game("g1", "NBA", 3.0, 0.6, n_sims=2000)
        self.assertEqual(a["p_home_win_mc"], b["p_home_win_mc"])

    def test_prop_9of10_flag(self):
        p = {"player":"A","prop":"pts","line":24.5,"season_mean":27.4,"season_sd":6.1,
             "last10":[31,28,26,30,25,29,27,33,26,28]}
        s = sim.simulate_prop(p, n_sims=2000)
        self.assertTrue(s["cleared_9_of_last_10"]); self.assertEqual(s["p_over_empirical_last10"], 1.0)

    def test_parlay_correlated_vs_naive_both_printed(self):
        out = sim.parlay_price([0.7, 0.7], rho=0.3, n_sims=4000)
        self.assertAlmostEqual(out["p_naive_product"], 0.49, places=6)
        self.assertGreater(out["p_correlated"], out["p_naive_product"])  # positive rho
        self.assertEqual(out["n_legs"], 2)

    def test_ev_kelly(self):
        self.assertAlmostEqual(sim.ev(0.6, 0.5), 0.1)
        self.assertGreater(sim.kelly(0.6, 0.5), 0)

class TestGatesAndSizing(unittest.TestCase):
    def _ctx(self, **kw):
        base = {"p_model":0.62,"price":0.50,"ev_per_contract":0.12,"disagreement":0.04,
                "stats_age_hours":2,"stats_source":"test","fixture_only":False,"spread":0.02,
                "volume_24h":5000,"n_games":30,"n_recent":10,"luck_z_max_abs":0.8,
                "injury_age_hours":5,"injury_unresolved_high":False,"injury_revision_time":"2026-12-25T00:00:00Z",
                "sharp_move_1h_abs":0.02,"sharp_move_news_sourced":False,"oos_logloss_beats_baseline":True,
                "risk_ok":True,"duplicate":False,"units":1.0,"exposure_usd":0}
        base.update(kw); return base

    def test_ten_gates_and_75pct_rule(self):
        g = val.evaluate_gates(self._ctx(), "game")
        self.assertEqual(len(g["gates"]), 10); self.assertEqual(g["n_passed"], 10); self.assertTrue(g["trade_allowed"])
        g8 = val.evaluate_gates(self._ctx(fixture_only=True, oos_logloss_beats_baseline=None), "game")
        self.assertEqual(g8["n_passed"], 8); self.assertTrue(g8["trade_allowed"])  # 80% >= 75%
        g7 = val.evaluate_gates(self._ctx(fixture_only=True, oos_logloss_beats_baseline=None, luck_z_max_abs=3.0), "game")
        self.assertEqual(g7["n_passed"], 7); self.assertFalse(g7["trade_allowed"])  # 70% < 75%

    def test_one_unit_sizing_caps(self):
        s = strat.one_unit_sizing(0.8, 0.5, 0.01)
        self.assertLessEqual(s["units"], cfg.MAX_UNITS); self.assertEqual(s["unit_usd"], 1.0)
        s0 = strat.one_unit_sizing(0.4, 0.5, 0.01)
        self.assertEqual(s0["units"], 0.0)  # no edge -> no units

class TestLedgerAndDedup(unittest.TestCase):
    def test_hash_chain_tamper_evident(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"l.jsonl"; L = led.Ledger(p)
            L.append("pick_pre_tip", {"ticker":"T1","p":0.6}); L.append("trade_placed", {"ticker":"T1"})
            self.assertTrue(led.verify_chain(p)["ok"])
            lines = p.read_text().splitlines()
            p.write_text(lines[0] + "\n" + lines[1].replace("T1", "T9") + "\n")
            self.assertFalse(led.verify_chain(p)["ok"])

    def test_preregistration_freeze_refuses_silent_change(self):
        with tempfile.TemporaryDirectory() as d:
            p1 = strat.freeze_preregistration("sim_edge_1unit", Path(d))
            p2 = strat.freeze_preregistration("sim_edge_1unit", Path(d))
            self.assertEqual(p1, p2)
            import json as _j
            self.assertIn("sha256", _j.loads(p1.read_text()))

    def test_client_order_id_deterministic(self):
        a = eng.client_order_id("s","T","bid","2026-12-26|NY@SA")
        b = eng.client_order_id("s","T","bid","2026-12-26|NY@SA")
        self.assertEqual(a, b); self.assertLessEqual(len(a), 64)

    def test_settlement_blocked_without_verified_final(self):
        t = {"side":"bid_yes_NY","contracts":2.0,"risk_usd":1.0}
        out = eng.settle_trade(t, {"home":"NY","away":"SA","home_score":91,"away_score":None,"completed":False})
        self.assertEqual(out["outcome"], "not_settled_unverified_final")
        win = eng.settle_trade(t, {"home":"NY","away":"SA","home_score":100,"away_score":90,"completed":True,"source_url":"x"})
        self.assertEqual(win["outcome"], "won"); self.assertAlmostEqual(win["pnl_usd"], 1.0)

    def test_sharp_move_detection(self):
        rows = [{"ts": 1000+i*60, "yes_mid": 0.50} for i in range(10)] + [{"ts":1600, "yes_mid":0.62}]
        moves = coll.detect_sharp_moves(rows)
        self.assertTrue(moves)

    def test_execute_candidate_places_paper_and_logs_ledger(self):
        class FakeClient:
            def place_order(self, ticker, side, count, price, client_order_id=None, dry_run=False):
                return {"paper": True, "order_id": "paper-x", "ticker": ticker, "client_order_id": client_order_id}
        with tempfile.TemporaryDirectory() as d:
            lp = Path(d)/"l.jsonl"; L = led.Ledger(lp)
            cand = eng.evaluate_game_candidate(
                game={"game_id":"t1","league":"NBA","date":"2026-12-26","home":"NY","away":"SA"},
                results=RESULTS, price=0.30, ticker="TEST-TICKER",
                stats_age_hours=1.0, stats_source="test", fixture_only=False,
                injury_age_hours=2.0, spread=0.02, volume_24h=9999,
                settled_history=[{"p_model":0.7,"p_market":0.5,"y_home":1}]*5,
                existing_client_ids=set(), n_sims=500)
            # force a passing-gate scenario in test harness (edge is large: price .30 vs model ~.5)
            trade = eng.execute_candidate(cand, FakeClient(), L, dry_run=True)
            self.assertEqual(trade["status"], "placed_demo_or_paper")
            self.assertTrue(led.verify_chain(lp)["ok"])
            self.assertIn("Entered", trade["entry_reasoning"])

    def test_ed25519_sign_roundtrip_shape(self):
        # deterministic seed -> 64-byte signature -> base64 length 88
        import base64
        sig = kc_sign = None
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"system"))
        import sh8b3f2a9c_898d2519_kalshi_client as kc
        raw = kc.ed25519_sign(bytes(range(32)), b"test-message")
        self.assertEqual(len(raw), 64)
        self.assertEqual(len(base64.b64encode(raw).decode()), 88)

if __name__ == "__main__":
    unittest.main()

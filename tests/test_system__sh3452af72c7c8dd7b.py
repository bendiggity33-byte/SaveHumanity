import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from core_stats__sh999739317a472127 import pinned_hca_points, luck_z, rest_features, travel_km, blend_by_logloss
from gates__sh95949396a3ae20e8 import evaluate_gates
from staking__sh9e233c20fbcd23ae import confidence_units, kalshi_fee_per_contract
from simulators__shf12fb27a7fc4b4a9 import estimator_a, estimator_b, injury_swing, combine_estimators, empirical_prop_prob
from parlays__shb0ecbcb77b6be52c import price_parlay, copula_joint_prob, daily_parlay_candidates, measure_rho
from ledger__sh6f39a7d5818cde9b import Ledger, freeze_preregistration, verify_preregistration
from kalshi_client__sh3540e5294dff36ee import client_order_id, assert_demo_base, process_ws_message
from price_time__sh3891f723be76232d import detect_jumps, snapshot_row
from sports_data__sh16d241a67a536335 import diff_injury_reports
import math

FULL = {"now_iso":"2026-12-25T20:00:00+00:00","data_asof_iso":"2026-12-25T19:00:00+00:00","max_data_age_hours":6,
 "source_official":True,"yes_bid":0.55,"yes_ask":0.57,"spread_max":0.10,"volume_fp":100,"open_interest_fp":50,
 "p_model":0.68,"p_market":0.56,"entry_price":0.57,"fee_per_contract":0.02,"min_edge":0.03,
 "p_est_a":0.67,"p_est_b":0.69,"strategy_oos_precision":0.6,"strategy_oos_n":50,"breakeven_precision":0.5,
 "luck_z":0.4,"is_b2b_disadvantage":False,"star_out_impact":0.05,
 "duplicate":False,"demo_only":True,"kill_switch":False,"exposure_units_after":1.0,"max_exposure_units":5.0,
 "n_simulations":10000,"oos_logloss_model":0.6,"oos_logloss_baseline":0.69}

class TestAll(unittest.TestCase):
    def test_gates_pass_and_threshold(self):
        r = evaluate_gates(dict(FULL)); self.assertEqual(r["decision"], "TRADE"); self.assertGreaterEqual(r["pass_rate"], 0.75)
    def test_hard_veto_liquidity(self):
        c = dict(FULL); c["yes_ask"] = 0.0; c["yes_bid"] = 0.0
        self.assertEqual(evaluate_gates(c)["decision"], "NO_TRADE")
    def test_75pct_allows_some_fails(self):
        c = dict(FULL); c["luck_z"] = 3.0  # one fail, still >=75% likely, no hard veto
        r = evaluate_gates(c); self.assertIn("G06_LUCK_NOT_OUTSIDE_NOISE", r["failed_gates"])
    def test_hca_pinned(self):
        self.assertAlmostEqual(pinned_hca_points(0.5, 12.0), 0.0, places=6)
        self.assertGreater(pinned_hca_points(0.60, 12.0), 3.0)
    def test_luck_z(self):
        self.assertAlmostEqual(luck_z(50, 50, 100), 0.0)
        self.assertGreater(abs(luck_z(70, 50, 100)), 1.96)
    def test_rest_b2b_travel(self):
        f = rest_features(["2026-12-24T00:00:00+00:00","2026-12-25T00:00:00+00:00","2026-12-27T00:00:00+00:00"], 1)
        self.assertTrue(f["is_back_to_back"]); self.assertTrue(f["is_3_in_4"] is False or f["games_last_4d"] >= 2)
        self.assertGreater(travel_km("NYK","LAL"), 3000)
    def test_staking_cap(self):
        s = confidence_units(0.95, 0.10, 1.0, 0.0, 100000)
        self.assertLessEqual(s["units"], 1.0); self.assertGreater(s["contracts"], 0)
        self.assertLessEqual(s["est_cost_usd"], s["budget_usd"] + 0.011)
    def test_fee(self):
        self.assertGreaterEqual(kalshi_fee_per_contract(0.5, 10), 0.0)
    def test_estimators_and_disagreement(self):
        home = {"off_rtg":115,"def_rtg":108,"pace":100}; away = {"off_rtg":110,"def_rtg":112,"pace":100}
        a = estimator_a(home, away, 3.0); self.assertGreater(a["p_home"], 0.5)
        ph = [{"id":"h1","mean_current":25,"sd_current":6,"mean_career":24,"games_current":30,"availability":1.0}] + \
             [{"id":f"h{i}","mean_current":12,"sd_current":4,"mean_career":12,"games_current":30,"availability":1.0} for i in range(8)]
        pa = [{"id":f"a{i}","mean_current":13,"sd_current":4,"mean_career":13,"games_current":30,"availability":1.0} for i in range(9)]
        b = estimator_b(ph, pa, 3.0, n_sim=2000); self.assertGreater(b["p_home_mc"], 0.4)
        comb = combine_estimators(a["p_home"], b["p_home_mc"], 0.65, 0.66, p_market=0.55, ll_market=0.68)
        self.assertAlmostEqual(comb["disagreement"], abs(a["p_home"]-b["p_home_mc"]), places=6)
        self.assertIn("market_anchored_p", comb)
    def test_injury_swing_direction(self):
        ph = [{"id":"star","mean_current":30,"sd_current":6,"mean_career":30,"games_current":30,"availability":1.0}] + \
             [{"id":f"h{i}","mean_current":10,"sd_current":4,"mean_career":10,"games_current":30,"availability":1.0} for i in range(8)]
        pa = [{"id":f"a{i}","mean_current":12,"sd_current":4,"mean_career":12,"games_current":30,"availability":1.0} for i in range(9)]
        sw = injury_swing(ph, pa, ["star"], 0.0, n_sim=2000)
        self.assertLess(sw["win_prob_swing"], 0.05)  # losing star cannot help home
        self.assertGreater(sw["p_home_with_injuries"], sw["p_home_with_injuries_no_redistribution"] - 0.05)
    def test_copula_rho(self):
        legs = [{"label":"a","p_hit":0.7},{"label":"b","p_hit":0.7}]
        p0 = price_parlay(legs, 0.0); self.assertAlmostEqual(p0["naive_product_p"], 0.49, delta=0.02)
        pp = price_parlay(legs, 0.6); self.assertGreater(pp["correlated_p"], pp["naive_product_p"])
        self.assertAlmostEqual(copula_joint_prob([0.7,0.7], 0.0, n_sim=5000), 0.49, delta=0.03)
    def test_parlay_9of10(self):
        props = [{"player":"X","team":"T","prop":"pts","line":20,"last10":[25]*9+[10]},
                 {"player":"Y","team":"T","prop":"pts","line":20,"last10":[25]*5+[10]*5}]
        c = daily_parlay_candidates(props); self.assertEqual([x["player"] for x in c], ["X"])
        rho, n = measure_rho([1,2,3,4,5,6],[2,4,6,8,10,12]); self.assertAlmostEqual(rho, 1.0, places=5)
    def test_empirical_prop(self):
        p, n = empirical_prop_prob([30]*9+[10], 20); self.assertAlmostEqual(p, 10/12)
    def test_ledger_chain_tamper_and_publish_before_tip(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "led.jsonl"); L = Ledger(path)
            e = L.append_pick({"ticker":"X","surface":"bet"}, "2026-12-25T18:00:00+00:00", "2026-12-25T20:00:00+00:00")
            self.assertTrue(L.verify_chain()["ok"])
            with self.assertRaises(ValueError):
                L.append_pick({"ticker":"Y"}, "2026-12-25T21:00:00+00:00", "2026-12-25T20:00:00+00:00")
            # tamper
            lines = open(path).read().replace("bet", "betX", 1); open(path, "w").write(lines)
            self.assertFalse(Ledger(path).verify_chain()["ok"])
    def test_prereg_freeze(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "pre.json"); spec = {"strategy":"S","thresholds":{"gate":0.75}}
            freeze_preregistration(spec, p); self.assertTrue(verify_preregistration(p, spec)["ok"])
            self.assertFalse(verify_preregistration(p, {"strategy":"OTHER"})["ok"])
            with self.assertRaises(ValueError): freeze_preregistration({"different":1}, p)
    def test_dedupe_and_demo_only(self):
        self.assertEqual(client_order_id("sig1"), client_order_id("sig1"))
        self.assertNotEqual(client_order_id("sig1"), client_order_id("sig2"))
        with self.assertRaises(ValueError): assert_demo_base("https://api.elections.kalshi.com/trade-api/v2")
    def test_ws_and_price_time(self):
        recs = process_ws_message({"type":"ticker","msg":{"market_ticker":"X","yes_bid_dollars":"0.50","yes_ask_dollars":"0.52"}})
        self.assertEqual(recs[0]["kind"], "ticker")
        rows = [{"retrieved_at":"2026-12-25T20:00:00+00:00","mid_usd":0.40,"ticker":"X","title":"t","seconds_since_open":10},
                {"retrieved_at":"2026-12-25T20:10:00+00:00","mid_usd":0.55,"ticker":"X","title":"t","seconds_since_open":610}]
        jumps = detect_jumps(rows); self.assertEqual(len(jumps), 1); self.assertAlmostEqual(jumps[0]["change_usd"], 0.15)
        snap = snapshot_row({"ticker":"X","open_time":"2026-12-25T19:59:00+00:00","created_time":"2026-12-25T19:58:00+00:00",
                             "yes_bid_dollars":"0.50","yes_ask_dollars":"0.52","last_price_dollars":"0.51"},
                            "2026-12-25T20:00:00+00:00")
        self.assertEqual(snap["seconds_since_open"], 60)
    def test_injury_diff(self):
        ch = diff_injury_reports([{"player":"A","player_id":"1","status":"Out","team":"T"}],
                                 [{"player":"A","player_id":"1","status":"Questionable","team":"T"}])
        self.assertEqual(ch[0]["change"], "STATUS_CHANGED")
    def test_blend_weights(self):
        p, w = blend_by_logloss(0.7, 0.5, 0.5, 1.0); self.assertGreater(w, 0.5); self.assertTrue(0.5 < p < 0.7)

if __name__ == "__main__":
    unittest.main(verbosity=2)

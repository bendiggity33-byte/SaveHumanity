import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from savehumanity import estimators, simulation as sim
from savehumanity.config import Config
from savehumanity.gates import evaluate_gates
from savehumanity.models import PlayerLog, TeamRatings
from savehumanity.staking import size_order
from savehumanity.stats_math import clamp, devig_two_way, norm_cdf, norm_ppf


def team(name, **kw):
    base = dict(team=name, games_played=30, pace=100.0, off_rating=115.0, def_rating=110.0,
                net_rating=5.0, win_pct=0.6, point_diff_per_game=4.0)
    base.update(kw)
    return TeamRatings(**base)


class TestMath(unittest.TestCase):
    def test_norm_roundtrip(self):
        for p in (0.05, 0.3, 0.5, 0.9, 0.99):
            self.assertAlmostEqual(norm_cdf(norm_ppf(p)), p, places=6)

    def test_devig(self):
        y, n = devig_two_way(0.60, 0.50)
        self.assertAlmostEqual(y + n, 1.0)
        self.assertAlmostEqual(y, 0.60 / 1.10)

    def test_pinned_home_court(self):
        hc = estimators.measured_home_court_points(0.60, 12.0)
        self.assertAlmostEqual(norm_cdf(hc / 12.0), 0.60, places=9)

    def test_free_fit_home_court_refused(self):
        with self.assertRaises(ValueError):
            estimators.estimate_game(team("H"), team("A"), home_win_rate=0.60, margin_sd=12.0,
                                     market_prob_home=0.6, oos_blend_weight=0.5,
                                     home_court_points=9.9)

    def test_disagreement_is_headline(self):
        gp = estimators.estimate_game(team("H", net_rating=20.0), team("A", net_rating=-10.0, win_pct=0.3, point_diff_per_game=-6.0),
                                      home_win_rate=0.60, margin_sd=12.0, market_prob_home=0.85,
                                      oos_blend_weight=0.5)
        self.assertAlmostEqual(gp.disagreement, abs(gp.est_a.prob_home_win - gp.est_b.prob_home_win))
        self.assertLessEqual(min(gp.blend_prob_home_win, 1 - gp.blend_prob_home_win), 0.5)

    def test_luck_z_flag(self):
        lucky = team("Lucky", win_pct=0.95, point_diff_per_game=1.0)  # wins way above Pythag
        z = estimators.luck_zscore(lucky)
        self.assertIsNotNone(z)
        self.assertGreater(abs(z), 2.0)


class TestSimulation(unittest.TestCase):
    def test_game_sim_deterministic_and_sane(self):
        h, a = team("H", off_rating=120.0), team("A", off_rating=105.0)
        r1 = sim.simulate_game(h, a, home_court_points=3.0, n_sims=800, seed=42)
        r2 = sim.simulate_game(h, a, home_court_points=3.0, n_sims=800, seed=42)
        self.assertEqual(r1.prob_home_win, r2.prob_home_win)
        self.assertGreater(r1.prob_home_win, 0.6)
        self.assertLess(r1.prob_home_win_se, 0.025)
        self.assertEqual(len(r1.quarter_win_prob_home), 4)

    def test_injury_hurts_win_prob(self):
        from savehumanity.models import InjuryEntry
        h, a = team("H"), team("A")
        pv = {"Star": 6.0}
        base = sim.simulate_game(h, a, home_court_points=3.0, n_sims=800, seed=1, player_values=pv)
        hurt = sim.simulate_game(h, a, home_court_points=3.0, n_sims=800, seed=1, player_values=pv,
                                 injuries_home=[InjuryEntry("Star", "H", "Out")])
        self.assertLess(hurt.prob_home_win, base.prob_home_win)

    def test_prop_hits_and_out_zero(self):
        log = PlayerLog(player="P", team="H", league="NBA",
                        points=[30] * 9 + [20], minutes=[34] * 10)
        self.assertEqual(sim.hits_in_last(log, 24.5, 10), 9)
        out = sim.simulate_prop(log, 24.5, n_sims=300, injury_status="Out")
        self.assertEqual(out.prob_over, 0.0)
        self.assertEqual(out.mean_minutes, 0.0)

    def test_parlay_naive_and_correlated_both_present(self):
        l1 = PlayerLog("P1", "H", "NBA", [30, 28, 31, 27, 29, 30, 28, 32, 26, 29], [34] * 10)
        l2 = PlayerLog("P2", "H", "NBA", [20, 19, 22, 18, 21, 20, 19, 23, 17, 20], [29] * 10)
        rho = sim.measured_rho(l1, l2)
        out = sim.price_parlay([("P1", l1, 24.5), ("P2", l2, 18.5)], rho=rho, n_sims=4000)
        self.assertIn("naive_product_prob", out)
        self.assertIn("correlated_prob", out)
        self.assertAlmostEqual(out["naive_product_prob"],
                               out["legs"][0]["marginal_prob_over"] * out["legs"][1]["marginal_prob_over"], places=6)


class TestGatesAndStaking(unittest.TestCase):
    def _ctx(self, **over):
        ctx = {"candidate_id": "C1", "strategy_id": "S1", "data_age_h": 1.0,
               "data_provenance_ok": True, "disagreement": 0.05, "edge_after_costs": 0.10,
               "sim_se": 0.01, "n_sims": 4000, "oos_n": 30, "oos_logloss": 0.65,
               "market_logloss": 0.69, "spread": 0.03, "quote_age_s": 30, "price_ok": True,
               "injury_fresh_ok": True, "injuries_accounted": True, "luck_z_max_abs": 1.0,
               "strategy_leans_on_flagged_team": False, "exposure_after_units": 1.0,
               "bankroll_ok": True, "prereg_ok": True, "settlement_rule_clear": True,
               "market_open": True, "demo_env_ok": True}
        ctx.update(over)
        return ctx

    def test_all_pass(self):
        rep = evaluate_gates(self._ctx(), Config())
        self.assertEqual(rep.passed_count, 10)
        self.assertTrue(rep.allows_trade(0.75))

    def test_75_percent_threshold_needs_8_of_10(self):
        ctx = self._ctx(disagreement=0.5, sim_se=0.5)  # G2, G4 fail -> 8/10 = 0.80 passes
        rep = evaluate_gates(ctx, Config())
        self.assertEqual(rep.passed_count, 8)
        self.assertTrue(rep.allows_trade(0.75))
        ctx2 = self._ctx(disagreement=0.5, sim_se=0.5, spread=9.9)  # 7/10 = 0.70 fails
        rep2 = evaluate_gates(ctx2, Config())
        self.assertEqual(rep2.passed_count, 7)
        self.assertFalse(rep2.allows_trade(0.75))

    def test_mandatory_gate_cannot_be_outvoted(self):
        rep = evaluate_gates(self._ctx(prereg_ok=False), Config())  # 9/10 but G10 mandatory fails
        self.assertEqual(rep.passed_count, 9)
        self.assertFalse(rep.allows_trade(0.75))
        self.assertIn("G10", rep.mandatory_failures)

    def test_one_unit_sizing_caps(self):
        cfg = Config(bankroll_usd=10000.0)
        s = size_order(prob_model=0.70, price=0.55, pass_fraction=1.0, disagreement=0.02,
                       spread=0.02, cfg=cfg)
        self.assertGreater(s.contracts, 0)
        self.assertLessEqual(s.units, cfg.max_units_per_event + 1e-9)
        self.assertAlmostEqual(cfg.unit_usd, 100.0)
        # stake at 1.0 ladder multiplier == exactly 1 unit before rounding to contracts
        self.assertLessEqual(abs(s.stake_usd - cfg.unit_usd * s.units), 1e-9)

    def test_no_edge_no_size_value(self):
        cfg = Config()
        s = size_order(prob_model=0.50, price=0.60, pass_fraction=0.8, disagreement=0.3,
                       spread=0.05, cfg=cfg)
        self.assertLess(s.ev_per_dollar, cfg.min_edge_after_costs)


if __name__ == "__main__":
    unittest.main()

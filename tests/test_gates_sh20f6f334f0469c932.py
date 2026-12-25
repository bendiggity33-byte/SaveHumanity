import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import core_gates_sh286afb1a4ab1b64ae as G


def base_signal(**over):
    s = {"data_age_hours": 1.0, "sources": ["espn"], "edge_prob": 0.08, "disagreement": 0.05,
         "lean_team_luck_z": 0.4, "injury_status": "ok", "rest_travel": "ok",
         "market_price_usd": 0.55, "market_spread_usd": 0.02, "mc_standard_error": 0.005,
         "mc_simulations": 10000, "mc_seed": 1, "oos_logloss_model": None, "oos_logloss_market": None,
         "demo_only": True, "duplicate_order": False, "event_exposure_units": 0.0,
         "portfolio_exposure_units": 0.0, "proposed_units": 1.0}
    s.update(over)
    return s


class TestGates75(unittest.TestCase):
    def test_all_pass_allowed(self):
        d = G.decide(G.evaluate(base_signal()))
        self.assertTrue(d["trade_allowed"], d)

    def test_exactly_75_percent_allowed(self):
        # 8 applicable (G9 na, G4 na via luck=None), fail 2 non-essential -> 6/8 = 75% -> allowed
        d = G.decide(G.evaluate(base_signal(disagreement=0.5, rest_travel={"severe_unmodeled": True}, lean_team_luck_z=None)))
        self.assertEqual(d["gates_applicable"], 8)
        self.assertEqual(d["pass_fraction"], 0.75)
        self.assertTrue(d["trade_allowed"], d)

    def test_below_75_blocked(self):
        d = G.decide(G.evaluate(base_signal(edge_prob=0.01, lean_team_luck_z=3.5, disagreement=0.5)))
        self.assertFalse(d["trade_allowed"])

    def test_hard_gate_never_waived(self):
        d = G.decide(G.evaluate(base_signal(duplicate_order=True)))
        self.assertFalse(d["trade_allowed"])
        self.assertIn("G10", d["hard_gate_failures"])

    def test_too_few_applicable_blocked(self):
        d = G.decide(G.evaluate({"demo_only": True}))
        self.assertFalse(d["trade_allowed"])

    def test_ten_gates_exist(self):
        self.assertEqual(len(G.evaluate(base_signal())), 10)


if __name__ == "__main__":
    unittest.main()

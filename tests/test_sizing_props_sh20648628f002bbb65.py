import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import core_props_parlay_sh2a7df3fa8fe749c9c as PROPS
import core_sizing_sh234d94aa92fd56538 as SIZE


class TestSizing(unittest.TestCase):
    def test_one_unit_standard(self):
        s = SIZE.size_trade(0.65, 0.55, 0.05)
        self.assertGreater(s["units"], 0.25)
        self.assertLessEqual(s["units"], 2.0)
        self.assertLessEqual(s["actual_risk_usd_at_entry"], s["budget_usd_at_entry"] + 1e-9)

    def test_no_edge_no_size(self):
        s = SIZE.size_trade(0.50, 0.55, 0.0)
        self.assertEqual(s["units"], 0.0)
        self.assertEqual(s["contracts"], 0)

    def test_idempotent_client_id(self):
        a = SIZE.client_order_id("S", "KXTEST", "yes", 0.55, "2026-12-25")
        b = SIZE.client_order_id("S", "KXTEST", "yes", 0.55, "2026-12-25")
        self.assertEqual(a, b)


class TestPropsParlay(unittest.TestCase):
    def test_9_of_10_rule(self):
        self.assertTrue(PROPS.hit_rate_last_n([30] * 9 + [10], 25)["cleared_9_of_10"])
        self.assertFalse(PROPS.hit_rate_last_n([30] * 8 + [10] * 2, 25)["cleared_9_of_10"])

    def test_naive_and_rho_printed(self):
        legs = [{"player": "A", "line": 25.5, "p_hit": 0.9},
                {"player": "B", "line": 10.5, "p_hit": 0.9}]
        priced = PROPS.price_parlay(legs, {"A": [1] * 10, "B": [1] * 10})
        self.assertAlmostEqual(priced["naive_product_prob"], 0.81, places=4)
        self.assertIn("rho_adjusted_prob", priced)
        self.assertIn("correlation_cost", priced)

    def test_measured_rho_flat_series(self):
        rho = PROPS.measured_rho({"A": [1, 0, 1, 0, 1, 0], "B": [1, 0, 1, 0, 1, 0]})
        self.assertEqual(rho["rho"], 1.0)


if __name__ == "__main__":
    unittest.main()

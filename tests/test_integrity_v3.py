"""Tests for the v3 integrity fixes: missing-data gates fail, z band, prior blend."""
import unittest

from src import gates
from src.gates import Opportunity, default_gate_kit, evaluate
from src.prior import fit_blend_weight, blend, log_loss


def _opp(**stats):
    base = dict(best_bid=0.45, best_ask=0.47, confidence=0.9, sample_n=100)
    base.update(stats)
    return Opportunity(
        event_ticker="E", market_ticker="M", event_title="t", market_title="t",
        market_category="sports", side="YES", prob_yes=0.70, price_yes=0.46,
        estimator_disagreement=0.02, units=1.0, stats=base)


class TestMissingDataFails(unittest.TestCase):
    def _gate(self, name):
        for n, g, _hard in default_gate_kit():
            if n == name:
                return g
        raise KeyError(name)

    def test_uncertainty_missing_sigma_fails(self):
        v, t, _ = self._gate("uncertainty")(_opp())
        self.assertLess(v, t)

    def test_rest_home_zscore_time_missing_fail(self):
        for name in ("rest", "luck_zscore", "time_value"):
            v, t, _ = self._gate(name)(_opp())
            self.assertLess(v, t, name)

    def test_zscore_band_is_two_sided_at_two(self):
        g = gates.zscore_gate(2.0)
        self.assertGreaterEqual(g(_opp(luck_zscore=1.9))[0], g(_opp(luck_zscore=1.9))[1])
        self.assertLess(g(_opp(luck_zscore=2.1))[0], g(_opp(luck_zscore=2.1))[1])
        self.assertLess(g(_opp(luck_zscore=-2.5))[0], g(_opp(luck_zscore=-2.5))[1])

    def test_uncertainty_is_probability_scale(self):
        g = gates.uncertainty_gate(0.18)
        self.assertGreaterEqual(g(_opp(sigma=0.05))[0], 0.0)
        self.assertLess(g(_opp(sigma=0.30))[0], g(_opp(sigma=0.30))[1])

    def test_kit_has_ten_gates_and_luck_and_time(self):
        names = [n for n, _g, _h in default_gate_kit()]
        self.assertEqual(len(names), 10)
        self.assertIn("luck_zscore", names)
        self.assertIn("time_value", names)
        self.assertNotIn("home", names)

    def test_opportunity_without_measurements_is_not_allowed(self):
        d = evaluate(_opp(), gates=default_gate_kit())
        self.assertFalse(d["gates"]["allowed"] if "gates" in d else d["allowed"])


class TestMarketAnchoredPrior(unittest.TestCase):
    def test_no_weight_below_min_n(self):
        self.assertIsNone(fit_blend_weight([0.6] * 5, [0.5] * 5, [1, 0, 1, 0, 1], min_n=100))
        self.assertIsNone(fit_blend_weight([], [], [], min_n=100))

    def test_weight_goes_to_closing_line_when_it_is_better(self):
        # outcomes follow the closing line exactly; the model is noise
        import random
        rnd = random.Random(7)
        closing = [rnd.uniform(0.2, 0.8) for _ in range(400)]
        model = [rnd.uniform(0.2, 0.8) for _ in range(400)]
        outcomes = [1 if rnd.random() < c else 0 for c in closing]
        fit = fit_blend_weight(model, closing, outcomes, min_n=100)
        self.assertIsNotNone(fit)
        self.assertLess(fit["w_model"], 0.35)
        self.assertLessEqual(fit["oos_logloss_blend"], fit["oos_logloss_closing"] + 1e-9)

    def test_blend_and_loss_basics(self):
        self.assertAlmostEqual(blend(0.8, 0.4, 0.5), 0.6)
        self.assertLess(log_loss(0.9, 1), log_loss(0.1, 1))


if __name__ == "__main__":
    unittest.main()

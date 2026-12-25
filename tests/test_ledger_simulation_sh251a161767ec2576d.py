import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import core_estimators_sh28d43ee7635de7ef3 as EST
import core_ledger_sh2faacd7174aac684f as LED
import core_simulation_sh28089860bb92dcfc8 as SIM


class TestLedger(unittest.TestCase):
    def test_chain_and_tamper_detection(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "l.jsonl")
            led = LED.Ledger(p)
            led.append("trade", {"x": 1})
            led.append("trade", {"x": 2})
            ok, _ = led.verify()
            self.assertTrue(ok)
            lines = open(p).read().replace('"x":1', '"x":9', 1) if '"x":1' in open(p).read() else None
            data = open(p).read()
            tampered = data.replace('{"x":1}', '{"x":9}', 1) if '{"x":1}' in data else data + '{"kind":"trade","ts":0,"payload":{"x":9},"prev_hash":"00","hash":"00"}\n'
            open(p, "w").write(tampered)
            ok2, _ = LED.Ledger(p).verify()
            self.assertFalse(ok2)

    def test_seal_verify(self):
        seal = LED.seal_pick("ev1", {"home": "BOS"}, event_start_ts=4102444800)  # 2100-01-01
        self.assertTrue(LED.verify_seal(seal, {"home": "BOS"}))
        self.assertFalse(LED.verify_seal(seal, {"home": "NYK"}))

    def test_duplicate_detection(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "l.jsonl")
            led = LED.Ledger(p)
            led.append("trade", {"client_order_id": "abc"})
            self.assertTrue(led.has_client_order_id("abc"))
            self.assertFalse(led.has_client_order_id("zzz"))


class TestEstimatorsSimulation(unittest.TestCase):
    def test_home_advantage_pinned(self):
        ha58 = EST.home_advantage_points("NBA", 0.58)
        ha50 = EST.home_advantage_points("NBA", 0.50)
        self.assertGreater(ha58, ha50)
        self.assertAlmostEqual(ha50, 0.0, places=2)

    def test_disagreement_and_luck(self):
        self.assertEqual(EST.disagreement(0.6, 0.45), 0.15)
        z = EST.luck_zscore([{"p_win_expected": 0.5, "won": True}] * 20)
        self.assertGreater(z["z"], 2.0)  # 20/20 wins at p=.5 is outside noise band
        self.assertTrue(z["outside_band"])

    def test_simulation_reproducible_and_sane(self):
        a = SIM.simulate_game(6.0, 226.0, "NBA", n=2000, seed=42)
        b = SIM.simulate_game(6.0, 226.0, "NBA", n=2000, seed=42)
        self.assertEqual(a, b)
        self.assertGreater(a["p_home_win_sim"], 0.58)
        self.assertLess(a["mc_standard_error"], 0.02)


if __name__ == "__main__":
    unittest.main()

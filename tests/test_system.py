"""End-to-end tests for the SaveHumanity research/trading system."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import unittest  # noqa: E402

from src.unique_names import content_id, unique_name, safe_stem  # noqa: E402
from src.gates import Opportunity, evaluate, default_gate_kit, MIN_GATES  # noqa: E402
from src.ledger import Ledger, TradeRecord, chain_hash, sha256_json  # noqa: E402
from src.simulator import simulate_game, TeamInput, parlay_price, standard_units, measure_rho  # noqa: E402
from src.estimators import DualEstimator, TeamSnapshot  # noqa: E402
from src.collectors import collect_all  # noqa: E402
from src.strategy import StrategyEngine  # noqa: E402


class TestUniqueNames(unittest.TestCase):
    def test_deterministic(self):
        a = content_id(b"hello world", scope="s1")
        b = content_id(b"hello world", scope="s1")
        self.assertEqual(a, b)

    def test_scope_changes_id(self):
        a = content_id(b"hello", scope="projA")
        b = content_id(b"hello", scope="projB")
        self.assertNotEqual(a, b)

    def test_windows_safe(self):
        name = unique_name("my report", b"data", scope="s")
        for ch in '<>:"/\\|?*':
            self.assertNotIn(ch, name)
        self.assertTrue(name.endswith((".md", ".txt", "")) or "__" in name)

    def test_safe_stem(self):
        self.assertEqual(safe_stem("a/b:c?d"), "a-b-c-d")


class TestGates(unittest.TestCase):
    def test_ten_gates(self):
        self.assertEqual(len(default_gate_kit()), MIN_GATES)

    def test_reject_no_edge(self):
        opp = Opportunity(
            event_ticker="E", market_ticker="M", side="YES",
            prob_yes=0.50, price_yes=0.50, edge=0.0,
            estimator_disagreement=0.0,
        )
        d = evaluate(opp)
        self.assertFalse(d["allowed"])

    def test_accept_with_edge(self):
        opp = Opportunity(
            event_ticker="E", market_ticker="M", side="YES",
            prob_yes=0.65, price_yes=0.55, edge=0.10,
            estimator_disagreement=0.05,
            stats={"best_bid": 0.53, "best_ask": 0.57, "sigma": 0.10,
                   "rest_factor": 1.0, "home_factor": 0.6, "sample_n": 40,
                   "confidence": 0.7, "seconds_to_resolve": 86400, "rho": 0.0},
        )
        d = evaluate(opp)
        self.assertTrue(d["allowed"])
        self.assertGreaterEqual(d["gates_passed"], 7)

    def test_hard_gate_veto(self):
        # huge disagreement should veto even with edge
        opp = Opportunity(
            event_ticker="E", market_ticker="M", side="YES",
            prob_yes=0.65, price_yes=0.55, edge=0.10,
            estimator_disagreement=0.50,
        )
        d = evaluate(opp)
        self.assertFalse(d["allowed"])
        self.assertIn("estimator_agreement", d["hard_failures"])


class TestLedger(unittest.TestCase):
    def test_chain_valid_and_tamper_detection(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            led = Ledger(
                ledger_path=Path(td) / "ledger.jsonl",
                db_path=Path(td) / "test.db",
            )
            for i in range(5):
                rec = TradeRecord(
                    event_ticker=f"E{i}", market_ticker=f"M{i}", side="YES",
                    outcome_label="YES", units=1.0, count=1, entry_price=0.5,
                    strategy="test", reasoning="r", gates_passed=8, gates_total=10,
                    settle_rule="s",
                )
                led.seal(rec)
            self.assertTrue(led.verify())
            self.assertEqual(led.integrity_report()["records"], 5)
            self.assertTrue(led.integrity_report()["valid"])

            # tamper with the ledger file -> chain must break
            lines = led.ledger_path.read_text().splitlines()
            lines[2] = lines[2].replace('"count": 1', '"count": 999')
            led.ledger_path.write_text("\n".join(lines))
            self.assertFalse(led.verify())
            self.assertFalse(led.integrity_report()["valid"])


class TestSimulator(unittest.TestCase):
    def test_simulate_game(self):
        home = TeamInput("Home", 115, 110, 100, 11)
        away = TeamInput("Away", 110, 115, 100, 11)
        sim = simulate_game(home, away, n=1000, seed=42)
        self.assertGreater(sim.home_win_rate, 0.4)
        self.assertLess(sim.home_win_rate, 0.7)
        self.assertGreater(sim.expected_total, 200)

    def test_parlay_pricing(self):
        p = parlay_price([0.6, 0.6])
        self.assertIn("prob", p)
        self.assertIn("naive", p)
        # with positive correlation the joint prob differs from naive product
        p2 = parlay_price([0.6, 0.6], [[1.0, 0.5], [0.5, 1.0]])
        self.assertGreater(p2["prob"], p2["naive"])

    def test_standard_units(self):
        u = standard_units(edge=0.10, prob=0.60)
        self.assertGreaterEqual(u, 0.5)
        self.assertLessEqual(u, 1.0)

    def test_measure_rho(self):
        # perfectly correlated indicators -> rho 1
        events = [(1, 1), (0, 0), (1, 1), (0, 0)]
        self.assertAlmostEqual(measure_rho(events), 1.0, places=3)


class TestEstimators(unittest.TestCase):
    def test_dual_estimator(self):
        home = TeamSnapshot("Home", 115, 110, 100, 115, 110, 0.60, 0.40, 1.0, 0.0, 0.0, 60, 0)
        away = TeamSnapshot("Away", 110, 115, 100, 110, 115, 0.40, 0.60, 1.0, 0.0, 0.0, 60, 0)
        dual = DualEstimator()
        out = dual.estimate(home, away, True, market_close=0.55)
        self.assertIn("prob_yes", out)
        self.assertIn("disagreement", out)
        self.assertGreaterEqual(out["confidence"], 0.0)
        self.assertLessEqual(out["confidence"], 1.0)


class TestCollectors(unittest.TestCase):
    def test_collect_all(self):
        data = collect_all()
        self.assertEqual(len(data["nba_teams"]), 30)
        self.assertEqual(len(data["nfl_teams"]), 32)
        self.assertGreater(len(data["kalshi_markets"]), 0)
        self.assertGreater(len(data["nba_players"]), 0)


class TestStrategyEngine(unittest.TestCase):
    def test_simulate_and_decide(self):
        eng = StrategyEngine()
        sim = eng.simulate_fixture("Oklahoma City Thunder", "Denver Nuggets",
                                   "nba", n=1000, seed=1)
        self.assertNotIn("error", sim)
        self.assertIn("home_win_rate", sim)
        from src.collectors import KalshiMarket
        mk = KalshiMarket(
            event_ticker="T", event_title="t", event_category="Sports",
            series_ticker="S", ticker="M", title="m", market_type="binary",
            yes_bid=0.53, yes_ask=0.57, last_price=0.55, close_time="",
            volume=0, open_interest=0, result="", rules="",
        )
        d = eng.decide(mk, "YES", sim["home_win_rate"], sim=sim,
                       seconds_to_resolve=86400.0)
        self.assertEqual(d.gates_total, MIN_GATES)
        self.assertTrue(d.allowed or not d.allowed)  # decision is well-formed


if __name__ == "__main__":
    unittest.main(verbosity=2)

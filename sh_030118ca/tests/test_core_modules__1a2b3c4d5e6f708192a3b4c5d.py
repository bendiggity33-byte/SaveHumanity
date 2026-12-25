#!/usr/bin/env python3
"""Unit tests for sh_030118ca core modules (no external deps; deterministic)."""
import importlib.util
import json
import sys
import tempfile
import pathlib
import unittest

HERE = pathlib.Path(__file__).resolve().parent.parent


def load(mod_name, rel_path):
    spec = importlib.util.spec_from_file_location(mod_name, rel_path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


sim = load("sim", HERE / "simulation__faf309a8b0db03af.py")
vg  = load("vg",  HERE / "validation_gates__fccf2400b324d3b8.py")
tl  = load("tl",  HERE / "trade_ledger__c04f063f58d7368d.py")
rg  = load("rg",  HERE / "report_generator__dd705daec9738d2a.py")


class TestSimulation(unittest.TestCase):
    def test_home_win_prob_in_range(self):
        home = sim.TeamSeason(name="H", points_for=115.0, points_against=111.0,
                              sigma_offense=4.5, sigma_defense=4.5)
        away = sim.TeamSeason(name="A", points_for=112.0, points_against=109.0,
                              sigma_offense=4.8, sigma_defense=4.2)
        params = sim.GameParams(home=home, away=away, over_under=223.0, seed=42)
        p = sim.home_win_prob_normal(params)
        self.assertGreater(p, 0.5)  # stronger home team + home court
        self.assertLess(p, 1.0)

    def test_over_under_consistency(self):
        home = sim.TeamSeason(name="H", points_for=112.0, points_against=110.0)
        away = sim.TeamSeason(name="A", points_for=111.0, points_against=112.0)
        params = sim.GameParams(home=home, away=away, over_under=221.0, seed=42)
        over = sim.over_prob_normal(params)
        self.assertGreater(over, 0.0)
        self.assertLess(over, 1.0)

    def test_two_estimators_agree_within_reasonable_gap(self):
        home = sim.TeamSeason(name="H", points_for=115.0, points_against=110.0)
        away = sim.TeamSeason(name="A", points_for=109.0, points_against=111.0)
        params = sim.GameParams(home=home, away=away, over_under=224.0, seed=42, n_sims=1500)
        res = sim.analyze_market(params, "moneyline_home", price=0.60)
        self.assertLess(res.disagreement, 0.10)  # headline signal: estimators agree

    def test_expected_value_positive_edge(self):
        self.assertAlmostEqual(sim.expected_value_of_side(0.72, 0.62), (0.72 - 0.62) / 0.62, places=6)

    def test_parlay_rho_adjustment_increases_probability(self):
        out = sim.parlay_probability([0.65, 0.60], 0.4)
        self.assertGreater(out["rho_adjusted"], out["naive"])  # positive rho -> correlated legs win together
        self.assertAlmostEqual(out["naive"], 0.65 * 0.60, places=6)


class TestValidationGates(unittest.TestCase):
    def _ctx(self, **over):
        base = dict(event_id="demo", event_type="nba", data_timestamp_hours=1.0,
                    estimator_disagreement=0.06, out_of_sample_logloss_vs_benchmark=0.95,
                    expected_value=0.08, luck_z_score=0.5, parlay_measured_rho=0.3,
                    market_anchored_prior_ok=True, official_source_coverage=True,
                    injury_or_forecast_fresh_hours=4.0, market_price=0.62)
        base.update(over)
        return vg.EventContext(**base)

    def test_all_pass_allows_trade(self):
        out = vg.evaluate_event(self._ctx())
        self.assertTrue(out.passed)
        self.assertGreaterEqual(out.pass_fraction, 0.75)

    def test_none_critical_gate_failure_blocks_trade(self):
        out = vg.evaluate_event(self._ctx(expected_value=-0.01, data_timestamp_hours=10.0))
        self.assertFalse(out.passed)

    def test_critical_failure_blocks_trade_even_with_75pct(self):
        # 9/10 standard-standard gates pass, but a critical (data freshness) gate fails
        out = vg.evaluate_event(self._ctx(data_timestamp_hours=9.0, expected_value=0.10))
        self.assertFalse(out.passed)

    def test_stake_unit_threshold(self):
        self.assertEqual(vg.stake_unit(0.80), 1.0)
        self.assertEqual(vg.stake_unit(0.74), 0.0)


class TestLedger(unittest.TestCase):
    def test_record_and_audit(self):
        with tempfile.TemporaryDirectory() as d:
            led = tl.TradeLedger(pathlib.Path(d) / "l.jsonl")
            rec = {"event_id": "e1", "event_type": "nba", "market": "moneyline_home",
                   "side": "home", "price": 0.62, "stake": 10.0,
                   "reasoning": "test", "sources": ["https://kalshi.com/docs"]}
            r1 = led.record(rec)
            self.assertTrue(r1["accepted"])
            r2 = led.record(rec)
            self.assertFalse(r2["accepted"])
            led.settle(r1["record"]["trade_id"], "win", payout=10.0 / 0.62, roi=0.6129)
        with tempfile.TemporaryDirectory() as d2:
            led = tl.TradeLedger(pathlib.Path(d2) / "l.jsonl")
            # fresh ledger: empty audit must be clean
            self.assertEqual(led.audit()["entries"], 0)

    def test_audit_detects_missing_chain(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "l.jsonl"
            with open(p, "w") as f:
                f.write('{"type":"entry","trade_id":"x","chain_hash":"tampered"}\n')
            audit = tl.TradeLedger(p).audit()
            self.assertFalse(audit["chain_ok"])


class TestReportGenerator(unittest.TestCase):
    def test_summary_contains_rankings(self):
        sample = [{"trade_id": "a", "event_id": "e1", "event_type": "nba",
                   "market": "over", "side": "over", "price": 0.55, "stake": 10.0,
                   "status": "settled", "roi": 0.4}]
        text = rg.trade_summary_report(sample)
        self.assertIn("Best-performing trades", text)
        self.assertIn("Ranking by event type", text)
        self.assertIn("Questions", text)


if __name__ == "__main__":
    unittest.main()

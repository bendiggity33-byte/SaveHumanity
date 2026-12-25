#!/usr/bin/env python3
"""Standard-library tests for the isolated research module."""
from __future__ import annotations

import base64
import copy
import json
import tempfile
import unittest
from pathlib import Path

from research_core__3810383b529b import (
    BetaBinomialEstimator,
    HashChainLedger,
    NormalMarginEstimator,
    OfficialResultStore,
    PreregistrationStore,
    analyze_time_price,
    assess_opportunity,
    combine_estimators,
    estimate_pair,
    evaluate_validation_gates,
    generate_trade_report,
    market_anchored_prior,
    measured_home_win_rate,
    parlay_price,
    save_injury_pdf,
    simulate_game,
    simulate_player_prop,
    team_luck_z_score,
    unique_filename,
)
from kalshi_demo__7c57a83984d0 import DemoClientError, KalshiDemoClient
from research_cli__c6d2f1480360 import run_demo


def make_history(count: int = 40, verified: bool = False) -> list[dict]:
    teams = ["Test Alpha", "Test Beta", "Test Gamma", "Test Delta"]
    games = []
    for index in range(count):
        home = teams[index % 4]
        away = teams[(index + 1) % 4]
        home_score = 100 + (index * 3) % 13 + (4 if index % 2 == 0 else 0)
        away_score = 96 + (index * 5) % 17
        games.append({
            "event_id": f"TEST-HIST-{index}",
            "date": "2026-12-01",
            "home_team": home,
            "away_team": away,
            "home_score": home_score,
            "away_score": away_score,
            "status": "final",
            "source_verified": verified,
            "synthetic": not verified,
            "source_url": "https://official.example.test/results" if verified else "synthetic-test-fixture",
        })
    return games


def passing_context() -> dict:
    now = "2026-12-25T21:00:00Z"
    return {
        "event": {
            "event_id": "TEST-VERIFIED-EVENT",
            "event_type": "full_game",
            "home_team": "Test Alpha",
            "away_team": "Test Beta",
            "target_team": "Test Alpha",
            "source_verified": True,
            "synthetic": False,
            "data_timestamp": now,
            "settled": False,
            "final_score_verified": False,
        },
        "games": make_history(verified=True),
        "model": {
            "blended_probability": 0.80,
            "disagreement": 0.02,
            "signal_strength": "high",
            "luck_z_score": {"z_score": 0.5},
        },
        "market": {"yes_price_cents": 50, "volume": 1000, "open_interest": 500},
        "backtest": {"out_of_sample": True, "source_verified": True, "sample_size": 40, "log_loss": 0.50, "roi": 0.10, "synthetic": False},
        "risk": {"max_units": 1, "max_notional_usd": 10},
        "side": "YES",
        "side_probability": 0.80,
        "expected_value": 0.30,
        "units": 1.0,
        "now": now,
    }


class ResearchCoreTests(unittest.TestCase):
    def test_unique_names_are_stable_windows_safe_and_distinct(self):
        first = unique_filename("My Report: final?.md")
        second = unique_filename("My Report: final?.md")
        other = unique_filename("My Report: final!.md")
        self.assertEqual(first, second)
        self.assertNotEqual(first, other)
        self.assertRegex(first, r"^[A-Za-z0-9_.-]+__[0-9a-f]{12}\.md$")
        self.assertNotIn(":", first)
        self.assertNotIn("?", first)
        self.assertLessEqual(len(first), 180)

    def test_two_estimators_and_disagreement_are_published(self):
        games = make_history()
        pair = estimate_pair(games, "Test Alpha", True)
        self.assertEqual(len(pair["estimators"]), 2)
        self.assertEqual(pair["estimators"][0]["name"], BetaBinomialEstimator.name)
        self.assertEqual(pair["estimators"][1]["name"], NormalMarginEstimator.name)
        self.assertEqual(pair["measured_home_win_rate"], measured_home_win_rate(games))
        self.assertGreaterEqual(pair["disagreement"], 0)
        self.assertIn(pair["signal_strength"], {"high", "medium", "low"})
        self.assertAlmostEqual(sum(pair["weights"]), 1.0)
        luck = team_luck_z_score(games, "Test Alpha")
        self.assertIn("z_score", luck)
        self.assertEqual(luck["noise_band"], [-2.0, 2.0])

    def test_combine_uses_measured_log_loss_when_available(self):
        estimates = [
            {"probability": 0.7, "log_loss": 0.5},
            {"probability": 0.9, "log_loss": 0.1},
        ]
        combined = combine_estimators(estimates)
        self.assertEqual(combined["weighting_method"], "out_of_sample_log_loss")
        self.assertGreater(combined["weights"][1], combined["weights"][0])
        self.assertAlmostEqual(combined["disagreement"], 0.2)

    def test_player_simulation_uses_current_and_career_inputs(self):
        stats = {
            "synthetic": True,
            "source_verified": False,
            "current_season": {"points_per_game": 20, "points_std": 4},
            "career_season": {"points_per_game": 10, "points_std": 6},
        }
        result = simulate_player_prop(stats, 15.5, "over", iterations=1000, seed=42)
        repeated = simulate_player_prop(stats, 15.5, "over", iterations=1000, seed=42)
        self.assertEqual(result, repeated)
        self.assertAlmostEqual(result["input_summary"]["weighted_points_per_game"], 17.0)
        self.assertTrue(result["synthetic"])
        self.assertFalse(result["source_verified"])
        self.assertAlmostEqual(result["over_probability"] + result["under_probability"] + result["push_probability"], 1.0)

    def test_game_simulation_is_reproducible_and_marks_synthetic_data(self):
        games = make_history()
        kwargs = dict(home_team="Test Alpha", away_team="Test Beta", iterations=500, seed=9)
        first = simulate_game(games, **kwargs)
        second = simulate_game(games, **kwargs)
        self.assertEqual(first, second)
        self.assertTrue(first["synthetic"])
        self.assertFalse(first["source_verified"])
        self.assertGreaterEqual(first["target_win_probability"], 0)
        self.assertLessEqual(first["target_win_probability"], 1)

    def test_ten_gates_and_75_percent_policy(self):
        context = passing_context()
        result = evaluate_validation_gates(context)
        self.assertEqual(len(result["gates"]), 10)
        self.assertEqual(result["passed"], 10)
        self.assertTrue(result["eligible"])
        # Two non-mandatory failures still leave exactly 80%, which is eligible.
        context["games"] = context["games"][:2]
        context["model"]["disagreement"] = 0.20
        result = evaluate_validation_gates(context)
        self.assertEqual(result["passed"], 8)
        self.assertEqual(result["passed_ratio"], 0.8)
        self.assertTrue(result["eligible"])
        # Provenance is mandatory even when the numerical ratio remains high.
        context["event"]["source_verified"] = False
        result = evaluate_validation_gates(context)
        self.assertFalse(result["eligible"])
        self.assertFalse(result["mandatory_gates_passed"])
        self.assertIn("G01_verified_provenance", result["failed_gate_ids"])

    def test_away_target_yes_team_probability_mapping(self):
        event = {
            "event_id": "AWAY-TEST", "home_team": "Test Alpha", "away_team": "Test Beta",
            "target_team": "Test Beta", "target_is_home": False, "yes_team": "Test Alpha",
            "source_verified": True, "synthetic": False, "data_timestamp": "2026-12-25T21:00:00Z",
            "settled": False, "final_score_verified": False,
        }
        model = {
            "blended_probability": 0.70, "disagreement": 0.01,
            "measured_home_win_rate": 0.55, "signal_strength": "high",
        }
        assessment = assess_opportunity(
            event, make_history(verified=True), {"yes_price_cents": 50, "volume": 1000, "open_interest": 500},
            model=model, now="2026-12-25T21:00:00Z",
        )
        self.assertAlmostEqual(assessment["target_probability"], 0.70)
        self.assertAlmostEqual(assessment["yes_probability"], 0.30)
        self.assertAlmostEqual(assessment["side_probability"], 0.30)

    def test_simulation_provenance_and_divergence_are_gated(self):
        context = passing_context()
        context["simulation"] = {"source_verified": False, "synthetic": True, "iterations": 2000}
        context["model"]["simulation_disagreement"] = 0.20
        result = evaluate_validation_gates(context)
        self.assertIn("G01_verified_provenance", result["failed_gate_ids"])
        self.assertIn("G03_estimator_disagreement", result["failed_gate_ids"])
        self.assertFalse(result["eligible"])

    def test_missing_price_and_empty_history_fail_mandatory_gates(self):
        context = passing_context()
        context["side"] = "NO"
        context["market"] = {"volume": 1000, "open_interest": 500}
        result = evaluate_validation_gates(context)
        self.assertIn("G06_risk_limit", result["failed_gate_ids"])
        self.assertFalse(result["eligible"])
        empty = passing_context()
        empty["games"] = []
        result = evaluate_validation_gates(empty)
        self.assertIn("G01_verified_provenance", result["failed_gate_ids"])
        self.assertFalse(result["eligible"])

    def test_synthetic_backtest_cannot_pass_out_of_sample_gate(self):
        context = passing_context()
        context["backtest"]["synthetic"] = True
        result = evaluate_validation_gates(context)
        self.assertIn("G07_out_of_sample_performance", result["failed_gate_ids"])
        self.assertFalse(result["eligible"])

    def test_assessment_has_reasoning_and_never_places_an_order(self):
        event = {
            "event_id": "SYNTH-ASSESSMENT", "event_type": "full_game", "sport": "NBA",
            "home_team": "Test Alpha", "away_team": "Test Beta", "target_team": "Test Alpha",
            "source_verified": False, "synthetic": True, "data_timestamp": "2026-12-25T21:00:00Z",
            "settled": False, "final_score_verified": False,
        }
        assessment = assess_opportunity(
            event, make_history(), {"yes_price_cents": 50, "volume": 1000, "open_interest": 500},
            backtest={"out_of_sample": True, "sample_size": 40, "log_loss": 0.5, "roi": 0.1},
            risk={"max_units": 1, "max_notional_usd": 10}, now="2026-12-25T21:00:00Z",
        )
        self.assertEqual(assessment["decision"], "REJECT")
        self.assertEqual(assessment["units"], 0)
        self.assertTrue(assessment["demo_only"])
        self.assertTrue(assessment["reasoning"])
        self.assertTrue(assessment["concerns"])
        self.assertIn("Not entered", assessment["entry_reason"])

    def test_time_price_parlay_and_market_prior(self):
        observations = [
            {"event_id": "E", "timestamp": "2026-12-25T20:00:00Z", "price_cents": 50},
            {"event_id": "E", "timestamp": "2026-12-25T20:10:00Z", "price_cents": 61},
            {"event_id": "E", "timestamp": "2026-12-25T20:20:00Z", "price_cents": 55},
        ]
        analysis = analyze_time_price(observations)
        self.assertEqual(analysis["observations"], 3)
        self.assertEqual(len(analysis["jumps"]), 1)
        self.assertEqual(analysis["jumps"][0]["change_cents"], 11)
        self.assertIn("unverified", analysis["jumps"][0]["cause_status"])
        parlay = parlay_price([0.6, 0.7], 0.25)
        self.assertAlmostEqual(parlay["naive_product"], 0.42)
        self.assertNotEqual(parlay["correlated_estimate"], parlay["naive_product"])
        prior = market_anchored_prior(0.7, 60, 0.5, 0.2)
        self.assertAlmostEqual(prior["model_weight"] + prior["closing_weight"], 1.0)
        self.assertGreater(prior["closing_weight"], prior["model_weight"])

    def test_ledger_tamper_detection_and_settlement_rules(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ledger.jsonl"
            ledger = HashChainLedger(path)
            ledger.append("test", {"value": 1})
            ledger.append("test", {"value": 2})
            self.assertTrue(ledger.verify()["valid"])
            lines = path.read_text(encoding="utf-8").splitlines()
            changed = json.loads(lines[0])
            changed["payload"]["value"] = 999
            lines[0] = json.dumps(changed)
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            self.assertFalse(ledger.verify()["valid"])

            settlement_ledger = HashChainLedger(Path(directory) / "settlement.jsonl")
            published = settlement_ledger.publish_pick({"event_id": "E", "side": "YES"})
            with self.assertRaises(ValueError):
                settlement_ledger.settle_pick(published["pick_hash"], {"official_final": {"source_verified": False}})
            settled = settlement_ledger.settle_pick(published["pick_hash"], {
                "outcome": "win",
                "official_final": {"source_verified": True, "home_score": 101, "away_score": 99},
            })
            self.assertTrue(settled["verification"]["valid"])

    def test_preregistration_official_results_and_injury_pdfs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            store = PreregistrationStore(root / "prereg")
            strategy = {"strategy_id": "test-strategy", "signal": "test", "thresholds": {"x": 1}, "universe": ["E"], "settlement_rule": "official final YES/NO"}
            frozen = store.freeze(strategy)
            self.assertTrue(store.verify(frozen))
            frozen_again = store.freeze(strategy)
            self.assertTrue(frozen_again["already_frozen"])
            self.assertEqual(frozen["path"], frozen_again["path"])
            self.assertTrue(store.verify(frozen_again))

            results = OfficialResultStore(root / "results.jsonl")
            result = {
                "event_id": "E", "date": "2026-12-25", "home_team": "A", "away_team": "B",
                "home_score": 100, "away_score": 90, "quarter_scores": {"home": [25, 25, 25, 25], "away": [20, 20, 20, 30]},
                "status": "final", "source_verified": True, "source_url": "https://official.example.test/final",
            }
            results.record_result(result)
            results.record_result({**result, "home_score": 101})
            self.assertEqual(len(results.rows()), 1)
            with self.assertRaises(ValueError):
                results.record_result({**result, "event_id": "BAD", "source_verified": False})

            pdf_one = save_injury_pdf(root / "injuries", "report.pdf", b"%PDF-1.4\none", "2026-12-25T20:00:00Z", "https://official.example.test/injury")
            pdf_two = save_injury_pdf(root / "injuries", "report.pdf", b"%PDF-1.4\ntwo", "2026-12-25T21:00:00Z", "https://official.example.test/injury")
            self.assertNotEqual(pdf_one["path"], pdf_two["path"])
            self.assertNotEqual(pdf_one["sha256"], pdf_two["sha256"])
            self.assertTrue(pdf_one["path"].endswith(".pdf"))
            pdf_three = save_injury_pdf(root / "injuries", "report.pdf", b"%PDF-1.4\none", "2026-12-25T22:00:00Z", "https://official.example.test/injury")
            self.assertNotEqual(pdf_one["path"], pdf_three["path"])
            self.assertTrue(Path(pdf_three["path"]).exists())

    def test_report_contains_rankings_questions_and_limitations(self):
        context = passing_context()
        assessment = assess_opportunity(
            context["event"], context["games"], context["market"], backtest=context["backtest"],
            risk=context["risk"], now=context["now"],
        )
        report = generate_trade_report([assessment], generated_at=context["now"])
        self.assertIn("TRADE ANALYSIS & STRATEGY RESEARCH", report)
        self.assertIn("Ranked trades and assessments", report)
        self.assertIn("Event-type ranking", report)
        self.assertIn("Questions to answer", report)
        self.assertIn("Limitations and flagged for review", report)
        self.assertIn("No real-money trades", report)


class DemoClientTests(unittest.TestCase):
    def test_demo_host_guard_and_get_only_guard(self):
        with self.assertRaises(DemoClientError):
            KalshiDemoClient(base_url="https://external-api.kalshi.com/trade-api/v2")
        client = KalshiDemoClient(key_id="test", private_key_pem="", signer=lambda _: b"x" * 64)
        with self.assertRaises(DemoClientError):
            client.request("POST", "/portfolio/orders")
        self.assertFalse(hasattr(client, "place_order"))

    def test_ed25519_pre_sign_text_and_base64_signature(self):
        messages = []
        def signer(message):
            messages.append(message)
            return b"\x01" * 64
        client = KalshiDemoClient(key_id="test-key", private_key_pem="", signer=signer)
        headers = client.signed_headers("GET", "/trade-api/v2/portfolio/orders?limit=5", timestamp="1703123456789")
        self.assertEqual(messages, [b"1703123456789GET/trade-api/v2/portfolio/orders"])
        self.assertEqual(base64.b64decode(headers["KALSHI-ACCESS-SIGNATURE"]), b"\x01" * 64)
        self.assertEqual(headers["KALSHI-ACCESS-TIMESTAMP"], "1703123456789")

    def test_read_only_request_and_missing_credentials(self):
        captured = {}
        class Response:
            status = 200
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self): return b'{"balance": 100}'
        def opener(request, timeout):
            captured["url"] = request.full_url
            captured["headers"] = request.headers
            return Response()
        client = KalshiDemoClient(key_id="test", private_key_pem="", signer=lambda _: b"x" * 64, opener=opener)
        result = client.request("GET", "/portfolio/orders", params={"limit": 5}, timestamp="1703123456789")
        self.assertEqual(result["status"], "success")
        self.assertIn("limit=5", captured["url"])
        self.assertNotIn("place_order", dir(client))
        missing = KalshiDemoClient(key_id="", private_key_pem="")
        self.assertEqual(missing.auth_check()["status"], "skipped")


class EndToEndTests(unittest.TestCase):
    def test_synthetic_demo_writes_report_dashboard_and_valid_ledger(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = run_demo(root / "fixture.json", root / "artifacts")
            self.assertEqual(result["status"], "synthetic_demo_complete")
            self.assertEqual(result["orders_placed"], 0)
            self.assertTrue(result["ledger_valid"])
            self.assertTrue(Path(result["report"]).exists())
            dashboard = Path(result["dashboard"]).read_text(encoding="utf-8")
            self.assertIn("Projection", dashboard)
            self.assertIn("Bet", dashboard)
            self.assertIn("Synthetic fixture", dashboard)
            manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
            self.assertFalse(manifest["source_verified"])
            self.assertEqual(manifest["orders_placed"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)

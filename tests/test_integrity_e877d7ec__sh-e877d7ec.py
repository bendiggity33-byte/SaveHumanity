"""Offline regression tests for arena/e877d7ec-savehumanity (issue #122).

These tests use temporary ledgers and fake/offline clients.  They never read or
write the shared data/LEDGER.jsonl and never submit a real order.
"""
from __future__ import annotations

import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import Mock, patch

from savehumanity_534a81c9.analysis import analyse_trades, trade_pnl
from savehumanity_534a81c9.config import KalshiConfig, RiskConfig, Settings
from savehumanity_534a81c9.kalshi_client import KalshiDemoClient
from savehumanity_534a81c9.ledger import Ledger, fill_evidence
from savehumanity_534a81c9.pipeline import (_evaluate_opportunity, _merged_records,
                                             _settle_record, settle_from_feed)
from savehumanity_534a81c9.strategies import confidence_units, contracts_for_units


NOW = datetime(2026, 12, 26, 12, tzinfo=timezone.utc)
RANGES = [
    {"start": "0.0000", "end": "0.0100", "step": "0.0001"},
    {"start": "0.0100", "end": "0.9900", "step": "0.0010"},
    {"start": "0.9900", "end": "1.0000", "step": "0.0001"},
]


def gate_context() -> dict:
    return {
        "retrieved_at_iso": NOW.isoformat(), "provenance_ok": True,
        "edge": 0.20, "ev_per_contract": 0.20,
        "estimator_disagreement": 0.02, "luck_z_home": 0.0,
        "luck_z_away": 0.0, "injury_status_known": True,
        "rest_diff_days": 0, "travel_miles_diff": 0,
        "spread_dollars": 0.01, "open_interest": 100,
        "daily_risk_units_after": 0,
    }


def evaluation(**overrides) -> dict:
    record = {
        "pick_id": "pick-1", "event_label": "NBA: Away @ Home (2026-12-26)",
        "strategy_id": "SH-TEST", "event_family": "NBA_FULL_GAME",
        "ticker": "T-1", "decision": "TRADE", "side": "yes",
        "price_dollars": 0.50, "contracts": 10, "units": 1.0,
        "model_prob": 0.80, "market_prob": 0.50, "mode": "live",
        "client_order_id": "client-1", "order_status": "SENT",
        "order_response": {"order_id": "order-1", "fill_count": "10.00",
                           "remaining_count": "0.00"},
    }
    record.update(overrides)
    return record


class IntegrityTestCase(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.ledger = Ledger(Path(self.temp.name))
        self.settings = Settings(kalshi=KalshiConfig(key_id="test", private_key_pem="test"))
        self.client = KalshiDemoClient(self.settings.kalshi)

    def tearDown(self):
        self.temp.cleanup()

    def add_attempt(self, record: dict, status: str = "SENT", response: dict | None = None):
        self.ledger.log_order_attempt({
            "client_order_id": record["client_order_id"], "ticker": record["ticker"],
            "status": status, "body": {"count": str(record["contracts"])},
            "response": response if response is not None else record.get("order_response", {}),
        })

    def test_hard_cap_cannot_be_overridden_by_risk_config(self):
        risk = RiskConfig(max_units_per_event=2.0)
        sized = confidence_units(0.95, 0.50, 0.01, risk)
        self.assertLessEqual(sized["units"], 1.0)
        contracts = contracts_for_units(2.0, 10000.0, 0.50, risk)
        self.assertLessEqual(contracts["units"], 1.0)
        self.assertLessEqual(contracts["actual_risk_dollars"], 100.0)

    def test_invalid_price_is_logged_without_place_order(self):
        calls = []
        self.client.place_order = lambda *args, **kwargs: calls.append((args, kwargs))
        record = _evaluate_opportunity(
            ledger=self.ledger, settings=self.settings, client=self.client,
            label="NBA: Away @ Home (2026-12-26)", strategy_id="SH-TEST",
            family="NBA_FULL_GAME", ticker="T-1", side="yes",
            p_model_side=0.80, market_p_side=0.50, price=0.545,
            disagreement=0.02, confidence_tier="HIGH_AGREEMENT",
            gate_ctx=gate_context(), as_of=NOW, mode="live", bankroll=1000.0,
            daily_units_used=0.0)
        self.assertEqual(record["order_status"], "INVALID_PRICE_PREVALIDATED")
        self.assertFalse(record["price_validation"]["valid"])
        self.assertEqual(calls, [])
        self.assertEqual(len(self.ledger.order_attempts()), 1)

    def test_direct_order_boundary_validates_before_any_transport(self):
        client = KalshiDemoClient(KalshiConfig(key_id="k", private_key_pem="x", live_demo=True))
        client._request = Mock(return_value={"order_id": "order-1"})
        body = {"ticker": "T-1", "client_order_id": "direct-1", "side": "bid",
                "count": "10", "price": "0.5450"}
        with self.assertRaisesRegex(ValueError, "invalid order price"):
            client.place_order(body)
        client._request.assert_not_called()

        # The same final body is valid on a market with a 0.001 grid.  A
        # direct caller must be able to supply those ranges without the
        # pipeline's prevalidation, and there is still exactly one attempt.
        response = client.place_order(body, price_ranges=RANGES)
        self.assertEqual(response["order_id"], "order-1")
        self.assertEqual(client._request.call_count, 1)
        self.assertEqual(client._request.call_args.args[0], "POST")

    def test_order_boundary_rejects_oversized_sizer_output(self):
        calls = []
        self.client.place_order = lambda *args, **kwargs: calls.append((args, kwargs))
        with patch("savehumanity_534a81c9.pipeline.confidence_units",
                   return_value={"units": 2.0}):
            record = _evaluate_opportunity(
                ledger=self.ledger, settings=self.settings, client=self.client,
                label="NBA: Away @ Home (2026-12-26)", strategy_id="SH-TEST-CAP",
                family="NBA_FULL_GAME", ticker="T-CAP", side="yes",
                p_model_side=0.80, market_p_side=0.50, price=0.50,
                disagreement=0.02, confidence_tier="HIGH_AGREEMENT",
                gate_ctx=gate_context(), as_of=NOW, mode="live", bankroll=1000.0,
                daily_units_used=0.0)
        self.assertEqual(record["decision"], "NO_TRADE")
        self.assertEqual(record["units"], 0.0)
        self.assertEqual(record["contracts"], 0)
        self.assertEqual(calls, [])

    def test_exact_repeat_is_duplicate_prevented_without_second_post(self):
        calls = []

        def dry_place(*args, **kwargs):
            calls.append((args, kwargs))
            return {"dry_run": True}

        self.client.place_order = dry_place
        kwargs = dict(
            ledger=self.ledger, settings=self.settings, client=self.client,
            label="NBA: Away @ Home (2026-12-26)", strategy_id="SH-TEST-DUP",
            family="NBA_FULL_GAME", ticker="T-DUP", side="yes",
            p_model_side=0.80, market_p_side=0.50, price=0.50,
            disagreement=0.02, confidence_tier="HIGH_AGREEMENT",
            gate_ctx=gate_context(), as_of=NOW, mode="live", bankroll=1000.0,
            daily_units_used=0.0)
        first = _evaluate_opportunity(**kwargs)
        second = _evaluate_opportunity(**kwargs)
        self.assertEqual(first["order_status"], "DRY_RUN")
        self.assertEqual(second["order_status"], "DUPLICATE_PREVENTED")
        self.assertEqual(len(calls), 1)

    def test_final_yes_book_price_is_validated_after_no_conversion(self):
        # 0.04 is on this asymmetric grid, but the YES-book ask 0.96 is not.
        asymmetric = [{"start": "0.01", "end": "0.99", "step": "0.03"}]
        calls = []
        self.client.place_order = lambda *args, **kwargs: calls.append((args, kwargs))
        record = _evaluate_opportunity(
            ledger=self.ledger, settings=self.settings, client=self.client,
            label="NBA: Away @ Home (2026-12-26)", strategy_id="SH-TEST-NO",
            family="NBA_FULL_GAME", ticker="T-2", side="no",
            p_model_side=0.80, market_p_side=0.04, price=0.04,
            disagreement=0.02, confidence_tier="HIGH_AGREEMENT",
            gate_ctx=gate_context(), as_of=NOW, mode="live", bankroll=1000.0,
            daily_units_used=0.0, price_ranges=asymmetric)
        self.assertEqual(record["order_status"], "INVALID_PRICE_PREVALIDATED")
        self.assertEqual(calls, [])
        self.assertEqual(record["final_order_price_grid_validation"]["valid"], False)

    def test_market_specific_subpenny_grid_is_enforced(self):
        self.assertTrue(KalshiDemoClient.validate_price(0.005, RANGES)["valid"])
        self.assertFalse(KalshiDemoClient.validate_price(0.00504, RANGES)["valid"])
        self.assertFalse(KalshiDemoClient.validate_price(0.545)["valid"])
        self.assertTrue(KalshiDemoClient.validate_price(0.55)["valid"])

    def test_dry_run_cannot_settle(self):
        record = evaluation(order_status="DRY_RUN",
                            order_response={"dry_run": True, "would_send": {}})
        self.add_attempt(record, status="DRY_RUN", response=record["order_response"])
        self.ledger.log_evaluation(record)
        result = _settle_record(self.ledger, record, True, self.settings,
                                {"source": "verified_final", "verified_final": True})
        self.assertFalse(result["settlement_eligible"])
        self.assertFalse(any(e["type"] == "PICK_SETTLED" for e in self.ledger.entries))
        self.assertTrue(any(e["type"] == "SETTLEMENT_BLOCKED" for e in self.ledger.entries))

    def test_remaining_zero_is_not_fill_evidence_for_canceled_or_unknown_status(self):
        self.assertFalse(fill_evidence({"order_id": "o", "remaining_count": "0",
                                        "status": "canceled"}, 10)["full_fill"])
        self.assertFalse(fill_evidence({"order_id": "o", "remaining_count": "0"}, 10)["full_fill"])
        self.assertTrue(fill_evidence({"order_id": "o", "remaining_count": "0",
                                       "status": "executed"}, 10)["full_fill"])

    def test_canceled_or_unknown_status_cannot_use_complete_quantity_fields(self):
        for status in ("canceled", "unknown", "resting"):
            evidence = fill_evidence({"order_id": "o", "status": status,
                                      "fill_count": "10.00", "remaining_count": "0.00"}, 10)
            self.assertFalse(evidence["full_fill"], status)
            self.assertIn("status", evidence["reason"])

    def test_zero_fill_cannot_settle_even_with_order_id(self):
        record = evaluation(order_response={"order_id": "order-1", "fill_count": "0.00",
                                            "remaining_count": "10.00"})
        self.add_attempt(record)
        self.ledger.log_evaluation(record)
        result = _settle_record(self.ledger, record, True, self.settings,
                                {"source": "verified_final", "verified_final": True})
        self.assertFalse(result["settlement_eligible"])
        self.assertFalse(any(e["type"] == "PICK_SETTLED" for e in self.ledger.entries))

    def test_conflicting_sent_attempts_do_not_guess_settlement(self):
        record = evaluation()
        self.add_attempt(record)
        self.add_attempt(record, response={"order_id": "order-1", "fill_count": "0.00",
                                           "remaining_count": "10.00"})
        result = _settle_record(self.ledger, record, True, self.settings,
                                {"source": "verified_final", "verified_final": True})
        self.assertFalse(result["settlement_eligible"])
        self.assertIn("conflicting", result["settlement_block_reason"])

    def test_partial_fill_is_flagged_not_full_position_pnl(self):
        record = evaluation(order_response={"order_id": "order-1", "fill_count": "4.00",
                                            "remaining_count": "6.00"})
        self.add_attempt(record)
        result = _settle_record(self.ledger, record, True, self.settings,
                                {"source": "verified_final", "verified_final": True})
        self.assertFalse(result["settlement_eligible"])
        self.assertIn("partial", result["settlement_block_reason"])

    def test_full_fill_and_verified_final_can_settle(self):
        record = evaluation()
        self.add_attempt(record)
        self.ledger.log_evaluation(record)
        result = _settle_record(self.ledger, record, True, self.settings,
                                {"source": "verified_final", "verified_final": True})
        self.assertTrue(result["settlement_eligible"])
        self.assertTrue(result["pnl"]["settled"])
        self.assertTrue(result["pnl"]["realized"])
        self.assertEqual(result["pnl"]["pnl_dollars"], 4.825)
        self.assertEqual(len([e for e in self.ledger.entries if e["type"] == "PICK_SETTLED"]), 1)

    def test_authenticated_fp_readback_can_confirm_a_later_fill(self):
        record = evaluation(order_response={"order_id": "order-1", "fill_count": "0.00",
                                            "remaining_count": "10.00"})
        self.add_attempt(record)
        self.ledger.log_evaluation(record)

        class ReadbackClient:
            def get_order(self, order_id, ticker=None):
                return {"order_id": order_id, "fill_count_fp": "10.00",
                        "remaining_count_fp": "0.00", "initial_count_fp": "10.00"}

            def get_fills(self, order_id):
                return {"fills": [{"order_id": order_id, "count_fp": "10.00"}]}

            def place_order(self, *args, **kwargs):
                raise AssertionError("settlement reconciliation must not POST")

        result = _settle_record(self.ledger, record, True, self.settings,
                                {"source": "verified_final", "verified_final": True},
                                client=ReadbackClient())
        self.assertTrue(result["settlement_eligible"])
        self.assertEqual(result["settlement_evidence"]["filled_count"], 10.0)
        merged = _merged_records(self.ledger, self.settings)
        self.assertEqual(analyse_trades(merged)["settled"], 1)

    def test_readback_error_leaves_settlement_blocked(self):
        record = evaluation(order_response={"order_id": "order-1", "fill_count": "0.00",
                                            "remaining_count": "10.00"})
        self.add_attempt(record)

        class FailedReadback:
            def get_order(self, order_id, ticker=None):
                raise RuntimeError("read unavailable")

        result = _settle_record(self.ledger, record, True, self.settings,
                                {"source": "verified_final", "verified_final": True},
                                client=FailedReadback())
        self.assertFalse(result["settlement_eligible"])
        self.assertTrue(any(e["type"] == "ORDER_VERIFICATION_ERROR"
                            for e in self.ledger.entries))

    def test_verified_final_provenance_is_required_for_feed_settlement(self):
        record = evaluation()
        self.add_attempt(record)
        self.ledger.log_evaluation(record)
        row = {"home_team": "Home", "away_team": "Away", "date": "2026-12-26",
               "home_score": 110, "away_score": 100, "source_url": "https://official.example/final",
               "verified_final": False, "retrieved_at": NOW.isoformat(), "sha256": "abc"}
        self.assertEqual(settle_from_feed(self.ledger, self.settings, [row]), 0)
        self.assertFalse(any(e["type"] == "PICK_SETTLED" for e in self.ledger.entries))
        row["verified_final"] = True
        self.assertEqual(settle_from_feed(self.ledger, self.settings, [row]), 1)
        self.assertTrue(any(e["type"] == "PICK_SETTLED" for e in self.ledger.entries))

    def test_oversized_units_block_settlement_boundary(self):
        record = evaluation(units=1.5)
        self.add_attempt(record)
        result = _settle_record(self.ledger, record, True, self.settings,
                                {"source": "verified_final", "verified_final": True})
        self.assertFalse(result["settlement_eligible"])
        self.assertIn("1.0", result["settlement_block_reason"])

    def test_synthetic_fixture_settlement_is_not_realized(self):
        record = evaluation(event_label="New York (SYN) @ Boston (SYN) (2026-12-26)",
                            mode="sample", order_status="DRY_RUN",
                            order_response={"dry_run": True})
        self.add_attempt(record, status="DRY_RUN", response=record["order_response"])
        self.ledger.log_evaluation(record)
        result = _settle_record(self.ledger, record, True, self.settings,
                                outcome_evidence={"source": "SYNTHETIC_FIXTURE",
                                                  "verified_final": "fixture_only"})
        self.assertTrue(result["pnl"]["settled"])
        self.assertFalse(result["pnl"]["realized"])
        analysis = analyse_trades([result])
        self.assertEqual(analysis["settled"], 0)
        self.assertEqual(analysis["settled_audit_excluded"], 1)
        self.assertEqual(analysis["ranked_trades_best_first"], [])

    def test_realized_analysis_excludes_invalid_and_synthetic_history(self):
        valid = evaluation(pick_id="valid", outcome_yes=True,
                           outcome_evidence={"source": "official_results_feed",
                                             "verified_final": True})
        valid["pnl"] = trade_pnl("TRADE", "yes", 0.50, 10, True)
        valid["settlement_eligible"] = True
        dry = evaluation(pick_id="dry", order_status="DRY_RUN")
        dry["pnl"] = trade_pnl("TRADE", "yes", 0.50, 10, True)
        dry["settlement_eligible"] = False
        synthetic = evaluation(pick_id="syn", event_label="A (SYN) @ B (SYN) (2026-12-26)",
                               mode="sample")
        synthetic["pnl"] = trade_pnl("TRADE", "yes", 0.50, 10, True)
        synthetic["settlement_eligible"] = False
        analysis = analyse_trades([valid, dry, synthetic])
        self.assertEqual(analysis["settled"], 1)
        self.assertEqual(analysis["settled_audit_excluded"], 2)
        self.assertEqual(len(analysis["ranked_trades_best_first"]), 1)
        self.assertEqual(analysis["ranked_trades_best_first"][0]["event_label"], valid["event_label"])

    def test_verified_final_provenance_is_enforced_at_settlement_boundary(self):
        record = evaluation()
        self.add_attempt(record)
        self.ledger.log_evaluation(record)
        result = _settle_record(self.ledger, record, True, self.settings,
                                outcome_evidence={"source": "official_results_feed",
                                                  "verified_final": False})
        self.assertFalse(result["settlement_eligible"])
        self.assertIn("provenance", result["settlement_block_reason"])
        self.assertFalse(any(e["type"] == "PICK_SETTLED" for e in self.ledger.entries))

    def test_direct_ledger_settlement_requires_stored_evaluation_and_outcome_proof(self):
        record = evaluation()
        self.add_attempt(record)
        # No EVALUATION is stored yet: even a complete-looking outcome cannot
        # create a realized settlement through the low-level ledger method.
        outcome = {
            "outcome_yes": True, "settlement_eligible": True,
            "settlement_class": "REALIZED",
            "outcome_evidence": {"source": "official_results_feed", "verified_final": True},
            "pnl": {"settled": True, "realized": True},
        }
        with self.assertRaisesRegex(ValueError, "stored EVALUATION"):
            self.ledger.settle_pick(record["pick_id"], outcome, record=record)
        self.ledger.log_evaluation(record)
        with self.assertRaisesRegex(ValueError, "final-outcome provenance"):
            self.ledger.settle_pick(record["pick_id"], {**outcome, "outcome_evidence": {}})
        unfilled = evaluation(pick_id="pick-2", client_order_id="client-2")
        self.ledger.log_evaluation(unfilled)
        with self.assertRaisesRegex(ValueError, "order/fill"):
            self.ledger.settle_pick(unfilled["pick_id"], outcome, record=unfilled)
        # With the matching SENT/full-fill attempt and explicit final proof,
        # the direct boundary accepts the same evidence the pipeline uses.
        entry = self.ledger.settle_pick(record["pick_id"], outcome, record=record)
        self.assertEqual(entry["type"], "PICK_SETTLED")
        self.assertTrue(self.ledger.verify()["ok"])

    def test_settled_pnl_without_final_proof_is_audit_only(self):
        record = evaluation()
        self.add_attempt(record)
        self.ledger.log_evaluation(record)
        pnl = trade_pnl("TRADE", "yes", 0.50, 10, True)
        # Simulate an immutable historical row with order evidence but no
        # verified-final provenance.  It must not become realized by merging.
        self.ledger.append("PICK_SETTLED", {
            "pick_id": record["pick_id"], "outcome_yes": True, "pnl": pnl,
            "settlement_eligible": True, "settlement_class": "REALIZED"})
        merged = _merged_records(self.ledger, self.settings)
        self.assertFalse(merged[0]["settlement_eligible"])
        self.assertEqual(analyse_trades(merged)["settled"], 0)
        self.assertEqual(analyse_trades(merged)["settled_audit_excluded"], 1)
        raw = dict(record, pnl=pnl, settlement_eligible=True)
        self.assertEqual(analyse_trades([raw])["settled"], 0)

    def test_ledger_chain_remains_verifiable_after_blocked_settlement(self):
        record = evaluation(order_status="DRY_RUN", order_response={"dry_run": True})
        self.add_attempt(record, status="DRY_RUN", response=record["order_response"])
        self.ledger.log_evaluation(record)
        _settle_record(self.ledger, record, True, self.settings)
        self.assertTrue(self.ledger.verify()["ok"])


if __name__ == "__main__":
    unittest.main()

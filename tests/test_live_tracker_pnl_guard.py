"""Regression: live-tracker crash on null ``pnl`` (P1, 2026-12-30).

Runs 52781712007 / 52772505490 (``live-tracker.yml`` -> ``python3 -m
savehumanity_534a81c9.pipeline --mode live``) failed on every poll cycle with
``AttributeError: 'NoneType' object has no attribute 'get'`` at
``savehumanity_534a81c9/pipeline.py`` inside ``live_opportunities``.

Root cause: ``_merged_records`` annotates every *unsettled* evaluation with
``r["pnl"] = None`` (the key is set, not absent), so the historical
``_r.get("pnl", {}).get("settled")`` idiom returns ``None`` — not the ``{}``
default — as soon as the committed ledger contains any evaluation that has not
settled yet (2025 of 2025 rows at the time of failure).

Fix: ``(r.get("pnl") or {}).get("settled")`` everywhere, and the weight-
collection loop is extracted into ``_anchored_prior_weights`` so this exact
shape is unit-testable.

The legacy session pack is untracked (root-level, not present in a fresh CI
checkout), so these tests skip when it is absent.
"""
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "savehumanity_534a81c9"

if PACK.exists():
    from savehumanity_534a81c9.pipeline import _anchored_prior_weights, _merged_records
    from savehumanity_534a81c9.ledger import Ledger
    from savehumanity_534a81c9.config import Settings

from savehumanity.analysis import analyse_trades


def _eval_payload(pick_id: int, **over) -> dict:
    payload = {
        "pick_id": f"pick-{pick_id}",
        "decision": "TRADE",
        "side": "yes",
        "price_dollars": 0.40,
        "contracts": 2,
        "units": 0.5,
        "model_prob": 0.55,
        "market_prob": 0.52,
        "ticker": "KXNBAGAME-26DEC26ATLSAS-ATL",
        "event_label": "NBA: SAS @ ATL (2026-12-26)",
        "source": "live",
        "client_order_id": f"cid-{pick_id}",
        "order_status": None,
    }
    payload.update(over)
    return payload


@unittest.skipUnless(PACK.exists(), "legacy session pack not present in checkout")
class AnchoredPriorWeightsPnlGuard(unittest.TestCase):
    """The exact crash shape: merged records whose pnl key is None."""

    def test_null_pnl_records_do_not_crash(self):
        records = [
            # the crash payload: key present, value None (unsettled evaluation)
            {"decision": "TRADE", "model_prob": 0.55, "market_prob": 0.52,
             "side": "yes", "outcome_yes": None, "pnl": None},
            # key absent entirely
            {"decision": "REJECT", "model_prob": 0.6, "market_prob": 0.5,
             "side": "no", "outcome_yes": True},
            # empty dict
            {"decision": "TRADE", "pnl": {}, "model_prob": 0.5,
             "market_prob": 0.5, "side": "yes", "outcome_yes": True},
            # a genuine settled record
            {"decision": "TRADE", "pnl": {"settled": True, "pnl_dollars": 1.0},
             "model_prob": 0.7, "market_prob": 0.4, "side": "yes",
             "outcome_yes": True},
        ]
        weights = _anchored_prior_weights(records)
        self.assertEqual(weights["w_model"], 0.5)
        self.assertEqual(weights["w_market"], 0.5)
        self.assertIn("n=1 settled", weights["method"])

    def test_settled_rows_reach_the_weight_path_only_at_min_n(self):
        settled = [{"decision": "TRADE", "pnl": {"settled": True},
                    "model_prob": 0.5 + 0.01 * i, "market_prob": 0.5,
                    "side": "yes", "outcome_yes": bool(i % 2)}
                   for i in range(12)]
        settled.append({"decision": "TRADE", "pnl": None})  # must not poison
        weights = _anchored_prior_weights(settled)
        self.assertIn("measured out-of-sample log-loss (n=12 settled)",
                      weights["method"])
        self.assertTrue(0.0 <= weights["w_model"] <= 1.0)


@unittest.skipUnless(PACK.exists(), "legacy session pack not present in checkout")
class MergedRecordsNullPnl(unittest.TestCase):
    """_merged_records must annotate unsettled evaluations (pnl=None) without
    downstream code needing to distinguish absent-vs-None."""

    def test_unsettled_evaluation_yields_pnl_none_and_survives_weights(self):
        with tempfile.TemporaryDirectory() as td:
            ledger = Ledger(Path(td))
            ledger.append("EVALUATION", _eval_payload(1))
            ledger.append("EVALUATION", _eval_payload(2, decision="REJECT"))
            settings = Settings.from_env()
            merged = _merged_records(ledger, settings)
            self.assertEqual(len(merged), 2)
            for r in merged:
                self.assertIsNone(r.get("pnl"))
            # this is the exact call that crashed every live-tracker cron run
            weights = _anchored_prior_weights(merged)
            self.assertEqual(weights["w_model"], 0.5)

    def test_settled_payload_with_null_pnl_does_not_crash(self):
        with tempfile.TemporaryDirectory() as td:
            ledger = Ledger(Path(td))
            ledger.append("EVALUATION", _eval_payload(3))
            ledger.append("PICK_SETTLED", {
                "pick_id": "pick-3", "outcome_yes": True,
                "pnl": None, "settled_at": "2026-12-30T00:00:00Z",
                "outcome_evidence": None, "settlement_class": None,
            })
            merged = _merged_records(ledger, Settings.from_env())
            self.assertEqual(len(merged), 1)
            self.assertIsInstance(merged[0].get("pnl"), dict)


class CanonicalAnalysisPnlGuard(unittest.TestCase):
    """savehumanity.analysis must tolerate the same null-pnl record shape."""

    def test_analyse_trades_skips_null_pnl_rows(self):
        records = [
            {"decision": "TRADE", "pnl": None, "contracts": 2,
             "price_dollars": 0.4, "strategy_id": "s1", "event_family": "NBA",
             "ev_per_contract": 0.05, "ticker": "KXNBAGAME-X", "source": "live",
             "event_label": "NBA: real game"},
            {"decision": "TRADE", "pnl": {"settled": True, "pnl_dollars": 1.2,
                                          "roi": 1.5},
             "contracts": 2, "price_dollars": 0.4, "strategy_id": "s1",
             "event_family": "NBA", "ev_per_contract": 0.05,
             "ticker": "KXNBAGAME-X", "source": "live",
             "event_label": "NBA: real game"},
        ]
        out = analyse_trades(records)
        self.assertEqual(out["total_evaluations"], 2)
        self.assertEqual(out["settled"], 1)


if __name__ == "__main__":
    unittest.main()

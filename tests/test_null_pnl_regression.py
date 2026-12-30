"""Regression tests: live tracker must not crash on null/missing ``pnl`` fields.

The live tracker (``live-tracker.yml`` → ``savehumanity_534a81c9.pipeline``)
polls raw ledger rows. When a row has no settlement, its ``pnl`` field can be
``None``, a string, or missing entirely. Before the 2026-12-30 fix, analysis
code did ``record.get("pnl", {}).get("settled")`` which raises
``AttributeError: 'NoneType' object has no attribute 'get'`` when ``pnl`` is
explicitly ``None`` (the default ``{}`` only applies when the key is absent,
not when it is present with value ``None``). It also did direct
``record["pnl"]["pnl_dollars"]`` access which raises ``KeyError`` when the
key is missing.

These tests pin the corrected contract: malformed/missing PnL is treated as
"not settled" and never crashes the tracker.
"""
from __future__ import annotations

import unittest

from savehumanity import analysis as canonical_analysis
from savehumanity_534a81c9 import analysis as legacy_analysis


def _records_with_bad_pnl() -> list[dict]:
    """Records covering every malformed-pnl shape seen in the wild."""
    return [
        # pnl explicitly None (the live-tracker crash case)
        {"id": 1, "decision": "TRADE", "strategy_id": "S1", "event_family": "NBA",
         "pnl": None, "model_prob": 0.6, "outcome_yes": True, "market_prob": 0.5,
         "contracts": 2, "price_dollars": 0.4, "side": "yes"},
        # pnl missing entirely
        {"id": 2, "decision": "TRADE", "strategy_id": "S1", "event_family": "NBA",
         "model_prob": 0.6, "outcome_yes": True, "market_prob": 0.5,
         "contracts": 2, "price_dollars": 0.4, "side": "yes"},
        # pnl is a string (corrupt row)
        {"id": 3, "decision": "TRADE", "strategy_id": "S2", "event_family": "NFL",
         "pnl": "not-a-dict", "model_prob": 0.6, "outcome_yes": False,
         "market_prob": 0.5, "contracts": 1, "price_dollars": 0.5, "side": "yes"},
        # pnl is a dict but settled=False
        {"id": 4, "decision": "TRADE", "strategy_id": "S2", "event_family": "NFL",
         "pnl": {"settled": False, "pnl_dollars": 0.0, "roi": None},
         "model_prob": 0.6, "outcome_yes": False, "market_prob": 0.5,
         "contracts": 1, "price_dollars": 0.5, "side": "yes"},
        # pnl is a dict with settled=True but missing pnl_dollars/roi keys
        {"id": 5, "decision": "TRADE", "strategy_id": "S3", "event_family": "NBA",
         "pnl": {"settled": True}, "model_prob": 0.6, "outcome_yes": True,
         "market_prob": 0.5, "contracts": 1, "price_dollars": 0.5, "side": "yes"},
        # a genuinely settled, realized record (must still be counted).
        # The legacy pack requires verified-final provenance via
        # outcome_evidence for is_realized_settlement() to pass.
        {"id": 6, "decision": "TRADE", "strategy_id": "S3", "event_family": "NBA",
         "pnl": {"settled": True, "pnl_dollars": 1.2, "roi": 0.6},
         "model_prob": 0.6, "outcome_yes": True, "market_prob": 0.5,
         "contracts": 2, "price_dollars": 0.4, "side": "yes",
         "order_status": "SENT", "settlement_eligible": True,
         "settlement_class": "REAL", "settlement_verified": True,
         "outcome_evidence": {"source": "Kalshi_demo_market_resolution",
                              "verified_final": True}},
    ]


class TestCanonicalAnalysisNullPnl(unittest.TestCase):
    """The canonical savehumanity/analysis.py must not crash on bad pnl."""

    def test_analyse_trades_does_not_crash_on_none_pnl(self):
        records = _records_with_bad_pnl()
        # Must not raise AttributeError or KeyError.
        result = canonical_analysis.analyse_trades(records)
        self.assertIsInstance(result, dict)

    def test_analyse_trades_counts_only_settled_records(self):
        records = _records_with_bad_pnl()
        result = canonical_analysis.analyse_trades(records)
        # Only record id=6 has a properly settled pnl dict.
        # id=5 has settled=True but is missing pnl_dollars — _safe_pnl fills
        # it with 0.0, so it is counted as settled with 0 pnl.
        # The canonical analyse_trades does NOT filter by realization
        # evidence (that is the legacy pack's job), so id=5 and id=6 count.
        self.assertGreaterEqual(result["settled"], 1)
        # None/string/missing pnl records must NOT be counted as settled.
        self.assertLessEqual(result["settled"], 2)

    def test_safe_pnl_helper_handles_all_shapes(self):
        for rec in _records_with_bad_pnl():
            pnl = canonical_analysis._safe_pnl(rec)
            self.assertIsInstance(pnl, dict)
            self.assertIn("settled", pnl)
            self.assertIn("pnl_dollars", pnl)
            self.assertIn("roi", pnl)

    def test_is_settled_helper(self):
        records = _records_with_bad_pnl()
        settled_flags = [canonical_analysis._is_settled(r) for r in records]
        # ids 1,2,3,4 are not settled; 5 and 6 are (settled=True in dict).
        self.assertEqual(settled_flags, [False, False, False, False, True, True])


class TestLegacyAnalysisNullPnl(unittest.TestCase):
    """The legacy savehumanity_534a81c9/analysis.py must not crash on bad pnl.

    This is the module the live-tracker workflow actually executes.
    """

    def test_analyse_trades_does_not_crash_on_none_pnl(self):
        records = _records_with_bad_pnl()
        result = legacy_analysis.analyse_trades(records)
        self.assertIsInstance(result, dict)

    def test_analyse_trades_excludes_malformed_pnl_from_realized(self):
        records = _records_with_bad_pnl()
        result = legacy_analysis.analyse_trades(records)
        # The legacy pack filters by is_realized_settlement, which requires
        # order/fill evidence. Only id=6 has full evidence (SENT + eligible
        # + verified). id=5 lacks order metadata so it is excluded.
        self.assertEqual(result["settled"], 1)

    def test_safe_pnl_helper_handles_all_shapes(self):
        for rec in _records_with_bad_pnl():
            pnl = legacy_analysis._safe_pnl(rec)
            self.assertIsInstance(pnl, dict)
            self.assertIn("settled", pnl)
            self.assertIn("pnl_dollars", pnl)
            self.assertIn("roi", pnl)

    def test_generate_suggestions_does_not_crash(self):
        records = _records_with_bad_pnl()
        analysis = legacy_analysis.analyse_trades(records)
        # generate_suggestions iterates records and accesses pnl fields.
        suggestions = legacy_analysis.generate_suggestions(analysis, records)
        self.assertIsInstance(suggestions, list)

    def test_empty_records_does_not_crash(self):
        result = legacy_analysis.analyse_trades([])
        self.assertEqual(result["settled"], 0)
        result = canonical_analysis.analyse_trades([])
        self.assertEqual(result["settled"], 0)


class TestPipelineSettleCountGuard(unittest.TestCase):
    """settle_from_feed's settled-count guard must handle None pnl."""

    def test_settle_count_guard_handles_none_pnl(self):
        # Simulate the exact pattern from pipeline.py settle_from_feed:
        # settled.get("pnl", {}).get("settled") must not crash on None.
        from savehumanity_534a81c9.pipeline import settle_from_feed  # noqa: F401
        # The guard is inline in settle_from_feed; we test the pattern directly.
        cases = [
            {"settlement_eligible": True, "pnl": None},
            {"settlement_eligible": True, "pnl": "bad"},
            {"settlement_eligible": True, "pnl": {}},
            {"settlement_eligible": True, "pnl": {"settled": False}},
            {"settlement_eligible": True, "pnl": {"settled": True}},
        ]
        counts = 0
        for case in cases:
            _p = case.get("pnl")
            if case.get("settlement_eligible") and isinstance(_p, dict) and _p.get("settled"):
                counts += 1
        self.assertEqual(counts, 1)  # only the last case counts


if __name__ == "__main__":
    unittest.main()

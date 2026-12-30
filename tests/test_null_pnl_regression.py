"""Regression tests: null / missing ``pnl`` must never crash analysis.

Defect (2026-12-30, Live tracker run 52781712007): ledger EVALUATION rows
carry an explicit ``"pnl": null``.  ``r.get("pnl", {}).get(...)`` only
defaults when the key is *absent*, so the live pipeline died with
``AttributeError: 'NoneType' object has no attribute 'get'`` before it could
poll any ticker.  2,025 of 2,025 evaluation rows in data/LEDGER.jsonl had
``pnl: null`` at the time of the report.
"""
import unittest

from savehumanity import analysis as canon_analysis
from savehumanity_534a81c9 import analysis as legacy_analysis
from savehumanity_534a81c9 import pipeline as legacy_pipeline


def _null_pnl_row(**extra):
    row = {"pick_id": "p1", "decision": "TRADE", "side": "yes", "price_dollars": 0.5,
           "contracts": 1, "strategy_id": "s", "event_family": "NBA",
           "pnl": None, "model_prob": 0.6, "market_prob": 0.5, "outcome_yes": None}
    row.update(extra)
    return row


class NullPnlAccessor(unittest.TestCase):
    def test_legacy_pnl_helper_handles_null_missing_and_non_dict(self):
        for rec in ({"pnl": None}, {}, {"pnl": "x"}, {"pnl": []}, None):
            self.assertEqual(legacy_pipeline._pnl(rec), {})
        self.assertEqual(legacy_pipeline._pnl({"pnl": {"settled": True}}), {"settled": True})

    def test_canonical_pnl_helper_handles_null(self):
        self.assertEqual(canon_analysis._pnl({"pnl": None}), {})
        self.assertEqual(canon_analysis._pnl({}), {})


class LiveCalibrationRows(unittest.TestCase):
    """The exact expression that crashed live_opportunities()."""

    def test_null_pnl_rows_do_not_raise_and_are_skipped(self):
        merged = [_null_pnl_row(), _null_pnl_row(pick_id="p2", pnl={"settled": False})]
        mp, kp, oc = legacy_pipeline._settled_calibration_rows(merged)
        self.assertEqual((mp, kp, oc), ([], [], []))

    def test_settled_rows_still_counted(self):
        merged = [
            _null_pnl_row(pnl={"settled": True, "pnl_dollars": 0.5}, outcome_yes=True),
            _null_pnl_row(pick_id="p2", side="no", model_prob=0.6, market_prob=0.4,
                          pnl={"settled": True, "pnl_dollars": -0.5}, outcome_yes=True),
            _null_pnl_row(pick_id="p3", pnl=None, outcome_yes=True),
        ]
        mp, kp, oc = legacy_pipeline._settled_calibration_rows(merged)
        self.assertEqual(oc, [1, 1])
        self.assertAlmostEqual(mp[0], 0.6)
        self.assertAlmostEqual(mp[1], 0.4)     # side=no -> 1 - model_prob
        self.assertAlmostEqual(kp[1], 0.6)     # side=no -> 1 - market_prob

    def test_legacy_analysis_tolerates_null_pnl(self):
        rows = [_null_pnl_row(), _null_pnl_row(pick_id="p2")]
        out = legacy_analysis.analyse_trades(rows)
        self.assertEqual(out["total_evaluations"], 2)

    def test_canonical_analysis_tolerates_null_pnl(self):
        rows = [_null_pnl_row(), _null_pnl_row(pick_id="p2")]
        out = canon_analysis.analyse_trades(rows)
        self.assertIsInstance(out, dict)
        self.assertEqual(out["total_evaluations"], 2)


if __name__ == "__main__":
    unittest.main()

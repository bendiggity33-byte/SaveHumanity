"""Tests for savehumanity.time_price_replay__shb5c12721 (stdlib unittest)."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from savehumanity import time_price_replay__shb5c12721 as tpr


class TestTimePriceReplay(unittest.TestCase):
    def test_pearson_corr(self) -> None:
        self.assertIsNone(tpr.pearson_corr([1.0], [2.0]))
        self.assertIsNone(tpr.pearson_corr([1.0, 1.0], [2.0, 3.0]))
        c_pos = tpr.pearson_corr([1.0, 2.0, 3.0], [2.0, 4.0, 6.0])
        c_neg = tpr.pearson_corr([1.0, 2.0, 3.0], [6.0, 4.0, 2.0])
        assert c_pos is not None and c_neg is not None
        self.assertAlmostEqual(c_pos, 1.0, places=6)
        self.assertAlmostEqual(c_neg, -1.0, places=6)

    def test_move_bucket(self) -> None:
        self.assertEqual(tpr.move_bucket(0.05), "<0.10")
        self.assertEqual(tpr.move_bucket(0.10), "0.10-0.24")
        self.assertEqual(tpr.move_bucket(0.25), "0.25-0.39")
        self.assertEqual(tpr.move_bucket(0.40), ">=0.40")

    def test_run_replay_on_canonical_db(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            jout = Path(tmp) / "replay.json"
            mout = Path(tmp) / "replay.md"
            payload = tpr.run_replay(json_out=jout, md_out=mout)

            self.assertTrue(jout.exists())
            self.assertTrue(mout.exists())
            loaded = json.loads(jout.read_text(encoding="utf-8"))
            jp = loaded["jump_replay"]
            self.assertEqual(
                jp["matched_with_subsequent_tick"] + jp["unmatched_no_subsequent_tick"],
                jp["total_moves"],
            )
            self.assertGreater(jp["matched_with_subsequent_tick"], 0)
            self.assertGreater(loaded["simulations"]["total_simulations"], 0)
            md = mout.read_text(encoding="utf-8")
            self.assertIn("Fade (Mean-Reversion) vs Follow (Momentum)", md)
            self.assertIn("Dual-Estimator Simulation Diagnostics", md)


if __name__ == "__main__":
    unittest.main()

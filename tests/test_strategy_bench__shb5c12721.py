"""Tests for savehumanity.strategy_bench__shb5c12721 (stdlib unittest)."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from savehumanity import strategy_bench__shb5c12721 as sb


class TestStrategyBench(unittest.TestCase):
    def test_wilson_ci_bounds(self) -> None:
        self.assertEqual(sb.wilson_ci(0, 0), (None, None))
        lo, hi = sb.wilson_ci(8, 10)
        assert lo is not None and hi is not None
        self.assertGreater(lo, 0.4)
        self.assertLess(hi, 1.0)
        self.assertLess(lo, 0.8)
        self.assertGreater(hi, 0.8)

    def test_max_drawdown(self) -> None:
        self.assertAlmostEqual(sb.max_drawdown([1.0, 2.0, -1.5, -1.0, 3.0]), 2.5)
        self.assertAlmostEqual(sb.max_drawdown([1.0, 2.0, 3.0]), 0.0)
        self.assertAlmostEqual(sb.max_drawdown([]), 0.0)

    def test_is_synthetic_signal(self) -> None:
        self.assertTrue(sb.is_synthetic_signal({"game_id": "SEED-NBA-123", "ticker": "KX"}))
        self.assertTrue(sb.is_synthetic_signal({"game_id": "REAL-1", "ticker": "KXNRA-SEED-1"}))
        self.assertFalse(sb.is_synthetic_signal({"game_id": "ESPN-401234", "ticker": "KXNBAGAME-1"}))

    def test_run_benchmark_on_canonical_db(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            jout = Path(tmp) / "out.json"
            mout = Path(tmp) / "out.md"
            payload = sb.run_benchmark(json_out=jout, md_out=mout)

            self.assertTrue(jout.exists())
            self.assertTrue(mout.exists())
            loaded = json.loads(jout.read_text(encoding="utf-8"))
            self.assertEqual(loaded["session_id"], sb.SESSION_ID)
            self.assertGreater(loaded["dataset_summary"]["total_signals"], 0)
            self.assertEqual(len(loaded["strategies"]), 10)
            self.assertEqual(len(loaded["gate_sweep"]), 10)
            # Gate sweep counts must be monotonically non-increasing as min_gates increases.
            counts = [r["count"] for r in loaded["gate_sweep"]]
            self.assertEqual(counts, sorted(counts, reverse=True))
            self.assertGreater(loaded["markets"]["total_markets"], 0)
            md = mout.read_text(encoding="utf-8")
            self.assertIn("Frozen Strategy Leaderboard", md)
            self.assertIn("Validation-Gate Count Sweep", md)


if __name__ == "__main__":
    unittest.main()

"""Unit tests for scripts/gate_sweep_leaderboard__sh_a46ec4f9.py (stdlib unittest)."""

from __future__ import annotations

import json
import pathlib
import sys
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

import gate_sweep_leaderboard__sh_a46ec4f9 as mod  # noqa: E402


class TestGateSweepLeaderboard(unittest.TestCase):
    def test_wilson_ci_bounds(self) -> None:
        self.assertEqual(mod.wilson_ci_95(0, 0), (0.0, 0.0))
        lo, hi = mod.wilson_ci_95(50, 100)
        self.assertGreater(lo, 0.39)
        self.assertLess(hi, 0.61)
        self.assertLess(lo, hi)

    def test_max_drawdown(self) -> None:
        self.assertAlmostEqual(mod.max_drawdown([1.0, -2.0, 0.5, -1.0, 3.0]), 2.5)
        self.assertAlmostEqual(mod.max_drawdown([1.0, 2.0, 3.0]), 0.0)

    def test_generated_artifacts_exist_and_consistent(self) -> None:
        self.assertTrue(mod.OUT_JSON.exists(), "JSON payload missing")
        self.assertTrue(mod.OUT_MD.exists(), "Markdown report missing")
        payload = json.loads(mod.OUT_JSON.read_text(encoding="utf-8"))
        self.assertEqual(payload["session_id"], "sh_a46ec4f9")
        self.assertEqual(payload["gate_sweep_configs_tested"], 250)
        self.assertEqual(len(payload["gate_sweep"]), 250)
        self.assertGreaterEqual(len(payload["leaderboard"]), 1)
        self.assertEqual(len(payload["gate_count_summary"]), 10)
        self.assertEqual(payload["table_counts"]["signals"], 193)
        self.assertEqual(payload["table_counts"]["validation_gates"], 1930)
        md = mod.OUT_MD.read_text(encoding="utf-8")
        self.assertIn("Strategy Leaderboard", md)
        self.assertIn("SUGGESTIONS & IMPROVEMENTS", md)
        self.assertIn("Individual Validation-Gate Pass Rates", md)

    def test_gate_count_monotonic_non_increasing(self) -> None:
        payload = json.loads(mod.OUT_JSON.read_text(encoding="utf-8"))
        counts = [row["count"] for row in payload["gate_count_summary"]]
        self.assertEqual(counts, sorted(counts, reverse=True))


if __name__ == "__main__":
    unittest.main()

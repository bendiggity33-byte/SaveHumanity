"""Unit tests for scripts/gate_leaderboard__sh_e46e5cc7.py (pure stdlib unittest)."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import gate_leaderboard__sh_e46e5cc7 as gl  # noqa: E402


class TestGateLeaderboard(unittest.TestCase):
    def test_wilson_ci_bounds(self) -> None:
        lo, hi = gl.wilson_ci(0, 0)
        self.assertEqual((lo, hi), (0.0, 0.0))
        lo, hi = gl.wilson_ci(50, 100)
        self.assertGreater(lo, 0.39)
        self.assertLess(hi, 0.61)
        lo_all, hi_all = gl.wilson_ci(100, 100)
        self.assertGreater(lo_all, 0.95)
        self.assertLessEqual(hi_all, 1.0)

    def test_max_drawdown(self) -> None:
        self.assertEqual(gl.max_drawdown([]), 0.0)
        self.assertEqual(gl.max_drawdown([1.0, 2.0, 3.0]), 0.0)
        self.assertAlmostEqual(gl.max_drawdown([2.0, -1.5, -1.0, 3.0]), 2.5, places=6)

    def test_evaluate_gates_all_ten(self) -> None:
        trade = {
            "entry_price": 0.30,
            "hold_seconds": 120.0,
            "jump_delta": 0.20,
            "side": "YES",
            "fee_per_contract": 0.01,
        }
        g = gl.evaluate_gates(trade)
        self.assertEqual(len(g), 10)
        self.assertTrue(all(g.values()))

    def test_evaluate_gates_reversion_fails_g04(self) -> None:
        trade = {
            "entry_price": 0.30,
            "hold_seconds": 120.0,
            "jump_delta": 0.20,
            "side": "NO",
            "fee_per_contract": 0.01,
        }
        g = gl.evaluate_gates(trade)
        self.assertFalse(g["G04"])

    def test_compute_metrics_empty_and_basic(self) -> None:
        m0 = gl.compute_metrics([])
        self.assertEqual(m0["n"], 0)
        self.assertEqual(m0["roi_pct"], 0.0)

        m = gl.compute_metrics([
            {"pnl_per_contract": 0.20, "entry_price": 0.40, "fee_per_contract": 0.01},
            {"pnl_per_contract": -0.10, "entry_price": 0.50, "fee_per_contract": 0.01},
        ])
        self.assertEqual(m["n"], 2)
        self.assertEqual(m["wins"], 1)
        self.assertEqual(m["losses"], 1)
        self.assertAlmostEqual(m["cum_pnl_usd"], 0.10, places=4)
        self.assertAlmostEqual(m["win_rate"], 0.5, places=6)

    def test_classify_verdict_requires_settlement(self) -> None:
        strong_mtm = {"n": 100, "roi_pct": 20.0, "wilson_lo": 0.50}
        oos_pos = {"roi_pct": 10.0}
        # Insufficient total sample
        self.assertEqual(
            gl.classify_verdict({"n": 10, "roi_pct": 50.0, "wilson_lo": 0.8}, oos_pos, {"n": 10, "roi_pct": 50.0, "wilson_lo": 0.8, "win_rate": 0.8}),
            "INSUFFICIENT_DATA",
        )
        # MTM-only strong result must NOT promote
        self.assertNotEqual(
            gl.classify_verdict(strong_mtm, oos_pos, {"n": 3, "roi_pct": 150.0, "wilson_lo": 0.5}),
            "PROMOTE",
        )
        # Settled evidence with strong ROI and CI can promote
        self.assertEqual(
            gl.classify_verdict(strong_mtm, oos_pos, {"n": 60, "roi_pct": 15.0, "wilson_lo": 0.55}),
            "PROMOTE",
        )
        # Settled evidence negative -> eliminate
        self.assertEqual(
            gl.classify_verdict({"n": 100, "roi_pct": -15.0, "wilson_lo": 0.10}, {"roi_pct": -10.0}, {"n": 60, "roi_pct": -12.0, "wilson_lo": 0.2}),
            "ELIMINATE",
        )

    def test_is_settled(self) -> None:
        self.assertTrue(gl.is_settled({"exit_price": 1.0}))
        self.assertTrue(gl.is_settled({"exit_price": 0}))
        self.assertFalse(gl.is_settled({"exit_price": 0.5}))

    def test_mirror_stats_detects_opposite_sides(self) -> None:
        trades = [
            {"ticker": "T1", "entry_ts": 1, "strategy": "a", "side": "YES"},
            {"ticker": "T1", "entry_ts": 1, "strategy": "b", "side": "NO"},
            {"ticker": "T2", "entry_ts": 2, "strategy": "a", "side": "YES"},
            {"ticker": "T2", "entry_ts": 2, "strategy": "b", "side": "YES"},
        ]
        m = gl.mirror_stats(trades, "a", "b")
        self.assertEqual(m["shared_events"], 2)
        self.assertEqual(m["opposite_side_events"], 1)

    def test_jump_loader_uses_move_field(self) -> None:
        import tempfile
        payload = {"generated_at": "x", "jumps": [
            {"move": 0.10}, {"move": -0.25}, {"from_price": 0.5, "to_price": 0.35}, {"move": 0.05},
        ]}
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(payload, f)
            tmp = Path(f.name)
        try:
            out = gl.load_jumps_summary(tmp)
        finally:
            tmp.unlink()
        self.assertEqual(out["total_events"], 4)
        self.assertEqual(out["jumps_ge_10c"], 3)
        self.assertEqual(out["jumps_ge_20c"], 1)

    def test_no_promoted_strategy_without_settlement(self) -> None:
        data = json.loads(gl.OUT_JSON.read_text(encoding="utf-8"))
        for row in data["leaderboard"]:
            if row["verdict"] == "PROMOTE":
                self.assertGreaterEqual(row["settled_only"]["n"], 30)

    def test_artifacts_exist_and_consistent(self) -> None:
        self.assertTrue(gl.OUT_JSON.exists(), "JSON leaderboard artifact missing")
        self.assertTrue(gl.OUT_MD.exists(), "Markdown report artifact missing")
        data = json.loads(gl.OUT_JSON.read_text(encoding="utf-8"))
        self.assertGreater(data["dataset"]["total_trades"], 0)
        self.assertEqual(len(data["gate_count_ablation"]), 11)
        self.assertEqual(len(data["single_gate_ablation"]), 10)
        self.assertGreater(len(data["leaderboard"]), 0)


if __name__ == "__main__":
    unittest.main()

"""Tests for the ROI front door (session arena/23ebf985).

The front door computes nothing itself — it renders ROI.md and the README-top
block from the three published payloads. These tests pin: determinism (no
timestamp, byte-identical re-render), the reconciliation derivation, README
injection (first-run insert, idempotent replace, malformed-marker refusal),
write/check round-trip and drift detection in a temp root, --reproduce logic
with a fake runner, and (integration) that the committed ROI.md/README block
match the committed payloads.
"""
import copy
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from savehumanity import roi_frontdoor as fd

ROOT = Path(__file__).resolve().parents[1]


def make_payloads() -> dict:
    return {
        "canonical": {
            "headline": "Across 10 signals, ROI -5.1% (fixture).",
            "totals": {
                "resolved": 10, "wins": 4, "losses": 6, "win_rate": 0.4,
                "pnl_usd": -1.65, "staked_usd": 32.65, "roi": -0.0506,
                "p_value": 0.654, "max_drawdown_usd": 2.24,
                "verdict": "RANKED (not significant)",
                "signals_total": 20, "pending": 7, "excluded_synthetic": 3,
                "excluded_lookahead": 0, "excluded_bad_data": 0,
                "calibration": {
                    "n": 10, "mean_model_prob": 0.49, "mean_market_prob": 0.48,
                    "realized_win_rate": 0.4, "edge_vs_market": -0.08,
                    "brier_model": 0.21, "brier_market": 0.22,
                    "logloss_model": 0.60, "logloss_market": 0.61,
                },
            },
            "rankings": {
                "strategies": [{
                    "rank": 1, "group": "SH-STRAT-005-market-slate-neutral-fullgame-v1",
                    "n": 10, "wins": 4, "losses": 6, "win_rate": 0.4,
                    "win_rate_ci": [0.17, 0.69], "pnl_usd": -1.65,
                    "staked_usd": 32.65, "roi": -0.0506, "p_value": 0.654,
                    "q_value": 0.654, "verdict": "RANKED (not significant)",
                }],
                "by_gate_count": [{
                    "rank": 1, "group": "8/10", "n": 10, "win_rate": 0.4,
                    "pnl_usd": -1.65, "staked_usd": 32.65, "roi": -0.0506,
                    "p_value": 0.654, "verdict": "DIRECTIONAL (small n)",
                }],
                "by_decision": [{
                    "rank": 1, "group": "BET", "n": 10, "win_rate": 0.4,
                    "pnl_usd": -1.65, "roi": -0.0506, "p_value": 0.654,
                    "verdict": "DIRECTIONAL (small n)",
                }],
                "by_price_band": [{
                    "group": "c. $0.30-0.50", "n": 10, "win_rate": 0.4,
                    "pnl_usd": -1.65, "staked_usd": 32.65, "roi": -0.0506,
                    "p_value": 0.654, "verdict": "DIRECTIONAL (small n)",
                }],
                "signals": [{
                    "signal_id": 106, "ticker": "KXTEST-106", "decision": "BET",
                    "gates_passed": 8, "gates_total": 10, "price_usd": 0.29,
                    "won": True, "pnl_usd": 0.70, "roi": 2.2841,
                }],
                "signals_all": [
                    {"signal_id": 106, "ticker": "KXTEST-106", "price_usd": 0.29,
                     "won": True, "pnl_usd": 0.70, "roi": 2.2841},
                    {"signal_id": 107, "ticker": "KXTEST-107", "price_usd": 0.72,
                     "won": False, "pnl_usd": -0.73, "roi": -1.0},
                ],
            },
            "gate_diagnostics": [{
                "gate": "risk_limits", "n_passed": 10, "n_failed": 0,
                "passed": {"roi": -0.0506}, "failed": {"roi": None},
                "roi_edge_when_passed": None,
                "note": "never failed on resolved signals — untested by this sample",
            }],
            "category_coverage": [{
                "category": "NBA", "settled_markets_in_db": 649, "signals": 17,
                "resolved": 10, "pending": 7,
            }],
            "category_readiness": [{
                "category": "NBA", "with_pre_close_quote": 30,
                "research_ready": "marginal (n<100)",
            }],
            "reproduce": {"result_fingerprint": "a" * 64},
        },
        "ladder": {
            "headline": {
                "stored_bet": {"n_bets": 3, "net_pnl_usd": 8.57, "roi_pct": 27.74},
                "all_settled_ladder": {"n_bets": 4, "net_pnl_usd": 7.34,
                                       "roi_pct": 11.9},
                "recorded_trades_n": 5, "recorded_pnl_usd": 5.95,
                "recorded_roi_pct": 40.45,
            },
            "gate_grid": {
                "n_configs": 144, "n_stable": 0, "n_net_positive": 120,
                "n_bonferroni_significant": 0, "bonferroni_alpha": 0.000347,
                "top10": [{"config": "k5|x", "n_bets": 11, "win_rate": 0.45,
                           "net_pnl_usd": 11.25, "roi_pct": 39.58,
                           "p_value": 0.578, "stable": False}],
            },
            "payload_sha256": "b" * 64,
        },
        "rank_snapshot": {
            "n_rows": 10, "family_size": 26,
            "table": [
                {"rank": 1, "dimension": "decision", "group": "BET", "n": 4,
                 "win_rate": 0.5, "roi": 0.35, "net": 1.27, "cost": 3.63,
                 "p_bonf": 1.0, "flags": "small_n"},
                {"rank": 2, "dimension": "decision", "group": "REJECT", "n": 6,
                 "win_rate": 0.33, "roi": -0.10, "net": -2.92, "cost": 28.07,
                 "p_bonf": 1.0, "flags": ""},
                {"rank": 3, "dimension": "ev_per_contract", "group": "d) >=0.05",
                 "n": 5, "win_rate": 0.4, "roi": 0.41, "net": 1.0, "cost": 2.4,
                 "p_bonf": 1.0, "flags": "small_n"},
            ],
        },
    }


class FormattingTest(unittest.TestCase):
    def test_money_sign_rules(self):
        self.assertEqual(fd._money(-1.65), "$-1.65")
        self.assertEqual(fd._money(0.70), "+$0.70")
        self.assertEqual(fd._money(32.65, signed=False), "$32.65")
        self.assertEqual(fd._money(None), "—")

    def test_pct_sign_rules(self):
        self.assertEqual(fd._pct_frac(-0.0506), "-5.1%")
        self.assertEqual(fd._pct_frac(0.492, signed=False), "49.2%")
        self.assertEqual(fd._pct_points(27.74), "+27.7%")
        self.assertEqual(fd._pct_frac(None), "—")


class RenderTest(unittest.TestCase):
    def test_deterministic_and_timestamp_free(self):
        a = fd.render_roi_md(make_payloads())
        b = fd.render_roi_md(copy.deepcopy(make_payloads()))
        self.assertEqual(a, b)
        self.assertNotIn("T00:00:00Z", a)
        self.assertNotIn("run at", a)
        self.assertEqual(fd.render_readme_block(make_payloads()),
                         fd.render_readme_block(make_payloads()))

    def test_roi_md_has_ranked_tables_and_reconciliation(self):
        md = fd.render_roi_md(make_payloads())
        for needle in ("## 1. The book in one table",
                       "Why you will see different ROI numbers",
                       "## 3. Strategies ranked by ROI",
                       "## 4. Best individual signals by ROI",
                       "KXTEST-106",
                       "## 9. Categories",
                       "roi_frontdoor --reproduce",
                       "--explain 106"):
            self.assertIn(needle, md)
        # reconciliation rows come from all three engines
        self.assertIn("Canonical: 1 contract", md)
        self.assertIn("Snapshot engine: flat stake", md)
        self.assertIn("Recorded demo trades", md)
        # largest-loss line picks the dollar-worst, not ROI-tied, row
        self.assertIn("#107", md)

    def test_readme_block_is_condensed(self):
        payloads = make_payloads()
        block = fd.render_readme_block(payloads)
        self.assertIn("Bottom line", block)
        self.assertIn("KXTEST-106", block)
        self.assertIn("roi_frontdoor --reproduce", block)
        self.assertLess(len(block.splitlines()), len(fd.render_roi_md(payloads).splitlines()))

    def test_roi_rank_overall_derivation(self):
        overall = fd._roi_rank_overall(make_payloads()["rank_snapshot"])
        self.assertEqual(overall["n"], 10)
        self.assertAlmostEqual(overall["net"], -1.65, places=9)
        self.assertAlmostEqual(overall["roi"], -1.65 / 31.70, places=9)

    def test_roi_rank_overall_missing_group_is_none(self):
        payloads = make_payloads()
        payloads["rank_snapshot"]["table"] = [
            r for r in payloads["rank_snapshot"]["table"]
            if r["group"] != "REJECT"]
        self.assertIsNone(fd._roi_rank_overall(payloads["rank_snapshot"]))


class ReadmeInjectionTest(unittest.TestCase):
    README = ("# Title\n\n> **Kalshi DEMO only.** demo warning.\n\n"
              "## Changelog\n\nold prose\n")

    def test_first_insert_lands_before_first_heading(self):
        out = fd.inject_readme_block(self.README, "BLOCK-TEXT")
        self.assertLess(out.index(fd.MARKER_START), out.index("## Changelog"))
        self.assertEqual(fd.extract_readme_block(out), "BLOCK-TEXT")

    def test_replace_is_idempotent(self):
        once = fd.inject_readme_block(self.README, "BLOCK-TEXT")
        twice = fd.inject_readme_block(once, "BLOCK-TEXT")
        self.assertEqual(once, twice)
        replaced = fd.inject_readme_block(once, "NEW-BLOCK")
        self.assertEqual(fd.extract_readme_block(replaced), "NEW-BLOCK")
        self.assertNotIn("BLOCK-TEXT", replaced)

    def test_malformed_markers_raise(self):
        bad = self.README + "\n" + fd.MARKER_START + "\norphan\n"
        with self.assertRaises(ValueError):
            fd.inject_readme_block(bad, "BLOCK-TEXT")


class WriteCheckRoundTripTest(unittest.TestCase):
    def _make_root(self, tmp: str) -> Path:
        root = Path(tmp)
        payloads = make_payloads()
        files = {fd.CANONICAL_JSON: payloads["canonical"],
                 fd.LADDER_JSON: payloads["ladder"],
                 fd.RANK_JSON: payloads["rank_snapshot"]}
        for rel, data in files.items():
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(data), encoding="utf-8")
        (root / fd.README_MD).write_text(ReadmeInjectionTest.README,
                                         encoding="utf-8")
        return root

    def test_write_then_check_passes_then_tamper_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._make_root(tmp)
            self.assertTrue(fd.check(root))  # missing ROI.md -> failures
            fd.write_outputs(root)
            self.assertEqual(fd.check(root), [])
            # idempotent: rewriting changes nothing
            before = (root / fd.ROI_MD).read_bytes()
            fd.write_outputs(root)
            self.assertEqual((root / fd.ROI_MD).read_bytes(), before)
            # tamper ROI.md
            roi = root / fd.ROI_MD
            roi.write_text(roi.read_text(encoding="utf-8") + "tamper\n",
                           encoding="utf-8")
            self.assertTrue(any("ROI.md" in f for f in fd.check(root)))
            fd.write_outputs(root)
            # tamper README block
            readme = root / fd.README_MD
            readme.write_text(readme.read_text(encoding="utf-8").replace(
                "Bottom line", "Bottom li3e"), encoding="utf-8")
            self.assertTrue(any("README" in f for f in fd.check(root)))

    def test_missing_payload_is_reported_not_raised(self):
        with tempfile.TemporaryDirectory() as tmp:
            failures = fd.check(Path(tmp))
            self.assertTrue(failures)
            self.assertIn("signal_roi", failures[0])


class ReproduceTest(unittest.TestCase):
    def _root_with_written_outputs(self, tmp: str) -> Path:
        root = WriteCheckRoundTripTest()._make_root(tmp)
        fd.write_outputs(root)
        return root

    def test_reproduce_all_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._root_with_written_outputs(tmp)
            seen = []

            def runner(argv):
                seen.append(argv)
                return 0, "ok"

            with redirect_stdout(io.StringIO()):
                rc = fd.reproduce(root, runner=runner)
            self.assertEqual(rc, 0)
            self.assertEqual(len(seen), 3)
            self.assertTrue(any("signal_roi" in " ".join(a) for a in seen))
            self.assertTrue(any("roi_rank" in " ".join(a) for a in seen))

    def test_reproduce_fails_when_any_engine_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._root_with_written_outputs(tmp)

            def runner(argv):
                return (1, "drift") if "roi_rank__sh6cae3694" in " ".join(argv) \
                    else (0, "ok")

            with redirect_stdout(io.StringIO()):
                self.assertEqual(fd.reproduce(root, runner=runner), 1)


class CommittedFrontDoorTest(unittest.TestCase):
    """Integration: the committed ROI.md + README block must match render."""

    def test_committed_page_matches_committed_payloads(self):
        if not (ROOT / fd.ROI_MD).exists():
            self.skipTest("ROI.md not generated in this checkout")
        self.assertEqual(fd.check(ROOT), [])


if __name__ == "__main__":
    unittest.main()

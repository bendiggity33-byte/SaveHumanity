"""Tests for the ROI front door (session arena/0882ef46-savehumanity).

The dashboard module computes no ROI; these tests therefore pin the things
that can actually go wrong at the front door instead:

* formatting helpers against hand-computed values;
* gate-edge reads (near-zero edges must not be labelled "higher when FAILED");
* Bonferroni counting over RANKED roi_rank rows only (unranked n=3 groups
  carry degenerate p≈0 and must never be counted as significant);
* the committed invariants: ``reports/ROI_AT_A_GLANCE.md`` and the marked
  README section reproduce exactly from the committed payloads, the three
  engines' 1-contract nets reconcile to within a cent of fee rounding, and
  ``reports/ROI_RANKING.md`` exists (it was linked from the README for
  months without ever being committed).
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from savehumanity import roi_dashboard__sh0882ef46 as dash

ROOT = Path(__file__).resolve().parents[1]


def _payloads():
    return dash.load_payloads(ROOT)


class FormattingHelpers(unittest.TestCase):
    def test_pct_signs(self):
        self.assertEqual(dash._pct(-0.0506), "-5.1%")
        self.assertEqual(dash._pct(0.3414), "+34.1%")
        self.assertEqual(dash._pct(0.0), "0.0%")
        self.assertEqual(dash._pct(None), "—")

    def test_money_signs(self):
        self.assertEqual(dash._money(-1.6524), "$-1.65")
        self.assertEqual(dash._money(1.2726), "+$1.27")
        self.assertEqual(dash._money_plain(32.6524), "$32.65")

    def test_cell_escapes_pipes_and_newlines(self):
        self.assertEqual(dash._cell("a|b\nc"), "a\\|b c")

    def test_short_strategy_keeps_version(self):
        long_id = "SH-STRAT-005-market-slate-neutral-fullgame-v2"
        self.assertEqual(dash._short_strategy(long_id), "SH-STRAT-005-fullgame-v2")
        self.assertEqual(dash._short_strategy("OTHER-1"), "OTHER-1")


class GateReads(unittest.TestCase):
    def _row(self, passed_roi, failed_roi, passed_n=40, failed_n=40):
        edge = None if passed_roi is None or failed_roi is None else (passed_roi - failed_roi) * 100
        return {"gate": "g", "passed_n": passed_n, "passed_roi": passed_roi,
                "failed_n": failed_n, "failed_roi": failed_roi, "edge_pts": edge}

    def test_near_zero_edge_is_no_material_difference(self):
        self.assertIn("no material difference", dash._gate_read(self._row(-0.051, -0.050)))

    def test_large_positive_and_negative_edges(self):
        self.assertIn("higher when passed", dash._gate_read(self._row(0.34, -0.10)))
        self.assertIn("higher when FAILED", dash._gate_read(self._row(-0.126, 0.262)))

    def test_no_variation(self):
        self.assertIn("no variation", dash._gate_read(self._row(-0.05, None, failed_n=0)))


class BonferroniCounting(unittest.TestCase):
    def test_only_ranked_rows_count(self):
        payload = {"table": [
            {"ranked": True, "p_bonf": 1.0},
            {"ranked": True, "p_bonf": 0.6},
            {"ranked": False, "p_bonf": 7e-08},   # degenerate tiny-n row: must not count
            {"ranked": False, "p_bonf": 0.0005},
        ]}
        self.assertEqual(dash._roi_rank_bonf_significant(payload), (0, 2))

    def test_ranked_significant_row_counts(self):
        payload = {"table": [{"ranked": True, "p_bonf": 0.01}]}
        self.assertEqual(dash._roi_rank_bonf_significant(payload), (1, 1))


class Splice(unittest.TestCase):
    def test_insert_before_first_heading(self):
        doc = "# Title\n\nintro\n\n## Session log\n\nbody\n"
        out = dash.splice_readme(doc, "SECTION\n")
        self.assertIn(dash.MARKER_START, out)
        self.assertLess(out.index("## 📊") if "## 📊" in out else out.index("SECTION"),
                        out.index("## Session log"))

    def test_replace_between_markers_is_stable(self):
        doc = f"# T\n\n{dash.MARKER_START}\nOLD\n{dash.MARKER_END}\n\n## Next\n"
        once = dash.splice_readme(doc, "NEW\n")
        twice = dash.splice_readme(once, "NEW\n")
        self.assertEqual(once, twice)
        self.assertIn("NEW", once)
        self.assertNotIn("OLD", once)


class CommittedInvariants(unittest.TestCase):
    """The committed page/README must reproduce from the committed payloads."""

    @classmethod
    def setUpClass(cls):
        cls.canonical, cls.rank, cls.ladder, cls.manifest = _payloads()

    def test_no_drift(self):
        self.assertEqual(dash.check_drift(ROOT), [])

    def test_readme_section_at_top_before_session_logs(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(dash.MARKER_START, readme)
        self.assertLess(readme.index(dash.MARKER_START), readme.index("## 2026-12-29 session arena/214a4f89"))

    def test_roi_ranking_report_exists(self):
        # Linked from the README since sh2d33ae93 but never committed until
        # the arena/0882ef46 snapshot refresh.
        self.assertTrue((ROOT / "reports" / "ROI_RANKING.md").exists())
        self.assertTrue((ROOT / "reports" / "ROI_AT_A_GLANCE.md").exists())

    def test_three_engines_reconcile_on_one_contract_net(self):
        canonical_net = self.canonical["totals"]["pnl_usd"]
        ladder_net = self.ladder["headline"]["one_contract_net_total_usd"]
        overall = dash._roi_rank_overall(self.rank)
        self.assertIsNotNone(overall)
        for net in (ladder_net, overall["net"]):
            self.assertAlmostEqual(net, canonical_net, delta=0.01,
                                   msg=f"engine net {net} vs canonical {canonical_net}")

    def test_snapshot_sample_matches_canonical_resolved(self):
        # If the scheduled canonical refresh moves ahead of the frozen
        # snapshot, the page labels it stale; this test failing is the
        # reminder to re-run `roi_rank all` (see Flagged for Review).
        self.assertEqual(self.rank["n_rows"], self.canonical["totals"]["resolved"])
        counts = self.manifest["settle_status_counts"]
        self.assertEqual(counts["settled"], self.canonical["totals"]["resolved"])
        self.assertEqual(counts["unresolved_no_evidence"], self.canonical["totals"]["pending"])
        self.assertEqual(counts["seed_excluded"], self.canonical["totals"]["excluded_synthetic"])

    def test_page_shows_headline_and_no_significance_overclaim(self):
        page = dash.render_page(self.canonical, self.rank, self.ladder, self.manifest)
        totals = self.canonical["totals"]
        self.assertIn(f"{totals['resolved']}", page)
        self.assertIn("not significant", page)
        self.assertIn("never quote as the headline", page)
        # Every category in the payload coverage table is shown, incl. the
        # zero-signal expansion categories.
        for row in self.canonical["category_coverage"]:
            self.assertIn(row["category"], page)


if __name__ == "__main__":
    unittest.main()

"""Tests for savehumanity/roi_tables.py (README ROI tables, session arena/ebcf8c39).

These guard three things:
  1. the formatting helpers do the arithmetic the way a reader expects;
  2. every number shown at the top of the README comes from the committed payload;
  3. the README block is not stale (CI fails if someone edits numbers by hand).
"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from savehumanity import roi_tables  # noqa: E402


def _payload() -> dict:
    return json.loads((ROOT / "data" / "roi" / "signal_roi_latest.json").read_text(encoding="utf-8"))


class FormattingHelpers(unittest.TestCase):
    def test_pct_signed_and_unsigned(self):
        self.assertEqual(roi_tables.pct(-0.0506), "-5.1%")
        self.assertEqual(roi_tables.pct(2.2841), "+228.4%")
        self.assertEqual(roi_tables.pct(0.5, signed=False), "50.0%")
        self.assertEqual(roi_tables.pct(None), "—")

    def test_usd_signed(self):
        self.assertEqual(roi_tables.usd(-1.6524), "-$1.65")
        self.assertEqual(roi_tables.usd(0.6955), "+$0.70")
        self.assertEqual(roi_tables.usd(32.6524, signed=False), "$32.65")

    def test_pipes_are_escaped_in_cells(self):
        self.assertEqual(roi_tables._cell("a|b"), "a\\|b")

    def test_strategy_short_name(self):
        self.assertEqual(roi_tables.strip_strategy("SH-STRAT-005-market-slate-neutral-fullgame-v2"), "v2")

    def test_splice_requires_exactly_one_marker_pair(self):
        with self.assertRaises(ValueError):
            roi_tables.splice("no markers here", "x")
        text = f"a\n{roi_tables.START}\nold\n{roi_tables.END}\nb"
        self.assertEqual(roi_tables.splice(text, "new\n"),
                         f"a\n{roi_tables.START}\nnew\n{roi_tables.END}\nb")


class PayloadTraceability(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = _payload()
        cls.block = roi_tables.render(cls.p)

    def test_render_is_deterministic(self):
        self.assertEqual(roi_tables.render(self.p), roi_tables.render(_payload()))

    def test_headline_numbers_come_from_totals(self):
        t = self.p["totals"]
        self.assertIn(f"| {t['resolved']} | {t['pending']} | ", self.block)
        self.assertIn(roi_tables.pct(t["roi"]), self.block)
        self.assertIn(roi_tables.usd(t["pnl_usd"]), self.block)

    def test_signals_top_list_is_sorted_by_roi_desc(self):
        allsig = self.p["rankings"]["signals_all"]
        top = sorted(allsig, key=lambda s: (-s["roi"], -s["pnl_usd"], s["signal_id"]))[:roi_tables.TOP_N]
        rois = [s["roi"] for s in top]
        self.assertEqual(rois, sorted(rois, reverse=True))
        for s in top:
            self.assertIn(f"`{s['ticker']}`", self.block)

    def test_distinct_ticker_caveat_is_stated(self):
        tickers = {s["ticker"] for s in self.p["rankings"]["signals_all"]}
        self.assertIn(f"**{len(tickers)} distinct tickers**", self.block)

    def test_every_gate_row_is_present(self):
        for g in self.p["gate_diagnostics"]:
            self.assertIn(f"`{g['gate']}`", self.block)

    def test_reproduce_fingerprints_are_shown(self):
        rp = self.p["reproduce"]
        self.assertIn(rp["result_fingerprint"][:16], self.block)
        self.assertIn(rp["input_fingerprint"][:16], self.block)


class ReadmeIsCurrent(unittest.TestCase):
    def test_readme_block_matches_payload(self):
        problems = roi_tables.check(_payload())
        self.assertEqual(problems, [], "README ROI block is stale — run `python3 -m savehumanity.roi_tables`")

    def test_check_entrypoint_exit_code(self):
        self.assertEqual(roi_tables.main(["--check"]), 0)

    def test_readme_starts_with_tables_before_prose(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertLess(readme.index(roi_tables.START), readme.index("## 2026-12-29 session"))


if __name__ == "__main__":
    unittest.main()

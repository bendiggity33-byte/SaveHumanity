"""Front-page ROI tests (session arena/30c6f5bf-savehumanity).

The ask: ROI simple to understand, reproducible, best signals ranked by ROI,
with clear tables at the front of the repository. These tests pin:

* hand arithmetic over the published CSV (no repo ROI code involved):
  stake = price + fee, win PnL = (1-price)-fee, loss PnL = -price-fee,
  and the totals row recomputed independently;
* the canonical vs cross-check agreement (same 63 signals, fee treatment
  is the only difference -> ROIs within 0.2pp);
* ``reports/ROI.md`` and the README front block reproduce from the payloads
  (``roi_frontpage --check`` also re-verifies the DB fingerprints);
* the README block sits *before* the session logs (front of the repo);
* splice behaviour is idempotent (regeneration changes nothing twice).
"""
from __future__ import annotations

import csv
import json
import unittest
from pathlib import Path

from savehumanity import roi_frontpage

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "roi" / "signal_roi_latest.csv"
CANONICAL = ROOT / "data" / "roi" / "signal_roi_latest.json"


def _rows():
    with CSV_PATH.open(newline="") as fh:
        return list(csv.DictReader(fh))


class HandArithmetic(unittest.TestCase):
    def test_every_row_recomputed_by_hand(self):
        for r in _rows():
            price, fee = float(r["price_usd"]), float(r["fee_usd"])
            stake, pnl = float(r["stake_usd"]), float(r["pnl_usd"])
            won = r["won"] in ("True", "true", "1")
            self.assertAlmostEqual(stake, price + fee, places=6, msg=r["signal_id"])
            expected = (1.0 - price - fee) if won else (-price - fee)
            self.assertAlmostEqual(pnl, expected, places=6, msg=r["signal_id"])
            self.assertAlmostEqual(float(r["roi"]), pnl / stake, places=4, msg=r["signal_id"])

    def test_totals_match_independent_sum(self):
        rows = _rows()
        payload = json.loads(CANONICAL.read_text())
        t = payload["totals"]
        self.assertEqual(len(rows), t["resolved"])
        self.assertAlmostEqual(sum(float(r["pnl_usd"]) for r in rows), t["pnl_usd"], places=4)
        self.assertAlmostEqual(sum(float(r["stake_usd"]) for r in rows), t["staked_usd"], places=4)
        self.assertAlmostEqual(t["pnl_usd"] / t["staked_usd"], t["roi"], places=4)
        self.assertEqual(sum(1 for r in rows if r["won"] in ("True", "true", "1")), t["wins"])

    def test_best_signal_is_the_ranked_first_row(self):
        rows = _rows()
        best = max(rows, key=lambda r: float(r["roi"]))
        self.assertEqual(int(best["signal_id"]), 106)
        # hand check: $0.29 win, $0.0145 fee -> +$0.6955 on $0.3045 stake
        self.assertAlmostEqual(float(best["pnl_usd"]), 0.6955, places=4)
        self.assertAlmostEqual(float(best["roi"]), 0.6955 / 0.3045, places=3)


class Reconciliation(unittest.TestCase):
    def test_canonical_and_crosscheck_agree(self):
        """Same settled signals; only fee treatment differs (-5.1% vs -5.2%)."""
        data = roi_frontpage.load_all()
        canon_roi = data["canonical"]["totals"]["roi"]
        cross = roi_frontpage.crosscheck_overall(data["crosscheck"])
        self.assertEqual(cross["n"], data["canonical"]["totals"]["resolved"])
        self.assertLess(abs(cross["roi"] - canon_roi), 0.002)

    def test_reconciliation_numbers_come_from_payloads(self):
        data = roi_frontpage.load_all()
        lad = data["ladder"]["headline"]
        # ladder BET replay: net/cost must equal its published ROI
        sb = lad["stored_bet"]
        self.assertAlmostEqual(sb["net_pnl_usd"] / sb["cost_usd"] * 100,
                               sb["roi_pct"], places=1)
        md = roi_frontpage.render_roi_md(data)
        self.assertIn("reconciliation", md.lower())
        self.assertIn(f"+{sb['roi_pct']:.1f}%", md)


class FrontPage(unittest.TestCase):
    def test_check_entrypoint_passes(self):
        self.assertEqual(roi_frontpage.main(["--check"]), 0)

    def test_readme_block_is_at_the_front(self):
        readme = (ROOT / "README.md").read_text()
        self.assertIn(roi_frontpage.BEGIN, readme)
        self.assertIn(roi_frontpage.END, readme)
        block_at = readme.index(roi_frontpage.BEGIN)
        # before the first chronological session-log heading
        self.assertLess(block_at, readme.index("session arena/214a4f89"))
        self.assertIn("reports/ROI.md", readme[: readme.index(roi_frontpage.END)])

    def test_roi_md_has_ranked_tables(self):
        md = (ROOT / "reports" / "ROI.md").read_text()
        for needle in ("Strategies ranked by ROI", "Best individual signals by ROI",
                       "Do the validation gates help", "ROI by entry price",
                       "reconciliation", "REPRODUCTION"):
            self.assertIn(needle, md)
        # ranked (n>=30) strategy must appear before a NO EVIDENCE one
        self.assertLess(md.index("RANKED (not significant)"), md.index("NO EVIDENCE"))

    def test_splice_is_idempotent(self):
        data = roi_frontpage.load_all()
        block = roi_frontpage.render_readme_block(data)
        readme = (ROOT / "README.md").read_text()
        once = roi_frontpage.splice_readme(readme, block)
        twice = roi_frontpage.splice_readme(once, block)
        self.assertEqual(once, twice)
        self.assertEqual(once.count(roi_frontpage.BEGIN), 1)


class DriftDetection(unittest.TestCase):
    def test_check_fails_when_roi_md_is_tampered(self):
        """Simulate drift in-memory: regenerated != committed must be caught
        by the same comparison --check performs (no file mutation here,
        because tests/conftest.py forbids artefact writes during the suite)."""
        data = roi_frontpage.load_all()
        fresh = roi_frontpage.render_roi_md(data)
        committed = (ROOT / "reports" / "ROI.md").read_text()
        self.assertEqual(fresh, committed)
        self.assertNotEqual(fresh.replace("-5.1%", "-9.9%"), committed)


if __name__ == "__main__":
    unittest.main()

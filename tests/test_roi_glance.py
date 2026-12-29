"""Tests for `savehumanity.roi_glance` — the ROI front door.

Three layers:

* pure unit tests (fingerprint stability, tamper detection, formatting) — no
  DB needed;
* the committed glance doc matches a fresh render (byte-stable);
* the README front door and the glance doc quote the same numbers the three
  payloads publish — so the top of the repository can never silently drift
  from the data it summarizes, which is the entire point of the "front door".
"""
from __future__ import annotations

import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

from savehumanity import roi_glance

ROOT = Path(__file__).resolve().parents[1]
SIGNAL = ROOT / "data" / "roi" / "signal_roi_latest.json"
LADDER = ROOT / "data" / "roi_rankings__sh6cae3694.json"
GLANCE = ROOT / "ROI_AT_A_GLANCE.md"
README = ROOT / "README.md"


class PureHelpers(unittest.TestCase):
    def test_fingerprint_ignores_wallclock(self):
        base = {"totals": {"roi": -0.05}, "headline": "x", "generated_at": "2026-12-29T00:00:00Z"}
        other = copy.deepcopy(base)
        other["generated_at"] = "2026-01-01T00:00:00Z"
        other["totals"]["generated_at"] = "2026-01-01T00:00:00Z"
        self.assertEqual(roi_glance.payload_fingerprint(base),
                         roi_glance.payload_fingerprint(other))

    def test_fingerprint_sensitive_to_numbers(self):
        a = {"totals": {"roi": -0.05}}
        b = {"totals": {"roi": -0.04}}
        self.assertNotEqual(roi_glance.payload_fingerprint(a),
                            roi_glance.payload_fingerprint(b))

    def test_pct_and_money_formatting(self):
        self.assertEqual(roi_glance._pct(-0.0506), "-5.1%")
        self.assertEqual(roi_glance._pct(0.2774), "+27.7%")
        self.assertEqual(roi_glance._money(-1.6524), "$-1.65")
        self.assertEqual(roi_glance._plain(32.6524), "$32.65")
        self.assertEqual(roi_glance._money(None), "n/a")


class CommittedGlanceIsStable(unittest.TestCase):
    def test_check_entrypoint_passes(self):
        proc = subprocess.run([sys.executable, "-m", "savehumanity.roi_glance", "--check"],
                              cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0,
                         f"GLANCE --check failed:\n{proc.stdout}\n{proc.stderr}")
        self.assertIn("GLANCE OK", proc.stdout)

    def test_tamper_fails_check(self):
        """One flipped number in a copy of the glance must flip --check."""
        import tempfile
        committed = GLANCE.read_text()
        tampered = committed.replace("-5.1%", "-0.1%", 1)
        self.assertNotEqual(tampered, committed)
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as fh:
            fh.write(tampered)
            tmp = Path(fh.name)
        try:
            proc = subprocess.run(
                [sys.executable, "-m", "savehumanity.roi_glance", "--out", str(tmp), "--check"],
                cwd=ROOT, capture_output=True, text=True)
            # The --out points at a stale file; --check compares it and must fail.
            self.assertEqual(proc.returncode, 5, proc.stdout + proc.stderr)
            self.assertIn("GLANCE DRIFT", proc.stderr)
        finally:
            tmp.unlink()


class READMEFrontDoorMatchesPayload(unittest.TestCase):
    """The README front door and the glance doc must quote the same numbers.

    If a data refresh changes the numbers, regenerators must update the README
    in the same change — this test is the tripwire.
    """

    def setUp(self):
        self.signal = json.loads(SIGNAL.read_text())
        self.ladder = json.loads(LADDER.read_text())
        self.readme = README.read_text()
        # only the front door section — session log below is history
        self.front = self.readme.split("## Session log", 1)[0]
        self.glance_text = GLANCE.read_text()

    def _money(self, v):
        return f"${v:+.2f}"

    def _plain(self, v):
        return f"${v:,.2f}"

    def test_bottom_line_quote_matches_payload(self):
        t = self.signal["totals"]
        # the headlines must appear verbatim (net P&L, ROI, win rate)
        self.assertIn(self._money(t["pnl_usd"]), self.front)
        self.assertIn(f"{t['roi'] * 100:+.1f}%", self.front)
        self.assertIn(f"{t['win_rate'] * 100:.1f}%", self.front)
        self.assertIn(str(t["resolved"]), self.front)

    def test_ladder_headline_quote_matches_payload(self):
        r3 = self.ladder["headline"]["stored_bet"]
        r4 = self.ladder["headline"]["all_settled_ladder"]
        self.assertIn(self._money(r3["net_pnl_usd"]), self.front)
        self.assertIn(self._money(r4["net_pnl_usd"]), self.front)
        self.assertIn(f"+{r3['roi_pct']:.1f}%", self.front)
        self.assertIn(f"+{r4['roi_pct']:.1f}%", self.front)

    def test_strategies_table_quotes_payload(self):
        strategies = self.signal["rankings"]["strategies"]
        self.assertTrue(strategies)
        for s in strategies:
            self.assertIn(s["group"], self.front)
            self.assertIn(f"{s['roi'] * 100:+.1f}%", self.front)
            self.assertIn(str(s["n"]), self.front)

    def test_top_ladder_signals_quote_payload(self):
        top = sorted(
            [s for s in self.ladder["settled_signals"] if s.get("ladder")],
            key=lambda s: -(s["ladder"]["roi_pct"] or 0.0))[:5]
        for s in top:
            self.assertIn(f"#{s['signal_id']}", self.front)
            self.assertIn(s["ticker"], self.front)
            self.assertIn(self._money(s["ladder"]["net_pnl_usd"]), self.front)
            self.assertIn(f"+{s['ladder']['roi_pct']:.1f}%", self.front)

    def test_reproduce_commands_and_links_present(self):
        self.assertIn("python -m savehumanity.roi_reproduce", self.front)
        self.assertIn("ROI_AT_A_GLANCE.md", self.front)
        self.assertIn("reports/ROI_ANALYSIS.md", self.front)
        self.assertIn("reports/SIGNAL_ROI_RANKING.md", self.front)
        self.assertIn("reports/ROI_RANKING.md", self.front)
        self.assertIn("scripts/reproduce_roi.sh", self.front)

    def test_glance_page_matches_payloads(self):
        # the glance doc's headline table numbers come straight from the payloads
        t = self.signal["totals"]
        self.assertIn(self._money(t["pnl_usd"]), self.glance_text)
        self.assertIn(self._plain(t["staked_usd"]), self.glance_text)
        self.assertIn(f"{t['roi'] * 100:+.1f}%", self.glance_text)

    def test_glance_page_renders_every_pack_link(self):
        for p in roi_glance.PACKS:
            self.assertIn(p["file"], self.glance_text)


class UmbrellaPasses(unittest.TestCase):
    def test_all_checks_pass(self):
        proc = subprocess.run(
            [sys.executable, "-m", "savehumanity.roi_reproduce", "--json"],
            cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, f"umbrella failed:\n{proc.stdout}\n{proc.stderr}")
        report = json.loads(proc.stdout)
        self.assertTrue(report["ok"])
        self.assertEqual(len(report["checks"]), 4)
        self.assertTrue(all(c["status"] == "PASS" for c in report["checks"]))


if __name__ == "__main__":
    unittest.main()

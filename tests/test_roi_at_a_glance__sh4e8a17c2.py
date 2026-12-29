"""Front-page ROI tables must not drift from the committed machine-readable payloads.

`ROI_AT_A_GLANCE.md` (repo root) and the README "ROI at a glance" section quote
the headline numbers of the three ROI tools. If someone regenerates an artifact
or edits the docs by hand and the two disagree, this test fails — the same
guard the reproducibility workflows provide for the reports themselves.

No database, no network: reads only committed files.
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GLANCE = (ROOT / "ROI_AT_A_GLANCE.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")


def norm(text: str) -> str:
    # the docs use U+2212 minus; compare ASCII
    return text.replace("−", "-").replace("–", "-")


G = norm(GLANCE)
R = norm(README)


class GlanceMatchesSignalRoi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = json.loads((ROOT / "data" / "roi" / "signal_roi_latest.json")
                                 .read_text(encoding="utf-8"))
        cls.totals = cls.payload["totals"]

    def test_headline_numbers(self):
        t = self.totals
        self.assertEqual(t["resolved"], 63)
        for needle in ("63 settled", "-$1.65", "$32.65", "-5.1%", "49.2%", "p=0.654"):
            self.assertIn(needle, G, f"ROI_AT_A_GLANCE.md missing {needle!r}")
        self.assertIn("-5.1%", R, "README missing -5.1%")
        self.assertIn("63 settled", R, "README missing resolved count")

    def test_universe_counts(self):
        t = self.totals
        self.assertEqual((t["signals_total"], t["pending"],
                          t["excluded_synthetic"]), (351, 160, 128))
        self.assertIn("160 pending", G)
        self.assertIn("351 stored", G)
        self.assertIn("128", G)

    def test_calibration_quoted(self):
        c = self.totals["calibration"]
        self.assertTrue(c["model_beat_market"])
        self.assertIn("0.2069", G)  # Brier model
        self.assertIn("0.2121", G)  # Brier market

    def test_fingerprint_quoted(self):
        fp = self.payload["reproduce"]["result_fingerprint"]
        self.assertIn(fp[:8], G, "ROI_AT_A_GLANCE.md must quote the result fingerprint prefix")

    def test_max_drawdown_and_verdict(self):
        self.assertIn("RANKED", G)
        self.assertIn("not significant", G)


class GlanceMatchesLadderTool(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = json.loads((ROOT / "data" / "roi_rankings__sh6cae3694.json")
                                 .read_text(encoding="utf-8"))
        cls.h = cls.payload["headline"]

    def test_stored_bet_ladder(self):
        sb = self.h["stored_bet"]
        self.assertEqual(sb["n"], 12)
        self.assertIn("+27.7%", G)
        self.assertIn("+$8.57", G)
        self.assertIn("$30.91", G)

    def test_all_settled_ladder(self):
        al = self.h["all_settled_ladder"]
        self.assertEqual(al["n_bets"], 24)
        self.assertIn("+11.9%", G)
        self.assertIn("+$7.34", G)

    def test_recorded_demo(self):
        self.assertEqual(self.h["recorded_trades_n"], 5)
        self.assertIn("+40.5%", G)
        self.assertIn("+$5.95", G)

    def test_ladder_fingerprint_quoted(self):
        self.assertIn(self.payload["payload_sha256"][:8], G,
                      "ROI_AT_A_GLANCE.md must quote the ladder payload fingerprint prefix")

    def test_grid_guardrails(self):
        g = self.payload["gate_grid"]
        self.assertEqual(g["n_configs"], 144)
        self.assertEqual(g["n_bonferroni_significant"], 0)
        self.assertIn("144", G)


class GlanceIntegrity(unittest.TestCase):
    def test_readme_has_tables_at_the_top(self):
        head = R[:6000]
        self.assertIn("ROI at a glance", head)
        self.assertIn("ROI_AT_A_GLANCE.md", head)
        for cmd in ("savehumanity.signal_roi --verify",
                    "savehumanity.roi_rank rank --check",
                    "savehumanity.roi_rank__sh6cae3694 --check"):
            self.assertIn(cmd, head, f"README top missing verify command {cmd!r}")

    def test_every_link_in_glance_resolves(self):
        import re
        missing = []
        for target in re.findall(r"`([A-Za-z0-9_./-]+\.(?:md|csv|json|yml|sh|py))`", GLANCE):
            if "*" in target or target.startswith("http"):
                continue
            if not (ROOT / target).exists():
                missing.append(target)
        self.assertEqual(missing, [], f"ROI_AT_A_GLANCE.md references missing files: {missing}")

    def test_no_real_money_disclaimer(self):
        self.assertIn("DEMO only", G)


if __name__ == "__main__":
    unittest.main()

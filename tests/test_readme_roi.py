"""The README ROI block is generated from committed data; these tests keep it honest."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from savehumanity import readme_roi as rr  # noqa: E402


class ReadmeBlock(unittest.TestCase):
    def test_markers_exist_once_and_near_top(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(text.count(rr.BEGIN), 1)
        self.assertEqual(text.count(rr.END), 1)
        self.assertLess(text.index(rr.BEGIN), 2000, "ROI tables must sit at the top of README")

    def test_committed_readme_block_is_current(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(rr.splice(text, rr.build_block()), text,
                         "README ROI block is stale: run python -m savehumanity.readme_roi")

    def test_splice_replaces_only_the_block(self):
        doc = f"head\n{rr.BEGIN}\nold\n{rr.END}\ntail\n"
        out = rr.splice(doc, "NEW\n")
        self.assertEqual(out, f"head\n{rr.BEGIN}\nNEW\n{rr.END}\ntail\n")

    def test_splice_requires_markers(self):
        with self.assertRaises(ValueError):
            rr.splice("no markers here", "x")

    def test_negative_money_formatting(self):
        self.assertEqual(rr._usd(-1.6524), "−$1.65")
        self.assertEqual(rr._usd(2.0), "+$2.00")


if __name__ == "__main__":
    unittest.main()

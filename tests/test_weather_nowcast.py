"""Dec 26 nowcast floor logic: deterministic NO deductions and rejection of stale or unexecutable quotes."""
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

import src.weather_nowcast as n


class TestNowcast(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.now = datetime(2026, 12, 26, 21, 51, tzinfo=timezone.utc)

    def _run(self):
        return n.run(now=self.now, log_path=self.tmp / "d.jsonl", report_path=None)

    def test_floor_is_observed_max(self):
        self.assertEqual(self._run()["floor"]["floor_f"], 46)

    def test_only_buckets_below_floor_are_certain_no(self):
        by = {c["ticker"]: c for c in self._run()["candidates"]}
        self.assertTrue(by["KXHIGHNY-26DEC26-T44"]["certain_no_given_floor"])    # <44 with max >= 46
        self.assertTrue(by["KXHIGHNY-26DEC26-B44.5"]["certain_no_given_floor"])  # 44-45 with max >= 46
        self.assertFalse(by["KXHIGHNY-26DEC26-B46.5"]["certain_no_given_floor"]) # 46-47 contains the floor
        self.assertFalse(by["KXHIGHNY-26DEC26-B48.5"]["certain_no_given_floor"])
        self.assertFalse(by["KXHIGHNY-26DEC26-T51"]["certain_no_given_floor"])   # >51 unbounded above

    def test_between_bucket_uses_inclusive_top(self):
        """A 45 F floor must not certify 44-45 NO (45 is inside it); a 46 F floor must certify it."""
        q = json.loads(n.RAW_QUOTES.read_text(encoding="utf-8"))
        b = [x for x in q["buckets"] if x["ticker"].endswith("B44.5")]
        self.assertFalse(n.candidates({"buckets": b, **{k: v for k, v in q.items() if k != "buckets"}}, 45,
                                      self.now)[0]["certain_no_given_floor"])
        self.assertTrue(n.candidates({"buckets": b, **{k: v for k, v in q.items() if k != "buckets"}}, 46,
                                     self.now)[0]["certain_no_given_floor"])

    def test_candidates_are_rejected_with_reasons_and_nothing_sent(self):
        res = self._run()
        rej = [c for c in res["candidates"] if c["decision"] == "REJECTED"]
        self.assertEqual(len(rej), 2)
        for c in rej:
            text = " ".join(c["reasons"])
            self.assertIn("h old", text)                 # stale quote
            self.assertIn("authenticated executor", text)
            self.assertIn("pre-registration", text)

    def test_decision_log_is_hash_chained(self):
        res = self._run()
        self.assertTrue(res["log_verify"]["valid"])
        self.assertEqual(res["log_verify"]["records"], 2)

    def test_report_renders_limitations(self):
        q = json.loads(n.RAW_QUOTES.read_text(encoding="utf-8"))
        md = n.render(self._run(), q)
        self.assertIn("## 3. Limitations", md)
        self.assertIn("NO", md)


if __name__ == "__main__":
    unittest.main()

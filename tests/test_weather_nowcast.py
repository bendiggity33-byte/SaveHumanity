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


class TestSettlementCheck(unittest.TestCase):
    """Checks the finalized Kalshi result (KXHIGHNY-26DEC26) against the floor rule. Offline, uses committed raw files."""

    def setUp(self):
        self.settled = json.loads(n.RAW_SETTLED.read_text(encoding="utf-8"))
        self.quotes = json.loads(n.RAW_QUOTES.read_text(encoding="utf-8"))
        self.knyc = json.loads(n.RAW_KNYC.read_text(encoding="utf-8"))
        self.now = datetime(2026, 12, 28, 0, 30, tzinfo=timezone.utc)

    def test_winner_is_b465_and_floor_is_consistent(self):
        fl = n.observed_floor(self.knyc)
        chk = n.check_settlement(self.settled, fl["floor_f"], n.candidates(self.quotes, fl["floor_f"], self.now))
        self.assertEqual(chk["winning"], ["KXHIGHNY-26DEC26-B46.5"])
        self.assertTrue(chk["floor_consistent"])
        self.assertEqual({c["ticker"] for c in chk["candidates"]},
                         {"KXHIGHNY-26DEC26-T44", "KXHIGHNY-26DEC26-B44.5"})
        self.assertTrue(chk["all_candidates_correct"])

    def test_record_outcome_is_idempotent(self):
        fl = n.observed_floor(self.knyc)
        res = {"floor": fl, "candidates": n.candidates(self.quotes, fl["floor_f"], self.now)}
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "decisions.jsonl"
            first = n.record_outcome(res, log_path=log)
            second = n.record_outcome(res, log_path=log)
            self.assertTrue(first["floor_consistent"])
            self.assertIn("already recorded", second["skipped"])
            self.assertEqual(len(log.read_text().splitlines()), 1)


class TestConsidered(unittest.TestCase):
    def test_considered_not_taken_is_idempotent_and_chained(self):
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "decisions.jsonl"
            kw = dict(side="NO", price=0.41, reasons=["quote 19 h old"], ts="2026-12-28T06:30:00Z", log_path=log)
            first = n.record_considered("KXHIGHNY-26DEC28", "KXHIGHNY-26DEC28-T48", "snap1", **kw)
            second = n.record_considered("KXHIGHNY-26DEC28", "KXHIGHNY-26DEC28-T48", "snap1", **kw)
            self.assertIn("already recorded", second["skipped"])
            self.assertEqual(len(log.read_text().splitlines()), 1)
            self.assertTrue(n.ObservationLog(log).verify()["valid"])
            third = n.record_considered("KXHIGHNY-26DEC28", "KXHIGHNY-26DEC28-T48", "snap2", **kw)
            self.assertNotIn("skipped", third)

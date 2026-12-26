"""Settlement check: the finalized Kalshi event and the NWS CLI must agree for Dec 25, 2026.

Reads the raw snapshots in data/raw/ (verbatim fetches). Offline; no network.
"""
import json
import tempfile
import unittest
from pathlib import Path

import src.weather as w


class TestSettlement(unittest.TestCase):
    def test_finalized_event_has_one_yes_bucket_matching_cli(self):
        st = w.settlement_check()
        self.assertIsNotNone(st)
        self.assertEqual(st["winning"], ["KXHIGHNY-26DEC25-B55.5"])
        self.assertEqual(st["cli_max_f"], 55)
        self.assertEqual(st["cli_bucket_match"], ["KXHIGHNY-26DEC25-B55.5"])
        self.assertTrue(st["consistent"])
        self.assertEqual(len(st["buckets"]), 6, "full bucket list (six markets), not the partial three")

    def test_bucket_boundaries(self):
        less = {"strike_type": "less", "cap_strike": 51}
        between = {"strike_type": "between", "floor_strike": 53, "cap_strike": 54}
        greater = {"strike_type": "greater", "floor_strike": 58}
        self.assertTrue(w._bucket_contains(less, 50))
        self.assertFalse(w._bucket_contains(less, 51))
        self.assertTrue(w._bucket_contains(between, 53))
        self.assertTrue(w._bucket_contains(between, 54))
        self.assertFalse(w._bucket_contains(between, 55))
        self.assertTrue(w._bucket_contains(greater, 59))
        self.assertFalse(w._bucket_contains(greater, 58))

    def test_mismatch_is_detected(self):
        """A CLI value outside the winning bucket must report inconsistent, not pass."""
        with tempfile.TemporaryDirectory() as d:
            k = json.loads(w.RAW_KALSHI_SETTLED.read_text(encoding="utf-8"))
            c = json.loads(w.RAW_NWS_CLI.read_text(encoding="utf-8"))
            c["parsed"]["max_temp_f"] = 54          # wrong bucket for the YES result
            kp, cp = Path(d) / "k.json", Path(d) / "c.json"
            kp.write_text(json.dumps(k), encoding="utf-8")
            cp.write_text(json.dumps(c), encoding="utf-8")
            st = w.settlement_check(kp, cp)
            self.assertFalse(st["consistent"])
            self.assertEqual(st["cli_bucket_match"], ["KXHIGHNY-26DEC25-B53.5"])

    def test_report_has_settlement_section(self):
        """Render the real no-forecast run so the report path is exercised end to end."""
        from datetime import datetime, timezone
        import tempfile

        class Exec:
            def execute(self, d):
                raise AssertionError("must not execute when no forecast exists")

        tmp = Path(tempfile.mkdtemp()) / "obs.jsonl"
        orig = w.ObservationLog.__init__.__defaults__
        w.ObservationLog.__init__.__defaults__ = (tmp,)
        try:
            run = w.run_weather(Exec(), now=datetime(2026, 12, 25, 23, 40, tzinfo=timezone.utc))
        finally:
            w.ObservationLog.__init__.__defaults__ = orig
        md = w.render_report(run)
        self.assertIn("## 0a. Finalized settlement", md)
        self.assertIn("CONSISTENT", md)
        self.assertNotIn("Likely settlement", md)

if __name__ == "__main__":
    unittest.main()

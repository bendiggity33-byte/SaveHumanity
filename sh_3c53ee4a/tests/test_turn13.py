"""Turn 13: F4 endpoint-probe payload analysis helpers (offline, fixture
payloads shaped like ESPN's public scoreboard/summary JSON)."""
import importlib.util
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
_spec = importlib.util.spec_from_file_location(
    "probe_nba_endpoints",
    Path(__file__).resolve().parent.parent / "tools" / "probe_nba_endpoints.py")
probe = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(probe)


def _scoreboard(with_linescores=False):
    comp_home = {"homeAway": "home", "team": {"abbreviation": "NY"}, "score": "91"}
    comp_away = {"homeAway": "away", "team": {"abbreviation": "SA"}, "score": "93"}
    if with_linescores:
        comp_home["linescores"] = [{"value": 20}, {"value": 25}, {"value": 30}, {"value": 16}]
        comp_away["linescores"] = [{"value": 22}, {"value": 24}, {"value": 28}, {"value": 19}]
    return {"events": [{
        "id": "401909097", "date": "2026-12-25T17:00Z",
        "status": {"type": {"completed": True, "name": "STATUS_FINAL"}},
        "competitions": [{"competitors": [comp_home, comp_away]}],
    }]}


class TestProbeAnalysis(unittest.TestCase):
    def test_scoreboard_completed_and_linescores(self):
        rec = {}
        extra = probe.analyse_scoreboard(rec, _scoreboard(with_linescores=True))
        self.assertEqual(rec["events"], 1)
        self.assertEqual(rec["completed"], 1)
        self.assertEqual(rec["linescores_in_scoreboard"], [20, 25, 30, 16])
        self.assertEqual(extra, {"first_completed_id": "401909097"})

    def test_scoreboard_without_linescores(self):
        rec = {}
        probe.analyse_scoreboard(rec, _scoreboard(with_linescores=False))
        self.assertIsNone(rec["linescores_in_scoreboard"])
        self.assertIn("homeAway", rec["competitor_keys"])

    def test_summary_linescores(self):
        payload = {
            "header": {"competitions": [{"competitors": [
                {"homeAway": "home", "linescores": [{"value": 20}, {"value": 25}]},
                {"homeAway": "away", "linescores": [{"value": 22}, {"value": 24}]},
            ]}]},
            "boxscore": {"teams": []},
        }
        rec = {}
        probe.analyse_summary(rec, payload)
        self.assertEqual(rec["linescores_in_summary"], [20, 25])
        self.assertEqual(rec["boxscore_keys"], ["teams"])
        self.assertIn("header", rec["summary_top_level_keys"])

    def test_non_dict_payload_safe(self):
        rec = {}
        self.assertIsNone(probe.analyse_scoreboard(rec, None))
        probe.analyse_summary(rec, None)
        self.assertEqual(rec["summary_parse"], "not-json")


if __name__ == "__main__":
    unittest.main()

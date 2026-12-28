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


class TestEspnLinescores(unittest.TestCase):
    def _payload(self, home_ls, away_ls):
        return {"events": [{
            "id": "401910195", "date": "2026-12-27T18:00Z",
            "status": {"type": {"completed": True, "name": "STATUS_FINAL"}},
            "competitions": [{"competitors": [
                {"homeAway": "home", "team": {"abbreviation": "NY"}, "score": "110",
                 **({"linescores": home_ls} if home_ls is not None else {})},
                {"homeAway": "away", "team": {"abbreviation": "SA"}, "score": "93",
                 **({"linescores": away_ls} if away_ls is not None else {})},
            ]}],
        }]}

    def test_periods_extracted_from_completed_game(self):
        from savehumanity.collectors.espn_fallback import parse_espn_scoreboard
        from savehumanity.collectors.provenance import Provenance
        prov = Provenance(source_url="https://site.api.espn.com/x", retrieved_at="t",
                          sha256="s", http_status=200, official=False)
        _games, finals = parse_espn_scoreboard(
            self._payload([{"value": 25.0}, {"value": 24.0}, {"value": 36.0}, {"value": 25.0}],
                          [{"value": 22.0}, {"value": 24.0}, {"value": 28.0}, {"value": 19.0}]),
            prov)
        self.assertEqual(len(finals), 1)
        self.assertEqual(finals[0]["home_periods"], [25, 24, 36, 25])  # sums to 110
        self.assertEqual(finals[0]["away_periods"], [22, 24, 28, 19])  # sums to 93
        self.assertFalse(finals[0]["verified"])  # ESPN never upgrades itself

    def test_missing_or_partial_linescores_yield_empty(self):
        from savehumanity.collectors.espn_fallback import parse_espn_scoreboard
        from savehumanity.collectors.provenance import Provenance
        prov = Provenance(source_url="https://site.api.espn.com/x", retrieved_at="t",
                          sha256="s", http_status=200, official=False)
        _g, finals = parse_espn_scoreboard(self._payload(None, None), prov)
        self.assertEqual(finals[0]["home_periods"], [])
        _g, finals = parse_espn_scoreboard(
            self._payload([{"value": 25.0}, {"value": None}], [{"value": 22.0}]), prov)
        self.assertEqual(finals[0]["home_periods"], [])  # all-or-nothing


class TestInjuryBrowserHeaders(unittest.TestCase):
    def test_fetch_uses_browser_headers_for_page_and_pdf(self):
        from savehumanity.collectors import injuries
        from savehumanity.collectors.provenance import Provenance
        calls = []

        def fake_fetch(url, *, headers=None, timeout=30):
            calls.append((url, headers))
            prov = Provenance(source_url=url, retrieved_at="t", sha256="s",
                              http_status=200, official=True)
            if "official.nba.com" in url:
                body = b'<a href="/referee/injury/Injury-Report_2026-12-28_11_30AM.pdf">x</a>'
            else:
                body = b"%PDF-1.4 fake"
            return body, prov

        orig = injuries.fetch_bytes
        injuries.fetch_bytes = fake_fetch
        try:
            snap, _raw = injuries.fetch_latest_snapshot()
        finally:
            injuries.fetch_bytes = orig
        self.assertEqual(len(calls), 2)
        for _url, hdrs in calls:
            self.assertIsNotNone(hdrs)
            self.assertIn("Chrome/124.0", hdrs.get("User-Agent", ""))
        self.assertEqual(snap.revision_iso, "2026-12-28T11:30:00Z")
        self.assertTrue(snap.source_url.startswith("https://ak-static.cms.nba.com/"))


if __name__ == "__main__":
    unittest.main()

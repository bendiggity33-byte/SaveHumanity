import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from savehumanity.collectors.nba_official import parse_scoreboard_finals
from savehumanity.collectors.provenance import Provenance
from savehumanity.engine.weather_live import city_of_market, is_weather_market, track_weather
from savehumanity.models import MarketQuote


def _prov():
    return Provenance(source_url="https://stats.nba.com/stats/scoreboardv3",
                      retrieved_at="2026-12-25T00:00:00Z", sha256="x", http_status=200, official=True)


class TestScoreboardFinals(unittest.TestCase):
    def test_parse_finals_only(self):
        payload = {"resultSets": [
            {"name": "GameHeader",
             "headers": ["GAME_ID", "GAME_DATE_EST", "HOME_TEAM_ID", "VISITOR_TEAM_ID", "GAME_STATUS_ID"],
             "rowSet": [["0022500001", "2026-12-25", 1610612738, 1610612752, 3],
                        ["0022500002", "2026-12-25", 1610612747, 1610612744, 1]]},
            {"name": "LineScore",
             "headers": ["GAME_ID", "TEAM_ID", "PTS_QTR1", "PTS_QTR2", "PTS_QTR3", "PTS_QTR4"],
             "rowSet": [["0022500001", 1610612738, 30, 28, 31, 29],
                        ["0022500001", 1610612752, 25, 27, 24, 26]]},
        ]}
        finals = parse_scoreboard_finals(payload, _prov())
        self.assertEqual(len(finals), 1)  # scheduled game excluded
        f = finals[0]
        self.assertTrue(f["verified"])
        self.assertEqual((f["home_team"], f["away_team"]), ("BOS", "NYK"))
        self.assertEqual((f["home_score"], f["away_score"]), (118, 102))
        self.assertEqual(f["home_periods"], [30, 28, 31, 29])


class TestWeatherLive(unittest.TestCase):
    def _market(self):
        return MarketQuote(ticker="HIGHCHI-26DEC26-T32",
                           title="Will Chicago high temperature be above 32° on Dec 26?",
                           category="Weather", series_ticker="HIGHCHI",
                           yes_bid=0.40, yes_ask=0.44)

    def test_discovery_and_city(self):
        q = self._market()
        self.assertTrue(is_weather_market(q))
        self.assertEqual(city_of_market(q), "chicago")

    def test_track_writes_snapshot_and_detects_revision(self):
        q = self._market()
        calls = {"n": 0}

        def fake_fetch(lat, lon):
            calls["n"] += 1
            temp = 30 if calls["n"] == 1 else 38  # second issue warmer -> revision
            return ([{"start_iso": "2026-12-26T18:00:00Z", "temperature_f": temp,
                      "pop_pct": 10}], _prov())

        with tempfile.TemporaryDirectory() as d:
            snap = Path(d) / "snap"
            s1 = track_weather([q], {}, snap, fetch_fn=fake_fetch)
            self.assertEqual(s1["snapshots"], 1)
            self.assertEqual(s1["revision_events"], 0)  # first issue: nothing to diff
            s2 = track_weather([q], {q.ticker: [{"ts_epoch_s": 1, "price_usd": 0.4}]},
                               snap, fetch_fn=fake_fetch)
            self.assertEqual(s2["revision_events"], 1)


if __name__ == "__main__":
    unittest.main()

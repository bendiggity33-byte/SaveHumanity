import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from savehumanity.engine.daily_report import build_daily_slate_report
from savehumanity.engine.live_slate import (build_game_candidates,
                                            measured_league_params, recut_team_ratings)
from savehumanity.models import MarketQuote


def _rows():
    trad = [{"TEAM_ABBREVIATION": "AAA", "GP": 40, "PACE": 100.0, "OFF_RATING": 118.0,
             "DEF_RATING": 108.0, "W_PCT": 0.70, "PLUS_MINUS": 6.0},
            {"TEAM_ABBREVIATION": "BBB", "GP": 40, "PACE": 98.0, "OFF_RATING": 110.0,
             "DEF_RATING": 114.0, "W_PCT": 0.40, "PLUS_MINUS": -3.0}]
    adv = [{"TEAM_ABBREVIATION": "AAA", "NET_RATING": 10.0},
           {"TEAM_ABBREVIATION": "BBB", "NET_RATING": -4.0}]
    opp = [{"TEAM_ABBREVIATION": "AAA", "OPP_FG_PCT": 0.46},
           {"TEAM_ABBREVIATION": "BBB", "OPP_FG_PCT": 0.49}]
    return trad, adv, opp


class TestLiveSlate(unittest.TestCase):
    def test_recut_three_cuts(self):
        ratings = recut_team_ratings(*_rows())
        self.assertEqual(set(ratings), {"AAA", "BBB"})
        self.assertEqual(ratings["AAA"].off_rating, 118.0)
        self.assertEqual(ratings["AAA"].net_rating, 10.0)
        self.assertEqual(ratings["AAA"].opp_fg_pct, 0.46)
        self.assertEqual(ratings["BBB"].def_rating, 114.0)

    def test_measured_params_require_verified_finals(self):
        finals = [{"verified": True, "home_score": 110, "away_score": 100} for _ in range(5)] + \
                 [{"verified": False, "home_score": 90, "away_score": 120} for _ in range(30)]
        p = measured_league_params(finals, min_games=20)
        self.assertIsNone(p["home_win_rate"])  # only 5 verified -> unmeasured
        self.assertEqual(p["n"], 5)
        finals2 = [{"verified": True, "home_score": 112, "away_score": 104} for _ in range(13)] + \
                  [{"verified": True, "home_score": 100, "away_score": 108} for _ in range(12)]
        p2 = measured_league_params(finals2, min_games=20)
        self.assertAlmostEqual(p2["home_win_rate"], 13 / 25)
        self.assertGreater(p2["margin_sd"], 0)

    def test_candidate_matching_and_no_ask_implied(self):
        ratings = recut_team_ratings(*_rows())
        games = [{"game_id": "g1", "home_team": "AAA", "away_team": "BBB",
                  "tip_iso": "2026-12-26T00:00:00Z"}]
        q = MarketQuote(ticker="KXAAA-BBB-26DEC26", title="AAA vs BBB winner", yes_bid=0.55, yes_ask=0.58)
        cands, slog = build_game_candidates(games, ratings, [q])
        self.assertEqual(slog["matched"], 1)
        self.assertEqual(len(cands), 1)
        self.assertAlmostEqual(cands[0].market_no_price, 0.45)  # 1 - yes_bid
        self.assertFalse(cands[0].context["settlement_rule_clear"])  # F5 default

    def test_no_match_no_candidate(self):
        ratings = recut_team_ratings(*_rows())
        games = [{"game_id": "g1", "home_team": "AAA", "away_team": "BBB",
                  "tip_iso": "2026-12-26T00:00:00Z"}]
        q = MarketQuote(ticker="KXBTC-26", title="Bitcoin above 100k", yes_bid=0.5, yes_ask=0.52)
        cands, slog = build_game_candidates(games, ratings, [q])
        self.assertEqual(cands, [])
        self.assertEqual(len(slog["skipped_no_market"]), 1)

    def test_daily_report_uses_epoch_and_usd(self):
        markets = [{"ticker": "KX1", "title": "Test", "category": "Sports",
                    "yes_bid": 0.55, "yes_ask": 0.58}]
        ticks = {"KX1": [{"ts_epoch_s": 1766700000, "price_usd": 0.50},
                         {"ts_epoch_s": 1766703600, "price_usd": 0.56}]}
        md = build_daily_slate_report(markets=markets, ticks_by_ticker=ticks, data_label="TEST")
        self.assertIn("1766703600", md)
        self.assertIn("0.5600", md)
        self.assertIn("KX1", md)


class TestResultsFeedAndEspn(unittest.TestCase):
    def test_feed_upsert_never_downgrades_verified(self):
        from savehumanity.engine.results_feed import upsert, verified_finals

        rows = upsert([], {"game_id": "g1", "verified": True, "home_score": 110})
        rows = upsert(rows, {"game_id": "g1", "verified": False, "home_score": 999})
        self.assertEqual(len(verified_finals(rows)), 1)
        self.assertEqual(rows[0]["home_score"], 110)

    def test_espn_parser_marks_unverified(self):
        from savehumanity.collectors.espn_fallback import parse_espn_scoreboard
        from savehumanity.collectors.provenance import Provenance

        payload = {"events": [{
            "id": "123", "date": "2026-12-25T19:00:00Z",
            "status": {"type": {"completed": True, "name": "STATUS_FINAL"}},
            "competitions": [{"competitors": [
                {"homeAway": "home", "team": {"abbreviation": "BOS"}, "score": "118"},
                {"homeAway": "away", "team": {"abbreviation": "NYK"}, "score": "105"},
            ]}],
        }]}
        prov = Provenance(source_url="https://site.api.espn.com/x", retrieved_at="2026-12-25T00:00:00Z",
                          sha256="abc", http_status=200, official=True)
        games, finals = parse_espn_scoreboard(payload, prov)
        self.assertEqual(games[0]["home_team"], "BOS")
        self.assertEqual(len(finals), 1)
        self.assertFalse(finals[0]["verified"])              # never settlement-grade
        self.assertFalse(finals[0]["provenance"]["official"])  # honestly labelled


if __name__ == "__main__":
    unittest.main()

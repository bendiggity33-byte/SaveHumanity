import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from savehumanity.collectors.injuries import (diff_snapshots, parse_injury_text,
                                             revision_iso_from_filename)
from savehumanity.collectors.kalshi_public import normalize_market
from savehumanity.collectors.provenance import is_official
from savehumanity.engine.sharp_moves import detect_sharp_moves
from savehumanity.models import InjuryEntry, InjurySnapshot
from savehumanity.store import Store


class TestCollectors(unittest.TestCase):
    def test_injury_revision_parse(self):
        iso = revision_iso_from_filename("Injury-Report_2026-12-25_06_45AM.pdf")
        self.assertEqual(iso, "2026-12-25T06:45:00Z")
        iso2 = revision_iso_from_filename("Injury-Report_2026-12-25_12_00PM.pdf")
        self.assertEqual(iso2, "2026-12-25T12:00:00Z")

    def test_injury_text_parse_and_diff(self):
        text = "Embiid, Joel\nOut\nLeft Ankle Sprain\nJames, LeBron\nProbable\nBack"
        entries = parse_injury_text(text)
        by_player = {e.player: e.status for e in entries}
        self.assertEqual(by_player.get("Embiid, Joel"), "Out")
        old = InjurySnapshot("2026-12-25", "2026-12-25T06:00:00Z", "2026-12-25T06:05:00Z", "u", "h",
                             [InjuryEntry("Embiid, Joel", "", "Questionable")])
        new = InjurySnapshot("2026-12-25", "2026-12-25T07:00:00Z", "2026-12-25T07:05:00Z", "u", "h2",
                             [InjuryEntry("Embiid, Joel", "", "Out")])
        changes = diff_snapshots(old, new)
        self.assertEqual(len(changes), 1)
        self.assertEqual(changes[0]["to"], "out")

    def test_official_domain_gate(self):
        self.assertTrue(is_official("https://cdn.nba.com/static/x.json"))
        self.assertTrue(is_official("https://api.weather.gov/points/1,2"))
        self.assertFalse(is_official("https://example.com/fake.json"))

    def test_kalshi_normalize_cents_and_dollars(self):
        q = normalize_market({"ticker": "KX1", "yes_bid": 55, "yes_ask_dollars": "0.5900",
                              "result": "YES", "status": "settled"})
        self.assertAlmostEqual(q.yes_bid, 0.55)
        self.assertAlmostEqual(q.yes_ask, 0.59)
        self.assertEqual(q.result, "yes")


class TestStoreSharpMoves(unittest.TestCase):
    def test_ticks_idempotent_and_sharp_move(self):
        with tempfile.TemporaryDirectory() as d:
            st = Store(Path(d) / "t.db")
            self.assertTrue(st.add_tick("KX1", 100, "2026-12-25T00:01:40Z", 0.50))
            self.assertFalse(st.add_tick("KX1", 100, "2026-12-25T00:01:40Z", 0.50))  # dup ignored
            st.add_tick("KX1", 200, "2026-12-25T00:03:20Z", 0.62)
            moves = detect_sharp_moves(st.ticks("KX1"), threshold=0.10, window_s=3600)
            self.assertEqual(len(moves), 1)
            self.assertAlmostEqual(moves[0]["move_usd"], 0.12, places=6)
            self.assertIn("news.google.com/search", moves[0]["news_search_url"])
            st.close()


class TestArenasScheduleFeatures(unittest.TestCase):
    def test_rest_and_b2b(self):
        from savehumanity.collectors.arena_coords import schedule_features
        games = [
            {"home_team": "A", "away_team": "B", "tip_iso": "2026-12-23T00:00:00Z"},
            {"home_team": "C", "away_team": "A", "tip_iso": "2026-12-24T00:00:00Z"},
            {"home_team": "A", "away_team": "D", "tip_iso": "2026-12-25T00:00:00Z"},
        ]
        # As of the Dec 25 game: played Dec 24 (yesterday) and Dec 23 ->
        # tonight is the second night of a back-to-back, rest_days == 1.
        f = schedule_features(games, "A", {}, as_of_date="2026-12-25")
        self.assertEqual(f["rest_days"], 1)
        self.assertTrue(f["back_to_back"])


class TestPipelineExecution(unittest.TestCase):
    def test_demo_execution_and_duplicate_prevention(self):
        """Gated decision executes ONCE on demo; rerun is idempotency-blocked."""
        import tempfile
        from pathlib import Path as _P

        from savehumanity.config import Config as _Cfg
        from savehumanity.engine.pipeline import evaluate_candidate, execute_decision
        from savehumanity.ledger import Ledger as _Ledger
        from savehumanity.models import Candidate as _Cand, GameInfo as _GI, TeamRatings as _TR
        from savehumanity.store import Store as _Store

        cfg = _Cfg(execute=True, bankroll_usd=10000.0)
        home = _TR(team="H", games_played=30, pace=100.0, off_rating=118.0, def_rating=108.0,
                   net_rating=10.0, win_pct=0.80, point_diff_per_game=6.0, rest_days=2,
                   back_to_back=False, games_last_4_days=2, travel_km_last_7d=0.0)
        away = _TR(team="A", games_played=30, pace=98.0, off_rating=110.0, def_rating=114.0,
                   net_rating=-4.0, win_pct=0.37, point_diff_per_game=-2.5, rest_days=1,
                   back_to_back=True, games_last_4_days=3, travel_km_last_7d=1200.0)
        cand = _Cand(candidate_id="EXEC-TEST-1", strategy_id="STRAT-NBA-GAME-SIM@v1", league="NBA",
                     event_kind="game", description="execution test", ticker="KXTEST-GAME",
                     side="yes", game=_GI("g1", "NBA", "H", "A", "2999-01-01T00:00:00Z"),
                     home=home, away=away, market_yes_price=0.58, market_no_price=0.45)
        base = {"data_age_h": 1.0, "data_provenance_ok": True, "quote_age_s": 10,
                "injury_fresh_ok": True, "injuries_accounted": True, "bankroll_ok": True,
                "exposure_after_units": 1.0, "prereg_ok": True, "settlement_rule_clear": True,
                "market_open": True, "demo_env_ok": True}
        oos = [(0.62, True), (0.55, False), (0.70, True), (0.48, False)] * 8
        d = evaluate_candidate(cand, cfg, base, home_win_rate=0.60, margin_sd=12.0,
                               oos_blend_weight=0.5, oos_records=oos, market_logloss=0.69,
                               n_sims=600, seed=3)
        self.assertTrue(d.allows_trade, d.reasoning)
        self.assertGreater(d.order["contracts"], 0)

        calls = []

        class FakeClient:
            def create_order_v2(self, **kw):
                calls.append(kw)
                return {"order_id": "demo-1", "fill_count": kw["count"]}

        with tempfile.TemporaryDirectory() as td:
            store = _Store(_P(td) / "s.db")
            ledger = _Ledger(_P(td) / "l.jsonl")
            d = execute_decision(d, cfg, FakeClient(), store, ledger, now_iso="2026-12-25T00:00:00Z")
            self.assertTrue(d.execution["placed"])
            self.assertEqual(len(calls), 1)
            self.assertEqual(calls[0]["client_order_id"], d.execution["client_order_id"])
            # rerun: same deterministic id -> duplicate prevented, no second call
            d2 = execute_decision(d, cfg, FakeClient(), store, ledger, now_iso="2026-12-25T00:01:00Z")
            self.assertFalse(d2.execution["placed"])
            self.assertTrue(d2.execution.get("duplicate_prevented"))
            self.assertEqual(len(calls), 1)
            ok, msg = ledger.verify()
            self.assertTrue(ok, msg)
            store.close()


if __name__ == "__main__":
    unittest.main()

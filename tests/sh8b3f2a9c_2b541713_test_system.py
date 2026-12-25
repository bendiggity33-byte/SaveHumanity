"""Stdlib unittest suite — run: python3 -m unittest discover -s tests -v"""
import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "system"))
import sh8b3f2a9c_0b133c93_config as cfg
import sh8b3f2a9c_b704e61f_ledger as led
import sh8b3f2a9c_7ddec100_estimators as est
import sh8b3f2a9c_79264872_simulation as sim
import sh8b3f2a9c_692d2007_validation as val
import sh8b3f2a9c_904d1cbe_strategies as strat
import sh8b3f2a9c_8b1d5ef1_trading_engine as eng
import sh8b3f2a9c_7a1e180c_data_collectors as coll
import sh8b3f2a9c_63e37a93_kalshi_ws as kws
import sh8b3f2a9c_c86ff9ba_reporting as repmod

RESULTS = [
    {"league":"NBA","date":"2026-12-20","home":"NY","away":"SA","home_score":104,"away_score":101},
    {"league":"NBA","date":"2026-12-21","home":"SA","away":"NY","home_score":110,"away_score":99},
    {"league":"NBA","date":"2026-12-22","home":"BOS","away":"NY","home_score":108,"away_score":105},
    {"league":"NBA","date":"2026-12-23","home":"HOU","away":"SA","home_score":97,"away_score":112},
    {"league":"NBA","date":"2026-12-24","home":"NY","away":"BOS","home_score":102,"away_score":100},
    {"league":"NBA","date":"2026-12-25","home":"NY","away":"SA","home_score":91,"away_score":93},
]

class TestEstimators(unittest.TestCase):
    def test_home_edge_pinned_to_measured_rate(self):
        e = est.measured_home_edge_pts(RESULTS, "NBA")
        self.assertTrue(e["measured"]); self.assertGreater(e["n_games"], 0)
        # Phi(edge/sd) should recover (shrunk) home win rate
        p = est.Phi(e["home_edge_pts"] / cfg.LEAGUE["NBA"]["margin_sd"])
        self.assertAlmostEqual(p, e["home_win_rate"], places=5)

    def test_two_estimators_and_disagreement(self):
        a = est.EloEstimator().predict(RESULTS, "NBA", "NY", "SA")
        b = est.StatsEstimator().predict(RESULTS, "NBA", "NY", "SA")
        self.assertTrue(0 < a["p_home_win"] < 1 and 0 < b["p_home_win"] < 1)
        self.assertAlmostEqual(est.disagreement(a["p_home_win"], b["p_home_win"]), abs(a["p_home_win"]-b["p_home_win"]))

    def test_luck_z_computes(self):
        z = est.luck_zscores(RESULTS, "NBA")
        self.assertIn("NY", z); self.assertIn("luck_z", z["NY"])

    def test_rest_b2b_and_travel(self):
        sched = RESULTS + []
        r = est.rest_and_travel(sched, "NY", "2026-12-26", {})
        self.assertIn("back_to_back", r)
        miles = est.haversine(40.7, -74.0, 29.4, -98.5)
        self.assertTrue(1400 < miles < 1700)

    def test_injury_unquantified_not_guessed(self):
        out = est.injury_adjustment(0.5, [{"team":"SA","player":"X","status":"Questionable"}], "NY", "SA", 12.0, "NBA")
        self.assertEqual(out["delta_pts"], 0.0)
        self.assertTrue(out["flags"])

class TestSimulation(unittest.TestCase):
    def test_mc_reproducible(self):
        a = sim.simulate_game("g1", "NBA", 3.0, 0.6, n_sims=2000)
        b = sim.simulate_game("g1", "NBA", 3.0, 0.6, n_sims=2000)
        self.assertEqual(a["p_home_win_mc"], b["p_home_win_mc"])

    def test_prop_9of10_flag(self):
        p = {"player":"A","prop":"pts","line":24.5,"season_mean":27.4,"season_sd":6.1,
             "last10":[31,28,26,30,25,29,27,33,26,28]}
        s = sim.simulate_prop(p, n_sims=2000)
        self.assertTrue(s["cleared_9_of_last_10"]); self.assertEqual(s["p_over_empirical_last10"], 1.0)

    def test_parlay_correlated_vs_naive_both_printed(self):
        out = sim.parlay_price([0.7, 0.7], rho=0.3, n_sims=4000)
        self.assertAlmostEqual(out["p_naive_product"], 0.49, places=6)
        self.assertGreater(out["p_correlated"], out["p_naive_product"])  # positive rho
        self.assertEqual(out["n_legs"], 2)

    def test_ev_kelly(self):
        self.assertAlmostEqual(sim.ev(0.6, 0.5), 0.1)
        self.assertGreater(sim.kelly(0.6, 0.5), 0)

class TestGatesAndSizing(unittest.TestCase):
    def _ctx(self, **kw):
        base = {"p_model":0.62,"price":0.50,"ev_per_contract":0.12,"disagreement":0.04,
                "stats_age_hours":2,"stats_source":"test","fixture_only":False,"spread":0.02,
                "volume_24h":5000,"n_games":30,"n_recent":10,"luck_z_max_abs":0.8,
                "injury_age_hours":5,"injury_unresolved_high":False,"injury_revision_time":"2026-12-25T00:00:00Z",
                "sharp_move_1h_abs":0.02,"sharp_move_news_sourced":False,"oos_logloss_beats_baseline":True,
                "risk_ok":True,"duplicate":False,"units":1.0,"exposure_usd":0}
        base.update(kw); return base

    def test_ten_gates_and_75pct_rule(self):
        g = val.evaluate_gates(self._ctx(), "game")
        self.assertEqual(len(g["gates"]), 10); self.assertEqual(g["n_passed"], 10); self.assertTrue(g["trade_allowed"])
        g8 = val.evaluate_gates(self._ctx(fixture_only=True, oos_logloss_beats_baseline=None), "game")
        self.assertEqual(g8["n_passed"], 8); self.assertTrue(g8["trade_allowed"])  # 80% >= 75%
        g7 = val.evaluate_gates(self._ctx(fixture_only=True, oos_logloss_beats_baseline=None, luck_z_max_abs=3.0), "game")
        self.assertEqual(g7["n_passed"], 7); self.assertFalse(g7["trade_allowed"])  # 70% < 75%

    def test_one_unit_sizing_caps(self):
        s = strat.one_unit_sizing(0.8, 0.5, 0.01)
        self.assertLessEqual(s["units"], cfg.MAX_UNITS); self.assertEqual(s["unit_usd"], 1.0)
        s0 = strat.one_unit_sizing(0.4, 0.5, 0.01)
        self.assertEqual(s0["units"], 0.0)  # no edge -> no units

class TestLedgerAndDedup(unittest.TestCase):
    def test_hash_chain_tamper_evident(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"l.jsonl"; L = led.Ledger(p)
            L.append("pick_pre_tip", {"ticker":"T1","p":0.6}); L.append("trade_placed", {"ticker":"T1"})
            self.assertTrue(led.verify_chain(p)["ok"])
            lines = p.read_text().splitlines()
            p.write_text(lines[0] + "\n" + lines[1].replace("T1", "T9") + "\n")
            self.assertFalse(led.verify_chain(p)["ok"])

    def test_preregistration_freeze_refuses_silent_change(self):
        with tempfile.TemporaryDirectory() as d:
            p1 = strat.freeze_preregistration("sim_edge_1unit", Path(d))
            p2 = strat.freeze_preregistration("sim_edge_1unit", Path(d))
            self.assertEqual(p1, p2)
            import json as _j
            self.assertIn("sha256", _j.loads(p1.read_text()))

    def test_client_order_id_deterministic(self):
        a = eng.client_order_id("s","T","bid","2026-12-26|NY@SA")
        b = eng.client_order_id("s","T","bid","2026-12-26|NY@SA")
        self.assertEqual(a, b); self.assertLessEqual(len(a), 64)

    def test_settlement_blocked_without_verified_final(self):
        t = {"side":"bid_yes_NY","contracts":2.0,"risk_usd":1.0}
        out = eng.settle_trade(t, {"home":"NY","away":"SA","home_score":91,"away_score":None,"completed":False})
        self.assertEqual(out["outcome"], "not_settled_unverified_final")
        win = eng.settle_trade(t, {"home":"NY","away":"SA","home_score":100,"away_score":90,"completed":True,"source_url":"x"})
        self.assertEqual(win["outcome"], "won"); self.assertAlmostEqual(win["pnl_usd"], 1.0)

    def test_sharp_move_detection(self):
        rows = [{"ts": 1000+i*60, "yes_mid": 0.50} for i in range(10)] + [{"ts":1600, "yes_mid":0.62}]
        moves = coll.detect_sharp_moves(rows)
        self.assertTrue(moves)

    def test_execute_candidate_places_paper_and_logs_ledger(self):
        class FakeClient:
            def place_order(self, ticker, side, count, price, client_order_id=None, dry_run=False):
                return {"paper": True, "order_id": "paper-x", "ticker": ticker, "client_order_id": client_order_id}
        with tempfile.TemporaryDirectory() as d:
            lp = Path(d)/"l.jsonl"; L = led.Ledger(lp)
            cand = eng.evaluate_game_candidate(
                game={"game_id":"t1","league":"NBA","date":"2026-12-26","home":"NY","away":"SA"},
                results=RESULTS, price=0.30, ticker="TEST-TICKER",
                stats_age_hours=1.0, stats_source="test", fixture_only=False,
                injury_age_hours=2.0, spread=0.02, volume_24h=9999,
                settled_history=[{"p_model":0.7,"p_market":0.5,"y_home":1}]*5,
                existing_client_ids=set(), n_sims=500)
            # force a passing-gate scenario in test harness (edge is large: price .30 vs model ~.5)
            trade = eng.execute_candidate(cand, FakeClient(), L, dry_run=True)
            self.assertEqual(trade["status"], "placed_demo_or_paper")
            self.assertTrue(led.verify_chain(lp)["ok"])
            self.assertIn("Entered", trade["entry_reasoning"])

    def test_ed25519_sign_roundtrip_shape(self):
        # deterministic seed -> 64-byte signature -> base64 length 88
        import base64
        sig = kc_sign = None
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"system"))
        import sh8b3f2a9c_898d2519_kalshi_client as kc
        raw = kc.ed25519_sign(bytes(range(32)), b"test-message")
        self.assertEqual(len(raw), 64)
        self.assertEqual(len(base64.b64encode(raw).decode()), 88)

class TestWebSocket(unittest.TestCase):
    def test_accept_vector_rfc6455(self):
        self.assertEqual(kws.compute_accept("dGhlIHNhbXBsZSBub25jZQ=="), "s3pPLMBiTxaQ9kYGzzhZRbK+xOo=")

    def test_frame_roundtrip_masked_and_unmasked(self):
        payload = b'{"type":"ticker","msg":{"market_ticker":"T1"}}'
        p = kws.FrameParser()
        frames = p.feed(kws.encode_frame(payload, mask=True, mask_key=b"\x01\x02\x03\x04"))
        self.assertEqual(frames, [(kws.OP_TEXT, payload)])
        p2 = kws.FrameParser()
        frames2 = p2.feed(kws.encode_frame(payload, mask=False))
        self.assertEqual(frames2, [(kws.OP_TEXT, payload)])

    def test_frame_fragmentation_reassembled(self):
        p = kws.FrameParser()
        blob = kws.encode_frame(b"Hello, ", opcode=kws.OP_TEXT, mask=False, fin=False)
        blob += kws.encode_frame(b"World", opcode=kws.OP_CONT, mask=False, fin=True)
        self.assertEqual(p.feed(blob), [(kws.OP_TEXT, b"Hello, World")])

    def test_subscribe_payload_and_auth_headers(self):
        sub = kws.build_subscribe(3, ["ticker", "trade"], ["KXBTC-1"])
        self.assertEqual(sub["cmd"], "subscribe")
        self.assertEqual(sub["params"]["market_tickers"], ["KXBTC-1"])
        # deterministic Ed25519 PEM from a known seed (PKCS8 prefix + seed)
        import base64 as _b64
        der = bytes.fromhex("302e020100300506032b657004220420") + bytes(range(32))
        b64 = _b64.b64encode(der).decode()
        pem = "-----BEGIN PRIVATE KEY-----\n" + "\n".join(b64[i:i+64] for i in range(0, len(b64), 64)) + "\n-----END PRIVATE KEY-----\n"
        h = kws.ws_auth_headers("key-123", pem, ts_ms=1700000000000)
        self.assertEqual(h["KALSHI-ACCESS-TIMESTAMP"], "1700000000000")
        self.assertEqual(len(_b64.b64decode(h["KALSHI-ACCESS-SIGNATURE"])), 64)

    def test_normalize_ticker_and_trade(self):
        row = kws.normalize_message({"type": "ticker", "seq": 7, "msg": {"market_ticker": "T1",
            "yes_bid_dollars": "0.4000", "yes_ask_dollars": "0.4400", "last_price_dollars": "0.4300"}}, ts_epoch=99)
        self.assertEqual(row["ticker"], "T1"); self.assertAlmostEqual(row["price_usd"], 0.43); self.assertEqual(row["ts"], 99)
        tr = kws.normalize_message({"type": "trade", "msg": {"market_ticker": "T1", "price_dollars": "0.4500", "count_fp": "3.00"}}, ts_epoch=100)
        self.assertAlmostEqual(tr["price_usd"], 0.45)
        ob = kws.normalize_message({"type": "orderbook_snapshot", "msg": {"market_ticker": "T1",
            "yes_dollars_fp": [["0.4000", "10.00"], ["0.4200", "5.00"]]}}, ts_epoch=101)
        self.assertAlmostEqual(ob["price_usd"], 0.42)

    def test_capture_paper_without_credentials(self):
        res = kws.capture_ws("", "", seconds=1)
        self.assertFalse(res["ok"]); self.assertEqual(res["mode"], "paper")

class TestCollectorsPhase2(unittest.TestCase):
    def test_poll_and_tracker_resolution_once(self):
        class FakeClient:
            def list_markets(self, series_ticker=None, status="open", limit=100):
                return {"markets": [{"ticker": "T1", "title": "t", "status": "active", "result": "",
                                     "yes_ask_dollars": "0.5500", "yes_bid_dollars": "0.5300",
                                     "last_price_dollars": "0.5400", "volume_24h_fp": "10.00"}]}
        poll = coll.poll_market_prices(FakeClient(), series_tickers=["KXTEST"], limit=5)
        self.assertEqual(len(poll["rows"]), 1); self.assertAlmostEqual(poll["rows"][0]["price_usd"], 0.55)
        state, res = coll.update_tracker_state({}, poll["markets"], "2026-12-25T00:00:00Z")
        self.assertEqual(res, []); self.assertFalse(state["T1"]["resolved"])
        resolved = [{"ticker": "T1", "title": "t", "status": "determined", "result": "yes", "yes_ask_dollars": "1.0000"}]
        state, res = coll.update_tracker_state(state, resolved, "2026-12-25T01:00:00Z")
        self.assertEqual(len(res), 1); self.assertEqual(res[0]["resolved_yes_no"], "yes")
        state, res2 = coll.update_tracker_state(state, resolved, "2026-12-25T02:00:00Z")
        self.assertEqual(res2, [])  # emitted exactly once

    def test_backfill_dedupes(self):
        def fake_fetcher(league, date_str):
            return {"ok": True, "games": [{"game_id": "g1", "league": league, "date": "2026-12-20",
                    "home": "NY", "away": "SA", "home_score": 100, "away_score": 99,
                    "home_linescores": [25, 25, 25, 25], "away_linescores": [24, 25, 25, 25],
                    "completed": True, "status": "STATUS_FINAL"}]}
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "hist.jsonl"
            r1 = coll.backfill_results(["NBA"], 1, p, fetcher=fake_fetcher)
            r2 = coll.backfill_results(["NBA"], 1, p, fetcher=fake_fetcher)
            self.assertEqual(r1["added_to_history"], 1); self.assertEqual(r2["added_to_history"], 0)
            self.assertEqual(len(coll.load_results_history(p)), 1)

    def test_stats_recut_and_estimator_external_diff(self):
        trad = [{"TEAM_ABBREVIATION": "NY", "GP": 10, "PTS": 1150},
                {"TEAM_ABBREVIATION": "SA", "GP": 10, "PTS": 1120}]
        opp = [{"TEAM_ABBREVIATION": "NY", "GP": 10, "PTS": 1100},
               {"TEAM_ABBREVIATION": "SA", "GP": 10, "PTS": 1090}]
        adv = [{"TEAM_ABBREVIATION": "NY", "GP": 10, "PACE": 100, "OFF_RATING": 118, "DEF_RATING": 112},
               {"TEAM_ABBREVIATION": "SA", "GP": 10, "PACE": 100, "OFF_RATING": 116, "DEF_RATING": 111}]
        recut = coll.recut_team_inputs(trad, opp, adv)
        ny = [r for r in recut if r["team"] == "NY"][0]
        self.assertAlmostEqual(ny["pf_game"], 115.0); self.assertAlmostEqual(ny["pa_game"], 110.0)
        self.assertAlmostEqual(ny["base_diff"], 5.0)
        diffs = {r["team"]: r["diff_recut"] for r in recut}
        b = est.StatsEstimator().predict(RESULTS, "NBA", "NY", "SA", external_diffs=diffs)
        self.assertTrue(b["external_diffs_used"])
        self.assertAlmostEqual(b["pfpa_home"], diffs["NY"], places=3)

    def test_parse_result_sets(self):
        payload = {"resultSets": [{"name": "X", "headers": ["TEAM_ABBREVIATION", "PTS"],
                                   "rowSet": [["NY", 1150]]}]}
        sets = coll.parse_result_sets(payload)
        self.assertEqual(sets[0]["rows"][0]["PTS"], 1150)

    def test_geocode_parse(self):
        hit = coll.parse_geocode_results([{"lat": "40.7505129", "lon": "-73.9935159",
                                           "display_name": "MSG", "osm_id": 138141251, "licence": "ODbL"}])
        self.assertAlmostEqual(hit["lat"], 40.7505129)
        self.assertIsNone(coll.parse_geocode_results([]))

    def test_time_price_analytics(self):
        rows = [{"ticker": "T1", "ts": 1000 + i * 60, "price_usd": p}
                for i, p in enumerate([0.50, 0.52, 0.51, 0.55, 0.53, 0.60, 0.62])]
        a = coll.analyze_time_price(rows)
        self.assertEqual(a[0]["n"], 7); self.assertEqual(a[0]["span_seconds"], 360)
        self.assertAlmostEqual(a[0]["change_usd"], 0.12, places=4)

    def test_portfolio_snapshot_fake_and_paper(self):
        class FakeClient:
            paper = False
            def get_balance(self): return {"balance": 10000}
            def get_positions(self): return {"market_positions": [{"ticker": "T1"}]}
            def get_fills(self): return {"fills": []}
        snap = eng.snapshot_portfolio(FakeClient())
        self.assertTrue(snap["ok"]); self.assertEqual(snap["n_positions"], 1)
        class Paper: paper = True
        self.assertFalse(eng.snapshot_portfolio(Paper())["ok"])

    def test_daily_slate_report_writes(self):
        with tempfile.TemporaryDirectory() as d:
            p = repmod.build_daily_slate_report(
                games=[{"league": "NBA", "date": "2026-12-26", "start_utc": "2026-12-26T00:00Z",
                        "away": "SA", "home": "NY", "status": "STATUS_SCHEDULED", "venue": "MSG", "source_url": "x"}],
                markets=[{"ticker": "T1", "title": "New York wins", "status": "active",
                          "yes_bid_dollars": "0.50", "yes_ask_dollars": "0.54", "last_price_dollars": "0.52"}],
                prop_rows=[{"player": "P", "prop": "points", "line": 24.5, "p_over_normal": 0.7,
                            "p_over_empirical_last10": 1.0, "cleared_9_of_last_10": True, "synthetic": True}],
                team_inputs=[{"team": "NY", "gp": 10, "pf_game": 115, "pa_game": 110, "base_diff": 5,
                              "pace": 100, "off_rtg": 118, "def_rtg": 112, "rating_diff": 6, "diff_recut": 5.5}],
                collection_log=[{"label": "test", "ok": True, "retrieved_at": "2026-12-25T00:00:00Z", "source_url": "u", "error": ""}],
                docs_dir=Path(d), retrieved_epoch=1766700000, generated_at="2026-12-25T00:00:00Z")
            text = p.read_text()
            self.assertIn("T1", text); self.assertIn("1766700000", text); self.assertIn("diff_recut", text)

class TestPhase3(unittest.TestCase):
    def test_standings_parser_nested(self):
        payload = {"children": [{"entries": [
            {"team": {"abbreviation": "NY", "displayName": "New York Knicks"},
             "stats": [{"name": "wins", "displayValue": "27"}, {"name": "losses", "displayValue": "6"},
                       {"name": "winPercent", "displayValue": "0.818"}]},
            {"team": {"abbreviation": "SA"}, "stats": [{"name": "wins", "value": 28}, {"name": "losses", "value": 5}]}]}]}
        recs = coll.parse_espn_standings(payload)
        self.assertEqual(len(recs), 2)
        ny = [r for r in recs if r["team"] == "NY"][0]
        self.assertEqual(ny["wins"], 27); self.assertEqual(ny["losses"], 6)

    def test_weather_revision_diff_and_alignment(self):
        snaps = [
            {"city": "New York", "retrieved_at": "2026-12-25T12:00:00+00:00",
             "periods": [{"startTime": "2026-12-26T12:00:00-05:00", "temperature": 40,
                          "windSpeed": "10 mph", "probabilityOfPrecipitation": 10}]},
            {"city": "New York", "retrieved_at": "2026-12-25T18:00:00+00:00",
             "periods": [{"startTime": "2026-12-26T12:00:00-05:00", "temperature": 44,
                          "windSpeed": "12 mph", "probabilityOfPrecipitation": 15}]},
        ]
        revs = coll.diff_forecast_revisions(snaps)
        self.assertEqual(len(revs), 1)
        self.assertEqual(revs[0]["temp_delta_f"], 4)
        self.assertTrue(revs[0]["changes"])
        base_ts = revs[0]["new_ts_epoch"]
        rows = [{"ticker": "KXHIGHNY-26DEC26-T45", "ts": base_ts - 300, "price_usd": 0.40},
                {"ticker": "KXHIGHNY-26DEC26-T45", "ts": base_ts + 300, "price_usd": 0.53},
                {"ticker": "KXBTC-1", "ts": base_ts, "price_usd": 0.50}]
        aligned = coll.align_revisions_to_prices(revs, rows)
        self.assertTrue(aligned[0]["any_flag"])
        self.assertEqual(aligned[0]["flagged_tickers"][0]["ticker"], "KXHIGHNY-26DEC26-T45")

    def test_calibration_tables(self):
        trades = ([{"outcome": "won", "p_model": 0.8, "disagreement_headline": 0.03}] * 4 +
                  [{"outcome": "lost", "p_model": 0.8, "disagreement_headline": 0.03}] +
                  [{"outcome": "lost", "p_model": 0.6, "disagreement_headline": 0.20}] * 2 +
                  [{"outcome": "won", "p_model": 0.6, "disagreement_headline": 0.20}])
        cal = repmod.calibration_tables(trades)
        self.assertEqual(cal["n_settled"], 8)
        b80 = [b for b in cal["reliability"] if b["bucket"] == "0.8-0.9"][0]
        self.assertAlmostEqual(b80["observed_freq"], 0.8)
        self.assertEqual(cal["disagreement_buckets"]["LOW (<0.05)"]["n"], 5)
        self.assertEqual(cal["disagreement_buckets"]["HIGH (>0.12)"]["n"], 3)

    def test_injury_scenarios_and_trade_disagreement_stored(self):
        class FakeClient:
            def place_order(self, ticker, side, count, price, client_order_id=None, dry_run=False):
                return {"paper": True, "order_id": "paper-y", "client_order_id": client_order_id}
        with tempfile.TemporaryDirectory() as d:
            lp = Path(d) / "l.jsonl"; L = led.Ledger(lp)
            cand = eng.evaluate_game_candidate(
                game={"game_id": "t3", "league": "NBA", "date": "2026-12-26", "home": "NY", "away": "SA"},
                results=RESULTS, price=0.30, ticker="TEST3",
                stats_age_hours=1.0, stats_source="test", fixture_only=False,
                injury_age_hours=2.0, spread=0.02, volume_24h=9999,
                injuries=[{"team": "NY", "player": "Star Wing", "status": "Out", "impact_pts": 4.0}],
                settled_history=[{"p_model": 0.7, "p_market": 0.5, "y_home": 1}] * 5,
                existing_client_ids=set(), n_sims=500)
            self.assertEqual(len(cand["injury_scenarios"]), 1)
            self.assertLess(cand["injury_scenarios"][0]["p_home_if_starter_out"], cand["p_model_final"])
            trade = eng.execute_candidate(cand, FakeClient(), L, dry_run=True)
            self.assertEqual(trade["status"], "placed_demo_or_paper")
            self.assertEqual(trade["disagreement_headline"], cand["disagreement_headline"])

if __name__ == "__main__":
    unittest.main()

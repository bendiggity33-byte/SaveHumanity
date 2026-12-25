import os, sys, unittest, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from savehumanity_ea3c7a92.simulation import (norm_cdf, norm_ppf, estimate_game, TeamSeason, InjuryImpact,
    luck_zscore, market_anchored_prior, prop_probability, parlay_price, measured_correlation, rest_profile, haversine_km)
from savehumanity_ea3c7a92.gates import evaluate_gates, decide
from savehumanity_ea3c7a92.sizing import size_trade, contracts_for_unit
from savehumanity_ea3c7a92.ledger import Ledger
from savehumanity_ea3c7a92.hashname import hashed_name, is_windows_safe, export_hashed
from savehumanity_ea3c7a92.price_time import analyze_ticks
from savehumanity_ea3c7a92.weather import analyze_weather
from savehumanity_ea3c7a92.kalshi_client import KalshiDemoClient, KalshiError, sign_request
from savehumanity_ea3c7a92.kalshi_ws import parse_ws_message

class TestSim(unittest.TestCase):
    def test_ppf_cdf_inverse(self):
        for p in (0.1,0.5,0.585,0.9):
            self.assertAlmostEqual(norm_cdf(norm_ppf(p)), p, places=3)
    def test_hca_pinned(self):
        h=TeamSeason("H",5,115,110,100,30,50,[]); a=TeamSeason("A",0,112,112,100,25,50,[])
        est=estimate_game(h,a,home_win_rate=0.585,sigma_margin=12.0,n_sims=500)
        # pinned: 12*ppf(.585) ~= 2.58
        self.assertAlmostEqual(est["hca_points_pinned"], 12*norm_ppf(0.585), places=2)
        self.assertIn("disagreement_headline", est)
    def test_injury_reduces(self):
        h=TeamSeason("H",5,118,110,100,30,50,[]); a=TeamSeason("A",0,112,112,100,25,50,[])
        healthy=estimate_game(h,a,home_win_rate=0.585,n_sims=800)
        hurt=estimate_game(h,a,home_win_rate=0.585,home_injuries=[InjuryImpact("X",ppg=20,minutes_share=0.0)],n_sims=800)
        self.assertLess(hurt["estimator_b_efficiency_mc"]["p_home"], healthy["estimator_b_efficiency_mc"]["p_home"])
    def test_luck_and_rest(self):
        self.assertTrue(luck_zscore(50,[0.5]*58)["outside_noise_band_2sigma"])
        self.assertTrue(rest_profile([0,1,2,4],2)["back_to_back"])
        self.assertAlmostEqual(haversine_km(40.75,-73.99,42.36,-71.06),306,delta=15)
    def test_market_prior(self):
        r=market_anchored_prior(0.6,0.5,0.4,0.8)
        self.assertGreater(r["w_model"],0.5); self.assertTrue(r["calibrated_by_oos_logloss"])
    def test_props_and_parlay(self):
        pp=prop_probability([31,29,29,33,28,30,24,32,29,28],[25]*20,27.5)
        self.assertTrue(pp["is_9_of_last10"])
        rho=measured_correlation([1,2,3,4,5],[2,4,6,8,10]); self.assertAlmostEqual(rho,0.99,places=3)  # clamped to [-0.99,0.99]
        out=parlay_price([{"p_over":0.6},{"p_over":0.6}],[[1,0.5],[0.5,1]],n_sims=8000)
        self.assertAlmostEqual(out["naive_product"],0.36,places=6)
        self.assertGreater(out["rho_adjusted"], out["naive_product"])  # positive rho => higher joint
        self.assertIn("naive_product", out)

class TestGatesSizingLedger(unittest.TestCase):
    def _ctx(self, **kw):
        base={"data_fresh":True,"provenance_ok":True,"model_p":0.65,"market_p":0.55,"disagreement":0.05,
              "sim_se":0.01,"n_effective":50,"luck_z":0.5,"injury_status_verified":True,"injury_adjustment_applied":True,
              "spread":0.02,"volume_24h":1000,"rest_adjusted":True,"travel_adjusted":True,"demo_only":True,"price_sane":True}
        base.update(kw); return base
    def test_all_pass_allowed(self):
        d=decide(evaluate_gates(self._ctx()))
        self.assertTrue(d["allowed"]); self.assertGreaterEqual(d["pass_fraction"],0.75)
    def test_hard_gate_blocks(self):
        d=decide(evaluate_gates(self._ctx(data_fresh=False)))
        self.assertFalse(d["allowed"])
    def test_75pct_boundary(self):
        # make 2 of 9 applicable fail -> 7/9=78% allowed; 3 fail -> 67% blocked
        d2=decide(evaluate_gates(self._ctx(disagreement=0.9, spread=0.5)))
        self.assertTrue(d2["allowed"], d2)
        d3=decide(evaluate_gates(self._ctx(disagreement=0.9, spread=0.5, luck_z=5)))
        self.assertFalse(d3["allowed"], d3)
    def test_sizing_1unit_and_away_price(self):
        s=size_trade(0.65,0.55); self.assertEqual(s["units"],1.0)
        self.assertEqual(contracts_for_unit(10,0.55),18)
    def test_ledger_tamper_detected(self):
        led=Ledger(); led.append({"pick_id":"P1","home_win":True}); led.append({"pick_id":"P2","home_win":False})
        self.assertTrue(led.verify()["ok"])
        led.entries[0]["home_win"]=False
        self.assertFalse(led.verify()["ok"])

class TestKalshiPriceWeatherHash(unittest.TestCase):
    def test_demo_host_guard(self):
        with self.assertRaises(KalshiError): KalshiDemoClient(base_url="https://external-api.kalshi.com/trade-api/v2")
        c=KalshiDemoClient(); self.assertTrue(c.base.startswith("https://external-api.demo"))
    def test_dry_run_no_send(self):
        c=KalshiDemoClient()
        r=c.place_order_v2(ticker="KXTEST",side="yes",count=10,price_dollars=0.5,dry_run=True)
        self.assertTrue(r["dry_run"]); self.assertFalse(r["sent"])
    def test_sign_ed25519_openssl_fallback(self):
        # generate throwaway ed25519 key with openssl, sign via fallback path (cryptography may be absent)
        import subprocess
        with tempfile.TemporaryDirectory() as td:
            kp=os.path.join(td,"k.pem")
            subprocess.run(["openssl","genpkey","-algorithm","ed25519","-out",kp],check=True,capture_output=True)
            pem=open(kp).read()
            h=sign_request("test-key-id",pem,"GET","/trade-api/v2/portfolio/balance",timestamp_ms=1700000000000)
            self.assertIn("KALSHI-ACCESS-SIGNATURE",h); self.assertEqual(h["KALSHI-ACCESS-TIMESTAMP"],"1700000000000")
    def test_ws_parse_and_sharp_move(self):
        m=parse_ws_message({"type":"ticker","msg":{"market_ticker":"KX1","yes_price_dollars":"0.55"}})
        self.assertEqual(m["price_usd"],0.55)
        ticks=[{"ticker":"KX1","ts_utc":"2026-01-01T00:00:00Z","seconds_to_close":100,"price_usd":0.40},
               {"ticker":"KX1","ts_utc":"2026-01-01T00:01:00Z","seconds_to_close":40,"price_usd":0.55}]
        out=analyze_ticks(ticks)
        self.assertEqual(len(out["sharp_moves_ge_0_10"]),1)
        self.assertEqual(out["sharp_moves_ge_0_10"][0]["news_status"],"NEWS_LINK_REQUIRED")
    def test_weather_revision(self):
        fc=[{"event_ticker":"E","issued_at_utc":"2026-01-01T00:00:00Z","forecast_high_f":40,"market_price_usd":0.3},
            {"event_ticker":"E","issued_at_utc":"2026-01-01T01:00:00Z","forecast_high_f":45,"market_price_usd":0.6}]
        wx=analyze_weather(fc,{"E":46})
        self.assertEqual(wx["events"][0]["forecast_error_f"],1.0)
    def test_hashname_windows_safe(self):
        with tempfile.TemporaryDirectory() as td:
            p=os.path.join(td,"my report:final?.csv"); open(p,"w").write("hello")
            n=hashed_name(p,td); self.assertTrue(is_windows_safe(n)); self.assertIn("__",n)
            rows=export_hashed(td,os.path.join(td,"export"))
            self.assertTrue(any(r["windows_safe"] for r in rows))

if __name__=="__main__":
    unittest.main()

class TestReportRanking(unittest.TestCase):
    def test_rejected_counterfactual_excluded_from_roi_ranking(self):
        from savehumanity_ea3c7a92.reports import rank_event_types, rank_trades
        trades=[
            {"trade_id":"A","event_type":"NBA_full_game","settlement":"SETTLED","stake_usd":10,"entry_price":0.5,"contracts":20,"won":True,"model_p":0.6},
            {"trade_id":"B","event_type":"NBA_full_game","settlement":"SETTLED","stake_usd":0,"entry_price":0.5,"contracts":0,"won":False,"model_p":0.6},
        ]
        ranked=rank_trades([dict(t) for t in trades])
        self.assertEqual([t["trade_id"] for t in ranked],["A"])
        ev=rank_event_types(ranked)
        self.assertEqual(ev[0]["n"],1); self.assertEqual(ev[0]["stake"],10)

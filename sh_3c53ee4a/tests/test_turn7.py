"""Turn 7: weather candidates through the 10 gates (STRAT-WEATHER-REV v2),
prereg v2 freeze verification, EV math parity with staking, and the
idempotent execution path (fake client/store/ledger)."""
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from savehumanity.config import Config
from savehumanity.models import MarketQuote
from savehumanity.preregistration import load_prereg
from savehumanity.engine.weather_candidates import (_ev_per_dollar,
                                                    build_weather_candidates,
                                                    execute_weather_candidate)

NOW_EPOCH = int(datetime(2026, 12, 26, 18, 0, tzinfo=timezone.utc).timestamp())
PACK = Path(__file__).resolve().parent.parent


def _q(**kw):
    base = dict(ticker="HIGHCHI-26DEC26-T32",
                title="Will Chicago high temperature be above 32° on Dec 26?",
                category="Weather", series_ticker="HIGHCHI",
                yes_bid=0.40, yes_ask=0.44, status="active",
                expires_iso="2026-12-26T18:00:00Z",
                retrieved_iso="2026-12-26T17:59:00Z",
                rules_primary="Settles on the Chicago Midway daily high temperature.")
    base.update(kw)
    return MarketQuote(**base)


def _hourly(temp):
    return [{"start_iso": "2026-12-26T18:00:00Z", "temperature_f": temp, "pop_pct": 10}]


def _forecasts(cur=38, prev=30):
    return {"chicago": {"current": _hourly(cur),
                        "prev": _hourly(prev) if prev is not None else None,
                        "source_url": "https://api.weather.gov/gridpoints/LOT/76,73/forecast/hourly",
                        "retrieved_iso": "2026-12-26T17:59:00Z"}}


def _gate(rep, gid):
    return next(r for r in rep["results"] if r["gate_id"] == gid)


class TestWeatherCandidates(unittest.TestCase):
    def _build(self, q, fc, oos=None, **kw):
        args = dict(oos=oos or {"n": 0}, exposure_units_now=0.0, bankroll_ok=True,
                    prereg_ok=True, now_epoch_s=NOW_EPOCH)
        args.update(kw)
        return build_weather_candidates([q], fc, Config(), **args)

    def test_revision_signal_form_and_gates(self):
        out = self._build(_q(), _forecasts(cur=38, prev=30))
        self.assertEqual(out["evaluated"], 1)
        rec = out["records"][0]
        self.assertEqual(rec["kind"], "revision_signal")   # |0.957-0.284| >= 0.08
        self.assertEqual(rec["b_source"], "prev_issue")
        self.assertEqual(rec["side"], "yes")               # pA >> mid
        rep = rec["gate_report"]
        self.assertTrue(_gate(rep, "G1")["passed"])        # NWS provenance + fresh
        self.assertFalse(_gate(rep, "G2")["passed"])       # disagreement 0.673 > 0.12 (honest)
        self.assertFalse(_gate(rep, "G5")["passed"])       # oos_n=0 < 20
        self.assertTrue(_gate(rep, "G10")["passed"])       # rules present, prereg ok, open, demo
        self.assertGreater(rec["ev_per_dollar"], 0.03)     # large model edge at 0.44 ask
        self.assertFalse(rec["allows_trade"])              # mandatory G5 (and fraction) fail

    def test_g10_fails_without_rules_text(self):
        rec = self._build(_q(rules_primary=""), _forecasts())["records"][0]
        self.assertFalse(_gate(rec["gate_report"], "G10")["passed"])
        self.assertIn("G10", rec["gate_report"]["mandatory_failures"])

    def test_standing_evaluation_never_allows_trade(self):
        # prev == current issue -> disagreement ~0; with mature OOS all gates can pass,
        # but kind stays standing_evaluation so allows_trade must stay False (prereg v2).
        oos = {"n": 25, "model_logloss": 0.40, "market_logloss": 0.55}
        rec = self._build(_q(), _forecasts(cur=38, prev=38), oos=oos)["records"][0]
        self.assertEqual(rec["kind"], "standing_evaluation")
        rep = rec["gate_report"]
        self.assertEqual(rep["passed_count"], 10)
        self.assertTrue(rec["allows_trade_any_kind"])
        self.assertFalse(rec["allows_trade"])

    def test_no_prev_issue_uses_sd_inflated_b(self):
        rec = self._build(_q(), _forecasts(cur=38, prev=None))["records"][0]
        self.assertEqual(rec["b_source"], "sd_inflated_x2")
        self.assertEqual(rec["kind"], "standing_evaluation")

    def test_ev_math_matches_staking_formula(self):
        # gross = 0.8*0.5/0.5 - 0.2 = 0.6; fee_pd = 0.07*0.5 = 0.035; slip = 0.02/0.5 = 0.04
        self.assertAlmostEqual(_ev_per_dollar(0.8, 0.5, 0.04), 0.525, places=9)
        self.assertIsNone(_ev_per_dollar(0.8, None, 0.04))
        self.assertIsNone(_ev_per_dollar(0.8, 1.0, 0.04))


class _FakeClient:
    def __init__(self):
        self.calls = []

    def create_order_v2(self, **kw):
        self.calls.append(kw)
        return {"order_id": "fake-1", "status": "executed"}


class _FakeStore:
    def __init__(self):
        self.orders = {}

    def order_seen(self, coid):
        return self.orders.get(coid)

    def record_order(self, coid, ticker, side, price, count, status, resp_json, ts):
        self.orders[coid] = {"ticker": ticker, "side": side, "price": price,
                             "count": count, "status": status, "ts": ts}


class _FakeLedger:
    def __init__(self):
        self.rows = []

    def append(self, kind, payload, recorded_at=None):
        self.rows.append((kind, payload, recorded_at))
        return {"kind": kind, "payload": payload, "recorded_at": recorded_at}


class TestWeatherExecution(unittest.TestCase):
    def _record(self):
        return {"candidate_id": "WXREV-HIGHCHI-26DEC26-T32", "ticker": "HIGHCHI-26DEC26-T32",
                "side": "yes", "kind": "revision_signal", "allows_trade": True,
                "valid_iso": "2026-12-26T18:00:00Z", "price_exec": 0.44,
                "prob_a": 0.957, "ev_per_dollar": 1.0,
                "sized": {"contracts": 5}}

    def test_execute_once_then_duplicate_prevented(self):
        cfg = Config(execute=True)
        client, store, ledger = _FakeClient(), _FakeStore(), _FakeLedger()
        rec = self._record()
        r1 = execute_weather_candidate(rec, cfg, client, store, ledger, "2026-12-26T17:59:30Z")
        self.assertTrue(r1["placed"])
        self.assertEqual(len(client.calls), 1)
        self.assertEqual(client.calls[0]["client_order_id"], r1["client_order_id"])
        r2 = execute_weather_candidate(rec, cfg, client, store, ledger, "2026-12-26T17:59:40Z")
        self.assertFalse(r2["placed"])
        self.assertTrue(r2["duplicate_prevented"])
        self.assertEqual(len(client.calls), 1)  # still exactly one order

    def test_execute_blocked_when_sh_execute_off(self):
        cfg = Config(execute=False)
        client = _FakeClient()
        r = execute_weather_candidate(self._record(), cfg, client, _FakeStore(), _FakeLedger(),
                                      "2026-12-26T17:59:30Z")
        self.assertFalse(r["placed"])
        self.assertEqual(len(client.calls), 0)

    def test_standing_kind_never_executes(self):
        cfg = Config(execute=True)
        rec = self._record()
        rec["kind"] = "standing_evaluation"
        r = execute_weather_candidate(rec, cfg, _FakeClient(), _FakeStore(), _FakeLedger(),
                                      "2026-12-26T17:59:30Z")
        self.assertFalse(r["placed"])


class TestPreregV2(unittest.TestCase):
    def test_v2_frozen_and_verifies(self):
        p = PACK / "data" / "preregistrations" / "STRAT-WEATHER-REV__v2.json"
        prereg = load_prereg(p)
        self.assertEqual(prereg.version, 2)
        self.assertTrue(prereg.verify())
        self.assertIn("gate_ctx_mapping", prereg.entry_thresholds)


if __name__ == "__main__":
    unittest.main()

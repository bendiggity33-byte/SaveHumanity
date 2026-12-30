"""Regression tests for live-tracker P1 failures (arena/9bb503a6).

* ``pnl`` may be explicitly ``None`` on merged evaluation records — code
  calling ``record.get("pnl", {}).get(...)`` must not crash.
* Empty/missing TRACKED_TICKERS must never issue invalid Kalshi API requests
  or print a misleading ``mode=live`` success report.
"""
from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from savehumanity_534a81c9.config import KalshiConfig, Settings
from savehumanity_534a81c9.ledger import Ledger
from savehumanity_534a81c9.pipeline import (
    _pnl_dict, _settle_record, main, parse_tickers, settle_from_feed,
)


def _record() -> dict:
    return {
        "pick_id": "pick-null-pnl-1",
        "event_label": "NBA: Away @ Home (2026-12-30)",
        "strategy_id": "SH-TEST",
        "event_family": "NBA_FULL_GAME",
        "ticker": "KXNBAGAME-TEST",
        "decision": "TRADE",
        "side": "yes",
        "price_dollars": 0.50,
        "contracts": 10,
        "units": 1.0,
        "model_prob": 0.80,
        "market_prob": 0.50,
        "mode": "live",
        "client_order_id": "client-null-pnl-1",
        "order_status": "SENT",
        "order_response": {"order_id": "order-1", "fill_count": "10.00",
                           "remaining_count": "0.00"},
    }


class NullPnlRegression(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.ledger = Ledger(Path(self.temp.name))
        self.settings = Settings(kalshi=KalshiConfig(key_id="test", private_key_pem="test"))

    def tearDown(self):
        self.temp.cleanup()

    def _add_attempt(self, rec: dict):
        self.ledger.log_order_attempt({
            "client_order_id": rec["client_order_id"],
            "ticker": rec["ticker"],
            "status": "SENT",
            "body": {"count": str(rec["contracts"])},
            "response": rec["order_response"],
        })

    def test_pnl_dict_never_returns_none(self):
        self.assertEqual(_pnl_dict({}), {})
        self.assertEqual(_pnl_dict({"pnl": None}), {})
        self.assertEqual(_pnl_dict({"pnl": "corrupt"}), {})
        self.assertEqual(_pnl_dict(None), {})
        self.assertEqual(_pnl_dict({"pnl": {"settled": True}}), {"settled": True})

    def test_settle_from_feed_survives_null_pnl_evaluation(self):
        rec = _record()
        self._add_attempt(rec)
        self.ledger.log_evaluation(rec)
        # Simulate the _merged_records representation of an evaluation with no
        # settlement payload: pnl is explicitly None, not absent.
        with patch.object(self.ledger, "evaluations",
                          return_value=[{**rec, "pnl": None}]), \
             patch("savehumanity_534a81c9.pipeline._settle_record",
                   return_value={"settlement_eligible": True, "pnl": None}):
            row = {"home_team": "Home", "away_team": "Away", "date": "2026-12-30",
                   "home_score": 110, "away_score": 100,
                   "source_url": "https://official.example/final",
                   "verified_final": True, "retrieved_at": "2026-12-30T00:00:00Z",
                   "sha256": "abc"}
            # Must not raise AttributeError on None.get('settled'); a null pnl
            # is never counted as a realized settlement.
            self.assertEqual(settle_from_feed(self.ledger, self.settings, [row]), 0)

    def test_live_opportunities_handles_null_pnl_record(self):
        from savehumanity_534a81c9.pipeline import live_opportunities
        rec = _record()
        self._add_attempt(rec)
        self.ledger.log_evaluation(rec)
        with patch("savehumanity_534a81c9.pipeline._merged_records",
                   return_value=[{**rec, "pnl": None}]), \
             patch("savehumanity_534a81c9.models.logloss_blend_weights",
                   return_value={"w_model": 0.5, "w_market": 0.5, "method": "test"}):
            # Empty scoreboards => loop body skipped, but the weight-fitting
            # scan over _merged_records still executes and must not crash.
            projections, records = live_opportunities(
                self.settings, self.ledger, object(), {}, {}, [])
            self.assertEqual((projections, records), ([], []))

    def test_settle_record_still_works(self):
        rec = _record()
        self._add_attempt(rec)
        self.ledger.log_evaluation(rec)
        out = _settle_record(self.ledger, rec, True, self.settings,
                             {"source": "verified_final", "verified_final": True})
        self.assertTrue(out["settlement_eligible"])
        self.assertTrue(out["pnl"]["settled"])


class EmptyTickersRegression(unittest.TestCase):
    def test_parse_tickers_empty_and_invalid(self):
        self.assertEqual(parse_tickers([]), [])
        self.assertEqual(parse_tickers([""]), [])
        self.assertEqual(parse_tickers(["   ", ",,,", None]), [])
        self.assertEqual(parse_tickers(["../etc/passwd; rm -rf /"]), [])
        self.assertEqual(parse_tickers(["KXNBAGAME-1 KXNFLGAME-2", "KXNBAGAME-1"]),
                         ["KXNBAGAME-1", "KXNFLGAME-2"])

    def test_live_mode_with_empty_tickers_fails_closed_without_api_calls(self):
        out, err = io.StringIO(), io.StringIO()
        with patch("savehumanity_534a81c9.pipeline.Settings.from_env") as env, \
             patch("savehumanity_534a81c9.pipeline.KalshiDemoClient") as client, \
             redirect_stdout(out), redirect_stderr(err):
            rc = main(["--mode", "live", "--tickers"])
        self.assertEqual(rc, 2)
        self.assertIn("NO_TICKERS_CONFIGURED", err.getvalue())
        self.assertNotIn("mode=live evaluations=", out.getvalue())
        env.assert_not_called()
        client.assert_not_called()

    def test_run_live_does_not_autodiscover_by_default(self):
        from savehumanity_534a81c9.pipeline import run_live
        temp = tempfile.TemporaryDirectory()
        try:
            ledger = Ledger(Path(temp.name))
            settings = Settings(kalshi=KalshiConfig(key_id="", private_key_pem=""))
            client = object()
            limits: list[str] = []
            with patch("savehumanity_534a81c9.pipeline.discover_tickers") as disc, \
                 patch("savehumanity_534a81c9.pipeline.collectors.espn_scoreboard",
                       return_value=(None, {})), \
                 patch("savehumanity_534a81c9.pipeline.collectors.fetch_nba_injury_pdf",
                       return_value={"ok": False, "error": "offline"}), \
                 patch("savehumanity_534a81c9.pipeline.live_opportunities",
                       return_value=([], [])), \
                 patch("savehumanity_534a81c9.pipeline.live_props",
                       return_value=([], [], [], 0.0)), \
                 patch("savehumanity_534a81c9.pipeline.live_weather",
                       return_value=({}, "")):
                run_live(settings, ledger, client, [], limits, [], allow_discovery=False)
            disc.assert_not_called()
            self.assertTrue(any("TRACKED_TICKERS" in s for s in limits))
        finally:
            temp.cleanup()


if __name__ == "__main__":
    unittest.main()

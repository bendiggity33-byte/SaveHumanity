"""Turn 12: size-aware staking guard (thin-book / penny-price protection).

Flooring the sizing price bounds EV/$1 and Kelly at penny quotes, caps
contracts per order with stake recomputed, and leaves mid-priced sizing
bit-for-bit unchanged. Weather candidates record both true-price EV
(provenance) and sizing EV (gates/leaderboards)."""
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from savehumanity.config import Config
from savehumanity.models import MarketQuote
from savehumanity.staking import (MAX_CONTRACTS_PER_ORDER, SIZING_PRICE_FLOOR,
                                  kelly_fraction, size_order)
from savehumanity.engine.weather_candidates import (_ev_per_dollar,
                                                    _ev_per_dollar_sizing,
                                                    build_weather_candidates)

NOW_EPOCH = int(datetime(2026, 12, 26, 18, 0, tzinfo=timezone.utc).timestamp())


class TestSizingGuard(unittest.TestCase):
    def test_penny_price_capped_and_floored(self):
        cfg = Config()  # $10k bankroll, $100 unit, max 2 units
        so = size_order(prob_model=0.80, price=0.01, pass_fraction=1.0,
                        disagreement=0.02, spread=0.01, cfg=cfg)
        self.assertGreater(so.ev_per_dollar, 50.0)               # true-price EV explodes
        self.assertEqual(so.price_eff_for_sizing, SIZING_PRICE_FLOOR)
        self.assertLess(so.ev_per_dollar_sizing, so.ev_per_dollar)
        self.assertAlmostEqual(so.ev_per_dollar_sizing, 6.887, places=2)
        # Kelly used for the cap is at the floored price, not the penny quote.
        self.assertAlmostEqual(so.kelly_fraction, kelly_fraction(0.80, 0.10), places=6)
        self.assertLess(so.kelly_fraction, kelly_fraction(0.80, 0.01))
        # Contracts capped; stake/units recomputed from the capped count.
        self.assertEqual(so.contracts, MAX_CONTRACTS_PER_ORDER)
        self.assertAlmostEqual(so.stake_usd, MAX_CONTRACTS_PER_ORDER * 0.01, places=6)
        self.assertAlmostEqual(so.units, so.stake_usd / cfg.unit_usd, places=6)
        self.assertIn("capped", so.sizing_reason)
        self.assertIn("floored", so.sizing_reason)

    def test_mid_price_unaffected(self):
        cfg = Config()
        so = size_order(prob_model=0.70, price=0.55, pass_fraction=1.0,
                        disagreement=0.02, spread=0.04, cfg=cfg)
        self.assertEqual(so.price_eff_for_sizing, 0.55)
        self.assertAlmostEqual(so.ev_per_dollar_sizing, so.ev_per_dollar, places=9)
        self.assertLessEqual(so.contracts, MAX_CONTRACTS_PER_ORDER)
        self.assertLess(so.stake_usd - so.contracts * 0.55, 0.55)  # floor() remainder only
        self.assertNotIn("capped", so.sizing_reason)

    def test_sizing_ev_helper(self):
        self.assertLess(_ev_per_dollar_sizing(0.95, 0.01, 0.0),
                        _ev_per_dollar(0.95, 0.01, 0.0))
        self.assertAlmostEqual(_ev_per_dollar_sizing(0.95, 0.44, 0.04),
                               _ev_per_dollar(0.95, 0.44, 0.04), places=9)
        self.assertIsNone(_ev_per_dollar_sizing(0.95, None, 0.0))


def _q(**kw):
    base = dict(ticker="HIGHCHI-26DEC26-T41",
                title="Will Chicago high temperature be above 41° on Dec 26?",
                category="Weather", series_ticker="HIGHCHI",
                yes_bid=0.01, yes_ask=0.01, status="active",
                expires_iso="2026-12-26T18:00:00Z",
                retrieved_iso="2026-12-26T17:59:00Z",
                rules_primary="Settles on the Chicago Midway daily high temperature.")
    base.update(kw)
    return MarketQuote(**base)


def _hourly(temp):
    return [{"start_iso": "2026-12-26T18:00:00Z", "temperature_f": temp, "pop_pct": 10}]


class TestCandidateSizingEv(unittest.TestCase):
    def test_penny_candidate_records_both_evs_and_caps_contracts(self):
        fc = {"chicago": {"current": _hourly(48), "prev": _hourly(48),
                          "source_url": "https://api.weather.gov/gridpoints/LOT/76,73/forecast/hourly",
                          "retrieved_iso": "2026-12-26T17:59:00Z"}}
        out = build_weather_candidates([_q()], fc, Config(), oos={"n": 0},
                                       exposure_units_now=0.0, bankroll_ok=True,
                                       prereg_ok=True, now_epoch_s=NOW_EPOCH)
        self.assertEqual(out["evaluated"], 1)
        rec = out["records"][0]
        self.assertEqual(rec["price_exec"], 0.01)
        self.assertGreater(rec["ev_per_dollar"], 50.0)                    # true-price provenance
        self.assertLess(rec["ev_per_dollar_sizing"], rec["ev_per_dollar"])
        self.assertIsNotNone(rec["sized"])
        self.assertLessEqual(rec["sized"]["contracts"], MAX_CONTRACTS_PER_ORDER)
        self.assertEqual(rec["sized"]["price_eff_for_sizing"], SIZING_PRICE_FLOOR)


if __name__ == "__main__":
    unittest.main()

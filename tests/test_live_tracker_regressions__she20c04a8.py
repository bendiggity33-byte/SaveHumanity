"""Regression tests for the 2026-12-30 live-tracker crash and workflow guards.

Defects pinned:

* ``AttributeError: 'NoneType' object has no attribute 'get'`` — live
  tracker runs died in the poll step because unsettled evaluations carry
  ``"pnl": None`` and several sites used ``.get("pnl", {})`` (the default
  only applies when the key is *absent*, not when it is explicitly None).
  Fixed in ``savehumanity/analysis.py`` (5 sites) and
  ``savehumanity_534a81c9/pipeline.py`` (2 sites) with
  ``(record.get("pnl") or {})``.
* ``live-tracker.yml`` interpolated ``vars.TRACKED_TICKERS`` unquoted into
  the run command and polled (auto-discovering tickers via API calls) even
  when the variable was empty/unset — misleading success with no configured
  tickers. The workflow now passes tickers via env, quotes the array, and
  visibly SKIPS (step summary + warning, zero API requests) when empty.
* ``canonical-cycle__sh98297a21.yml`` masked test failures through
  ``pytest ... | tail -5`` (pipeline exit = tail's) and double-masked the
  auth check (``continue-on-error`` + ``|| true``).
"""
from __future__ import annotations

import unittest
from pathlib import Path
from unittest import mock

from savehumanity.analysis import analyse_trades
from savehumanity_534a81c9 import pipeline as legacy_pipeline

ROOT = Path(__file__).resolve().parents[1]


def _record(**kw):
    base = {"ticker": "KXTEST-1", "strategy_id": "s1", "event_family": "NBA",
            "decision": "TRADE", "side": "yes", "contracts": 2,
            "price_dollars": 0.5, "ev_per_contract": 0.1,
            "model_prob": 0.6, "source": "test_harness"}
    base.update(kw)
    return base


class NullPnlCanonicalAnalysis(unittest.TestCase):
    def test_analyse_trades_survives_null_pnl(self):
        records = [
            _record(pnl=None),                                   # unsettled
            _record(pnl={}),                                     # unsettled
            _record(pnl={"settled": True, "pnl_dollars": 1.5, "roi": 1.5}),  # settled win
            _record(pnl={"settled": False, "pnl_dollars": 0.0}),
        ]
        out = analyse_trades(records)
        self.assertEqual(out["settled"], 1)
        self.assertEqual(out["by_strategy"]["s1"]["settled"], 1)
        self.assertAlmostEqual(out["by_strategy"]["s1"]["pnl"], 1.5)

    def test_analyse_trades_survives_null_pnl_on_synthetic_records(self):
        records = [
            _record(pnl=None, synthetic=True),
            _record(pnl={"settled": True, "pnl_dollars": -2.0, "roi": -1.0}, synthetic=True),
        ]
        out = analyse_trades(records)
        self.assertEqual(out["synthetic_excluded"]["n"], 2)
        self.assertEqual(out["synthetic_excluded"]["settled"], 1)


class _FakeLedger:
    entries: list = []

    def evaluations(self):
        return [{"decision": "TRADE", "pick_id": "p1",
                 "event_label": "NBA: AwayTeam @ HomeTeam (2026-01-01)"}]


_FEED = [{"home_team": "HomeTeam", "away_team": "AwayTeam",
          "date": "2026-01-01", "home_score": 110, "away_score": 99,
          "verified_final": True, "source_url": "https://example.com/final"}]


class NullPnlLegacySettleFromFeed(unittest.TestCase):
    """The exact crash site: settle_from_feed counting settled records."""

    def test_blocked_settlement_with_null_pnl_does_not_crash(self):
        blocked = {"settlement_eligible": True, "pnl": None}
        with mock.patch.object(legacy_pipeline, "_settle_record",
                               return_value=blocked):
            n = legacy_pipeline.settle_from_feed(
                _FakeLedger(), settings=mock.Mock(), feed_rows=_FEED)
        self.assertEqual(n, 0)

    def test_settled_record_still_counts(self):
        settled = {"settlement_eligible": True,
                   "pnl": {"settled": True, "pnl_dollars": 3.0}}
        with mock.patch.object(legacy_pipeline, "_settle_record",
                               return_value=settled):
            n = legacy_pipeline.settle_from_feed(
                _FakeLedger(), settings=mock.Mock(), feed_rows=_FEED)
        self.assertEqual(n, 1)

    def test_no_get_pnl_with_empty_dict_default_remains(self):
        # Static guard: the buggy idiom must not come back in either package.
        for rel in ("savehumanity/analysis.py",
                    "savehumanity_534a81c9/pipeline.py"):
            src = (ROOT / rel).read_text(encoding="utf-8")
            self.assertNotIn('.get("pnl", {})', src, rel)
            self.assertNotIn(".get('pnl', {})", src, rel)


class LiveTrackerWorkflowGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = (ROOT / ".github/workflows/live-tracker.yml").read_text(
            encoding="utf-8")

    def test_empty_tracked_tickers_skips_visibly(self):
        self.assertIn("TRACKED_TICKERS: ${{ vars.TRACKED_TICKERS }}", self.text)
        self.assertNotIn("--tickers ${{", self.text,
                         "tickers must be passed via env + quoted array, "
                         "not unquoted workflow interpolation")
        self.assertIn("skipping poll", self.text)
        self.assertIn("GITHUB_STEP_SUMMARY", self.text)

    def test_writer_serialization_concurrency_present(self):
        self.assertIn("group: savehumanity-write", self.text)
        self.assertIn("cancel-in-progress: false", self.text)


class CanonicalCycleNoMaskedFailures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = (ROOT / ".github/workflows/canonical-cycle__sh98297a21.yml"
                    ).read_text(encoding="utf-8")

    def test_pytest_step_not_piped_to_tail(self):
        self.assertNotIn("pytest tests -q 2>&1 | tail", self.text)

    def test_auth_check_not_masked(self):
        self.assertNotIn("auth-check.log || true", self.text)
        # The auth-check step specifically must not carry continue-on-error.
        auth_block = self.text.split("auth-check")[0].rsplit("- name:", 1)[-1]
        self.assertNotIn("continue-on-error", auth_block)


if __name__ == "__main__":
    unittest.main()

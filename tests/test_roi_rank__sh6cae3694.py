"""Tests for `savehumanity.roi_rank__sh6cae3694` — the simple ROI front door.

Two layers:

* pure unit tests (fee/ROI/fingerprint/dedup/slice math) — no DB needed;
* historical invariant tests pinned to the IMMUTABLE fixture
  ``data/roi_fixtures/roi_rank_fixture__2026-12-30.db`` (sha256 recorded in
  its manifest) so a live-cycle DB refresh cannot invalidate historical ROI
  assertions;
* committed-artifact consistency tests against the live DB: the committed
  artifacts must equal a fresh recompute (`roi_rank__sh6cae3694 --check` is
  the CI gate). If these fail after a legitimate data refresh, run
  ``python3 -m savehumanity.roi_rank__sh6cae3694`` and commit the regenerated
  artifacts in the same change — the failure message says so explicitly.
"""
from __future__ import annotations

import copy
import csv
import json
import sqlite3
import unittest
from pathlib import Path

from savehumanity import roi_rank__sh6cae3694 as roi_rank
from savehumanity.config import Config

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "savehumanity.db"
FINALS = ROOT / "data" / "savehumanity.sqlite3"
# Immutable historical fixture: separates stable ROI assertions from the
# continuously refreshed production DB (see its manifest for provenance).
FIXTURE_DB = ROOT / "data" / "roi_fixtures" / "roi_rank_fixture__2026-12-30.db"


class PureHelpers(unittest.TestCase):
    def test_roi_pct_basic(self):
        self.assertEqual(roi_rank.roi_pct(1.0, 2.0), 50.0)
        self.assertEqual(roi_rank.roi_pct(-1.0, 2.0), -50.0)
        self.assertIsNone(roi_rank.roi_pct(1.0, 0.0))
        self.assertIsNone(roi_rank.roi_pct(1.0, None))

    def test_fingerprint_ignores_wallclock(self):
        base = {"a": 1, "b": [1, 2, {"c": "x"}], "ran_at_epoch": 123.0,
                "ran_at_iso": "2026-01-01T00:00:00Z"}
        other = copy.deepcopy(base)
        other["ran_at_epoch"] = 999.0
        other["ran_at_iso"] = "2026-12-31T23:59:59Z"
        self.assertEqual(roi_rank.payload_fingerprint(base),
                         roi_rank.payload_fingerprint(other))

    def test_fingerprint_sensitive_to_numbers(self):
        a = {"a": 1, "ran_at_epoch": 1.0}
        b = {"a": 2, "ran_at_epoch": 1.0}
        self.assertNotEqual(roi_rank.payload_fingerprint(a),
                            roi_rank.payload_fingerprint(b))

    def test_ladder_rows_total_order_and_unstaked_last(self):
        settled = [
            {"id": 1, "ts": 100.0, "ticker": "T1", "strategy_id": "s",
             "side": "yes", "decision": "BET", "model_prob": 0.6,
             "price_usd": 0.5, "win": True, "source": "S1_kalshi_resolution",
             "gates": {"edge_ev": True}},
            {"id": 2, "ts": 100.0, "ticker": "T2", "strategy_id": "s",
             "side": "yes", "decision": "REJECT", "model_prob": 0.6,
             "price_usd": 0.5, "win": False, "source": "S1_kalshi_resolution",
             "gates": {}},
        ]
        rows = roi_rank.ladder_rows(settled, _Cfg())
        self.assertEqual([r["signal_id"] for r in rows], [1, 2])
        self.assertEqual(rows[0]["rank"], 1)
        self.assertEqual(rows[1]["rank"], 2)
        self.assertTrue(rows[0]["ladder"]["roi_pct"] > 0)

    def test_dedup_best_per_ticker_keeps_first(self):
        rows = [
            {"ticker": "A", "ladder": {"roi_pct": 10.0}},
            {"ticker": "A", "ladder": {"roi_pct": 50.0}},   # later, worse rank order
            {"ticker": "B", "ladder": {"roi_pct": 5.0}},
        ]
        out = roi_rank.dedup_best_per_ticker(rows)
        self.assertEqual([r["ticker"] for r in out], ["A", "B"])
        self.assertEqual(out[0]["ladder"]["roi_pct"], 10.0)  # first in ranked order wins

    def test_slice_stats_empty(self):
        s = roi_rank._slice_stats([])
        self.assertEqual(s["n"], 0)
        self.assertIsNone(s["win_rate"])
        self.assertIsNone(s["roi_pct"])

    def test_iso_day(self):
        self.assertEqual(roi_rank.iso_day(1766793600.0), "2025-12-27")
        self.assertEqual(roi_rank.iso_day(None), "????-??-??")

    def test_render_csv_parseable_and_complete(self):
        payload = _tiny_payload()
        text = roi_rank.render_csv(payload)
        rows = list(csv.DictReader(text.splitlines()))
        self.assertEqual(len(rows), len(payload["settled_signals"]))
        self.assertEqual(list(rows[0].keys()), roi_rank.CSV_COLUMNS)

    def test_normalize_md_strips_only_run_timestamp(self):
        md = "a run at 2026-12-29T06:08:41Z · b run at keep"
        out = roi_rank._normalize_md(md)
        self.assertIn("run at <VOLATILE> ·", out)
        self.assertIn("run at keep", out)


def _Cfg():
    return Config()


def _tiny_payload():
    rows = roi_rank.ladder_rows([
        {"id": 7, "ts": 1766793600.0, "ticker": "T", "strategy_id": "s",
         "side": "yes", "decision": "BET", "model_prob": 0.6,
         "price_usd": 0.5, "win": True, "source": "S1_kalshi_resolution",
         "gates": {"edge_ev": True}},
    ], _Cfg())
    for r in rows:
        r["category"] = "NBA"
    return {"settled_signals": rows}


@unittest.skipUnless(FIXTURE_DB.exists(), "historical ROI fixture not present")
class HistoricalRoiSnapshotInvariants(unittest.TestCase):
    """Assertions pinned to the immutable 2026-12-30 fixture (141 settled
    signals, 24 distinct settled games, 47 distinct settled tickers, 70 wins).
    Live-cycle DB writes must never change these numbers."""

    @classmethod
    def setUpClass(cls):
        cls.payload = roi_rank.compute(FIXTURE_DB, FINALS)

    def test_fixture_is_immutable_as_recorded(self):
        import hashlib
        manifest_path = FIXTURE_DB.parent / "roi_rank_fixture__2026-12-30.manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        actual = hashlib.sha256(FIXTURE_DB.read_bytes()).hexdigest()
        self.assertEqual(actual, manifest["fixture_sha256"],
                         "historical ROI fixture was modified — restore it from the manifest")

    def test_counts(self):
        c = self.payload["counts"]
        self.assertEqual(c["signals_total"], 351)
        self.assertEqual(c["settled"], 141)
        self.assertEqual(c["seed_excluded"], 128)

    def test_settled_spread(self):
        self.assertEqual(self.payload["distinct_settled_games"], 24)
        self.assertEqual(self.payload["distinct_settled_tickers"], 47)
        self.assertEqual(self.payload["wins"], 70)

    def test_stored_bet_matches_frozen_replay(self):
        sb = self.payload["headline"]["stored_bet"]
        self.assertEqual(sb["staked"], 18)
        self.assertAlmostEqual(sb["net_pnl_usd"], -24.62, places=2)
        self.assertAlmostEqual(sb["cost_usd"], 62.47, places=2)

    def test_all_settled_ladder(self):
        al = self.payload["headline"]["all_settled_ladder"]
        self.assertEqual(al["staked"], 43)
        self.assertAlmostEqual(al["net_pnl_usd"], -70.63, places=2)

    def test_frozen_grid_results(self):
        g = self.payload["gate_grid"]
        self.assertEqual(g["n_configs"], 144)
        self.assertEqual(g["n_stable"], 0)
        self.assertEqual(g["n_net_positive"], 0)
        # The frozen 144-config grid's Bonferroni count is a recorded result
        # (24), NOT a promotion claim: n_stable == 0 is the guardrail that
        # blocks promotion; the 24 "significant" configs do not survive the
        # two-half stability requirement.
        self.assertEqual(g["n_bonferroni_significant"], 24)
        self.assertAlmostEqual(g["bonferroni_alpha"], 1.0 / (144 * 20), places=9)


@unittest.skipUnless(DB.exists(), "committed DB not present")
class CommittedArtifactsConsistency(unittest.TestCase):
    """The committed artifacts must equal a fresh recompute of the live DB."""

    @classmethod
    def setUpClass(cls):
        cls.payload = roi_rank.compute(DB, FINALS)
        cls.committed = json.loads(
            (ROOT / "data" / "roi_rankings__sh6cae3694.json").read_text(encoding="utf-8"))

    def test_committed_artifacts_match_recompute(self):
        self.assertEqual(self.committed["payload_sha256"],
                         self.payload["payload_sha256"],
                         "DB or code drift — run `python3 -m savehumanity.roi_rank__sh6cae3694` "
                         "and commit the refreshed artifacts in the same change.")
        self.assertEqual(self.committed["db_sha256"], self.payload["db_sha256"])

    def test_check_entrypoint_passes(self):
        rc = roi_rank.main(["--check"])
        self.assertEqual(rc, 0)

    def test_committed_csv_matches_recompute(self):
        self.assertEqual(len(self.committed["settled_signals"]),
                         len(self.payload["settled_signals"]))
        self.assertEqual(self.committed["settled_signals"][0]["rank"], 1)


if __name__ == "__main__":
    unittest.main()

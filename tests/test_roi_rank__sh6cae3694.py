"""Tests for `savehumanity.roi_rank__sh6cae3694` — the simple ROI front door.

Two layers:

* pure unit tests (fee/ROI/fingerprint/dedup/slice math) — no DB needed;
* invariant tests on the committed databases (``data/savehumanity.db``).
  The DB is immutable in git, so these are stable fixtures. If they fail
  after a legitimate data refresh, run ``python3 -m savehumanity.roi_rank__sh6cae3694``
  and commit the regenerated artifacts in the same change — the failure
  message says so explicitly.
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

    def test_fingerprint_ignores_db_hashes(self):
        # Session arena/23ebf985: the live DB gains ticks between runs, so its
        # SHA-256 changes while every number stays identical. The fingerprint
        # is over the numbers; DB hashes are informational provenance.
        base = {"a": 1, "db_sha256": "a" * 64, "finals_sha256": "b" * 64,
                "ran_at_epoch": 1.0, "ran_at_iso": "2026-01-01T00:00:00Z"}
        other = copy.deepcopy(base)
        other["db_sha256"] = "c" * 64
        other["finals_sha256"] = "d" * 64
        self.assertEqual(roi_rank.payload_fingerprint(base),
                         roi_rank.payload_fingerprint(other))
        # ...but the hashes remain present in the payload as provenance.
        self.assertIn("db_sha256", base)

    def test_normalize_md_scrubs_run_at_and_db_hash(self):
        text = ("_Generated · run at 2026-12-29T07:09:48Z · "
                "DB sha256 `4b7af8fb26738681…` · payload sha256 `4dca03…`_")
        out = roi_rank._normalize_md(text)
        self.assertIn("run at <VOLATILE> ·", out)
        self.assertIn("DB sha256 `<VOLATILE>`", out)
        self.assertIn("payload sha256 `4dca03…`", out)  # numbers hash stays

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


@unittest.skipUnless(DB.exists(), "committed DB not present")
class CommittedDatabaseInvariants(unittest.TestCase):
    """Fixtures are the committed databases; a failure here means either the
    code drifted or the DB changed without regenerating artifacts."""

    @classmethod
    def setUpClass(cls):
        cls.payload = roi_rank.compute(DB, FINALS)

    def test_counts(self):
        c = self.payload["counts"]
        self.assertEqual(c["signals_total"], 351)
        self.assertEqual(c["settled"], 63)
        self.assertEqual(c["seed_excluded"], 128)

    def test_settled_spread(self):
        self.assertEqual(self.payload["distinct_settled_games"], 16)
        self.assertEqual(self.payload["distinct_settled_tickers"], 31)
        self.assertEqual(self.payload["wins"], 31)

    def test_stored_bet_matches_frozen_replay(self):
        sb = self.payload["headline"]["stored_bet"]
        self.assertEqual(sb["staked"], 12)
        self.assertAlmostEqual(sb["net_pnl_usd"], 8.57, places=2)
        self.assertAlmostEqual(sb["cost_usd"], 30.91, places=2)

    def test_all_settled_ladder(self):
        al = self.payload["headline"]["all_settled_ladder"]
        self.assertEqual(al["staked"], 24)
        self.assertAlmostEqual(al["net_pnl_usd"], 7.34, places=2)

    def test_grid_guardrails_unchanged(self):
        g = self.payload["gate_grid"]
        self.assertEqual(g["n_configs"], 144)
        self.assertEqual(g["n_stable"], 0)
        self.assertEqual(g["n_bonferroni_significant"], 0)

    def test_committed_artifacts_match_recompute(self):
        committed = json.loads((ROOT / "data" / "roi_rankings__sh6cae3694.json")
                               .read_text(encoding="utf-8"))
        self.assertEqual(committed["payload_sha256"],
                         self.payload["payload_sha256"],
                         "DB or code drift — run `python3 -m savehumanity.roi_rank__sh6cae3694` "
                         "and commit the refreshed artifacts in the same change.")

    def test_check_entrypoint_passes(self):
        rc = roi_rank.main(["--check"])
        self.assertEqual(rc, 0)

    def test_csv_has_all_settled_rows(self):
        committed = json.loads((ROOT / "data" / "roi_rankings__sh6cae3694.json")
                               .read_text(encoding="utf-8"))
        self.assertEqual(len(committed["settled_signals"]), 63)
        self.assertEqual(committed["settled_signals"][0]["rank"], 1)


if __name__ == "__main__":
    unittest.main()

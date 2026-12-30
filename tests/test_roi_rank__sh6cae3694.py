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
    """Consistency invariants on the committed database + artifacts.

    The production DB (``data/savehumanity.db``) is continuously updated by
    the autonomous cycle, so hardcoded row counts from a specific DB snapshot
    are NOT stable fixtures (they caused spurious CI failures on 2026-12-30
    when the DB grew from 63 to 141 settled signals). Instead these tests
    verify *internal consistency* properties that must hold for ANY DB state:

    * counts partition the signal population exactly;
    * the committed artifact matches recomputation from the current DB
      (the real reproducibility gate — drift means artifacts are stale);
    * headline/ladder aggregates are internally consistent;
    * the gate grid is structurally complete.

    A failure here means either the code has a bug or the committed artifacts
    are stale relative to the DB — both are actionable.
    """

    @classmethod
    def setUpClass(cls):
        cls.payload = roi_rank.compute(DB, FINALS)

    def test_counts_partition_signal_population(self):
        """Every signal is accounted for: settled + seed_excluded +
        unresolved_no_evidence == signals_total (exact partition)."""
        c = self.payload["counts"]
        self.assertEqual(
            c["settled"] + c["seed_excluded"] + c["unresolved_no_evidence"],
            c["signals_total"],
            "counts do not partition the signal population")
        self.assertGreater(c["signals_total"], 0)

    def test_settled_spread_is_internally_consistent(self):
        """distinct_settled_games/tickers/wins must be bounded by settled."""
        p = self.payload
        self.assertGreaterEqual(p["distinct_settled_games"], 1)
        self.assertGreaterEqual(p["distinct_settled_tickers"], 1)
        self.assertLessEqual(p["distinct_settled_games"], p["counts"]["settled"])
        self.assertLessEqual(p["distinct_settled_tickers"], p["counts"]["settled"])
        self.assertLessEqual(p["wins"], p["counts"]["settled"])
        self.assertGreaterEqual(p["wins"], 0)

    def test_stored_bet_headline_is_internally_consistent(self):
        """stored_bet: roi_pct consistent with net_pnl_usd / cost_usd.

        Note: ``staked`` is a COUNT of staked rows, ``cost_usd`` is the
        dollar cost basis. ROI is computed on cost_usd (deployed capital).
        """
        sb = self.payload["headline"]["stored_bet"]
        self.assertGreaterEqual(sb["n"], 0)
        self.assertGreaterEqual(sb["staked"], 0)
        self.assertLessEqual(sb["staked"], sb["n"])
        self.assertGreaterEqual(sb["cost_usd"], 0)
        if sb["cost_usd"] > 0:
            expected_roi = roi_rank.roi_pct(sb["net_pnl_usd"], sb["cost_usd"])
            self.assertEqual(sb["roi_pct"], expected_roi)

    def test_all_settled_ladder_is_internally_consistent(self):
        """all_settled_ladder: n == settled count, roi consistent with cost."""
        al = self.payload["headline"]["all_settled_ladder"]
        self.assertEqual(al["n"], self.payload["counts"]["settled"])
        self.assertGreaterEqual(al["staked"], 0)
        self.assertLessEqual(al["staked"], al["n"])
        self.assertGreaterEqual(al["cost_usd"], 0)
        if al["cost_usd"] > 0:
            expected_roi = roi_rank.roi_pct(al["net_pnl_usd"], al["cost_usd"])
            self.assertEqual(al["roi_pct"], expected_roi)

    def test_gate_grid_is_structurally_complete(self):
        """gate_grid: fixed config space (144), counts internally consistent."""
        g = self.payload["gate_grid"]
        self.assertEqual(g["n_configs"], 144)  # structural: gate grid size
        self.assertLessEqual(g["n_with_bets"], g["n_configs"])
        self.assertLessEqual(g["n_stable"], g["n_configs"])
        self.assertLessEqual(g["n_net_positive"], g["n_configs"])
        self.assertLessEqual(g["n_bonferroni_significant"], g["n_configs"])
        self.assertLessEqual(len(g["top10"]), 10)

    def test_committed_artifacts_match_recompute(self):
        """The reproducibility gate: committed JSON must match recomputation.

        If this fails, the DB changed without regenerating artifacts — run
        `python3 -m savehumanity.roi_rank__sh6cae3694` and commit the result.
        """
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
        """Committed artifact's settled_signals must match counts.settled."""
        committed = json.loads((ROOT / "data" / "roi_rankings__sh6cae3694.json")
                               .read_text(encoding="utf-8"))
        self.assertEqual(len(committed["settled_signals"]),
                         self.payload["counts"]["settled"])
        if committed["settled_signals"]:
            self.assertEqual(committed["settled_signals"][0]["rank"], 1)


if __name__ == "__main__":
    unittest.main()

"""Tests for `savehumanity.roi_rank__sh6cae3694` — the simple ROI front door.

Three layers:

* pure unit tests (fee/ROI/fingerprint/dedup/slice math) — no DB needed;
* exact invariant tests on a FROZEN SNAPSHOT fixture
  (``tests/fixtures/roi_snapshot__she20c04a8/`` with a SHA-256 manifest).
  The production DB (``data/savehumanity.db``) is rewritten by every
  canonical cycle, so pinning exact counts to it made this suite fail on
  every legitimate data refresh (settled 63 -> 141 broke 6 tests while the
  code and artifacts were correct). Exactness now lives against the
  immutable snapshot; regenerate it only intentionally, updating expected
  values + manifest hashes in the same change;
* production consistency tests on the live committed DB/artifacts:
  structural invariants (counts partition, ladder sums, distinct bounds)
  plus the fingerprint drift detector (committed artifacts must match a
  recomputation from the committed DBs, and ``--check`` must pass). These
  intentionally have no absolute counts.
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
# Frozen snapshot fixture (immutable in git; see MANIFEST.json there).
SNAPSHOT_DIR = ROOT / "tests" / "fixtures" / "roi_snapshot__she20c04a8"
DB = SNAPSHOT_DIR / "savehumanity.db"
FINALS = SNAPSHOT_DIR / "savehumanity.sqlite3"
# Live production databases (change every canonical cycle).
PROD_DB = ROOT / "data" / "savehumanity.db"
PROD_FINALS = ROOT / "data" / "savehumanity.sqlite3"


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


@unittest.skipUnless(DB.exists(), "frozen snapshot fixture not present")
class CommittedDatabaseInvariants(unittest.TestCase):
    """Exact invariants against the FROZEN SNAPSHOT fixture.

    Expected values are the numbers the committed production DBs produced
    when the snapshot was taken (2026-12-30; see MANIFEST.json for source
    and fixture SHA-256s). A failure here means the computation code
    drifted — production data changes must NOT move these numbers. If a
    deliberate snapshot regeneration happens, update the fixture, manifest
    and expectations together.
    """

    @classmethod
    def setUpClass(cls):
        cls.payload = roi_rank.compute(DB, FINALS)

    def test_snapshot_fixture_untampered(self):
        import hashlib
        manifest = json.loads((SNAPSHOT_DIR / "MANIFEST.json")
                              .read_text(encoding="utf-8"))
        for key, path in [("fixture_db_sha256", DB),
                          ("fixture_finals_sha256", FINALS)]:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            self.assertEqual(digest, manifest[key],
                             f"frozen fixture {path.name} changed — regenerate "
                             "the snapshot intentionally (fixture + manifest + "
                             "expectations in one change)")

    def test_counts(self):
        c = self.payload["counts"]
        self.assertEqual(c["signals_total"], 351)
        self.assertEqual(c["settled"], 141)
        self.assertEqual(c["seed_excluded"], 128)
        self.assertEqual(c["unresolved_no_evidence"], 82)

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

    def test_grid_guardrails_unchanged(self):
        g = self.payload["gate_grid"]
        self.assertEqual(g["n_configs"], 144)
        self.assertEqual(g["n_stable"], 0)
        self.assertEqual(g["n_bonferroni_significant"], 24)


@unittest.skipUnless(PROD_DB.exists(), "production DB not present")
class ProductionArtifactConsistency(unittest.TestCase):
    """Structural invariants + drift detection on the LIVE committed DBs.

    No absolute counts here by design: the production DB grows every
    canonical cycle. What must always hold:
    * count partition adds up (total = settled + every exclusion status);
    * headline aggregates are consistent with the per-signal ladder rows;
    * distinct-event counts never exceed the settled count;
    * committed artifacts fingerprint-match a recomputation, ``--check``
      passes, and the artifacts carry every settled row.
    If the fingerprint test fails after a legitimate DB refresh, the fix is
    to regenerate artifacts in the same commit as the DB change:
    ``python3 -m savehumanity.roi_rank__sh6cae3694``.
    """

    @classmethod
    def setUpClass(cls):
        cls.payload = roi_rank.compute(PROD_DB, PROD_FINALS)
        cls.committed = json.loads(
            (ROOT / "data" / "roi_rankings__sh6cae3694.json")
            .read_text(encoding="utf-8"))

    def test_counts_partition(self):
        c = self.payload["counts"]
        others = sum(v for k, v in c.items() if k != "signals_total")
        self.assertEqual(others, c["signals_total"],
                         f"status counts do not partition signals_total: {c}")
        self.assertEqual(c["settled"], len(self.payload["settled_signals"]))

    def test_headline_consistent_with_ladder_rows(self):
        rows = self.payload["settled_signals"]
        ladder_net = round(sum(r["ladder"]["net_pnl_usd"]
                               for r in rows if r["ladder"]), 2)
        self.assertAlmostEqual(
            ladder_net,
            self.payload["headline"]["all_settled_ladder"]["net_pnl_usd"],
            places=2)
        bet_n = sum(1 for r in rows if r["decision"] == "BET")
        self.assertEqual(bet_n, self.payload["headline"]["stored_bet"]["n"])
        self.assertLessEqual(self.payload["wins"],
                             self.payload["counts"]["settled"])
        self.assertLessEqual(self.payload["distinct_settled_games"],
                             self.payload["counts"]["settled"])
        self.assertLessEqual(self.payload["distinct_settled_tickers"],
                             self.payload["counts"]["settled"])

    def test_committed_artifacts_match_recompute(self):
        self.assertEqual(self.committed["payload_sha256"],
                         self.payload["payload_sha256"],
                         "DB or code drift — run `python3 -m savehumanity.roi_rank__sh6cae3694` "
                         "and commit the regenerated artifacts in the same change.")

    def test_check_entrypoint_passes(self):
        rc = roi_rank.main(["--check"])
        self.assertEqual(rc, 0)

    def test_csv_has_all_settled_rows(self):
        self.assertEqual(len(self.committed["settled_signals"]),
                         self.payload["counts"]["settled"])
        if self.committed["settled_signals"]:
            self.assertEqual(self.committed["settled_signals"][0]["rank"], 1)

if __name__ == "__main__":
    unittest.main()

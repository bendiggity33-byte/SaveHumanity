"""Tests for `savehumanity.roi_rank__sh6cae3694` — the simple ROI front door.

Two layers:

* pure unit tests (fee/ROI/fingerprint/dedup/slice math) — no DB needed;
* exact historical invariants on the immutable fixture
  (``data/roi/fixtures/roi_fixture.json``) — stable regardless of live DB
  growth, refreshed only with ``--write-fixture``;
* structural invariants on the committed/live database (``data/savehumanity.db``)
  that must hold as it grows, plus the ``--check`` reproducibility gate.
  If the ``--check`` tests fail after a legitimate data refresh, run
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


@unittest.skipUnless(roi_rank.DEFAULT_FIXTURE.exists(),
                     "immutable ROI fixture not present")
class FrozenFixtureInvariants(unittest.TestCase):
    """Exact historical assertions against the immutable fixture.

    The live ``data/savehumanity.db`` grows every settlement cycle, so exact
    counts asserted against it were invalidated by routine production writes
    (the 2026-12-30 ROI-test failures: 63 -> 141 settled). The fixture is a
    content-addressed snapshot; it changes only when the derivation code
    changes, via ``python3 -m savehumanity.roi_rank__sh6cae3694
    --write-fixture``.
    """

    @classmethod
    def setUpClass(cls):
        cls.fixture = roi_rank.load_fixture()
        cls.rows = cls.fixture["settled_signals"]

    def test_fixture_digest_and_self_consistency(self):
        f = self.fixture
        self.assertEqual(f["fixture_version"], roi_rank.FIXTURE_VERSION)
        self.assertRegex(f["fixture_sha256"], r"^[0-9a-f]{64}$")
        self.assertEqual(f["counts"]["settled"], len(self.rows))
        self.assertEqual(f["wins"], sum(1 for r in self.rows if r["win"]))
        self.assertEqual(f["distinct_settled_tickers"],
                         len({r["ticker"] for r in self.rows if r.get("ticker")}))

    def test_counts(self):
        c = self.fixture["counts"]
        self.assertEqual(c["signals_total"], 351)
        self.assertEqual(c["settled"], 141)
        self.assertEqual(c["seed_excluded"], 128)

    def test_settled_spread(self):
        f = self.fixture
        self.assertEqual(f["distinct_settled_games"], 24)
        self.assertEqual(f["distinct_settled_tickers"], 47)
        self.assertEqual(f["wins"], 70)

    def test_stored_bet_matches_frozen_replay(self):
        sb = self.fixture["headline"]["stored_bet"]
        self.assertEqual(sb["staked"], 18)
        self.assertAlmostEqual(sb["net_pnl_usd"], -24.62, places=2)
        self.assertAlmostEqual(sb["cost_usd"], 62.47, places=2)

    def test_all_settled_ladder(self):
        al = self.fixture["headline"]["all_settled_ladder"]
        self.assertEqual(al["staked"], 43)
        self.assertAlmostEqual(al["net_pnl_usd"], -70.63, places=2)

    def test_grid_guardrails_unchanged(self):
        g = self.fixture["gate_grid"]
        self.assertEqual(g["n_configs"], 144)
        self.assertEqual(g["n_stable"], 0)
        self.assertEqual(g["n_bonferroni_significant"], 24)

    def test_fixture_rows_ranked_and_categorical(self):
        self.assertEqual(self.rows[0]["rank"], 1)
        self.assertEqual([r["rank"] for r in self.rows],
                         list(range(1, len(self.rows) + 1)))
        self.assertIn("category", self.rows[0])


@unittest.skipUnless(DB.exists(), "committed DB not present")
class LiveDatabaseInvariants(unittest.TestCase):
    """Structural invariants on the live DB that must hold regardless of growth.

    These deliberately avoid exact counts: the live DB is appended to by every
    settlement cycle. Growth may only add settled signals, never remove or
    rewrite historical ones.
    """

    @classmethod
    def setUpClass(cls):
        cls.payload = roi_rank.compute(DB, FINALS)
        cls.fixture = roi_rank.load_fixture(roi_rank.DEFAULT_FIXTURE)

    def test_live_grew_monotonically_from_fixture(self):
        live, frozen = self.payload, self.fixture
        self.assertGreaterEqual(live["counts"]["settled"],
                                frozen["counts"]["settled"])
        self.assertGreaterEqual(live["distinct_settled_games"],
                                frozen["distinct_settled_games"])
        self.assertGreaterEqual(live["distinct_settled_tickers"],
                                frozen["distinct_settled_tickers"])
        self.assertGreaterEqual(live["wins"], frozen["wins"])
        self.assertEqual(live["gate_grid"]["n_configs"], 144)

    def test_fixture_history_preserved_in_live_db(self):
        live_ids = {r["signal_id"] for r in self.payload["settled_signals"]}
        frozen_ids = {r["signal_id"] for r in self.fixture["settled_signals"]}
        self.assertTrue(frozen_ids <= live_ids,
                        f"historical settled signals missing from live DB: "
                        f"{sorted(frozen_ids - live_ids)[:5]}")

    def test_no_duplicate_settled_signal_ids(self):
        ids = [r["signal_id"] for r in self.payload["settled_signals"]]
        self.assertEqual(len(ids), len(set(ids)))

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
        self.assertEqual(len(committed["settled_signals"]),
                         self.payload["counts"]["settled"])
        self.assertEqual(committed["settled_signals"][0]["rank"], 1)


if __name__ == "__main__":
    unittest.main()

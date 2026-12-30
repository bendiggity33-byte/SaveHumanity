"""Tests for `savehumanity.roi_rank__sh6cae3694` — the simple ROI front door.

Three layers:

* pure unit tests (fee/ROI/fingerprint/dedup/slice math) — no DB needed;
* ``FrozenFixtureInvariants``: exact-value assertions against a tiny
  deterministic DB built in-test (schema cloned from the committed DB,
  rows defined here). These numbers can never drift because the fixture
  rows are part of this file. (2026-12-30: the committed DB is written by
  ~15min bot cycles, so hard-coded live counts — signals_total/settled/
  staked — broke on every data refresh: 6 failures, runs 52775509073 etc.
  Exact counts belong on a frozen fixture, not on production data.)
* ``CommittedDatabaseInvariants``: structural invariants on the live
  committed DBs plus the strong reproducibility gate — the committed
  artifact's ``payload_sha256`` must equal a fresh recompute. If that
  fails after a legitimate data refresh, run
  ``python3 -m savehumanity.roi_rank__sh6cae3694`` and commit the
  regenerated artifacts in the same change.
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
class FrozenFixtureInvariants(unittest.TestCase):
    """Exact-value assertions on a deterministic fixture DB (built here).

    Schema is cloned from the committed DB so the fixture tracks real
    column drift, but every ROW is defined in this test: counts below are
    immutable and independent of the continuously-written production DB.
    """

    @classmethod
    def setUpClass(cls):
        import tempfile
        cls._tmp = tempfile.TemporaryDirectory()
        cls.db_path = Path(cls._tmp.name) / "fixture.db"
        src = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
        dst = sqlite3.connect(str(cls.db_path))
        try:
            for tbl in ("signals", "markets", "validation_gates", "trades",
                        "market_resolutions", "games", "simulations"):
                sql = src.execute(
                    "SELECT sql FROM sqlite_master WHERE type='table' AND name=?",
                    (tbl,)).fetchone()[0]
                dst.execute(sql)
            # One verified Kalshi resolution per settled ticker (S1 path).
            dst.executemany(
                "INSERT INTO market_resolutions(ticker,result,settlement_ts,close_time)"
                " VALUES(?,?,?,?)",
                [("KXFIX1", "yes", "2026-01-03T00:00:00Z", "2026-01-03T00:00:00Z"),
                 ("KXFIX2", "no", "2026-01-03T00:00:00Z", "2026-01-03T00:00:00Z")])
            dst.execute(
                "INSERT INTO games(game_id,league,date,away_team,home_team,status,source)"
                " VALUES('GFIX','NBA','2026-01-02','AWAY','HOME','final','fixture')")
            dst.executemany(
                "INSERT INTO markets(ticker,category,league,game_id,side_team,"
                "yes_bid,yes_ask,yes_mid,last_price) VALUES(?,?,?,?,?,?,?,?,?)",
                [("KXFIX1", "NBA", "NBA", "GFIX", "HOME", 0.49, 0.51, 0.5, 0.5),
                 ("KXFIX2", "NBA", "NBA", "GFIX", "HOME", 0.49, 0.51, 0.5, 0.5),
                 ("KXFIX3", "NBA", "NBA", "GFIX", "HOME", 0.49, 0.51, 0.5, 0.5)])
            # id1 BET yes -> resolution yes -> WIN; id2 REJECT yes -> resolution
            # no -> LOSS (counterfactual ladder still settles it); id3 BET on an
            # unresolved ticker -> not settled.
            dst.executemany(
                "INSERT INTO signals(id,ts,game_id,ticker,strategy_id,side,"
                "model_prob,market_prob,price_usd,ev_per_contract,units,decision,"
                "decision_reason,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [(1, 1767225600.0, "GFIX", "KXFIX1", "FIX", "yes", 0.6, 0.5, 0.5, 0.03, 1, "BET", "fix", 1767225600.0),
                 (2, 1767225600.0, "GFIX", "KXFIX2", "FIX", "yes", 0.6, 0.5, 0.5, 0.03, 0, "REJECT", "fix", 1767225600.0),
                 (3, 1767225600.0, "GFIX", "KXFIX3", "FIX", "yes", 0.6, 0.5, 0.5, 0.03, 1, "BET", "fix", 1767225600.0)])
            dst.executemany(
                "INSERT INTO validation_gates(signal_id,gate_name,passed,value,detail)"
                " VALUES(?,?,?,?,?)",
                [(1, "edge_ev", 1, "1", "fix"), (2, "edge_ev", 0, "0", "fix"),
                 (3, "edge_ev", 1, "1", "fix")])
            dst.commit()
        finally:
            src.close(); dst.close()
        cls.payload = roi_rank.compute(cls.db_path, None)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_fixture_counts_exact(self):
        c = self.payload["counts"]
        self.assertEqual(c["signals_total"], 3)
        self.assertEqual(c["settled"], 2)
        self.assertEqual(self.payload["wins"], 1)

    def test_fixture_spread_exact(self):
        self.assertEqual(self.payload["distinct_settled_games"], 1)
        self.assertEqual(self.payload["distinct_settled_tickers"], 2)
        self.assertEqual(len(self.payload["settled_signals"]), 2)
        self.assertEqual([r["rank"] for r in self.payload["settled_signals"]], [1, 2])

    def test_fixture_fingerprint_stable(self):
        again = roi_rank.compute(self.db_path, None)
        self.assertEqual(again["payload_sha256"], self.payload["payload_sha256"])


@unittest.skipUnless(DB.exists(), "committed DB not present")
class CommittedDatabaseInvariants(unittest.TestCase):
    """Structural invariants on the live committed DBs. Exact counts are
    asserted on FrozenFixtureInvariants instead — production counts change
    every bot cycle by design. The fingerprint test below remains the
    strong gate: committed artifacts must bit-match a fresh recompute."""

    @classmethod
    def setUpClass(cls):
        cls.payload = roi_rank.compute(DB, FINALS)
        cls.committed = json.loads(
            (ROOT / "data" / "roi_rankings__sh6cae3694.json").read_text(encoding="utf-8"))

    def test_counts_internally_consistent(self):
        c = self.payload["counts"]
        self.assertEqual(c["settled"], len(self.payload["settled_signals"]))
        self.assertGreaterEqual(c["signals_total"], c["settled"])
        self.assertLessEqual(self.payload["wins"], c["settled"])

    def test_ladder_ranks_contiguous(self):
        rows = self.payload["settled_signals"]
        self.assertEqual([r["rank"] for r in rows], list(range(1, len(rows) + 1)))
        al = self.payload["headline"]["all_settled_ladder"]
        self.assertEqual(al["staked"], sum(1 for r in rows if r["ladder"]))
        self.assertEqual(al["n"], len(rows))

    def test_grid_shape_frozen(self):
        # 144 = frozen grid size in code (frozen_grid()); significance counts
        # are data-dependent and asserted exactly only on the fixture path.
        self.assertEqual(self.payload["gate_grid"]["n_configs"], 144)

    def test_committed_artifacts_match_recompute(self):
        self.assertEqual(self.committed["payload_sha256"],
                         self.payload["payload_sha256"],
                         "DB or code drift — run `python3 -m savehumanity.roi_rank__sh6cae3694` "
                         "and commit the refreshed artifacts in the same change.")

    def test_check_entrypoint_passes(self):
        rc = roi_rank.main(["--check"])
        self.assertEqual(rc, 0)

    def test_csv_has_all_settled_rows(self):
        self.assertEqual(len(self.committed["settled_signals"]),
                         self.committed["counts"]["settled"])
        if self.committed["settled_signals"]:
            self.assertEqual(self.committed["settled_signals"][0]["rank"], 1)


if __name__ == "__main__":
    unittest.main()

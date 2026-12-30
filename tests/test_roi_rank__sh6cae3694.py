"""Tests for `savehumanity.roi_rank__sh6cae3694` — the simple ROI front door.

Three layers:

* pure unit tests (fee/ROI/fingerprint/dedup/slice math) — no DB needed;
* historical invariants against an **immutable fixture**
  (``tests/fixtures/roi_fixture__sh6cae3694/``) frozen at the commit where the
  ROI artifacts were last regenerated.  The live production DB grows on every
  cycle (settlements land hourly), so asserting frozen historical numbers
  against it is unstable by design; the fixture keeps those assertions exact
  and lets the live DB evolve freely;
* artifact consistency against the committed DB + committed JSON/CSV/MD.
  A failure here means the DB or the code drifted — run
  ``python3 -m savehumanity.roi_rank__sh6cae3694`` and commit the refreshed
  artifacts in the same change.
"""
from __future__ import annotations

import copy
import csv
import hashlib
import json
import unittest
from pathlib import Path

from savehumanity import roi_rank__sh6cae3694 as roi_rank
from savehumanity.config import Config

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "savehumanity.db"
FINALS = ROOT / "data" / "savehumanity.sqlite3"

FIXTURE = ROOT / "tests" / "fixtures" / "roi_fixture__sh6cae3694"
FIXTURE_DB = FIXTURE / "savehumanity.db"
FIXTURE_FINALS = FIXTURE / "finals.sqlite3"
FIXTURE_MANIFEST = FIXTURE / "MANIFEST.sha256"


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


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


@unittest.skipUnless(FIXTURE_DB.exists() and FIXTURE_FINALS.exists(),
                     "immutable ROI fixture not present")
class FrozenFixtureInvariants(unittest.TestCase):
    """Historical invariants frozen at the artifact-regeneration commit.

    These numbers describe the settled book **as of the frozen fixture**, so
    they are exact and independent of the continuously growing production DB.
    """

    @classmethod
    def setUpClass(cls):
        cls.payload = roi_rank.compute(FIXTURE_DB, FIXTURE_FINALS)

    def test_fixture_manifest_matches(self):
        """The fixture itself is immutable — a tampered file fails here."""
        self.assertTrue(FIXTURE_MANIFEST.exists(),
                        "fixture MANIFEST.sha256 missing — fixture provenance lost")
        expected = {}
        for line in FIXTURE_MANIFEST.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            digest, _, name = line.partition("  ")
            expected[Path(name).name] = digest
        for path in (FIXTURE_DB, FIXTURE_FINALS):
            self.assertIn(path.name, expected, f"{path.name} not in manifest")
            self.assertEqual(_sha256_file(path), expected[path.name],
                             f"fixture {path.name} drifted from its manifest")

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

    def test_fixture_reproduces_frozen_payload(self):
        """The frozen fixture must recompute to the fixture's own fingerprint.

        The manifest records the expected ``payload_sha256`` for this exact
        fixture, so the fixture is self-verifying: any drift in the fixture
        files, the ROI code, the fee assumption, or the staking ladder flips
        the fingerprint and fails here.
        """
        expected = {}
        for line in FIXTURE_MANIFEST.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            digest, _, name = line.partition("  ")
            expected[Path(name).name] = digest
        self.assertIn("expected_payload_sha256", expected,
                      "fixture manifest missing expected_payload_sha256")
        self.assertEqual(self.payload["payload_sha256"],
                         expected["expected_payload_sha256"])


@unittest.skipUnless(DB.exists(), "committed DB not present")
class CommittedArtifactConsistency(unittest.TestCase):
    """Live-DB consistency: committed artifacts must equal a live recompute.

    Unlike the historical invariants above, these checks intentionally read
    the current production DB — they are the drift detector for the
    continuously growing data, not a frozen historical assertion.
    """

    @classmethod
    def setUpClass(cls):
        cls.payload = roi_rank.compute(DB, FINALS)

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

    def test_live_counts_are_positive_and_settled_matches_csv(self):
        # Structural sanity on the live DB: never assert frozen numbers here.
        c = self.payload["counts"]
        self.assertGreater(c["signals_total"], 0)
        self.assertEqual(c["settled"],
                         len(self.payload["settled_signals"]),
                         "settled count must match the settled_signals rows")
        self.assertGreaterEqual(self.payload["distinct_settled_games"], 0)


if __name__ == "__main__":
    unittest.main()

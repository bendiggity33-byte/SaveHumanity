"""Tests for `savehumanity.roi_rank__sh6cae3694` — the simple ROI front door.

Two layers:

* pure unit tests (fee/ROI/fingerprint/dedup/slice math) — no DB needed;
* invariant tests on an IMMUTABLE frozen fixture
  (``tests/fixtures/roi_rank__sh6cae3694``) extracted from the production
  databases by ``scripts/build_roi_fixture__sh6cae3694.py`` and pinned by a
  SHA-256 manifest. Production data appends cannot invalidate these
  assertions; only an intentional change to the ROI computation or the
  fixture can, and both are visible in the diff.

Live-database currency (does the published artifact still match TODAY'S DB?)
is checked where artifacts are published:
``scripts/check_roi_currency__sh6cae3694.py``, run by the ROI workflow.
"""
from __future__ import annotations

import copy
import csv
import hashlib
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


# --------------------------------------------------------------------------
# Frozen-fixture invariants (Priority 4, session arena/d814528d)
#
# These used to assert hard-coded numbers against data/savehumanity.db, which
# scheduled bots rewrite every ~15 minutes. Legitimate data appends therefore
# broke unrelated historical assertions and the only fix was re-baselining —
# which destroys the test's ability to catch a real code regression.
#
# The fixture below is extracted by
# scripts/build_roi_fixture__sh6cae3694.py from the production DBs into a
# small committed snapshot with a SHA-256 manifest. Regenerate it ONLY when
# the ROI computation intentionally changes; never to make a red test green.
# Live-DB currency is a separate question, answered by
# scripts/check_roi_currency__sh6cae3694.py in the ROI publication workflow.
# --------------------------------------------------------------------------
FIXTURE_DIR = ROOT / "tests" / "fixtures" / "roi_rank__sh6cae3694"
FIXTURE_DB = FIXTURE_DIR / "savehumanity.db"
FIXTURE_FINALS = FIXTURE_DIR / "savehumanity.sqlite3"
FIXTURE_MANIFEST = FIXTURE_DIR / "manifest.json"


def _fixture_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@unittest.skipUnless(FIXTURE_DB.exists() and FIXTURE_MANIFEST.exists(),
                     "frozen ROI fixture not present")
class FrozenFixtureInvariants(unittest.TestCase):
    """Deterministic invariants over an immutable, content-addressed snapshot."""

    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(FIXTURE_MANIFEST.read_text(encoding="utf-8"))
        cls.payload = roi_rank.compute(FIXTURE_DB, FIXTURE_FINALS)
        cls.expected = cls.manifest["expected"]

    # -- tamper detection ---------------------------------------------------
    def test_fixture_matches_manifest_hash(self):
        self.assertEqual(_fixture_sha256(FIXTURE_DB),
                         self.manifest["fixture_db_sha256"],
                         "fixture DB was edited by hand — regenerate it with "
                         "scripts/build_roi_fixture__sh6cae3694.py")
        if FIXTURE_FINALS.exists():
            self.assertEqual(_fixture_sha256(FIXTURE_FINALS),
                             self.manifest["fixture_finals_sha256"])

    # -- code drift detection ----------------------------------------------
    def test_recompute_reproduces_frozen_fingerprint(self):
        self.assertEqual(self.payload["payload_sha256"],
                         self.manifest["expected_payload_sha256"],
                         "the ROI computation changed for identical inputs — if that "
                         "was intentional, regenerate the fixture and review the diff")

    def test_published_numbers_match_fixture(self):
        for key in ("counts", "distinct_settled_games", "distinct_settled_tickers",
                    "wins"):
            self.assertEqual(self.payload[key], self.expected[key], key)

    def test_counts_are_internally_consistent(self):
        c = self.payload["counts"]
        bucket_sum = sum(v for k, v in c.items() if k != "signals_total")
        self.assertEqual(c["signals_total"], bucket_sum,
                         "every signal must land in exactly one counted bucket")
        self.assertEqual(c["settled"], len(self.payload["settled_signals"]))
        self.assertGreaterEqual(c["settled"], 0)
        self.assertLessEqual(self.payload["wins"], c["settled"])

    def test_headline_arithmetic(self):
        sb = self.payload["headline"]["stored_bet"]
        self.assertEqual(sb, self.expected["stored_bet"])
        # staked and n_bets are the same count of contracts, and ROI must be
        # reproducible from the stored PnL/cost pair.
        self.assertEqual(sb["staked"], sb["n_bets"])
        if sb["cost_usd"]:
            self.assertAlmostEqual(
                sb["roi_pct"],
                round(100 * sb["net_pnl_usd"] / sb["cost_usd"], 2), places=1)
        al = self.payload["headline"]["all_settled_ladder"]
        self.assertEqual(al, self.expected["all_settled_ladder"])

    def test_grid_guardrails_unchanged(self):
        g = self.payload["gate_grid"]
        # 144 = frozen grid size (600 would be p-hacking; see the pre-registration).
        self.assertEqual(g["n_configs"], 144)
        self.assertEqual(g["n_configs"], self.expected["gate_grid"]["n_configs"])
        # No configuration is promotable on this sample: that is the finding,
        # not a failure to be fixed by changing the numbers.
        self.assertEqual(g["n_promotable_significant_and_stable_positive"], 0,
                         "a promotable config appeared — this needs review, not "
                         "a re-baseline")
        self.assertEqual(g["n_stable"], self.expected["gate_grid"]["n_stable"])
        # Significance is reported with direction; the counts must partition.
        self.assertEqual(
            g["n_bonferroni_significant"],
            g["n_bonferroni_significant_positive"]
            + g["n_bonferroni_significant_negative"]
            + g["n_bonferroni_significant_flat"])
        self.assertEqual(g["n_bonferroni_significant"],
                         self.expected["gate_grid"]["n_bonferroni_significant"])
        self.assertLessEqual(g["n_bonferroni_significant_positive"],
                             g["n_bonferroni_significant"])
        self.assertEqual(g["n_net_positive"], self.expected["gate_grid"]["n_net_positive"])

    def test_settled_ladder_rows_are_ranked_and_complete(self):
        rows = self.payload["settled_signals"]
        self.assertEqual(len(rows), self.expected["n_settled_signals"])
        self.assertEqual([r["rank"] for r in rows], list(range(1, len(rows) + 1)))
        self.assertEqual(len({r["signal_id"] for r in rows}), len(rows))

    def test_no_live_database_dependency(self):
        """The fixture must not be the production DB: assert by identity."""
        self.assertNotEqual(FIXTURE_DB.resolve(), DB.resolve())


if __name__ == "__main__":
    unittest.main()

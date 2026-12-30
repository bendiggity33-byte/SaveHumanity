"""Tests for `savehumanity.roi_rank__sh6cae3694` — the simple ROI front door.

Three layers:

* pure unit tests (fee/ROI/fingerprint/dedup/slice math) — no DB needed;
* ``FrozenFixtureInvariants`` — EXACT expected numbers on a small synthetic
  DB built deterministically in-test. This is the immutable fixture: live
  bot cycles settling more signals can never invalidate it (Priority 4,
  2026-12-30: the committed DB is rewritten every cycle, so exact-count
  assertions against it failed CI within hours — settled grew 63 -> 141).
* ``CommittedDatabaseInvariants`` — self-consistency of the committed
  artifacts vs the committed DB as it exists NOW (fingerprint match via
  ``--check`` plus internal-consistency relations recomputed from the
  payload itself). If the fingerprint fails after a legitimate data
  refresh, run ``python3 -m savehumanity.roi_rank__sh6cae3694`` and commit
  the regenerated artifacts in the same change — the failure message
  says so explicitly. Exact historical counts live only in the frozen
  fixture above.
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


class FrozenFixtureInvariants(unittest.TestCase):
    """Exact-number invariants on a deterministic synthetic DB.

    5 signals: #1 BET win, #2 BET loss, #3 REJECT win, #4 BET unsettled
    (no resolution), #5 seed (excluded). All settled at $0.50 with
    model_prob >= 0.55, so the ladder stakes 5 contracts ($2.50) each:
    win net = 5*(1-.5) - 5*0.07*.25 = +2.4125; loss net = -2.5875.
    These expectations are hand-verified and cannot drift with the live DB.
    """

    @classmethod
    def setUpClass(cls):
        import tempfile
        from savehumanity.db import connect
        cls._tmp = tempfile.TemporaryDirectory(dir=ROOT, prefix="tmp_roi_fixture_")
        cls.db_path = Path(cls._tmp.name) / "fixture.db"
        t0 = 1766793600.0
        conn = connect(cls.db_path)
        try:
            for tk, gid, cat in [("T1", "G1", "NBA"), ("T2", "G2", "NBA"),
                                 ("T3", "G3", "NFL"), ("KX-SEED-1", "GSEED", "NBA")]:
                conn.execute(
                    "INSERT INTO markets(ticker,category,league,game_id,side_team,"
                    "yes_bid,yes_ask,yes_mid,last_price) VALUES(?,?,?,?,?,?,?,?,?)",
                    (tk, cat, cat, gid, "Home", 0.48, 0.52, 0.50, 0.50))
            for tk, res in [("T1", "yes"), ("T2", "no"), ("T3", "yes")]:
                conn.execute(
                    "INSERT INTO market_resolutions(ticker,result,settlement_ts,close_time) "
                    "VALUES(?,?,?,?)", (tk, res, str(t0 + 100000), str(t0 + 100000)))
            sigs = [("G1", "T1", "yes", 0.65, "BET"), ("G2", "T2", "yes", 0.60, "BET"),
                    ("G3", "T3", "yes", 0.55, "REJECT"), ("G4", "T4", "yes", 0.70, "BET"),
                    ("GSEED", "KX-SEED-1", "yes", 0.70, "BET")]
            for i, (gid, tk, side, mp, dec) in enumerate(sigs, 1):
                conn.execute(
                    "INSERT INTO signals(id,ts,game_id,ticker,strategy_id,side,model_prob,"
                    "market_prob,price_usd,ev_per_contract,units,decision) "
                    "VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                    (i, t0 + i, gid, tk, "SH-FIXTURE", side, mp, 0.50, 0.50, 0.05, 1, dec))
                conn.execute("INSERT INTO validation_gates(signal_id,gate_name,passed) VALUES(?,?,?)",
                             (i, "edge_ev", 1 if dec == "BET" else 0))
            conn.commit()
        finally:
            conn.close()
        cls.payload = roi_rank.compute(cls.db_path, None)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_counts(self):
        c = self.payload["counts"]
        self.assertEqual(c["signals_total"], 5)
        self.assertEqual(c["settled"], 3)
        self.assertEqual(c["seed_excluded"], 1)

    def test_settled_spread(self):
        self.assertEqual(self.payload["distinct_settled_games"], 3)
        self.assertEqual(self.payload["distinct_settled_tickers"], 3)
        self.assertEqual(self.payload["wins"], 2)

    def test_stored_bet_matches_frozen_replay(self):
        sb = self.payload["headline"]["stored_bet"]
        self.assertEqual(sb["staked"], 2)
        self.assertAlmostEqual(sb["cost_usd"], 5.0, places=2)
        self.assertAlmostEqual(sb["net_pnl_usd"], -0.17, places=2)

    def test_all_settled_ladder(self):
        al = self.payload["headline"]["all_settled_ladder"]
        self.assertEqual(al["staked"], 3)
        self.assertAlmostEqual(al["cost_usd"], 7.5, places=2)
        self.assertAlmostEqual(al["net_pnl_usd"], 2.24, places=2)

    def test_grid_guardrails_unchanged(self):
        g = self.payload["gate_grid"]
        self.assertEqual(g["n_configs"], 144)
        self.assertEqual(g["n_stable"], 0)
        self.assertEqual(g["n_bonferroni_significant"], 0)
        self.assertAlmostEqual(g["bonferroni_alpha"], 0.05 / 144, places=12)


@unittest.skipUnless(DB.exists(), "committed DB not present")
class CommittedDatabaseInvariants(unittest.TestCase):
    """Self-consistency of committed artifacts vs the committed DB.

    Exact counts are NOT asserted here (Priority 4): scheduled cycles
    legitimately settle more signals every run. What must always hold:
    the payload recomputes from the DB (fingerprint, below), counts add
    up, and headline slices equal the sums of their rows.
    """

    @classmethod
    def setUpClass(cls):
        cls.payload = roi_rank.compute(DB, FINALS)

    def test_counts_add_up(self):
        c = self.payload["counts"]
        rows = self.payload["settled_signals"]
        self.assertEqual(c["settled"], len(rows))
        # signals_total == settled + every non-settled status bucket
        others = sum(v for k, v in c.items()
                     if k not in ("signals_total", "settled") and isinstance(v, int))
        self.assertEqual(c["signals_total"], c["settled"] + others)
        # and signals_total is the DB's actual signal count right now
        with sqlite3.connect(f"file:{DB}?mode=ro", uri=True) as raw:
            db_total = raw.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
        self.assertEqual(c["signals_total"], db_total)

    def test_settled_spread_consistent(self):
        rows = self.payload["settled_signals"]
        self.assertEqual(self.payload["wins"], sum(1 for r in rows if r["win"]))
        self.assertEqual(self.payload["distinct_settled_tickers"],
                         len({r["ticker"] for r in rows}))
        self.assertGreaterEqual(self.payload["distinct_settled_games"], 1)

    def test_stored_bet_consistent(self):
        rows = self.payload["settled_signals"]
        bet_rows = [r for r in rows if r["decision"] == "BET"]
        sb = self.payload["headline"]["stored_bet"]
        self.assertEqual(sb["n"], len(bet_rows))
        self.assertEqual(sb["staked"], sum(1 for r in bet_rows if r["ladder"]))
        self.assertAlmostEqual(
            sb["net_pnl_usd"],
            round(sum(r["ladder"]["net_pnl_usd"] for r in bet_rows if r["ladder"]), 2),
            places=2)

    def test_all_settled_ladder_consistent(self):
        rows = self.payload["settled_signals"]
        al = self.payload["headline"]["all_settled_ladder"]
        self.assertEqual(al["n"], len(rows))
        self.assertEqual(al["staked"], sum(1 for r in rows if r["ladder"]))
        self.assertAlmostEqual(
            al["net_pnl_usd"],
            round(sum(r["ladder"]["net_pnl_usd"] for r in rows if r["ladder"]), 2),
            places=2)

    def test_grid_structure(self):
        # Frozen grid shape + alpha are invariants; HOW MANY configs clear
        # Bonferroni is a finding, not an invariant (it grew 0 -> 24 as the
        # settled sample grew — see reports/ROI_ANALYSIS.md honesty notes;
        # clustered-uncertainty review lives in research_stats/actual_roi).
        g = self.payload["gate_grid"]
        self.assertEqual(g["n_configs"], 144)
        self.assertAlmostEqual(g["bonferroni_alpha"], 0.05 / 144, places=12)
        self.assertGreaterEqual(g["n_stable"], 0)
        self.assertLessEqual(g["n_stable"], g["n_configs"])
        self.assertLessEqual(g["n_bonferroni_significant"], g["n_configs"])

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

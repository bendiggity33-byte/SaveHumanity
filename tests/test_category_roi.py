"""Tests for savehumanity.category_roi (category market-price baselines).

Covers: hand-computed PnL, strategy side selection, the no-lookahead entry rule on a
synthetic database, and that the committed snapshot reproduces the committed ranking.
"""
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from savehumanity import category_roi as cr  # noqa: E402


class SettleAndFee(unittest.TestCase):
    def test_win_hand_computed(self):
        # buy yes at 0.70, yes wins: gross 0.30, fee 0.07*0.70*0.30 = 0.0147
        b = cr.settle_bet("yes", 0.70, 1)
        self.assertTrue(b["won"])
        self.assertAlmostEqual(b["fee"], 0.0147, places=6)
        self.assertAlmostEqual(b["net"], 0.2853, places=6)
        self.assertAlmostEqual(b["ret"], 0.2853 / 0.70, places=6)

    def test_loss_hand_computed(self):
        # buy no at 0.40, yes wins so no loses: gross -0.40, fee 0.07*0.40*0.60 = 0.0168
        b = cr.settle_bet("no", 0.40, 1)
        self.assertFalse(b["won"])
        self.assertAlmostEqual(b["net"], -0.40 - 0.0168, places=6)


class PositionRules(unittest.TestCase):
    def m(self, bid, ask):
        return {"yes_bid": bid, "yes_ask": ask, "result_yes": 1, "close": "", "category": "X"}

    def test_favorite_picks_priced_side(self):
        self.assertEqual(cr.position("FAVORITE", self.m(0.69, 0.71)), ("yes", 0.71))
        self.assertEqual(cr.position("FAVORITE", self.m(0.29, 0.31)), ("no", 1 - 0.29))

    def test_longshot_is_the_opposite_side(self):
        self.assertEqual(cr.position("LONGSHOT", self.m(0.69, 0.71)), ("no", 1 - 0.69))
        self.assertEqual(cr.position("LONGSHOT", self.m(0.29, 0.31)), ("yes", 0.31))

    def test_always_sides(self):
        self.assertEqual(cr.position("YES_ALL", self.m(0.40, 0.42)), ("yes", 0.42))
        self.assertEqual(cr.position("NO_ALL", self.m(0.40, 0.42)), ("no", 0.60))


class NoLookahead(unittest.TestCase):
    """The entry tick must be the latest tick at or before close-1h, never later."""

    def _db(self):
        tmp = Path(tempfile.mkdtemp()) / "t.db"
        c = sqlite3.connect(tmp)
        c.executescript("""
            CREATE TABLE market_resolutions (ticker TEXT, category TEXT, result TEXT, close_time TEXT);
            CREATE TABLE price_ticks (id INTEGER PRIMARY KEY, ticker TEXT, ts REAL,
                seconds_to_close REAL, yes_bid REAL, yes_ask REAL, last_price REAL, source TEXT);
        """)
        # close = 2026-12-28T07:00:00Z ; cutoff = 06:00:00Z
        close_ep = 1798441200.0  # 2026-12-28T07:00:00Z
        c.execute("INSERT INTO market_resolutions VALUES ('T1','NBA','no','2026-12-28T07:00:00Z')")
        ticks = [
            (close_ep - 7200, 0.30, 0.32, 0.31),   # 2h before: eligible
            (close_ep - 3599, 0.90, 0.92, 0.91),   # 59 min before: NOT eligible (after cutoff)
            (close_ep - 60,   0.95, 0.97, 0.96),   # 1 min before: NOT eligible
        ]
        for ts, b, a, l in ticks:
            c.execute("INSERT INTO price_ticks (ticker, ts, seconds_to_close, yes_bid, yes_ask, "
                      "last_price, source) VALUES ('T1', ?, 0, ?, ?, ?, 'kalshi_demo')",
                      (ts, b, a, l))
        c.commit()
        c.close()
        return tmp

    def test_entry_is_latest_tick_before_cutoff(self):
        rows, stats = cr.build_snapshot_rows(self._db())
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["yes_ask"], "0.3200")   # the 2h-before tick, not the later ones
        self.assertEqual(rows[0]["result_yes"], 0)
        self.assertEqual(stats["kept"], 1)


class CommittedReproduction(unittest.TestCase):
    def test_committed_snapshot_reproduces_committed_ranking(self):
        rc = cr.run_rank(cr.DATASET_DIR, cr.RANK_DIR, cr.REPORT, check=True)
        self.assertEqual(rc, 0)

    def test_committed_manifest_hash_matches_file(self):
        man = json.loads((cr.DATASET_DIR / "category_baseline_manifest.json").read_text())
        self.assertEqual(man["snapshot_sha256"], cr._sha256(cr.DATASET_DIR / cr.SNAPSHOT_NAME))

    def test_headline_group_is_at_least_headline_n(self):
        result = cr.rank(cr.load_snapshot(cr.DATASET_DIR / cr.SNAPSHOT_NAME))
        for g in result["groups"]:
            if g["rank"] is not None:
                self.assertGreaterEqual(g["n"], cr.MIN_N)


if __name__ == "__main__":
    unittest.main()

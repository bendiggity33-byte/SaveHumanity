"""Tests for savehumanity.category_audit__shb5c12721 (stdlib unittest)."""
from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from savehumanity import category_audit__shb5c12721 as cat


def _make_db(path: Path) -> None:
    c = sqlite3.connect(str(path))
    c.executescript(
        """
        CREATE TABLE markets (ticker TEXT PRIMARY KEY, event_ticker TEXT, series_ticker TEXT, title TEXT,
          category TEXT, league TEXT, yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL,
          open_interest INTEGER, volume INTEGER, close_time TEXT, game_id TEXT, market_kind TEXT,
          side_team TEXT, line REAL, source TEXT, retrieved_at REAL, price_ranges TEXT);
        CREATE TABLE price_ticks (id INTEGER PRIMARY KEY AUTOINCREMENT, ticker TEXT NOT NULL, ts REAL NOT NULL,
          seconds_to_close REAL, yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL, source TEXT);
        CREATE TABLE price_moves (id INTEGER PRIMARY KEY AUTOINCREMENT, ticker TEXT, ts REAL,
          from_price REAL, to_price REAL, move_usd REAL, news_urls TEXT, news_status TEXT, notes TEXT);
        """
    )
    # NBA market: active, tight book, real source
    c.execute("INSERT INTO markets VALUES ('KXNBAPTS-A','EV1','KXNBAPTS','t','Other',NULL,0.40,0.42,0.41,0.41,10,100,NULL,NULL,NULL,NULL,NULL,'kalshi_demo',0,NULL)")
    # Weather market: synthetic-looking ticker, not active
    c.execute("INSERT INTO markets VALUES ('KXHIGH-SEED-DEMO','EVS','KXHIGH-SEED-DEMO','t','Other',NULL,0,0,0,0,0,0,NULL,NULL,NULL,NULL,NULL,'SEED_SYNTHETIC',0,NULL)")
    c.execute("INSERT INTO markets VALUES ('KXHIGHCHI-26DEC28-T40','EVW','KXHIGHCHI','t','Other',NULL,0,0,0,0,0,0,NULL,NULL,NULL,NULL,NULL,'kalshi_demo',0,NULL)")
    # ticks: NBA ticker has a tick before and after the jump, 2h to close
    c.executemany(
        "INSERT INTO price_ticks (ticker, ts, seconds_to_close, yes_mid, last_price, source) VALUES (?,?,?,?,?,?)",
        [
            ("KXNBAPTS-A", 1000.0, 9000.0, 0.41, 0.41, "kalshi_demo"),
            ("KXNBAPTS-A", 2000.0, 8000.0, 0.60, 0.60, "kalshi_demo"),
            ("KXNBAPTS-A", 3000.0, 7000.0, 0.70, 0.70, "kalshi_demo"),
        ],
    )
    # jump UP from 0.41 to 0.60 at ts 1500 (prior tick at 1000 is 0.41 -> clean)
    c.execute("INSERT INTO price_moves (ticker, ts, from_price, to_price, move_usd, news_status) VALUES ('KXNBAPTS-A',1500,0.41,0.60,0.19,'NO_NEWS_FOUND')")
    # jump with failed news and seed-free but no prior tick
    c.execute("INSERT INTO price_moves (ticker, ts, from_price, to_price, move_usd, news_status) VALUES ('KXNBAPTS-A',2500,0.60,0.30,-0.30,'NEWS_FETCH_FAILED: HTTP 503')")
    c.commit()
    c.close()


class TestCategoryAudit(unittest.TestCase):
    def test_spec_hash_is_stable(self) -> None:
        self.assertEqual(len(cat.SPEC_HASH), 64)
        self.assertEqual(cat.SPEC_HASH, cat.SPEC_HASH)
        self.assertEqual(len(cat.FROZEN_SPEC["gates_in_order"]), 10)

    def test_is_synthetic(self) -> None:
        self.assertTrue(cat._is_synthetic("SEED_SYNTHETIC"))
        self.assertTrue(cat._is_synthetic("kalshi_demo", "KXHIGH-SEED-DEMO"))
        self.assertFalse(cat._is_synthetic("kalshi_demo", "KXNBAPTS-A"))

    def test_clustered_t_collapses_correlated_rows(self) -> None:
        deltas = [1.0, 1.0, 1.0, 1.0]
        n_cl, t_cl = cat._clustered_t(deltas, ["a", "a", "b", "b"])
        self.assertEqual(n_cl, 2)
        # identical cluster means -> zero variance -> None
        self.assertIsNone(t_cl)

    def test_arm_delta_and_cost_are_mirror_images(self) -> None:
        up = {"move": 0.2, "to": 0.6, "from": 0.4, "final_px": 0.7, "next_px": 0.65}
        self.assertAlmostEqual(cat.arm_delta(up, "FOLLOW", "final"), 0.1)
        self.assertAlmostEqual(cat.arm_delta(up, "FADE", "final"), -0.1)
        self.assertAlmostEqual(cat.arm_cost(up, "FOLLOW"), 0.6)
        self.assertAlmostEqual(cat.arm_cost(up, "FADE"), 0.4)
        down = {"move": -0.2, "to": 0.3, "from": 0.5, "final_px": 0.2, "next_px": 0.25}
        # FOLLOW on a DOWN jump buys NO at 1-0.3; price fell to 0.2 -> NO up 0.1
        self.assertAlmostEqual(cat.arm_delta(down, "FOLLOW", "final"), 0.1)
        self.assertAlmostEqual(cat.arm_cost(down, "FOLLOW"), 0.7)

    def test_gate_results_and_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "t.db"
            _make_db(db)
            out_json = Path(tmp) / "o.json"
            out_md = Path(tmp) / "o.md"
            payload = cat.run(db_path=db, json_out=out_json, md_out=out_md)
            self.assertEqual(payload["total_jump_moves_ge_010"], 2)
            self.assertEqual(payload["eligible_records"], 2)
            cov = payload["coverage_by_category"]
            self.assertIn("NBA", cov)
            self.assertEqual(cov["NBA"]["jump_moves_ge_010"], 2)
            self.assertEqual(cov["NBA"]["news_verified_moves"], 1)
            self.assertEqual(cov["NBA"]["news_failed_moves"], 1)
            # gate G5 (clean jump): first move has prior tick 0.41 vs from 0.41 -> pass; second has prior 0.60 vs from 0.60 -> pass
            self.assertEqual(payload["gate_framework"]["_marginal_gate_pass_rates"]["G5_clean_jump"]["passed"], 2)
            # G8 news: second move fails
            self.assertEqual(payload["gate_framework"]["_marginal_gate_pass_rates"]["G8_news_verified"]["passed"], 1)
            on_disk = json.loads(out_json.read_text())
            self.assertEqual(on_disk["spec_hash_sha256"], cat.SPEC_HASH)
            self.assertIn("CATEGORY COVERAGE AUDIT", out_md.read_text())

    def test_read_only_no_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "t.db"
            _make_db(db)
            before = sqlite3.connect(str(db)).execute("SELECT COUNT(*) FROM price_moves").fetchone()[0]
            cat.run(db_path=db, json_out=Path(tmp) / "o.json", md_out=Path(tmp) / "o.md")
            after = sqlite3.connect(str(db)).execute("SELECT COUNT(*) FROM price_moves").fetchone()[0]
            self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()

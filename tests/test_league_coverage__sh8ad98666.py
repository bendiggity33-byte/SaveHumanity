"""Offline unit tests for the multi-league coverage audit (session arena/8ad98666).

All fixtures are synthetic: no network, no real DB writes. The audit is asserted
run against either the canonical read-only DB (smoke, guarded) or a temp fixture DB.
"""
import json
import os
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import savehumanity.league_coverage__sh8ad98666 as lc


def _make_fixture_db(path):
    if os.path.exists(path):
        os.remove(path)
    conn = sqlite3.connect(path)
    conn.executescript("""
    CREATE TABLE markets (
      ticker TEXT PRIMARY KEY, event_ticker TEXT, series_ticker TEXT, title TEXT,
      category TEXT, league TEXT, yes_bid REAL, yes_ask REAL, yes_mid REAL,
      last_price REAL, open_interest REAL, volume REAL, close_time TEXT,
      game_id TEXT, market_kind TEXT, side_team TEXT, line REAL,
      source TEXT, retrieved_at REAL, price_ranges TEXT);
    CREATE TABLE signals (
      id INTEGER PRIMARY KEY, ts REAL, game_id TEXT, ticker TEXT, strategy_id TEXT,
      side TEXT, model_prob REAL, market_prob REAL, price_usd REAL,
      ev_per_contract REAL, units INTEGER, decision TEXT, decision_reason TEXT,
      created_at REAL);
    CREATE TABLE simulations (
      id INTEGER PRIMARY KEY, game_id TEXT, ts REAL, estimator_a_home_win REAL,
      estimator_b_home_win REAL, disagreement REAL, blended_home_win REAL,
      market_home_win REAL, final_home_win REAL, n_sims INTEGER, inj_swing REAL,
      notes TEXT, estimator_c_home_win REAL);
    CREATE TABLE games (
      game_id TEXT PRIMARY KEY, league TEXT, date TEXT, tip_time TEXT, away_team TEXT,
      home_team TEXT, status TEXT, away_score REAL, home_score REAL, q1_away REAL,
      q2_away REAL, q3_away REAL, q4_away REAL, q1_home REAL, q2_home REAL,
      q3_home REAL, q4_home REAL, source TEXT, verified INTEGER, retrieved_at REAL);
    CREATE TABLE trades (
      id INTEGER PRIMARY KEY, signal_id INTEGER, client_order_id TEXT, ticker TEXT,
      side TEXT, contracts INTEGER, price_usd REAL, units INTEGER, strategy_id TEXT,
      category TEXT, league TEXT, status TEXT, entry_reason TEXT, exit_reason TEXT,
      placed_at REAL, settled_at REAL, outcome TEXT, pnl_usd REAL,
      kalshi_order_id TEXT, source TEXT);
    CREATE TABLE validation_gates (
      id INTEGER PRIMARY KEY, signal_id INTEGER, gate_name TEXT, passed INTEGER,
      value TEXT, detail TEXT);
    CREATE TABLE market_resolutions (
      ticker TEXT, series_ticker TEXT, category TEXT, title TEXT, result TEXT,
      close_time TEXT, settlement_ts TEXT, source TEXT, retrieved_at REAL);
    CREATE TABLE price_ticks (
      id INTEGER PRIMARY KEY, ticker TEXT, ts REAL, seconds_to_close REAL,
      yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL, source TEXT);
    """)
    # markets
    conn.execute("INSERT INTO markets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                 ("KXNFLGAME-A-X", "KXNFLGAME-A", "KXNFLGAME", "A vs B", "NFL", "NFL",
                  0.4, 0.6, 0.5, 0.5, 100, 50, "2026-12-31T20:00:00Z", None, None, None, None,
                  "kalshi_demo", 1798240000.0, None))
    conn.execute("INSERT INTO markets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                 ("KXNFLGAME-B-X", "KXNFLGAME-B", "KXNFLGAME", "C vs D", "NFL", "NFL",
                  0.0, 0.0, None, None, 0, 0, "2026-12-31T20:00:00Z", None, None, None, None,
                  "kalshi_demo", 1798240000.0, None))
    conn.execute("INSERT INTO markets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                 ("KXNCAAWBGAME-C-X", "KXNCAAWBGAME-C", "KXNCAAWBGAME", "E vs F", "NCAA Women's Basketball", "NCAA-WB",
                  0.0, 0.0, None, None, 0, 0, "2026-12-31T20:00:00Z", None, None, None, None,
                  "kalshi_demo", 1798240000.0, None))
    # SEED market row for the SEED signal
    conn.execute("INSERT INTO markets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                 ("KXNFL-SEED-MTNSUM-MTN", "KXNFL-SEED-MTNSUM", "KXNFL-SEED", "Seed NFL game", "NFL", "NFL",
                  0.0, 0.0, None, None, 0, 0, "2026-12-31T20:00:00Z", None, None, None, None,
                  "kalshi_demo", 1798240000.0, None))
    # signals
    conn.execute("INSERT INTO signals VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                 (1, 1798240000.0, None, "KXNFLGAME-A-X", "STRAT-FIX", "yes",
                  0.6, 0.5, 0.5, 0.05, 1, "BET", "9/10 gates; a", 1798240000.0))
    conn.execute("INSERT INTO signals VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                 (2, 1798241000.0, None, "KXNFL-SEED-MTNSUM-MTN", "STRAT-FIX", "yes",
                  0.6, 0.6, 0.6, 0.01, 0, "REJECT", "4/10 gates; b", 1798241000.0))
    # validation gates
    conn.execute("INSERT INTO validation_gates VALUES (?, ?, ?, ?, ?, ?)", (1, 1, "PROVENANCE", 1, "ok", ""))
    conn.execute("INSERT INTO validation_gates VALUES (?, ?, ?, ?, ?, ?)", (2, 1, "EDGE_EV", 1, "ok", ""))
    conn.execute("INSERT INTO validation_gates VALUES (?, ?, ?, ?, ?, ?)", (3, 2, "PROVENANCE", 0, "fail", ""))
    # simulations
    conn.execute("INSERT INTO simulations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                 (1, "G1", 1798240000.0, 0.6, 0.5, 0.1, 0.55, 0.5, None, 1000, 0.0, "notes", None))
    # games
    conn.execute("INSERT INTO games VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                 ("G1", "NFL", "2026-12-29", "2026-12-29T19:00:00Z", "Awk", "Home", "scheduled",
                  None, None, None, None, None, None, None, None, None, None,
                  "SEED_SYNTHETIC", 0, 1798240000.0))
    # trades
    conn.execute("INSERT INTO trades VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                 (1, 1, "coid-1", "KXNFLGAME-A-X", "yes", 5, 0.5, 1, "STRAT-FIX", "NFL", "NFL",
                  "executed", "ok", None, 1798240000.0, None, None, None, "kalshi_demo", None))
    # market_resolutions
    conn.execute("INSERT INTO market_resolutions VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                 ("KXNFLGAME-A-X", "KXNFLGAME", "NFL", "A vs B", "yes", "2026-12-31T20:00:00Z", None, "kalshi_demo", 1798240000.0))
    # price_ticks
    conn.execute("INSERT INTO price_ticks VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                 (1, "KXNFLGAME-A-X", 1798240000.0, 3600.0, 0.45, 0.55, 0.5, 0.5, "kalshi_demo"))
    conn.execute("INSERT INTO price_ticks VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                 (2, "KXNFLGAME-A-X", 1798241000.0, 3500.0, 0.46, 0.54, 0.5, 0.5, "kalshi_demo"))
    conn.commit()
    conn.close()


class TestLeagueCoverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="league_coverage_test_")
        cls.db = os.path.join(cls.tmp, "fixture.db")
        _make_fixture_db(cls.db)

    # --- classification ---
    def test_classify_book_two_sided(self):
        self.assertEqual(lc.classify_book(0.4, 0.6), "two_sided")

    def test_classify_book_dead_00(self):
        self.assertEqual(lc.classify_book(0.0, 0.0), "dead_00")

    def test_classify_book_dead_0_100(self):
        self.assertEqual(lc.classify_book(0.0, 1.0), "dead_0_100")

    def test_classify_book_none(self):
        self.assertEqual(lc.classify_book(None, 0.5), "none")

    def test_classify_book_crossed(self):
        self.assertEqual(lc.classify_book(0.7, 0.4), "suspect_crossed")

    def test_classify_book_one_sided_ask(self):
        self.assertEqual(lc.classify_book(0.0, 0.5), "one_sided_ask")

    # --- audit ---
    def test_open_ro_mode_ro(self):
        conn = lc._open_ro(self.db)
        try:
            try:
                conn.execute("INSERT INTO markets VALUES ('X','X','X','X','X','X',0.0,0.0,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,'x',0,NULL)")
                raised = None
            except sqlite3.OperationalError as e:
                raised = e
            self.assertIsNotNone(raised, "read-only connection must reject writes")
        finally:
            conn.close()

    def test_audit_build(self):
        audit = lc.build_audit(self.db)
        self.assertEqual(audit["db_path"], os.path.abspath(self.db))
        self.assertIn("NFL", audit["leagues"])
        self.assertIn("NCAA Women's Basketball", audit["leagues"])
        nfl = audit["leagues"]["NFL"]
        self.assertEqual(nfl["markets"]["n"], 3)
        # sorted order assertion via summary
        lines = lc.audit_summary_line(audit)
        kinds = {l["league"] for l in lines}
        # Coverage expansion (session arena/51f308e3): the audit now covers the
        # 8 target sports in addition to the 5 original leagues.
        self.assertEqual(kinds, {"NBA", "NFL", "NCAA Football", "NCAA Men's Basketball", "NCAA Women's Basketball",
                                 "NHL", "Soccer", "Tennis", "Cricket", "Golf", "MMA", "Boxing", "Rugby"})

    def test_audit_nfl_signals_provenance_split(self):
        audit = lc.build_audit(self.db)
        nfl = audit["leagues"]["NFL"]
        prov = nfl["signals"]["provenance_split"]
        # SEED tickers: signal 2 (SEED-NFL-FIX). Real tickers: signal 1 (KXNFLGAME-A-X).
        self.assertEqual(prov["seed_tickers"]["n"], 1)
        self.assertEqual(prov["real_tickers"]["n"], 1)

    def test_gates_and_bets(self):
        audit = lc.build_audit(self.db)
        nfl = audit["leagues"]["NFL"]
        self.assertEqual(nfl["validation_gates"]["PROVENANCE"]["passed"], 1)
        self.assertEqual(nfl["validation_gates"]["EDGE_EV"]["passed"], 1)
        self.assertEqual(nfl["signals"]["bet_summary"]["n"], 1)

    def test_trades_resolutions_ticks(self):
        audit = lc.build_audit(self.db)
        nfl = audit["leagues"]["NFL"]
        self.assertEqual(nfl["trades"]["n"], 1)
        self.assertEqual(nfl["trades"]["by_status"], {"executed": 1})
        self.assertEqual(nfl["resolutions"]["n"], 1)
        self.assertEqual(nfl["price_ticks"]["n"], 2)
        self.assertEqual(nfl["price_ticks"]["distinct_tickers"], 1)

    def test_readiness_verdict_structure(self):
        audit = lc.build_audit(self.db)
        self.assertIn("readiness", audit)
        for league in ["NBA", "NFL", "NCAA Football", "NCAA Men's Basketball", "NCAA Women's Basketball"]:
            r = audit["readiness"][league]
            self.assertIn("verdict", r)
            self.assertIn("bet_signals", r)
            self.assertIn("failing_gates", r)
            self.assertIn("verified_games", r)
        # NFL fixture: 1 BET signal on real ticker, no verified games -> partial
        self.assertEqual(audit["readiness"]["NFL"]["verdict"], "partial")
        # NCAA Women's: 1 market row, nothing else -> blocked
        self.assertEqual(audit["readiness"]["NCAA Women's Basketball"]["verdict"], "blocked")

    def test_report_renders_and_contains(self):
        audit = lc.build_audit(self.db)
        md = lc.render_markdown(audit)
        self.assertIn("Multi-league market-coverage", md)
        self.assertIn("NFL", md)
        self.assertIn("Readiness verdict", md)
        self.assertIn("BET summary", md)

    def test_module_does_not_write_canonical_db(self):
        """Run the real audit against the canonical DB read-only. The harness
        must never fail with a query error."""
        canonical = "data/savehumanity.db"
        if not os.path.exists(canonical):
            self.skipTest("canonical DB absent in this tree")
        before = os.path.getsize(canonical)
        audit = lc.build_audit(canonical)
        self.assertGreaterEqual(audit["elapsed_s"], 0.0)
        self.assertIn("NFL", audit["leagues"])
        self.assertEqual(os.path.getsize(canonical), before)


if __name__ == "__main__":
    unittest.main()

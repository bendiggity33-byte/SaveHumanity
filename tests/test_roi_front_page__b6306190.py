"""Tests for the ROI front page and the ROI fingerprint contract (session b6306190).

Three layers:

* pure math/format unit tests (exact Student-t values, money/pipe formatting,
  README splice) — no data needed;
* fingerprint-contract tests that run the real analysis on a *temporary copy*
  of ``data/savehumanity.db`` — an unrelated write must NOT change the
  fingerprints, a consumed-row change MUST change the input fingerprint;
* integration checks on the committed artifacts — the README block must equal
  a fresh render, and the primary and cross-check pipelines must agree.
"""
from __future__ import annotations

import json
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

from savehumanity import roi_front_page as front
from savehumanity import roi_rank__sh6cae3694 as roi_rank

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "savehumanity.db"
FINALS = ROOT / "data" / "savehumanity.sqlite3"
ROI_JSON = ROOT / "data" / "roi_rankings__sh6cae3694.json"
SIG_JSON = ROOT / "data" / "roi" / "signal_roi_latest.json"
README = ROOT / "README.md"


class ExactStatistics(unittest.TestCase):
    def test_t_two_sided_known_values(self):
        # Standard two-sided critical values: t=2.228 with df=10 -> p=0.05;
        # t=2.0 with df=10 -> p=0.0734 (table value).
        self.assertAlmostEqual(front.t_two_sided_p(2.228, 10), 0.05, places=3)
        self.assertAlmostEqual(front.t_two_sided_p(2.0, 10), 0.0734, places=3)

    def test_t_zero_is_one_and_large_t_is_small(self):
        self.assertAlmostEqual(front.t_two_sided_p(0.0, 20), 1.0, places=9)
        self.assertLess(front.t_two_sided_p(10.0, 60), 1e-9)

    def test_t_converges_to_normal_for_large_df(self):
        # erfc(1.96/sqrt(2)) == 0.0500 — the normal two-sided p at 1.96.
        self.assertAlmostEqual(front.t_two_sided_p(1.96, 10_000_000), 0.05, places=3)

    def test_mean_zero_p_degenerate_inputs(self):
        self.assertIsNone(front.mean_zero_p([1.0]))          # n<2
        self.assertIsNone(front.mean_zero_p([0.5, 0.5, 0.5]))  # zero variance
        self.assertAlmostEqual(front.mean_zero_p([1.0, -1.0, 1.0, -1.0]), 1.0, places=6)

    def test_slice_stats_hand_computed_and_directional_flag(self):
        rows = [
            {"win": True, "one_contract_net_usd": 0.5,
             "ladder": {"cost_usd": 2.0, "net_pnl_usd": 1.0}},
            {"win": False, "one_contract_net_usd": -0.5,
             "ladder": None},
        ]
        s = front.slice_stats(rows)
        self.assertEqual(s["n"], 2)
        self.assertEqual(s["staked"], 1)
        self.assertEqual(s["wins"], 1)
        self.assertAlmostEqual(s["win_rate"], 0.5)
        self.assertEqual(s["cost"], 2.0)
        self.assertEqual(s["net"], 1.0)
        self.assertEqual(s["roi"], 50.0)
        self.assertTrue(s["directional"])          # n<30
        self.assertIsNone(s["p"])                  # p only shown for n>=30

    def test_roi_pct_none_when_nothing_staked(self):
        self.assertIsNone(front.roi_pct(1.0, 0.0))


class Formatting(unittest.TestCase):
    def test_money_sign_goes_before_dollar(self):
        self.assertEqual(front._usd(-1.65), "-$1.65")
        self.assertEqual(front._usd(5.95), "+$5.95")
        self.assertEqual(front._usd(31.7, signed=False), "$31.70")
        self.assertEqual(front._usd(None), "n/a")

    def test_cell_escapes_pipes_so_tables_do_not_break(self):
        self.assertEqual(front.cell("k5|prov+risk|ev0.0"), "k5\\|prov+risk\\|ev0.0")

    def test_table_alignment_only_for_numeric_columns(self):
        lines = front._table(["a", "b", "c"], [[1, 2, 3]], numeric=(1, 2))
        self.assertEqual(lines[1], "|---|---:|---:|")

    def test_p_formatting(self):
        self.assertEqual(front._p(None), "—")
        self.assertEqual(front._p(0.0004), "<0.001")
        self.assertEqual(front._p(0.6538), "0.654")


class ReadmeSplice(unittest.TestCase):
    def test_splice_replaces_only_between_markers(self):
        text = f"head\n{front.START}\nold\n{front.END}\ntail\n"
        out = front._splice(text, "NEW\n")
        self.assertEqual(out, f"head\n{front.START}\nNEW\n{front.END}\ntail\n")
        self.assertEqual(front._extract(out), "NEW")

    def test_splice_requires_markers(self):
        with self.assertRaises(SystemExit):
            front._splice("no markers here", "x")

    def test_readme_has_exactly_one_block(self):
        text = README.read_text(encoding="utf-8")
        self.assertEqual(text.count(front.START), 1)
        self.assertEqual(text.count(front.END), 1)
        self.assertLess(text.index(front.START), text.index("## 2026-12-29 session arena/214a4f89"))


class SyntheticBlock(unittest.TestCase):
    """build_block on a tiny hand-made payload: structure only, no real data."""

    def _payload(self):
        rows = roi_rank.ladder_rows([
            {"id": 1, "ts": 1766793600.0, "ticker": "T1", "strategy_id": "S",
             "side": "yes", "decision": "BET", "model_prob": 0.6,
             "price_usd": 0.5, "win": True, "source": "S1_kalshi_resolution",
             "gates": {"edge_ev": True}},
            {"id": 2, "ts": 1766793600.0, "ticker": "T2", "strategy_id": "S",
             "side": "yes", "decision": "REJECT", "model_prob": 0.4,
             "price_usd": 0.5, "win": False, "source": "S1_kalshi_resolution",
             "gates": {}},
        ], roi_rank.Config())
        for r in rows:
            r["category"] = "NBA"
        settled = [dict(r) for r in rows]
        return {
            "ran_at_iso": "2026-01-01T00:00:00Z",
            "settled_signals": settled,
            "counts": {"signals_total": 2, "settled": 2},
            "distinct_settled_games": 1, "distinct_settled_tickers": 2,
            "headline": {
                "recorded_trades_n": 0, "recorded_cost_usd": 0.0, "recorded_pnl_usd": 0.0,
                "recorded_roi_pct": None, "hold_to_settlement_wins": 0,
                "hold_to_settlement_net_usd": 0.0,
                "stored_bet": {"n": 1, "staked": 1, "win_rate": 1.0, "cost_usd": 1.0,
                               "net_pnl_usd": 0.0, "roi_pct": 0.0},
                "all_settled_ladder": {"n": 2, "staked": 2, "win_rate": 0.5, "cost_usd": 2.0,
                                       "net_pnl_usd": 0.0, "roi_pct": 0.0},
                "one_contract_net_total_usd": 0.0,
            },
            "by_decision": [], "demo_trades": [],
            "settled_dedup_per_ticker": {"n": 2, "staked": 2, "n_bets": 2, "roi_pct": 0.0,
                                         "net_pnl_usd": 0.0, "cost_usd": 2.0, "win_rate": 0.5},
            "gate_grid": {"n_configs": 144, "n_stable": 0, "n_bonferroni_significant": 0,
                          "bonferroni_alpha": 0.000347, "top10": []},
            "input_fingerprint": "i", "result_fingerprint": "r", "payload_sha256": "p",
        }

    def test_block_has_tables_and_is_deterministic(self):
        p = self._payload()
        a = front.build_block(p, None)
        b = front.build_block(p, None)
        self.assertEqual(a, b)
        for heading in ("## START HERE", "### 1. Headline", "### 2. Strategies ranked by ROI",
                        "### 3. Best signals ranked by ROI", "### 4. Performance by validation-gate count",
                        "### 5. The system's own gate decision", "### 6. Category and sport coverage",
                        "### 7. Gate configurations", "### 8. Cross-check and reproduce it yourself"):
            self.assertIn(heading, a)
        self.assertIn("No ROI here is evidence of an edge yet", a)


@unittest.skipUnless(DB.exists() and ROI_JSON.exists(), "committed artifacts not present")
class FingerprintContract(unittest.TestCase):
    """The pass/fail contract: unrelated DB growth is fine, consumed-row change is not."""

    @classmethod
    def setUpClass(cls):
        cls.committed = json.loads(ROI_JSON.read_text(encoding="utf-8"))
        cls.tmp = Path(tempfile.mkdtemp(prefix="roi_fp_"))
        cls.db_copy = cls.tmp / "savehumanity.db"
        shutil.copy(DB, cls.db_copy)
        cls.finals = FINALS

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_committed_payload_declares_the_contract(self):
        for key in ("input_fingerprint", "result_fingerprint", "payload_sha256",
                    "fingerprint_contract"):
            self.assertIn(key, self.committed)
        for key in ("db_sha256", "finals_sha256"):  # informational, recorded
            self.assertIn(key, self.committed)

    def test_raw_file_hashes_are_not_fingerprinted(self):
        base = {"settled_signals": [], "demo_trades": [], "counts": {}, "headline": {"x": 1},
                "db_sha256": "aaa", "finals_sha256": "bbb", "ran_at_iso": "t1"}
        other = dict(base, db_sha256="ccc", finals_sha256="ddd", ran_at_iso="t2", db_path="x")
        self.assertEqual(roi_rank.payload_fingerprints(base),
                         roi_rank.payload_fingerprints(other))

    def test_result_change_flips_result_only(self):
        base = {"settled_signals": [], "demo_trades": [], "counts": {}, "headline": {"x": 1}}
        other = dict(base, headline={"x": 2})
        a, b = roi_rank.payload_fingerprints(base), roi_rank.payload_fingerprints(other)
        self.assertNotEqual(a["result_fingerprint"], b["result_fingerprint"])
        self.assertEqual(a["input_fingerprint"], b["input_fingerprint"])
        self.assertNotEqual(a["payload_sha256"], b["payload_sha256"])

    def test_unrelated_db_write_does_not_change_fingerprints(self):
        """A new price tick (not consumed by the ROI analysis) must not fail --check."""
        conn = sqlite3.connect(self.db_copy)
        conn.execute("INSERT INTO price_ticks (ticker, ts, yes_bid, yes_ask, yes_mid, last_price, source) "
                     "VALUES ('FP-TEST-TICKER', 1.0, 0.1, 0.2, 0.15, 0.15, 'test')")
        conn.commit()
        conn.close()
        fresh = roi_rank.compute(self.db_copy, self.finals)
        self.assertEqual(fresh["payload_sha256"], self.committed["payload_sha256"])
        self.assertEqual(fresh["input_fingerprint"], self.committed["input_fingerprint"])
        self.assertEqual(fresh["result_fingerprint"], self.committed["result_fingerprint"])

    def test_consumed_row_change_flips_input_fingerprint(self):
        """Changing the entry price of a settled signal IS a consumed-data change."""
        sid = self.committed["settled_signals"][0]["signal_id"]
        tmp = self.tmp / "consumed.db"
        shutil.copy(DB, tmp)
        conn = sqlite3.connect(tmp)
        conn.execute("UPDATE signals SET price_usd = price_usd + 0.01 WHERE id = ?", (sid,))
        conn.commit()
        conn.close()
        fresh = roi_rank.compute(tmp, self.finals)
        self.assertNotEqual(fresh["input_fingerprint"], self.committed["input_fingerprint"])
        self.assertNotEqual(fresh["payload_sha256"], self.committed["payload_sha256"])


class HistoryAppend(unittest.TestCase):
    """The history is append-only, one line per DISTINCT result fingerprint."""

    def _payload(self, result_fp: str, net: float = -1.65) -> dict:
        return {
            "ran_at_iso": "2026-01-01T00:00:00Z", "input_fingerprint": "i" * 8,
            "result_fingerprint": result_fp, "counts": {"settled": 63},
            "distinct_settled_games": 16,
            "headline": {"one_contract_net_total_usd": net,
                         "stored_bet": {"roi_pct": 27.7, "n": 12},
                         "all_settled_ladder": {"roi_pct": 11.9}},
            "gate_grid": {"n_stable": 0, "n_bonferroni_significant": 0},
        }

    def test_appends_once_per_distinct_result(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "hist.jsonl"
            self.assertTrue(roi_rank.append_history(self._payload("r1"), path))
            self.assertFalse(roi_rank.append_history(self._payload("r1"), path))  # same -> no dup
            self.assertTrue(roi_rank.append_history(self._payload("r2", net=-2.0), path))
            lines = [json.loads(x) for x in path.read_text().splitlines()]
            self.assertEqual([x["result_fingerprint"] for x in lines], ["r1", "r2"])
            self.assertEqual(lines[1]["one_contract_net_usd"], -2.0)

    def test_history_entry_has_comparable_fields_only(self):
        entry = roi_rank.history_entry(self._payload("rX"))
        for key in ("input_fingerprint", "result_fingerprint", "settled", "one_contract_net_usd",
                    "stored_bet_roi_pct", "all_settled_ladder_roi_pct", "stable_configs"):
            self.assertIn(key, entry)


@unittest.skipUnless(DB.exists() and ROI_JSON.exists() and SIG_JSON.exists(),
                     "committed artifacts not present")
class CommittedArtifacts(unittest.TestCase):
    def test_readme_block_matches_fresh_render(self):
        payload, sig = front.load_inputs()
        block = front.build_block(payload, sig)
        self.assertEqual(front._extract(README.read_text(encoding="utf-8")), block.strip("\n"),
                         "README ROI tables are stale — run `python3 -m savehumanity.roi_front_page`")

    def test_front_page_check_entrypoint_passes(self):
        self.assertEqual(front.main(["--check"]), 0)

    def test_primary_and_cross_check_agree_on_sample_and_pnl(self):
        payload, sig = front.load_inputs()
        rows = front.cross_check(payload, sig)
        self.assertEqual(rows[0][3], "AGREE")
        self.assertEqual(rows[1][3], "AGREE")

    def test_committed_numbers_are_the_documented_ones(self):
        payload, _ = front.load_inputs()
        self.assertEqual(payload["counts"]["settled"], 63)
        self.assertAlmostEqual(payload["headline"]["one_contract_net_total_usd"], -1.65, places=2)
        self.assertEqual(payload["gate_grid"]["n_stable"], 0)
        self.assertEqual(payload["gate_grid"]["n_bonferroni_significant"], 0)


if __name__ == "__main__":
    unittest.main()

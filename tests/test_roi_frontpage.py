"""Tests for `savehumanity.roi_frontpage` — generated ROI tables in README.md.

Pure rendering/surgery tests on synthetic payloads (no DB), plus one
invariant test over the committed payloads: the rendered block must rank
the committed BET signals by realized ROI and must match the committed
README block (regenerate with `python3 -m savehumanity.roi_frontpage`
in the same change if the payloads legitimately refresh).
"""
from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from savehumanity import roi_frontpage as fp

ROOT = Path(__file__).resolve().parents[1]


def _ladder_payload():
    return {
        "payload_sha256": "abc123def4567890",
        "distinct_settled_games": 2,
        "distinct_settled_tickers": 3,
        "counts": {"settled": 3, "unresolved_no_evidence": 7,
                   "seed_excluded": 5, "signals_total": 15},
        "headline": {
            "recorded_trades_n": 1, "recorded_cost_usd": 2.0,
            "recorded_pnl_usd": 1.0, "recorded_roi_pct": 50.0,
            "stored_bet": {"n": 2, "cost_usd": 5.0, "net_pnl_usd": 5.0,
                           "roi_pct": 100.0},
            "all_settled_ladder": {"n": 3, "staked": 2, "cost_usd": 5.0,
                                   "net_pnl_usd": 1.0, "roi_pct": 20.0},
        },
        "settled_signals": [
            {"signal_id": 11, "date": "2026-01-01", "ticker": "KXNBAGAME-A-AAA",
             "decision": "BET", "gates_passed": 9, "price_usd": 0.25,
             "model_prob": 0.5, "win": False,
             "one_contract_net_usd": -0.27, "one_contract_roi_pct": -108.0,
             "ladder": {"net_pnl_usd": -1.35, "roi_pct": -108.0}},
            {"signal_id": 12, "date": "2026-01-02", "ticker": "KXNBAGAME-B-BBB",
             "decision": "BET", "gates_passed": 8, "price_usd": 0.20,
             "model_prob": 0.4, "win": True,
             "one_contract_net_usd": 0.79, "one_contract_roi_pct": 395.0,
             "ladder": {"net_pnl_usd": 3.95, "roi_pct": 395.0}},
            {"signal_id": 13, "date": "2026-01-03", "ticker": "KXNBAGAME-C-CCC",
             "decision": "REJECT", "gates_passed": 7, "price_usd": 0.50,
             "model_prob": 0.6, "win": True,
             "one_contract_net_usd": 0.48, "one_contract_roi_pct": 96.0,
             "ladder": {"net_pnl_usd": 2.40, "roi_pct": 96.0}},
        ],
        "by_strategy": [
            {"strategy_id": "strat-b", "n": 2, "win_rate": 0.5,
             "net_pnl_usd": 1.0, "roi_pct": 10.0},
            {"strategy_id": "strat-a", "n": 40, "win_rate": 0.6,
             "net_pnl_usd": 9.0, "roi_pct": 30.0},
        ],
        "gate_grid": {"n_configs": 144, "n_stable": 0,
                      "bonferroni_alpha": 0.000347,
                      "n_bonferroni_significant": 0,
                      "top10": [{"config": "k5|x|y", "net_pnl_usd": 2.0,
                                 "roi_pct": 33.3, "p_value": 0.5}]},
    }


def _one_contract_payload():
    return {
        "reproduce": {"result_fingerprint": "feedface12345678"},
        "totals": {
            "resolved": 3, "pending": 7, "staked_usd": 1.5,
            "pnl_usd": -0.5, "roi": -0.3333, "p_value": 0.9,
            "verdict": "RANKED (not significant)", "excluded_synthetic": 5,
            "category_coverage": [
                {"category": "Weather", "signals": 0, "resolved": 0,
                 "pending": 0, "settled_markets_in_db": 40,
                 "coverage_gap": "no signals"},
                {"category": "NBA", "signals": 10, "resolved": 3,
                 "pending": 7, "settled_markets_in_db": 649,
                 "coverage_gap": "scored"},
            ],
        },
        "rankings": {"strategies": [
            {"group": "strat-a", "verdict": "RANKED (not significant)"},
        ]},
    }


class RenderTests(unittest.TestCase):
    def test_bet_signals_ranked_by_roi_descending_reject_excluded(self):
        block = fp.render_frontpage(_ladder_payload(), _one_contract_payload())
        # Signal 12 (+395%) must appear before signal 11 (-108%); REJECT 13 excluded.
        self.assertLess(block.index("| 12 |"), block.index("| 11 |"))
        self.assertNotIn("| 13 |", block)
        self.assertIn("+395.0%", block)

    def test_strategies_ranked_and_verdict_carried_over(self):
        block = fp.render_frontpage(_ladder_payload(), _one_contract_payload())
        self.assertLess(block.index("strat-a"), block.index("strat-b"))
        self.assertIn("RANKED (not significant)", block)

    def test_pipes_escaped_and_no_wallclock(self):
        block = fp.render_frontpage(_ladder_payload(), _one_contract_payload())
        self.assertIn("k5\\|x\\|y", block)
        self.assertNotIn("ran_at", block)
        self.assertNotIn("2026-12-29T", block)

    def test_category_sorted_by_resolved(self):
        block = fp.render_frontpage(_ladder_payload(), _one_contract_payload())
        self.assertLess(block.index("| NBA |"), block.index("| Weather |"))

    def test_render_is_deterministic(self):
        a = fp.render_frontpage(_ladder_payload(), _one_contract_payload())
        b = fp.render_frontpage(copy.deepcopy(_ladder_payload()),
                                copy.deepcopy(_one_contract_payload()))
        self.assertEqual(a, b)


class BlockSurgeryTests(unittest.TestCase):
    def test_insert_before_first_heading_when_no_markers(self):
        text = "# Title\n\nIntro.\n\n## History\n\nOld.\n"
        block = fp.render_frontpage(_ladder_payload(), _one_contract_payload())
        out = fp.upsert_block(text, block)
        self.assertLess(out.index("## History"), len(out))  # sanity
        self.assertLess(out.index(fp.BEGIN_MARKER), out.index("## History"))
        self.assertTrue(out.startswith("# Title"))

    def test_replace_is_idempotent(self):
        text = "# Title\n\nIntro.\n\n## History\n\nOld.\n"
        block = fp.render_frontpage(_ladder_payload(), _one_contract_payload())
        once = fp.upsert_block(text, block)
        twice = fp.upsert_block(once, block)
        self.assertEqual(once, twice)
        self.assertEqual(once.count(fp.BEGIN_MARKER), 1)

    def test_extract_roundtrip_and_missing(self):
        block = fp.render_frontpage(_ladder_payload(), _one_contract_payload())
        self.assertEqual(fp.extract_block(block), block)
        self.assertIsNone(fp.extract_block("# no markers here\n"))


class CommittedPayloadTests(unittest.TestCase):
    def test_readme_block_matches_committed_payloads(self):
        ladder, one = fp.load_payloads(fp.DEFAULT_LADDER_JSON,
                                       fp.DEFAULT_ONE_CONTRACT_JSON)
        readme = fp.DEFAULT_README.read_text(encoding="utf-8")
        current = fp.extract_block(readme)
        self.assertIsNotNone(
            current,
            "README has no ROI front-page block; run "
            "`python3 -m savehumanity.roi_frontpage`")
        self.assertEqual(current, fp.render_frontpage(ladder, one))

    def test_committed_render_ranks_top_bet_first(self):
        ladder = json.loads(fp.DEFAULT_LADDER_JSON.read_text(encoding="utf-8"))
        one = json.loads(fp.DEFAULT_ONE_CONTRACT_JSON.read_text(encoding="utf-8"))
        block = fp.render_frontpage(ladder, one)
        bets = [s for s in ladder["settled_signals"] if s["decision"] == "BET"]
        top = max(bets, key=lambda s: (s.get("ladder") or {}).get("roi_pct", 0))
        first_row = next(ln for ln in block.splitlines()
                         if ln.startswith("| 1 |"))
        self.assertIn(str(top["signal_id"]), first_row)


if __name__ == "__main__":
    unittest.main()

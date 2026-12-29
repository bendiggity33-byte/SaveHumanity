"""Unit tests for savehumanity.roi_ranking (session e005aa3b).

Pure-function tests only — no DB, no network. The end-to-end payload is
exercised by the reproduction script and by CI where the committed DB exists
(an additional smoke test is included and skips itself when the DB is absent).
"""
from __future__ import annotations

import csv
import io
import json

import pytest

from savehumanity import roi_ranking as rr


def _settled_row(signal_id, ticker, roi, net, cost, win=True, source="S1_kalshi_resolution",
                 ts=1000.0):
    return {
        "signal_id": signal_id, "ts": ts, "ticker": ticker, "game_id": f"G{signal_id}",
        "strategy_id": "S", "side": "yes", "price_usd": 0.5, "model_prob": 0.6,
        "market_prob": 0.5, "ev_per_contract": 0.05, "decision": "BET",
        "gates_passed": 9, "gates_total": 10, "settlement_source": source,
        "evidence_ts": ts + 10, "win": win, "category": "NBA",
        "one_contract_net_usd": 0.44 if win else -0.55,
        "one_contract_roi_pct": 88.0 if win else -110.0,
        "contracts": 10, "limit_price_usd": 0.5, "cost_usd": cost,
        "fee_usd": 0.35, "net_pnl_usd": net, "tier": "High", "units": 1.0,
        "roi_on_cost_pct": roi,
    }


class TestRoiOnCost:
    def test_basic(self):
        assert rr.roi_on_cost(2.0, 10.0) == 20.0

    def test_negative(self):
        assert rr.roi_on_cost(-1.0, 4.0) == -25.0

    def test_zero_cost_is_none_not_crash(self):
        assert rr.roi_on_cost(5.0, 0.0) is None


class TestLabels:
    def test_group_label_thresholds(self):
        assert rr.group_label(30) == "RANKED"
        assert rr.group_label(29) == "PROVISIONAL"
        assert rr.group_label(10) == "PROVISIONAL"
        assert rr.group_label(9) == "EXPLORATORY"
        assert rr.group_label(0) == "EXPLORATORY"

    def test_gates_bucket(self):
        assert rr.gates_bucket(7, 10) == "<=7/10"
        assert rr.gates_bucket(8, 10) == "8/10"
        assert rr.gates_bucket(9, 10) == "9/10"
        assert rr.gates_bucket(10, 10) == "10/10"
        assert rr.gates_bucket(0, 0) == "no gate data"

    def test_price_bucket(self):
        assert rr.price_bucket(0.10) == "<$0.25"
        assert rr.price_bucket(0.25) == "$0.25–$0.50"
        assert rr.price_bucket(0.50) == "$0.50–$0.75"
        assert rr.price_bucket(0.75) == ">=$0.75"


class TestRanking:
    def test_rank_order_and_deterministic_ties(self):
        rows = [
            _settled_row(3, "T3", 50.0, 5.0, 10.0),
            _settled_row(1, "T1", 50.0, 5.0, 10.0),   # tie with T3: id asc wins
            _settled_row(2, "T2", -10.0, -1.0, 10.0, win=False),
        ]
        ranked = rr.rank_settled(rows)
        assert [r["signal_id"] for r in ranked] == [1, 3, 2]
        assert [r["rank"] for r in ranked] == [1, 2, 3]

    def test_zero_contract_rows_excluded_from_rank(self):
        row = _settled_row(9, "T9", None, 0.0, 0.0)
        row["roi_on_cost_pct"] = None
        assert rr.rank_settled([row]) == []

    def test_dedup_keeps_lowest_id_per_ticker(self):
        rows = [_settled_row(5, "A", 10, 1, 10), _settled_row(2, "A", 90, 9, 10),
                _settled_row(7, "B", 5, 0.5, 10)]
        dedup = rr.dedup_lowest_id_per_ticker(rows)
        assert sorted(r["signal_id"] for r in dedup) == [2, 7]


class TestSummarizeGroup:
    def test_mixed_group(self):
        rows = [_settled_row(1, "A", 100.0, 5.0, 5.0, win=True),
                _settled_row(2, "B", -100.0, -5.0, 5.0, win=False)]
        s = rr.summarize_group(rows)
        assert s["n_settled"] == 2 and s["wins"] == 1
        assert s["cost_usd"] == 10.0 and s["net_pnl_usd"] == 0.0
        assert s["roi_on_cost_pct"] == 0.0
        assert s["label"] == "EXPLORATORY"
        assert s["win_rate_wilson95"][0] < 0.5 < s["win_rate_wilson95"][1]

    def test_empty_group(self):
        s = rr.summarize_group([])
        assert s["n_settled"] == 0 and s["win_rate"] is None
        assert s["label"] == "EXPLORATORY" and s["max_drawdown_usd"] == 0.0

    def test_drawdown_uses_evidence_order(self):
        rows = [_settled_row(1, "A", 0, 5.0, 5.0, ts=100.0),
                _settled_row(2, "B", 0, -8.0, 5.0, win=False, ts=50.0),
                _settled_row(3, "C", 0, -2.0, 5.0, win=False, ts=150.0)]
        # evidence order: B(60) A(110) C(160) -> cum -8, -3, -5; peak 0
        s = rr.summarize_group(rows)
        assert s["max_drawdown_usd"] == 8.0


class TestCsv:
    def test_csv_roundtrip_and_columns(self):
        rows = [_settled_row(1, "A", 100.0, 5.0, 5.0)]
        ranked = rr.rank_settled(rows)
        payload = {"ranked_signals": ranked}
        text = rr.render_csv(payload)
        parsed = list(csv.DictReader(io.StringIO(text)))
        assert len(parsed) == 1
        assert parsed[0]["signal_id"] == "1"
        assert list(parsed[0].keys()) == rr.CSV_FIELDS


class TestTstatP:
    def test_constant_series_is_none(self):
        assert rr.t_stat_p([1.0, 1.0, 1.0]) == (None, None)

    def test_two_sided_p_in_unit_interval(self):
        t, p = rr.t_stat_p([100.0, 100.0, -100.0, 100.0, 100.0])
        assert t is not None and 0.0 <= p <= 1.0


class TestFreezeSemantics:
    def _spec(self, counts):
        import hashlib, pathlib
        finals = rr.ROOT / "data/savehumanity.sqlite3"
        finals_sha = hashlib.sha256(finals.read_bytes()).hexdigest() if finals.exists() else None
        frozen = {"data/savehumanity.db": "0" * 64}
        if finals_sha:
            frozen["data/savehumanity.sqlite3"] = finals_sha
        return {"inputs": {"db_sha256_at_freeze": frozen,
                           "invariant_table_counts": counts}}

    def test_soft_deviation_when_counts_match(self, tmp_path):
        import shutil
        src = rr.ROOT / "data/savehumanity.db"
        (tmp_path / "data").mkdir()
        shutil.copy(src, tmp_path / "data" / "savehumanity.db")
        shutil.copy(rr.ROOT / "data" / "savehumanity.sqlite3", tmp_path / "data" / "savehumanity.sqlite3")
        spec = self._spec({"signals": 297, "games": 90})
        shas, devs = rr.check_db_freeze(spec, tmp_path, allow_different_db=False)
        assert any("content-invariant" in d for d in devs)

    def test_hard_fail_when_counts_differ(self, tmp_path):
        import shutil
        src = rr.ROOT / "data/savehumanity.db"
        (tmp_path / "data").mkdir()
        shutil.copy(src, tmp_path / "data" / "savehumanity.db")
        spec = self._spec({"signals": 999})  # wrong on purpose
        try:
            rr.check_db_freeze(spec, tmp_path, allow_different_db=False)
            assert False, "expected hard failure"
        except ValueError:
            pass

    def test_specs_without_invariants_keep_strict_behavior(self, tmp_path):
        import shutil
        src = rr.ROOT / "data/savehumanity.db"
        (tmp_path / "data").mkdir()
        shutil.copy(src, tmp_path / "data" / "savehumanity.db")
        spec = {"inputs": {"db_sha256_at_freeze": {"data/savehumanity.db": "0" * 64}}}
        try:
            rr.check_db_freeze(spec, tmp_path, allow_different_db=False)
            assert False, "expected hard failure"
        except ValueError:
            pass


class TestSpecIntegrity:
    def test_committed_spec_sidecar_matches(self):
        spec, sha = rr.load_frozen_spec(rr.ROOT)
        assert spec["spec_id"] == "SH-E005AA3B-ROI-RANKING-v1.2"
        assert len(sha) == 64
        assert spec["inputs"]["invariant_table_counts"]["signals"] == 297

    def test_table_counts_reads_committed_db(self):
        counts = rr.table_counts(rr.ROOT / "data/savehumanity.db", ["signals", "games"])
        assert counts["signals"] == 297 and counts["games"] == 90

    def test_v1_spec_still_valid_and_distinct(self):
        v1, sha1 = rr.load_frozen_spec(rr.ROOT, rr.SPEC_REL_V1)
        assert v1["spec_id"] == "SH-E005AA3B-ROI-RANKING-v1"
        assert sha1 != ""
        # methodology (everything except freeze inputs/ids) is identical v1 == v1.2
        v12, _ = rr.load_frozen_spec(rr.ROOT)
        for key in ("settlement_join", "metrics", "fee_assumption", "groupings",
                    "ranking_rules", "honesty_guardrails"):
            assert v1[key] == v12[key], key


@pytest.mark.skipif(not (rr.ROOT / "data/savehumanity.db").exists(),
                    reason="canonical DB not present")
def test_payload_smoke_on_committed_db():
    import sqlite3
    from pathlib import Path
    conn = sqlite3.connect(f"file:{rr.ROOT/'data/savehumanity.db'}?mode=ro", uri=True)
    n = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
    conn.close()
    assert n > 0
    spec, spec_sha = rr.load_frozen_spec(rr.ROOT)
    assert callable(rr.build_payload)

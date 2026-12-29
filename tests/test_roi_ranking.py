"""Tests for the canonical ROI ranking (session arena/e521ce73).

Unit tests cover the pure helpers; the integration test reads the committed
canonical DB read-only and cross-checks the recomputation against the frozen
settlement-replay payload (an independent prior computation), asserting the
DB byte-hash is unchanged afterwards.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from savehumanity.roi_ranking import (
    bet_fingerprint,
    bootstrap_roi_ci,
    build_payload,
    dedup_signals,
    price_bucket,
    roi_pct,
    wilson_ci,
)

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data/savehumanity.db"
REPLAY_JSON = ROOT / "data/settlement_replay__sh5b82e809.json"


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# pure helpers
# ---------------------------------------------------------------------------

def test_roi_pct():
    assert roi_pct(9.01, 100.0) == 9.01
    assert roi_pct(-2.56, 2.46) < -100  # fees charged on top of stake
    assert roi_pct(1.0, 0.0) is None
    assert roi_pct(1.0, None) is None


def test_wilson_ci_bounds_and_centre():
    lo, hi = wilson_ci(25, 51)
    assert 0.35 < lo < 0.49 < hi < 0.63
    assert wilson_ci(0, 0) == (None, None)
    lo0, hi0 = wilson_ci(0, 10)
    assert lo0 == 0.0 and 0.2 < hi0 < 0.4


def test_bootstrap_deterministic_and_degenerate():
    bets = [{"net_pnl_usd": 3.0, "cost_usd": 2.0},
            {"net_pnl_usd": -2.0, "cost_usd": 2.0},
            {"net_pnl_usd": 4.0, "cost_usd": 3.0}]
    a = bootstrap_roi_ci(bets)
    b = bootstrap_roi_ci(bets)
    assert a == b and a[0] is not None and a[0] <= a[1]
    assert bootstrap_roi_ci(bets[:1]) == [None, None]
    assert bootstrap_roi_ci([]) == [None, None]


def test_bet_fingerprint_is_order_free_identity():
    x = [{"signal_id": 3}, {"signal_id": 1}, {"signal_id": 2}]
    y = [{"signal_id": 2}, {"signal_id": 3}, {"signal_id": 1}]
    assert bet_fingerprint(x) == bet_fingerprint(y) == (1, 2, 3)
    assert bet_fingerprint(x) != bet_fingerprint(x[:2])


def test_dedup_keeps_earliest_per_ticker_side():
    rows = [{"id": 9, "ticker": "T1", "side": "yes"},
            {"id": 3, "ticker": "T1", "side": "yes"},
            {"id": 5, "ticker": "T1", "side": "no"},
            {"id": 7, "ticker": "T2", "side": "yes"}]
    out = dedup_signals(rows)
    assert [(r["id"], r["ticker"], r["side"]) for r in out] == [
        (3, "T1", "yes"), (5, "T1", "no"), (7, "T2", "yes")]


def test_price_bucket():
    assert price_bucket(0.02) == "<$0.10"
    assert price_bucket(0.29) == "$0.10-$0.29"
    assert price_bucket(0.30) == "$0.30-$0.49"
    assert price_bucket(0.99) == "$0.70+"


# ---------------------------------------------------------------------------
# integration: recomputation vs frozen settlement replay (independent check)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def payload():
    assert DB.exists(), "canonical DB missing"
    before = _sha(DB)
    p = build_payload(DB)
    assert _sha(DB) == before, "roi_ranking must never write to the DB"
    return p


def test_settled_universe_matches_frozen_replay(payload):
    replay = json.loads(REPLAY_JSON.read_text(encoding="utf-8"))
    assert payload["n_settled_signals"] == replay["counts"]["settled"] == 51
    assert payload["counts"]["signals_total"] == replay["counts"]["signals_total"] == 297
    assert payload["n_distinct_games"] == replay["distinct_settled_games"] == 14


def test_stored_bet_baseline_matches_frozen_replay(payload):
    replay = json.loads(REPLAY_JSON.read_text(encoding="utf-8"))
    sb, old = payload["stored_bet_baseline"], replay["stored_bet"]
    for k in ("n_bets", "win_rate", "total_net_pnl_usd", "total_cost_usd",
              "roi_on_cost_net_pct", "p_value", "max_drawdown_usd"):
        assert sb[k] == old[k], k
    assert sb["roi_ci95_bootstrap_pct"][0] is not None


def test_config_books_dedup_to_five_distinct(payload):
    replay = json.loads(REPLAY_JSON.read_text(encoding="utf-8"))
    assert payload["n_configs_tested"] == 144
    assert payload["n_distinct_books"] == 5
    assert sum(b["n_configs_merged"] for b in payload["config_books"]) == 144
    new_pairs = sorted((b["total_net_pnl_usd"], b["n_bets"])
                       for b in payload["config_books"])
    old_pairs = sorted(set((r["total_net_pnl_usd"], r["n_bets"])
                           for r in replay["configs_ranked"]))
    assert new_pairs == old_pairs
    best = payload["config_books"][0]
    assert best["roi_on_cost_net_pct"] == 22.67 and best["n_bets"] == 9
    # honesty guardrails: nothing significant or stable at this n
    assert not any(b["significant_bonferroni"] for b in payload["config_books"])
    assert not any(b["stable"] for b in payload["config_books"])
    assert payload["verdict"]["proven_profitable"] is False


def test_signal_ranking_covers_every_distinct_settled_signal(payload):
    rows = payload["signal_ranking"]
    assert len(rows) == payload["n_distinct_tickers"] == 27
    assert [r["realized_roi_rank"] for r in rows] == list(range(1, 28))
    rois = [r["roi_1contract_pct"] for r in rows]
    assert rois == sorted(rois, reverse=True)
    top = rows[0]
    assert top["signal_id"] == 106 and top["outcome"] == "WIN"
    assert top["roi_1contract_pct"] == pytest.approx(239.86, abs=0.05)
    # the model's #1 ex-ante pick lost — predictive vs descriptive gap is visible
    ev1 = min(rows, key=lambda r: r["ev_rank_exante"])
    assert ev1["signal_id"] == 81 and ev1["outcome"] == "LOSS"
    assert ev1["realized_roi_rank"] == 27


def test_breakdowns_and_recorded_trades_separate(payload):
    assert payload["recorded_demo_trades"]["roi_pct"] == -12.19
    assert payload["recorded_demo_trades"]["n_closed"] == 2
    ev = {g["group"]: g for g in payload["breakdowns"]["by_ev_sign"]}
    assert ev["EV>0"]["roi_1contract_pct"] == 28.03
    assert ev["EV<=0"]["roi_1contract_pct"] == -17.24
    for groups in payload["breakdowns"].values():
        for g in groups:
            assert g["n_distinct_games"] >= 1
            assert g["win_rate_ci95"][0] is not None


def test_category_coverage_frontier(payload):
    cov = {c["category"]: c for c in payload["category_coverage"]}
    assert "NBA" in cov
    # settled signals partition the settled pool exactly
    assert sum(c["settled_signals"] for c in cov.values()) == payload["n_settled_signals"]
    assert cov["NBA"]["settled_signals"] == payload["n_settled_signals"]
    # expansion frontier: big categories exist with zero signal coverage yet
    assert cov["NFL"]["markets"] > 0 and cov["NFL"]["signals_nonseed"] == 0
    assert cov["Crypto"]["markets"] > 0 and cov["Crypto"]["settled_signals"] == 0
    assert cov["NBA"]["pending_distinct_tickers"] > 0  # awaiting finals/resolutions


def test_build_payload_is_reproducible(payload):
    again = build_payload(DB)
    a, b = dict(payload), dict(again)
    a.pop("generated_at"); b.pop("generated_at")
    assert a == b

"""Tests for savehumanity.roi_rank (spec SH-ROI-RANK-v1).

Hand-checked arithmetic, classification rules, snapshot tamper detection and
byte-level reproducibility of the committed ranking outputs.
"""
import json
import shutil
from pathlib import Path

import pytest

from savehumanity import roi_rank as rr

ROOT = Path(__file__).resolve().parents[1]
SNAP = ROOT / "data" / "roi_snapshot"


def _row(sid, price, win, *, model=0.6, market=None, ev=1000.0, gates=8, tier="Low",
         source="S1_kalshi_resolution", game="G1", strategy="S-A", decision="REJECT"):
    fee = rr.fee_per_contract(price)
    gross = (1.0 if win else 0.0) - price
    return {"signal_id": sid, "ts": 1.0, "evidence_ts": float(ev), "game_id": game,
            "ticker": f"KXNBAGAME-X{sid}-A", "strategy_id": strategy,
            "league": "NBA", "market_type": "moneyline", "side": "yes", "decision": decision,
            "model_prob": model, "market_prob": market, "price": price, "win": win,
            "gross_pc": gross, "fee_pc": fee, "net_pc": gross - fee,
            "gates_passed": gates, "gates_evaluated": 12, "disagreement": 0.5,
            "tier": tier, "source": source}


# ---------------------------------------------------------------- arithmetic

def test_fee_is_seven_percent_of_p_times_one_minus_p():
    assert rr.fee_per_contract(0.5) == pytest.approx(0.07 * 0.25)
    assert rr.fee_per_contract(0.25) == pytest.approx(0.07 * 0.25 * 0.75)


def test_metrics_hand_computed_roi_and_winrate():
    # 1 contract each at 0.50, 0.50 (loss), 0.25 (win)
    rows = [_row(1, 0.5, True), _row(2, 0.5, False), _row(3, 0.25, True)]
    net = (0.5 - 0.0175) + (-0.5 - 0.0175) + (0.75 - 0.013125)
    m = rr.metrics(rows, min_n=10, resamples=200, seed=1)
    assert m["n"] == 3 and m["wins"] == 2
    assert m["win_rate_pct"] == pytest.approx(66.67, abs=0.01)
    assert m["net_pnl_usd_1c"] == pytest.approx(net, abs=0.01)
    assert m["roi_pct"] == pytest.approx(100 * net / 1.25, abs=0.01)
    assert m["verdict"] == "INSUFFICIENT_N"  # n=3 < min_n=10: no claim


def test_max_drawdown_follows_evidence_order():
    rows = [_row(1, 0.5, True, ev=3), _row(2, 0.5, False, ev=1), _row(3, 0.5, False, ev=2)]
    m = rr.metrics(rows, min_n=1, resamples=50, seed=1)
    # ordered by evidence ts: loss -0.5175, loss -0.5175, win +0.4825.
    # cumulative: -0.5175, -1.035 (peak -0.5175 => dd 0.5175), -0.5525 => max dd 0.5175
    assert m["max_drawdown_usd_1c"] == pytest.approx(0.5175, abs=1e-3)


def test_verdict_rules_on_large_sample():
    wins = [_row(i, 0.5, True) for i in range(40)]
    losses = [_row(100 + i, 0.5, False) for i in range(40)]
    assert rr.metrics(wins, min_n=10, resamples=400, seed=2)["verdict"] == "POSITIVE_CI"
    assert rr.metrics(losses, min_n=10, resamples=400, seed=2)["verdict"] == "NEGATIVE_CI"
    mixed = wins[:20] + losses[:20]
    assert rr.metrics(mixed, min_n=10, resamples=400, seed=2)["verdict"] == "NOT_SIGNIFICANT"


def test_bootstrap_is_seeded_and_reproducible():
    rows = [_row(i, 0.4, i % 3 == 0) for i in range(25)]
    a = rr.metrics(rows, min_n=5, resamples=300, seed=7)
    c = rr.metrics(rows, min_n=5, resamples=300, seed=7)
    assert a == c  # same inputs + seed => identical CI, p, drawdown
    d = rr.metrics(rows, min_n=5, resamples=300, seed=8)
    assert (d["roi_ci95_lo"], d["roi_ci95_hi"]) != (a["roi_ci95_lo"], a["roi_ci95_hi"])


def test_grouped_table_ranks_by_roi_desc_then_n():
    rows = [_row(1, 0.5, True, strategy="A"), _row(2, 0.5, True, strategy="A"),
            _row(3, 0.5, False, strategy="B"), _row(4, 0.5, False, strategy="B")]
    t = rr.grouped_table(rows, lambda r: r["strategy_id"], min_n=1, resamples=50, seed=1)
    assert [r["group"] for r in t] == ["A", "B"]
    assert [r["rank"] for r in t] == [1, 2]


# ---------------------------------------------------------------- classification

@pytest.mark.parametrize("ticker,expected", [
    ("KXNBAGAME-26DEC25OKCMIN-MIN", ("NBA", "moneyline")),
    ("KXNFLGAME-26DEC27SFKC-SF", ("NFL", "moneyline")),
    ("KXNCAAWBGAME-26DEC30NEVHAW-HAW", ("NCAAW", "moneyline")),
    ("KXNBAPTS-26DEC26PORWAS-PORDCLINGAN23-5", ("NBA", "player_prop")),
    ("KXNBASPREAD-26DEC26X-Y", ("NBA", "spread")),
    ("KXHIGHNY-26DEC27-B46_5", ("WEATHER", "temperature_bracket")),
    ("KXNRA-SEED-AUREMP-AUR", ("SEED_NRA", "other")),
    ("KXUSDHKDAH-26DEC27-X", ("FX", "other")),
    (None, ("OTHER", "other")),
])
def test_classify_series(ticker, expected):
    assert rr.classify_series(ticker) == expected


@pytest.mark.parametrize("p,band", [(0.1, "a) <0.25"), (0.25, "b) 0.25-0.40"),
                                    (0.5, "c) 0.40-0.60"), (0.7, "d) 0.60-0.75"),
                                    (0.75, "e) >=0.75")])
def test_price_band_edges(p, band):
    assert rr.price_band(p) == band


# ---------------------------------------------------------------- snapshot integrity

def test_committed_snapshot_verifies():
    m = rr.verify_snapshot(SNAP)
    assert m["spec_id"] == rr.SPEC_ID
    assert m["row_counts"]["signals"] == 297


def test_tampered_snapshot_is_refused(tmp_path):
    dst = tmp_path / "snap"
    shutil.copytree(SNAP, dst)
    import sqlite3
    con = sqlite3.connect(dst / rr.SNAPSHOT_DB)
    con.execute("UPDATE signals SET price_usd = 0.99 WHERE id = (SELECT MIN(id) FROM signals)")
    con.commit()
    con.close()
    with pytest.raises(rr.SnapshotIntegrityError):
        rr.verify_snapshot(dst)


def test_content_hash_is_stable_across_copies(tmp_path):
    copy = tmp_path / "copy.sqlite"
    shutil.copy(SNAP / rr.SNAPSHOT_DB, copy)
    assert rr.content_sha256(copy) == rr.content_sha256(SNAP / rr.SNAPSHOT_DB)


# ---------------------------------------------------------------- reproducibility

def test_committed_ranking_reproduces_byte_for_byte(tmp_path):
    payload = rr.run_rank(SNAP)
    rr.write_outputs(payload, tmp_path / "r.md", tmp_path / "r.json",
                     tmp_path / "r.csv", tmp_path / "l.csv")
    assert (tmp_path / "r.json").read_bytes() == (ROOT / "data/roi_ranking.json").read_bytes()
    assert (tmp_path / "r.csv").read_bytes() == (ROOT / "data/roi_ranking.csv").read_bytes()
    assert (tmp_path / "l.csv").read_bytes() == (ROOT / "data/roi_settled_signals.csv").read_bytes()
    assert (tmp_path / "r.md").read_bytes() == (ROOT / "reports/ROI_RANKING.md").read_bytes()


def test_headline_matches_frozen_settlement_replay():
    """Same resolver + ladder as SH-5B82E809 v2: 51 settled, stored-BET ladder +$2.13."""
    payload = rr.run_rank(SNAP)
    assert payload["settled_n"] == 51
    assert payload["ladder"]["overall"]["n_bets"] == 10
    assert payload["ladder"]["overall"]["total_net_pnl_usd"] == pytest.approx(2.13, abs=0.01)
    assert payload["status_counts"]["seed_excluded"] == 120


def test_spec_is_frozen_and_hashed():
    spec = ROOT / rr.SPEC_REL
    sidecar = spec.with_suffix(spec.suffix + ".sha256")
    if sidecar.exists():
        import hashlib
        assert sidecar.read_text().split()[0] == hashlib.sha256(spec.read_bytes()).hexdigest()
    cfg = json.loads(spec.read_text())
    assert cfg["spec_id"] == rr.SPEC_ID
    assert cfg["bootstrap"]["seed"] == 20261229

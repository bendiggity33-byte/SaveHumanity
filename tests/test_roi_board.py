"""Tests for savehumanity.roi_board — the ROI leaderboard (session dcedf805).

Three kinds of check:
  1. hand-computed arithmetic on tiny fixtures (net, ROI, verdicts, ordering);
  2. independent recomputation of the committed snapshot's headline numbers,
     done here with plain csv + arithmetic, not through the module under test;
  3. reproducibility: rebuilding is byte-identical, the committed leaderboard and
     README block are current, tampering is detected, and no DB is ever opened.
"""
from __future__ import annotations

import csv
import hashlib
import shutil
import sqlite3
from pathlib import Path

import pytest

from savehumanity import roi_board as rb
from savehumanity import roi_rank as rr
from savehumanity.kalshi_fees__sh22b68fa5 import taker_fee_usd

ROOT = Path(__file__).resolve().parents[1]


def mk(signal_id, ticker, game, price, win, strategy="SH-STRAT-005-market-slate-neutral-fullgame-v1",
       decision="BET", gates=(8, 10), ts=1_800_000_000.0, ev=0.05, model_p=0.4, market_p=0.3):
    """A settled row shaped like roi_board.load_board_inputs output (hand-built)."""
    fee = rr.fee_per_contract(price, 0.07)
    net = win - price - fee
    return {
        "signal_id": signal_id, "ts": ts, "ticker": ticker, "strategy_id": strategy,
        "strategy": rb.short_strategy(strategy), "decision": decision, "side": "yes",
        "league": "NBA", "market_kind": "moneyline", "price": price, "win": win,
        "net": net, "cost": price, "ret": net / price, "fee": fee,
        "model_net": None, "model_p": model_p, "market_p": market_p, "ev": ev, "dis": 0.1,
        "gates_passed": gates[0], "gates_total": gates[1], "game_id": game,
        "ts_utc": "2026-12-26T00:00:00Z", "settle_source": "S1_kalshi_resolution",
        "settlement_ts_utc": "2026-12-26T02:00:00Z",
    }


# ---------------------------------------------------------------------------
# 1. hand-computed arithmetic
# ---------------------------------------------------------------------------

def test_net_and_roi_hand_computed_for_a_win_at_30_cents():
    # fee = 0.07 * 0.30 * 0.70 = 0.0147 ; win net = 1 - 0.30 - 0.0147 = 0.6853
    r = mk(1, "T1", "G1", 0.30, 1)
    assert r["fee"] == pytest.approx(0.0147)
    assert r["net"] == pytest.approx(0.6853)
    assert r["ret"] == pytest.approx(0.6853 / 0.30)  # +228.4%


def test_net_and_roi_hand_computed_for_a_loss_at_30_cents():
    # loss net = 0 - 0.30 - 0.0147 = -0.3147 ; ROI = -1.049 (-104.9%)
    r = mk(2, "T1", "G1", 0.30, 0)
    assert r["net"] == pytest.approx(-0.3147)
    assert r["ret"] == pytest.approx(-1.049)


def test_group_roi_is_sum_net_over_sum_cost_not_mean_of_rois():
    rows = [mk(1, "A", "G1", 0.30, 1), mk(2, "B", "G2", 0.50, 0)]
    t = rb.overall(rows)
    expected_net = (1 - 0.30 - 0.0147) + (0 - 0.50 - 0.0175)
    assert t["net"] == pytest.approx(expected_net)
    assert t["cost"] == pytest.approx(0.80)
    assert t["roi"] == pytest.approx(expected_net / 0.80)
    # the mean of per-signal ROIs would be different: the module must NOT use it
    mean_of_rois = (rows[0]["ret"] + rows[1]["ret"]) / 2
    assert t["roi"] != pytest.approx(mean_of_rois)


def test_overall_counts_games_markets_and_wins():
    rows = [mk(1, "A", "G1", 0.3, 1), mk(2, "A", "G1", 0.3, 0), mk(3, "B", "G2", 0.6, 1)]
    t = rb.overall(rows)
    assert (t["n"], t["games"], t["markets"], t["wins"]) == (3, 2, 2, 2)
    assert t["win_rate"] == pytest.approx(2 / 3)


# ---------------------------------------------------------------------------
# 2. verdict rule and ordering
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("n,games,p_bonf,roi,expected", [
    (9, 20, None, 0.5, "NO EVIDENCE"),          # too few signals
    (50, 2, None, 0.5, "NO EVIDENCE"),          # too few games
    (10, 3, None, 0.5, "DIRECTIONAL"),          # minimum for a directional read
    (29, 20, None, 0.5, "DIRECTIONAL"),         # below 30 signals
    (30, 9, None, 0.5, "DIRECTIONAL"),          # below 10 games
    (30, 10, 1.0, -0.1, "ENOUGH SAMPLE"),       # enough sample, not significant
    (30, 10, 0.01, 0.2, "SIGNIFICANT"),         # p_bonf < .05 and positive ROI
    (30, 10, 0.01, -0.2, "ENOUGH SAMPLE"),      # significant but negative is not a win
])
def test_verdict_thresholds(n, games, p_bonf, roi, expected):
    assert rb.verdict(n, games, p_bonf, roi) == expected


def test_strategy_table_sorted_by_roi_not_by_verdict():
    # A big group with negative ROI must NOT sit above a small group with higher ROI.
    big_neg = [mk(i, f"X{i}", f"GX{i % 12}", 0.50, 0) for i in range(40)]
    small_pos = [mk(100 + i, f"Y{i}", f"GY{i}", 0.30, 1, strategy="SH-STRAT-001-fullgame-dual-estimator",
                    decision="BET") for i in range(3)]
    table = rb.strategy_table(big_neg + small_pos)
    rois = [g["roi"] for g in table]
    assert rois == sorted(rois, reverse=True)
    assert table[0]["strategy"] == "STRAT-001"


def test_gate_table_sorted_by_roi_and_exact_counts():
    rows = [mk(1, "A", "G1", 0.3, 1, gates=(9, 10)), mk(2, "B", "G2", 0.3, 0, gates=(6, 10)),
            mk(3, "C", "G3", 0.3, 0, gates=(6, 10))]
    table = rb.gate_table(rows)
    assert [g["gates"] for g in table][0] == "9/10"  # the only winner ranks first
    assert {g["gates"]: g["n"] for g in table} == {"9/10": 1, "6/10": 2}


def test_signal_table_ranks_by_roi_then_net_with_stable_ids():
    a = mk(5, "A", "G1", 0.30, 1)   # ROI +2.28
    b = mk(3, "B", "G2", 0.60, 1)   # ROI +0.66
    c = mk(4, "C", "G3", 0.60, 0)   # ROI -1.05
    table = rb.signal_table([a, b, c])
    assert [s["signal_id"] for s in table] == [5, 3, 4]
    assert [s["rank"] for s in table] == [1, 2, 3]


def test_market_table_keeps_first_signal_per_ticker():
    first = mk(1, "SAME", "G1", 0.30, 1)
    later = mk(2, "SAME", "G1", 0.10, 1)  # same market, re-signalled later at a different price
    table = rb.market_table([first, later])
    assert len(table) == 1
    assert table[0]["signal_id"] == 1
    assert table[0]["price"] == 0.30


def test_short_strategy_labels():
    assert rb.short_strategy("SH-STRAT-005-market-slate-neutral-fullgame-v1") == "STRAT-005-v1"
    assert rb.short_strategy("SH-STRAT-001-fullgame-dual-estimator") == "STRAT-001"
    assert rb.short_strategy("") == "unknown"


# ---------------------------------------------------------------------------
# 3. fee sensitivity
# ---------------------------------------------------------------------------

def test_published_centicent_fee_matches_assumed_formula_for_one_contract():
    # The published taker formula rounds up to a centicent, so for one contract it is
    # within $0.0001 of 0.07*p*(1-p). That is why the headline fee is not a driver.
    for p in ("0.02", "0.10", "0.29", "0.35", "0.50", "0.75", "0.90"):
        published = float(taker_fee_usd(p, 1))
        assumed = 0.07 * float(p) * (1 - float(p))
        assert -1e-12 <= published - assumed <= 0.0001 + 1e-12


def test_whole_cent_stress_fee_is_harsher_on_a_29_cent_contract():
    rows = [mk(1, "A", "G1", 0.29, 1)]
    a, b, c = rb.fee_sensitivity(rows)
    assert a["model"].startswith("A") and c["model"].startswith("C")
    assert c["net"] < a["net"]
    assert c["max_gap"] == pytest.approx(0.02 - 0.014413, abs=1e-6)


# ---------------------------------------------------------------------------
# 4. the committed snapshot: independent recomputation and reproducibility
# ---------------------------------------------------------------------------

def _independent_headline():
    """Plain csv + arithmetic. Deliberately does not call savehumanity.roi_* code."""
    path = ROOT / "data" / "roi_dataset" / "signals_snapshot.csv"
    net = cost = 0.0
    n = wins = 0
    games = set()
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["settle_status"] != "settled":
                continue
            p = float(r["price_usd"])
            w = int(r["win"])
            fee = 0.07 * p * (1 - p)
            net += w - p - fee
            cost += p
            n += 1
            wins += w
            games.add(r["game_id"])
    return {"n": n, "games": len(games), "net": net, "cost": cost, "roi": net / cost,
            "win_rate": wins / n}


def test_headline_matches_independent_recomputation():
    inputs = rb.load_board_inputs()
    ov = rb.overall(inputs["rows"])
    ind = _independent_headline()
    assert ov["n"] == ind["n"] == 63
    assert ov["games"] == ind["games"] == 16
    assert ov["net"] == pytest.approx(ind["net"], abs=1e-9)
    assert ov["cost"] == pytest.approx(ind["cost"], abs=1e-9)
    assert ov["roi"] == pytest.approx(ind["roi"], abs=1e-12)
    assert ov["win_rate"] == pytest.approx(ind["win_rate"])


def test_snapshot_matches_its_manifest():
    manifest = __import__("json").loads((rb.SNAPSHOT_MANIFEST).read_text(encoding="utf-8"))
    h = hashlib.sha256(rb.SNAPSHOT.read_bytes()).hexdigest()
    assert h == manifest["snapshot_sha256"]
    assert manifest["snapshot_rows"] == 351


def test_rebuild_is_byte_identical():
    a = rb.build()
    b = rb.build()
    assert a == b


def test_committed_leaderboard_and_readme_block_are_current():
    lb_text, block = rb.build()
    assert rb.LEADERBOARD.read_text(encoding="utf-8") == lb_text
    assert rb.extract_block(rb.README.read_text(encoding="utf-8")) == block


def test_cli_check_passes_on_committed_files():
    assert rb.main(["--check"]) == 0


def test_cli_check_fails_when_readme_block_is_stale(tmp_path):
    readme = tmp_path / "README.md"
    text = rb.README.read_text(encoding="utf-8")
    readme.write_text(text.replace("Verdicts: NO EVIDENCE", "Verdicts: MADE UP", 1), encoding="utf-8")
    rc = rb.main(["--check", "--readme", str(readme)])
    assert rc == 1


def test_cli_check_fails_when_leaderboard_is_stale(tmp_path):
    lb = tmp_path / "ROI_LEADERBOARD.md"
    lb.write_text("stale\n", encoding="utf-8")
    assert rb.main(["--check", "--leaderboard", str(lb)]) == 1


def test_tampered_snapshot_is_refused(tmp_path):
    snap = tmp_path / "signals_snapshot.csv"
    man = tmp_path / "snapshot_manifest.json"
    shutil.copy(rb.SNAPSHOT, snap)
    shutil.copy(rb.SNAPSHOT_MANIFEST, man)
    text = snap.read_text(encoding="utf-8")
    snap.write_text(text.replace(",1,", ",0,", 1), encoding="utf-8")  # flip one win flag
    with pytest.raises(RuntimeError, match="sha256"):
        rb.build(snap, man)


def test_board_never_opens_the_database(monkeypatch):
    def boom(*a, **k):  # pragma: no cover - only reached on regression
        raise AssertionError("roi_board must not open a SQLite database")

    monkeypatch.setattr(sqlite3, "connect", boom)
    lb_text, block = rb.build()
    assert "63" in lb_text and block.startswith(rb.BEGIN)


def test_splice_is_idempotent_and_keeps_surrounding_text():
    _, block = rb.build()
    text = rb.README.read_text(encoding="utf-8")
    once = rb.splice_readme(text, block)
    twice = rb.splice_readme(once, block)
    assert once == twice == text  # committed README already holds this block


def test_no_hand_edited_numbers_leak_into_the_block():
    _, block = rb.build()
    # every headline number in the block is derived from the snapshot, so it must
    # agree with the independent recomputation
    ind = _independent_headline()
    assert f"{ind['n']}" in block
    assert f"{ind['games']} games" in block or f"| {ind['games']} |" in block


def test_leave_top_out_hand_computed():
    # best overall by ROI is the 30-cent win (ROI +2.28); best BET is also that row
    rows = [
        mk(1, "A", "G1", 0.30, 1, decision="BET"),     # ROI +2.2843
        mk(2, "B", "G2", 0.60, 1, decision="REJECT"),  # ROI +0.6558
        mk(3, "C", "G3", 0.60, 0, decision="BET"),     # ROI -1.0592
    ]
    lto = rb.leave_top_out(rows)
    assert lto["top_id"] == 1 and lto["bet_top_id"] == 1
    all_roi = (rows[0]["net"] + rows[1]["net"] + rows[2]["net"]) / 1.5
    assert lto["all_roi"] == pytest.approx(all_roi)
    rest = (rows[1]["net"] + rows[2]["net"]) / (0.60 + 0.60)
    assert lto["all_roi_without_top"] == pytest.approx(rest)
    bet_rest = rows[2]["net"] / 0.60
    assert lto["bet_roi_without_top"] == pytest.approx(bet_rest)

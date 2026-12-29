"""Tests for the ROI engine (spec roi-v1). UID: sh-d59ba290-roi-v1

These tests exist to protect exactly the properties that make the ROI board
trustworthy, because every one of them has been violated by an earlier report:

1.  the settlement arithmetic (fee, payout, PnL, ROI) has one definition;
2.  impossible fills ($0.00 or $1.00) can never become bets;
3.  nothing after a market's close time can leak into its entry price;
4.  identical bet sets collapse instead of being counted as separate discoveries;
5.  a 3-bet +300% group can never outrank a well-sampled group;
6.  the same database always produces the same dataset hash and the same numbers.
"""
from __future__ import annotations

import json
import math
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from savehumanity import roi, roi_report  # noqa: E402


# --------------------------------------------------------------------------
# fixtures
# --------------------------------------------------------------------------
def _fixture_conn() -> sqlite3.Connection:
    """A tiny but complete canonical DB: resolutions, signals, gates, ticks, trades."""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(
        """
        CREATE TABLE market_resolutions (
            ticker TEXT, series_ticker TEXT, category TEXT, title TEXT, result TEXT,
            close_time TEXT, settlement_ts TEXT, source TEXT, retrieved_at REAL);
        CREATE TABLE signals (
            id INTEGER PRIMARY KEY, ts REAL, game_id TEXT, ticker TEXT, strategy_id TEXT,
            side TEXT, model_prob REAL, market_prob REAL, price_usd REAL,
            ev_per_contract REAL, units INTEGER, decision TEXT, decision_reason TEXT,
            created_at REAL);
        CREATE TABLE validation_gates (
            id INTEGER PRIMARY KEY, signal_id INTEGER, gate_name TEXT, passed INTEGER,
            value TEXT, detail TEXT);
        CREATE TABLE games (
            game_id TEXT PRIMARY KEY, league TEXT, date TEXT, tip_time TEXT,
            away_team TEXT, home_team TEXT, status TEXT, away_score INTEGER,
            home_score INTEGER, q1_away INTEGER, q2_away INTEGER, q3_away INTEGER,
            q4_away INTEGER, q1_home INTEGER, q2_home INTEGER, q3_home INTEGER,
            q4_home INTEGER, source TEXT, verified INTEGER, retrieved_at REAL);
        CREATE TABLE markets (
            ticker TEXT, event_ticker TEXT, series_ticker TEXT, title TEXT, category TEXT,
            league TEXT, yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL,
            open_interest INTEGER, volume INTEGER, close_time TEXT, game_id TEXT,
            market_kind TEXT, side_team TEXT, line REAL, source TEXT, retrieved_at REAL,
            price_ranges TEXT);
        CREATE TABLE price_ticks (
            id INTEGER PRIMARY KEY, ticker TEXT, ts REAL, seconds_to_close REAL,
            yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL, source TEXT);
        CREATE TABLE trades (
            id INTEGER PRIMARY KEY, signal_id INTEGER, client_order_id TEXT, ticker TEXT,
            side TEXT, contracts INTEGER, price_usd REAL, units REAL, strategy_id TEXT,
            category TEXT, league TEXT, status TEXT, entry_reason TEXT, exit_reason TEXT,
            placed_at REAL, settled_at REAL, outcome TEXT, pnl_usd REAL,
            kalshi_order_id TEXT, source TEXT);
        """
    )
    close = "2026-12-28T03:00:00Z"
    close_epoch = 1_798_426_800.0          # _close_ts("2026-12-28T03:00:00Z")
    pre_1 = close_epoch - 3_600.0           # one hour before close
    pre_2 = close_epoch - 1_800.0           # thirty minutes before close
    post = close_epoch + 3_600.0            # after close -> must be ignored
    conn.executemany(
        "INSERT INTO market_resolutions VALUES (?,?,?,?,?,?,?,?,?)",
        [("KXNBAGAME-26DEC27AAABBB-AAA", "KXNBAGAME", "NBA", "AAA wins", "yes", close,
          None, "kalshi_demo", 1.0),
         ("KXNBAGAME-26DEC27AAABBB-BBB", "KXNBAGAME", "NBA", "BBB wins", "no", close,
          None, "kalshi_demo", 1.0)],
    )
    # Two signals: one BET at 0.40 that wins, one REJECT at 0.60 that loses.
    conn.executemany(
        "INSERT INTO signals VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [(1, 100.0, "g1", "KXNBAGAME-26DEC27AAABBB-AAA", "S1", "yes", 0.62, 0.40, 0.40,
          0.20, 1, "BET", None, 100.0),
         (2, 200.0, "g1", "KXNBAGAME-26DEC27AAABBB-BBB", "S1", "yes", 0.55, 0.60, 0.60,
          -0.06, 0, "REJECT", None, 200.0)],
    )
    for sid in (1, 2):
        conn.executemany(
            "INSERT INTO validation_gates (signal_id, gate_name, passed, value, detail)"
            " VALUES (?,?,?,?,?)",
            [(sid, "EDGE_EV", 1 if sid == 1 else 0, None, None),
             (sid, "PROVENANCE", 1, None, None),
             (sid, "RISK_LIMITS", 1 if sid == 1 else 0, None, None),
             (sid, "FRESHNESS", 1, None, None)],
        )
    conn.execute(
        "INSERT INTO games (game_id, league, date, away_team, home_team, status,"
        " away_score, home_score, source) VALUES ('g1','NBA','2026-12-27','AAA','BBB',"
        " 'final', 101, 99, 'espn_scoreboard_tierb')")
    conn.executemany(
        "INSERT INTO markets (ticker, category, close_time, source, side_team, game_id)"
        " VALUES (?,?,?,?,?,?)",
        [("KXNBAGAME-26DEC27AAABBB-AAA", "NBA", close, "kalshi_demo", "AAA", "g1"),
         ("KXNBAGAME-26DEC27AAABBB-BBB", "NBA", close, "kalshi_demo", "BBB", "g1")],
    )
    # Ticks: one well before close (used) and one AFTER close (must be ignored).
    conn.executemany(
        "INSERT INTO price_ticks (ticker, ts, yes_bid, yes_ask, yes_mid, last_price, source)"
        " VALUES (?,?,?,?,?,?,?)",
        [("KXNBAGAME-26DEC27AAABBB-AAA", pre_1, 0.38, 0.42, 0.40, 0.40, "kalshi_demo"),
         ("KXNBAGAME-26DEC27AAABBB-AAA", post, 0.90, 0.95, 0.92, 0.92, "kalshi_demo"),
         ("KXNBAGAME-26DEC27AAABBB-BBB", pre_2, 0.58, 0.62, 0.60, 0.60, "kalshi_demo")],
    )
    conn.execute(
        "INSERT INTO trades (id, ticker, side, contracts, price_usd, units, strategy_id,"
        " category, status, pnl_usd, placed_at, settled_at, source)"
        " VALUES (1,'KXNBAGAME-26DEC27AAABBB-AAA','yes',10,0.40,1,'S1','NBA','closed',"
        " 5.5, 99.0, 101.0, 'kalshi_demo')")
    conn.execute(
        "INSERT INTO trades (id, ticker, side, contracts, price_usd, units, strategy_id,"
        " category, status, pnl_usd, placed_at, settled_at, source)"
        " VALUES (2,'KXNBAGAME-26DEC27AAABBB-BBB','yes',5,0.60,1,'S1','NBA','executed',"
        " NULL, 99.0, NULL, 'kalshi_demo')")
    conn.commit()
    return conn


@pytest.fixture()
def dataset() -> dict:
    return roi.build_dataset(_fixture_conn(), archive_path=None, capture_paths=())


# --------------------------------------------------------------------------
# 1. settlement arithmetic
# --------------------------------------------------------------------------
def test_make_bet_matches_the_documented_formula():
    bet = roi.make_bet(entry=0.39, won=True, ts=1.0, price_basis="ask")
    fee = 0.07 * 0.39 * 0.61
    assert bet["fee"] == pytest.approx(fee, abs=1e-6)
    assert bet["payout"] == 1.0
    assert bet["pnl"] == pytest.approx(1.0 - 0.39 - fee, abs=1e-6)
    assert bet["cost"] == pytest.approx(0.39 + fee, abs=1e-6)
    assert bet["won"] is True


def test_losing_bet_loses_more_than_the_price_because_of_the_fee():
    bet = roi.make_bet(entry=0.39, won=False, ts=1.0, price_basis="ask")
    assert bet["payout"] == 0.0
    assert bet["pnl"] == pytest.approx(-0.39 - 0.07 * 0.39 * 0.61, abs=1e-6)
    assert bet["pnl"] < -0.39


def test_worked_example_from_the_report_is_accurate():
    """The report prints +146% for a $0.39 winner; that number must be real."""
    bet = roi.make_bet(entry=0.39, won=True, ts=None, price_basis="ask")
    roi_pct = 100.0 * bet["pnl"] / bet["cost"]
    assert round(roi_pct) == 146


def test_fee_is_symmetric_around_fifty_cents():
    """A NO side entry of 0.50 and a YES side entry of 0.50 must cost the same."""
    yes = roi.make_bet(entry=0.50, won=True, ts=None, price_basis="ask")
    no = roi.make_bet(entry=1.0 - 0.50, won=True, ts=None, price_basis="1_minus_bid")
    assert yes["cost"] == pytest.approx(no["cost"])


# --------------------------------------------------------------------------
# 2. impossible fills
# --------------------------------------------------------------------------
def test_zero_and_one_prices_never_become_market_bets():
    rows = [
        {"ticker": "T-A", "last_mid": 0.0, "last_bid": 0.0, "last_ask": 0.01,
         "result": "yes", "last_ts": 1.0, "category": "X", "move": 0.0, "lead_min": 10.0},
        {"ticker": "T-B", "last_mid": 1.0, "last_bid": 0.99, "last_ask": 1.0,
         "result": "yes", "last_ts": 1.0, "category": "X", "move": 0.0, "lead_min": 10.0},
    ]
    assert roi.market_bets(rows, lambda r: "yes", basis_mode="mid") == []
    assert roi.market_bets(rows, lambda r: "no", basis_mode="mid") == []


def test_legacy_zero_price_mode_is_the_only_way_a_free_contract_appears():
    """The autopsy mode is deliberately wrong — this test pins that it stays quarantined."""
    rows = [{"ticker": "T-A", "last_mid": 0.0, "last_bid": 0.0, "last_ask": 0.01,
             "result": "yes", "last_ts": 1.0, "category": "X", "move": 0.0, "lead_min": 10.0}]
    legacy = roi.market_bets(rows, lambda r: "yes", basis_mode="legacy", allow_zero=True)
    assert len(legacy) == 1
    assert legacy[0]["entry"] == 0.0
    # ...and it can never appear through the normal modes.
    assert roi.market_bets(rows, lambda r: "yes", basis_mode="mid") == []


def test_signal_with_a_zero_price_is_skipped():
    conn = _fixture_conn()
    conn.execute("UPDATE signals SET price_usd = 0.0 WHERE id = 1")
    conn.commit()
    built = roi.build_dataset(conn, archive_path=None, capture_paths=())
    assert all(s["signal_id"] != 1 for s in built["signals"])
    assert built["skipped"]["signals"].get("bad_price") == 1


# --------------------------------------------------------------------------
# 3. no lookahead
# --------------------------------------------------------------------------
def test_observations_after_close_never_enter_the_panel(dataset):
    market = next(m for m in dataset["markets"]
                  if m["ticker"] == "KXNBAGAME-26DEC27AAABBB-AAA")
    # A post-close tick at 0.92 exists in the fixture; the entry must be the 0.40 one.
    assert market["last_mid"] == pytest.approx(0.40)
    assert market["last_ts"] == pytest.approx(1_798_426_800.0 - 3_600.0)
    assert market["lead_min"] == pytest.approx(60.0)


def test_close_time_parser_handles_the_kalshi_formats():
    assert roi._close_ts("2026-12-28T03:00:00Z") == 1_798_426_800.0
    assert roi._close_ts("2026-12-28T03:00:00.123Z") == 1_798_426_800.0
    assert roi._close_ts(None) is None
    assert roi._close_ts("not-a-date") is None


# --------------------------------------------------------------------------
# 4. metrics
# --------------------------------------------------------------------------
def _bets(*pairs) -> list[dict]:
    return [roi.make_bet(entry=e, won=w, ts=float(i), price_basis="test",
                         key=f"b{i}", side="yes")
            for i, (e, w) in enumerate(pairs)]


def test_metrics_roi_win_rate_and_profit_factor():
    bets = _bets((0.40, True), (0.40, False))
    m = roi.compute_metrics(bets, seed_key="t")
    assert m["n"] == 2 and m["wins"] == 1
    assert m["win_rate"] == pytest.approx(50.0)
    # One $0.40 winner (+0.5832) and one $0.40 loser (-0.4168) on 0.8336 of stake.
    assert m["roi_pct"] == pytest.approx(100.0 * (0.5832 - 0.4168) / 0.8336, abs=0.01)
    assert m["profit_factor"] == pytest.approx(
        (1 - 0.40 - 0.0168) / (0.40 + 0.0168), abs=1e-3)
    assert m["status"] == "INSUFFICIENT"


def test_metrics_on_empty_input_is_safe():
    m = roi.compute_metrics([], seed_key="t")
    assert m["n"] == 0 and m["roi_pct"] is None and m["status"] == "INSUFFICIENT"


def test_max_drawdown_measures_peak_to_trough():
    bets = _bets((0.50, True), (0.50, False), (0.50, False))
    m = roi.compute_metrics(bets, seed_key="t")
    first = bets[0]["pnl"]
    drop = abs(bets[1]["pnl"]) + abs(bets[2]["pnl"])
    assert m["max_dd_usd"] == pytest.approx(drop, abs=1e-4)
    assert first > 0


def test_metrics_status_thresholds():
    assert roi.compute_metrics(_bets(*[(0.5, True)] * (roi.MIN_RANKED_N - 1)),
                               seed_key="t")["status"] == "PROVISIONAL"
    assert roi.compute_metrics(_bets(*[(0.5, True)] * roi.MIN_RANKED_N),
                               seed_key="t")["status"] == "RANKED"


def test_two_sided_p_value_shape():
    assert roi._two_sided_p(0.0) == pytest.approx(1.0)
    assert roi._two_sided_p(1.96) == pytest.approx(0.05, abs=0.001)
    assert roi._two_sided_p(float("nan")) == 1.0


def test_bootstrap_ci_is_seeded_and_brackets_the_point_estimate():
    bets = _bets(*[(0.45, i % 2 == 0) for i in range(40)])
    a = roi.compute_metrics(bets, seed_key="same")
    b = roi.compute_metrics(bets, seed_key="same")
    assert a["roi_lcb_pct"] == b["roi_lcb_pct"]
    assert a["roi_lcb_pct"] <= a["roi_pct"] <= a["roi_ucb_pct"]


def test_benjamini_hochberg_is_monotone_and_never_below_p():
    rows = [{"p_value": p} for p in (0.001, 0.01, 0.2, 0.9)]
    roi.benjamini_hochberg(rows)
    qs = [r["q_value"] for r in rows]
    assert qs == sorted(qs)
    assert all(q >= r["p_value"] - 1e-9 for q, r in zip(qs, rows))


# --------------------------------------------------------------------------
# 5. ranking guardrails
# --------------------------------------------------------------------------
def test_small_lucky_sample_cannot_outrank_a_large_real_one():
    small = {"strategy": "LUCKY3", "n": 3, "roi_pct": 300.0, "roi_lcb_pct": 280.0,
             "p_value": 0.01, "status": "INSUFFICIENT", "gates": 0, "tier": "market"}
    large = {"strategy": "STEADY", "n": 60, "roi_pct": 4.0, "roi_lcb_pct": 1.0,
             "p_value": 0.02, "status": "RANKED", "gates": 0, "tier": "market"}
    ranked = roi.rank_rows([small, large], tier="market")
    assert ranked[0]["strategy"] == "STEADY"
    assert ranked[0]["rank"] == 1


def test_verdict_labels_are_plain_language():
    assert "Too few" in roi.verdict({"n": 3, "roi_pct": 300, "roi_lcb_pct": 200})
    assert "unproven" in roi.verdict({"n": 12, "roi_pct": 20, "roi_lcb_pct": 2})
    assert "Losing" in roi.verdict({"n": 40, "roi_pct": -5, "roi_lcb_pct": -20})


def test_dedupe_collapses_identical_bet_sets_and_keeps_aliases(dataset):
    _ = dataset
    bets = _bets((0.4, True), (0.6, False))
    buckets = [
        {"strategy": "PRIMARY", "family": "everything", "_bets": bets},
        {"strategy": "DUPLICATE", "family": "gate_ablation", "_bets": list(bets)},
        {"strategy": "DIFFERENT", "family": "decision",
         "_bets": _bets((0.45, False), (0.65, False))},
    ]
    kept = roi.dedupe_buckets(buckets, "signal")
    names = [k["strategy"] for k in kept]
    assert "PRIMARY" in names and "DUPLICATE" not in names
    assert len(kept) == 2
    primary = next(k for k in kept if k["strategy"] == "PRIMARY")
    assert primary["aliases"] == ["DUPLICATE"]
    assert primary["same_as"] == 1


# --------------------------------------------------------------------------
# 6. dataset + reproducibility
# --------------------------------------------------------------------------
def test_dataset_hash_is_stable_across_rebuilds(dataset):
    again = roi.build_dataset(_fixture_conn(), archive_path=None, capture_paths=())
    assert dataset["dataset_sha256"] == again["dataset_sha256"]
    assert len(dataset["dataset_sha256"]) == 64


def test_dataset_hash_changes_when_a_settlement_changes():
    base = roi.build_dataset(_fixture_conn(), archive_path=None, capture_paths=())
    conn = _fixture_conn()
    conn.execute("UPDATE market_resolutions SET result='no'"
                 " WHERE ticker='KXNBAGAME-26DEC27AAABBB-AAA'")
    conn.commit()
    changed = roi.build_dataset(conn, archive_path=None, capture_paths=())
    assert changed["dataset_sha256"] != base["dataset_sha256"]


def test_build_skips_signals_without_a_verified_settlement():
    """With no resolution and no final, the frozen resolver reports no evidence."""
    conn = _fixture_conn()
    conn.execute("DELETE FROM market_resolutions WHERE ticker LIKE '%-BBB'")
    conn.execute("DELETE FROM games")
    conn.commit()
    built = roi.build_dataset(conn, archive_path=None, capture_paths=())
    statuses = built["skipped"]["signals"]
    assert sum(v for k, v in statuses.items() if k.startswith("unresolved")) == 1
    assert len(built["signals"]) == 1


def test_frozen_resolver_settles_from_a_final_game_when_the_resolution_is_missing():
    """S3: a verified final on the signal's own game settles it without a Kalshi row."""
    conn = _fixture_conn()
    conn.execute("DELETE FROM market_resolutions WHERE ticker LIKE '%-BBB'")
    conn.commit()
    built = roi.build_dataset(conn, archive_path=None, capture_paths=())
    bbb = [s for s in built["signals"] if s["ticker"].endswith("-BBB")]
    assert len(bbb) == 1
    assert bbb[0]["settle_source"] in ("S3_main_db_final", "S2_espn_final")
    # BBB (home, 99) lost to AAA (away, 101), so a YES on BBB must be a loss.
    assert bbb[0]["won"] is False


def test_seed_synthetic_signals_are_never_scored():
    conn = _fixture_conn()
    conn.execute("UPDATE signals SET ticker='KXNBAGAME-SEED-XYZ-AAA' WHERE id=1")
    conn.execute("DELETE FROM games")
    conn.commit()
    built = roi.build_dataset(conn, archive_path=None, capture_paths=())
    assert built["skipped"]["signals"].get("seed_excluded") == 1
    assert all(s["signal_id"] != 1 for s in built["signals"])


def test_lookahead_tainted_settlement_is_excluded_not_scored():
    """If the evidence timestamp precedes the signal, the resolver refuses to score it."""
    conn = _fixture_conn()
    # Signal timestamped after the market closed -> its own outcome would be known.
    late = roi._close_ts("2026-12-28T05:00:00Z")
    conn.execute("UPDATE signals SET ts=? WHERE id=1", (late,))
    conn.execute("DELETE FROM games")
    conn.commit()
    built = roi.build_dataset(conn, archive_path=None, capture_paths=())
    assert built["skipped"]["signals"].get("lookahead") == 1
    assert all(s["signal_id"] != 1 for s in built["signals"])


def test_settled_signal_pnl_is_directionally_right(dataset):
    """The BET at $0.40 that settled YES must show a profit; the REJECT must show a loss."""
    bets = roi.signal_bets(dataset["signals"])
    by_key = {b["key"]: b for b in bets}
    assert by_key["s1"]["won"] is True and by_key["s1"]["pnl"] > 0
    assert by_key["s2"]["won"] is False and by_key["s2"]["pnl"] < 0


def test_dataset_file_is_byte_identical_across_rebuilds(tmp_path):
    """No wall clock in the frozen file: two writes of the same data must match exactly.

    A wall-clock stamp made every scheduled rebuild a no-op commit and made "did the data
    change?" unreadable from a diff.
    """
    dataset = {"signals": [{"ts": 1_700_000_000.0}],
               "markets": [{"last_ts": 1_700_000_500.0}],
               "dataset_sha256": "deadbeef", "counts": {}}
    a, b = tmp_path / "a.json", tmp_path / "b.json"
    roi.write_dataset(dataset, a)
    roi.write_dataset(dataset, b)
    assert a.read_bytes() == b.read_bytes()
    text = a.read_text()
    assert "built_utc" not in text
    assert '"as_of_utc": "2023-11-14T22' in text


def test_as_of_never_claims_the_future():
    dataset = {"signals": [{"ts": 1_700_000_000.0}],
               "markets": [{"last_ts": 1_700_000_500.0, "close_ts": 4_000_000_000.0}]}
    assert roi.as_of_stamp(dataset).startswith("2023-11-14T22:2")
    assert roi.as_of_stamp({"signals": [], "markets": []}) == "unknown"


def test_power_requirements_scale_quadratically_with_the_target():
    bets = [roi.make_bet(entry=0.50, won=(i % 2 == 0), ts=float(i), price_basis="ask",
                         key=f"p{i}", label=f"T{i}", side="yes", strategy="S",
                         category="NBA", decision="BET", model_prob=0.6,
                         market_prob=0.5, ev_per_contract=0.05, gates_passed=9)
            for i in range(40)]
    data = roi.power_requirements(bets)
    assert data["n"] == 40
    assert data["sd_usd"] and data["sd_usd"] > 0
    assert data["mde_roi_pct"] and data["mde_roi_pct"] > 0
    by = {r["target_roi_pct"]: r["required_n"] for r in data["required_n"]}
    # halving the edge quadruples the sample required
    assert abs(by[5.0] / by[10.0] - 4.0) < 0.05
    assert by[5.0] > by[10.0] > by[20.0] > by[30.0]
    for row in data["required_n"]:
        assert row["short_by"] == max(0, row["required_n"] - data["n"])


def test_power_requirements_degenerate_inputs_do_not_crash():
    assert roi.power_requirements([])["mde_roi_pct"] is None
    assert roi.power_requirements([])["required_n"] == []
    ignore = roi.power_requirements([{"pnl": 0.1, "cost": 0.0}] * 5)
    assert ignore["mde_roi_pct"] is None


def _wf_signal(idx, ts, decision="BET", won=True, entry=0.50, gates=9, ev=0.06):
    return {
        "signal_id": f"wf{idx}", "ts": ts, "ticker": f"T{idx}", "side": "yes",
        "result": "yes" if won else "no", "won": won, "entry": entry,
        "price_basis": "ask", "strategy": "S", "category": "NBA",
        "decision": decision, "model_prob": 0.6, "market_prob": 0.5,
        "ev_per_contract": ev, "gates_passed": gates, "gates_total": 10,
        "gate_map": {"EDGE_EV": True},
    }


def test_walk_forward_splits_at_the_median_and_needs_five_per_half():
    # 12 winners early, 12 losers late: a candidate that looks perfect early must
    # not be called CONSISTENT.
    early = [_wf_signal(i, ts=1_700_000_000 + i) for i in range(12)]
    late = [_wf_signal(100 + i, ts=1_800_000_000 + i, won=False) for i in range(12)]
    table = roi.walk_forward_table(early + late)
    assert table, "walk-forward table must not be empty"
    assert {r["candidate"] for r in table} >= {"ALL", "DECISION_BET"}
    by = {r["candidate"]: r for r in table}
    assert by["DECISION_BET"]["early_roi_pct"] > 0
    assert by["DECISION_BET"]["late_roi_pct"] < 0
    assert by["DECISION_BET"]["flag"] == "EARLY_ONLY"
    for row in table:
        assert row["flag"] in {"CONSISTENT", "EARLY_ONLY", "INCONSISTENT", "INCONCLUSIVE"}
        both_big = (row["early_n"] >= roi.MIN_WALK_FORWARD_N
                    and row["late_n"] >= roi.MIN_WALK_FORWARD_N)
        both_positive = (row["early_roi_pct"] or 0) > 0 and (row["late_roi_pct"] or 0) > 0
        if row["flag"] == "CONSISTENT":
            assert both_big and both_positive
        else:
            assert not (both_big and both_positive)


def test_walk_forward_marks_a_candidate_absent_from_one_half_inconclusive():
    # Every accepted bet sits in the early half; the late half contains only REJECTs.
    # That is exactly the shape of the real dataset, and it must NOT be called CONSISTENT.
    early = [_wf_signal(i, ts=1_700_000_000 + i, won=True) for i in range(12)]
    late = [_wf_signal(100 + i, ts=1_800_000_000 + i, decision="REJECT", won=False)
            for i in range(12)]
    by = {r["candidate"]: r for r in roi.walk_forward_table(early + late)}
    assert by["DECISION_BET"]["late_n"] == 0
    assert by["DECISION_BET"]["flag"] == "INCONCLUSIVE"
    assert by["DECISION_REJECT"]["early_n"] == 0
    assert by["DECISION_REJECT"]["flag"] == "INCONCLUSIVE"


def test_walk_forward_depends_on_timestamps_not_row_order():
    rows = ([_wf_signal(i, ts=1_700_000_000 + i) for i in range(6)]
            + [_wf_signal(100 + i, ts=1_800_000_000 + i, won=False) for i in range(6)])
    assert roi.walk_forward_table(rows) == roi.walk_forward_table(list(reversed(rows)))
    assert roi.walk_forward_table([]) == []
    assert roi.walk_forward_table(rows[:3]) == []


def test_rankings_are_reproducible(dataset):
    first = roi.compute_rankings(dataset, with_permutation=False)
    second = roi.compute_rankings(dataset, with_permutation=False)
    assert roi.canonical_hash(first) == roi.canonical_hash(second)


def test_gate_ladder_is_monotone_in_universe_size(dataset):
    rankings = roi.compute_rankings(dataset, with_permutation=False)
    universes = [row["universe"] for row in rankings["gate_ladder"]]
    levels = sorted({row["gates"] for row in rankings["gate_ladder"]})
    sizes = [next(r["universe"] for r in rankings["gate_ladder"] if r["gates"] == lv)
             for lv in levels]
    assert sizes == sorted(sizes, reverse=True)
    assert len(universes) == len(levels) * 3


def test_one_per_event_gate_keeps_exactly_one_market_per_event():
    """Both team tickers of one game must not be counted as two independent bets."""
    base = {"result": "yes", "last_bid": 0.40, "last_ask": 0.50, "lead_min": 30.0,
            "n_ticks": 20, "last_mid": 0.45}
    rows = [dict(base, event="E1", ticker="E1-AAA"),
            dict(base, event="E1", ticker="E1-BBB"),
            dict(base, event="E2", ticker="E2-AAA"),
            dict(base, event="E2", ticker="E2-BBB")]
    assert len(roi.apply_gates(rows, 5)) == 4          # not yet de-duplicated
    sliced = roi.apply_gates(rows, 6)
    assert [m["ticker"] for m in sliced] == ["E1-AAA", "E2-AAA"]


def test_firm_quote_gate_rejects_dead_books():
    rows = [{"result": "yes", "last_bid": 0.01, "last_ask": 0.99, "lead_min": 1.0,
             "n_ticks": 20, "last_mid": 0.5, "event": "E", "ticker": "E-A"},
            {"result": "yes", "last_bid": 0.0, "last_ask": 1.0, "lead_min": 1.0,
             "n_ticks": 20, "last_mid": 0.5, "event": "F", "ticker": "F-A"}]
    kept = roi.apply_gates(rows, 2)
    assert [r["ticker"] for r in kept] == ["E-A"]


def test_freshness_gate_rejects_stale_observations():
    rows = [{"result": "yes", "last_bid": 0.4, "last_ask": 0.5, "lead_min": 30.0,
             "n_ticks": 20, "last_mid": 0.45, "event": "E", "ticker": "E-A"},
            {"result": "yes", "last_bid": 0.4, "last_ask": 0.5, "lead_min": 500.0,
             "n_ticks": 20, "last_mid": 0.45, "event": "F", "ticker": "F-A"}]
    kept = roi.apply_gates(rows, 3)
    assert [r["ticker"] for r in kept] == ["E-A"]


# --------------------------------------------------------------------------
# 7. reports
# --------------------------------------------------------------------------
def test_report_contains_the_required_sections(dataset):
    rankings = roi.compute_rankings(dataset, with_permutation=False)
    text = roi_report.render_markdown(rankings, dataset)
    for needle in ("The headline, in three lines",
                   "How every bet is scored",
                   "Scoreboard: best signals by ROI",
                   "The gate ladder",
                   "Which of the ten model gates",
                   "ROI by category",
                   "What this proves",
                   "Reproduce this in one command",
                   "Glossary",
                   dataset["dataset_sha256"]):
        assert needle in text, needle


def test_html_dashboard_is_self_contained(dataset):
    rankings = roi.compute_rankings(dataset, with_permutation=False)
    html = roi_report.render_html(rankings, dataset)
    assert html.startswith("<!doctype html>")
    assert "http://" not in html and "https://" not in html  # no external assets
    assert "ROI at a glance" in html


def test_render_all_publishes_to_docs_for_github_pages(tmp_path, monkeypatch, dataset):
    rankings = roi.compute_rankings(dataset, with_permutation=False)
    docs = tmp_path / "docs"
    docs.mkdir()
    out = tmp_path / "reports" / "roi"
    written = roi_report.render_all(rankings, dataset, out_dir=out)
    names = {p.name for p in written}
    assert {"ROI_SIMPLE.md", "roi_dashboard.html", "roi.html"} <= names
    assert (docs / "roi.html").exists()


def test_csv_round_trip_has_a_header_and_one_row_per_group(dataset):
    rankings = roi.compute_rankings(dataset, with_permutation=False)
    csv_text = roi.to_csv(rankings["signals"])
    lines = csv_text.strip().splitlines()
    assert lines[0].startswith("tier,rank,strategy")
    assert len(lines) == 1 + len(rankings["signals"])


def test_pricing_autopsy_orders_the_three_assumptions(dataset):
    rows = dataset and roi.pricing_autopsy(dataset["markets"])
    assert [r["mode"] for r in rows] == ["legacy", "mid", "executable"]
    legacy = rows[0]
    executable = rows[2]
    # The legacy mode is the one that invents free contracts; it must be the optimist.
    assert legacy["zero_priced"] >= executable["zero_priced"]
    assert legacy["roi_pct"] >= executable["roi_pct"]


def test_permutation_p_is_bounded_and_deterministic():
    bets = _bets(*[(0.5, i % 3 == 0) for i in range(30)])
    a = roi.permutation_p(bets, seed_key="p")
    b = roi.permutation_p(bets, seed_key="p")
    assert a == b
    assert 0.0 <= a <= 1.0


# --------------------------------------------------------------------------
# 8. CLI surface
# --------------------------------------------------------------------------
def test_cli_rejects_a_missing_dataset(tmp_path):
    with pytest.raises(SystemExit):
        roi.main(["--out", str(tmp_path / "nope.json"), "rank"])


def test_cli_build_then_verify_round_trip(tmp_path, monkeypatch, capsys):
    target = tmp_path / "ds.json"
    ds = roi.build_dataset(_fixture_conn(), archive_path=None, capture_paths=())
    roi.write_dataset(ds, target)
    assert target.exists()
    assert (tmp_path / "ds.sha256").exists()
    monkeypatch.setattr(roi, "build_dataset", lambda *a, **k: ds)
    assert roi.main(["--out", str(target), "verify"]) == 0
    assert "OK" in capsys.readouterr().out

    drifted = dict(ds, dataset_sha256="0" * 64)
    monkeypatch.setattr(roi, "build_dataset", lambda *a, **k: drifted)
    assert roi.main(["--out", str(target), "verify"]) == 1


# --------------------------------------------------------------------------
# 9. supplementary settlement captures (spec roi-v1.1)
# --------------------------------------------------------------------------
def _capture_file(tmp_path, records) -> Path:
    path = tmp_path / "capture.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
    return path


def test_capture_fills_a_settlement_the_db_is_missing(tmp_path):
    conn = _fixture_conn()
    conn.execute("DELETE FROM market_resolutions WHERE ticker LIKE '%-BBB'")
    conn.execute("DELETE FROM games")          # isolate: no S3 fallback either
    conn.commit()
    assert len(roi.build_dataset(conn, archive_path=None, capture_paths=())["signals"]) == 1

    assert conn.execute("SELECT COUNT(*) FROM market_resolutions").fetchone()[0] == 1
    capture = _capture_file(tmp_path, [{
        "ticker": "KXNBAGAME-26DEC27AAABBB-BBB", "result": "no", "status": "finalized",
        "detected_at": "2026-12-28T04:00:00Z", "source": "kalshi_demo_poll"}])
    built = roi.build_dataset(conn, archive_path=None, capture_paths=(capture,))
    assert len(built["signals"]) == 2
    assert built["counts"]["settlements_from_captures"] >= 1
    assert built["resolution_provenance"]["conflicts"] == []


def test_canonical_db_always_wins_over_a_capture(tmp_path):
    capture = _capture_file(tmp_path, [{
        "ticker": "KXNBAGAME-26DEC27AAABBB-AAA", "result": "no", "status": "finalized",
        "detected_at": "2026-12-28T04:00:00Z"}])
    built = roi.build_dataset(_fixture_conn(), archive_path=None, capture_paths=(capture,))
    aaa = next(s for s in built["signals"] if s["ticker"].endswith("-AAA"))
    assert aaa["result"] == "yes"                     # the DB value, untouched
    conflicts = built["resolution_provenance"]["conflicts"]
    assert len(conflicts) == 1
    assert conflicts[0]["kept"] == "yes" and conflicts[0]["discarded"] == "no"


def test_unfinalized_or_malformed_capture_records_are_ignored(tmp_path):
    unresolved = "KXNBAGAME-26DEC27CCCDDD-CCC"
    capture = _capture_file(tmp_path, [
        {"ticker": unresolved, "result": "no", "status": "active"},
        {"ticker": unresolved, "result": "maybe", "status": "finalized"},
        {"ticker": None, "result": "no", "status": "finalized"},
    ])
    built = roi.build_dataset(_fixture_conn(), archive_path=None, capture_paths=(capture,))
    assert all(s["ticker"] != unresolved for s in built["signals"])
    # Only the `result: maybe` row survives as a *record*; it is rejected downstream
    # because "maybe" is not a settlement, so no ticker is added.
    assert built["counts"]["settlements_from_captures"] == 0


def test_missing_capture_file_is_not_a_failure(tmp_path):
    built = roi.build_dataset(_fixture_conn(), archive_path=None,
                              capture_paths=(tmp_path / "does-not-exist.jsonl",))
    assert built["counts"]["settlements_from_captures"] == 0


def test_market_category_is_backfilled_never_left_unknown(dataset):
    assert all(m["category"] for m in dataset["markets"])
    assert "unknown" not in {m["category"] for m in dataset["markets"]}

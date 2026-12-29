"""Tests for savehumanity/signal_roi.py (session arena/bb4be05b-savehumanity).

Fixture DB is a tiny hand-built SQLite file so every expected number can be
checked by hand. A final smoke test runs the engine on the committed DB when
it is present.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path

import pytest

from savehumanity import signal_roi as roi
from savehumanity.kalshi_fees__sh22b68fa5 import taker_fee_usd

REPO = Path(__file__).resolve().parents[1]
REAL_DB = REPO / "data" / "savehumanity.db"

SCHEMA = """
CREATE TABLE signals (id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, game_id TEXT, ticker TEXT,
  strategy_id TEXT, side TEXT, model_prob REAL, market_prob REAL, price_usd REAL,
  ev_per_contract REAL, units INTEGER, decision TEXT NOT NULL, decision_reason TEXT, created_at REAL);
CREATE TABLE validation_gates (id INTEGER PRIMARY KEY AUTOINCREMENT, signal_id INTEGER,
  gate_name TEXT, passed INTEGER NOT NULL, value TEXT, detail TEXT, UNIQUE(signal_id, gate_name));
CREATE TABLE trades (id INTEGER PRIMARY KEY AUTOINCREMENT, signal_id INTEGER,
  client_order_id TEXT UNIQUE, ticker TEXT, side TEXT, contracts INTEGER, price_usd REAL,
  units INTEGER, strategy_id TEXT, category TEXT, league TEXT, status TEXT, entry_reason TEXT,
  exit_reason TEXT, placed_at REAL, settled_at REAL, outcome TEXT, pnl_usd REAL,
  kalshi_order_id TEXT, source TEXT DEFAULT 'kalshi_demo');
CREATE TABLE market_resolutions (ticker TEXT PRIMARY KEY, series_ticker TEXT, category TEXT,
  title TEXT, result TEXT NOT NULL, close_time TEXT, settlement_ts TEXT,
  source TEXT DEFAULT 'kalshi_demo', retrieved_at REAL);
CREATE TABLE price_ticks (id INTEGER PRIMARY KEY AUTOINCREMENT, ticker TEXT NOT NULL, ts REAL NOT NULL,
  seconds_to_close REAL, yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL, source TEXT);
"""

CLOSE_M1 = "2026-01-02T00:00:00Z"
CLOSE_M1_EPOCH = roi.parse_close_epoch(CLOSE_M1)


def _build_db(path: Path, *, extra_signal: bool = False) -> Path:
    con = sqlite3.connect(path)
    con.executescript(SCHEMA)
    con.execute("INSERT INTO market_resolutions(ticker,category,result,close_time,source) "
                "VALUES('KXT-EV1-AAA','NBA','yes',?,'kalshi_demo')", (CLOSE_M1,))
    con.execute("INSERT INTO market_resolutions(ticker,category,result,close_time,source) "
                "VALUES('KXT-EV1-BBB','NBA','no',?,'kalshi_demo')", (CLOSE_M1,))
    con.execute("INSERT INTO market_resolutions(ticker,category,result,close_time,source) "
                "VALUES('KXT-EV2-CCC','NFL','yes','2026-01-05T00:00:00Z','kalshi_demo')")

    # s1: BET yes @0.40 on AAA (wins). 9/10 gates.
    # s2: exact duplicate of s1 (same strategy, ticker, side) -> must collapse.
    # s3: REJECT no @0.40 on AAA (loses). 4/10 gates.
    sigs = [
        (1.0, "KXT-EV1-AAA", "S1", "yes", 0.40, "BET", 9),
        (2.0, "KXT-EV1-AAA", "S1", "yes", 0.40, "BET", 9),
        (3.0, "KXT-EV1-AAA", "S1", "no", 0.40, "REJECT", 4),
    ]
    for ts, tk, strat, side, px, dec, gp in sigs:
        cur = con.execute("INSERT INTO signals(ts,game_id,ticker,strategy_id,side,price_usd,decision) "
                          "VALUES(?,?,?,?,?,?,?)", (ts, "G", tk, strat, side, px, dec))
        sid = cur.lastrowid
        for i in range(10):
            con.execute("INSERT INTO validation_gates(signal_id,gate_name,passed) VALUES(?,?,?)",
                        (sid, f"G{i}", 1 if i < gp else 0))
    if extra_signal:
        con.execute("INSERT INTO signals(ts,game_id,ticker,strategy_id,side,price_usd,decision) "
                    "VALUES(9.0,'G','KXT-EV2-CCC','S1','yes',0.25,'BET')")

    # Demo trades. t1: realized exit (closed). t2: executed, verified (lost). t3: executed on
    # an unresolved market (exposure). t4: other source (must be ignored).
    con.execute("INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,strategy_id,"
                "category,status,exit_reason,pnl_usd,source) VALUES('c1','KXT-EV1-AAA','yes',5,0.30,"
                "'S1','NBA','closed','HARD_STOP',-0.50,'kalshi_demo')")
    con.execute("INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,strategy_id,"
                "category,status,source) VALUES('c2','KXT-EV1-AAA','no',2,0.50,'S1','NBA',"
                "'executed','kalshi_demo')")
    con.execute("INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,strategy_id,"
                "category,status,source) VALUES('c3','KXT-EV9-ZZZ','yes',3,0.20,'S1','NBA',"
                "'executed','kalshi_demo')")
    con.execute("INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,strategy_id,"
                "category,status,source) VALUES('c4','KXT-EV1-AAA','yes',1,0.10,'S1','NBA',"
                "'executed','seed_synthetic')")

    # Price ticks for AAA: one usable tick 1h before close, one stale tick (>6h before the
    # 1h cutoff, must be ignored) would not qualify for H=3600 here, one tick AFTER close.
    ticks = [
        (CLOSE_M1_EPOCH - 3600 - 60, 0.38, 0.40),   # usable for H=3600 (1h horizon)
        (CLOSE_M1_EPOCH - 90 * 86400, 0.10, 0.12),  # 90 days old: never usable
        (CLOSE_M1_EPOCH + 600, 0.90, 0.92),          # after close: never usable
    ]
    for ts, bid, ask in ticks:
        con.execute("INSERT INTO price_ticks(ticker,ts,yes_bid,yes_ask,source) VALUES(?,?,?,?,?)",
                    ("KXT-EV1-AAA", ts, bid, ask, "kalshi_demo"))
    con.commit()
    con.close()
    return path


@pytest.fixture()
def db(tmp_path):
    return _build_db(tmp_path / "fixture.db")


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ------------------------------------------------------------ primitives

def test_settlement_math_one_contract():
    won, g = roi.settle_one("yes", 0.40, "yes")
    assert won and g == pytest.approx(0.60)
    won, g = roi.settle_one("yes", 0.40, "no")
    assert (not won) and g == pytest.approx(-0.40)
    won, g = roi.settle_one("no", 0.40, "no")
    assert won and g == pytest.approx(0.60)


def test_fee_is_the_repo_taker_formula():
    # Published example: taker fee at $0.50, 1 contract = 0.07*0.25 = 0.0175
    assert roi.entry_fee(0.5, 1) == pytest.approx(0.0175)
    assert roi.entry_fee(0.40, 1) == pytest.approx(float(taker_fee_usd("0.4", 1)))
    assert roi.entry_fee(0.37, 6) == pytest.approx(float(taker_fee_usd("0.37", 6)))


def test_event_key_groups_complementary_markets():
    assert roi.event_key("KXNBAGAME-26DEC25OKCMIN-OKC") == roi.event_key("KXNBAGAME-26DEC25OKCMIN-MIN")
    assert roi.event_key("KXNBAGAME-26DEC25OKCMIN-OKC") == "KXNBAGAME-26DEC25OKCMIN"


def test_wilson_bounds_known_value():
    lo, hi = roi.wilson(5, 10)
    assert lo == pytest.approx(0.2366, abs=2e-3)
    assert hi == pytest.approx(0.7634, abs=2e-3)
    assert roi.wilson(0, 0) == (None, None)
    lo, hi = roi.wilson(10, 10)
    assert 0 < lo < 1 and hi == 1.0


def test_max_drawdown():
    assert roi.max_drawdown([1.0, -2.0, 1.0]) == pytest.approx(2.0)
    assert roi.max_drawdown([1.0, 2.0]) == 0.0


def test_bootstrap_is_deterministic_and_brackets_point_estimate():
    clusters = [(0.5, 1.0), (-0.2, 1.0), (0.3, 1.0), (0.4, 1.0), (-0.9, 1.0), (0.1, 1.0)]
    a = roi.bootstrap_roi_ci(clusters)
    b = roi.bootstrap_roi_ci(clusters)
    assert a == b
    lo, hi = a
    point = sum(c[0] for c in clusters) / sum(c[1] for c in clusters)
    assert lo <= point <= hi


def test_ranked_threshold_counts_events_not_bets():
    def mk(i, ev):
        return roi._bet(bet_id=f"b{i}", family="MODEL_SIGNAL", strategy_id="S", decision="BET",
                        ticker=f"{ev}-X", side="yes", price=0.4, won=True, gross_pnl=0.6,
                        fee=0.01, event_ts=float(i), method="verified_settlement")
    # 40 bets on 20 events -> PROVISIONAL (events < 30) even though bets >= 30
    bets = [mk(i, f"EV{i // 2}") for i in range(40)]
    m = roi.metrics(bets)
    assert m["n"] == 40 and m["n_events"] == 20 and m["status"] == "PROVISIONAL"
    # 60 bets on 30 events -> RANKED
    bets = [mk(i, f"EV{i // 2}") for i in range(60)]
    assert roi.metrics(bets)["status"] == "RANKED"


# --------------------------------------------------------------- loaders

def test_model_signals_are_deduplicated_and_counterfactual_kept(db):
    con = sqlite3.connect(db)
    bets, dq, raw = roi.load_model_signal_bets(con)
    con.close()
    assert dq["raw_resolved_rows"] == 3
    assert dq["duplicates_collapsed"] == 1
    assert len(bets) == 2
    assert raw["MODEL_SIGNAL · S1 · BET"] == 2 and raw["MODEL_SIGNAL · S1 · REJECT"] == 1
    yes_bet = [b for b in bets if b["decision"] == "BET"][0]
    assert yes_bet["won"] is True
    assert yes_bet["gross_pnl"] == pytest.approx(0.60)
    assert yes_bet["fee"] == pytest.approx(roi.entry_fee(0.40, 1))
    assert yes_bet["net_pnl"] == pytest.approx(0.60 - roi.entry_fee(0.40, 1), abs=1e-6)
    assert yes_bet["cost"] == pytest.approx(0.40 + roi.entry_fee(0.40, 1), abs=1e-6)
    rej = [b for b in bets if b["decision"] == "REJECT"][0]
    assert rej["won"] is False and rej["gross_pnl"] == pytest.approx(-0.40)


def test_demo_trades_classification(db):
    con = sqlite3.connect(db)
    bets, recon = roi.load_demo_trade_bets(con)
    con.close()
    treat = {r["trade_id"]: r["treatment"] for r in recon}
    assert treat == {1: "RECORDED_REALIZED", 2: "VERIFIED_SETTLEMENT",
                     3: "OPEN_EXPOSURE_UNRESOLVED"}        # trade 4 (other source) excluded
    t1 = [b for b in bets if b["bet_id"] == "trd1"][0]
    assert t1["gross_pnl"] == pytest.approx(-0.50)        # recorded realized PnL kept
    t2 = [b for b in bets if b["bet_id"] == "trd2"][0]
    # trade 2 holds NO @0.50 on a YES result -> loses 2 * 0.50
    assert t2["gross_pnl"] == pytest.approx(-1.00)
    r2 = [r for r in recon if r["trade_id"] == 2][0]
    assert r2["hold_to_settlement_pnl_usd"] == pytest.approx(-1.00)


def test_baseline_entry_respects_cutoff_staleness_and_close(db):
    con = sqlite3.connect(db)
    bets = roi.load_market_baseline_bets(con, (3600,))
    con.close()
    rules = {b["strategy_id"].split("@")[0]: b for b in bets}
    assert set(rules) == set(roi.BASELINE_RULES)
    # Entry tick: bid .38 ask .40 -> yes ask .40 (<.5 so favourite = NO @ 1-.38 = .62)
    assert rules["MKT_BUY_YES"]["price"] == pytest.approx(0.40)
    assert rules["MKT_BUY_NO"]["price"] == pytest.approx(0.62)
    assert rules["MKT_FAVORITE"]["side"] == "no"
    assert rules["MKT_LONGSHOT"]["side"] == "yes"
    # Result is YES: longshot (yes) wins, favourite (no) loses
    assert rules["MKT_LONGSHOT"]["won"] is True
    assert rules["MKT_FAVORITE"]["won"] is False
    # Exactly one entry tick (the post-close and 90-day-old ticks are ignored)
    assert all(b["event_ts"] == CLOSE_M1_EPOCH for b in bets)


def test_baseline_ignores_ticks_after_close_only(tmp_path):
    p = _build_db(tmp_path / "x.db")
    con = sqlite3.connect(p)
    con.execute("DELETE FROM price_ticks WHERE ts < ?", (CLOSE_M1_EPOCH - 3600,))
    con.commit()
    con.close()
    con = sqlite3.connect(p)
    assert roi.load_market_baseline_bets(con, (3600,)) == []
    con.close()


# ------------------------------------------------------------ end to end

def test_run_writes_outputs_verify_passes_and_db_untouched(db, tmp_path):
    out_dir = tmp_path / "reports"
    hist = tmp_path / "hist.jsonl"
    before = _sha(db)
    res = roi.run(db, out_dir, hist, horizons_s=(3600,))
    assert _sha(db) == before, "engine must never write to the database"
    assert (out_dir / "SIGNAL_ROI_RANKING.md").exists()
    payload = json.loads((out_dir / "signal_roi_ranking.json").read_text())
    assert payload["results_sha256"] == res["results_sha256"]
    assert res["history_appended"] is True
    # identical rerun: same results hash, no duplicate history line
    res2 = roi.run(db, out_dir, hist, horizons_s=(3600,))
    assert res2["results_sha256"] == res["results_sha256"]
    assert res2["history_appended"] is False
    assert len(hist.read_text().splitlines()) == 1
    ok, detail = roi.verify(db, out_dir / "signal_roi_ranking.json", horizons_s=(3600,))
    assert ok and detail["match"]


def test_verify_detects_database_change(db, tmp_path):
    out_dir = tmp_path / "reports"
    roi.run(db, out_dir, None, horizons_s=(3600,))
    con = sqlite3.connect(db)
    con.execute("INSERT INTO market_resolutions(ticker,category,result,close_time,source) "
                "VALUES('KXT-EV3-NEW','NBA','yes','2026-01-06T00:00:00Z','kalshi_demo')")
    con.execute("INSERT INTO signals(ts,game_id,ticker,strategy_id,side,price_usd,decision) "
                "VALUES(10.0,'G','KXT-EV3-NEW','S1','yes',0.30,'BET')")
    con.commit()
    con.close()
    ok, _ = roi.verify(db, out_dir / "signal_roi_ranking.json", horizons_s=(3600,))
    assert ok is False


def test_cli_verify_exit_code(db, tmp_path, capsys):
    out_dir = tmp_path / "reports"
    args = ["--db", str(db), "--out-dir", str(out_dir), "--horizons", "3600",
            "--tick-csv-glob", "", "--history", ""]
    assert roi.main(args) == 0                       # writes the report + JSON
    assert roi.main(args + ["--verify"]) == 0        # untouched inputs -> match
    committed = out_dir / "signal_roi_ranking.json"
    data = json.loads(committed.read_text())
    data["results_sha256"] = "0" * 64
    committed.write_text(json.dumps(data), encoding="utf-8")
    assert roi.main(args + ["--verify"]) == 1        # stored hash altered -> mismatch


def test_verify_detects_hand_edited_committed_report(db, tmp_path):
    out_dir = tmp_path / "reports"
    roi.run(db, out_dir, None, horizons_s=(3600,))
    committed = out_dir / "signal_roi_ranking.json"
    data = json.loads(committed.read_text())
    data["ranking"]["signals"][0]["roi"] = 0.99      # edit contents, leave stored hash alone
    committed.write_text(json.dumps(data), encoding="utf-8")
    ok, detail = roi.verify(db, committed, horizons_s=(3600,))
    assert ok is False and detail["committed_file_self_consistent"] is False


def test_csv_tick_source_is_merged_and_deduplicated(tmp_path):
    csv_file = tmp_path / "ticks__20261226T000000Z.csv"
    csv_file.write_text(
        "ticker,series_ticker,category,retrieved_at_utc,seconds_to_close,yes_bid_usd,yes_ask_usd,"
        "last_price_usd,volume_fp,status,result\r\n"
        "KXT-EV1-AAA,KXT,NBA,2026-01-01T00:00:00+00:00,1,0.38,0.40,0.39,1,active,\r\n"
        "KXT-EV1-AAA,KXT,NBA,2026-01-01T00:00:00+00:00,1,,0.40,0.39,1,active,\r\n"   # no bid: skipped
        "KXT-NOTRES,KXT,NBA,2026-01-01T00:00:00+00:00,1,0.10,0.12,0.11,1,active,\r\n",  # unresolved
        encoding="utf-8")
    ticks = roi.load_csv_price_ticks([csv_file], {"KXT-EV1-AAA"})
    assert list(ticks) == ["KXT-EV1-AAA"] and len(ticks["KXT-EV1-AAA"]) == 1
    db_ticks = {"KXT-EV1-AAA": [(ticks["KXT-EV1-AAA"][0][0], 0.38, 0.40)]}   # same snapshot
    merged = roi.merge_ticks(db_ticks, ticks)
    assert len(merged["KXT-EV1-AAA"]) == 1


def test_staleness_tolerance_rule():
    assert roi.staleness_tolerance(300) == 1800          # short horizons: at most 30 min old
    assert roi.staleness_tolerance(3600) == 1800
    assert roi.staleness_tolerance(86400) == 43200       # long horizons: half the horizon


def test_holm_adjustment_monotone_and_bounded():
    adj = roi.holm_adjust([0.01, 0.04, 0.03, None])
    assert adj[3] is None
    assert adj[0] == pytest.approx(0.03) and adj[2] == pytest.approx(0.06) and adj[1] == pytest.approx(0.06)
    assert all(0 <= x <= 1 for x in adj if x is not None)


def test_ranking_orders_ranked_before_provisional(db):
    out = roi.run_compute(db, horizons_s=(3600,))
    sigs = out["ranking"]["signals"]
    seen_provisional = False
    for s in sigs:
        if s["status"] == "PROVISIONAL":
            seen_provisional = True
        else:
            assert not seen_provisional, "RANKED signal sorted after a PROVISIONAL one"
    assert [s["rank"] for s in sigs] == list(range(1, len(sigs) + 1))


@pytest.mark.skipif(not REAL_DB.exists(), reason="committed DB not present")
def test_smoke_real_db_is_deterministic_and_read_only():
    before = _sha(REAL_DB)
    a = roi.run_compute(REAL_DB)
    b = roi.run_compute(REAL_DB)
    assert _sha(REAL_DB) == before
    assert roi.results_hash(a) == roi.results_hash(b)
    dq = a["data_quality"]
    assert dq["resolved_markets"] >= 1
    assert dq["duplicates_collapsed"] >= 0
    # every demo trade is classified exactly once
    treats = [r["treatment"] for r in a["demo_trade_reconciliation"]]
    assert len(treats) == dq["trades_total"]
    assert all(t in {"RECORDED_REALIZED", "VERIFIED_SETTLEMENT", "OPEN_EXPOSURE_UNRESOLVED",
                     "EXCLUDED_INVALID_ORDER"} for t in treats)

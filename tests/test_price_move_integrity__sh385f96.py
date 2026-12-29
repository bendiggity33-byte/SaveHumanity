"""Regression tests for the >= $0.10 move-feed integrity fix (2026-12-25).

Context (found in the live DB): 219 of 240 historical price_moves rows started
from exactly $0.00 and 174 landed on exactly $0.505. Those were first-quote /
empty-book artifacts of freshly listed markets, not news events. These tests
lock in the corrected behaviour so the feed cannot silently regress.
"""
import time

import pytest

from savehumanity import db as dbmod
from savehumanity.config import Config
from savehumanity.price_tracker import (audit_logged_moves, classify_move,
                                        detect_moves, record_tick,
                                        time_price_decay)
from savehumanity.validation import gate_counterfactual


def _dbc(tmp_path):
    return dbmod.connect(tmp_path / "t.db")


def test_empty_book_first_tick_is_suppressed(tmp_path):
    """A listing that opens with no bid/ask (mid 0.0) then fills to ~0.50 must
    NOT be logged as a $0.50 move."""
    conn = _dbc(tmp_path)
    now = time.time()
    # t-7200: empty book (no bid, no ask) -> mid 0.0, exactly the artifact shape
    record_tick(conn, "NEWLIST", yes_bid=0.0, yes_ask=0.0, ts=now - 7200, source="test")
    record_tick(conn, "NEWLIST", yes_bid=0.50, yes_ask=0.51, ts=now, source="test")
    diag = {}
    moves = detect_moves(conn, threshold_usd=0.10, lookback_s=3600, diag=diag)
    assert moves == [], "empty-book listing artifact must not be logged as a move"
    assert diag["open_book"] == 1
    assert conn.execute("SELECT COUNT(*) FROM price_moves").fetchone()[0] == 0
    # classification of a persisted row also flags it
    klass, _why = classify_move(conn, "NEWLIST", 0.0, 0.505, now)
    assert klass == "OPEN_BOOK_ARTIFACT"


def test_warmup_series_is_not_a_move(tmp_path):
    """Two ticks 3 minutes apart are a warm-up, not an established baseline."""
    conn = _dbc(tmp_path)
    now = time.time()
    record_tick(conn, "YOUNG", yes_bid=0.30, yes_ask=0.34, ts=now - 180, source="test")
    record_tick(conn, "YOUNG", yes_bid=0.55, yes_ask=0.59, ts=now, source="test")
    diag = {}
    assert detect_moves(conn, threshold_usd=0.10, lookback_s=3600, diag=diag) == []
    assert diag["warmup"] == 1


def test_genuine_move_is_logged_and_classified(tmp_path):
    """An established quote repricing by >= $0.10 is a real move and is logged."""
    conn = _dbc(tmp_path)
    now = time.time()
    # baseline 45 min ago at $0.32 mid, current $0.57 mid -> +$0.25 with an
    # established multi-tick baseline (not a first observation)
    for k, (bid, ask) in enumerate([(0.20, 0.24), (0.30, 0.34), (0.55, 0.59)]):
        record_tick(conn, "REAL", yes_bid=bid, yes_ask=ask,
                    ts=now - 7200 + k * 3600, source="test")
    moves = detect_moves(conn, threshold_usd=0.10, lookback_s=3600,
                         news_fetcher=lambda t: [f"https://example.com/{t}"])
    assert len(moves) == 1
    assert moves[0]["move_class"] == "REAL_MOVE"
    assert moves[0]["news_status"] == "LINKED"
    stored = conn.execute("SELECT notes FROM price_moves").fetchone()["notes"]
    assert "class=REAL_MOVE" in stored


def test_dead_book_tick_is_never_written_as_a_price(tmp_path):
    """bid 0 / ask 0 and bid 0 / ask 1.0 (both seen in the live DB) carry no price."""
    conn = _dbc(tmp_path)
    now = time.time()
    record_tick(conn, "DEAD1", yes_bid=0.0, yes_ask=0.0, ts=now, source="test")
    record_tick(conn, "DEAD2", yes_bid=0.0, yes_ask=1.0, ts=now, source="test")
    stored = conn.execute("SELECT ticker, yes_mid, last_price FROM price_ticks ORDER BY ticker").fetchall()
    assert [(r["yes_mid"], r["last_price"]) for r in stored] == [(None, None), (None, None)], \
        "an empty book must never be stored as a $0.00 / $0.50 price"


def test_audit_separates_legacy_artifacts_from_real_moves(tmp_path):
    """Historical rows written before the fix must be classifiable after the fact."""
    conn = _dbc(tmp_path)
    now = time.time()
    # legacy artifact exactly as it appears in the live DB: book 0 / 100 -> mid 0.50
    for ts, bid, ask, mid in [(now - 7200, 0.0, 0.0, 0.0), (now, 0.0, 1.0, 0.5)]:
        conn.execute("INSERT INTO price_ticks(ticker,ts,seconds_to_close,yes_bid,yes_ask,yes_mid,last_price,source)"
                     " VALUES(?,?,?,?,?,?,?,?)", ("LEGACY", ts, 3600.0, bid, ask, mid, 0.0, "test"))
    conn.execute("INSERT INTO price_moves(ticker,ts,from_price,to_price,move_usd,news_urls,news_status,notes)"
                 " VALUES(?,?,?,?,?,?,?,?)", ("LEGACY", now, 0.0, 0.5, 0.5, "", "NO_NEWS_FOUND", "legacy"))
    # genuine: three established quotes, last one reprices
    for k, (bid, ask) in enumerate([(0.30, 0.34), (0.40, 0.44), (0.70, 0.74)]):
        record_tick(conn, "GEN", yes_bid=bid, yes_ask=ask, ts=now - 10800 + k * 3600, source="test")
    detect_moves(conn, threshold_usd=0.10, lookback_s=3600)
    audit = audit_logged_moves(conn)
    assert audit["n"] == 2
    classes = {r["ticker"]: r["move_class"] for r in audit["rows"]}
    assert classes["LEGACY"] != "REAL_MOVE"
    assert classes["GEN"] == "REAL_MOVE"
    assert audit["real_moves"] == 1 and audit["artifacts"] == 1


def test_time_price_decay_buckets_and_ignores_empty_books(tmp_path):
    conn = _dbc(tmp_path)
    now = time.time()
    close = now + 7200
    for k, (bid, ask) in enumerate([(0.10, 0.12), (0.20, 0.22), (0.31, 0.33), (0.44, 0.46)]):
        record_tick(conn, "DECAY", yes_bid=bid, yes_ask=ask,
                    ts=now - 5400 + k * 1800, source="test",
                    close_time=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(close)))
    buckets = time_price_decay(conn, buckets=2)
    assert buckets, "expected at least one volatility bucket"
    assert sum(b["n_obs"] for b in buckets) >= 2
    assert all(b["mean_abs_move_per_h"] >= 0 for b in buckets)


def test_gate_counterfactual_only_credits_legitimate_repairs(tmp_path):
    conn = _dbc(tmp_path)
    cfg = Config()
    # 10 gate rows: 7 pass incl. RISK_LIMITS, PROVENANCE fails -> reject
    gate_names = ["FRESHNESS", "PROVENANCE", "EDGE_EV", "AGREEMENT", "LUCK_BAND",
                  "SAMPLE_MC", "INJURY_RISK", "LIQUIDITY", "CONCENTRATION", "RISK_LIMITS"]
    cur = conn.execute(
        "INSERT INTO signals(ts, game_id, ticker, strategy_id, side, model_prob, market_prob,"
        " price_usd, ev_per_contract, units, decision, decision_reason)"
        " VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
        (time.time(), "G1", "T1", "S1", "YES", 0.6, 0.5, 0.5, 0.05, 0, "REJECT", "test"))
    sid = cur.lastrowid
    for name in gate_names:
        passed = 1 if name not in ("PROVENANCE", "EDGE_EV", "AGREEMENT") else 0
        conn.execute("INSERT INTO validation_gates(signal_id, gate_name, passed, value, detail)"
                     " VALUES(?,?,?,?,?)", (sid, name, passed, "x", "test"))
    conn.commit()
    cf = gate_counterfactual(conn, cfg)
    by_gate = {r["gate"]: r["unlockable"] for r in cf["repairs"]}
    # Hard gates are reported as blocks, never offered as repairs.
    assert "PROVENANCE" not in by_gate and "RISK_LIMITS" not in by_gate, \
        "a hard gate must never appear as a repair candidate"
    assert cf["hard_gate_failures"]["PROVENANCE"] == 1
    assert cf["hard_gate_failures"]["RISK_LIMITS"] == 0
    assert by_gate["EDGE_EV"] == 0, "patching an edge gate alone must not unlock while PROVENANCE fails"
    combos = {c["repair"]: c["unlockable"] for c in cf["combos"]}
    assert combos["PROVENANCE + EDGE_EV"] == 1, \
        "repairing provenance (ingestion) plus the edge gate should clear 9/10 with both hard gates"
    assert all("RISK_LIMITS" not in c["repair"] for c in cf["combos"]), \
        "a hard safety gate must never be patched in a scenario"


def test_exact_ten_cent_move_not_dropped_by_float_edge(tmp_path):
    """F6 float-edge (session sh36463c76): 0.60-0.50 == 0.09999999999999998
    in binary floated below the $0.10 threshold and the move was silently
    skipped as below_threshold. An established baseline at 0.50 moving to
    0.60 must be logged."""
    conn = _dbc(tmp_path)
    now = time.time()
    record_tick(conn, "EXACT10", yes_bid=0.49, yes_ask=0.51, ts=now - 7200, source="test")
    record_tick(conn, "EXACT10", yes_bid=0.59, yes_ask=0.61, ts=now, source="test")
    diag = {}
    moves = detect_moves(conn, threshold_usd=0.10, lookback_s=3600, diag=diag)
    assert diag["below_threshold"] == 0
    assert len(moves) == 1
    assert moves[0]["move_usd"] == pytest.approx(0.10, abs=1e-9)

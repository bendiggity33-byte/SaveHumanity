"""Regression tests for the probability-independence audit (session arena/e1d5d193).

All fixtures are SYNTHETIC rows written to a temporary database. They exist only
to pin the audit's rules (precedence, leakage exclusion, deduplication); none of
them is evidence about real markets.
"""
import sqlite3

import pytest

from savehumanity import db as shdb
from savehumanity import probability_audit as pa

T0 = 1_800_000_000.0  # arbitrary epoch base
SETTLE = T0 + 10_000.0


def _fresh_db(tmp_path):
    path = tmp_path / "audit.db"
    conn = shdb.connect(path)
    conn.row_factory = sqlite3.Row
    return path, conn


def _market(conn, ticker, event_ticker, result=None, settle=SETTLE, category="Sports"):
    conn.execute("INSERT OR REPLACE INTO markets(ticker,event_ticker,category,yes_bid,yes_ask,source) "
                 "VALUES(?,?,?,?,?,?)", (ticker, event_ticker, category, 0.4, 0.5, "kalshi_demo"))
    if result is not None:
        conn.execute("INSERT OR REPLACE INTO market_resolutions(ticker,series_ticker,category,title,result,"
                     "close_time,settlement_ts,source,retrieved_at) VALUES(?,?,?,?,?,?,?,?,?)",
                     (ticker, "KXT", category, ticker, result, None, settle, "kalshi_demo", settle + 1))


def _signal(conn, ticker, ts, *, model_prob, market_prob, side="yes", raw=None, a=None, b=None,
            reason="", strategy="SH-STRAT-005-market-slate-neutral-fullgame-v2", game_id=None,
            decision="REJECT"):
    cur = conn.execute(
        "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,market_prob,price_usd,"
        "decision,decision_reason,created_at,raw_model_prob,estimator_a_prob,estimator_b_prob) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (ts, game_id or f"MK-{ticker.rsplit('-', 1)[0]}", ticker, strategy, side, model_prob, market_prob,
         0.5, decision, reason, ts, raw, a, b))
    return cur.lastrowid


def test_independent_prob_precedence_and_labels():
    stored = {"raw_model_prob": 0.62, "decision_reason": "estA=0.1 estB=0.2"}
    assert pa.independent_model_prob(stored) == (0.62, "stored")
    rec = {"raw_model_prob": None, "decision_reason": "EV=1; estA=0.468 estB=0.471 (x)"}
    p, basis = pa.independent_model_prob(rec)
    assert basis == "reconstructed"
    assert p == pytest.approx((0.468 + 0.471) / 2)
    assert pa.independent_model_prob({"raw_model_prob": None, "decision_reason": "no audit text"}) == (None, "blended_only")


def test_audit_applies_leakage_seed_and_dedup_rules(tmp_path):
    path, conn = _fresh_db(tmp_path)
    # Market M1: settled YES, two signals; the FIRST one must be scored.
    _market(conn, "KXT-EV1-M1", "KXT-EV1", result="yes")
    _signal(conn, "KXT-EV1-M1", T0 + 1, model_prob=0.6, market_prob=0.5, raw=0.7)
    _signal(conn, "KXT-EV1-M1", T0 + 2, model_prob=0.9, market_prob=0.5, raw=0.95)  # duplicate, ignored
    # Market M2: settled NO, side NO held -> YES-side outcome is 0.
    _market(conn, "KXT-EV2-M2", "KXT-EV2", result="no")
    _signal(conn, "KXT-EV2-M2", T0 + 3, model_prob=0.4, market_prob=0.5, side="no", raw=0.3)
    # Synthetic fixture: never scored.
    _market(conn, "KXT-SEED-M3", "KXT-SEED", result="yes")
    _signal(conn, "KXT-SEED-M3", T0 + 4, model_prob=0.6, market_prob=0.5, raw=0.6)
    # Pending: no resolution recorded.
    _market(conn, "KXT-EV4-M4", "KXT-EV4", result=None)
    _signal(conn, "KXT-EV4-M4", T0 + 5, model_prob=0.6, market_prob=0.5, raw=0.6)
    # LEAKAGE: signal created AFTER the settlement it would be scored against.
    _market(conn, "KXT-EV5-M5", "KXT-EV5", result="yes", settle=T0 + 50)
    _signal(conn, "KXT-EV5-M5", T0 + 60, model_prob=0.6, market_prob=0.5, raw=0.6)
    # Blended-only (no raw model anywhere): excluded from independence, kept in product view.
    _market(conn, "KXT-EV6-M6", "KXT-EV6", result="yes")
    _signal(conn, "KXT-EV6-M6", T0 + 6, model_prob=0.7, market_prob=0.5)
    conn.commit()

    out = pa.audit_signals(conn, resamples=50, finals_db_path=None)
    conn.close()

    ex = out["exclusions"]
    assert ex["synthetic_fixture"] == 1
    assert ex["pending_unresolved"] == 1
    assert ex["lookahead_excluded"] == 1
    assert ex["blended_only_no_raw_model"] == 1
    assert out["scored"]["unique_markets"] == 2  # M1 and M2 only
    by = {r["ticker"]: r for r in out["rows"]}
    assert set(by) == {"KXT-EV1-M1", "KXT-EV2-M2"}
    # M1: first signal kept (raw 0.7, not the duplicate 0.95), YES held on a YES result.
    assert by["KXT-EV1-M1"]["raw"] == pytest.approx(0.7)
    assert by["KXT-EV1-M1"]["y"] == 1
    # M2: NO held on a NO result -> YES-side outcome 0.
    assert by["KXT-EV2-M2"]["raw"] == pytest.approx(0.3)
    assert by["KXT-EV2-M2"]["y"] == 0


def test_outcomes_and_probabilities_are_scored_on_yes_side(tmp_path):
    path, conn = _fresh_db(tmp_path)
    _market(conn, "KXU-EV1-A", "KXU-EV1", result="yes")
    _signal(conn, "KXU-EV1-A", T0 + 1, model_prob=0.8, market_prob=0.5, raw=0.8)
    _market(conn, "KXU-EV2-B", "KXU-EV2", result="no")
    _signal(conn, "KXU-EV2-B", T0 + 2, model_prob=0.2, market_prob=0.5, raw=0.2)
    conn.commit()
    out = pa.audit_signals(conn, resamples=50, finals_db_path=None)
    conn.close()
    by = {r["ticker"]: r for r in out["rows"]}
    assert by["KXU-EV1-A"]["y"] == 1
    assert by["KXU-EV2-B"]["y"] == 0
    # The raw model is clearly better than a 0.5 market on these two outcomes.
    assert out["model_raw_vs_market"]["brier_a"] < out["model_raw_vs_market"]["brier_b"]


def test_verdict_refuses_conclusion_below_30_events():
    msg = pa._verdict_diff({"unique_events": 2, "brier_diff_ci95": [-0.1, -0.05]}, "X")
    assert msg.startswith("X: NO CONCLUSION")
    msg2 = pa._verdict_diff({"unique_events": 40, "brier_diff_ci95": [-0.1, -0.05]}, "X")
    assert "model better than market" in msg2
    msg3 = pa._verdict_diff({"unique_events": 40, "brier_diff_ci95": [-0.1, 0.05]}, "X")
    assert "no statistically reliable difference" in msg3


def test_db_migration_adds_independence_columns_to_legacy_schema(tmp_path):
    legacy = tmp_path / "legacy.db"
    c = sqlite3.connect(legacy)
    c.execute("CREATE TABLE signals (id INTEGER PRIMARY KEY, ts REAL, game_id TEXT, ticker TEXT, "
              "strategy_id TEXT, side TEXT, model_prob REAL, market_prob REAL, price_usd REAL, "
              "ev_per_contract REAL, units INTEGER, decision TEXT, decision_reason TEXT, created_at REAL)")
    c.execute("INSERT INTO signals(ts,ticker,model_prob,decision) VALUES(1.0,'KXA-1-X',0.6,'REJECT')")
    c.commit()
    c.close()
    conn = shdb.connect(legacy)  # runs the idempotent migration
    cols = {r[1] for r in conn.execute("PRAGMA table_info(signals)")}
    assert {"raw_model_prob", "estimator_a_prob", "estimator_b_prob", "market_anchor_weight"} <= cols
    # Legacy row survives with NULL independence columns (never back-filled with guesses).
    row = conn.execute("SELECT model_prob, raw_model_prob FROM signals").fetchone()
    assert row[0] == pytest.approx(0.6) and row[1] is None
    conn.close()
    # Idempotent: a second connect must not fail or duplicate columns.
    shdb.connect(legacy).close()

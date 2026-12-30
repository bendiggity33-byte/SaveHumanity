"""Regression tests for savehumanity.prob_audit (probability independence).

Guards the central claim: the 'independent model' series must never be the
market-anchored blend, legacy rows must be recovered (and labelled) only from
prediction-time text, and leakage must be excluded rather than scored.
"""
import sqlite3

import pytest

from savehumanity import db as dbmod
from savehumanity.prob_audit import (SOURCE_MISSING, SOURCE_RECOVERED, SOURCE_STORED,
                                     build_payload, compare, independent_for_row,
                                     load_observations, render_markdown)


def test_independent_prefers_stored_column_over_text():
    row = {"model_prob_independent": 0.61, "decision_reason": "estA=0.10 estB=0.10"}
    assert independent_for_row(row) == (0.61, SOURCE_STORED)


def test_independent_recovered_from_prediction_time_text_is_labelled():
    row = {"model_prob_independent": None,
           "decision_reason": "x; estA=0.390 estB=0.384 (winpct_logistic_shrunk); y"}
    p, src = independent_for_row(row)
    assert p == pytest.approx(0.387)
    assert src == SOURCE_RECOVERED


def test_independent_missing_is_never_filled_from_blend():
    row = {"model_prob_independent": None, "model_prob": 0.5264, "decision_reason": "no estimates here"}
    assert independent_for_row(row) == (None, SOURCE_MISSING)


def _seed(conn, rows, markets):
    for m in markets:
        conn.execute("INSERT INTO markets(ticker,event_ticker,close_time,source) VALUES(?,?,?,?)",
                     (m["ticker"], m.get("event", "EV"), m["close"], "kalshi_demo"))
    for r in rows:
        conn.execute("INSERT INTO market_resolutions(ticker,result,close_time,settlement_ts,source) "
                     "VALUES(?,?,?,?,?)", (r["ticker"], r["result"], r["close"], r["settle"], "kalshi_demo"))
        conn.execute(
            "INSERT INTO signals(id,ts,game_id,ticker,strategy_id,side,model_prob,market_prob,price_usd,"
            "decision,decision_reason,created_at,model_prob_independent,blend_prob_market_anchored,"
            "prob_schema_version) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (r["id"], r["ts"], r.get("game", "G1"), r["ticker"], "S", "yes", r["blend"], 0.4,
             r["price"], r.get("decision", "BET"), r.get("reason", ""), r["ts"], r.get("ind"),
             r["blend"], 2))
    conn.commit()


@pytest.fixture
def conn(tmp_path):
    c = dbmod.connect(tmp_path / "pa.db")
    yield c
    c.close()


def test_leakage_rows_are_excluded_and_counted(conn):
    good = {"id": 1, "ts": 1000.0, "ticker": "A", "result": "yes", "close": "2026-12-01T00:00:00Z",
            "settle": "2026-12-02T00:00:00Z", "blend": 0.6, "price": 0.5, "ind": 0.62}
    after_close = {"id": 2, "ts": 1_800_000_000.0, "ticker": "B", "result": "no",
                   "close": "2026-12-01T00:00:00Z", "settle": "2026-12-02T00:00:00Z",
                   "blend": 0.6, "price": 0.5, "ind": 0.62}
    _seed(conn, [good, after_close], [{"ticker": "A", "close": "2026-12-01T00:00:00Z"},
                                      {"ticker": "B", "close": "2026-12-01T00:00:00Z"}])
    usable, cov = load_observations(conn)
    assert [o["signal_id"] for o in usable] == [1]
    assert cov["excluded"]["leak_after_close"] == 1


def test_independent_series_differs_from_blend_and_market_on_identical_rows(conn):
    rows, markets = [], []
    for i in range(12):
        t = f"T{i}"
        rows.append({"id": i + 1, "ts": 1000.0 + i, "ticker": t, "result": "yes" if i % 2 else "no",
                     "close": "2026-12-01T00:00:00Z", "settle": "2026-12-02T00:00:00Z",
                     "blend": 0.55, "price": 0.5, "ind": 0.7 if i % 3 else 0.3, "game": f"G{i}"})
        markets.append({"ticker": t, "close": "2026-12-01T00:00:00Z"})
    _seed(conn, rows, markets)
    usable, _ = load_observations(conn)
    assert len(usable) == 12
    ind = [o["p_independent"] for o in usable]
    blend = [o["p_blend"] for o in usable]
    assert ind != blend
    res = compare(usable)
    assert res["n_signals"] == 12 and res["n_events"] == 12
    assert set(res["scores"]) == {"independent_model", "market_price", "market_anchored_blend"}
    # identical rows: every series scored on the same count
    assert {s["n_signals"] for s in res["scores"].values()} == {12}


def test_legacy_rows_without_independent_are_excluded_not_blended(conn):
    _seed(conn, [{"id": 1, "ts": 1000.0, "ticker": "A", "result": "yes", "close": "2026-12-01T00:00:00Z",
                  "settle": "2026-12-02T00:00:00Z", "blend": 0.6, "price": 0.5, "ind": None,
                  "reason": "no estimates"}],
          [{"ticker": "A", "close": "2026-12-01T00:00:00Z"}])
    usable, cov = load_observations(conn)
    assert usable == []
    assert cov["excluded"]["no_independent"] == 1


def test_payload_fingerprint_is_reproducible(conn):
    _seed(conn, [{"id": 1, "ts": 1000.0, "ticker": "A", "result": "yes", "close": "2026-12-01T00:00:00Z",
                  "settle": "2026-12-02T00:00:00Z", "blend": 0.6, "price": 0.5, "ind": 0.62}],
          [{"ticker": "A", "close": "2026-12-01T00:00:00Z"}])
    p1 = build_payload(conn)
    p2 = build_payload(conn)
    assert p1["payload_sha256"] == p2["payload_sha256"]
    md = render_markdown(p1)
    assert "Probability independence audit" in md and p1["payload_sha256"] in md
    assert "INSUFFICIENT" in p1["verdict"]


def test_game_level_simulations_report_no_outcomes_honestly(conn):
    payload = build_payload(conn)
    assert payload["game_level_simulations"]["status"] == "NO_OUTCOMES"


def test_legacy_schema_is_readable_read_only(tmp_path):
    """A DB created before schema v2 must still be auditable without migration."""
    path = tmp_path / "legacy.db"
    c = sqlite3.connect(path)
    c.row_factory = sqlite3.Row
    c.executescript("""
      CREATE TABLE signals (id INTEGER PRIMARY KEY, ts REAL, game_id TEXT, ticker TEXT,
        strategy_id TEXT, side TEXT, model_prob REAL, market_prob REAL, price_usd REAL,
        ev_per_contract REAL, units INTEGER, decision TEXT, decision_reason TEXT, created_at REAL);
      CREATE TABLE market_resolutions (ticker TEXT PRIMARY KEY, result TEXT, close_time TEXT,
        settlement_ts TEXT, series_ticker TEXT, category TEXT, title TEXT, source TEXT, retrieved_at REAL);
      CREATE TABLE markets (ticker TEXT PRIMARY KEY, event_ticker TEXT, close_time TEXT);
      CREATE TABLE validation_gates (id INTEGER PRIMARY KEY, signal_id INTEGER, gate_name TEXT, passed INTEGER);
    """)
    c.execute("INSERT INTO signals VALUES(1,1000,'G','A','S','yes',0.6,0.4,0.5,0.1,1,'BET',"
              "'estA=0.600 estB=0.620',1000)")
    c.execute("INSERT INTO market_resolutions(ticker,result,close_time,settlement_ts) "
              "VALUES('A','yes','2026-12-01T00:00:00Z','2026-12-02T00:00:00Z')")
    c.commit()
    c.close()
    from savehumanity.db import connect_readonly
    ro = connect_readonly(path)
    usable, cov = load_observations(ro)
    ro.close()
    assert len(usable) == 1
    assert usable[0]["p_independent"] == pytest.approx(0.61)
    assert usable[0]["independent_source"] == SOURCE_RECOVERED


def test_category_status_distinguishes_no_model_from_insufficient(conn):
    _seed(conn, [{"id": 1, "ts": 1000.0, "ticker": "A", "result": "yes", "close": "2026-12-01T00:00:00Z",
                  "settle": "2026-12-02T00:00:00Z", "blend": 0.6, "price": 0.5, "ind": None,
                  "reason": "no estimates"},
                 {"id": 2, "ts": 1000.0, "ticker": "B", "result": "no", "close": "2026-12-01T00:00:00Z",
                  "settle": "2026-12-02T00:00:00Z", "blend": 0.6, "price": 0.5, "ind": 0.62}],
          [{"ticker": "A", "close": "2026-12-01T00:00:00Z"}, {"ticker": "B", "close": "2026-12-01T00:00:00Z"}])
    usable, _ = load_observations(conn)
    from savehumanity.prob_audit import data_coverage
    cov = data_coverage(conn, usable)["by_category"]
    assert cov["(none)"]["status"] == "INSUFFICIENT"  # B has a usable prediction
    # Build a second category with resolved outcomes but no prediction.
    conn.execute("UPDATE market_resolutions SET category='Economics' WHERE ticker='A'")
    conn.execute("UPDATE market_resolutions SET category='NBA' WHERE ticker='B'")
    conn.commit()
    cov = data_coverage(conn, usable)["by_category"]
    assert cov["Economics"]["status"] == "NO_MODEL"
    assert cov["NBA"]["status"] == "INSUFFICIENT"

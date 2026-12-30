"""Tests for the trade<->position correlation audit + rugby/cricket models.

Session arena/6a0f7ee3 (claim #388). Offline only: in-memory SQLite and pure
arithmetic. The coverage registry itself lives in `savehumanity.sports_coverage`
(session 145520e3) — these tests assert this module *delegates* to it rather
than growing a second registry.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from savehumanity import db as dbmod  # noqa: E402
from savehumanity import position_audit__sh6a0f7ee3 as audit  # noqa: E402
from savehumanity import sports_coverage  # noqa: E402

EIGHT = ("NHL", "Soccer", "Tennis", "Golf", "MMA", "Cricket", "Boxing", "Rugby")


def test_no_second_registry():
    # The merged wave owns the registry; this module must not grow its own.
    assert not hasattr(audit, "SPORT_REGISTRY")
    assert set(audit.coverage_counts(dbmod.connect(":memory:"))) == set(EIGHT)
    assert set(sports_coverage.SPORTS_COVERAGE) == set(EIGHT)


def test_coverage_counts_read_the_merged_series_lists():
    conn = dbmod.connect(":memory:")
    for ticker, series in (("KXPGATOUR-X", "KXPGATOUR"), ("KXBOXING-Y", "KXBOXING"),
                           ("KXNHLGAME-Z", "KXNHLGAME")):
        conn.execute("INSERT INTO markets (ticker,event_ticker,series_ticker,title,"
                     "category,source,retrieved_at) VALUES (?,?,?,?,'Other',"
                     "'kalshi_demo',1700000000)",
                     (ticker, "E-" + series, series, "t"))
    conn.commit()
    counts = audit.coverage_counts(conn)
    assert counts["Golf"]["markets"] == 1
    assert counts["Boxing"]["markets"] == 1
    assert counts["NHL"]["markets"] == 1
    assert counts["MMA"]["markets"] == 0 and counts["MMA"]["two_sided_rate"] is None
    # Tiers come from the merged registry, not from a local copy.
    assert counts["NHL"]["tier"] == sports_coverage.SPORTS_COVERAGE["NHL"]["tier"]


def test_rugby_three_way_and_cricket_prior():
    r = audit.rugby_margin_3way(26.0, 26.0)
    assert r["p_home"] + r["p_draw"] + r["p_away"] == pytest.approx(1.0)
    assert r["p_home"] == pytest.approx(r["p_away"], abs=1e-9)
    assert 0.01 < r["p_draw"] < 0.10
    win = audit.rugby_margin_3way(35.0, 20.0)
    # 7.5-pt edge at SD 14, same /2 scaling as estimators.estimator_a.
    assert win["p_home"] > 0.65
    assert win["p_draw"] < r["p_draw"]
    assert audit.rugby_margin_3way(None, 20.0) is None
    assert audit.rugby_margin_3way(20.0, 20.0, sd_points=0) is None
    assert audit.cricket_margin_prob(140, 140) == pytest.approx(0.5)
    assert audit.cricket_margin_prob(200, 140) > 0.5
    assert audit.cricket_margin_prob(140, 200) < 0.5
    assert audit.cricket_margin_prob(140, 140, sd_runs=0) is None


# ---------------------------------------------------------------------------
# Integrity audit over the real schema.
# ---------------------------------------------------------------------------
@pytest.fixture()
def conn():
    c = dbmod.connect(":memory:")
    rows = [
        ("KXA-AAA", "EV-A", "KXA", "A wins", "NBA"),
        ("KXA-BBB", "EV-A", "KXA", "B wins", "NBA"),
        ("KXB-CCC", "EV-B", "KXB", "C wins", "NBA"),
        ("KXB-DDD", "EV-B", "KXB", "D wins", "NBA"),
        ("KXC-EEE", "EV-C", "KXC", "E wins", "NHL"),
        ("KXC-FFF", "EV-C", "KXC", "F wins", "NHL"),
    ]
    for ticker, event, series, title, cat in rows:
        c.execute("INSERT INTO markets (ticker,event_ticker,series_ticker,title,"
                  "category,league,yes_bid,yes_ask,yes_mid,last_price,"
                  "open_interest,volume,close_time,market_kind,source,"
                  "retrieved_at) VALUES (?,?,?,?,?,?,0.45,0.47,0.46,0.46,100,10,"
                  "?, 'fullgame','kalshi_demo',1700000000)",
                  (ticker, event, series, title, cat, cat,
                   "2020-01-01T00:00:00Z"))
    c.execute("INSERT INTO trades (id,signal_id,ticker,side,contracts,price_usd,"
              "units,strategy_id,category,status,source) VALUES "
              "(1,1,'KXA-AAA','yes',5,0.47,1.0,'S','NBA','resting','kalshi_demo'),"
              "(2,2,'KXB-CCC','yes',5,0.47,1.0,'S','NBA','resting','kalshi_demo'),"
              # both outcomes backed == true hedge
              "(3,3,'KXB-DDD','yes',5,0.47,1.0,'S','NBA','resting','kalshi_demo'),"
              "(4,4,'KXC-EEE','yes',5,0.47,1.0,'S','NHL','resting','kalshi_demo'),"
              "(5,5,'KXC-EEE','yes',5,0.47,1.0,'S','NHL','resting','kalshi_demo'),"
              # hangs off a REJECT signal (market exists) -> SIGNAL_MISMATCH
              "(6,7,'KXA-BBB','no',5,0.53,1.0,'S','NBA','resting','kalshi_demo'),"
              # no stored market row -> ORPHAN
              "(7,8,'KXZ-ZZZ','yes',5,0.47,1.0,'S','NBA','resting','kalshi_demo')")
    signals = [(1, "KXA-AAA", "yes", "BET"), (2, "KXB-CCC", "yes", "BET"),
               (3, "KXB-DDD", "yes", "BET"), (4, "KXC-EEE", "yes", "BET"),
               (5, "KXC-EEE", "yes", "BET"), (6, "KXQ-QQQ", "yes", "BET"),
               (7, "KXA-BBB", "no", "REJECT"), (8, "KXZ-ZZZ", "yes", "BET")]
    for sid, ticker, side, decision in signals:
        c.execute("INSERT INTO signals (id,ts,game_id,ticker,strategy_id,side,"
                  "model_prob,market_prob,price_usd,ev_per_contract,units,"
                  "decision,created_at) VALUES (?,1700000000,NULL,?,'S',?,0.6,"
                  "0.45,0.47,0.1,1.0,?,1700000000)",
                  (sid, ticker, side, decision))
    c.commit()
    return c


def test_audit_flags_orphan_mismatch_hedge_duplicate_stale(conn):
    rep = audit.audit_trade_position_integrity(conn, now_ts=1798700000.0)
    codes = [f["code"] for f in rep["findings"]]
    assert "SIGNAL_MISMATCH" in codes
    assert "ORPHAN_TRADE" in codes
    assert "HEDGE_PAIR" in codes
    assert "DUPLICATE_EXPOSURE" in codes
    assert "STALE_OPEN_TRADE" in codes
    assert rep["open_trades"] == 7
    levels = rep["finding_counts_by_level"]
    assert levels.get("ERROR", 0) >= 3  # mismatch + orphan + true hedge
    hedge = [f for f in rep["findings"] if f["code"] == "HEDGE_PAIR"][0]
    assert hedge["event_ticker"] == "EV-B"


def test_audit_clean_db_has_no_errors(conn):
    conn.execute("DELETE FROM trades")
    conn.commit()
    rep = audit.audit_trade_position_integrity(conn, now_ts=1798700000.0)
    assert [f for f in rep["findings"] if f["level"] == "ERROR"] == []
    assert rep["trades_total"] == 0


def test_read_only_audit_does_not_write(tmp_path):
    path = tmp_path / "ro.db"
    c = dbmod.connect(path)
    c.execute("INSERT INTO markets (ticker,event_ticker,series_ticker,title,"
              "category,source,retrieved_at) VALUES ('KXPGATOUR-X','E','KXPGATOUR',"
              "'Masters: A wins','Golf','kalshi_demo',1700000000)")
    c.commit()
    before = c.execute("SELECT count(*) FROM markets").fetchone()[0]
    counts = audit.coverage_counts(c)
    rep = audit.audit_trade_position_integrity(c)
    assert counts["Golf"]["markets"] == 1
    assert rep["trades_total"] == 0
    assert c.execute("SELECT count(*) FROM markets").fetchone()[0] == before
    c.close()

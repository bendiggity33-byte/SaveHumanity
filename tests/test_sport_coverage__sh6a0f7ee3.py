"""Tests for the 8-sport coverage registry, models, and read-only audits.

Session arena/6a0f7ee3 (claim #388). All tests are pure/offline: registry
evidence, model arithmetic, categorization, and in-memory SQLite audits.
"""
import json
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from savehumanity import db as dbmod  # noqa: E402
from savehumanity.config import Config  # noqa: E402
from savehumanity import sport_coverage__sh6a0f7ee3 as cov  # noqa: E402

EIGHT = ("NHL", "Soccer", "Tennis", "Golf", "MMA", "Cricket", "Boxing", "Rugby")


def test_registry_covers_all_eight_sports():
    assert set(cov.SPORT_REGISTRY) == set(EIGHT)
    for sport, reg in cov.SPORT_REGISTRY.items():
        assert reg["category"] == sport
        assert reg["status"] in ("research_only", "ingest_wired", "model_ready")
        assert reg["betting_gate"], f"{sport} must document its betting gate"
        assert reg["kalshi_evidence"], f"{sport} must cite title evidence"


def test_no_sport_is_betting_enabled_yet():
    # Freeze rule: new sports stay out of the emitting strategies until a
    # sport-specific frozen spec exists (SH-STRAT-007+).
    assert all(reg["status"] != "live" for reg in cov.SPORT_REGISTRY.values())
    assert all("frozen" in reg["betting_gate"] for reg in cov.SPORT_REGISTRY.values())


def test_mma_has_no_invented_series():
    # KXPREMMATCH is Premiership Rugby; MMA has no evidenced series.
    assert cov.SPORT_REGISTRY["MMA"]["kalshi_series"] == []
    assert "KXPREMMATCH" in cov.SPORT_REGISTRY["Rugby"]["kalshi_series"]
    assert "KXPREMMATCH" not in cov.SPORT_REGISTRY["MMA"]["kalshi_series"]


def test_nonbinary_sports_are_not_slate_compatible():
    # The slate requires exactly two legs; soccer (TIE), golf (field),
    # cricket and rugby (draws) must never be priced by it.
    assert set(cov.NONBINARY_STRUCTURES).isdisjoint(cov.BINARY_SLATE_COMPATIBLE)
    assert "Soccer" in cov.NONBINARY_STRUCTURES
    assert "NHL" in cov.BINARY_SLATE_COMPATIBLE


def test_slate_registry_untouched_by_this_session():
    from savehumanity import market_slate
    assert set(market_slate.GAME_SERIES_LEAGUE.values()) == {
        "NBA", "NFL", "NCAA Football", "NCAA Men's Basketball",
        "NCAA Women's Basketball"}
    # No new sport may be priced by the binary slate until a frozen spec.
    assert "NHL" not in market_slate.GAME_SERIES_LEAGUE.values()


def test_series_wiring_is_additive_and_consistent():
    from savehumanity import kalshi_markets, sports_data, collectors, estimators
    assert "KXNHLGAME" in kalshi_markets.SPORTS_FULLGAME_SERIES
    assert kalshi_markets.LEAGUE_PREFIXES["KXNHL"] == "NHL"
    assert sports_data.ESPN_TIERB_LEAGUES["NHL"] == "NHL"
    assert collectors.SPORT_MAP["NHL"] == ("hockey", "nhl")
    # Old leagues keep their exact values (no regression).
    assert kalshi_markets.LEAGUE_PREFIXES["KXNBA"] == "NBA"
    assert collectors.SPORT_MAP["NBA"] == ("basketball", "nba")
    assert estimators.MARGIN_SD["NBA"] == 12.0
    assert estimators.PYTH_EXPONENT["NFL"] == 2.37
    # New priors exist for the sports the margin model actually fits.
    assert estimators.MARGIN_SD["NHL"] > 0 and estimators.MARGIN_SD["Rugby"] > 0
    for unsupported in ("Soccer", "Cricket", "Tennis", "Golf", "MMA", "Boxing"):
        assert unsupported not in estimators.MARGIN_SD


def test_categorize_new_sports_and_no_regression():
    from savehumanity.cycle__sh9531e0ea import categorize
    cfg = Config()
    assert categorize("KXPGATOUR-MAST27-BKOE", cfg) == "Golf"
    assert categorize("KXPREMMATCH-26DEC28NOAHAR-NOR", cfg) == "Rugby"
    assert categorize("KXBOXING-26DEC28IOAGAB-IOA", cfg) == "Boxing"
    assert categorize("KXWODIMATCH-26DEC28-UTTW", cfg) == "Cricket"
    assert categorize("KXSIXKINGSMATCH-26DEC28-ZVEDJO-ZVE", cfg) == "Tennis"
    assert categorize("KXNHLGAME-26DEC28NSHFLA-NSH", cfg) == "NHL"
    assert categorize("KXNBAGAME-26DEC28CLEBOS-CLE", cfg) == "NBA"
    assert categorize("KXDEMOFUT-26DEC2815", cfg) == "Perps/Futures"
    # MMA tokens exist only so a future ticker classifies; nothing invented.
    assert categorize("KXUFCFIGHT-26JAN01-AAA", cfg) == "MMA"


def test_soccer_poisson_sums_to_one_and_is_symmetric():
    p = cov.soccer_poisson(1.5, 1.5)
    assert p is not None
    assert p["p_home"] + p["p_draw"] + p["p_away"] == pytest.approx(1.0)
    assert p["p_home"] == pytest.approx(p["p_away"], abs=1e-9)
    assert 0.15 < p["p_draw"] < 0.35  # plausible draw mass at 1.5 vs 1.5
    strong = cov.soccer_poisson(3.0, 0.6)
    assert strong["p_home"] > strong["p_draw"] > 0 and strong["p_home"] > 0.8
    assert cov.soccer_poisson(None, 1.0) is None
    assert cov.soccer_poisson(-1.0, 1.0) is None


def test_nhl_margin_prob_monotone_and_neutral_hca():
    p_even = cov.nhl_margin_prob(3.1, 3.1)
    assert p_even == pytest.approx(0.5)
    assert cov.nhl_margin_prob(3.6, 2.6) > 0.5
    assert cov.nhl_margin_prob(2.6, 3.6) < 0.5
    assert cov.nhl_margin_prob(3.1, 3.1, hca_goals=0.25) > 0.5  # home ice
    assert cov.nhl_margin_prob(None, 3.1) is None
    assert cov.nhl_margin_prob(3.1, 3.1, sd_goals=0.0) is None


def test_elo_and_softmax_behaviour():
    assert cov.elo_win_prob(1800, 1800) == pytest.approx(0.5)
    assert cov.elo_win_prob(2000, 1800) == pytest.approx(0.76, abs=0.01)
    assert cov.elo_win_prob(None, 1800) is None
    field = cov.field_softmax({"A": 10.0, "B": 9.0, "C": 8.0})
    assert sum(field.values()) == pytest.approx(1.0)
    assert field["A"] > field["B"] > field["C"]
    assert cov.field_softmax({}) is None
    assert cov.field_softmax({"A": float("nan")}) is None


def test_rugby_three_way_and_cricket_prior():
    r = cov.rugby_margin_3way(26.0, 26.0)
    assert r["p_home"] + r["p_draw"] + r["p_away"] == pytest.approx(1.0)
    assert r["p_home"] == pytest.approx(r["p_away"], abs=1e-9)
    assert 0.01 < r["p_draw"] < 0.10
    win = cov.rugby_margin_3way(35.0, 20.0)
    assert win["p_home"] > 0.65  # 7.5-pt edge at SD 14 (same /2 scaling as estimator_a)
    assert cov.rugby_margin_3way(None, 20.0) is None
    assert cov.cricket_margin_prob(140, 140) == pytest.approx(0.5)
    assert cov.cricket_margin_prob(200, 140) > 0.5
    assert cov.cricket_margin_prob(140, 200) < 0.5
    assert cov.cricket_margin_prob(140, 140, sd_runs=0) is None


# ---------------------------------------------------------------------------
# Audits: in-memory DB with the real schema.
# ---------------------------------------------------------------------------
@pytest.fixture()
def conn():
    c = dbmod.connect(":memory:")
    rows = [
        # event A: two-leg binary pair, clean single trade
        ("KXA-AAA", "EV-A", "KXA", "A wins", "NBA", "NBA"),
        ("KXA-BBB", "EV-A", "KXA", "B wins", "NBA", "NBA"),
        # event B: hedge (YES on one leg, NO on the other = same team)
        ("KXB-CCC", "EV-B", "KXB", "C wins", "NBA", "NBA"),
        ("KXB-DDD", "EV-B", "KXB", "D wins", "NBA", "NBA"),
        # event C: same-direction duplicate, stale close
        ("KXC-EEE", "EV-C", "KXC", "E wins", "NHL", "NHL"),
        ("KXC-FFF", "EV-C", "KXC", "F wins", "NHL", "NHL"),
    ]
    for ticker, event, series, title, cat, league in rows:
        c.execute("INSERT INTO markets (ticker,event_ticker,series_ticker,title,"
                  "category,league,yes_bid,yes_ask,yes_mid,last_price,"
                  "open_interest,volume,close_time,market_kind,source,"
                  "retrieved_at) VALUES (?,?,?,?,?,?,0.45,0.47,0.46,0.46,100,10,"
                  "?, 'fullgame','kalshi_demo',1700000000)",
                  (ticker, event, series, title, cat, league,
                   "2020-01-01T00:00:00Z"))
    c.execute("INSERT INTO trades (id,signal_id,ticker,side,contracts,price_usd,"
              "units,strategy_id,category,status,source) VALUES "
              "(1,1,'KXA-AAA','yes',5,0.47,1.0,'S','NBA','resting','kalshi_demo'),"
              "(2,2,'KXB-CCC','yes',5,0.47,1.0,'S','NBA','resting','kalshi_demo'),"
              # both outcomes backed = true hedge (YES-BBB + YES-CCC)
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
    rep = cov.audit_trade_position_integrity(conn, now_ts=1798700000.0)
    codes = [f["code"] for f in rep["findings"]]
    assert "SIGNAL_MISMATCH" in codes            # trade 6 hangs off a REJECT
    assert "ORPHAN_TRADE" in codes               # trade 7 has no market row
    assert "HEDGE_PAIR" in codes                 # EV-B: YES-CCC + NO-DDD
    assert "DUPLICATE_EXPOSURE" in codes         # EV-C: two YES-EEE
    assert "STALE_OPEN_TRADE" in codes           # close_time 2020, still open
    assert rep["open_trades"] == 7
    levels = rep["finding_counts_by_level"]
    assert levels.get("ERROR", 0) >= 3  # mismatch + orphan + true hedge
    hedge = [f for f in rep["findings"] if f["code"] == "HEDGE_PAIR"][0]
    assert hedge["event_ticker"] == "EV-B"


def test_audit_clean_db_has_no_errors(conn):
    conn.execute("DELETE FROM trades")
    conn.commit()
    rep = cov.audit_trade_position_integrity(conn, now_ts=1798700000.0)
    assert [f for f in rep["findings"] if f["level"] == "ERROR"] == []
    assert rep["trades_total"] == 0


def test_audit_coverage_reports_zeros_not_errors(conn):
    rep = cov.audit_coverage(conn)
    assert set(rep) == set(EIGHT)
    assert rep["NHL"]["markets"] == 2
    assert rep["MMA"]["markets"] == 0 and rep["MMA"]["two_sided_rate"] is None
    assert rep["Soccer"]["resolutions"] == 0
    assert rep["Golf"]["betting_gate"]


def test_read_only_audit_does_not_write(tmp_path):
    path = tmp_path / "ro.db"
    c = dbmod.connect(path)
    c.execute("INSERT INTO markets (ticker,event_ticker,title,category,source,"
              "retrieved_at) VALUES ('KXPGATOUR-X','E','Masters: A wins','Golf',"
              "'kalshi_demo',1700000000)")
    c.commit()
    before = c.execute("SELECT count(*) FROM markets").fetchone()[0]
    rep = cov.audit_coverage(c)
    assert rep["Golf"]["markets"] == 1
    assert c.execute("SELECT count(*) FROM markets").fetchone()[0] == before
    c.close()

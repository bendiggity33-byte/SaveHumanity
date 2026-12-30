"""Tests for the rules-aware position audit (session shd62c3eb3).

Fixtures are synthetic temp DBs. Key regressions vs PR #394's
position_audit: same-direction complements must NOT be called hedges,
and a same-ticker YES+NO pair MUST be caught as opposing exposure.
"""
import sqlite3


from savehumanity.rules_aware_position_audit__shd62c3eb3 import (
    audit_trades_positions, can_open_exposure, classify_trade,
    coverage_audit, event_universe, payoff_set, relate_payoffs)


def _db(tmp_path):
    conn = sqlite3.connect(str(tmp_path / "t.db"))
    conn.row_factory = sqlite3.Row
    conn.executescript(
        """
        CREATE TABLE markets(ticker TEXT PRIMARY KEY,event_ticker TEXT,
          series_ticker TEXT,title TEXT,category TEXT,league TEXT,
          side_team TEXT,market_kind TEXT);
        CREATE TABLE signals(id INTEGER PRIMARY KEY,ticker TEXT,side TEXT,
          decision TEXT,strategy_id TEXT);
        CREATE TABLE trades(id INTEGER PRIMARY KEY,signal_id INTEGER,
          ticker TEXT,side TEXT,status TEXT,contracts REAL,price_usd REAL,
          strategy_id TEXT,source TEXT,kalshi_order_id TEXT,placed_at REAL,
          client_order_id TEXT);
        CREATE TABLE games(game_id TEXT,league TEXT);
        CREATE TABLE team_stats(league TEXT,team TEXT);
        CREATE TABLE resolutions(ticker TEXT);
        """)
    return conn


def _mkt(conn, ticker, event, side_team, series="KXNBAGAME", title=None):
    conn.execute("INSERT INTO markets VALUES(?,?,?,?,?,?,?,?)",
                 (ticker, event, series, title or f"{side_team} wins",
                  "NBA", "NBA", side_team, "moneyline"))


def _pair(conn, event="EV1", a="MIA", b="DAL", series="KXNBAGAME"):
    _mkt(conn, f"{series}-{event}-{a}", event, a, series)
    _mkt(conn, f"{series}-{event}-{b}", event, b, series)


def _sig(conn, sid, ticker, side="yes", decision="BET"):
    conn.execute("INSERT INTO signals VALUES(?,?,?,?,?)",
                 (sid, ticker, side, decision, "S1"))


def _trade(conn, tid, ticker, side, sid, status="executed", source="kalshi_demo"):
    conn.execute("INSERT INTO trades VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                 (tid, sid, ticker, side, status, 10, 0.40, "S1", source,
                  f"OID-{tid}", 1.0, f"COID-{tid}"))


def _relations(report, event="EV1"):
    ev = next(e for e in report["events"] if e["event_ticker"] == event)
    return [p["relation"] for p in ev["pair_relations"]]


# --- payoff algebra -------------------------------------------------------

def test_binary_same_direction_complements_are_not_hedges(tmp_path):
    """YES-MIA + NO-DAL pay on the same outcome: stack, not hedge."""
    conn = _db(tmp_path); _pair(conn)
    _sig(conn, 1, "KXNBAGAME-EV1-MIA"); _sig(conn, 2, "KXNBAGAME-EV1-DAL", side="no")
    _trade(conn, 12, "KXNBAGAME-EV1-MIA", "yes", 1)
    _trade(conn, 18, "KXNBAGAME-EV1-DAL", "no", 2)
    rep = audit_trades_positions(conn)
    assert _relations(rep) == ["SAME_DIRECTION"]
    assert rep["pair_relation_counts"]["OPPOSING_EXPOSURE"] == 0


def test_binary_opposing_legs_are_hedge_exposure(tmp_path):
    """YES-LAC + YES-IND (the #389 LACIND shape) is disjoint payoff."""
    conn = _db(tmp_path); _pair(conn, a="LAC", b="IND")
    _sig(conn, 1, "KXNBAGAME-EV1-LAC"); _sig(conn, 2, "KXNBAGAME-EV1-IND")
    _trade(conn, 14, "KXNBAGAME-EV1-LAC", "yes", 1)
    _trade(conn, 29, "KXNBAGAME-EV1-IND", "yes", 2)
    rep = audit_trades_positions(conn)
    assert _relations(rep) == ["OPPOSING_EXPOSURE"]
    assert rep["critical_findings"] is True
    assert rep["hedge_orders_emitted"] == 0


def test_same_ticker_yes_no_pair_caught(tmp_path):
    """PR #394 audit misses this (single ticker); payoff algebra catches it."""
    conn = _db(tmp_path); _pair(conn)
    _sig(conn, 1, "KXNBAGAME-EV1-MIA"); _sig(conn, 2, "KXNBAGAME-EV1-MIA", side="no")
    _trade(conn, 1, "KXNBAGAME-EV1-MIA", "yes", 1)
    _trade(conn, 2, "KXNBAGAME-EV1-MIA", "no", 2)
    assert _relations(audit_trades_positions(conn)) == ["OPPOSING_EXPOSURE"]


def test_soccer_three_way_structure_and_partial_overlap(tmp_path):
    """Soccer: YES-Home {H} vs NO-Away {H,D} overlap partially (not identical,
    not disjoint) — must not be flattened into binary YES/NO logic."""
    conn = _db(tmp_path)
    ev = "KXEPLGAME-26DEC28ARSLIV"
    _mkt(conn, f"{ev}-ARS", ev, "Arsenal", "KXEPLGAME")
    _mkt(conn, f"{ev}-LIV", ev, "Liverpool", "KXEPLGAME")
    _mkt(conn, f"{ev}-TIE", ev, "Draw", "KXEPLGAME", title="Tie is the result")
    uni = event_universe(conn, ev)
    assert uni["structure"] == "THREE_WAY_DRAW"
    assert set(uni["outcomes"]) == {"Arsenal", "Liverpool", "DRAW"}
    mkts = {r["ticker"]: dict(r) for r in conn.execute("SELECT * FROM markets")}
    p_yes_home = payoff_set(uni, mkts[f"{ev}-ARS"], "yes")
    p_no_away = payoff_set(uni, mkts[f"{ev}-LIV"], "no")
    p_yes_draw = payoff_set(uni, mkts[f"{ev}-TIE"], "yes")
    assert p_yes_home == {"ARSENAL"}
    assert p_no_away == {"ARSENAL", "DRAW"}
    assert relate_payoffs(p_yes_home, p_no_away) == "PARTIAL_OVERLAP_REVIEW"
    assert relate_payoffs(p_yes_home, p_yes_draw) == "OPPOSING_EXPOSURE"
    assert relate_payoffs(p_yes_draw, payoff_set(uni, mkts[f"{ev}-TIE"], "no")) == "OPPOSING_EXPOSURE"


def test_golf_field_outcomes_disjoint(tmp_path):
    conn = _db(tmp_path)
    ev = "KXPGATOUR-MAST27"
    for code, name in (("BKOE", "Brooks Koepka"), ("RSM", "Rory McIlroy"),
                       ("TFL", "Tiger Woods"), ("XSC", "X Schauffele")):
        _mkt(conn, f"{ev}-{code}", ev, name, "KXPGATOUR",
             title=f"Masters Tournament: {name} wins")
    uni = event_universe(conn, ev)
    assert uni["structure"] == "MULTI_OUTCOME_FIELD"
    mkts = {r["ticker"]: dict(r) for r in conn.execute("SELECT * FROM markets")}
    a = payoff_set(uni, mkts[f"{ev}-BKOE"], "yes")
    b = payoff_set(uni, mkts[f"{ev}-RSM"], "yes")
    assert relate_payoffs(a, b) == "OPPOSING_EXPOSURE"


def test_unknown_leg_fails_closed(tmp_path):
    """A leg with no namable outcome poisons the universe (fail closed)."""
    conn = _db(tmp_path)
    _mkt(conn, "KXZZZ-EV-X1", "KXZZZ-EV", "Alpha", "KXZZZ")
    conn.execute("INSERT INTO markets VALUES(?,?,?,?,?,?,?,?)",
                 ("KXZZZ-EV-X2", "KXZZZ-EV", "KXZZZ", "???", "Other", None, None, None))
    uni = event_universe(conn, "KXZZZ-EV")
    assert uni["structure"].startswith("UNRESOLVED")
    assert can_open_exposure(conn, "KXZZZ-EV-X1", "yes")["can_open"] is False


def test_single_leg_event_unresolved(tmp_path):
    conn = _db(tmp_path)
    _mkt(conn, "KXNBAGAME-EV1-MIA", "EV1", "MIA")
    assert event_universe(conn, "EV1")["structure"] == "UNRESOLVED_INCOMPLETE_EVENT"


# --- signal correlation -----------------------------------------------------

def test_reject_linked_and_side_flip_flagged(tmp_path):
    """The #389 defect shape: trade off a REJECT signal, side flipped."""
    sig = {"id": 320, "ticker": "KXNBAGAME-26DEC29LACIND-LAC", "side": "yes",
           "decision": "REJECT", "strategy_id": "SH-9531E0EA-integrated-cycle-v1"}
    trade = {"id": 30, "ticker": "KXNBAGAME-26DEC29LACIND-LAC", "side": "no",
             "status": "resting", "strategy_id": sig["strategy_id"],
             "signal_id": 320, "source": "kalshi_demo",
             "kalshi_order_id": "OID30", "placed_at": 1.0}
    out = classify_trade(trade, sig)
    assert out["correlating"] is False
    assert "REJECT_LINKED" in out["flags"] and "SIDE_FLIP" in out["flags"]


def test_correlating_requires_bet_matching_signal(tmp_path):
    conn = _db(tmp_path); _pair(conn)
    _sig(conn, 1, "KXNBAGAME-EV1-MIA")
    _trade(conn, 1, "KXNBAGAME-EV1-MIA", "yes", 1)
    rep = audit_trades_positions(conn)
    assert rep["trades"][0]["correlating"] is True
    assert rep["critical_findings"] is False
    assert can_open_exposure(conn, "KXNBAGAME-EV1-DAL", "yes")["can_open"] is False


def test_no_signal_and_unsent_flagged(tmp_path):
    conn = _db(tmp_path); _pair(conn)
    _trade(conn, 9, "KXNBAGAME-EV1-MIA", "yes", 999)
    conn.execute("UPDATE trades SET kalshi_order_id=NULL,status='placed_local',placed_at=NULL WHERE id=9")
    rep = audit_trades_positions(conn)
    flags = rep["trades"][0]["flags"]
    assert "NO_SIGNAL" in flags and "UNSENT_ORDER" in flags


def test_can_open_clean_event(tmp_path):
    conn = _db(tmp_path); _pair(conn)
    out = can_open_exposure(conn, "KXNBAGAME-EV1-MIA", "yes")
    assert out["can_open"] is True and out["structure"] == "BINARY_PAIR"


def test_can_open_unknown_ticker_fails_closed(tmp_path):
    conn = _db(tmp_path)
    assert can_open_exposure(conn, "KXNOPE-XXX", "yes")["can_open"] is False


# --- coverage ---------------------------------------------------------------

def test_coverage_statuses(tmp_path):
    conn = _db(tmp_path)
    _mkt(conn, "KXNHLGAME-26DEC28BOSNYR-BOS", "E1", "BOS", "KXNHLGAME")
    conn.execute("UPDATE markets SET category='NHL' WHERE ticker LIKE 'KXNHL%'")
    cov = coverage_audit(conn)
    assert cov["NHL"]["markets"] == 1
    assert cov["NHL"]["status"] == "MARKETS_ONLY_NO_MODEL_INPUTS"
    assert cov["MMA"]["status"] == "NO_EVIDENCED_MARKETS"
    assert cov["Rugby"]["status"] == "NO_EVIDENCED_MARKETS"


def test_audit_is_read_only(tmp_path):
    conn = _db(tmp_path); _pair(conn)
    _trade(conn, 1, "KXNBAGAME-EV1-MIA", "yes", 999)
    before = conn.execute("SELECT count(*) FROM trades").fetchone()[0]
    audit_trades_positions(conn); coverage_audit(conn)
    after = conn.execute("SELECT count(*) FROM trades").fetchone()[0]
    assert before == after == 1

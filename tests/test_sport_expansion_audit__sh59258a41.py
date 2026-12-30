"""8-sport expansion audit (session sh59258a41, claim #398).

Read-only audit lane complementing #376/#377/#385/#386/#387/#388 and
PRs #390-#394: coverage + Other-leakage, RULES-AWARE trades<->positions
correlation (binary equivalence only for verified 2-leg events; 3-way
TIE payoff sets; UNKNOWN_DIRECTION fail-closed), calibration baseline.
No network, no credentials, temp DBs only; the audit itself must never
place/cancel/hedge an order (policy counters pinned at 0).
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from savehumanity import db as dbmod
from savehumanity.config import Config, categorize_series
from savehumanity.category_gates import GEO_BLOCKED_CATEGORIES
from savehumanity.sport_expansion_audit__sh59258a41 import (
    TARGET_SPORTS,
    calibration_audit,
    coverage_audit,
    payoff_set,
    position_audit,
    sport_registry,
)

CFG = Config()


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def _market(conn, ticker, event, series, title="X wins", category="NBA",
            yes_mid=0.5):
    conn.execute(
        "INSERT OR REPLACE INTO markets(ticker,event_ticker,series_ticker,title,"
        "category,yes_mid) VALUES(?,?,?,?,?,?)",
        (ticker, event, series, title, category, yes_mid))


def _signal(conn, ticker, side="yes", decision="BET", game_id="G1"):
    cur = conn.execute(
        "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,"
        "market_prob,price_usd,ev_per_contract,units,decision,decision_reason,"
        "created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (1.0, game_id, ticker, "SH-TEST", side, 0.7, 0.5, 0.5, 0.1, 1,
         decision, "test", 1.0))
    conn.commit()
    return cur.lastrowid


def _trade(conn, signal_id, ticker, side="yes", status="executed",
           order_id="ord-1", units=1.0):
    cur = conn.execute(
        "INSERT INTO trades(signal_id,client_order_id,ticker,side,contracts,"
        "price_usd,units,strategy_id,category,league,status,kalshi_order_id) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
        (signal_id, f"coid-{signal_id}-{ticker}-{side}-{status}-{order_id}",
         ticker, side, 10, 0.5, units, "SH-TEST", "NBA", "NBA", status, order_id))
    conn.commit()
    return cur.lastrowid


@pytest.fixture()
def conn():
    c = dbmod.connect(":memory:")
    yield c
    c.close()


def _binary_event(conn, event="KXNBAGAME-26DEC29LACIND", cat="NBA",
                  series="KXNBAGAME"):
    _market(conn, f"{event}-LAC", event, series, "LA Clippers wins", cat)
    _market(conn, f"{event}-IND", event, series, "Indiana wins", cat)
    conn.commit()


def _codes(report):
    return [f["code"] for f in report["findings"]]


# ---------------------------------------------------------------------------
# registry + config wave
# ---------------------------------------------------------------------------

def test_registry_covers_eight_sports_with_evidence_honesty():
    reg = sport_registry()
    assert set(reg) == {"NHL", "Soccer", "Tennis", "Golf", "MMA",
                        "Cricket", "Boxing", "Rugby"}
    assert reg["MMA"]["evidenced_series"] == ()  # no ticker invented
    assert reg["Soccer"]["structure"] == "three_way_draw"
    assert reg["NHL"]["legs_per_event"] == 2
    assert reg["Golf"]["structure"] == "multi_field_outright"


def test_sixth_wave_series_mappings_title_evidenced():
    assert categorize_series("KXPGATOUR", CFG) == "Golf"
    assert categorize_series("KXPGATOUR-MAST27-BKOE", CFG) == "Golf"
    assert categorize_series("KXPREMMATCH-26DEC281200NORHAR-NOR", CFG) == "Rugby"
    assert categorize_series("KXBOXING-26DEC31KIRAVARGAS-VARGAS", CFG) == "Boxing"
    assert categorize_series("KXSIXKINGSMATCH-26DEC28ZVEDJO-ZVE", CFG) == "Tennis"
    assert categorize_series("KXWODIMATCH-26DEC282230UTTWCHHW-UTTW", CFG) == "Cricket"
    assert categorize_series("KXSERIECGAME-27JAN03ACLOSP-TIE", CFG) == "Soccer"


def test_frozen_guards_survive_new_wave():
    assert categorize_series("KXGOLD", CFG) == "Commodities"
    assert categorize_series("KXGOLD-26DEC31", CFG) == "Commodities"
    assert categorize_series("KXQUICKSETTLE-ANYTHING", CFG) == "Other"
    assert categorize_series("KXWT20", CFG) == "Cricket"
    assert categorize_series("KXT20MATCH", CFG) == "Cricket"


def test_token_heuristics_whole_segment_only():
    assert categorize_series("EVENT-UFC-FIGHT1", CFG) == "MMA"
    assert categorize_series("EVENT-MMA-CARD", CFG) == "MMA"
    assert categorize_series("EVENT-BOXING-BOUT", CFG) == "Boxing"
    assert categorize_series("EVENT-RUGBY-MATCH", CFG) == "Rugby"
    assert categorize_series("EVENT-GOLF-TOUR", CFG) == "Golf"
    assert categorize_series("EVENT-PGA-TOUR", CFG) == "Golf"
    assert categorize_series("EVENT-ATP-FINAL", CFG) == "Tennis"
    assert categorize_series("EVENT-WTA-FINAL", CFG) == "Tennis"
    assert categorize_series("EVENT-NHL-GAME", CFG) == "NHL"
    assert categorize_series("EVENT-SOCCER-MATCH", CFG) == "Soccer"
    assert categorize_series("EVENT-CRICKET-T20", CFG) == "Cricket"
    # Series-glued tokens deliberately do NOT match (no guessed series):
    assert categorize_series("KXUFCMATCH-26DEC31", CFG) == "Other"


def test_new_labels_geo_blocked_fail_closed():
    for cat in ("Golf", "MMA", "Boxing", "Rugby",
                "NHL", "Soccer", "Tennis", "Cricket"):
        assert cat in GEO_BLOCKED_CATEGORIES


# ---------------------------------------------------------------------------
# payoff sets (rules-aware)
# ---------------------------------------------------------------------------

BIN = ["EV-A", "EV-B"]
TRI = ["EV-A", "EV-B", "EV-TIE"]


def test_payoff_binary_pair_equivalence():
    assert payoff_set("EV-A", "yes", BIN) == frozenset({"A"})
    assert payoff_set("EV-A", "no", BIN) == frozenset({"B"})
    assert payoff_set("EV-B", "no", BIN) == frozenset({"A"})


def test_payoff_three_way_draw_sets():
    assert payoff_set("EV-A", "yes", TRI) == frozenset({"A"})
    assert payoff_set("EV-A", "no", TRI) == frozenset({"B", "TIE"})
    assert payoff_set("EV-TIE", "yes", TRI) == frozenset({"TIE"})
    assert payoff_set("EV-TIE", "no", TRI) == frozenset({"A", "B"})


def test_payoff_unknown_when_structure_unproven():
    assert payoff_set("EV-A", "yes", ["EV-A"]) is None            # 1 leg only
    assert payoff_set("EV-A", "yes", BIN + ["EV-C", "EV-D"]) is None  # ladder
    assert payoff_set("EV-A", "yes", BIN, draw_capable=True) is None
    assert payoff_set("EV-Z", "yes", BIN) is None                  # not in event
    assert payoff_set("EV-A", "up", BIN) is None                   # bad side


# ---------------------------------------------------------------------------
# coverage audit
# ---------------------------------------------------------------------------

def test_coverage_other_leakage_and_statuses(conn):
    _market(conn, "KXBOXING-26DEC31KIRAVARGAS-VARGAS",
            "KXBOXING-26DEC31KIRAVARGAS", "KXBOXING", "Jean Carlos Vargas wins",
            category="Other")
    _market(conn, "KXPGATOUR-MAST27-BKOE", "KXPGATOUR-MAST27", "KXPGATOUR",
            "Masters Tournament: Brooks Koepka wins", category="Other")
    _market(conn, "KXNHLGAME-27JAN01BOSCHI-BOS", "KXNHLGAME-27JAN01BOSCHI",
            "KXNHLGAME", "Boston wins", category="NHL")
    conn.commit()
    cov = coverage_audit(conn, CFG)
    assert cov["sports"]["Boxing"]["status"] == "MARKETS_ONLY_NO_MODEL_INPUTS"
    assert cov["sports"]["Boxing"]["markets"] == 1
    assert cov["sports"]["Golf"]["markets"] == 1
    assert cov["sports"]["NHL"]["markets"] == 1
    assert cov["sports"]["MMA"]["status"] == "NO_EVIDENCED_MARKETS"
    assert cov["sports"]["MMA"]["markets"] == 0
    leaked = {row["series"]: row for row in cov["leakage"]}
    assert leaked["KXBOXING"]["categorized_as"] == "Boxing"
    assert leaked["KXPGATOUR"]["categorized_as"] == "Golf"
    assert "KXNHLGAME" not in leaked  # stored label already correct


def test_coverage_matching_category_not_leaked_and_games_counted(conn):
    conn.execute(
        "INSERT INTO games(game_id,league,date,away_team,home_team,status) "
        "VALUES('G-NHL-1','NHL','2026-12-30','A','B','scheduled')")
    conn.commit()
    cov = coverage_audit(conn, CFG)
    assert cov["sports"]["NHL"]["games"] == 1


# ---------------------------------------------------------------------------
# position audit: correlation to signals
# ---------------------------------------------------------------------------

def test_audit_clean_bet_correlated_trade(conn):
    _binary_event(conn)
    sid = _signal(conn, "KXNBAGAME-26DEC29LACIND-LAC", "yes", "BET")
    _trade(conn, sid, "KXNBAGAME-26DEC29LACIND-LAC", "yes", "executed")
    rep = position_audit(conn)
    assert rep["summary"]["errors"] == 0
    assert rep["summary"]["orphan_trades"] == 0
    assert rep["summary"]["hedge_orders_emitted"] == 0
    assert rep["summary"]["orders_placed"] == 0


def test_audit_orphan_and_reject_linked_and_flipped(conn):
    _binary_event(conn)
    t = "KXNBAGAME-26DEC29LACIND-LAC"
    sid_reject = _signal(conn, t, "yes", "REJECT")
    _trade(conn, sid_reject, t, "no", "resting", "ord-rej")  # REJECT + flipped
    _trade(conn, 99999, t, "yes", "executed", "ord-orphan")  # no signal row
    rep = position_audit(conn)
    codes = _codes(rep)
    assert "ORPHAN_TRADE_NO_SIGNAL" in codes
    assert "SIGNAL_NOT_BET" in codes
    assert "SIDE_FLIPPED" in codes
    assert rep["summary"]["errors"] >= 3


def test_audit_closed_reject_trade_is_warn_not_error(conn):
    _binary_event(conn)
    t = "KXNBAGAME-26DEC29LACIND-LAC"
    sid = _signal(conn, t, "yes", "REJECT")
    _trade(conn, sid, t, "yes", "closed", "ord-closed")
    rep = position_audit(conn)
    sig = [f for f in rep["findings"] if f["code"] == "SIGNAL_NOT_BET"]
    assert sig and sig[0]["level"] == "WARN"


# ---------------------------------------------------------------------------
# position audit: event exposure (the no-hedging directive)
# ---------------------------------------------------------------------------

def test_audit_binary_opposing_exposure_review_only(conn):
    """LACIND shape: YES-LAC executed (BET) + YES-IND & NO-LAC resting."""
    _binary_event(conn)
    ev = "KXNBAGAME-26DEC29LACIND"
    s14 = _signal(conn, f"{ev}-LAC", "yes", "BET")
    _trade(conn, s14, f"{ev}-LAC", "yes", "executed", "ord-14")
    s29 = _signal(conn, f"{ev}-IND", "yes", "REJECT")
    _trade(conn, s29, f"{ev}-IND", "yes", "resting", "ord-29")
    s30 = _signal(conn, f"{ev}-LAC", "yes", "REJECT")
    _trade(conn, s30, f"{ev}-LAC", "no", "resting", "ord-30")
    rep = position_audit(conn)
    opp = [f for f in rep["findings"] if f["code"] == "OPPOSING_EXPOSURE_REVIEW_ONLY"]
    assert opp, rep["findings"]
    assert all(f["level"] == "ERROR" for f in opp)
    assert rep["summary"]["opposing_exposure_events"] == 1
    assert rep["summary"]["hedge_orders_emitted"] == 0  # flagged, never hedged


def test_audit_binary_same_direction_stacking_is_duplicate_not_hedge(conn):
    """MIADAL shape: YES-MIA + NO-DAL are the SAME bet (binary event)."""
    _binary_event(conn, event="KXNBAGAME-26DEC29MIADAL")
    ev = "KXNBAGAME-26DEC29MIADAL"
    # relabel suffixes to MIA/DAL
    conn.execute("DELETE FROM markets")
    _market(conn, f"{ev}-MIA", ev, "KXNBAGAME", "Miami wins")
    _market(conn, f"{ev}-DAL", ev, "KXNBAGAME", "Dallas wins")
    conn.commit()
    s1 = _signal(conn, f"{ev}-MIA", "yes", "BET")
    _trade(conn, s1, f"{ev}-MIA", "yes", "executed", "ord-a")
    s2 = _signal(conn, f"{ev}-DAL", "yes", "BET")
    _trade(conn, s2, f"{ev}-DAL", "no", "resting", "ord-b")  # NO-DAL == YES-MIA
    rep = position_audit(conn)
    assert "DUPLICATE_EXPOSURE" in _codes(rep)
    assert "OPPOSING_EXPOSURE_REVIEW_ONLY" not in _codes(rep)


def test_audit_three_way_tie_semantics(conn):
    """Soccer 3-leg: YES-A vs YES-TIE disjoint (opposing); NO-A overlaps TIE."""
    ev = "KXSERIECGAME-27JAN03ACLOSP"
    _market(conn, f"{ev}-ACL", ev, "KXSERIECGAME", "Lumezzane wins", "Other")
    _market(conn, f"{ev}-OSP", ev, "KXSERIECGAME", "Ospitaletto wins", "Other")
    _market(conn, f"{ev}-TIE", ev, "KXSERIECGAME", "Tie is the result", "Other")
    conn.commit()
    s1 = _signal(conn, f"{ev}-ACL", "yes", "BET")
    _trade(conn, s1, f"{ev}-ACL", "yes", "executed", "ord-t1")
    s2 = _signal(conn, f"{ev}-TIE", "yes", "BET")
    _trade(conn, s2, f"{ev}-TIE", "yes", "resting", "ord-t2")
    rep = position_audit(conn)
    assert "OPPOSING_EXPOSURE_REVIEW_ONLY" in _codes(rep)
    # NO-A = {OSP,TIE} partially overlaps YES-TIE {TIE} subset -> no finding
    # for that pair beyond the opposing YES-A/YES-TIE pair; ensure no crash
    # and binary equivalence was NOT inferred across the draw.
    assert rep["summary"]["hedge_orders_emitted"] == 0


def test_audit_unknown_direction_when_leg_missing(conn):
    ev = "KXNBAGAME-26DEC29LACIND"
    _market(conn, f"{ev}-LAC", ev, "KXNBAGAME", "LA Clippers wins")  # IND missing
    conn.commit()
    s1 = _signal(conn, f"{ev}-LAC", "yes", "BET")
    _trade(conn, s1, f"{ev}-LAC", "yes", "executed", "ord-u1")
    s2 = _signal(conn, f"{ev}-LAC", "yes", "BET")
    _trade(conn, s2, f"{ev}-LAC", "yes", "resting", "ord-u2")
    rep = position_audit(conn)
    assert "UNKNOWN_DIRECTION" in _codes(rep)
    assert "OPPOSING_EXPOSURE_REVIEW_ONLY" not in _codes(rep)  # never inferred


def test_audit_missing_order_id_warns(conn):
    _binary_event(conn)
    t = "KXNBAGAME-26DEC29LACIND-LAC"
    sid = _signal(conn, t, "yes", "BET")
    _trade(conn, sid, t, "yes", "executed", order_id="")
    rep = position_audit(conn)
    assert "MISSING_ORDER_ID" in _codes(rep)


# ---------------------------------------------------------------------------
# calibration baseline
# ---------------------------------------------------------------------------

def test_calibration_brier_on_resolved_pairs(conn):
    _market(conn, "KXNHLGAME-X-BOS", "E1", "KXNHLGAME", "Boston wins", "NHL",
            yes_mid=0.8)
    _market(conn, "KXNHLGAME-X-CHI", "E1", "KXNHLGAME", "Chicago wins", "NHL",
            yes_mid=0.2)
    conn.execute("INSERT INTO market_resolutions(ticker,series_ticker,category,"
                 "result) VALUES('KXNHLGAME-X-BOS','KXNHLGAME','NHL','yes')")
    conn.execute("INSERT INTO market_resolutions(ticker,series_ticker,category,"
                 "result) VALUES('KXNHLGAME-X-CHI','KXNHLGAME','NHL','no')")
    conn.commit()
    cal = calibration_audit(conn)
    assert cal["NHL"]["resolutions"] == 2
    assert cal["NHL"]["usable_pairs"] == 2
    assert cal["NHL"]["brier"] == pytest.approx(0.04)  # (0.2^2 + 0.2^2)/2
    assert cal["Soccer"]["brier"] is None  # honest None, not invented


def test_calibration_no_mid_means_no_baseline(conn):
    _market(conn, "KXNHLAST-X-P1", "E2", "KXNHLAST", "Player prop", "NHL",
            yes_mid=None)
    conn.execute("INSERT INTO market_resolutions(ticker,series_ticker,category,"
                 "result) VALUES('KXNHLAST-X-P1','KXNHLAST','NHL','no')")
    conn.commit()
    cal = calibration_audit(conn)
    assert cal["NHL"]["usable_pairs"] == 0
    assert cal["NHL"]["brier"] is None and cal["NHL"]["logloss"] is None


# ---------------------------------------------------------------------------
# hard guarantees: read-only + no order path in this module
# ---------------------------------------------------------------------------

def test_module_has_no_order_path():
    src = (Path(__file__).resolve().parents[1]
           / "savehumanity" / "sport_expansion_audit__sh59258a41.py").read_text()
    for banned in ("place_order", "cancel_order", "KalshiClient(", "def hedge"):
        assert banned not in src, banned


def test_readonly_audit_leaves_db_bytes_unchanged(tmp_path):
    from savehumanity.sport_expansion_audit__sh59258a41 import full_audit
    db_path = tmp_path / "audit.db"
    c = dbmod.connect(db_path)
    _binary_event(c)
    sid = _signal(c, "KXNBAGAME-26DEC29LACIND-LAC", "yes", "BET")
    _trade(c, sid, "KXNBAGAME-26DEC29LACIND-LAC", "yes", "executed", "ord-ro")
    c.close()
    before = hashlib.sha256(db_path.read_bytes()).hexdigest()
    rep = full_audit(db_path)
    after = hashlib.sha256(db_path.read_bytes()).hexdigest()
    assert before == after
    assert rep["positions"]["summary"]["orders_placed"] == 0
    assert rep["positions"]["summary"]["hedge_orders_emitted"] == 0


def test_registry_sports_match_target_sports():
    assert set(TARGET_SPORTS) == {"NHL", "Soccer", "Tennis", "Golf", "MMA",
                                  "Cricket", "Boxing", "Rugby"}

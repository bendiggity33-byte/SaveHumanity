"""Payoff-set guard tests (session shf5ecea1c, claim #403).

Core semantics under test: binary YES-A ≡ NO-B is IDENTICAL only on a
complete 2-leg event; on a 3-way soccer event the same pair OVERLAPS;
a single stored golf leg is UNKNOWN (fail closed). No network, no keys,
temp DBs only.
"""
import hashlib

from savehumanity import db as dbmod
from savehumanity.event_direction_guard__shf5ecea1c import (
    DISJOINT, IDENTICAL, OVERLAPPING, UNKNOWN,
    audit_trades_positions, classify_pair, outcome_space, payoff_outcomes,
    placement_decision, signal_correlation,
)

NBA_EV = "KXNBAGAME-26DEC29LACIND"
NBA_LEGS = [f"{NBA_EV}-LAC", f"{NBA_EV}-IND"]
SOCCER_EV = "KXBUNDESLIGAGAME-27JAN01FCBBVB"
SOCCER_LEGS = [f"{SOCCER_EV}-FCB", f"{SOCCER_EV}-BVB", f"{SOCCER_EV}-TIE"]
GOLF_LEGS = ["KXPGATOUR-MAST27-BKOE"]


def pos(ticker, side):
    return {"ticker": ticker, "side": side}


# --- outcome space / payoff algebra -------------------------------------

def test_outcome_spaces():
    assert outcome_space(NBA_LEGS) == "BINARY"
    assert outcome_space(SOCCER_LEGS) == "THREE_WAY_WITH_TIE"
    assert outcome_space(GOLF_LEGS) == "SINGLE_LEG_UNKNOWN"
    assert outcome_space([]) == "UNKNOWN"
    assert outcome_space(NBA_LEGS + NBA_LEGS[:1]) == "UNKNOWN"  # dup leg
    assert outcome_space(SOCCER_LEGS + [f"{SOCCER_EV}-XXX"]) == "UNKNOWN"


def test_binary_equivalence_is_identical():
    assert payoff_outcomes(NBA_LEGS[0], "yes", NBA_LEGS) == frozenset({"LAC"})
    assert payoff_outcomes(NBA_LEGS[0], "no", NBA_LEGS) == frozenset({"IND"})
    assert classify_pair(pos(NBA_LEGS[0], "yes"), pos(NBA_LEGS[1], "no"),
                         NBA_LEGS) == IDENTICAL
    assert classify_pair(pos(NBA_LEGS[0], "yes"), pos(NBA_LEGS[1], "yes"),
                         NBA_LEGS) == DISJOINT
    assert classify_pair(pos(NBA_LEGS[0], "yes"), pos(NBA_LEGS[0], "no"),
                         NBA_LEGS) == DISJOINT


def test_three_way_yes_a_vs_no_b_overlaps_not_identical():
    # The #389 correction: on a 3-way event NO-B pays {A, TIE}, not {A}.
    assert payoff_outcomes(SOCCER_LEGS[1], "no", SOCCER_LEGS) == frozenset({"FCB", "TIE"})
    assert classify_pair(pos(SOCCER_LEGS[0], "yes"), pos(SOCCER_LEGS[1], "no"),
                         SOCCER_LEGS) == OVERLAPPING
    assert classify_pair(pos(SOCCER_LEGS[0], "no"), pos(SOCCER_LEGS[1], "yes"),
                         SOCCER_LEGS) == OVERLAPPING
    assert classify_pair(pos(SOCCER_LEGS[0], "no"), pos(SOCCER_LEGS[1], "no"),
                         SOCCER_LEGS) == OVERLAPPING  # share the TIE outcome
    assert classify_pair(pos(SOCCER_LEGS[0], "yes"), pos(SOCCER_LEGS[1], "yes"),
                         SOCCER_LEGS) == DISJOINT
    assert classify_pair(pos(SOCCER_LEGS[0], "yes"), pos(SOCCER_LEGS[2], "yes"),
                         SOCCER_LEGS) == DISJOINT
    assert classify_pair(pos(SOCCER_LEGS[0], "yes"), pos(SOCCER_LEGS[0], "yes"),
                         SOCCER_LEGS) == IDENTICAL


def test_single_stored_golf_leg_fails_closed():
    assert payoff_outcomes(GOLF_LEGS[0], "yes", GOLF_LEGS) is None
    assert classify_pair(pos(GOLF_LEGS[0], "yes"), pos(GOLF_LEGS[0], "no"),
                         GOLF_LEGS) == UNKNOWN


def test_payoff_rejects_unknown_leg_and_bad_side():
    assert payoff_outcomes(f"{NBA_EV}-ZZZ", "yes", NBA_LEGS) is None
    assert payoff_outcomes(NBA_LEGS[0], "maybe", NBA_LEGS) is None
    assert payoff_outcomes(NBA_LEGS[0], "", NBA_LEGS) is None


# --- placement decision ---------------------------------------------------

def test_placement_allows_only_empty_event():
    legs = {NBA_EV: NBA_LEGS, SOCCER_EV: SOCCER_LEGS}
    d = placement_decision(pos(NBA_LEGS[0], "yes"), [], legs)
    assert d["decision"] == "ALLOW"
    # open position in a DIFFERENT event does not block
    d = placement_decision(pos(NBA_LEGS[0], "yes"),
                           [pos(SOCCER_LEGS[0], "yes")], legs)
    assert d["decision"] == "ALLOW"


def test_placement_blocks_duplicate_opposing_and_unknown():
    legs = {NBA_EV: NBA_LEGS, SOCCER_EV: SOCCER_LEGS,
            "KXPGATOUR-MAST27": GOLF_LEGS}
    # exact duplicate direction via the other leg (binary YES-B ≡ NO-A... here YES-A vs NO-B)
    d = placement_decision(pos(NBA_LEGS[0], "yes"), [pos(NBA_LEGS[1], "no")], legs)
    assert d["decision"] == "BLOCK" and IDENTICAL in d["classifications"]
    # opposing
    d = placement_decision(pos(NBA_LEGS[0], "yes"), [pos(NBA_LEGS[1], "yes")], legs)
    assert d["decision"] == "BLOCK" and DISJOINT in d["classifications"]
    # 3-way overlap is still a block (one correlating position per event)
    d = placement_decision(pos(SOCCER_LEGS[0], "yes"),
                           [pos(SOCCER_LEGS[1], "no")], legs)
    assert d["decision"] == "BLOCK" and OVERLAPPING in d["classifications"]
    # golf single stored leg: unknown structure fails closed
    d = placement_decision(pos(GOLF_LEGS[0], "no"), [pos(GOLF_LEGS[0], "yes")], legs)
    assert d["decision"] == "BLOCK" and UNKNOWN in d["classifications"]
    # malformed candidate fails closed even with no opens
    assert placement_decision({"ticker": "", "side": "yes"}, [], legs)["decision"] == "BLOCK"
    assert placement_decision(pos(NBA_LEGS[0], "hold"), [], legs)["decision"] == "BLOCK"


def test_placement_blocks_when_legs_missing_or_incomplete():
    openpos = [pos(NBA_LEGS[0], "yes")]
    d = placement_decision(pos(NBA_LEGS[1], "yes"), openpos, {})
    assert d["decision"] == "BLOCK"
    assert "BLOCK_UNKNOWN_EVENT_STRUCTURE_FAIL_CLOSED" in d["reasons"]
    d = placement_decision(pos(NBA_LEGS[1], "yes"), openpos,
                           {NBA_EV: NBA_LEGS}, incomplete_events={NBA_EV})
    assert d["decision"] == "BLOCK"


# --- signal correlation -----------------------------------------------------

def test_signal_correlation_flags():
    sig = {"decision": "BET", "ticker": NBA_LEGS[0], "side": "yes"}
    assert signal_correlation(pos(NBA_LEGS[0], "yes"), sig) == []
    assert signal_correlation(pos(NBA_LEGS[0], "no"), sig) == ["SIDE_MISMATCH_VS_SIGNAL"]
    rej = {"decision": "REJECT", "ticker": NBA_LEGS[0], "side": "yes"}
    assert signal_correlation(pos(NBA_LEGS[0], "yes"), rej) == ["REJECT_LINKED"]
    assert signal_correlation(pos(NBA_LEGS[0], "yes"), None) == ["ORPHAN_NO_SIGNAL_ROW"]
    other = {"decision": "BET", "ticker": NBA_LEGS[1], "side": "yes"}
    assert "TICKER_MISMATCH_VS_SIGNAL" in signal_correlation(
        pos(NBA_LEGS[0], "yes"), other)


# --- DB audit (temp DB, mode=ro invariant) ----------------------------------

def _seed(tmp_path):
    path = tmp_path / "audit.db"
    conn = dbmod.connect(path)
    mk = ("INSERT INTO markets (ticker,event_ticker,series_ticker,title,category) "
          "VALUES (?,?,?,?,?)")
    for tk in NBA_LEGS:
        conn.execute(mk, (tk, NBA_EV, "KXNBAGAME", "x wins", "NBA"))
    for tk in SOCCER_LEGS:
        conn.execute(mk, (tk, SOCCER_EV, "KXBUNDESLIGAGAME", "x", "Soccer"))
    conn.execute(mk, (GOLF_LEGS[0], "KXPGATOUR-MAST27", "KXPGATOUR", "x wins", "Other"))
    sig = ("INSERT INTO signals (ticker,side,decision) VALUES (?,?,?)")
    cur = conn.execute(sig, (NBA_LEGS[0], "yes", "BET")); bet_id = cur.lastrowid
    cur = conn.execute(sig, (NBA_LEGS[1], "yes", "REJECT")); rej_id = cur.lastrowid
    tr = ("INSERT INTO trades (signal_id,client_order_id,ticker,side,status,units) "
          "VALUES (?,?,?,?,?,?)")
    # #389-shaped stack: executed YES-LAC (BET) + resting YES-IND & NO-LAC (REJECT)
    conn.execute(tr, (bet_id, "bid-1", NBA_LEGS[0], "yes", "executed", 1))
    conn.execute(tr, (rej_id, "bid-2", NBA_LEGS[1], "yes", "resting", 1))
    conn.execute(tr, (rej_id, "bid-3", NBA_LEGS[0], "no", "resting", 1))
    # clean soccer single: BET YES-FCB executed -- no group expected
    cur = conn.execute(sig, (SOCCER_LEGS[0], "yes", "BET"))
    conn.execute(tr, (cur.lastrowid, "bid-4", SOCCER_LEGS[0], "yes", "executed", 1))
    conn.commit(); conn.close()
    return path


def test_audit_flags_reject_linked_and_lacind_opposing(tmp_path):
    path = _seed(tmp_path)
    before = hashlib.sha256(path.read_bytes()).hexdigest()
    conn = dbmod.connect_readonly(path)
    try:
        report = audit_trades_positions(conn)
    finally:
        conn.close()
    assert hashlib.sha256(path.read_bytes()).hexdigest() == before  # ro invariant
    s = report["summary"]
    assert s["trades_total"] == 4 and s["trades_open"] == 4
    assert s["reject_linked_open"] == 2
    assert s["side_mismatch_open"] == 1  # NO-LAC trade vs YES signal
    assert s["hedge_orders_emitted"] == 0 and s["orders_placed"] == 0
    assert report["strict_anomalies"] is True
    groups = {g["event_ticker"]: g for g in report["event_groups"]}
    assert NBA_EV in groups and SOCCER_EV not in groups
    g = groups[NBA_EV]
    assert g["outcome_space"] == "BINARY"
    # YES-LAC vs YES-IND disjoint, YES-LAC vs NO-LAC disjoint, YES-IND vs NO-LAC identical
    assert g["pair_classifications"] == {DISJOINT: 2, IDENTICAL: 1}
    assert g["classification"] == "OPPOSING_EXPOSURE_REVIEW_ONLY"
    assert len(g["executed_like_trade_ids"]) == 1 and len(g["resting_trade_ids"]) == 2


def test_audit_clean_book_has_no_groups(tmp_path):
    path = tmp_path / "clean.db"
    conn = dbmod.connect(path)
    for tk in NBA_LEGS:
        conn.execute("INSERT INTO markets (ticker,event_ticker,series_ticker,category) "
                     "VALUES (?,?,?,?)", (tk, NBA_EV, "KXNBAGAME", "NBA"))
    cur = conn.execute("INSERT INTO signals (ticker,side,decision) VALUES (?,?,?)",
                       (NBA_LEGS[0], "yes", "BET"))
    conn.execute("INSERT INTO trades (signal_id,client_order_id,ticker,side,status) "
                 "VALUES (?,?,?,?,?)", (cur.lastrowid, "c1", NBA_LEGS[0], "yes", "executed"))
    conn.commit(); conn.close()
    conn = dbmod.connect_readonly(path)
    try:
        report = audit_trades_positions(conn)
    finally:
        conn.close()
    assert report["strict_anomalies"] is False
    assert report["event_groups"] == []
    assert report["per_trade"][0]["correlation_flags"] == ["OK_BET_SIGNAL_MATCH"]


def test_audit_orphan_and_three_way_overlap_group(tmp_path):
    path = tmp_path / "orphan.db"
    conn = dbmod.connect(path)
    for tk in SOCCER_LEGS:
        conn.execute("INSERT INTO markets (ticker,event_ticker,series_ticker,category) "
                     "VALUES (?,?,?,?)", (tk, SOCCER_EV, "KXBUNDESLIGAGAME", "Soccer"))
    # orphan (no signal row) YES-FCB + signal-less NO-BVB: OVERLAPPING pair, not identical
    conn.execute("INSERT INTO trades (signal_id,client_order_id,ticker,side,status) "
                 "VALUES (?,?,?,?,?)", (None, "o1", SOCCER_LEGS[0], "yes", "resting"))
    conn.execute("INSERT INTO trades (signal_id,client_order_id,ticker,side,status) "
                 "VALUES (?,?,?,?,?)", (999, "o2", SOCCER_LEGS[1], "no", "resting"))
    conn.commit(); conn.close()
    conn = dbmod.connect_readonly(path)
    try:
        report = audit_trades_positions(conn)
    finally:
        conn.close()
    assert report["summary"]["orphan_open"] == 2
    g = report["event_groups"][0]
    assert g["outcome_space"] == "THREE_WAY_WITH_TIE"
    assert g["pair_classifications"] == {OVERLAPPING: 1}


def test_module_has_no_order_path():
    import pathlib
    src = (pathlib.Path(__file__).resolve().parents[1]
           / "savehumanity" / "event_direction_guard__shf5ecea1c.py").read_text()
    for forbidden in ("place_order", "cancel_order", "create_order", ".post("):
        assert forbidden not in src

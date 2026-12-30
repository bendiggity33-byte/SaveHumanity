"""Tests for the 8-sport expansion safety audit (session e5055b7d, claim #395).

Synthetic in-memory DBs pin the exact semantics; one live-DB test (skipped
when the tracked DB is absent) pins read-only behaviour + hash stability.
No network, no orders: the module under test must never place/cancel/hedge.
"""
from __future__ import annotations

import ast
import hashlib
import inspect
import sqlite3
from pathlib import Path

import pytest

from savehumanity import expanded_sports_audit__she5055b7d as audit

REPO = Path(__file__).resolve().parent.parent


def leg(event, suffix, title="X wins", series="KXNBAGAME"):
    return {"ticker": f"{event}-{suffix}", "event_ticker": event,
            "series_ticker": series, "title": title}


def binary_event(event="EV2"):
    return [leg(event, "AAA", "Alpha wins"), leg(event, "BBB", "Beta wins")]


def three_way_event(event="EV3"):
    return [leg(event, "HOM", "Home wins", "KXBUNDESLIGAGAME"),
            leg(event, "TIE", "Tie is the result", "KXBUNDESLIGAGAME"),
            leg(event, "AWY", "Away wins", "KXBUNDESLIGAGAME")]


def trade(tid, ticker, side, units=0.25, status="executed"):
    return {"id": tid, "ticker": ticker, "side": side, "units": units,
            "status": status, "signal_id": tid, "kalshi_order_id": f"oid-{tid}"}


# ---------------------------------------------------------------------------
# Structure derivation (fail-closed)
# ---------------------------------------------------------------------------
def test_binary_pair_complete():
    s = audit.derive_event_structure(binary_event())
    assert s["structure"] == "BINARY_PAIR" and s["complete"]
    assert s["outcomes"] == ["AAA", "BBB"]


def test_three_way_draw_complete():
    s = audit.derive_event_structure(three_way_event())
    assert s["structure"] == "THREE_WAY_DRAW" and s["complete"]
    assert s["tie_outcomes"] == ["TIE"]


def test_two_leg_with_tie_is_unknown_incomplete():
    rows = [leg("EV", "AAA"), leg("EV", "TIE", "Tie is the result")]
    s = audit.derive_event_structure(rows)
    assert s["structure"] == "UNKNOWN" and not s["complete"]


def test_field_and_single_and_empty_incomplete():
    field = [leg("EVG", f"P{i}") for i in range(5)]
    assert audit.derive_event_structure(field)["structure"] == "FIELD"
    assert not audit.derive_event_structure(field)["complete"]
    assert audit.derive_event_structure(field[:1])["structure"] == "SINGLE"
    assert audit.derive_event_structure([])["structure"] == "UNKNOWN"
    dup = [leg("EV", "AAA"), leg("EV", "AAA")]
    assert audit.derive_event_structure(dup)["structure"] == "UNKNOWN"


# ---------------------------------------------------------------------------
# Payoff algebra: binary equivalence falls out; 3-way partials are honest
# ---------------------------------------------------------------------------
def test_binary_no_b_equals_yes_a_same_direction():
    ev = binary_event()
    st = audit.derive_event_structure(ev)
    assert audit.payoff_set("yes", "AAA", st) == audit.payoff_set("no", "BBB", st)
    cls = audit.classify_event_exposure(
        "EV2", ev, [trade(1, "EV2-AAA", "yes"), trade(2, "EV2-BBB", "no")])
    assert cls["flags"] == ["SAME_DIRECTION_STACK"]


def test_binary_opposing_yes_a_vs_yes_b():
    ev = binary_event()
    cls = audit.classify_event_exposure(
        "EV2", ev, [trade(1, "EV2-AAA", "yes"), trade(2, "EV2-BBB", "yes")])
    assert cls["flags"] == ["OPPOSING_EXPOSURE_REVIEW_ONLY"]
    assert cls["hedge_orders_emitted"] == 0


def test_three_way_disjoint_and_partial_relations():
    ev = three_way_event()
    st = audit.derive_event_structure(ev)
    yes_home = audit.payoff_set("yes", "HOM", st)
    yes_draw = audit.payoff_set("yes", "TIE", st)
    no_away = audit.payoff_set("no", "AWY", st)  # {HOM, TIE}
    assert audit.classify_payoff_pair(yes_home, yes_draw) == "OPPOSING"
    # YES-home vs NO-away overlap only on the home outcome: neither same nor
    # opposing — a binary guard would misclassify this pair.
    assert audit.classify_payoff_pair(yes_home, no_away) == "PARTIAL_OVERLAP"
    cls = audit.classify_event_exposure(
        "EV3", ev, [trade(1, "EV3-HOM", "yes"), trade(2, "EV3-AWY", "no")])
    assert cls["flags"] == ["PARTIAL_OVERLAP_REVIEW_ONLY"]


def test_unknown_structure_never_claims_equivalence():
    rows = [leg("EV", "AAA"), leg("EV", "TIE", "Tie is the result")]
    cls = audit.classify_event_exposure(
        "EV", rows, [trade(1, "EV-AAA", "yes"), trade(2, "EV-TIE", "no")])
    assert cls["flags"] == ["UNRESOLVED_EXPOSURE_REVIEW_ONLY"]


def test_lone_no_on_incomplete_structure_is_unresolved():
    field = [leg("EVG", f"P{i}") for i in range(4)]
    cls = audit.classify_event_exposure("EVG", field, [trade(1, "EVG-P0", "no")])
    assert cls["flags"] == ["UNRESOLVED_EXPOSURE_REVIEW_ONLY"]


# ---------------------------------------------------------------------------
# can_open_exposure: blocks stacking AND hedging; places nothing
# ---------------------------------------------------------------------------
def test_can_open_clean_binary_event_only():
    assert audit.can_open_exposure(binary_event(), [], "EV2-AAA", "yes")["allowed"]
    occupied = [trade(1, "EV2-AAA", "yes")]
    # Same-direction stack blocked...
    assert not audit.can_open_exposure(binary_event(), occupied, "EV2-AAA", "yes")["allowed"]
    # ...and the opposite leg blocked too: no hedging leg, ever.
    r = audit.can_open_exposure(binary_event(), occupied, "EV2-BBB", "yes")
    assert not r["allowed"] and any("hedging" in x for x in r["reasons"])
    assert r["orders_placed"] == 0


def test_can_open_blocks_unknown_structure_and_non_bet():
    rows = [leg("EV", "AAA"), leg("EV", "TIE", "Tie is the result")]
    assert not audit.can_open_exposure(rows, [], "EV-AAA", "yes")["allowed"]
    r = audit.can_open_exposure(binary_event(), [], "EV2-AAA", "yes",
                                signal_decision="REJECT")
    assert not r["allowed"] and any("REJECT" in x for x in r["reasons"])


# ---------------------------------------------------------------------------
# Trade <-> signal correlation (strict BET + ticker + side)
# ---------------------------------------------------------------------------
def test_correlation_strict():
    t = {"id": 7, "ticker": "EV-AAA", "side": "yes", "status": "resting",
         "signal_id": 3, "kalshi_order_id": "x"}
    ok = audit.classify_trade_correlation(
        t, {"decision": "BET", "ticker": "EV-AAA", "side": "yes"})
    assert ok["classification"] == "CORRELATING" and not ok["remote_verified"]

    reject = audit.classify_trade_correlation(
        t, {"decision": "REJECT", "ticker": "EV-AAA", "side": "yes"})
    assert reject["classification"] == "NON_CORRELATING"
    assert reject["reasons"] == ["SIGNAL_NOT_BET:REJECT"]

    flipped = audit.classify_trade_correlation(
        {**t, "side": "no"}, {"decision": "BET", "ticker": "EV-AAA", "side": "yes"})
    assert "SIDE_MISMATCH" in flipped["reasons"]

    orphan = audit.classify_trade_correlation(t, None)
    assert orphan["reasons"] == ["NO_SIGNAL_ROW"]


# ---------------------------------------------------------------------------
# Synthetic DB audits
# ---------------------------------------------------------------------------
def make_db():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(
        """
        CREATE TABLE markets (ticker TEXT PRIMARY KEY, event_ticker TEXT,
          series_ticker TEXT, title TEXT, category TEXT, league TEXT,
          yes_bid REAL, yes_ask REAL, close_time TEXT, retrieved_at REAL);
        CREATE TABLE market_resolutions (ticker TEXT, series_ticker TEXT, result TEXT);
        CREATE TABLE games (game_id TEXT, league TEXT, date TEXT, status TEXT, source TEXT);
        CREATE TABLE team_stats (league TEXT, team TEXT);
        CREATE TABLE team_abbreviations (league TEXT, abbrev TEXT, team_name TEXT);
        CREATE TABLE signals (id INTEGER PRIMARY KEY, ticker TEXT, side TEXT, decision TEXT);
        CREATE TABLE trades (id INTEGER PRIMARY KEY, signal_id INTEGER, ticker TEXT,
          side TEXT, contracts INTEGER, price_usd REAL, units REAL, status TEXT,
          kalshi_order_id TEXT, category TEXT, league TEXT, strategy_id TEXT);
        """)
    rows = [
        ("EV2-AAA", "EV2", "KXNBAGAME", "Alpha wins", "NBA", 0.4, 0.42),
        ("EV2-BBB", "EV2", "KXNBAGAME", "Beta wins", "NBA", 0.5, 0.52),
        ("EV3-HOM", "EV3", "KXBUNDESLIGAGAME", "Home wins", "Soccer", 0.4, 0.42),
        ("EV3-TIE", "EV3", "KXBUNDESLIGAGAME", "Tie is the result", "Soccer", 0.2, 0.22),
        ("EV3-AWY", "EV3", "KXBUNDESLIGAGAME", "Away wins", "Soccer", 0.3, 0.32),
        ("EVN-AAA", "EVN", "KXNHLGAME", "Alpha wins", "NHL", 0.0, 0.0),
        ("EVN-BBB", "EVN", "KXNHLGAME", "Beta wins", "NHL", 0.0, 0.0),
    ]
    conn.executemany("INSERT INTO markets VALUES (?,?,?,?,?,?,?,?,'2099-01-01',0)",
                     [(r[0], r[1], r[2], r[3], r[4], None, r[5], r[6]) for r in rows])
    conn.executemany("INSERT INTO signals VALUES (?,?,?,?)", [
        (1, "EV2-AAA", "yes", "BET"),
        (2, "EV2-BBB", "yes", "REJECT"),  # signal says REJECT on BBB-yes
        (3, "EV2-AAA", "yes", "BET"),
    ])
    conn.executemany(
        "INSERT INTO trades VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", [
            (1, 1, "EV2-AAA", "yes", 10, 0.42, 0.5, "executed", "o1", "NBA", "NBA", "s"),
            (2, 2, "EV2-BBB", "no", 5, 0.48, 0.25, "resting", "o2", "NBA", "NBA", "legacy"),
            (3, 3, "EV2-AAA", "yes", 5, 0.42, 0.25, "resting", "o3", "NBA", "NBA", "legacy"),
        ])
    conn.commit()
    return conn


def test_db_audit_correlation_and_stacking():
    conn = make_db()
    rep = audit.audit_trades_positions(conn)
    assert rep["trades_total"] == 3 and rep["correlating"] == 2
    assert rep["non_correlating_ids"] == [2]
    assert rep["non_correlating_open_ids"] == [2]
    reason_by_id = {p["trade_id"]: p["reasons"] for p in rep["per_trade"]}
    assert "SIGNAL_NOT_BET:REJECT" in reason_by_id[2]
    assert "SIDE_MISMATCH" in reason_by_id[2]  # trade NO-BBB vs signal yes-BBB
    # YES-AAA x2 + NO-BBB: payoff sets all {AAA} -> one stack, no opposition.
    ev = rep["events"]["EV2"]
    assert ev["flags"] == ["SAME_DIRECTION_STACK"] and ev["total_units"] == 1.0
    assert rep["hedge_orders_emitted"] == 0 and rep["orders_placed"] == 0
    assert rep["remote_positions_verified"] is False


def test_db_coverage_audit_blockers():
    conn = make_db()
    cov = audit.coverage_audit(conn)["sports"]
    assert cov["MMA"]["blockers"][0] == "NO_EVIDENCED_MARKETS"
    assert cov["MMA"]["verdict"] == "RESEARCH_ONLY"
    assert cov["NHL"]["game_markets"] == 2 and cov["NHL"]["two_sided_game_markets"] == 0
    assert "NO_LIQUID_GAME_MARKETS (no two-sided full-game quotes)" in cov["NHL"]["blockers"]
    assert "NO_SOURCED_TEAM_RATINGS" in cov["NHL"]["blockers"]
    assert cov["Soccer"]["game_events"] == 1 and cov["Soccer"]["game_series"] == ["KXBUNDESLIGAGAME"]
    assert cov["Soccer"]["game_resolutions"] == 0
    assert all(s["verdict"] == "RESEARCH_ONLY" for s in cov.values())
    assert set(cov) == {"NHL", "Soccer", "Tennis", "Golf", "MMA", "Cricket", "Boxing", "Rugby"}


def test_module_places_no_orders():
    """AST guard: no place/cancel order call exists anywhere in the module."""
    src = Path(audit.__file__).read_text()
    tree = ast.parse(src)
    banned = {"place_order", "cancel_order", "create_order", "submit_order"}
    called = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            name = fn.attr if isinstance(fn, ast.Attribute) else getattr(fn, "id", None)
            if name:
                called.add(name)
    assert not (called & banned)
    assert "place_order" not in inspect.getsource(audit.audit_trades_positions)


# ---------------------------------------------------------------------------
# Live tracked DB: read-only, hash-stable (skipped when absent)
# ---------------------------------------------------------------------------
@pytest.mark.skipif(not (REPO / "data" / "savehumanity.db").exists(),
                    reason="tracked DB not present in this checkout")
def test_live_db_audit_readonly_and_invariants():
    db_path = REPO / "data" / "savehumanity.db"
    before = hashlib.sha256(db_path.read_bytes()).hexdigest()
    from savehumanity.db import connect_readonly
    conn = connect_readonly(db_path)
    try:
        rep = audit.audit_trades_positions(conn)
        cov = audit.coverage_audit(conn)["sports"]
    finally:
        conn.close()
    assert hashlib.sha256(db_path.read_bytes()).hexdigest() == before
    assert rep["orders_placed"] == 0 and rep["hedge_orders_emitted"] == 0
    assert rep["correlating"] + rep["non_correlating"] == rep["trades_total"]
    assert all(s["verdict"] == "RESEARCH_ONLY" for s in cov.values())
    # Every sport in the registry is reported, incl. MMA with zero blockers passed.
    assert not cov["MMA"]["trades"]

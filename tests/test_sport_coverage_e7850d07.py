"""Tests for the 8-sport expansion (session e7850d07, Issue #397).

Offline only: synthetic tmp DBs + pure-model assertions + the legacy-cycle
harness pattern (fake transport). No network, no credentials, no orders
against any real host. The cycle regression tests prove the defect #389
fix behaviorally: REJECT-linked signals place nothing, BET signals place
at most one event-level order, and sides are never flipped.
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from savehumanity import db as dbmod  # noqa: E402
from savehumanity.config import Config, categorize_series  # noqa: E402
from savehumanity.sport_coverage_e7850d07 import (  # noqa: E402
    BINARY_NO_DRAW_SERIES, SPORT_REGISTRY, candidate_conflict,
    classify_event_structure, coverage_audit, cricket_match_prob,
    golf_field_probs, logistic_duel, margin_three_way,
    normalized_direction, nhl_game_probs, parse_event_leg,
    rugby_three_way, soccer_three_way, tennis_game_prob,
    tennis_match_prob, tennis_set_prob, trades_positions_audit)
from savehumanity.cycle__sh9531e0ea import evaluate_candidate  # noqa: E402


# ---------------------------------------------------------------------------
# Registry + categorization
# ---------------------------------------------------------------------------

def test_registry_covers_eight_sports_with_structures():
    for sport in ("NHL", "Soccer", "Tennis", "Golf", "MMA", "Cricket",
                  "Boxing", "Rugby"):
        assert sport in SPORT_REGISTRY, sport
    assert SPORT_REGISTRY["Soccer"]["market_structure"] == "three_way_draw_explicit_tie_leg"
    assert SPORT_REGISTRY["Golf"]["market_structure"] == "field_many_competitors"
    assert SPORT_REGISTRY["MMA"]["evidenced_series"] == []  # no ticker invented
    assert "KXNHLGAME" in SPORT_REGISTRY["NHL"]["evidenced_series"]
    assert "KXSERIECGAME" in SPORT_REGISTRY["Soccer"]["evidenced_series"]
    assert "KXPREMMATCH" in SPORT_REGISTRY["Rugby"]["evidenced_series"]


def test_categorize_sixth_wave_and_frozen_guards():
    cfg = Config()
    assert categorize_series("KXPGATOUR-MAST27-BKOE", cfg) == "Golf"
    assert categorize_series("KXPREMMATCH-26DEC281200NORHAR-NOR", cfg) == "Rugby"
    assert categorize_series("KXBOXING-26DEC31KIRAVARGAS-VARGAS", cfg) == "Boxing"
    assert categorize_series("KXSIXKINGSMATCH-26DEC30DJOKVER-DJO", cfg) == "Tennis"
    assert categorize_series("KXWODIMATCH-26DEC30UTTCHA-UTT", cfg) == "Cricket"
    assert categorize_series("KXSERIECGAME-27JAN03ACCUNI-TIE", cfg) == "Soccer"
    assert categorize_series("KXMYSLGAME-27JAN03PENXXX-TIE", cfg) == "Soccer"
    assert categorize_series("KXINDSLGAME-27JAN03ODIXXX-TIE", cfg) == "Soccer"
    assert categorize_series("KXNCAAHGAME-27JAN01MSULIN-MSU", cfg) == "NCAA Hockey"
    # Frozen/pre-existing guards must not be swallowed by the new tokens:
    assert categorize_series("KXGOLD-26DEC31", cfg) == "Commodities"  # GOLD != GOLF
    assert categorize_series("KXQUICKSETTLE-1", cfg) == "Other"
    assert categorize_series("KXLOWEARNINGS-26", cfg) == "Companies"
    assert categorize_series("KXWT20MATCH-26DEC28XXXYYY", cfg) == "Cricket"
    # Token heuristics for future series (no evidenced MMA ticker needed):
    assert categorize_series("KXUFC-27JAN01AAA-BBB", cfg) == "MMA"
    assert categorize_series("KXATP-27JAN01AAA-BBB", cfg) == "Tennis"
    assert categorize_series("KXFOO-GOLF-1", cfg) == "Golf"


# ---------------------------------------------------------------------------
# Event structure / direction normalisation
# ---------------------------------------------------------------------------

def test_binary_no_draw_normalisation_only():
    legs = ["AAA", "BBB"]
    assert classify_event_structure(legs, "KXNBAGAME") == "BINARY_NO_DRAW"
    assert normalized_direction("KXNBAGAME-27JAN01AAABBB-AAA", "yes", legs,
                                "KXNBAGAME") == ("KXNBAGAME-27JAN01AAABBB", "AAA")
    # NO-BBB is the same direction as YES-AAA (binary no-draw only):
    assert normalized_direction("KXNBAGAME-27JAN01AAABBB-BBB", "no", legs,
                                "KXNBAGAME") == ("KXNBAGAME-27JAN01AAABBB", "AAA")


def test_tie_leg_and_draw_sports_never_normalise():
    soccer_legs = ["ACC", "UNI", "TIE"]
    assert classify_event_structure(soccer_legs, "KXSERIECGAME") == "THREE_WAY_DRAW"
    assert normalized_direction("KXSERIECGAME-27JAN03ACCUNI-UNI", "no",
                                soccer_legs, "KXSERIECGAME") is None
    # Two legs but draw-possible series: NO-A is composite, not YES-B.
    assert classify_event_structure(["AAA", "BBB"], "KXBOXING") == "BINARY_DRAW_POSSIBLE"
    assert normalized_direction("KXBOXING-26DEC31AAABBB-BBB", "no",
                                ["AAA", "BBB"], "KXBOXING") is None
    assert classify_event_structure(["AAA"], "KXPGATOUR") == "UNKNOWN"
    assert classify_event_structure(["A", "B", "C", "D"], "KXPGATOUR") == "FIELD_OR_MULTI"
    assert parse_event_leg("KXNHLGAME-27JAN01BOSCHI-CHI") == ("KXNHLGAME-27JAN01BOSCHI", "CHI")
    assert parse_event_leg("NOTICKER") == (None, None)


# ---------------------------------------------------------------------------
# Pure models
# ---------------------------------------------------------------------------

def test_soccer_three_way():
    p = soccer_three_way(1.0, 1.0)
    assert p["home_win"] == pytest.approx(p["away_win"])
    assert 0.25 < p["draw"] < 0.40
    assert sum(p.values()) == pytest.approx(1.0, abs=1e-9)
    p2 = soccer_three_way(1.8, 0.9)
    assert p2["home_win"] > p2["away_win"]
    assert soccer_three_way(1.4, 1.1, rho=-0.1)["draw"] > soccer_three_way(1.4, 1.1)["draw"]
    assert soccer_three_way(0, 1.0) is None
    assert soccer_three_way(None, 1.0) is None
    assert soccer_three_way(1.0, 1.0, rho=0.9) is None


def test_nhl_probs_ot_split():
    p = nhl_game_probs(3.0, 2.5)
    assert p["home_win"] + p["away_win"] == pytest.approx(1.0, abs=1e-9)
    assert p["home_win"] > p["away_win"] > 0
    assert p["regulation_draw"] > 0
    edge = nhl_game_probs(2.5, 2.5, ot_home_win_prob=1.0)
    assert edge["home_win"] == pytest.approx(edge["regulation_home_win"]
                                             + edge["regulation_draw"])
    assert nhl_game_probs(2.0, 2.0, ot_home_win_prob=1.5) is None
    assert nhl_game_probs(-1, 2.0) is None


def test_tennis_chain():
    assert tennis_game_prob(0.5) == pytest.approx(0.5)
    assert tennis_set_prob(0.5) == pytest.approx(0.5)
    assert tennis_match_prob(0.5, best_of=3) == pytest.approx(0.5)
    assert tennis_match_prob(0.55, best_of=5) > tennis_match_prob(0.55, best_of=3) > 0.55
    assert tennis_match_prob(0.45, best_of=3) < 0.5
    assert tennis_match_prob(0.6, best_of=2) is None
    assert tennis_game_prob(0.0) is None
    assert tennis_game_prob(None) is None


def test_golf_logistic_and_margins():
    flat = golf_field_probs({"A": 1.0, "B": 1.0, "C": 1.0})
    assert flat == {"A": pytest.approx(1 / 3), "B": pytest.approx(1 / 3),
                    "C": pytest.approx(1 / 3)}
    strong = golf_field_probs({"A": 3.0, "B": 1.0})
    assert strong["A"] > strong["B"] > 0
    assert golf_field_probs({}) is None
    assert golf_field_probs({"A": None}) is None
    duel = logistic_duel(1100, 1100, scale=150.0, draw_prob=0.06)
    assert duel["a_win"] == pytest.approx(duel["b_win"]) == pytest.approx(0.47)
    assert duel["draw"] == pytest.approx(0.06)
    assert logistic_duel(0, 0, scale=0) is None
    even = margin_three_way(0.0, 10.0)
    assert even["home_win"] == pytest.approx(even["away_win"])
    assert sum(even.values()) == pytest.approx(1.0, abs=1e-9)
    assert cricket_match_prob(30, 45)["home_win"] > 0.5
    assert rugby_three_way(-14, 13.5)["away_win"] > 0.5
    assert margin_three_way(0, 0) is None
    assert cricket_match_prob(None, 45) is None


# ---------------------------------------------------------------------------
# Canonical-hunk pins (collectors / estimators / kalshi_markets / gates)
# ---------------------------------------------------------------------------

def test_collectors_sport_map_and_team_lines():
    from savehumanity.collectors import SPORT_MAP, parse_espn_team_lines
    assert SPORT_MAP["NHL"] == ("hockey", "nhl")
    assert SPORT_MAP["EPL"] == ("soccer", "eng.1")
    assert SPORT_MAP["MLS"] == ("soccer", "usa.1")
    assert "ATP" not in SPORT_MAP  # individual-sport shape not wired

    def standings(stat_names):
        entries = [{"team": {"displayName": "Team A"},
                    "stats": [{"name": n, "value": v} for n, v in stat_names]}]
        return {"children": [{"standings": {"entries": entries}}]}

    nhl = parse_espn_team_lines(standings(
        [("wins", 20), ("losses", 10), ("goalsFor", 90.0), ("goalsAgainst", 75.0)]), "NHL")
    assert nhl["Team A"]["pf"] == pytest.approx(3.0)
    assert "possessions_per_game" not in nhl["Team A"]  # no basketball defaults on goals
    assert nhl["Team A"]["scoring_unit"] == "goals_per_game"
    nba = parse_espn_team_lines(standings(
        [("wins", 20), ("losses", 10), ("avgPointsFor", 118.0),
         ("avgPointsAgainst", 110.0)]), "NBA")
    assert nba["Team A"]["possessions_per_game"] == 100.0  # legacy behavior kept


def test_estimators_priors_and_kalshi_registry_pins():
    from savehumanity.estimators import MARGIN_SD, PYTH_EXPONENT
    for league in ("NHL", "Soccer", "Rugby", "Cricket"):
        assert league in MARGIN_SD and league in PYTH_EXPONENT
    from savehumanity.kalshi_markets import (EXPANDED_SPORTS_RESOLUTION_SERIES,
                                             LEAGUE_PREFIXES,
                                             RESEARCH_RESOLUTION_SERIES,
                                             SPORTS_FULLGAME_SERIES, league_for)
    from savehumanity.market_slate import GAME_SERIES_LEAGUE
    assert league_for("KXNHLGAME-27JAN01BOSCHI-CHI", "") == "NHL"
    assert league_for("KXPGATOUR-MAST27-BKOE", "") == "Golf"
    assert LEAGUE_PREFIXES["KXPREMMATCH"] == "Rugby"
    assert set(EXPANDED_SPORTS_RESOLUTION_SERIES) <= set(RESEARCH_RESOLUTION_SERIES)
    # Frozen binary slate untouched: new sports must not enter it.
    assert "KXNHLGAME" not in SPORTS_FULLGAME_SERIES
    assert "KXSERIECGAME" not in GAME_SERIES_LEAGUE
    assert "KXNHLGAME" in BINARY_NO_DRAW_SERIES
    assert "KXSERIECGAME" not in BINARY_NO_DRAW_SERIES
    from savehumanity.category_gates import GEO_BLOCKED_CATEGORIES
    for label in ("Golf", "Boxing", "MMA", "Rugby", "NCAA Hockey"):
        assert label in GEO_BLOCKED_CATEGORIES  # fail-closed research-only


# ---------------------------------------------------------------------------
# DB audits on a synthetic store
# ---------------------------------------------------------------------------

def _market(conn, ticker, event, series, category):
    conn.execute(
        "INSERT INTO markets (ticker,event_ticker,series_ticker,title,category,"
        "league,source,retrieved_at) VALUES (?,?,?,?,?,?,?,?)",
        (ticker, event, series, "t", category, None, "kalshi_demo", 1700000000))


def _signal(conn, sid, ticker, side, decision, strategy="S1"):
    conn.execute(
        "INSERT INTO signals (id,ts,game_id,ticker,strategy_id,side,model_prob,"
        "decision,decision_reason,created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
        (sid, 1700000000, "g", ticker, strategy, side, 0.6, decision, "x", 1700000000))


def _trade(conn, tid, signal_id, ticker, side, status, strategy="S1", oid="o1"):
    conn.execute(
        "INSERT INTO trades (id,signal_id,client_order_id,ticker,side,contracts,"
        "price_usd,units,strategy_id,category,status,placed_at,kalshi_order_id,source) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (tid, signal_id, f"c{tid}", ticker, side, 10, 0.5, 1.0, strategy,
         "NBA", status, 1700000000, oid, "kalshi_demo"))


def _seeded_db(tmp_path):
    conn = dbmod.connect(tmp_path / "audit.db")
    e1 = "KXNBAGAME-27JAN01AAABBB"
    _market(conn, f"{e1}-AAA", e1, "KXNBAGAME", "NBA")
    _market(conn, f"{e1}-BBB", e1, "KXNBAGAME", "NBA")
    e2 = "KXSERIECGAME-27JAN03ACCUNI"
    for leg in ("ACC", "UNI", "TIE"):
        _market(conn, f"{e2}-{leg}", e2, "KXSERIECGAME", "Soccer")
    _market(conn, "KXNHLGAME-27JAN01BOSCHI-CHI", "KXNHLGAME-27JAN01BOSCHI",
            "KXNHLGAME", "NHL")
    conn.execute("INSERT INTO games (game_id,league,date,away_team,home_team,status,"
                 "source,verified) VALUES ('gNHL','NHL','2027-01-01','Boston','Chicago',"
                 "'scheduled','espn',0)")
    _signal(conn, 1, f"{e1}-AAA", "yes", "BET")
    _signal(conn, 2, f"{e1}-BBB", "yes", "REJECT")
    _signal(conn, 3, f"{e2}-ACC", "yes", "BET")
    _signal(conn, 4, f"{e1}-BBB", "yes", "BET")
    _signal(conn, 5, "KXNOPE-1-AAA", "yes", "BET")
    _trade(conn, 1, 1, f"{e1}-AAA", "yes", "executed")          # clean
    _trade(conn, 2, 2, f"{e1}-BBB", "no", "resting", strategy="LEGACY")  # REJECT + flip
    _trade(conn, 3, 999, f"{e2}-UNI", "yes", "resting")          # orphan
    _trade(conn, 4, 4, f"{e1}-BBB", "yes", "executed")           # opposing vs t1
    _trade(conn, 5, 3, f"{e2}-ACC", "no", "resting")             # flip on BET signal
    _trade(conn, 6, 5, "KXNOPE-1-AAA", "yes", "resting")         # no market row
    conn.commit()
    return conn


def test_trades_positions_audit_flags(tmp_path):
    conn = _seeded_db(tmp_path)
    audit = trades_positions_audit(conn)
    by_id = {r["trade_id"]: r for r in audit["per_trade"]}
    assert by_id[1]["flags"] == []  # clean BET-correlated trade
    assert "SIGNAL_NOT_BET:REJECT" in by_id[2]["flags"]
    assert "SIGNAL_SIDE_MISMATCH" in by_id[2]["flags"]
    assert "SIGNAL_STRATEGY_DIFFERS" in by_id[2]["flags"]
    assert "ORPHAN_NO_SIGNAL" in by_id[3]["flags"]
    assert "SIGNAL_SIDE_MISMATCH" in by_id[5]["flags"]
    assert "NO_MARKET_ROW" in by_id[6]["flags"]
    assert audit["signal_not_bet"] == 1 and audit["orphan_no_signal"] == 1
    kinds = {e["event_ticker"]: e["classification"] for e in audit["event_findings"]}
    e1 = "KXNBAGAME-27JAN01AAABBB"
    assert kinds[e1] == "OPPOSITE_DIRECTION_REVIEW_ONLY"  # t1 AAA vs t4 BBB
    e2 = "KXSERIECGAME-27JAN03ACCUNI"
    assert kinds[e2] == "UNKNOWN_STRUCTURE_MULTIPLE_OPEN_REVIEW"  # TIE event
    assert audit["hedge_orders_emitted"] == 0
    assert audit["orders_placed"] == 0 and audit["orders_cancelled"] == 0
    conn.close()


def test_coverage_audit_and_candidate_conflict(tmp_path):
    conn = _seeded_db(tmp_path)
    cov = coverage_audit(conn)
    assert cov["NHL"]["markets_total"] >= 1
    assert cov["NHL"]["games_stored"] == 1
    assert cov["Soccer"]["markets_total"] >= 3
    assert cov["MMA"]["readiness"] == "NO_EVIDENCED_MARKETS"
    e1 = "KXNBAGAME-27JAN01AAABBB"
    conflict = candidate_conflict(conn, f"{e1}-AAA", "yes")
    assert conflict["blocked"] is True
    assert set(conflict["existing_trade_ids"]) == {1, 2, 4}
    assert conflict["classification"] == "OPPOSITE_DIRECTION_EXPOSURE_REVIEW_ONLY"
    assert conflict["hedge_orders_emitted"] == 0
    fresh = candidate_conflict(conn, "KXNHLGAME-27JAN01BOSCHI-CHI", "yes")
    assert fresh["blocked"] is False  # market exists, no open trades in event
    conn.close()


# ---------------------------------------------------------------------------
# Legacy-cycle regression (defect #389): BET-only, no flips, event-level dup
# ---------------------------------------------------------------------------

def test_evaluate_candidate_stored_side_mismatch_fails_integrity():
    cfg = Config()
    market = {"yes_bid": 0.40, "yes_ask": 0.42, "open_interest": 500}
    evd = evaluate_candidate(
        cfg, market=market, model_prob=0.40, disagreement=0.02, n_sims=20000,
        mc_stderr=0.0035, market_age_hours=0.0, ratings_age_hours=0.0,
        provenance_ok=True, provenance_reasons=[], exposure_after_fraction=0.0,
        units_used_today=0.0, duplicate_open_order=False, execution_ready=True,
        event_integrity=(True, "ok"), stored_side="yes")
    gates = {g["gate_name"]: g for g in evd["gates"]}
    assert gates["EVENT_INTEGRITY"]["passed"] is False
    assert evd["decision"]["decision"] != "BET"


class _FakeTransport:
    def __init__(self):
        self.orders = []

    def __call__(self, method, url, headers, body):
        if "/portfolio/balance" in url:
            return 200, {"balance": 100000, "portfolio_value": 100000}
        if method == "GET" and "/markets" in url:
            return 200, {"markets": [{
                "ticker": "KXTEST-1", "series_ticker": "KXNBA", "title": "Test game",
                "yes_bid_dollars": "0.40", "yes_ask_dollars": "0.42",
                "close_time": "2026-12-29T00:00:00Z", "status": "active"}]}
        if method == "POST" and "/orders" in url:
            self.orders.append(json.loads(body or b"{}"))
            return 200, {"order": {"order_id": "fake-order-1"}}
        return 404, {"error": "not found"}


def _seed_cycle_root(tmp_path, decision):
    from savehumanity.kalshi_client import KalshiClient  # noqa: F401  (import sanity)
    root = tmp_path
    (root / "data").mkdir(parents=True, exist_ok=True)
    conn = dbmod.connect(root / "data" / "savehumanity.db")
    conn.execute("INSERT INTO games VALUES ('g1','NBA','2026-12-28','2026-12-28T00:00:00Z',"
                 "'AAA','BBB','scheduled',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,"
                 "'https://example.invalid/sched',0,1700000000)")
    conn.execute("INSERT INTO signals (id,ts,game_id,ticker,strategy_id,side,model_prob,"
                 "market_prob,price_usd,ev_per_contract,units,decision,decision_reason,"
                 "created_at) VALUES (1,1700000000,'g1','KXNBAGAME-26DEC28AAABBB-AAA','s','yes',"
                 "0.75,0.41,0.42,0.30,1.0,?,'seed',1700000000)", (decision,))
    conn.execute("INSERT INTO simulations (id,game_id,ts,estimator_a_home_win,"
                 "estimator_b_home_win,disagreement,blended_home_win,market_home_win,"
                 "final_home_win,n_sims,inj_swing,notes) VALUES (1,'g1',1700000000,0.74,"
                 "0.76,0.02,0.75,0.41,0.75,20000,0.0,'seed')")
    for leg in ("AAA", "BBB"):
        conn.execute("INSERT INTO markets (ticker,event_ticker,series_ticker,title,category,"
                     "league,yes_bid,yes_ask,yes_mid,last_price,open_interest,volume,"
                     "close_time,game_id,market_kind,side_team,line,source,retrieved_at,"
                     "price_ranges) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                     (f"KXNBAGAME-26DEC28AAABBB-{leg}", "KXNBAGAME-26DEC28AAABBB",
                      "KXNBAGAME", "Test game", "NBA", "NBA", 0.40, 0.42, 0.41, 0.41,
                      500, 100, "2026-12-29T00:00:00Z", "g1", "fullgame", leg, None,
                      "https://external-api.demo.kalshi.co/trade-api/v2/markets",
                      1798700000, None))
    conn.commit(); conn.close()
    return root


def test_cycle_reject_signal_places_no_order(tmp_path):
    from savehumanity.cycle__sh9531e0ea import run_cycle
    from savehumanity.kalshi_client import KalshiClient
    root = _seed_cycle_root(tmp_path, "REJECT")
    ft = _FakeTransport()
    client = KalshiClient(key_id="test-key", transport=ft, private_key_pem=None)
    summary = run_cycle(root, client=client, execute=True,
                        now_ts=1798700000.0, cfg=Config())
    assert ft.orders == []
    assert summary["orders_placed"] == 0
    assert summary.get("skipped_non_bet_signals", 0) >= 1


def test_cycle_bet_signal_places_one_order_idempotent(tmp_path):
    from savehumanity.cycle__sh9531e0ea import run_cycle
    from savehumanity.kalshi_client import KalshiClient
    root = _seed_cycle_root(tmp_path, "BET")
    ft = _FakeTransport()
    client = KalshiClient(key_id="test-key", transport=ft, private_key_pem=None)
    run_cycle(root, client=client, execute=True, now_ts=1798700000.0, cfg=Config())
    n1 = len(ft.orders)
    assert n1 == 1
    assert json.loads(ft.orders[0]["body"] if isinstance(ft.orders[0], dict)
                      and "body" in ft.orders[0] else json.dumps(ft.orders[0]))
    run_cycle(root, client=client, execute=True, now_ts=1798700000.0, cfg=Config())
    assert len(ft.orders) == n1  # event-level guard: no stacking on re-run

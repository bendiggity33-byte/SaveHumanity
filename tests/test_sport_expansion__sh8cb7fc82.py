"""8-sport expansion (session __sh8cb7fc82, issue #411): registry/models,
payoff-set no-hedge guard, trades<->positions audit, draw-aware
settlement, and the canonical wiring (config/collectors/estimators/
kalshi_markets/pipeline event duplicate). Offline; no network, no keys,
no orders. DB fixtures are in-memory.
"""
from __future__ import annotations

import math

import pytest

from savehumanity import sport_expansion__sh8cb7fc82 as sx


SPORTS = ["NHL", "Soccer", "Tennis", "Golf", "MMA", "Cricket", "Boxing", "Rugby"]


def _conn():
    from savehumanity.db import connect
    return connect(":memory:")


def _insert_market(conn, ticker, event, *, kind="moneyline", side_team=None,
                   game_id=None, series=None):
    conn.execute(
        "INSERT INTO markets(ticker,event_ticker,series_ticker,game_id,"
        "market_kind,side_team,source) VALUES(?,?,?,?,?,?,?)",
        (ticker, event, series or ticker.split("-")[0], game_id, kind,
         side_team, "kalshi_demo"))
    conn.commit()


def _insert_signal(conn, *, ticker, side, decision="BET", strategy="S1"):
    cur = conn.execute(
        "INSERT INTO signals(ts,ticker,strategy_id,side,decision,created_at) "
        "VALUES(0,?,?,?,?,0)", (ticker, strategy, side, decision))
    conn.commit()
    return cur.lastrowid


def _insert_trade(conn, *, ticker, side, signal_id=None, status="resting",
                  strategy="S1", kalshi_order_id="oid-1", contracts=5):
    coid = f"{strategy}|{ticker}|{side}|{status}|{signal_id}"
    cur = conn.execute(
        "INSERT INTO trades(signal_id,client_order_id,ticker,side,contracts,"
        "price_usd,units,strategy_id,status,placed_at,kalshi_order_id,source) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
        (signal_id, coid, ticker, side, contracts, 0.40, 0.25, strategy,
         status, 1.0, kalshi_order_id, "kalshi_demo"))
    conn.commit()
    return cur.lastrowid


# ---------------------------------------------------------------- registry
def test_registry_covers_eight_sports_research_only():
    assert set(sx.SPORT_REGISTRY) == set(SPORTS)
    for meta in sx.SPORT_REGISTRY.values():
        assert meta["emitting"] is False


def test_registry_no_invented_mma_series_and_golf_is_field():
    assert sx.SPORT_REGISTRY["MMA"]["series_evidenced"] == []
    assert sx.SPORT_REGISTRY["MMA"]["binary_payoff_known"] is False
    assert sx.SPORT_REGISTRY["Golf"]["binary_payoff_known"] is False
    assert sx.SPORT_REGISTRY["Boxing"]["binary_payoff_known"] is False
    assert sx.SPORT_REGISTRY["Rugby"]["binary_payoff_known"] is False
    assert sx.SPORT_REGISTRY["NHL"]["binary_payoff_known"] is True
    # KXPREMMATCH is rugby, despite containing the substring "MMA".
    assert sx.SPORT_REGISTRY["Rugby"]["series_evidenced"] == ["KXPREMMATCH"]


# ------------------------------------------------------------------- models
def test_soccer_probs_sum_and_symmetry():
    p = sx.soccer_probs(1.5, 1.0)
    assert p["home"] + p["draw"] + p["away"] == pytest.approx(1.0)
    assert p["home"] > p["draw"] > p["away"] > 0
    sym = sx.soccer_probs(1.0, 1.5)
    assert sym["home"] == pytest.approx(p["away"])
    assert sym["draw"] == pytest.approx(p["draw"])
    equal = sx.soccer_probs(1.2, 1.2)
    assert equal["home"] == pytest.approx(equal["away"])


def test_nhl_probs_no_draw_and_ot_split():
    p = sx.nhl_probs(3.0, 2.5)
    assert p["home_win"] + p["away_win"] == pytest.approx(1.0)
    reg = p["regulation"]
    assert p["home_win"] == pytest.approx(reg["home"] + reg["draw"] * 0.5)
    biased = sx.nhl_probs(2.5, 2.5, home_ot_win_prob_if_tied=0.6)
    assert biased["home_win"] > biased["away_win"]


def test_tennis_match_prob_hierarchy():
    even = sx.tennis_match_prob(0.5, 0.5)
    assert even["p_a_match"] == pytest.approx(0.5, abs=1e-9)
    strong = sx.tennis_match_prob(0.62, 0.55)
    assert strong["p_a_match"] > 0.5
    assert strong["p_a_set"] > 0.5
    # Best-of-5 amplifies a serve edge relative to best-of-3.
    bo5 = sx.tennis_match_prob(0.62, 0.55, best_of=5)
    assert bo5["p_a_match"] > strong["p_a_match"]
    # Game prob sanity: p=0.5 -> 0.5; p=1 -> 1.
    assert sx._tennis_game_prob(0.5) == pytest.approx(0.5)
    assert sx._tennis_game_prob(1.0) == 1.0
    assert sx._tennis_tiebreak_prob(0.5) == pytest.approx(0.5)


def test_golf_field_softmax():
    p = sx.golf_field_probs({"A": 2.0, "B": 1.0, "C": 0.0})
    assert sum(p.values()) == pytest.approx(1.0)
    assert p["A"] > p["B"] > p["C"]
    assert sx.golf_field_probs({"only": 1.0}) is None
    assert sx.golf_field_probs({"A": 1.0, "B": float("nan")}) is None


def test_fight_probs_draw_carveout():
    p = sx.fight_probs(1600, 1600, draw_prob=0.05)
    assert p["a_win"] == pytest.approx(0.475)
    assert p["b_win"] == pytest.approx(0.475)
    assert p["draw"] == pytest.approx(0.05)
    fav = sx.fight_probs(2000, 1600)
    assert fav["a_win"] > 0.7


def test_cricket_and_rugby_margins():
    assert sx.cricket_win_prob(30, 60) == pytest.approx(0.6915, abs=0.001)
    assert sx.cricket_win_prob(0, 60) == pytest.approx(0.5)
    r = sx.rugby_probs(7, 13)
    assert r["home"] + r["draw"] + r["away"] == pytest.approx(1.0)
    assert r["home"] > r["away"] > 0
    even_r = sx.rugby_probs(0, 13)
    assert even_r["draw"] > 0 and even_r["home"] == pytest.approx(even_r["away"])


def test_models_fail_closed_on_bad_input():
    assert sx.soccer_probs(None, 1.0) is None
    assert sx.soccer_probs(-1, 1.0) is None
    assert sx.soccer_probs(1.0, float("inf")) is None
    assert sx.nhl_probs(3, 2, home_ot_win_prob_if_tied=1.5) is None
    assert sx.tennis_match_prob(1.2, 0.5) is None
    assert sx.tennis_match_prob(0.5, 0.5, best_of=4) is None
    assert sx.fight_probs(100, 100, draw_prob=0.9) is None
    assert sx.fight_probs("x", 100) is None
    assert sx.cricket_win_prob(10, 0) is None
    assert sx.rugby_probs(None, 13) is None
    assert sx.golf_field_probs({"A": 1, "B": 2}, temperature=0) is None


# -------------------------------------------------------------------- guard
BIN_EVENT = "KXNBAGAME-26DEC29LACIND"
BIN_LEGS = {BIN_EVENT: {"LAC", "IND"}}
SOCCER_EVENT = "KXSERIECGAME-26DEC29AAABBB"
SOCCER_LEGS = {SOCCER_EVENT: {"AAA", "BBB", "TIE"}}


def test_classify_binary_complements():
    yes_lac = {"ticker": f"{BIN_EVENT}-LAC", "side": "yes"}
    no_ind = {"ticker": f"{BIN_EVENT}-IND", "side": "no"}   # == YES-LAC
    yes_ind = {"ticker": f"{BIN_EVENT}-IND", "side": "yes"}
    assert sx.classify_pair(yes_lac, no_ind, BIN_LEGS) == "SAME_DIRECTION"
    assert sx.classify_pair(yes_lac, yes_ind, BIN_LEGS) == "OPPOSING_EXACT"
    assert sx.classify_pair(yes_lac, {"ticker": f"{BIN_EVENT}-LAC", "side": "no"},
                            BIN_LEGS) == "OPPOSING_EXACT"
    assert sx.classify_pair(yes_lac, yes_lac, BIN_LEGS) == "DUPLICATE_EXACT"


def test_classify_three_leg_soccer_never_binary():
    yes_a = {"ticker": f"{SOCCER_EVENT}-AAA", "side": "yes"}
    yes_tie = {"ticker": f"{SOCCER_EVENT}-TIE", "side": "yes"}
    no_b = {"ticker": f"{SOCCER_EVENT}-BBB", "side": "no"}
    assert sx.classify_pair(yes_a, yes_tie, SOCCER_LEGS) == "EVENT_STACK"
    assert sx.classify_pair(yes_a, no_b, SOCCER_LEGS) == "EVENT_STACK_PARTIAL"
    other_event = {"ticker": f"{BIN_EVENT}-LAC", "side": "yes"}
    assert sx.classify_pair(yes_a, other_event, BIN_LEGS) == "DIFFERENT_EVENT"
    # Same event but legs not supplied for it -> fail closed, not a guess.
    assert sx.classify_pair(yes_a, no_b, BIN_LEGS) == "UNKNOWN_RULES"


def test_classify_unknown_rules_fail_closed():
    a = {"ticker": "KXUNKNOWN-AAA", "side": "yes"}
    b = {"ticker": "KXUNKNOWN-BBB", "side": "yes"}
    assert sx.classify_pair(a, b, {}) == "UNKNOWN_RULES"
    assert sx.classify_pair(a, b, None) == "UNKNOWN_RULES"


def test_classify_boxing_two_leg_is_stack_not_complement():
    ev = "KXBOXING-26DEC31AAAABBBB"
    legs = {ev: {"AAAA", "BBBB"}}
    a = {"ticker": f"{ev}-AAAA", "side": "yes"}
    b = {"ticker": f"{ev}-BBBB", "side": "yes"}
    # Draw possible -> disjoint, not exact complements.
    assert sx.classify_pair(a, b, legs) == "EVENT_STACK"
    # But opposite sides of the SAME ticker are always exact complements.
    assert sx.classify_pair(a, {"ticker": f"{ev}-AAAA", "side": "no"}, legs) \
        == "OPPOSING_EXACT"


def test_pre_trade_check_refuses_any_same_event_and_never_suggests_hedge():
    open_trades = [{"id": 14, "ticker": f"{BIN_EVENT}-LAC", "side": "yes"}]
    verdict = sx.pre_trade_check(f"{BIN_EVENT}-IND", "yes", open_trades, BIN_LEGS)
    assert verdict["allowed"] is False
    assert verdict["conflicts"][0]["trade_id"] == 14
    assert "hedge" in verdict["reason"].casefold()
    assert "do not" in verdict["reason"].casefold()
    # Unknown rules also refuse (other agent's unknown position may exist).
    verdict2 = sx.pre_trade_check("KXUNKNOWN-BBB", "yes",
                                  [{"id": 9, "ticker": "KXUNKNOWN-AAA",
                                    "side": "yes"}], {})
    assert verdict2["allowed"] is False
    clear = sx.pre_trade_check(f"{BIN_EVENT}-IND", "yes", [], BIN_LEGS)
    assert clear["allowed"] is True


# -------------------------------------------------------------------- audit
def test_audit_flags_reject_flip_and_opposing_review_only():
    conn = _conn()
    _insert_market(conn, f"{BIN_EVENT}-LAC", BIN_EVENT)
    _insert_market(conn, f"{BIN_EVENT}-IND", BIN_EVENT)
    bet_sig = _insert_signal(conn, ticker=f"{BIN_EVENT}-LAC", side="yes")
    rej_sig = _insert_signal(conn, ticker=f"{BIN_EVENT}-IND", side="yes",
                             decision="REJECT")
    _insert_trade(conn, ticker=f"{BIN_EVENT}-LAC", side="yes",
                  signal_id=bet_sig, status="executed")
    _insert_trade(conn, ticker=f"{BIN_EVENT}-IND", side="yes",
                  signal_id=rej_sig, status="resting")
    audit = sx.audit_trades_positions(conn)
    by_id = {t["id"]: t for t in audit["trades"]}
    assert by_id[2]["findings"] == ["REJECT_LINKED"]
    assert audit["event_conflicts"] and \
        audit["event_conflicts"][0]["classification"] == "OPPOSING_EXACT"
    assert audit["orders_emitted"] == 0
    assert audit["hedge_orders_emitted"] == 0
    assert audit["cancels_emitted"] == 0
    assert "UNVERIFIED" in audit["summary"]["exchange_correlation"]


def test_audit_side_flip_vs_signal():
    conn = _conn()
    _insert_market(conn, f"{BIN_EVENT}-DAL", BIN_EVENT)
    sig = _insert_signal(conn, ticker=f"{BIN_EVENT}-DAL", side="yes")
    _insert_trade(conn, ticker=f"{BIN_EVENT}-DAL", side="no", signal_id=sig)
    audit = sx.audit_trades_positions(conn)
    assert "SIDE_FLIP_VS_SIGNAL" in audit["trades"][0]["findings"]


def test_audit_exchange_snapshot_correlation():
    conn = _conn()
    _insert_market(conn, f"{BIN_EVENT}-LAC", BIN_EVENT)
    _insert_market(conn, f"{BIN_EVENT}-IND", BIN_EVENT)
    sig = _insert_signal(conn, ticker=f"{BIN_EVENT}-LAC", side="yes")
    _insert_trade(conn, ticker=f"{BIN_EVENT}-LAC", side="yes",
                  signal_id=sig, status="executed")
    _insert_trade(conn, ticker=f"{BIN_EVENT}-IND", side="yes",
                  signal_id=sig, status="resting")
    positions = [{"ticker": f"{BIN_EVENT}-IND", "side": "yes", "quantity": 7}]
    orders = []
    audit = sx.audit_trades_positions(conn, positions=positions,
                                      open_orders=orders)
    by_id = {t["id"]: t for t in audit["trades"]}
    assert "NO_CORRELATING_POSITION" in by_id[1]["findings"]
    assert "NO_CORRELATING_OPEN_ORDER" in by_id[2]["findings"]
    codes = {s["code"] for s in audit["snapshot_findings"]}
    assert "POSITION_WITHOUT_TRADE" in codes  # other agent's filled position
    assert audit["summary"]["exchange_correlation"] == "SNAPSHOT_CHECKED"


def test_coverage_audit_counts():
    conn = _conn()
    _insert_market(conn, "KXNHLGAME-27JAN01FLANSH-FLA", "KXNHLGAME-27JAN01FLANSH")
    _insert_market(conn, "KXBOXING-26DEC31AAAAAA-BBBB", "KXBOXING-26DEC31AAAAAA")
    cov = sx.coverage_audit(conn)
    assert cov["NHL"]["markets"] == 1
    assert cov["Boxing"]["markets"] == 1
    assert cov["MMA"]["markets"] == 0
    assert all(v["emitting"] is False for v in cov.values())


# ------------------------------------------------------- draw-aware settle
def _settle_game(conn, *, home="Home FC", away="Away FC", hs=1, as_=1):
    conn.execute(
        "INSERT INTO games(game_id,league,date,away_team,home_team,status,"
        "away_score,home_score,source,verified) VALUES(?,?,?,?,?,?,?,?,?,?)",
        ("G1", "Soccer", "2026-12-29", away, home, "final", as_, hs,
         "official", 1))
    conn.commit()


def _moneyline_trade(conn, *, ticker, side, side_team):
    _insert_market(conn, ticker, ticker.rsplit("-", 1)[0],
                   side_team=side_team, game_id="G1")
    cur = conn.execute(
        "INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,"
        "units,strategy_id,status,placed_at,kalshi_order_id,source) VALUES"
        "(?,?,?,?,?,?,?,?,?,?,?)",
        (f"{ticker}|{side}", ticker, side, 10, 0.40, 0.25, "S1", "executed",
         1.0, "oid", "kalshi_demo"))
    conn.commit()
    return cur.lastrowid


def test_draw_does_not_pay_away_leg():
    from savehumanity.settlement import settle_ready_trades
    conn = _conn()
    _settle_game(conn)  # 1-1 draw
    _moneyline_trade(conn, ticker="KXGAME-E1-AWAY", side="yes",
                     side_team="Away FC")
    _moneyline_trade(conn, ticker="KXGAME-E1-DRAW", side="yes",
                     side_team="Draw")
    _moneyline_trade(conn, ticker="KXGAME-E1-HOME", side="yes",
                     side_team="Home FC")
    _moneyline_trade(conn, ticker="KXGAME-E1-HOMEN", side="no",
                     side_team="Home FC")
    out = {r["ticker"]: r["outcome"] for r in settle_ready_trades(conn)}
    assert out["KXGAME-E1-AWAY"] == "loss"    # pre-fix bug paid this as a win
    assert out["KXGAME-E1-DRAW"] == "win"
    assert out["KXGAME-E1-HOME"] == "loss"
    assert out["KXGAME-E1-HOMEN"] == "win"    # NO-home wins on a draw


def test_draw_leg_loses_when_away_wins_and_unknown_team_waits():
    from savehumanity.settlement import settle_ready_trades
    conn = _conn()
    _settle_game(conn, hs=0, as_=2)
    _moneyline_trade(conn, ticker="KXGAME-E2-DRAW", side="yes",
                     side_team="Tie")
    _moneyline_trade(conn, ticker="KXGAME-E2-UNK", side="yes",
                     side_team="Mystery FC")
    _moneyline_trade(conn, ticker="KXGAME-E2-AWAY", side="yes",
                     side_team="Away FC")
    out = {r["ticker"]: r["outcome"] for r in settle_ready_trades(conn)}
    assert out["KXGAME-E2-DRAW"] == "loss"    # pre-fix bug paid this as a win
    assert out["KXGAME-E2-AWAY"] == "win"
    assert "KXGAME-E2-UNK" not in out        # unverifiable: stays open


# ---------------------------------------------------------- canonical wiring
def test_config_sixth_wave_and_frozen_guards():
    from savehumanity.config import Config, categorize_series
    cfg = Config()
    assert categorize_series("KXBOXING-26DEC31AAAAAA-BBBB", cfg) == "Boxing"
    assert categorize_series("KXPREMMATCH-26DEC28NORHAR-NOR", cfg) == "Rugby"
    assert categorize_series("KXPGATOUR-MAST27-BKOE", cfg) == "Golf"
    assert categorize_series("KXSERIECGAME-26DEC29AAABBB-TIE", cfg) == "Soccer"
    assert categorize_series("KXNHLGAME-27JAN01FLANSH-FLA", cfg) == "NHL"
    # Frozen guards must not regress:
    assert categorize_series("KXGOLD-26DEC29", cfg) == "Commodities"
    assert categorize_series("KXQUICKSETTLE-1", cfg) == "Other"
    assert categorize_series("KXWT20MATCH-26DEC26AAA", cfg) == "Cricket"
    assert categorize_series("KXLOWE-26", cfg) == "Companies"


def test_estimators_priors_present():
    from savehumanity.estimators import MARGIN_SD, PYTH_EXPONENT
    for lg in ("NHL", "Soccer", "Rugby", "Cricket"):
        assert MARGIN_SD[lg] > 0
        assert PYTH_EXPONENT[lg] > 0


def test_collectors_sport_map_tierb_and_absent_by_design():
    from savehumanity.collectors import SPORT_MAP
    assert SPORT_MAP["NHL"] == ("hockey", "nhl")
    assert SPORT_MAP["SOCCER_EPL"] == ("soccer", "eng.1")
    assert SPORT_MAP["TENNIS_ATP"] == ("tennis", "atp")
    assert SPORT_MAP["GOLF_PGA"] == ("golf", "pga")
    assert SPORT_MAP["MMA_UFC"] == ("mma", "ufc")
    joined = " ".join(seg for pair in SPORT_MAP.values() for seg in pair)
    assert "boxing" not in joined and "rugby" not in joined \
        and "cricket" not in joined


def test_kalshi_markets_league_and_fullgame_series():
    from savehumanity.kalshi_markets import (SPORTS_FULLGAME_SERIES,
                                             league_for)
    assert league_for("KXNHLGAME", "KXNHLGAME-27JAN01FLANSH-FLA") == "NHL"
    assert league_for("KXBOXING", "KXBOXING-26DEC31AAAAAA-BBBB") == "Boxing"
    assert league_for("KXPREMMATCH", "x") == "Rugby"
    assert league_for("KXT20MATCH", "x") == "Cricket"
    assert league_for("KXUFCUNKNOWN", "x") is None  # MMA: nothing invented
    for s in ("KXNHLGAME", "KXSERIECGAME", "KXMYSLGAME", "KXINDSLGAME",
              "KXHKPLGAME"):
        assert s in SPORTS_FULLGAME_SERIES


def test_pipeline_event_duplicate_guard_blocks_second_strategy():
    """_emit_signal must treat an open trade on the same game (any
    strategy, any leg) as duplicate_open_order — the RISK gate fails and
    no second, potentially opposing, order is placed (#389 lane).
    """
    import inspect
    from savehumanity import pipeline
    src = inspect.getsource(pipeline._emit_signal)
    assert "m.game_id = ?" in src
    assert "OPEN_TRADE_STATUSES" in src
    # Behavioural check of the same SQL shape against an open opposing
    # trade from a DIFFERENT strategy id.
    from savehumanity.db import OPEN_TRADE_STATUSES, open_status_sql
    conn = _conn()
    _insert_market(conn, f"{BIN_EVENT}-IND", BIN_EVENT, game_id="G1")
    _insert_trade(conn, ticker=f"{BIN_EVENT}-IND", side="yes",
                  status="executed", strategy="OTHER-AGENT-STRATEGY")
    hit = conn.execute(
        "SELECT 1 FROM trades t JOIN markets m ON m.ticker = t.ticker "
        "WHERE m.game_id = ? AND " + open_status_sql(column="t.status") + " LIMIT 1",
        ("G1", *OPEN_TRADE_STATUSES)).fetchone()
    assert hit is not None


def test_no_real_money_unchanged():
    from savehumanity.config import ALLOW_REAL_MONEY
    assert ALLOW_REAL_MONEY is False

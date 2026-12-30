"""Session arena/71904ce6 (claim #386): expanded-sports coverage.

Offline only: pure models, config/collector/estimator mappings, read-only
audits over throwaway DBs, and the pipeline event-duplicate guard. No
network, no orders — the position audit must never emit a hedge order.
"""
import pytest

from savehumanity import db as dbmod
from savehumanity.config import Config, categorize_series
from savehumanity import collectors
from savehumanity.estimators import MARGIN_SD, PYTH_EXPONENT, estimator_a
from savehumanity.kalshi_markets import (EXPANDED_SPORTS_RESOLUTION_SERIES,
                                         RESEARCH_RESOLUTION_SERIES, league_for)
from savehumanity.sport_expansion import (SPORT_REGISTRY, coverage_audit,
                                          cricket_total_over_prob,
                                          fight_win_prob, golf_field_probs,
                                          nhl_probs, position_audit,
                                          rugby_probs, soccer_probs,
                                          tennis_game_prob, tennis_match_prob)

CFG = Config()


# --------------------------------------------------------------- categorize
@pytest.mark.parametrize("ticker,expected", [
    ("KXPGATOUR-26APR09", "Golf"),          # "Masters Tournament: Brooks Koepka wins"
    ("KXPREMMATCH-26DEC28NORHAR-NOR", "Rugby"),  # Northampton Saints / Harlequins
    ("KXBOXING-26DEC28-X", "Boxing"),       # "Kazuto Ioka wins"
    ("KXSIXKINGSMATCH-26OCT-X", "Tennis"),  # "Alexander Zverev wins"
    ("KXWODIMATCH-26DEC28-X", "Cricket"),   # Women's ODI
    ("KXSERIECGAME-26DEC28-X", "Soccer"),   # Serie C incl. "Tie is the result"
    ("KXNHLGAME-26DEC28ANADET-ANA", "NHL"),
    ("KXITFMATCH-26DEC28-X", "Tennis"),
    ("KXT20MATCH-26DEC28-X", "Cricket"),
    ("KXUFC-27JAN01-X", "MMA"),             # token fallback (no evidenced series yet)
    ("KXATP-27JAN01-X", "Tennis"),          # token fallback
    ("KXGOLF-27JAN01-X", "Golf"),           # token fallback (GOLF != GOLD)
    # Frozen / collision guards — must NOT move:
    ("KXGOLD-26", "Commodities"),
    ("KXQUICKSETTLE-26", "Other"),
    ("KXWT20-26DEC28-X", "Cricket"),
    ("KXLOWTNYC-26DEC28", "Weather"),
    ("KXNBAGAME-26DEC28LACIND-LAC", "NBA"),
])
def test_categorize_expanded_sports(ticker, expected):
    assert categorize_series(ticker, CFG) == expected


def test_registry_covers_eight_sports_honestly():
    assert set(SPORT_REGISTRY) == {"NHL", "Soccer", "Tennis", "Golf", "MMA",
                                   "Cricket", "Boxing", "Rugby"}
    assert SPORT_REGISTRY["MMA"]["evidenced_series"] == ()  # NO_EVIDENCE, nothing invented
    assert SPORT_REGISTRY["Boxing"]["evidenced_series"] == ("KXBOXING",)
    assert SPORT_REGISTRY["Cricket"]["espn_segment"] is None  # no guessed segment


# ----------------------------------------------------------------- estimators
def test_expanded_margin_priors_present_and_wired():
    for lg in ("NHL", "Soccer", "Rugby", "Cricket"):
        assert lg in MARGIN_SD and lg in PYTH_EXPONENT
    home = {"games_played": 20, "points_for": 64, "points_against": 52, "wins": 13, "losses": 7}
    away = {"games_played": 20, "points_for": 55, "points_against": 58, "wins": 9, "losses": 11}
    out = estimator_a(home, away, "NHL", 0.55)
    assert out["sd"] == MARGIN_SD["NHL"] == pytest.approx(2.7)
    assert 0.5 < out["home_win_prob"] < 0.95


# ----------------------------------------------------------------- collectors
def test_sport_map_expanded_segments():
    assert collectors.SPORT_MAP["NHL"] == ("hockey", "nhl")
    assert collectors.SPORT_MAP["EPL"] == ("soccer", "eng.1")
    assert collectors.SPORT_MAP["UFC"] == ("mma", "ufc")
    for absent in ("BOXING", "RUGBY", "CRICKET"):
        assert absent not in collectors.SPORT_MAP  # no verified segment; not guessed


def _standings_pf_pa():
    def e(name, pf, pa):
        return {"team": {"displayName": name, "id": "9"},
                "stats": [{"name": "wins", "value": 3}, {"name": "losses", "value": 2},
                          {"name": "avgPointsFor", "value": pf},
                          {"name": "avgPointsAgainst", "value": pa}]}
    return {"entries": [e("Alpha", 3.4, 2.6), e("Beta", 2.9, 3.1)]}


def test_parse_team_lines_no_basketball_defaults_for_hockey():
    lines = collectors.parse_espn_team_lines(_standings_pf_pa(), "NHL")
    assert lines["Alpha"]["pf"] == pytest.approx(3.4) and lines["Alpha"]["games"] == 5
    assert "p_two_pt_make" not in lines["Alpha"]  # no fabricated shooting profile
    assert "drives_per_game" not in lines["Alpha"]


def test_parse_team_lines_keeps_nba_defaults():
    lines = collectors.parse_espn_team_lines(_standings_pf_pa(), "NBA")
    assert lines["Alpha"]["p_two_pt_make"] == pytest.approx(0.36)


# --------------------------------------------------------------- kalshi series
def test_league_for_expanded():
    assert league_for("KXNHLGAME", "") == "NHL"
    assert league_for("KXBOXING", "") == "Boxing"
    assert league_for("KXPGATOUR", "") == "Golf"
    assert league_for("KXPREMMATCH", "") == "Rugby"
    assert league_for("KXSIXKINGSMATCH", "") == "Tennis"
    assert league_for("KXWT20", "") == "Cricket"
    assert league_for("KXUNKNOWN", "KXUNKNOWN-X") is None


def test_expanded_resolution_series_are_swept_by_default():
    assert "KXNHLGAME" in EXPANDED_SPORTS_RESOLUTION_SERIES
    assert set(EXPANDED_SPORTS_RESOLUTION_SERIES) <= set(RESEARCH_RESOLUTION_SERIES)
    assert "KXSERIECGAME" in RESEARCH_RESOLUTION_SERIES


# ---------------------------------------------------------------------- models
def test_soccer_poisson_symmetric_and_skewed():
    even = soccer_probs(1.4, 1.4)
    assert even["p_home"] == pytest.approx(even["p_away"])
    assert even["p_home"] + even["p_draw"] + even["p_away"] == pytest.approx(1.0, abs=1e-9)
    assert 0.15 < even["p_draw"] < 0.35
    strong = soccer_probs(2.6, 0.7)
    assert strong["p_home"] > 0.75 and strong["p_btts"] < even["p_btts"] + 0.3


def test_models_return_none_on_missing_inputs():
    assert soccer_probs(None, 1.0) is None
    assert soccer_probs(0, 1.0) is None
    assert nhl_probs(3.0, None) is None
    assert nhl_probs(3.0, 2.8, ot_home_share=1.5) is None
    assert tennis_match_prob(1.2) is None
    assert tennis_game_prob(0) is None
    assert golf_field_probs({"Solo": 10.0}) is None
    assert golf_field_probs({"A": 1.0, "B": None}) is None
    assert fight_win_prob(None, 1500) is None
    assert cricket_total_over_prob(320, 0, 300) is None
    assert rugby_probs(0, -1) is None


def test_nhl_ot_resolves_draw_mass():
    out = nhl_probs(3.0, 2.9, ot_home_share=1.0)
    assert out["p_home_final"] == pytest.approx(
        out["p_home_regulation"] + out["p_draw_regulation"])
    assert out["p_home_final"] + out["p_away_final"] == pytest.approx(1.0, abs=1e-9)
    neutral = nhl_probs(3.0, 2.9, ot_home_share=0.5)
    assert neutral["p_home_final"] < out["p_home_final"]


def test_tennis_ladder_monotonic_and_fair():
    assert tennis_game_prob(0.5) == pytest.approx(0.5, abs=1e-9)
    m50 = tennis_match_prob(0.5, best_of=3)
    assert m50["p_match"] == pytest.approx(0.5, abs=1e-9)
    m60 = tennis_match_prob(0.60, best_of=3)
    assert 0.5 < m60["p_game"] < m60["p_set"] < m60["p_match"] < 1.0
    m60_bo5 = tennis_match_prob(0.60, best_of=5)
    assert m60_bo5["p_match"] > m60["p_match"]  # longer format amplifies edge


def test_golf_softmax_and_fight_logistic():
    probs = golf_field_probs({"A": 10.0, "B": 10.0, "C": 10.0})
    assert probs == pytest.approx({"A": 1 / 3, "B": 1 / 3, "C": 1 / 3}, abs=1e-9)
    skewed = golf_field_probs({"A": 12.0, "B": 10.0})
    assert skewed["A"] > 0.85
    assert fight_win_prob(1500, 1500) == pytest.approx(0.5)
    assert fight_win_prob(1900, 1500) == pytest.approx(10 / 11, abs=1e-9)
    assert fight_win_prob(1100, 1500) == pytest.approx(1 / 11, abs=1e-9)


def test_cricket_and_rugby_normals():
    assert cricket_total_over_prob(340, 60, 340) == pytest.approx(0.5, abs=1e-9)
    assert cricket_total_over_prob(340, 60, 280) > 0.8
    even = rugby_probs(0, 13.0)
    assert even["p_home"] == pytest.approx(even["p_away"])
    assert 0.02 < even["p_draw"] < 0.05
    strong = rugby_probs(13, 13.0)
    assert strong["p_home"] == pytest.approx(0.84, abs=0.02)
    assert strong["p_home"] + strong["p_draw"] + strong["p_away"] == pytest.approx(1.0, abs=1e-9)


# ---------------------------------------------------------------------- audits
def _seed_audit_db(tmp_path):
    conn = dbmod.connect(tmp_path / "audit.db")

    def market(ticker, event, series, category, league=None):
        conn.execute(
            "INSERT INTO markets(ticker,event_ticker,series_ticker,title,category,league,source) "
            "VALUES(?,?,?,?,?,?,?)",
            (ticker, event, series, f"{series} title", category, league, "kalshi_demo"))

    market("KXNHLGAME-27JAN01ANADET-ANA", "KXNHLGAME-27JAN01ANADET", "KXNHLGAME", "NHL", "NHL")
    market("KXNHLGAME-27JAN01ANADET-DET", "KXNHLGAME-27JAN01ANADET", "KXNHLGAME", "NHL", "NHL")
    # Boxing stored under stale "Other" — computed category must still find it.
    market("KXBOXING-27JAN01-X", "KXBOXING-27JAN01", "KXBOXING", "Other", None)
    conn.execute(
        "INSERT INTO games(game_id,league,date,away_team,home_team,status,source,verified) "
        "VALUES('ESPN-NHL-1','NHL','2027-01-01','Detroit','Anaheim','scheduled','espn',0)")
    conn.commit()
    return conn


def test_coverage_audit_readonly_counts(tmp_path):
    conn = _seed_audit_db(tmp_path)
    before = conn.execute("SELECT COUNT(*) FROM markets").fetchone()[0]
    audit = coverage_audit(conn)
    assert audit["orders_placed"] == 0 and audit["hedge_orders_emitted"] == 0
    nhl = audit["sports"]["NHL"]
    assert nhl["markets"] == 2 and nhl["games"] == 1
    assert nhl["readiness"] == "PARTIAL_MODEL_INPUTS"
    boxing = audit["sports"]["Boxing"]
    assert boxing["markets"] == 1  # found via computed category despite stored Other
    assert boxing["stored_other_awaiting_remap"] == 1
    assert boxing["readiness"] == "MARKETS_ONLY_NO_MODEL_INPUTS"
    assert audit["sports"]["MMA"]["readiness"] == "NO_EVIDENCED_MARKETS"
    assert conn.execute("SELECT COUNT(*) FROM markets").fetchone()[0] == before  # no writes
    conn.close()


def _signal(conn, sid, ticker, side, decision):
    conn.execute(
        "INSERT INTO signals(id,ts,game_id,ticker,strategy_id,side,model_prob,market_prob,"
        "price_usd,ev_per_contract,units,decision,created_at) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (sid, 1.0, "G", ticker, "SH-TEST", side, 0.6, 0.5, 0.5, 0.05, 0.25, decision, 1.0))


def _trade(conn, tid, sid, ticker, side, units=0.25, status="resting"):
    conn.execute(
        "INSERT INTO trades(id,signal_id,client_order_id,ticker,side,contracts,price_usd,"
        "units,strategy_id,status,source) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
        (tid, sid, f"COID-{tid}", ticker, side, 10, 0.5, units, "SH-TEST", status, "mock"))


def _pair_event(conn, event="KXNBAGAME-27JAN01ATLATL"):
    for suf in ("ATL", "BOS"):
        conn.execute(
            "INSERT INTO markets(ticker,event_ticker,series_ticker,title,category,league,source) "
            "VALUES(?,?,?,?,?,?,?)",
            (f"{event}-{suf}", event, "KXNBAGAME", f"{suf} wins", "NBA", "NBA", "kalshi_demo"))


def test_position_audit_clean_bet_correlates(tmp_path):
    conn = _seed_audit_db(tmp_path)
    _pair_event(conn)
    _signal(conn, 1, "KXNBAGAME-27JAN01ATLATL-ATL", "yes", "BET")
    _trade(conn, 1, 1, "KXNBAGAME-27JAN01ATLATL-ATL", "yes")
    conn.commit()
    audit = position_audit(conn)
    assert audit["trades_total"] == 1 and audit["flagged_trade_count"] == 0
    assert audit["trades_with_correlating_bet_signal"] == 1
    assert audit["hedge_opposite_events"] == 0 and audit["event_flags"] == []
    conn.close()


def test_position_audit_flags_reject_orphan_and_side_flip(tmp_path):
    conn = _seed_audit_db(tmp_path)
    _pair_event(conn)
    _signal(conn, 2, "KXNBAGAME-27JAN01ATLATL-ATL", "yes", "REJECT")
    _trade(conn, 2, 2, "KXNBAGAME-27JAN01ATLATL-BOS", "no")  # other agent's cycle pattern
    _trade(conn, 3, 999, "KXNBAGAME-27JAN01ATLATL-ATL", "yes")  # orphan: signal row absent
    conn.commit()
    audit = position_audit(conn)
    by_id = {f["trade_id"]: f["flags"] for f in audit["flagged_trades"]}
    assert by_id[2] == ["SIGNAL_REJECT", "SIDE_MISMATCH", "TICKER_MISMATCH"]
    assert by_id[3] == ["NO_SIGNAL"]
    assert audit["orders_placed"] == 0 and audit["hedge_orders_emitted"] == 0
    conn.close()


def test_position_audit_duplicate_same_direction_is_not_a_hedge(tmp_path):
    conn = _seed_audit_db(tmp_path)
    _pair_event(conn)
    _signal(conn, 1, "EV-ATL", "yes", "BET")
    _trade(conn, 1, 1, "KXNBAGAME-27JAN01ATLATL-ATL", "yes", units=0.5, status="executed")
    _trade(conn, 2, 1, "KXNBAGAME-27JAN01ATLATL-BOS", "no", units=0.25)  # NO-BOS == YES-ATL
    conn.commit()
    audit = position_audit(conn)
    assert audit["hedge_opposite_events"] == 0
    assert audit["duplicate_exposure_events"] == 1
    flag = audit["event_flags"][0]
    assert flag["flag"] == "DUPLICATE_EXPOSURE" and flag["units_total"] == pytest.approx(0.75)
    assert flag["action"] == "REVIEW_ONLY_NO_AUTOMATIC_HEDGE"
    conn.close()


def test_position_audit_hedge_opposite_flagged_never_offset(tmp_path):
    conn = _seed_audit_db(tmp_path)
    _pair_event(conn)
    _signal(conn, 1, "EV-ATL", "yes", "BET")
    _trade(conn, 1, 1, "KXNBAGAME-27JAN01ATLATL-ATL", "yes", units=1.0, status="executed")
    _trade(conn, 2, 1, "KXNBAGAME-27JAN01ATLATL-BOS", "yes", units=0.25)  # opposing exposure
    conn.commit()
    before = conn.execute("SELECT COUNT(*) FROM trades").fetchone()[0]
    audit = position_audit(conn)
    assert audit["hedge_opposite_events"] == 1
    assert audit["event_flags"][0]["flag"] == "HEDGE_OPPOSITE"
    assert audit["event_flags"][0]["action"] == "REVIEW_ONLY_NO_AUTOMATIC_HEDGE"
    assert audit["hedge_orders_emitted"] == 0 and audit["orders_placed"] == 0
    # audit is a pure SELECT pass: no compensating trade appeared
    assert conn.execute("SELECT COUNT(*) FROM trades").fetchone()[0] == before
    conn.close()


# ------------------------------------------------------------ pipeline guard
def test_pipeline_emit_blocks_second_position_in_same_event(tmp_path, monkeypatch):
    """Another agent's resting ticket on either leg must stop _emit_signal
    from stacking (or hedging) a second correlating position."""
    from savehumanity import pipeline
    from savehumanity.kalshi_client import KalshiClient, MockKalshiTransport

    conn = dbmod.connect(tmp_path / "guard.db")
    _pair_event(conn)
    _signal(conn, 1, "KXNBAGAME-27JAN01ATLATL-ATL", "yes", "BET")
    _trade(conn, 1, 1, "KXNBAGAME-27JAN01ATLATL-ATL", "yes", status="resting")
    conn.commit()

    sent = []
    real_place = KalshiClient.place_order

    def spy_place(self, **kw):
        sent.append(kw)
        return real_place(self, **kw)

    monkeypatch.setattr(KalshiClient, "place_order", spy_place)
    client = KalshiClient(transport=MockKalshiTransport())
    summary = {"signals": 0, "bets": 0, "rejections": 0, "errors": [],
               "kalshi_authenticated": True, "duplicate_signals_skipped": 0}
    pipeline._emit_signal(
        conn, CFG, game={"game_id": "G-NEW", "league": "NBA"},
        ticker="KXNBAGAME-27JAN01ATLATL-ATL", strategy_id="SH-OTHER-STRAT",
        side="yes", p_final=0.75, market_p=0.50, price=0.50, disagreement=0.01,
        luck_z=0.0, n_sims=20000, mc_stderr=0.003, injury_swing=0.0,
        relied_out=False, spread=0.02, open_interest=5000,
        freshness={"schedule": 1.0, "stats": 1.0, "injuries": 1.0, "market": 0.1},
        provenance_ok=True, kalshi_client=client, summary=summary,
        mode="mock", sim=None)
    # RISK_LIMITS hard gate sees duplicate_open_order=True -> decision != BET
    assert sent == [], "no order may be sent against an occupied event"
    assert summary["bets"] == 0
    assert conn.execute("SELECT COUNT(*) FROM trades").fetchone()[0] == 1
    gate = conn.execute(
        "SELECT passed FROM validation_gates vg JOIN signals s ON s.id=vg.signal_id "
        "WHERE s.strategy_id='SH-OTHER-STRAT' AND vg.gate_name='RISK_LIMITS'").fetchone()
    assert gate is not None and gate[0] == 0
    conn.close()

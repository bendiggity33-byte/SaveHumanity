"""League expansion 2026-12-29 (session arena/04912d8c).

Pins the new sports coverage (NHL, soccer, tennis, golf, MMA, cricket,
boxing, rugby) at three levels:

1. Pure models (sport_models): symmetry/monotonicity/hand-checked values,
   and None-on-missing-input discipline.
2. Registry consistency: league_registry.LEAGUES must agree with the
   wirings it claims (collectors SPORT_MAP, sports_data Tier-B leagues,
   estimators tables, market_slate series/code-feed maps, config
   categorisation, category_gates geo-block set) — drift fails here.
3. Behaviour: the real nested ESPN teams payload shape unwraps to club
   codes, NHL standings goal stats parse into team lines, and an
   NHL two-leg demo event builds a slate game end-to-end offline.

No network, no credentials (demo-only posture unchanged).
"""
import datetime as _dt
import time

import pytest

from savehumanity import db as dbmod
from savehumanity import market_slate as ms
from savehumanity import sport_models as sm
from savehumanity.collectors import SPORT_MAP, parse_espn_team_lines
from savehumanity.config import Config, categorize_series
from savehumanity.estimators import MARGIN_SD, PYTH_EXPONENT
from savehumanity.league_registry import EXPANSION_SPORTS, LEAGUES
from savehumanity.market_slate import build_market_slate
from savehumanity.sports_data import (
    ESPN_TIERB_LEAGUES,
    record_ingestion,
    upsert_team_abbreviations,
)


# ---------------------------------------------------------------------------
# 1. Pure models
# ---------------------------------------------------------------------------

def test_soccer_symmetric_and_draw_mass():
    r = sm.soccer_probs(1.3, 1.3)
    assert r is not None
    assert r["home"] == pytest.approx(r["away"])
    # Hand-checkable: sum_k Poisson(1.3)_k^2 ~= 0.264.
    assert r["draw"] == pytest.approx(0.264, abs=0.005)
    assert r["home"] + r["draw"] + r["away"] == pytest.approx(1.0)


def test_soccer_strong_home_and_invalid():
    r = sm.soccer_probs(2.2, 0.8)
    assert r["home"] > 0.65 and r["home"] > r["draw"] > r["away"]
    assert sm.soccer_probs(None, 1.0) is None
    assert sm.soccer_probs(1.0, -0.5) is None


def test_hockey_ot_resolution_sums_to_one():
    r = sm.hockey_probs(3.0, 3.0)
    assert r["home"] == pytest.approx(0.5, abs=1e-9)
    assert r["home"] + r["away"] == pytest.approx(1.0)
    assert 0.1 < r["regulation_tie"] < 0.25
    tipped = sm.hockey_probs(3.0, 3.0, ot_home_win_prob=1.0)
    assert tipped["home"] == pytest.approx(0.5 + r["regulation_tie"] / 2, abs=0.01)
    assert sm.hockey_probs(3.0, 3.0, ot_home_win_prob=1.5) is None


def test_rugby_draw_band_and_invalid():
    even = sm.rugby_probs(0.0)
    assert even["home"] == pytest.approx(even["away"])
    assert 0.02 < even["draw"] < 0.04  # ~2.8% at sd=14 (documented prior)
    assert sm.rugby_probs(7.0)["home"] > 0.65
    assert sm.rugby_probs(0.0, margin_sd=0) is None
    assert sm.rugby_probs(None) is None


def test_cricket_chase_bounds_and_invalid():
    cruising = sm.cricket_chase_probs(5, 12, 8, expected_runs_per_ball=1.4)
    assert cruising["p_chase_win"] > 0.99
    hopeless = sm.cricket_chase_probs(300, 6, 2, expected_runs_per_ball=1.4)
    assert hopeless["p_chase_win"] < 0.001
    tight = sm.cricket_chase_probs(30, 18, 6, expected_runs_per_ball=1.55)
    s = tight["p_chase_win"] + tight["p_tie"] + tight["p_chase_loss"]
    assert s == pytest.approx(1.0)
    assert tight["p_tie"] > 0
    assert sm.cricket_chase_probs(10, 10, 0, expected_runs_per_ball=1.4) is None
    assert sm.cricket_chase_probs(10, 10, 5, expected_runs_per_ball=None) is None


def test_tennis_symmetry_monotonicity_and_invalid():
    even = sm.tennis_probs(0.5)
    assert even["a_match"] == pytest.approx(0.5)
    fav = sm.tennis_probs(0.55)
    assert fav["a_match"] > fav["a_set"] > fav["a_game"] > 0.5
    assert sm.tennis_probs(0.55, best_of=5)["a_match"] > fav["a_match"]
    assert sm.tennis_probs(None) is None
    assert sm.tennis_probs(0.0) is None or sm.tennis_probs(0.0) is None
    assert sm.tennis_probs(1.5) is None
    assert sm.tennis_probs(0.6, best_of=2) is None


def test_golf_field_uniform_and_favourite():
    even = sm.golf_winner_probs({"A": 0.0, "B": 0.0, "C": 0.0, "D": 0.0})
    assert even == {"A": 0.25, "B": 0.25, "C": 0.25, "D": 0.25}
    fav = sm.golf_winner_probs({"A": 1.0, "B": 0.0, "C": 0.0, "D": 0.0})
    assert fav["A"] == pytest.approx(0.475, abs=0.002)
    assert sum(fav.values()) == pytest.approx(1.0)
    assert sm.golf_winner_probs({}) is None
    assert sm.golf_winner_probs({"A": None}) is None


def test_fight_duel_defaults_and_invalid():
    mma = sm.fight_probs(1500, 1500, sport="mma")
    assert mma["a_win"] == pytest.approx(mma["b_win"]) == pytest.approx(0.49)
    assert mma["draw"] == pytest.approx(0.02)
    boxing = sm.fight_probs(1700, 1500, sport="boxing")
    assert boxing["draw"] == pytest.approx(0.08)
    assert boxing["a_win"] > 0.65 > boxing["b_win"]
    assert sm.fight_probs(None, 1500) is None
    assert sm.fight_probs(1500, 1500, draw_prob=1.0) is None


# ---------------------------------------------------------------------------
# 2. Registry consistency with the wirings it claims
# ---------------------------------------------------------------------------

def test_registry_covers_all_requested_sports():
    sports = {spec.sport for spec in LEAGUES}
    for s in EXPANSION_SPORTS:
        assert s in sports, f"no league registered for {s}"


def test_registry_espn_keys_match_sport_map():
    for spec in LEAGUES:
        if spec.espn_key is None:
            assert spec.espn_segment is None
            continue
        assert spec.espn_key in SPORT_MAP, spec.label
        joined = "/".join(SPORT_MAP[spec.espn_key])
        assert joined == spec.espn_segment, (spec.label, joined, spec.espn_segment)


def test_unverified_sports_have_no_invented_espn_segment():
    # Cricket/Rugby/Boxing: guessed segments 404'd on 2026-12-29, so no
    # SPORT_MAP entry may exist for them (repo: never invent a URL).
    segments = {" ".join(v) for v in SPORT_MAP.values()}
    for word in ("cricket", "rugby", "boxing"):
        assert not any(word in s for s in segments), word
    for spec in LEAGUES:
        if spec.sport in ("Cricket", "Rugby", "Boxing"):
            assert spec.espn_key is None and not spec.segment_verified


def test_registry_slate_eligibility_matches_market_slate():
    slate_labels = set(ms.GAME_SERIES_LEAGUE.values())
    for spec in LEAGUES:
        assert spec.slate_eligible == (spec.label in slate_labels), spec.label
        if spec.slate_eligible:
            assert spec.label in ms.CODE_FEED_SPORT, spec.label


def test_only_nhl_wired_into_tierb_and_binary_estimators():
    assert ESPN_TIERB_LEAGUES.get("NHL") == "NHL"
    for spec in LEAGUES:
        if spec.sport == "Soccer":
            assert spec.label not in ESPN_TIERB_LEAGUES  # 3-way: not yet
            assert spec.label not in MARGIN_SD          # binary shape wrong
    assert MARGIN_SD["NHL"] == pytest.approx(2.1)
    assert PYTH_EXPONENT["NHL"] == pytest.approx(2.0)


def test_registry_kalshi_prefixes_categorize_correctly():
    cfg = Config()
    for spec in LEAGUES:
        for prefix in spec.kalshi_series:
            got = categorize_series(f"{prefix}-26DEC30BOSCHI-BOS", cfg)
            assert got == spec.category, (prefix, got, spec.category)


def test_new_category_tokens():
    cfg = Config()
    assert categorize_series("KXUFC-26JAN01AAA-BBB", cfg) == "MMA"
    assert categorize_series("KXBOXING-26JAN01AAA-BBB", cfg) == "Boxing"
    assert categorize_series("KXGOLF-26JAN01AAA-BBB", cfg) == "Golf"
    assert categorize_series("KXRUGBY-26JAN01AAA-BBB", cfg) == "Rugby"
    assert categorize_series("KXCRICKET-26JAN01AAA-BBB", cfg) == "Cricket"
    # BOXOFFICE must still be Culture (exact-token match, no shadowing).
    assert categorize_series("KXBOXOFFICE-26JAN01AAA-BBB", cfg) == "Culture"


def test_geo_blocked_includes_new_sports():
    from savehumanity.category_gates import GEO_BLOCKED_CATEGORIES
    for cat in ("Golf", "MMA", "Boxing", "Rugby", "NHL", "Soccer",
                "Tennis", "Cricket"):
        assert cat in GEO_BLOCKED_CATEGORIES, cat


# ---------------------------------------------------------------------------
# 3. Behaviour: real payload shapes + NHL slate smoke
# ---------------------------------------------------------------------------

def test_espn_teams_map_unwraps_real_nested_shape():
    # Shape fetched live 2026-12-29 from hockey/nhl/teams (trimmed).
    payload = {"sports": [{"leagues": [{"teams": [
        {"team": {"abbreviation": "BOS", "displayName": "Boston Bruins"}},
        {"team": {"abbreviation": "CHI", "displayName": "Chicago Blackhawks"}},
        {"team": {"displayName": "No Code Team"}},
    ]}]}]}
    assert ms.espn_teams_map(payload) == {
        "BOS": "Boston Bruins", "CHI": "Chicago Blackhawks"}
    # Flat fixture shape still works (existing contract).
    flat = {"teams": [{"team": {"abbrev": "BUF", "displayName": "Buffalo Bills"}}]}
    assert ms.espn_teams_map(flat) == {"BUF": "Buffalo Bills"}


def test_parse_espn_team_lines_reads_goal_stats():
    standings = {"children": [{"standings": {"entries": [
        {"team": {"displayName": "Boston Bruins", "id": "1"},
         "stats": [{"name": "wins", "value": 20}, {"name": "losses", "value": 10},
                   {"name": "goalsFor", "value": 93},
                   {"name": "goalsAgainst", "value": 78}]},
    ]}}]}
    lines = parse_espn_team_lines(standings, "NHL")
    assert lines["Boston Bruins"]["pf"] == pytest.approx(93 / 30)
    assert lines["Boston Bruins"]["pa"] == pytest.approx(78 / 30)


def _future_event(series, a, b, days=3):
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG",
              "SEP", "OCT", "NOV", "DEC"]
    d = _dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(days=days)
    return f"{series}-{d:%y}{months[d.month - 1]}{d:%d}{a}{b}"


def test_nhl_market_slate_builds_game(tmp_path):
    conn = dbmod.connect(tmp_path / "nhl.db")
    ts = time.time()
    demo = record_ingestion(
        conn, "kalshi_demo",
        "https://external-api.demo.kalshi.co/trade-api/v2/markets",
        b'{"markets": []}', "kalshi_demo_markets", 100, "demo batch",
        retrieved_at=ts)
    ratings = record_ingestion(
        conn, "site.api.espn.com",
        "https://site.api.espn.com/apis/v2/sports/hockey/nhl/standings",
        b'{"children": []}', "espn_standings_tierb", 2, "Tier-B NHL",
        retrieved_at=ts)
    assert demo["sha256"] and ratings["sha256"]
    for team, gf, ga in (("Boston Bruins", 3.2, 2.6),
                         ("Chicago Blackhawks", 2.7, 3.1)):
        conn.execute(
            "INSERT INTO team_stats(league,team,season,games_played,wins,"
            "losses,points_for,points_against,source,retrieved_at,"
            "payload_sha256) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            ("NHL", team, "2026", 30, 18, 12, gf * 30, ga * 30,
             "site.api.espn.com (Tier B)", ts, ratings["sha256"]))
    codes = {"BOS": "Boston Bruins", "CHI": "Chicago Blackhawks",
             "NYR": "New York Rangers", "TOR": "Toronto Maple Leafs",
             "MTL": "Montreal Canadiens", "DET": "Detroit Red Wings",
             "BUF": "Buffalo Sabres", "OTT": "Ottawa Senators"}
    upsert_team_abbreviations(conn, codes, "NHL", "fixture", ts)
    ev = _future_event("KXNHLGAME", "BOS", "CHI")
    for code, title, bid, ask in ((ev + "-BOS", "Boston wins", 0.56, 0.58),
                                  (ev + "-CHI", "Chicago wins", 0.41, 0.43)):
        conn.execute(
            "INSERT OR REPLACE INTO markets(ticker,event_ticker,"
            "series_ticker,title,league,yes_bid,yes_ask,yes_mid,last_price,"
            "open_interest,volume,close_time,game_id,market_kind,side_team,"
            "line,source,retrieved_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (code, ev, "KXNHLGAME", title, "NHL", bid, ask, (bid + ask) / 2,
             ask, 5000, 15000, "2099-12-27T21:30:00Z", None, None, None, None,
             "kalshi_demo", ts))
    conn.commit()
    out = build_market_slate(conn, Config())
    assert out["created"] == 1, out
    row = conn.execute(
        "SELECT league, home_team, away_team FROM games WHERE league='NHL'"
    ).fetchone()
    assert row is not None
    assert {row[1], row[2]} == {"Boston Bruins", "Chicago Blackhawks"}
    conn.close()

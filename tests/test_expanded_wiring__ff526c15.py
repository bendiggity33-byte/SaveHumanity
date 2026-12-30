"""Expanded-sports wiring regression tests (session arena/ff526c15).

Locks in three invariants the 8-sport expansion left to drift:
  1. every EXPANDED_MATCH_SERIES resolves to a non-None league label;
  2. soccer league labels carry goal-scale margin SDs (never the 12.0
     basketball fallback) and goal-scale Pythagorean exponents;
  3. NHL rides its own frozen pre-registered strategy id — the emitting
     SH-STRAT-005-v2 spec must never widen to cover NHL in place.
No network, no credentials, no orders; every DB here is tmp_path.
"""
import pytest

from savehumanity import strategies
from savehumanity.config import Config, categorize_series
from savehumanity.estimators import MARGIN_SD, PYTH_EXPONENT
from savehumanity.kalshi_markets import (
    LEAGUE_PREFIXES, SPORTS_FULLGAME_SERIES, league_for)
from savehumanity.market_slate import (
    GAME_SERIES_LEAGUE, SLATE_STRATEGY_BY_LEAGUE, _slate_strategy_id)
from savehumanity.sports_coverage import EXPANDED_MATCH_SERIES

CFG = Config()

SOCCER_LEAGUE_LABELS = [
    "EPL", "La Liga", "Serie A", "Serie B", "Serie C", "Bundesliga",
    "Liga MX", "Saudi Pro League", "UAE Pro League", "Israeli Premier League",
    "EFL", "Scottish Premiership", "Thai League 1", "Botola", "A-League",
    "Liga Profesional Argentina", "Liga Portugal",
]


def test_every_expanded_match_series_has_league_label():
    for series in EXPANDED_MATCH_SERIES:
        assert league_for(series, f"{series}-X") is not None, series


def test_newly_verified_prefixes_labelled():
    # DB-verified 2026-12-30 (read-only audit): KXSIXKINGSMATCH 2 rows/1
    # event ("Alexander Zverev wins"); KXWODIMATCH 2 rows/1 event.
    assert league_for("KXSIXKINGSMATCH", "KXSIXKINGSMATCH-X") == "Tennis"
    assert league_for("KXWODIMATCH", "KXWODIMATCH-X") == "Cricket"
    # Israeli game winners deliberately unlabelled: league identity
    # (National vs Premier League) unverified — no label guessing.
    assert league_for("KXISRNLGAME", "KXISRNLGAME-X") is None


def test_soccer_leagues_goal_scale_margin_sd():
    for league in SOCCER_LEAGUE_LABELS:
        assert league in MARGIN_SD, league
        assert 1.0 < MARGIN_SD[league] < 5.0, league
        assert league in PYTH_EXPONENT, league


def test_slate_leagues_all_have_margin_sd():
    for league in GAME_SERIES_LEAGUE.values():
        assert league in MARGIN_SD, league


def test_nhl_slate_rides_own_frozen_strategy_id():
    # The emitting spec must not contain NHL in place (freeze rule).
    v2 = next(s for s in strategies.default_strategies(CFG)
              if s["strategy_id"] == strategies.STRATEGY_ID_MARKET_SLATE_V2)
    assert "NHL" not in v2["universe"]
    nhl = next(s for s in strategies.default_strategies(CFG)
               if s["strategy_id"] == strategies.STRATEGY_ID_NHL_SLATE_V1)
    assert nhl["universe"] == ["NHL"]
    assert nhl["account"] == "Kalshi DEMO only"
    # Same estimator definition family as v2 (MARGIN_SD['NHL'] = 2.9).
    assert nhl["strategy_id"] == strategies.STRATEGY_ID_NHL_SLATE_V1
    assert SLATE_STRATEGY_BY_LEAGUE["NHL"] == strategies.STRATEGY_ID_NHL_SLATE_V1
    assert _slate_strategy_id("NHL") == strategies.STRATEGY_ID_NHL_SLATE_V1
    for lg in ("NBA", "NFL", "NCAA Football", None, ""):
        assert _slate_strategy_id(lg) == strategies.STRATEGY_ID_MARKET_SLATE_V2


def test_nhl_slate_fullgame_still_slate_shaped_only():
    assert "KXNHLGAME" in SPORTS_FULLGAME_SERIES
    assert GAME_SERIES_LEAGUE["KXNHLGAME"] == "NHL"
    # Research-tier series must not be routed into the NHL strategy id.
    assert "KXITFMATCH" not in GAME_SERIES_LEAGUE


def test_newly_categorized_series():
    assert categorize_series("KXSIXKINGSMATCH-X", CFG) == "Tennis"
    assert categorize_series("KXWODIMATCH-X", CFG) == "Cricket"

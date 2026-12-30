"""Sports expansion + cross-agent anti-hedge guard (session arena/145520e3).

Covers NHL/soccer/tennis/golf/MMA/cricket/boxing/rugby coverage wiring and
the position-correlation rules: one open position per event across ALL
agents/paths, no correlated doubling, no hedging — and the read-only audit
that reports pre-existing conflicts without touching them. No network, no
credentials, no orders: every client here is a fake, every DB is tmp_path.
"""
import time

import pytest

from savehumanity import db as dbmod
from savehumanity.collectors import SPORT_MAP, parse_espn_team_lines
from savehumanity.config import Config, categorize_series
from savehumanity.estimators import MARGIN_SD, PYTH_EXPONENT
from savehumanity.kalshi_markets import (
    EXPANDED_MATCH_SERIES, RESEARCH_RESOLUTION_SERIES, SPORTS_FULLGAME_SERIES,
    ingest_research_markets, ingest_resolutions, league_for)
from savehumanity.market_slate import CODE_FEED_SPORT, GAME_SERIES_LEAGUE
from savehumanity.sports_coverage import (
    REQUESTED_SPORTS, SLATE_EXPANSION_SERIES, SPORTS_COVERAGE,
    audit_open_positions, block_reason_for_new_trade, elo_win_prob,
    event_base_for_ticker, golf_outright_probs, poisson_pmf,
    position_block_reason, soccer_match_probs, tennis_match_win_prob)
from savehumanity.sports_data import ESPN_TIERB_LEAGUES

CFG = Config()


# ---------------------------------------------------------------------------
# Registry shape: every requested sport, honest tiers
# ---------------------------------------------------------------------------
def test_registry_covers_all_requested_sports():
    assert set(REQUESTED_SPORTS) == {"NHL", "Soccer", "Tennis", "Golf",
                                     "MMA", "Cricket", "Boxing", "Rugby"}
    for sport, spec in SPORTS_COVERAGE.items():
        assert spec["tier"] in ("slate", "research"), sport
        assert spec["structure"] and spec["db_evidence"], sport


def test_only_nhl_is_slate_eligible_soccer_is_three_way():
    assert SLATE_EXPANSION_SERIES == ("KXNHLGAME",)
    assert SPORTS_COVERAGE["Soccer"]["structure"] == "three_way_incl_tie"
    assert SPORTS_COVERAGE["Soccer"]["tier"] == "research"
    assert SPORTS_COVERAGE["Golf"]["structure"] == "outright_field"
    # No research-tier match series may leak into the 2-leg slate map.
    slate_series = set(GAME_SERIES_LEAGUE)
    for sport, spec in SPORTS_COVERAGE.items():
        if spec["tier"] == "research":
            assert not (set(spec["match_series"]) & slate_series), sport
    assert GAME_SERIES_LEAGUE["KXNHLGAME"] == "NHL"
    assert CODE_FEED_SPORT["NHL"] == "NHL"


def test_mma_has_no_guessed_series():
    # Zero MMA rows existed at audit time: coverage must come from Sports
    # discovery, never from an invented KXUFC fetch list.
    assert SPORTS_COVERAGE["MMA"]["match_series"] == ()
    assert "KXMMA" not in EXPANDED_MATCH_SERIES
    assert not any(s.startswith("KXUFC") for s in EXPANDED_MATCH_SERIES)


def test_expanded_series_wired_into_ingest_and_resolutions():
    for s in ("KXNHLGAME", "KXBUNDESLIGAGAME", "KXITFMATCH", "KXT20MATCH",
              "KXBOXING", "KXPREMMATCH", "KXPGATOUR"):
        assert s in EXPANDED_MATCH_SERIES, s
        assert s in RESEARCH_RESOLUTION_SERIES, s  # anti-crowding settled sweep
    assert "KXNHLGAME" in SPORTS_FULLGAME_SERIES
    # Soccer three-way series are collected, NOT promoted to full-game slate.
    assert "KXBUNDESLIGAGAME" not in SPORTS_FULLGAME_SERIES


# ---------------------------------------------------------------------------
# League labels + categories
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("series,league", [
    ("KXNHLGAME", "NHL"), ("KXNHLGOAL", "NHL"),
    ("KXEPLTOTAL", "EPL"), ("KXLALIGA2GAME", "La Liga"),
    ("KXSERIECGAME", "Serie C"), ("KXBUNDESLIGAGAME", "Bundesliga"),
    ("KXEFLL1GAME", "EFL"), ("KXITFWMATCH", "Tennis"),
    ("KXT20MATCH", "Cricket"), ("KXWT20MATCH", "Cricket"),
    ("KXBOXING", "Boxing"), ("KXPGATOUR", "PGA Tour"),
    ("KXPREMMATCH", "Premiership Rugby"),
    ("KXWEATHER", None),
])
def test_league_for_expanded(series, league):
    assert league_for(series, f"{series}-X") == league


@pytest.mark.parametrize("ticker,category", [
    ("KXPGATOUR-MAST27", "Golf"), ("KXBOXING-26DEC31IOKAGABALL-IOK", "Boxing"),
    ("KXPREMMATCH-27JAN01BRIGLO-BRI", "Rugby"),
    ("KXSERIECGAME-26DEC31ALBINT-ALB", "Soccer"),
    ("KXUFC-FIGHT1", "MMA"), ("KXMMA-CARD1", "MMA"),  # token heuristic
    ("KXNHLGAME-27JAN05STLCAR-STL", "NHL"),
    ("KXLOWE-IRON-1", "Companies"),  # pre-existing longest-prefix rule intact
])
def test_categorize_expanded(ticker, category):
    assert categorize_series(ticker, CFG) == category


# ---------------------------------------------------------------------------
# Estimator parameters: goal sports must not inherit basketball defaults
# ---------------------------------------------------------------------------
def test_goal_margin_sds_present_and_goal_scale():
    for lg in ("NHL", "EPL"):
        assert 1.0 < MARGIN_SD[lg] < 5.0  # goals, not the 12.0 basketball fallback
        assert lg in PYTH_EXPONENT
    assert MARGIN_SD["NHL"] > MARGIN_SD["EPL"]  # hockey scores more than soccer


def test_espn_tierb_maps_nhl_and_epl_only():
    assert SPORT_MAP["NHL"] == ("hockey", "nhl")
    assert SPORT_MAP["EPL"] == ("soccer", "eng.1")
    assert ESPN_TIERB_LEAGUES["NHL"] == "NHL"
    assert ESPN_TIERB_LEAGUES["EPL"] == "EPL"
    # Structures the standings parsers cannot consume stay unmapped.
    for absent in ("TENNIS", "GOLF", "MMA", "CRICKET", "BOXING", "RUGBY"):
        assert absent not in SPORT_MAP


def test_espn_team_lines_read_goal_stat_names():
    standings = {"entries": [{
        "team": {"displayName": "Boston Bruins", "id": "1"},
        "stats": [{"name": "gamesPlayed", "value": 10},
                  {"name": "goalsFor", "value": 32},
                  {"name": "goalsAgainst", "value": 27},
                  {"name": "wins", "value": 6}, {"name": "losses", "value": 4}]},
    ]}
    lines = parse_espn_team_lines(standings, "NHL")
    line = lines["Boston Bruins"]
    assert line["pf"] == pytest.approx(3.2) and line["pa"] == pytest.approx(2.7)
    # No fabricated basketball shooting profile for goal sports.
    assert "possessions_per_game" not in line


# ---------------------------------------------------------------------------
# Ingest: expanded series fetched per-series + Sports discovery (no guesses)
# ---------------------------------------------------------------------------
def _mkt(ticker, series, event):
    return {"ticker": ticker, "event_ticker": event, "series_ticker": series,
            "title": "X wins", "yes_bid_dollars": "0.48",
            "yes_ask_dollars": "0.52", "last_price_dollars": "0.50",
            "open_interest_fp": "100", "volume_fp": "10",
            "close_time": "2027-01-05T02:00:00Z", "status": "open"}


class _ExpandedClient:
    base_url = "https://external-api-read.demo.kalshi.co/trade-api/v2"

    def __init__(self):
        self.series_calls = []

    def get_events(self, *, status="open", limit=100, cursor=None, series_ticker=None):
        # A future fight series surfaces ONLY through discovery.
        return {"events": [{"category": "Sports", "series_ticker": "KXTESTFIGHT",
                            "event_ticker": "KXTESTFIGHT-27JAN01AAAABB"}],
                "cursor": ""}

    def get_markets(self, *, status="open", limit=100, cursor=None,
                    series_ticker=None, event_ticker=None, mve_filter=None):
        self.series_calls.append(series_ticker)
        book = {
            "KXNHLGAME": [_mkt("KXNHLGAME-27JAN05STLCAR-STL", "KXNHLGAME",
                               "KXNHLGAME-27JAN05STLCAR")],
            "KXT20MATCH": [_mkt("KXT20MATCH-27JAN01HHUBH-HHU", "KXT20MATCH",
                                "KXT20MATCH-27JAN01HHUBH")],
            "KXTESTFIGHT": [_mkt("KXTESTFIGHT-27JAN01AAAABB-AAA", "KXTESTFIGHT",
                                 "KXTESTFIGHT-27JAN01AAAABB")],
        }
        return {"markets": book.get(series_ticker, []), "cursor": ""}


def test_research_ingest_fetches_expanded_and_discovered_series(tmp_path):
    conn = dbmod.connect(tmp_path / "exp.db")
    client = _ExpandedClient()
    summary: dict = {}
    n = ingest_research_markets(conn, client, CFG, summary, max_pages=1,
                                  series_max_pages=1, discovery_max_pages=1)
    assert client.series_calls.count("KXNHLGAME") >= 1  # full-game pass
    assert "KXT20MATCH" in client.series_calls          # expanded extra pass
    assert "KXTESTFIGHT" in client.series_calls         # Sports discovery
    assert summary["discovered_sports_series_total"] == 1
    rows = {r["ticker"]: (r["league"], r["category"]) for r in
            conn.execute("SELECT ticker, league, category FROM markets")}
    assert rows["KXNHLGAME-27JAN05STLCAR-STL"] == ("NHL", "NHL")
    assert rows["KXT20MATCH-27JAN01HHUBH-HHU"][0] == "Cricket"
    assert n >= 3
    conn.close()


def test_resolution_sweep_pulls_expanded_series(tmp_path):
    class C(_ExpandedClient):
        def get_markets(self, **kw):
            if kw.get("series_ticker") == "KXBOXING":
                m = _mkt("KXBOXING-26DEC31IOKAGABALL-IOK", "KXBOXING",
                         "KXBOXING-26DEC31IOKAGABALL")
                m.update({"result": "yes", "status": "settled"})
                return {"markets": [m], "cursor": ""}
            return {"markets": [], "cursor": ""}

    conn = dbmod.connect(tmp_path / "res.db")
    summary: dict = {"errors": []}
    client = C()
    orig = client.get_markets
    calls = []
    def spy(**kw):
        calls.append(kw.get("series_ticker"))
        return orig(**kw)
    client.get_markets = spy
    n = ingest_resolutions(conn, client, CFG, summary)
    assert "KXBOXING" in calls and "KXT20MATCH" in calls
    assert conn.execute("SELECT result FROM market_resolutions "
                        "WHERE ticker LIKE 'KXBOXING%'").fetchone()[0] == "yes"
    assert n >= 1
    conn.close()


# ---------------------------------------------------------------------------
# Anti-hedge / cross-agent position correlation
# ---------------------------------------------------------------------------
EV = "KXNBAGAME-26DEC29MIADAL"
A, B = f"{EV}-MIA", f"{EV}-DAL"
LEGS2 = {EV: {A, B}}


def _t(ticker, side, status="executed", tid=None):
    return {"id": tid, "ticker": ticker, "side": side, "status": status,
            "event_ticker": event_base_for_ticker(ticker)}


def _kinds(audit):
    return {c["kind"] for c in audit["conflicts"]}


def test_audit_single_position_is_ok_and_flat_event_unblocked():
    audit = audit_open_positions([_t(A, "yes", tid=1)], LEGS2)
    assert audit["conflicts"] == [] and audit["ok_events"] == [EV]
    assert block_reason_for_new_trade([], ticker=A) is None
    assert block_reason_for_new_trade([_t(A, "yes", tid=7)], ticker=A) is not None


def test_audit_flags_correlated_duplicate_and_blocks_both_followons():
    # YES on MIA + NO on DAL = the SAME economic bet held twice.
    audit = audit_open_positions([_t(A, "yes", tid=1), _t(B, "no", tid=2)], LEGS2)
    assert _kinds(audit) == {"correlated_duplicate"}
    # Held thesis: neither doubling it nor "hedging" out of it is allowed.
    assert block_reason_for_new_trade([_t(A, "yes", tid=1)], ticker=A) is not None
    assert block_reason_for_new_trade([_t(A, "yes", tid=1)], ticker=B) is not None
    assert block_reason_for_new_trade([_t(A, "yes", tid=1)], ticker=B, side="no") is not None


def test_audit_flags_hedge_offset_and_same_ticker_duplicate():
    hedge = audit_open_positions([_t(A, "yes", tid=1), _t(B, "yes", tid=2)], LEGS2)
    assert _kinds(hedge) == {"hedge_or_offset"} and hedge["hedges_found"]
    dup = audit_open_positions([_t(A, "yes", tid=1), _t(A, "yes", "resting", tid=2)], LEGS2)
    assert "duplicate_same_position" in _kinds(dup)
    direct = audit_open_positions([_t(A, "yes", tid=1), _t(A, "no", tid=2)], LEGS2)
    assert "hedge_or_offset" in _kinds(direct)


def test_audit_never_infers_direction_for_three_way_soccer():
    ev3 = "KXBUNDESLIGAGAME-27JAN13UNIPAD"
    legs3 = {ev3: {f"{ev3}-UNI", f"{ev3}-TIE", f"{ev3}-PAD"}}
    audit = audit_open_positions(
        [_t(f"{ev3}-UNI", "yes", tid=1), _t(f"{ev3}-PAD", "yes", tid=2)], legs3)
    # NO-on-a-team includes the draw, so no hedge claim is inferred.
    assert _kinds(audit) == {"multiple_open_unclassified"}


def test_audit_and_block_ignore_closed_trades():
    trades = [_t(A, "yes", "closed", tid=1), _t(B, "yes", "settled", tid=2)]
    assert audit_open_positions(trades, LEGS2)["conflicts"] == []
    assert block_reason_for_new_trade(trades, ticker=A) is None


def test_db_guard_correlates_other_agents_trades(tmp_path):
    conn = dbmod.connect(tmp_path / "guard.db")
    conn.execute("INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,"
                 "market_prob,price_usd,ev_per_contract,units,decision,decision_reason,"
                 "created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                 (time.time(), "G1", A, "OTHER-AGENT", "yes", .6, .5, .5, .05, 1,
                  "BET", "placed by another agent", time.time()))
    # Placed by another agent/path: market row exists, but suppose its
    # event_ticker linkage is exactly what position_block_reason must use.
    conn.execute("INSERT INTO markets(ticker,event_ticker,series_ticker,title,league,"
                 "source,retrieved_at) VALUES(?,?,?,?,?,?,?)",
                 (A, EV, "KXNBAGAME", "Miami wins", "NBA", "kalshi_demo", time.time()))
    conn.execute("INSERT INTO trades(signal_id,client_order_id,ticker,side,contracts,"
                 "price_usd,units,strategy_id,category,league,status,source,placed_at) "
                 "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                 (1, "other-agent-coid", A, "yes", 10, .5, 1, "OTHER-AGENT",
                  "NBA", "NBA", "executed", "kalshi_demo", time.time()))
    conn.commit()
    # Same leg, opposite leg, and even the "NO on the other leg" correlated
    # twin are all refused: the event already correlates with a position.
    assert position_block_reason(conn, A, "yes") is not None
    assert position_block_reason(conn, B, "yes") is not None
    assert position_block_reason(conn, B, "no") is not None
    # A different event is untouched.
    assert position_block_reason(conn, "KXNHLGAME-27JAN05STLCAR-STL", "yes") is None
    audit = audit_open_positions(conn)
    assert audit["open_trades"] == 1 and audit["conflicts"] == []
    conn.close()


# ---------------------------------------------------------------------------
# Research models (pricing only — symmetry/monotonicity invariants)
# ---------------------------------------------------------------------------
def test_research_models_invariants():
    assert poisson_pmf(0, 0.0) == 1.0 and poisson_pmf(2, 0.0) == 0.0
    assert poisson_pmf(1, 1.0) == pytest.approx(0.36787944117144233)

    probs = soccer_match_probs(1.4, 1.1)
    assert probs["p_home_win"] + probs["p_draw"] + probs["p_away_win"] == pytest.approx(1.0)
    assert probs["p_home_win"] > probs["p_away_win"] > 0
    level = soccer_match_probs(1.2, 1.2)
    assert level["p_home_win"] == pytest.approx(level["p_away_win"])
    assert level["p_draw"] > 0.2  # draw mass a binary model would erase

    assert tennis_match_win_prob(0.5) == pytest.approx(0.5)
    assert tennis_match_win_prob(0.55) > tennis_match_win_prob(0.52) > 0.5
    assert tennis_match_win_prob(0.55, best_of=5) > tennis_match_win_prob(0.55, best_of=3)

    assert sum(golf_outright_probs({"a": 2, "b": 1, "c": 1}).values()) == pytest.approx(1.0)
    assert golf_outright_probs({"a": 2, "b": 1})["a"] == pytest.approx(2 / 3)

    assert elo_win_prob(1500, 1500) == pytest.approx(0.5)
    assert elo_win_prob(1600, 1500) > 0.5 > elo_win_prob(1400, 1500)
    with pytest.raises(ValueError):
        soccer_match_probs(-1, 1)
    with pytest.raises(ValueError):
        golf_outright_probs({"a": 0})

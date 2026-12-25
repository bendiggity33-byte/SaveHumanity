"""Kalshi ticker->game linker v2 + sourced abbreviation map + per-series
sports fetch (session sh3b07645c, issue #65).

Regression context: v1 linking required BOTH full team names in the market
title. Real demo titles name one side ("Oklahoma City wins") while tickers
encode both clubs (KXNBAGAME-26DEC29MILOKC-OKC), so 0 of 5,961 stored live
demo markets linked to any game. These tests pin the ticker path, the
ambiguity refusals, and the home-YES moneyline semantics using fixtures
built from real stored tickers/titles (data/savehumanity.db, 2026-12-25).
No network, no credentials.
"""
import pytest

from savehumanity import db as dbmod
from savehumanity.config import Config
from savehumanity.kalshi_markets import SPORTS_FULLGAME_SERIES, ingest_kalshi_markets
from savehumanity.sports_data import (abbrev_map_from_rows, link_markets_to_games,
                                      parse_event_ticker, split_codes,
                                      upsert_team_abbreviations)

ABBR = {"MIL": "Milwaukee Bucks", "OKC": "Oklahoma City Thunder",
        "HOU": "Houston Rockets", "LAL": "Los Angeles Lakers",
        "GB": "Green Bay Packers", "CHI": "Chicago Bears"}


def _game(conn, gid="G1", date="2026-12-29", away="Milwaukee Bucks",
          home="Oklahoma City Thunder", league="NBA"):
    conn.execute("INSERT INTO games(game_id,league,date,away_team,home_team,status) "
                 "VALUES(?,?,?,?,?,'scheduled')", (gid, league, date, away, home))
    conn.commit()


def _market(conn, ticker, title, event_ticker=None, series="KXNBAGAME", league="NBA"):
    conn.execute("INSERT INTO markets(ticker,event_ticker,series_ticker,title,league,source,retrieved_at) "
                 "VALUES(?,?,?,?,?,'kalshi_demo',1)", (ticker, event_ticker, series, title, league))
    conn.commit()


# ---------------------------------------------------------------- pure parsers
def test_parse_event_ticker_real_demo_tickers():
    assert parse_event_ticker("KXNBAGAME-26DEC29MILOKC") == {"date": "2026-12-29", "codes_raw": "MILOKC"}
    assert parse_event_ticker("KXNFLGAME-27JAN02WASJAC")["date"] == "2027-01-02"
    assert parse_event_ticker("KXNBAGAME-26XXX29MILOKC") is None
    assert parse_event_ticker("not-a-game") is None
    assert parse_event_ticker(None) is None


def test_split_codes_requires_unambiguous_known_split():
    assert split_codes("MILOKC", {"MIL", "OKC"}) == ["MIL", "OKC"]
    assert split_codes("GBCHI", {"GB", "CHI"}) == ["GB", "CHI"]      # 2+3, not 3+3
    assert split_codes("SFKC", {"SF", "KC"}) == ["SF", "KC"]
    assert split_codes("ABCXYZ", set()) is None                      # no guessed vocabulary
    # Ambiguous: AB+CDE and ABC+DE both fully known -> refuse, never guess.
    assert split_codes("ABCDE", {"AB", "CDE", "ABC", "DE"}) is None


def test_abbrev_map_from_rows_drops_ambiguity_and_unresolved():
    rows = [{"abbreviation": "BOS", "team": "Boston Celtics"},
            {"abbreviation": "XXX", "team": "XXX"},                    # unresolved fallback
            {"abbreviation": "NYK", "team": "New York Knicks"},
            {"abbreviation": "NYK", "team": "New York Something Else"}]
    assert abbrev_map_from_rows(rows) == {"BOS": "Boston Celtics"}


# ---------------------------------------------------------------- linker
def test_ticker_path_links_single_team_title_and_sets_home_side(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    _game(conn)
    upsert_team_abbreviations(conn, ABBR, "NBA", "stats.nba.com", 1.0)
    _market(conn, "KXNBAGAME-26DEC29MILOKC-OKC", "Oklahoma City wins",
            event_ticker="KXNBAGAME-26DEC29MILOKC")
    _market(conn, "KXNBAGAME-26DEC29MILOKC-MIL", "Milwaukee wins",
            event_ticker="KXNBAGAME-26DEC29MILOKC")
    assert link_markets_to_games(conn) == 2
    home = conn.execute("SELECT game_id, side_team, market_kind FROM markets WHERE ticker LIKE '%-OKC'").fetchone()
    away = conn.execute("SELECT game_id, side_team, market_kind FROM markets WHERE ticker LIKE '%-MIL'").fetchone()
    assert home["game_id"] == "G1" and home["side_team"] == "Oklahoma City Thunder"
    assert home["market_kind"] == "moneyline"
    assert away["game_id"] == "G1" and away["side_team"] == "Milwaukee Bucks"
    conn.close()


def test_ticker_path_refuses_wrong_date_and_unknown_codes(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    _game(conn)  # 2026-12-29 MIL@OKC
    upsert_team_abbreviations(conn, ABBR, "NBA", "stats.nba.com", 1.0)
    _market(conn, "KXNBAGAME-26DEC28MILOKC-OKC", "Oklahoma City wins",
            event_ticker="KXNBAGAME-26DEC28MILOKC")   # wrong date
    _market(conn, "KXNBAGAME-26DEC29ZZZQQQ-ZZZ", "zz",
            event_ticker="KXNBAGAME-26DEC29ZZZQQQ")   # unknown codes
    assert link_markets_to_games(conn) == 0
    conn.close()


def test_no_abbrev_map_no_ticker_link_but_title_fallback_unchanged(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    _game(conn)
    _market(conn, "KXNBAGAME-26DEC29MILOKC-OKC", "Oklahoma City wins",
            event_ticker="KXNBAGAME-26DEC29MILOKC")
    _market(conn, "KX9", "Milwaukee Bucks vs Oklahoma City Thunder")
    assert link_markets_to_games(conn) == 1  # title fallback only
    conn.close()


def test_prop_series_links_game_without_overwriting_side_team(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    _game(conn)
    upsert_team_abbreviations(conn, ABBR, "NBA", "stats.nba.com", 1.0)
    conn.execute(
        "INSERT INTO markets(ticker,event_ticker,series_ticker,title,league,market_kind,side_team,source,retrieved_at) "
        "VALUES('KXNBAPTS-26DEC29MILOKC-MILX','KXNBAPTS-26DEC29MILOKC','KXNBAPTS','some prop','NBA','player_prop','P1','kalshi_demo',1)")
    conn.commit()
    assert link_markets_to_games(conn) == 1
    row = conn.execute("SELECT game_id, side_team, market_kind FROM markets").fetchone()
    assert row["game_id"] == "G1" and row["side_team"] == "P1" and row["market_kind"] == "player_prop"
    conn.close()


def test_caller_supplied_abbrev_map_links_without_table(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    _game(conn)
    _market(conn, "KXNBAGAME-26DEC29MILOKC-OKC", "Oklahoma City wins",
            event_ticker="KXNBAGAME-26DEC29MILOKC")
    assert link_markets_to_games(conn, abbrev_map=ABBR) == 1
    conn.close()


# ---------------------------------------------------------------- per-series fetch
class SeriesFakeClient:
    """Global listing crowded out by combos; per-series listing has the game."""

    def __init__(self):
        self.series_calls = []

    def get_markets(self, *, status="open", limit=100, cursor=None, series_ticker=None, **kw):
        if series_ticker:
            self.series_calls.append(series_ticker)
            if series_ticker == "KXNBAGAME":
                return {"markets": [_m("KXNBAGAME-26DEC29MILOKC-OKC")], "cursor": ""}
            return {"markets": [], "cursor": ""}
        return {"markets": [_m("KXMVECROSSCATEGORY-1")], "cursor": ""}


def _m(ticker):
    return {"ticker": ticker, "event_ticker": ticker.rsplit("-", 1)[0],
            "series_ticker": ticker.split("-")[0], "title": "t",
            "yes_bid_dollars": "0.50", "yes_ask_dollars": "0.54",
            "last_price_dollars": "0.52", "volume_fp": "1", "open_interest_fp": "1",
            "close_time": "2026-12-29T00:00:00Z", "status": "open"}


def test_per_series_fetch_recovers_sports_universe(tmp_path):
    conn = dbmod.connect(tmp_path / "x.db")
    client = SeriesFakeClient()
    summary = {"errors": []}
    n = ingest_kalshi_markets(conn, client, Config(), summary)
    assert n == 2  # global combo row + KXNBAGAME row (deduped union)
    tickers = {r[0] for r in conn.execute("SELECT ticker FROM markets")}
    assert "KXNBAGAME-26DEC29MILOKC-OKC" in tickers
    assert set(SPORTS_FULLGAME_SERIES) <= set(client.series_calls)
    assert summary["kalshi_sports_series_fetched"]["KXNBAGAME"] == 1
    conn.close()


def test_per_series_failure_is_logged_not_fatal(tmp_path):
    class Flaky(SeriesFakeClient):
        def get_markets(self, *, status="open", limit=100, cursor=None, series_ticker=None, **kw):
            if series_ticker == "KXNFLGAME":
                raise RuntimeError("series boom")
            return super().get_markets(status=status, limit=limit, cursor=cursor,
                                       series_ticker=series_ticker, **kw)
    conn = dbmod.connect(tmp_path / "x.db")
    summary = {"errors": []}
    n = ingest_kalshi_markets(conn, Flaky(), Config(), summary)
    assert n == 2
    assert any("KXNFLGAME" in e for e in summary["errors"])
    conn.close()


# ---------------------------------------------------------------- pipeline semantics
def test_pipeline_never_prices_away_yes_moneyline_as_home(tmp_path):
    """_process_game prices P(home) on a YES market. With only an away-YES
    moneyline linked it must emit NO moneyline signal (and count the skip);
    with a home-YES moneyline it emits exactly one. Regression guard for the
    ORDER BY ticker LIMIT 1 selection this session replaced."""
    from savehumanity.db import rows
    from savehumanity.pipeline import _process_game

    def build(side_team):
        conn = dbmod.connect(tmp_path / f"{side_team}.db")
        conn.execute("INSERT INTO games(game_id,league,date,away_team,home_team,status) "
                     "VALUES('G1','NBA','2026-12-29','Away Team Rol','Home Team Rol','scheduled')")
        for team, pf in (("Home Team Rol", 3400), ("Away Team Rol", 3300)):
            conn.execute("INSERT INTO team_stats(league,team,season,games_played,wins,losses,"
                         "points_for,points_against,source,retrieved_at) "
                         "VALUES('NBA',?,'2026-27',30,20,10,?,3200,'stats.nba.com',1)", (team, pf))
        conn.execute("INSERT INTO markets(ticker,title,category,league,yes_bid,yes_ask,yes_mid,"
                     "last_price,open_interest,game_id,market_kind,side_team,source,retrieved_at) "
                     "VALUES('KXNBAGAME-26DEC29AWYHOM-AWY','t','NBA','NBA',0.40,0.44,0.42,0.42,500,"
                     "'G1','moneyline',?,'kalshi_demo',1)", (side_team,))
        conn.commit()
        return conn

    for side_team, expect_signals, expect_skip in (
            ("Away Team Rol", 0, 1), ("Home Team Rol", 1, 0)):
        conn = build(side_team)
        summary = {"signals": 0, "bets": 0, "rejections": 0, "errors": []}
        game = rows(conn, "SELECT * FROM games")[0]
        _process_game(conn, Config(), game, {}, 0.6, 0.6, {"schedule": 1},
                      False, None, summary, "seed")
        assert summary.get("moneyline_away_only_skipped", 0) == expect_skip
        assert conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0] == expect_signals
        conn.close()

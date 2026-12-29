"""Official NBA ingest robustness — session arena/0672a977.

Live evidence driving this: canonical Actions cycles on main repeatedly
logged "official NBA stats fetch failed: The read operation timed out"
(single 20s attempt, thin headers, first failure aborted everything),
leaving provenance false and zero bets despite ~10k Kalshi demo markets.
Fixes under test: browser-grade headers, retrying fetch, per-endpoint
isolation, ESPN Tier-B fallback (projections only), and seed rows no
longer shadowing real fallback rows.
"""
import json
import urllib.error
import urllib.request

import pytest

import savehumanity.sports_data as sd
from savehumanity.db import connect


class _Resp:
    def __init__(self, body: bytes):
        self._body = body

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _team_payload(pts=110):
    return {"resultSets": [{"headers": ["TEAM_ID", "TEAM_NAME", "GP", "W", "L", "PTS"],
                            "rowSet": [[1, "Alpha", 10, 7, 3, pts * 10],
                                       [2, "Beta", 10, 3, 7, 1000]]}]}


def _opp_payload():
    return {"resultSets": [{"headers": ["TEAM_ID", "TEAM_NAME", "GP", "W", "L", "PTS", "OPP_PTS"],
                            "rowSet": [[1, "Alpha", 10, 7, 3, 1050, 1000],
                                       [2, "Beta", 10, 3, 7, 1100, 1050]]}]}


def _adv_payload():
    return {"resultSets": [{"headers": ["TEAM_ID", "TEAM_NAME", "PACE", "OFF_RATING", "DEF_RATING", "NET_RATING"],
                            "rowSet": [[1, "Alpha", 100.0, 115.0, 110.0, 5.0],
                                       [2, "Beta", 99.0, 108.0, 112.0, -4.0]]}]}


def test_nba_stats_headers_are_browser_grade():
    h = sd.NBA_STATS_HEADERS
    assert h["x-nba-stats-token"] == "true"
    assert h["Origin"] == "https://www.nba.com"
    assert "Chrome/" in h["User-Agent"]


def test_fetch_bytes_retries_timeouts_then_succeeds(monkeypatch):
    calls = {"n": 0}

    def fake_urlopen(req, timeout=None):
        calls["n"] += 1
        if calls["n"] < 3:
            raise TimeoutError("The read operation timed out")
        return _Resp(b"{}")

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(sd.time, "sleep", lambda _s: None)
    assert sd.fetch_bytes("https://stats.nba.com/x") == b"{}"
    assert calls["n"] == 3


def test_fetch_bytes_does_not_retry_404(monkeypatch):
    calls = {"n": 0}

    def fake_urlopen(req, timeout=None):
        calls["n"] += 1
        raise urllib.error.HTTPError(req.full_url, 404, "not found", None, None)

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(sd.time, "sleep", lambda _s: None)
    with pytest.raises(urllib.error.HTTPError):
        sd.fetch_bytes("https://stats.nba.com/x")
    assert calls["n"] == 1


def test_fetch_official_nba_survives_opponent_endpoint_failure(tmp_path):
    """Opponent/advanced timeouts must not kill the whole ingest."""
    conn = connect(tmp_path / "t.db")

    def fetcher(url: str) -> bytes:
        if "MeasureType=Base" in url:
            return json.dumps(_team_payload()).encode()
        if "MeasureType=Opponent" in url:
            raise TimeoutError("timed out")
        if "MeasureType=Advanced" in url:
            return json.dumps(_adv_payload()).encode()
        if "leaguedashplayerstats" in url:
            return json.dumps({"resultSets": [{"headers": [], "rowSet": []}]}).encode()
        raise TimeoutError("scoreboard down")

    res = sd.fetch_official_nba(conn, fetcher=fetcher, game_dates=["2026-12-25"])
    assert res["ok"] is True
    assert res["team_rows"] == 2
    assert any("nba_stats_opponent" in e for e in res["errors"])
    row = conn.execute("SELECT points_against, pace FROM team_stats WHERE team='Alpha'").fetchone()
    assert row["points_against"] is None      # opponent page missing -> NULL, not invented
    assert row["pace"] == 100.0               # advanced page still landed


def test_espn_fallback_when_stats_nba_unreachable(tmp_path, monkeypatch):
    """All official endpoints down -> Tier-B ESPN rows stored, ok stays False
    (provenance gate remains official-only: projections, never bets)."""
    conn = connect(tmp_path / "t.db")

    def dead_fetcher(url: str) -> bytes:
        raise TimeoutError("The read operation timed out")

    standings = {"children": [{"standings": {"entries": [
        {"team": {"id": "1", "displayName": "Alpha"},
         "stats": [{"name": "wins", "value": 7}, {"name": "losses", "value": 3},
                   {"name": "avgPointsFor", "value": 110.0},
                   {"name": "avgPointsAgainst", "value": 100.0}]},
        {"team": {"id": "2", "displayName": "Beta"},
         "stats": [{"name": "wins", "value": 3}, {"name": "losses", "value": 7},
                   {"name": "avgPointsFor", "value": 100.0},
                   {"name": "avgPointsAgainst", "value": 110.0}]},
    ]}}]}
    import savehumanity.collectors as coll
    monkeypatch.setattr(coll, "espn_standings",
                        lambda sport, season: (standings, {"source_url": "https://site.api.espn.com/x"}))

    res = sd.fetch_official_nba(conn, fetcher=dead_fetcher, game_dates=[])
    assert res["ok"] is False                      # provenance gate unaffected
    assert res["fallback_team_rows"] == 2
    rows = conn.execute("SELECT team, points_for, points_against, wins, source FROM team_stats ORDER BY team").fetchall()
    assert [r["team"] for r in rows] == ["Alpha", "Beta"]
    assert rows[0]["points_for"] == pytest.approx(1100.0)   # 110.0/game x 10 games
    assert rows[0]["wins"] == 7
    assert "Tier B" in rows[0]["source"]
    ing = conn.execute("SELECT kind, source FROM ingestions WHERE kind='espn_standings_fallback'").fetchone()
    assert ing is not None and ing["source"] == "site.api.espn.com"


def test_pipeline_seed_fallback_skipped_when_real_rows_exist(tmp_path, monkeypatch):
    """Seed fiction must not shadow real fallback rows in _live_ingest."""
    import savehumanity.pipeline as pl
    from savehumanity.config import Config

    conn = connect(tmp_path / "t.db")
    conn.execute("INSERT INTO team_stats(league,team,season,games_played,points_for,source) "
                 "VALUES('NBA','Real Team','2026-27',10,1100,'site.api.espn.com (Tier B fallback)')")
    conn.commit()
    monkeypatch.setattr(sd, "fetch_official_nba", lambda c: {"ok": False, "errors": ["down"]})
    monkeypatch.setattr(sd, "link_markets_to_games", lambda c: 0)
    monkeypatch.setattr(sd, "fetch_bytes", lambda url: (_ for _ in ()).throw(TimeoutError("down")))
    # Keep this unit test hermetic on runners with open egress. Without these
    # stubs, Actions inserts live ESPN teams and the assertion below fails even
    # though the seed-fallback guard itself is working correctly.
    monkeypatch.setattr(
        sd, "fetch_espn_league_tierb",
        lambda *a, **k: {"team_rows": 0, "games_stored": 0, "errors": ["offline test"]},
    )
    monkeypatch.setattr(sd, "link_espn_finals_to_slate_games", lambda c: 0)
    import savehumanity.weather as weather
    monkeypatch.setattr(weather, "refresh_live_weather", lambda c: {"errors": []})
    monkeypatch.setattr(
        sd, "fetch_latest_injury_pdf",
        lambda url: (_ for _ in ()).throw(TimeoutError("offline test")),
    )
    summary = {"errors": []}
    ok = pl._live_ingest(conn, Config(), None, summary)
    assert ok is False
    teams = [r[0] for r in conn.execute("SELECT DISTINCT team FROM team_stats")]
    assert teams == ["Real Team"]  # no SEED fiction inserted

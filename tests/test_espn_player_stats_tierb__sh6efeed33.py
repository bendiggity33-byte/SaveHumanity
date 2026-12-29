"""Session sh6efeed33: Tier-B ESPN player game logs -> player_game_stats.

Offline only: synthetic DB + injected summary fetcher; no network.
"""
import json
import sqlite3

import pytest

from savehumanity import db as dbmod
from savehumanity.espn_player_stats__sh6efeed33 import (
    extract_event_id, fetch_all_espn_player_stats_tierb,
    fetch_espn_player_stats_tierb, upsert_player_game_stats)


def _conn(tmp_path):
    return dbmod.connect(tmp_path / "t.db")


def _insert_final_game(conn, game_id="ESPN-NFL-401", league="NFL",
                      date="2026-12-27", home="Kansas City Chiefs",
                      away="Buffalo Bills"):
    conn.execute(
        "INSERT INTO games(game_id,league,date,tip_time,away_team,home_team,status,"
        "away_score,home_score,source,verified,retrieved_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
        (game_id, league, date, None, away, home, "final", 24, 27,
         "espn_scoreboard_tierb", 0, 1000.0))
    conn.commit()


def _summary_payload(date="2026-12-27T18:00Z", team="Kansas City Chiefs"):
    def ath(i, name, pid, stats):
        return {"athlete": {"id": pid, "displayName": name}, "stats": stats}
    return {"header": {"competitions": [{"date": date}]},
            "boxscore": {"players": [
                {"team": {"displayName": team},
                 "statistics": [{"labels": ["MIN", "PTS", "REB", "AST"],
                                "athletes": [ath(1, "Player Alpha", "9001", ["34:30", "28", "7", "9"])]}]},
                {"team": "Buffalo Bills",
                 "statistics": [{"labels": ["MIN", "PTS", "REB", "AST"],
                                "athletes": [ath(2, "Player Beta", "9002", ["30:00", "17", "4", "6"])]}]}]}}


# ---------------------------------------------------------------- extract
def test_extract_event_id():
    assert extract_event_id("ESPN-NFL-401", "NFL") == "401"
    assert extract_event_id("ESPN-NFL-2026-12-27", "NFL") is None      # date fallback
    assert extract_event_id("ESPN-NBA-999x", "NBA") is None             # not numeric
    assert extract_event_id("NBA-official-1", "NBA") is None            # not ESPN
    assert extract_event_id("", "NFL") is None


# ---------------------------------------------------------------- fetcher
def test_fetch_end_to_end_and_verified_zero(tmp_path):
    conn = _conn(tmp_path)
    _insert_final_game(conn)
    seen = []

    def fake_summary(sport_key, event_id):
        seen.append((sport_key, event_id))
        return _summary_payload(), {"source_url": "fixture://summary", "error": None}

    out = fetch_espn_player_stats_tierb(conn, "NFL",
                                        dates_iso=["2026-12-27"],
                                        summary_fetcher=fake_summary)
    assert seen == [("NFL", "401")]
    assert out["games_processed"] == 1 and out["games_skipped"] == 0
    assert out["player_rows"] == 2
    assert out["errors"] == []
    rows = conn.execute("SELECT * FROM player_game_stats ORDER BY player_id").fetchall()
    assert len(rows) == 2
    assert {r["player_id"] for r in rows} == {"espn-NFL-9001", "espn-NFL-9002"}
    assert all(r["verified"] == 0 for r in rows)          # NEVER official evidence
    assert all(r["source"] == "espn_game_summary_tierb" for r in rows)
    assert all(r["game_id"] == "ESPN-NFL-401" for r in rows)
    by_id = {r["player_id"]: r for r in rows}
    assert by_id["espn-NFL-9001"]["points"] == 28.0
    assert by_id["espn-NFL-9001"]["team"] == "Kansas City Chiefs"
    assert by_id["espn-NFL-9002"]["team"] == "Buffalo Bills"
    # ingestion provenance row recorded, hashed, non-raising
    rec = conn.execute("SELECT kind, record_count FROM ingestions WHERE kind='espn_summary_tierb'").fetchone()
    assert rec is not None
    conn.close()


def test_upsert_idempotent_and_blanks_never_stored(tmp_path):
    conn = _conn(tmp_path)
    _insert_final_game(conn)
    def fake_summary(sport_key, event_id):
        return _summary_payload(), {"source_url": "fixture://summary", "error": None}
    fetch_espn_player_stats_tierb(conn, "NFL", dates_iso=["2026-12-27"],
                                 summary_fetcher=fake_summary)
    n1 = conn.execute("SELECT COUNT(*) FROM player_game_stats").fetchone()[0]
    fetch_espn_player_stats_tierb(conn, "NFL", dates_iso=["2026-12-27"],
                                 summary_fetcher=fake_summary)
    n2 = conn.execute("SELECT COUNT(*) FROM player_game_stats").fetchone()[0]
    assert n1 == n2 == 2
    # upsert must refuse rows missing game_id/player_id and must not raise
    assert upsert_player_game_stats(conn, [{"game_id": "", "player_id": "x", "points": 1},
                                           {"game_id": "g", "player_id": "", "points": 1}],
                                    "src", 1000.0) == 0
    conn.close()


def test_skips_nonfinal_unresolvable_and_errors(tmp_path):
    conn = _conn(tmp_path)
    _insert_final_game(conn, game_id="ESPN-NFL-401", date="2026-12-27")
    _insert_final_game(conn, game_id="ESPN-NFL-2026-12-27", date="2026-12-26")  # unresolvable
    _insert_final_game(conn, game_id="ESPN-NFL-402", date="2026-12-26")
    conn.execute("UPDATE games SET status='scheduled' WHERE game_id='ESPN-NFL-402'")
    conn.commit()

    def fake_summary(sport_key, event_id):
        if event_id == "401":
            return None, {"error": "HTTP 500"}
        raise RuntimeError("boom")

    out = fetch_espn_player_stats_tierb(conn, "NFL",
                                        dates_iso=["2026-12-27", "2026-12-26"],
                                        summary_fetcher=fake_summary)
    # 401: fetch returned None -> skipped + error captured
    # unresolvable date-fallback game -> skipped + error captured (not attempted)
    assert out["games_processed"] == 0
    assert out["games_skipped"] == 2
    assert any("HTTP 500" in e for e in out["errors"])
    assert any("no real event id" in e for e in out["errors"])
    assert conn.execute("SELECT COUNT(*) FROM player_game_stats").fetchone()[0] == 0
    conn.close()


def test_league_scoped_query_and_limit(tmp_path):
    conn = _conn(tmp_path)
    _insert_final_game(conn, game_id="ESPN-NFL-401", date="2026-12-27", league="NFL")
    _insert_final_game(conn, game_id="ESPN-NFL-402", date="2026-12-27", league="NFL")
    _insert_final_game(conn, game_id="ESPN-NBA-550", date="2026-12-27", league="NBA")
    conn.commit()
    out = fetch_espn_player_stats_tierb(conn, "NFL", dates_iso=["2026-12-27"],
                                        summary_fetcher=lambda sk, eid: (None, {"error": "x"}),
                                        event_limit=1)
    # league scoping must not ingest NBA games; limit applies
    ids = conn.execute("SELECT game_id FROM games WHERE source='espn_scoreboard_tierb'").fetchall()
    assert len(ids) == 3
    assert out["games_processed"] == 0 and out["games_skipped"] == 1
    conn.close()


def test_all_leagues_totals_and_never_raises_on_bad_league(tmp_path):
    conn = _conn(tmp_path)
    out = fetch_all_espn_player_stats_tierb(conn, dates_iso=None,
                                            summary_fetcher=lambda sk, eid: (None, {"error": "x"}))
    assert set(out["per_league"].keys()) == {
        "NBA", "NFL", "NCAA Football", "NCAA Men's Basketball", "NCAA Women's Basketball"}
    assert out["totals"]["games_processed"] == 0
    assert out["totals"]["player_rows"] == 0
    # a garbage league is reported in errors, never raised
    res = fetch_espn_player_stats_tierb(conn, "NCAA Tennis")
    assert res["games_processed"] == 0 and res["errors"]
    conn.close()


# ---------------------------------------------------------------- wiring
def test_live_mode_wires_espn_player_logs(tmp_path, monkeypatch):
    """run_pipeline(mode='live') ingest must exercise fetch_all_espn_player_stats_tierb."""
    import datetime as dt
    from savehumanity import sports_data, weather
    from savehumanity.pipeline import run_pipeline
    from savehumanity.kalshi_client import KalshiClient, MockKalshiTransport
    import savehumanity.espn_player_stats__sh6efeed33 as eps

    monkeypatch.setattr(sports_data, "fetch_official_nba",
                        lambda conn: {"ok": True, "team_rows": 2, "player_rows": 2,
                                      "games_stored": 1, "verified_finals": 0, "errors": []})
    monkeypatch.setattr(sports_data, "link_markets_to_games", lambda conn: 0)
    monkeypatch.setattr(sports_data, "fetch_espn_league_tierb",
                        lambda conn, label, **kw: {"league": label, "team_rows": 2,
                                                   "games_stored": 1, "finals": 1, "errors": []})
    monkeypatch.setattr(sports_data, "link_espn_finals_to_slate_games", lambda conn: 0)
    monkeypatch.setattr(sports_data, "fetch_latest_injury_pdf",
                        lambda url: {"blob": b"<html>", "source_url": "fixture://inj",
                                     "revision_time": None, "content_kind": "html"})
    monkeypatch.setattr(sports_data, "store_injury_report",
                        lambda blob, src, conn, league=None, report_time=None: {"path": "fixture"})
    monkeypatch.setattr(weather, "refresh_live_weather", lambda conn: {"revisions": [], "errors": []})

    captured = {}

    def fake_all(conn, *, dates_iso=None, summary_fetcher=None, event_limit=60, retrieved_at=None):
        captured["dates_iso"] = dates_iso
        captured["event_limit"] = event_limit
        return {"per_league": {"NFL": {"games_processed": 1, "player_rows": 2}},
                "totals": {"games_processed": 1, "games_skipped": 0, "player_rows": 2}}

    monkeypatch.setattr(eps, "fetch_all_espn_player_stats_tierb", fake_all)

    client = KalshiClient(transport=MockKalshiTransport(markets={}))
    out = run_pipeline(mode="live", db_path=tmp_path / "live.db",
                       cfg=None, kalshi_client=client,
                       artifact_root=tmp_path / "artifacts")
    today = dt.date.today()
    assert captured["dates_iso"] == [today.isoformat(), (today - dt.timedelta(days=1)).isoformat()]
    assert captured["event_limit"] == 60
    assert out["espn_player_logs"]["totals"]["player_rows"] == 2
    assert out["provenance_ok"] is True

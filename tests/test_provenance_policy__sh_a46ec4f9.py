"""Regression tests for the isolated sh_a46ec4f9 provenance research screen."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from savehumanity.db import connect
from savehumanity.provenance_policy__sh_a46ec4f9 import (
    DEMO,
    SYNTHETIC,
    TIER_A,
    TIER_B,
    UNVERIFIED,
    assess_record,
    classify_source,
    evaluate_game_provenance,
    evaluate_market_ratings_provenance,
    sanitize_url,
)
ROOT = Path(__file__).resolve().parents[1]
TS = 1_800_000_000.0
ESPN = "site.api.espn.com"
ESPN_URL = "https://site.api.espn.com/apis/v2/sports/basketball/nba/standings?season=2026"


def _ingestion(conn, ts: float, source: str, url: str, kind: str, sha: str) -> None:
    conn.execute(
        "INSERT INTO ingestions(source,source_url,retrieved_at,payload_sha256,kind,record_count,notes) "
        "VALUES(?,?,?,?,?,?,?)",
        (source, url, ts, sha, kind, 1, "test fixture"),
    )


def _stats(conn, team: str, ts: float, sha: str, *, source: str = ESPN) -> None:
    conn.execute(
        "INSERT INTO team_stats(league,team,season,games_played,wins,losses,points_for,points_against,"
        "opp_points_for,opp_points_against,pace,off_rating,def_rating,net_rating,source,retrieved_at,payload_sha256) "
        "VALUES('NBA',?, '2026',10,5,5,1000,900,1100,1000,90,110,100,10,?,?,?)",
        (team, source, ts, sha),
    )


def _complete_tier_b_fixture(conn):
    """A complete, hashed ESPN input set; useful for testing the screen itself."""
    _ingestion(conn, TS, ESPN, ESPN_URL, "espn_scoreboard", "a" * 64)
    _ingestion(conn, TS, ESPN, ESPN_URL, "espn_standings_fallback", "b" * 64)
    _ingestion(conn, TS, ESPN, ESPN_URL, "espn_player_stats", "c" * 64)
    _ingestion(conn, TS, ESPN, "https://site.api.espn.com/injuries", "espn_injuries", "d" * 64)
    conn.execute(
        "INSERT INTO games(game_id,league,date,away_team,home_team,status,source,verified,retrieved_at) "
        "VALUES('G-TEST','NBA','2026-12-28','Away Club','Home Club','scheduled',?,0,?)",
        (ESPN, TS),
    )
    _stats(conn, "Away Club", TS, "b" * 64)
    _stats(conn, "Home Club", TS, "b" * 64)
    for team, pid in (("Away Club", "p-away"), ("Home Club", "p-home")):
        conn.execute(
            "INSERT INTO players(player_id,league,team,name,season_ppg,minutes_share,source,retrieved_at) "
            "VALUES(?, 'NBA', ?, ?, 20.0, 0.5, ?, ?)",
            (pid, team, pid, ESPN, TS),
        )
        conn.execute(
            "INSERT INTO injuries(league,team,player,status,source_url,payload_sha256,retrieved_at) "
            "VALUES('NBA',?,?, 'ACTIVE', ?, ?, ?)",
            (team, "injured-" + pid, "https://site.api.espn.com/injuries", "d" * 64, TS),
        )
    conn.commit()
    return dict(conn.execute("SELECT * FROM games WHERE game_id='G-TEST'").fetchone())


def test_source_tiers_and_lookalike_host_are_fail_closed():
    assert classify_source("stats.nba.com", "https://stats.nba.com/stats") == TIER_A
    assert classify_source(ESPN + " (Tier B fallback)", ESPN_URL) == TIER_B
    assert classify_source("kalshi_demo", "https://external-api.demo.kalshi.co/trade-api/v2/markets") == DEMO
    assert classify_source("kalshi_demo", "https://external-api.demo.kalshi.co.evil.example/markets") == UNVERIFIED
    assert classify_source("SEED_SYNTHETIC", "seed://synthetic") == SYNTHETIC
    assert classify_source("unknown-provider", "https://example.invalid/feed") == UNVERIFIED


def test_url_sanitizer_removes_userinfo_and_query_tokens():
    assert sanitize_url("https://user:secret@example.com/feed?token=secret") == "https://example.com/feed"


def test_exact_hash_and_timestamp_are_required():
    conn = connect(":memory:")
    _ingestion(conn, TS, ESPN, ESPN_URL, "espn_standings_fallback", "b" * 64)
    _stats(conn, "Away Club", TS, "b" * 64)
    conn.commit()
    from savehumanity.provenance_policy__sh_a46ec4f9 import IngestionIndex
    index = IngestionIndex(conn)
    row = dict(conn.execute("SELECT * FROM team_stats WHERE team='Away Club'").fetchone())
    good = assess_record(conn, "team_stats", row, index, TS)
    assert good["verified"] is True
    assert good["hash_evidence"] == "row_sha256"
    row["payload_sha256"] = "f" * 64
    bad = assess_record(conn, "team_stats", row, index, TS)
    assert bad["verified"] is False
    assert bad["hash_evidence"] == "none"
    conn.close()


def test_complete_tier_b_fixture_passes_both_research_screens():
    conn = connect(":memory:")
    game = _complete_tier_b_fixture(conn)
    ratings = evaluate_market_ratings_provenance(conn, game, TS)
    assert ratings["ok"] is True, ratings["reasons"]
    full = evaluate_game_provenance(conn, game, TS, "tier_b_demo_research")
    assert full["ok"] is True, full["reasons"]
    # The existing official-only screen does not get relaxed by this fixture.
    official = evaluate_game_provenance(conn, game, TS, "tier_a")
    assert official["ok"] is False
    conn.close()


def test_tier_b_still_blocks_missing_player_and_injury_inputs():
    conn = connect(":memory:")
    game = _complete_tier_b_fixture(conn)
    conn.execute("DELETE FROM players")
    conn.execute("DELETE FROM injuries")
    conn.commit()
    result = evaluate_game_provenance(conn, game, TS, "tier_b_demo_research")
    assert result["ok"] is False
    reasons = " ".join(result["reasons"])
    assert "missing player-stat rows" in reasons
    assert "current injury rows are missing" in reasons
    conn.close()


def test_synthetic_inputs_never_pass_tier_b():
    conn = connect(":memory:")
    game = _complete_tier_b_fixture(conn)
    conn.execute("UPDATE games SET source='SEED_SYNTHETIC' WHERE game_id='G-TEST'")
    conn.commit()
    game = dict(conn.execute("SELECT * FROM games WHERE game_id='G-TEST'").fetchone())
    result = evaluate_game_provenance(conn, game, TS, "tier_b_demo_research")
    assert result["ok"] is False
    assert any("SYNTHETIC" in reason for reason in result["reasons"])
    conn.close()


def test_preregistration_is_frozen_and_non_emitting():
    path = ROOT / "strategies" / "prereg_provenance_tierb_demo__sh_a46ec4f9.json"
    spec = json.loads(path.read_text())
    assert spec["emitting"] is False
    assert spec["execution"]["enabled"] is False
    assert spec["execution"]["real_money"] == "hard-disabled"
    assert spec["provenance_policy"]["stake_cap_units"] == 0.25


@pytest.mark.skipif(not (ROOT / "data" / "provenance_policy__sh_a46ec4f9.json").exists(), reason="run generator first")
def test_generated_payload_preserves_read_only_and_path_distinction():
    payload = json.loads((ROOT / "data" / "provenance_policy__sh_a46ec4f9.json").read_text())
    assert payload["database_sha256_before"] == payload["database_sha256_after"]
    assert payload["signal_summary"]["sports_potentially_unlocked_by_tier_b"] == 0
    assert payload["signal_summary"]["market_slate_proposal_changed"] is False
    assert payload["preregistration"]["emitting"] is False

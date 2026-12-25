"""Regression tests for canonical demo-execution and provenance safeguards.

Session: arena/66858f31-savehumanity.  These tests use only local fixtures and
mock transports; they never contact Kalshi or place a real-money order.
"""
from __future__ import annotations

import time
from datetime import datetime, timezone

import pytest

from savehumanity.config import Config
from savehumanity.db import connect
from savehumanity.gates import evaluate_gates as evaluate_context_gates
from savehumanity.kalshi_client import KalshiClient, KalshiError, MockKalshiTransport
from savehumanity.kalshi_markets import ingest_kalshi_markets
from savehumanity.pipeline import _live_ingest, _process_game
from savehumanity.sports_data import record_ingestion
from savehumanity.validation import (align_moneyline, current_injury_rows,
                                     decision_from_gates, evaluate_gates,
                                     game_provenance, input_freshness,
                                     market_provenance, prop_side)


CFG = Config()


def _gate_kwargs(**overrides):
    values = dict(
        cfg=CFG,
        freshness_hours={"schedule": 1, "stats": 2, "injuries": 1, "market": 0.1},
        provenance_ok=True,
        ev_usd=0.10,
        disagreement=0.05,
        luck_z_abs=0.5,
        n_sims=20_000,
        mc_stderr=0.003,
        injury_swing=0.03,
        relied_player_out_unpriced=False,
        spread_usd=0.04,
        open_interest=500,
        exposure_after_fraction=0.05,
        units_planned=0.5,
        units_used_today=2,
        duplicate_open_order=False,
    )
    values.update(overrides)
    return values


def _gate(gates, name):
    return next(row for row in gates if row["gate_name"] == name)


def test_freshness_requires_all_input_classes_and_finite_ages():
    assert _gate(evaluate_gates(**_gate_kwargs()), "FRESHNESS")["passed"] is True
    for missing in ("schedule", "stats", "injuries", "market"):
        freshness = {"schedule": 1, "stats": 2, "injuries": 1, "market": 0.1}
        del freshness[missing]
        assert _gate(evaluate_gates(**_gate_kwargs(freshness_hours=freshness)), "FRESHNESS")["passed"] is False
    for bad in (None, float("nan"), float("inf"), -1):
        freshness = {"schedule": 1, "stats": 2, "injuries": 1, "market": bad}
        assert _gate(evaluate_gates(**_gate_kwargs(freshness_hours=freshness)), "FRESHNESS")["passed"] is False


def test_decision_requires_ten_distinct_gates():
    gates = evaluate_gates(**_gate_kwargs())
    assert decision_from_gates(gates, CFG)["decision"] == "BET"
    incomplete = decision_from_gates(gates[:-1], CFG)
    assert incomplete["decision"] == "REJECT"
    assert "incomplete" in incomplete["reason"]


def test_demo_url_allowlist_rejects_lookalikes_and_order_boundary_is_rechecked():
    valid = (
        "https://external-api.demo.kalshi.co/trade-api/v2",
        "https://demo-api.kalshi.co/trade-api/v2/",
    )
    for url in valid:
        assert KalshiClient(base_url=url, transport=MockKalshiTransport()).base_url == url.rstrip("/")
    invalid = (
        "https://demo-api.kalshi.co.evil.invalid/trade-api/v2",
        "https://api.kalshi.com/trade-api/v2?demo=1",
        "http://demo-api.kalshi.co/trade-api/v2",
        "https://demo-api.kalshi.co@evil.invalid/trade-api/v2",
        "https://demo-api.kalshi.co:444/trade-api/v2",
    )
    for url in invalid:
        with pytest.raises(KalshiError):
            KalshiClient(base_url=url, transport=MockKalshiTransport(), allow_live_trading=True)
    transport = MockKalshiTransport()
    client = KalshiClient(transport=transport)
    client.base_url = "https://demo-api.kalshi.co.evil.invalid/trade-api/v2"
    with pytest.raises(KalshiError):
        client.place_order(ticker="KXTEST", action="buy", side="yes", count=1,
                           yes_price_cents=50, client_order_id="must-not-send")
    assert not any(call[0] == "POST" for call in transport.calls)
    with pytest.raises(KalshiError):
        client.get_balance()
    assert not transport.calls


def _raw_market(ticker="KXNBAGAME-TEST"):
    return {
        "ticker": ticker,
        "event_ticker": "KXNBAGAME-TEST-EVENT",
        "series_ticker": "KXNBAGAME",
        "title": "Home Team wins",
        "yes_bid_dollars": "0.5600",
        "yes_ask_dollars": "0.6000",
        "last_price_dollars": "0.5800",
        "volume_fp": "10.00",
        "open_interest_fp": "500.00",
        "close_time": "2026-12-29T00:00:00Z",
    }


class _MarketClient:
    base_url = "https://external-api.demo.kalshi.co/trade-api/v2"

    def __init__(self, market):
        self.market = market

    def get_markets(self, **kwargs):
        return {"markets": [self.market], "cursor": ""}


def _insert_market(conn, ticker, source, game_source="stats.nba.com"):
    conn.execute(
        "INSERT INTO games(game_id,league,date,away_team,home_team,status,source,verified,retrieved_at) "
        "VALUES(?,?,?,?,?,?,?,?,?)",
        ("G1", "NBA", "2026-12-26", "Away Team", "Home Team", "scheduled", game_source, 0, time.time()))
    conn.execute(
        "INSERT INTO markets(ticker,title,category,league,game_id,market_kind,side_team,line,source,retrieved_at) "
        "VALUES(?,?,?,?,?,?,?,?,?,?)",
        (ticker, "Old title", "NBA", "NBA", "G1", "moneyline", "Home Team", None, source, time.time()))
    conn.commit()


def test_market_refresh_preserves_live_linkage_and_records_payload_hash(tmp_path):
    conn = connect(tmp_path / "markets.db")
    ticker = "KXNBAGAME-TEST"
    _insert_market(conn, ticker, "kalshi_demo")
    summary = {"errors": []}
    assert ingest_kalshi_markets(conn, _MarketClient(_raw_market(ticker)), CFG, summary) == 1
    row = conn.execute("SELECT * FROM markets WHERE ticker=?", (ticker,)).fetchone()
    assert row["game_id"] == "G1"
    assert row["market_kind"] == "moneyline"
    assert row["side_team"] == "Home Team"
    assert row["yes_mid"] == pytest.approx(0.58)
    ingestion = conn.execute("SELECT * FROM ingestions WHERE kind='kalshi_demo_markets'").fetchone()
    assert ingestion["payload_sha256"] and ingestion["source_url"].startswith("https://")
    assert ingestion["retrieved_at"] == row["retrieved_at"]
    conn.close()


def test_market_refresh_does_not_launder_synthetic_linkage(tmp_path):
    conn = connect(tmp_path / "markets.db")
    ticker = "KXNBAGAME-TEST"
    _insert_market(conn, ticker, "SEED_SYNTHETIC", game_source="SEED_SYNTHETIC")
    ingest_kalshi_markets(conn, _MarketClient(_raw_market(ticker)), CFG, {"errors": []})
    row = conn.execute("SELECT * FROM markets WHERE ticker=?", (ticker,)).fetchone()
    assert row["source"] == "kalshi_demo"
    assert row["game_id"] is None
    assert row["market_kind"] is None
    assert row["side_team"] is None
    conn.close()


def test_ingest_refuses_non_demo_client_before_fetch(tmp_path):
    conn = connect(tmp_path / "bad-client.db")
    client = _MarketClient(_raw_market("KXNBAGAME-TEST"))
    client.base_url = "https://api.kalshi.com/trade-api/v2"
    summary = {"errors": []}
    assert ingest_kalshi_markets(conn, client, CFG, summary) == 0
    assert summary["errors"]
    assert conn.execute("SELECT COUNT(*) FROM markets").fetchone()[0] == 0
    assert conn.execute("SELECT COUNT(*) FROM ingestions").fetchone()[0] == 0
    conn.close()


def test_market_refresh_clears_orphaned_linkage(tmp_path):
    conn = connect(tmp_path / "orphan.db")
    ticker = "KXNBAGAME-TEST"
    _insert_market(conn, ticker, "kalshi_demo")
    conn.execute("UPDATE markets SET game_id='MISSING' WHERE ticker=?", (ticker,))
    ingest_kalshi_markets(conn, _MarketClient(_raw_market(ticker)), CFG, {"errors": []})
    row = conn.execute("SELECT game_id,market_kind,side_team FROM markets WHERE ticker=?", (ticker,)).fetchone()
    assert tuple(row) == (None, None, None)
    conn.close()


def _context(**overrides):
    values = {
        "retrieved_at_iso": datetime.now(timezone.utc).isoformat(),
        "provenance_ok": True,
        "edge": 0.08,
        "ev_per_contract": 0.05,
        "estimator_disagreement": 0.05,
        "luck_z_home": 0.5,
        "luck_z_away": -0.4,
        "injury_status_known": True,
        "rest_diff_days": 0,
        "travel_miles_diff": 100.0,
        "spread_dollars": 0.04,
        "open_interest": 100.0,
        "daily_risk_units_after": 2.0,
        "demo_only_confirmed": True,
        "duplicate_client_order_id": False,
    }
    values.update(overrides)
    return values


def test_context_gate_api_imports_and_provenance_is_a_hard_stop():
    assert evaluate_context_gates(_context())["decision"] == "TRADE"
    rejected = evaluate_context_gates(_context(provenance_ok=False))
    assert rejected["decision"] == "NO_TRADE"
    assert rejected["hard_block_provenance"] is True
    incomplete = evaluate_context_gates({"demo_only_confirmed": True, "daily_risk_units_after": 0})
    assert incomplete["decision"] == "NO_TRADE"
    assert incomplete["complete_gate_set"] is False


def _official_game_fixture(conn):
    """Build a complete, internally linked official NBA batch offline."""
    ts = time.time()
    game = {
        "game_id": "NBA-OFFICIAL-1", "league": "NBA", "date": "2026-12-26",
        "home_team": "Home Team", "away_team": "Away Team",
        "source": "stats.nba.com", "retrieved_at": ts,
    }
    conn.execute(
        "INSERT INTO games(game_id,league,date,away_team,home_team,status,source,verified,retrieved_at) "
        "VALUES(?,?,?,?,?,?,?,?,?)",
        (game["game_id"], "NBA", game["date"], "Away Team", "Home Team",
         "scheduled", "stats.nba.com", 0, ts))
    urls = {
        "nba_stats_traditional": "https://stats.nba.com/traditional",
        "nba_stats_opponent": "https://stats.nba.com/opponent",
        "nba_stats_advanced": "https://stats.nba.com/advanced",
        "nba_player_stats": "https://stats.nba.com/players",
        "nba_scoreboard": "https://stats.nba.com/scoreboard",
    }
    digests = {}
    for kind, url in urls.items():
        notes = f"GameDate={game['date']}" if kind == "nba_scoreboard" else ""
        digests[kind] = record_ingestion(
            conn, "stats.nba.com", url, kind.encode(), kind, 1, notes,
            retrieved_at=ts)["sha256"]
    for team in ("Home Team", "Away Team"):
        conn.execute(
            "INSERT INTO team_stats(league,team,season,games_played,points_for,source,retrieved_at,payload_sha256) "
            "VALUES(?,?,?,?,?,?,?,?)",
            ("NBA", team, "2026-27", 10, 1000.0, "stats.nba.com", ts,
             digests["nba_stats_traditional"]))
        conn.execute(
            "INSERT INTO players(player_id,league,team,name,source,retrieved_at) VALUES(?,?,?,?,?,?)",
            (f"NBA-{team}", "NBA", team, f"Player {team}", "stats.nba.com", ts))
    injury_hash = record_ingestion(
        conn, "official.nba.com", "https://official.nba.com/nba-injury-report/",
        b"official injury payload", "injury_report_pdf", 1,
        "league=NBA report_time=2026-12-26", retrieved_at=ts)["sha256"]
    for team in ("Home Team", "Away Team"):
        conn.execute(
            "INSERT INTO injuries(league,team,player,status,retrieved_at,payload_sha256,source_url) "
            "VALUES(?,?,?,?,?,?,?)",
            ("NBA", team, f"Player {team}", "QUESTIONABLE", ts, injury_hash,
             "https://official.nba.com/nba-injury-report/"))
    conn.commit()
    home_stats = dict(conn.execute("SELECT * FROM team_stats WHERE team='Home Team'").fetchone())
    away_stats = dict(conn.execute("SELECT * FROM team_stats WHERE team='Away Team'").fetchone())
    home_players = [dict(r) for r in conn.execute("SELECT * FROM players WHERE team='Home Team'")]
    away_players = [dict(r) for r in conn.execute("SELECT * FROM players WHERE team='Away Team'")]
    injury_rows = [dict(r) for r in conn.execute("SELECT * FROM injuries ORDER BY team")]
    return game, home_stats, away_stats, home_players, away_players, injury_rows


def test_per_game_provenance_requires_each_linked_input_class(tmp_path):
    conn = connect(tmp_path / "official.db")
    fixture = _official_game_fixture(conn)
    game, home_stats, away_stats, home_players, away_players, injury_rows = fixture
    ok, reasons = game_provenance(
        conn, game, home_stats, away_stats, home_players, away_players, injury_rows)
    assert ok, reasons
    ages = input_freshness(conn, game, home_stats, away_stats, home_players, away_players, injury_rows)
    assert all(0 <= age < 1 for age in ages.values())

    # A synthetic row cannot borrow provenance from the otherwise valid batch.
    conn.execute("UPDATE players SET source='SEED_SYNTHETIC' WHERE player_id='NBA-Away Team'")
    away_players = [dict(r) for r in conn.execute("SELECT * FROM players WHERE team='Away Team'")]
    ok, reasons = game_provenance(
        conn, game, home_stats, away_stats, home_players, away_players, injury_rows)
    assert not ok and any("player" in reason for reason in reasons)
    conn.close()


def test_current_injury_rows_select_newest_revision_regardless_of_order():
    rows = [
        {"team": "Home", "player": "P", "retrieved_at": 100, "id": 1, "status": "OUT"},
        {"team": "Home", "player": "P", "retrieved_at": 300, "id": 3, "status": "QUESTIONABLE"},
        {"team": "Home", "player": "P", "retrieved_at": 200, "id": 2, "status": "DOUBTFUL"},
    ]
    current = current_injury_rows(rows)
    assert len(current) == 1 and current[0]["status"] == "QUESTIONABLE"


def test_per_game_freshness_does_not_use_unrelated_fresh_ingestion(tmp_path):
    conn = connect(tmp_path / "freshness.db")
    game, home_stats, away_stats, home_players, away_players, injury_rows = _official_game_fixture(conn)
    old = time.time() - 10 * 86400
    conn.execute("UPDATE games SET retrieved_at=? WHERE game_id=?", (old, game["game_id"]))
    game["retrieved_at"] = old
    record_ingestion(
        conn, "stats.nba.com", "https://stats.nba.com/unrelated",
        b"unrelated fresh scoreboard", "nba_scoreboard", 1, "GameDate=2026-12-25")
    ages = input_freshness(conn, game, home_stats, away_stats, home_players, away_players, injury_rows)
    assert ages["schedule"] > 24
    conn.close()


def test_market_side_parsing_is_conservative():
    game = {"home_team": "Home Team", "away_team": "Away Team"}
    assert align_moneyline(game, {"market_kind": "moneyline", "title": "Home Team wins"}) == "Home Team"
    assert align_moneyline(game, {"market_kind": "moneyline", "title": "Away Team wins"}) == "Away Team"
    assert align_moneyline(game, {"market_kind": "moneyline", "title": "Home Team vs Away Team"}) is None
    assert align_moneyline(game, {"market_kind": "moneyline", "title": "Home Team vs Away Team",
                                  "side_team": "Home Team"}) is None
    assert align_moneyline(game, {"market_kind": "moneyline", "title": "Home Team"}) is None
    assert align_moneyline(game, {"market_kind": "moneyline", "title": "Away Team wins",
                                  "side_team": "Home Team"}) is None
    assert prop_side({"title": "Player Over 24.5 points"}) == "over"
    assert prop_side({"title": "Player Under 24.5 points"}) == "under"
    assert prop_side({"title": "Player 24.5+ points"}) == "over"
    assert prop_side({"title": "Player 24.5 points"}) is None


def test_market_provenance_rejects_a_different_batch_timestamp(tmp_path):
    conn = connect(tmp_path / "market-provenance.db")
    ticker = "KXNBAGAME-TEST"
    _insert_market(conn, ticker, "kalshi_demo")
    ingest_kalshi_markets(conn, _MarketClient(_raw_market(ticker)), CFG, {"errors": []})
    row = dict(conn.execute("SELECT * FROM markets WHERE ticker=?", (ticker,)).fetchone())
    ok, reasons = market_provenance(conn, row)
    assert ok, reasons
    conn.execute("UPDATE markets SET retrieved_at=retrieved_at+1 WHERE ticker=?", (ticker,))
    row = dict(conn.execute("SELECT * FROM markets WHERE ticker=?", (ticker,)).fetchone())
    ok, reasons = market_provenance(conn, row)
    assert not ok and reasons
    conn.close()


def _add_pipeline_demo_market(conn, game):
    ts = game["retrieved_at"]
    record_ingestion(
        conn, "kalshi_demo", "https://external-api.demo.kalshi.co/trade-api/v2/markets",
        b'{"markets":[{"ticker":"KXHOME"}]}', "kalshi_demo_markets", 1,
        retrieved_at=ts)
    conn.execute(
        "INSERT INTO markets(ticker,title,category,league,game_id,market_kind,side_team,"
        "yes_bid,yes_ask,yes_mid,last_price,open_interest,source,retrieved_at) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        ("KXHOME", "Home Team wins", "NBA", "NBA", game["game_id"], "moneyline", None,
         0.36, 0.40, 0.38, 0.38, 500, "kalshi_demo", ts))
    conn.commit()


def _run_official_pipeline_fixture(conn, fixture, client):
    game, home_stats, away_stats, home_players, away_players, injury_rows = fixture
    game = dict(conn.execute("SELECT * FROM games WHERE game_id=?", (game["game_id"],)).fetchone())
    _add_pipeline_demo_market(conn, game)
    summary = {"errors": [], "rejections": 0, "signals": 0, "bets": 0}
    cfg = Config()
    cfg.n_simulations = 20_000
    _process_game(conn, cfg, game, {}, 0.6, 0.6, {}, True, client, summary, "live")
    return summary


def test_pipeline_positive_path_uses_only_mock_demo_transport(tmp_path):
    conn = connect(tmp_path / "positive.db")
    fixture = _official_game_fixture(conn)
    transport = MockKalshiTransport()
    client = KalshiClient(transport=transport)
    summary = _run_official_pipeline_fixture(conn, fixture, client)
    assert summary["bets"] == 1 and summary["signals"] == 1
    assert conn.execute("SELECT COUNT(*) FROM trades WHERE source='kalshi_demo'").fetchone()[0] == 1
    assert [call[0] for call in transport.calls] == ["POST"]
    assert transport.calls[0][1].startswith("https://external-api.demo.kalshi.co/")
    conn.close()


def test_pipeline_missing_player_batch_blocks_demo_order(tmp_path):
    conn = connect(tmp_path / "blocked.db")
    fixture = _official_game_fixture(conn)
    conn.execute("DELETE FROM ingestions WHERE kind='nba_player_stats'")
    transport = MockKalshiTransport()
    client = KalshiClient(transport=transport)
    summary = _run_official_pipeline_fixture(conn, fixture, client)
    assert summary["bets"] == 0 and summary["signals"] == 1
    assert conn.execute("SELECT decision FROM signals").fetchone()[0] == "REJECT"
    assert conn.execute("SELECT COUNT(*) FROM trades").fetchone()[0] == 0
    assert not any(call[0] == "POST" for call in transport.calls)
    conn.close()


def test_pipeline_live_without_client_never_writes_local_trade(tmp_path):
    conn = connect(tmp_path / "no-client.db")
    fixture = _official_game_fixture(conn)
    summary = _run_official_pipeline_fixture(conn, fixture, None)
    assert summary["bets"] == 0 and summary["signals"] == 1
    assert conn.execute("SELECT decision FROM signals").fetchone()[0] == "REJECT"
    assert conn.execute("SELECT COUNT(*) FROM trades").fetchone()[0] == 0
    conn.close()


def test_live_auth_failure_continues_official_research(tmp_path, monkeypatch):
    import savehumanity.sports_data as sports_data

    class _AuthFailure:
        def get_balance(self):
            raise RuntimeError("demo authentication unavailable")

    conn = connect(tmp_path / "auth-failure.db")
    monkeypatch.setattr(sports_data, "fetch_official_nba",
                        lambda conn: {"ok": True, "errors": [], "team_rows": 1})
    monkeypatch.setattr(sports_data, "link_markets_to_games", lambda conn: 0)
    monkeypatch.setattr(sports_data, "fetch_bytes", lambda url: b"offline injury fixture")
    monkeypatch.setattr(sports_data, "store_injury_report",
                        lambda *args, **kwargs: {"path": "offline-injury-fixture"})
    summary = {"errors": []}
    ok = _live_ingest(conn, CFG, _AuthFailure(), summary)
    assert ok is True
    assert summary["kalshi_authenticated"] is False
    assert summary["official_nba"]["ok"] is True
    assert any("auth failed" in error for error in summary["errors"])
    conn.close()

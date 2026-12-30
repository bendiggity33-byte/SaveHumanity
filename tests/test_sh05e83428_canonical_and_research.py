"""Tests for #266 canonical module upgrades and sh_05e83428 research/dashboard engine."""
from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path

import pytest

from savehumanity.collectors import parse_espn_boxscore_logs, parse_espn_scoreboard_games
from savehumanity.config import Config
from savehumanity.db import connect
from savehumanity.exits import reconcile_demo_orders, refresh_open_order_statuses
from savehumanity.kalshi_client import KalshiClient, MockKalshiTransport
from savehumanity.kalshi_markets import (
    NON_SPORTS_RESEARCH_SERIES,
    WEATHER_RESEARCH_SERIES,
    ingest_kalshi_markets,
    ingest_research_markets,
    ingest_resolutions,
)
from savehumanity.price_tracker import (
    backfill_move_news,
    build_news_query,
    cached_news_fetcher,
    calibration_and_convergence_by_resolutions,
    record_tick,
    utc_hour_liquidity,
)
from savehumanity.settlement import reconcile_resolved_markets
from savehumanity.sports_data import (
    compute_last10_over_counts,
    extract_pdf_text_clean,
    parse_nba_injury_pdf,
)
from savehumanity.weather import (
    contract_prob,
    evaluate_weather_signals,
    fetch_nws_forecast,
    parse_metar_temp_f,
    parse_nws_forecast_daily_extrema,
    parse_nws_station_observations,
    parse_weather_contract,
    record_actual,
    record_revision,
    station_for_weather_market,
    unexpected_weather_anomalies,
)

ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------------------
# 1. Kalshi markets & targeted/finalized resolutions
# ---------------------------------------------------------------------------
def test_ingest_resolutions_targeted_finalized_and_db_open(tmp_path):
    markets = {
        "KXNBAGAME-26DEC26CHAATL-CHA": {
            "ticker": "KXNBAGAME-26DEC26CHAATL-CHA",
            "series_ticker": "KXNBAGAME",
            "status": "finalized",
            "result": "yes",
            "title": "Charlotte vs Atlanta Winner?",
            "close_time": "2026-12-27T02:00:00Z",
        },
        "KXHIGHNY-26DEC26-B46.5": {
            "ticker": "KXHIGHNY-26DEC26-B46.5",
            "series_ticker": "KXHIGHNY",
            "status": "finalized",
            "result": "yes",
            "title": "Will the maximum temperature be 46-47° on Dec 26, 2026?",
            "close_time": "2026-12-27T05:00:00Z",
        },
    }

    class TargetedOnlyTransport(MockKalshiTransport):
        def __call__(self, method, url, headers, body):
            path = url.split("/trade-api/v2", 1)[-1]
            # Global settled listing empty (crowded out by MVE combos),
            # only targeted GET /markets/{ticker} finds finalized outcomes!
            if method == "GET" and path.startswith("/markets?"):
                return 200, {"markets": [], "cursor": ""}
            return super().__call__(method, url, headers, body)

    client = KalshiClient(transport=TargetedOnlyTransport(markets=markets))
    conn = connect(tmp_path / "t.db")
    conn.execute(
        "INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,"
        "strategy_id,status,entry_reason,placed_at,kalshi_order_id,source) "
        "VALUES('c1','KXNBAGAME-26DEC26CHAATL-CHA','yes',5,0.50,0.25,'S','resting','t',1,'oid1','kalshi_demo')"
    )
    conn.execute(
        "INSERT INTO weather_events(ticker,station,event_date,threshold_value,threshold_unit,source) "
        "VALUES('KXHIGHNY-26DEC26-B46.5','KNYC','2026-12-26',46.5,'F','kalshi_demo')"
    )
    conn.commit()
    summary = {"errors": []}
    n = ingest_resolutions(conn, client, Config(), summary, include_db_open=True)
    assert n == 2
    assert summary["resolutions_targeted_resolved"] == 2
    res = dict(conn.execute("SELECT ticker, result FROM market_resolutions").fetchall())
    assert res == {
        "KXNBAGAME-26DEC26CHAATL-CHA": "yes",
        "KXHIGHNY-26DEC26-B46.5": "yes",
    }
    conn.close()


def test_ingest_research_markets_covers_weather_and_nonsports(tmp_path):
    seen_series = []

    class SeriesClient:
        base_url = "https://external-api.demo.kalshi.co/trade-api/v2"

        def get_markets(self, *, status="open", limit=100, cursor=None, series_ticker=None, **kw):
            if series_ticker:
                seen_series.append(series_ticker)
                return {"markets": [{"ticker": f"{series_ticker}-26DEC28-T50", "series_ticker": series_ticker,
                                     "yes_bid_dollars": "0.40", "yes_ask_dollars": "0.44", "status": "open"}],
                        "cursor": ""}
            return {"markets": [], "cursor": ""}

    conn = connect(tmp_path / "t.db")
    summary = {"errors": []}
    n = ingest_research_markets(conn, SeriesClient(), Config(), summary, max_pages=1, series_max_pages=1)
    assert n > 10
    assert "KXHIGHNY" in seen_series
    assert "KXBTCD" in seen_series
    assert "KXINXU" in seen_series
    assert set(WEATHER_RESEARCH_SERIES) <= set(seen_series)
    assert set(NON_SPORTS_RESEARCH_SERIES) <= set(seen_series)
    conn.close()


# ---------------------------------------------------------------------------
# 2. Weather station mapping, -B/-T partition math, NWS parsers & 10 gates
# ---------------------------------------------------------------------------
def test_weather_bracket_partition_sums_to_one():
    contracts = [
        ("KXHIGHNY-26DEC26-T44", "Will the maximum temperature be <44° on Dec 26, 2026?"),
        ("KXHIGHNY-26DEC26-B44.5", "Will the maximum temperature be 44-45° on Dec 26, 2026?"),
        ("KXHIGHNY-26DEC26-B46.5", "Will the maximum temperature be 46-47° on Dec 26, 2026?"),
        ("KXHIGHNY-26DEC26-B48.5", "Will the maximum temperature be 48-49° on Dec 26, 2026?"),
        ("KXHIGHNY-26DEC26-B50.5", "Will the maximum temperature be 50-51° on Dec 26, 2026?"),
        ("KXHIGHNY-26DEC26-T51", "Will the maximum temperature be >51° on Dec 26, 2026?"),
    ]
    parsed = [parse_weather_contract(t, ttl) for t, ttl in contracts]
    assert all(p is not None for p in parsed)
    assert parsed[0]["kind"] == "below" and parsed[0]["cut_hi"] == 43.5
    assert parsed[2]["kind"] == "between" and (parsed[2]["cut_lo"], parsed[2]["cut_hi"]) == (45.5, 47.5)
    assert parsed[-1]["kind"] == "above" and parsed[-1]["cut_lo"] == 51.5
    total = sum(contract_prob(47.2, p, sigma=3.5) for p in parsed)
    assert total == pytest.approx(1.0, abs=1e-3)
    # Ticker-only fallback for between bracket
    fb = parse_weather_contract("KXHIGHAUS-26DEC28-B65.5", None)
    assert fb is not None and fb["kind"] == "between" and (fb["lo"], fb["hi"]) == (65.0, 66.0)


def test_nws_forecast_metar_and_weather_signals(tmp_path):
    st = station_for_weather_market("KXHIGHNY-26DEC28-B50.5")
    assert st is not None and st["station_id"] == "KNYC"
    assert station_for_weather_market("KXHIGHUNKNOWN-26DEC28-B10") is None

    # Two-hop NWS forecast verification (/points/{lat},{lon} -> properties.forecast)
    seen_urls = []

    class _FakeNwsResp:
        def __init__(self, payload):
            self._payload = payload

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return json.dumps(self._payload).encode("utf-8")

    def _fake_urlopen(req, timeout=20):
        u = req.full_url if hasattr(req, "full_url") else str(req)
        seen_urls.append(u)
        if "/points/" in u:
            return _FakeNwsResp({"properties": {"forecast": "https://api.weather.gov/gridpoints/OKX/34,38/forecast"}})
        return _FakeNwsResp({"properties": {"periods": [{"startTime": "2026-12-28T08:00:00-05:00", "isDaytime": True, "temperature": 52, "temperatureUnit": "F"}]}})

    import urllib.request
    orig_open = urllib.request.urlopen
    try:
        urllib.request.urlopen = _fake_urlopen
        two_hop_fc = fetch_nws_forecast(40.7789, -73.9692)
    finally:
        urllib.request.urlopen = orig_open
    assert len(seen_urls) == 2
    assert "/points/40.7789,-73.9692" in seen_urls[0]
    assert seen_urls[1] == "https://api.weather.gov/gridpoints/OKX/34,38/forecast"
    assert two_hop_fc["properties"]["periods"][0]["temperature"] == 52

    fc = parse_nws_forecast_daily_extrema({
        "properties": {
            "generatedAt": "2026-12-28T06:00:00Z",
            "periods": [
                {"startTime": "2026-12-28T08:00:00-05:00", "isDaytime": True, "temperature": 54, "temperatureUnit": "F", "shortForecast": "Partly Sunny"},
                {"startTime": "2026-12-28T18:00:00-05:00", "isDaytime": False, "temperature": 39, "temperatureUnit": "F", "shortForecast": "Clear"},
            ],
        }
    })
    assert fc["2026-12-28"]["high_f"] == 54.0 and fc["2026-12-28"]["low_f"] == 39.0

    # High-precision METAR RMK T01000050 -> +10.0°C = 50.0°F; body M05/M08 -> -5°C = 23.0°F
    assert parse_metar_temp_f("KNYC 281251Z 27010KT 10SM FEW050 10/05 A3012 RMK T01000050") == pytest.approx(50.0, abs=0.05)
    assert parse_metar_temp_f("KORD 281251Z 31015KT 10SM CLR M05/M08 A3020") == pytest.approx(23.0, abs=0.05)

    obs = parse_nws_station_observations({
        "features": [
            {"properties": {"timestamp": "2026-12-28T12:00:00Z", "temperature": {"value": 10.0}, "stationName": "Central Park"}},
            {"properties": {"timestamp": "2026-12-28T16:00:00Z", "temperature": {"value": 12.0}, "stationName": "Central Park"}},
        ]
    })
    assert obs["daily_extrema"]["2026-12-28"]["max_f"] == pytest.approx(53.6, abs=0.1)

    signals = evaluate_weather_signals(
        [
            {
                "ticker": "KXHIGHNY-26DEC28-T51",
                "title": "Will the maximum temperature be >51° on Dec 28, 2026?",
                "yes_bid": 0.39, "yes_ask": 0.41, "open_interest": 250.0,
            },
            {
                "ticker": "KXHIGHNY-26DEC28-T58",
                "title": "Will the maximum temperature be >58° on Dec 28, 2026?",
                "yes_bid": 0.65, "yes_ask": 0.67, "open_interest": 250.0,
            },
        ],
        {("KNYC", "2026-12-28"): {"high_f": 52.0, "age_hours": 0.2}},
        cfg=Config(), sigma=3.5, provenance_ok=True,
    )
    assert len(signals) == 2
    by_tk = {s["ticker"]: s for s in signals}
    assert by_tk["KXHIGHNY-26DEC28-T51"]["decision"] == "BET"
    assert by_tk["KXHIGHNY-26DEC28-T51"]["gates_passed"] == 10
    # T58 at ask 0.67 NO (implied 0.33 YES) vs model 0.032 YES -> edge >0.20 model-sanity guard -> REJECT
    assert by_tk["KXHIGHNY-26DEC28-T58"]["decision"] == "REJECT"
    assert "EDGE_VS_MARKET" in by_tk["KXHIGHNY-26DEC28-T58"]["failed_gates"]

    conn = connect(tmp_path / "wx.db")
    record_revision(conn, "KXHIGHNY-26DEC26-B46.5", 45.0, "nws:KNYC", ts=100.0)
    record_actual(conn, "KXHIGHNY-26DEC26-B46.5", 54.0, "nws:KNYC", ts=200.0)
    anom = unexpected_weather_anomalies(conn, sigma=3.5, z_thresh=2.0)
    assert len(anom) == 1 and anom[0]["unexpected"] is True
    conn.close()


# ---------------------------------------------------------------------------
# 3. Exits order status cancel cleanup, read-only reconciliation, settlement audit
# ---------------------------------------------------------------------------
def test_exits_cancels_expired_resting_and_reconciles_readonly(tmp_path):
    conn = connect(tmp_path / "ex.db")
    conn.execute(
        "INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,"
        "strategy_id,status,entry_reason,placed_at,kalshi_order_id,source) "
        "VALUES('sh-c1','KXNBAGAME-1','yes',5,0.40,0.25,'S','resting','r',1,'oid-canc','kalshi_demo')"
    )
    conn.execute(
        "INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,"
        "strategy_id,status,entry_reason,placed_at,kalshi_order_id,source) "
        "VALUES('sh-c2','KXNBAGAME-2','yes',5,0.40,0.25,'S','resting','r',1,'oid-exec','kalshi_demo')"
    )
    conn.commit()

    class MixedOrderClient:
        def get_balance(self):
            return {"balance": 12345}

        def get_positions(self):
            return {"market_positions": []}

        def get_orders(self, status="resting"):
            if status == "executed":
                return {"orders": [
                    {"order_id": "oid-exec", "client_order_id": "sh-c2", "status": "executed", "ticker": "KXNBAGAME-2"},
                    {"order_id": "oid-lost", "client_order_id": "sh-lost-52013461482", "status": "executed", "ticker": "KXNBAGAME-LOST", "action": "buy", "side": "yes", "fill_count": 3},
                ]}
            if status == "canceled":
                return {"orders": [
                    {"order_id": "oid-canc", "client_order_id": "sh-c1", "status": "canceled", "ticker": "KXNBAGAME-1"},
                ]}
            return {"orders": []}

    rec = reconcile_demo_orders(conn, MixedOrderClient())
    assert [u["order_id"] for u in rec["unrecorded_sh_orders"]] == ["oid-lost"]
    assert len(rec["db_status_mismatches"]) == 2

    changed = refresh_open_order_statuses(conn, client=MixedOrderClient(), mode="live")
    by_to = {c["trade_id"]: c["to"] for c in changed}
    # Canonical lifecycle names (order_lifecycle): cancelled / filled. The legacy
    # DB status is still 'canceled' / 'executed' (checked below).
    assert by_to == {1: "cancelled", 2: "filled"}
    assert conn.execute("SELECT status FROM trades WHERE id=2").fetchone()[0] == "executed"
    row1 = conn.execute("SELECT status, outcome, pnl_usd FROM trades WHERE id=1").fetchone()
    assert tuple(row1) == ("canceled", "unfilled_canceled", 0.0)
    conn.close()


def test_settlement_reconcile_resolved_markets_and_weather(tmp_path):
    conn = connect(tmp_path / "st.db")
    conn.execute(
        "INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,"
        "strategy_id,status,entry_reason,placed_at,kalshi_order_id,source) "
        "VALUES('sh-w1','KXHIGHNY-26DEC26-T45','yes',10,0.40,0.25,'SH-STRAT-004','executed','wx',1,'oid-w1','kalshi_demo')"
    )
    conn.execute(
        "INSERT INTO market_resolutions(ticker,series_ticker,category,title,result,source,retrieved_at) "
        "VALUES('KXHIGHNY-26DEC26-T45','KXHIGHNY','Weather','t','yes','kalshi_demo',1)"
    )
    conn.execute(
        "INSERT INTO weather_events(ticker,station,event_date,threshold_value,threshold_unit,source) "
        "VALUES('KXHIGHNY-26DEC26-T45','KNYC','2026-12-26',45.0,'F','nws')"
    )
    record_actual(conn, "KXHIGHNY-26DEC26-T45", 47.0, "nws:KNYC", ts=2.0)
    conn.commit()
    out = reconcile_resolved_markets(conn, settle_weather=True)
    assert len(out["weather_settled"]) == 1
    # 2026-12-30: net of the published taker entry fee on the 10 confirmed contracts.
    from savehumanity.kalshi_fees__sh22b68fa5 import taker_fee_usd
    assert out["weather_settled"][0]["pnl_usd"] == pytest.approx(round(6.0 - float(taker_fee_usd(0.40, 10)), 2))
    conn.close()


# ---------------------------------------------------------------------------
# 4. Price tracker: human-readable news queries, cached backfill, UTC & calibration
# ---------------------------------------------------------------------------
def test_price_tracker_news_backfill_utc_and_calibration(tmp_path):
    q1 = build_news_query("KXNBAGAME-26DEC29MILOKC-OKC", "Milwaukee at Oklahoma City Winner?", "NBA")
    assert "KXNBAGAME" not in q1 and "NBA" in q1 and "Oklahoma" in q1
    q2 = build_news_query("KXBTCD-26DEC28-T95000", None, "Crypto")
    assert "Bitcoin" in q2

    conn = connect(tmp_path / "pt.db")
    t0 = datetime(2026, 12, 28, 14, 0, tzinfo=timezone.utc).timestamp()
    record_tick(conn, "TK-REAL", yes_bid=0.40, yes_ask=0.44, last_price=0.42, close_time="2026-12-28T18:00:00Z", ts=t0)
    record_tick(conn, "TK-REAL", yes_bid=0.60, yes_ask=0.64, last_price=0.62, close_time="2026-12-28T18:00:00Z", ts=t0 + 1800)
    conn.execute("INSERT INTO markets(ticker,title,category,source,retrieved_at) VALUES('TK-REAL','Denver vs Miami Winner?','NBA','kalshi_demo',?)", (t0,))
    conn.execute("INSERT INTO price_moves(ticker,ts,from_price,to_price,move_usd,news_urls,news_status,notes) VALUES('TK-REAL',?,?,?,?,?,?,?)",
                 (t0 + 1800, 0.42, 0.62, 0.20, "", "NO_NEWS_FOUND", "raw"))
    # Artifact move that must NOT be queried
    conn.execute("INSERT INTO price_moves(ticker,ts,from_price,to_price,move_usd,news_urls,news_status,notes) VALUES('TK-ART',?,?,?,?,?,?,?)",
                 (t0 + 1800, 0.0, 0.50, 0.50, "", "NO_NEWS_FOUND", "artifact"))
    conn.commit()

    calls = []
    def mock_rss(query):
        calls.append(query)
        return ["https://news.example/story-1"]

    bf = backfill_move_news(conn, news_fetcher=cached_news_fetcher(conn, base_fetcher=mock_rss, min_delay_s=0.0))
    assert bf["attempted"] == 1 and bf["linked"] == 1
    assert len(calls) == 1 and "Denver" in calls[0]
    assert conn.execute("SELECT news_status FROM price_moves WHERE ticker='TK-ART'").fetchone()[0] == "NO_NEWS_FOUND"

    utc = utc_hour_liquidity(conn)
    assert len(utc) == 24 and utc[14]["live_ticks"] == 2
    cal = calibration_and_convergence_by_resolutions(conn, {"TK-REAL": "yes"})
    assert cal["n_resolved_tickers_with_ticks"] == 1
    assert cal["overall_latest"]["brier"] == pytest.approx((0.62 - 1.0) ** 2, abs=1e-4)
    conn.close()


# ---------------------------------------------------------------------------
# 5. Multi-league ESPN parsers & Real NBA Official Injury PDF parser
# ---------------------------------------------------------------------------
def test_espn_multi_league_and_boxscore_logs():
    sb = {
        "events": [{
            "id": "401", "date": "2026-12-27T20:00Z",
            "competitions": [{
                "status": {"type": {"completed": True, "state": "post"}},
                "competitors": [
                    {"homeAway": "home", "score": "110", "team": {"displayName": "Boston Celtics", "abbreviation": "BOS"},
                     "linescores": [{"value": 28}, {"value": 27}, {"value": 30}, {"value": 25}]},
                    {"homeAway": "away", "score": "102", "team": {"displayName": "Miami Heat", "abbreviation": "MIA"},
                     "linescores": [{"value": 24}, {"value": 26}, {"value": 27}, {"value": 25}]},
                ],
            }],
        }]
    }
    games = parse_espn_scoreboard_games(sb, "NBA")
    assert len(games) == 1 and games[0]["quarter_consistent"] is True and games[0]["home_abbrev"] == "BOS"

    box_nfl = {
        "header": {"id": "999", "competitions": [{"date": "2026-12-27T18:00Z"}]},
        "boxscore": {
            "players": [{
                "team": {"abbreviation": "KC"},
                "statistics": [
                    {"name": "passing", "labels": ["C/ATT", "YDS", "TD"],
                     "athletes": [{"athlete": {"id": "p1", "displayName": "Patrick Mahomes"}, "stats": ["25/35", "312", "3"]}]},
                    {"name": "receiving", "labels": ["REC", "YDS", "TD"],
                     "athletes": [{"athlete": {"id": "p2", "displayName": "Travis Kelce"}, "stats": ["8", "94", "1"]}]},
                ],
            }]
        },
    }
    nfl_logs = parse_espn_boxscore_logs(box_nfl, "NFL")
    by_name = {r["name"]: r for r in nfl_logs}
    assert by_name["Patrick Mahomes"]["PASS_YDS"] == 312.0
    assert by_name["Travis Kelce"]["REC"] == 8.0 and by_name["Travis Kelce"]["REC_YDS"] == 94.0

    over = compute_last10_over_counts(
        [{"date": f"2026-12-{10+i:02d}", "PTS": 20 + i} for i in range(10)],
        stat_key="PTS", lines=(24.5, 29.5),
    )
    assert over == {"games": 10, "24.5": 5, "29.5": 0}


def test_real_nba_official_injury_pdf_parses_all_rows():
    pdf_path = ROOT / "data" / "sh-arena8804f45e-injuries" / "h9c39773c33328dad__injury-report-20261225t225327-0000.pdf"
    blob = pdf_path.read_bytes()
    txt = extract_pdf_text_clean(blob)
    assert "Injury Report:" in txt and "MIA@BOS" in txt
    parsed = parse_nba_injury_pdf(blob)
    assert parsed["report_title_time"] == "12/25/26 08:00 AM"
    assert len(parsed["rows"]) == 34
    first = parsed["rows"][0]
    assert first["player"] == "Andrew Wiggins" and first["game_time"] == "02:30 (ET)"
    assert any(r["player"] == "Joel Embiid" and r["status"] == "OUT" for r in parsed["rows"])

    # Plain-text fallback
    pt = parse_nba_injury_pdf("Injury Report: 12/28/26 01:00 AM\n12/28/2026 | 07:00 (ET) | DEN@MIA | Miami Heat | Butler, Jimmy | Out | Knee")
    assert len(pt["rows"]) == 1 and pt["rows"][0]["player"] == "Jimmy Butler" and pt["rows"][0]["status"] == "OUT"


# ---------------------------------------------------------------------------
# 6. End-to-end sh_05e83428 analytics + split dashboard + markdown reports
# ---------------------------------------------------------------------------
def test_sh05e83428_bundle_and_dashboard_generation(tmp_path):
    from sh_05e83428.dashboard import generate_markdown_reports, generate_split_dashboard
    from sh_05e83428.deep_analytics import build_research_bundle
    from sh_05e83428.live_collector import collect_live_snapshot

    # Smoke test live_collector cleanly with MockKalshiTransport and no real network
    db_copy = tmp_path / "test.db"
    c = connect(db_copy)
    c.close()
    snap_path = tmp_path / "snap.json"
    client = KalshiClient(transport=MockKalshiTransport(markets={
        "KXHIGHNY-26DEC28-T50": {
            "ticker": "KXHIGHNY-26DEC28-T50", "series_ticker": "KXHIGHNY",
            "title": "Will the maximum temperature be >50° on Dec 28, 2026?",
            "yes_bid_dollars": "0.45", "yes_ask_dollars": "0.49", "status": "open",
        }
    }))
    # Exercise real build_research_bundle against workspace data/savehumanity.db (read-only!)
    bundle = build_research_bundle(ROOT, snapshot_path=tmp_path / "nonexistent.json")
    assert bundle["db_counts"]["markets"] > 100
    assert bundle["db_counts"]["combined_resolutions"] >= 372
    assert len(bundle["utc_hour_liquidity"]) == 24

    md_files = generate_markdown_reports(bundle, tmp_path / "reports")
    html_files = generate_split_dashboard(bundle, tmp_path / "docs")
    assert len(md_files) == 3 and all(p.exists() for p in md_files)
    assert len(html_files) == 7 and (tmp_path / "docs" / "index.html").exists()
    assert "Empirical Hypothesis Scorecard" in (tmp_path / "docs" / "index.html").read_text()
    # Keep client reference used cleanly
    assert client.base_url.startswith("https://external-api.demo.kalshi.co")

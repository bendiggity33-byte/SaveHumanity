"""Offline tests for the isolated Kalshi 4.0 capture pack (1191d303)."""
from __future__ import annotations

import gzip
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

from savehumanity import kalshi40_1191d303 as k


EVENT = "KXNBAGAME-26DEC29CHIATL"


def _market(ticker, *, bid="0.55", ask="0.57", result="", event=EVENT, title="Chicago wins"):
    return {
        "ticker": ticker,
        "event_ticker": event,
        "title": title,
        "status": "finalized" if result else "active",
        "result": result,
        "yes_bid_dollars": bid,
        "yes_ask_dollars": ask,
        "last_price_dollars": "0.5600",
        "open_interest_fp": "25.00",
        "volume_fp": "100.00",
        "close_time": "2026-12-30T00:00:00Z",
        "price_ranges": [{"start": "0.0000", "end": "1.0000", "step": "0.0100"}],
    }


def _espn_payload(*, state="pre", home_score="0", away_score="0"):
    def competitor(side, name, abbr, score, avg):
        return {
            "id": abbr,
            "homeAway": side,
            "score": score,
            "team": {"id": abbr, "displayName": name, "abbreviation": abbr},
            "statistics": [
                {"name": "avgPoints", "displayValue": str(avg)},
                {"name": "avgRebounds", "displayValue": "40.1"},
            ],
        }

    return {
        "events": [{
            "id": "401910229",
            "date": "2026-12-30T00:00Z",
            "status": {"type": {"state": state, "detail": state.upper()}},
            "competitions": [{
                "neutralSite": False,
                "venue": {"fullName": "State Farm Arena", "address": {"city": "Atlanta", "state": "GA"}},
                "competitors": [
                    competitor("away", "Chicago Bulls", "CHI", away_score, 110.2),
                    competitor("home", "Atlanta Hawks", "ATL", home_score, 105.4),
                ],
            }],
        }]
    }


def _point_payload():
    return {"properties": {"forecast": "https://api.weather.gov/gridpoints/OKX/33,42/forecast"}}


def _forecast_payload():
    return {"properties": {"periods": [{
        "name": "Today", "startTime": "2026-12-29T12:00:00Z", "endTime": "2026-12-30T00:00:00Z",
        "temperature": 55, "temperatureUnit": "F",
        "probabilityOfPrecipitation": {"value": 20},
        "shortForecast": "Sunny", "detailedForecast": "Sunny with a light wind",
        "windSpeed": "5 mph", "windDirection": "NW",
    }]}}


def _fake_fetcher(open_markets=None, settled_markets=None, espn=None):
    open_markets = open_markets if open_markets is not None else [
        _market(EVENT + "-CHI"), _market(EVENT + "-ATL", bid="0.40", ask="0.42", title="Atlanta wins")]
    settled_markets = settled_markets if settled_markets is not None else [
        _market("KXRAIN-26DEC29NYC-YES", event="KXRAIN-26DEC29NYC", result="yes", title="Rain in New York")]
    espn = espn if espn is not None else _espn_payload()

    def fetch(url):
        if "external-api-read.demo.kalshi.co" in url:
            if "status=settled" in url:
                return {"markets": settled_markets, "cursor": None}
            return {"markets": open_markets, "cursor": None}
        if "scoreboard" in url:
            return espn
        if "/points/" in url:
            return _point_payload()
        if "/forecast" in url:
            return _forecast_payload()
        raise AssertionError(url)

    return fetch


def _prov(url="https://external-api-read.demo.kalshi.co/trade-api/v2/markets?status=open&limit=100"):
    return {"source_url": url, "retrieved_at": "2026-12-29T03:00:00Z",
            "retrieved_at_epoch": 1798450800.0, "payload_sha256": "a" * 64,
            "sha256": "a" * 64, "tier": "A"}


def test_source_allowlist_is_exact_and_fail_closed():
    assert k.validate_source_url(k.KALSHI_READ_BASE + "/markets?status=open") == k.KALSHI_READ_BASE + "/markets?status=open"
    assert k.validate_source_url("https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261229")
    assert k.validate_source_url("https://api.weather.gov/points/40.0,-70.0")
    bad = [
        "https://api.kalshi.com/trade-api/v2/markets",
        "https://external-api-read.demo.kalshi.co.evil.invalid/trade-api/v2/markets",
        "http://external-api-read.demo.kalshi.co/trade-api/v2/markets",
        "https://user:pass@external-api-read.demo.kalshi.co/trade-api/v2/markets",
        "https://external-api-read.demo.kalshi.co:444/trade-api/v2/markets",
        "https://external-api-read.demo.kalshi.co/trade-api/v2/markets#fragment",
        "https://site.api.espn.com.evil.invalid/apis/site/v2/sports/x",
    ]
    for url in bad:
        with pytest.raises(ValueError):
            k.validate_source_url(url)


def test_fetch_json_hashes_exact_bytes_and_does_not_send_credentials():
    seen = []
    body = b'{"markets": []}'

    def transport(url, timeout):
        seen.append((url, timeout))
        return 200, body

    payload, prov = k.fetch_json(k.KALSHI_READ_BASE + "/markets?status=open&limit=1", transport=transport)
    assert payload == {"markets": []}
    assert prov["sha256"] == hashlib.sha256(body).hexdigest()
    assert prov["payload_sha256"] == prov["sha256"]
    assert prov["http_status"] == 200 and prov["attempts"] == 1
    assert seen[0][1] == 20.0
    source = Path(k.__file__).read_text()
    assert "KALSHI-ACCESS-KEY" not in source and "KALSHI-ACCESS-SIGNATURE" not in source


def test_fetch_json_retries_only_transient_failures():
    calls = []

    def transport(url, timeout):
        calls.append(url)
        if len(calls) == 1:
            return 503, b"unavailable"
        return 200, b'{"ok": true}'

    payload, prov = k.fetch_json(k.KALSHI_READ_BASE + "/exchange/status", transport=transport,
                                 retries=3, sleep=lambda _: None)
    assert payload == {"ok": True} and len(calls) == 2 and prov["attempts"] == 2
    calls.clear()

    def bad_request(url, timeout):
        calls.append(url)
        return 400, b"bad"

    payload, prov = k.fetch_json(k.KALSHI_READ_BASE + "/markets", transport=bad_request,
                                 retries=3, sleep=lambda _: None)
    assert payload is None and len(calls) == 1 and prov["http_status"] == 400


def test_redirect_handler_refuses_redirect():
    with pytest.raises(ValueError):
        k._NoRedirect().redirect_request(None, None, 302, "Found", {}, "https://api.kalshi.com/")


def test_normalize_market_dead_books_and_categories():
    dead = k.normalize_market(_market(EVENT + "-CHI", bid="0.0000", ask="0.0000"), _prov())
    assert dead["yes_mid"] is None and dead["usable_yes_price"] is False
    one_sided = k.normalize_market(_market(EVENT + "-CHI", bid="0.0000", ask="1.0000"), _prov())
    assert one_sided["yes_mid"] is None
    good = k.normalize_market(_market(EVENT + "-CHI"), _prov())
    assert good["yes_mid"] == pytest.approx(0.56)
    assert good["event_date"] == "2026-12-29" and good["side_team"] == "CHI"
    assert good["category"] == "NBA" and good["category_source"] == "series_prefix"
    weather = k.normalize_market(_market("KXRAIN-26DEC29NYC-YES", event="KXRAIN-26DEC29NYC",
                                         result="YES", title="Rain in New York"), _prov())
    assert weather["category"] == "Weather" and weather["result"] == "yes"
    hinted = k.normalize_market(_market("KXN-ew-1", event="KXN-ew-1", title="Will it rain in Boston?"), _prov())
    assert hinted["category"] == "Weather" and hinted["category_source"] == "title_heuristic_unverified"


def test_kalshi_pagination_decodes_cursor_and_combines_statuses():
    calls = []

    def fetch(url):
        calls.append(url)
        query = parse_qs(urlsplit(url).query)
        if query["status"] == ["settled"]:
            return {"markets": [_market("KXRAIN-26DEC29NYC-YES", event="KXRAIN-26DEC29NYC", result="no")]}
        if "cursor" not in query:
            return {"markets": [_market(EVENT + "-CHI")], "cursor": "next cursor&+/="}
        assert query["cursor"] == ["next cursor&+/="]
        return {"markets": [_market(EVENT + "-ATL", bid="0.4", ask="0.42")]}

    result = k.collect_kalshi_markets(fetcher=fetch, statuses=("open", "settled"), max_pages=4)
    assert result["complete"] is True and len(result["markets"]) == 3
    assert len(result["raw_pages"]) == 3 and len(calls) == 3
    assert result["pages"][0]["count"] == 1


def test_kalshi_pagination_incomplete_and_repeated_cursor_are_visible():
    def one_page(url):
        return {"markets": [_market(EVENT + "-CHI")], "cursor": "again"}

    result = k.collect_kalshi_markets(fetcher=one_page, statuses=("open",), max_pages=1)
    assert result["complete"] is False

    def repeated(url):
        return {"markets": [_market(EVENT + "-CHI")], "cursor": "same"}

    result = k.collect_kalshi_markets(fetcher=repeated, statuses=("open",), max_pages=3)
    assert result["complete"] is False
    assert any("repeated pagination cursor" in e["error"] for e in result["errors"])


def test_espn_parser_preserves_live_states_and_tier_b_verification():
    prov = {"source_url": "https://site.api.espn.com/x", "retrieved_at": "now",
            "payload_sha256": "b" * 64, "tier": "B"}
    pre = k.parse_espn_scoreboard(_espn_payload(), league="NBA", requested_date="2026-12-29", provenance=prov)
    assert len(pre) == 1 and pre[0]["status"] == "scheduled"
    assert pre[0]["home_avg_points"] == 105.4 and pre[0]["away_avg_points"] == 110.2
    assert pre[0]["verified_final"] is False and pre[0]["verification_status"] == "tier_b_not_official_final"
    live = k.parse_espn_scoreboard(_espn_payload(state="in", home_score="100", away_score="102"),
                                   league="NBA", requested_date="2026-12-29", provenance=prov)
    assert live[0]["status"] == "in_progress" and live[0]["home_score"] == 100
    final = k.parse_espn_scoreboard(_espn_payload(state="post", home_score="110", away_score="102"),
                                    league="NBA", requested_date="2026-12-29", provenance=prov)
    assert final[0]["status"] == "final" and final[0]["final_scores_present"] is True
    assert final[0]["verified_final"] is False
    missing = k.parse_espn_scoreboard(_espn_payload(state="post", home_score="", away_score=""),
                                      league="NBA", requested_date="2026-12-29", provenance=prov)
    assert missing[0]["status"] == "post_unverified" and missing[0]["final_scores_present"] is False


def test_collect_espn_scoreboards_normalizes_dates_and_dedupes():
    calls = []

    def fetch(url):
        calls.append(url)
        return _espn_payload()

    result = k.collect_espn_scoreboards(fetcher=fetch, dates=["20261229", "2026-12-29"], leagues=["NBA"])
    assert len(calls) == 2  # duplicate requests are intentionally fetched, rows are deduped
    assert len(result["events"]) == 1 and result["events"][0]["scoreboard_date"] == "2026-12-29"
    with pytest.raises(ValueError):
        k.collect_espn_scoreboards(fetcher=fetch, dates=["2026-12-29"], leagues=["UNKNOWN"])


def test_nws_forecast_collection_and_invalid_forecast_host():
    result = k.collect_nws_forecasts(fetcher=_fake_fetcher(), cities=[("New York", 40.7128, -74.0060)])
    assert len(result["forecasts"]) == 1
    row = result["forecasts"][0]
    assert row["temperature"] == 55 and row["precipitation_probability"] == 20
    assert row["verified_source"] is True and row["source"] == "US National Weather Service"

    def bad_forecast(url):
        if "/points/" in url:
            return {"properties": {"forecast": "https://api.weather.gov.evil.invalid/forecast"}}
        raise AssertionError(url)

    result = k.collect_nws_forecasts(fetcher=bad_forecast, cities=[("New York", 40.7128, -74.0060)])
    assert result["forecasts"] == [] and result["errors"]


def test_capture_store_writes_hashed_durable_artifacts(tmp_path):
    generated = datetime(2026, 12, 29, 3, 0, tzinfo=timezone.utc)
    manifest = k.capture(output_dir=tmp_path, dates=["2026-12-29"], leagues=["NBA"],
                         statuses=("open", "settled"), max_pages=2, fetcher=_fake_fetcher(),
                         run_id="test-run", generated_at=generated)
    assert manifest["counts"]["markets"] == 3
    assert manifest["counts"]["espn_events"] == 1
    # The default capture covers five cities; the fake NWS payload is valid
    # for each point and therefore yields one period per city.
    assert manifest["counts"]["weather_periods"] == 5
    assert manifest["demo_only"] is True and manifest["credentials_used"] is False
    for relative in manifest["artifacts"].values():
        path = tmp_path / relative
        assert path.exists() and path.stat().st_size > 0
        with gzip.open(path, "rt", encoding="utf-8") as handle:
            assert handle.read()
    assert (tmp_path / "latest_manifest.json").exists()
    index = json.loads((tmp_path / "index.json").read_text())
    assert index["runs"][0]["run_id"] == "test-run"
    raw = k.read_jsonl_gz(tmp_path / manifest["artifacts"]["raw"])
    assert any(row["kind"] == "kalshi_market_page" for row in raw)
    assert any(row["kind"] == "espn_scoreboard" for row in raw)
    assert any(row["kind"] == "nws_forecast" for row in raw)


def test_end_to_end_analysis_exact_match_and_deterministic_simulation(tmp_path):
    generated = datetime(2026, 12, 29, 3, 0, tzinfo=timezone.utc)
    k.capture(output_dir=tmp_path, dates=["2026-12-29"], leagues=["NBA"],
              statuses=("open",), max_pages=2, include_weather=False,
              fetcher=_fake_fetcher(), run_id="analysis-run", generated_at=generated)
    first = k.analyze_capture(output_dir=tmp_path, n_sims=1000, seed=42)
    second = k.analyze_capture(output_dir=tmp_path, n_sims=1000, seed=42)
    assert first["simulations"] == second["simulations"]
    assert first["simulation_summary"]["n"] == 1
    row = first["simulations"][0]
    assert row["event_id"].endswith("401910229")
    assert row["kalshi_event_ticker"] == EVENT
    assert row["eligible_for_trading"] is False
    assert row["source_tiers"] == ["ESPN Tier B", "Kalshi DEMO A"]
    assert first["categories"][0]["category"] == "NBA"
    paths = k.write_analysis(first, output_dir=tmp_path, report_path=tmp_path / "report.md")
    assert Path(paths["report"]).exists() and "not a strategy" in Path(paths["report"]).read_text()
    assert json.loads((tmp_path / "analysis.json").read_text())["run_id"] == "analysis-run"


def test_simulation_rejects_ambiguous_or_unusable_matches():
    events = k.parse_espn_scoreboard(_espn_payload(), league="NBA", requested_date="2026-12-29",
                                     provenance=_prov("https://site.api.espn.com/x"))
    markets = [k.normalize_market(_market(EVENT + "-CHI"), _prov()),
               k.normalize_market(_market(EVENT + "-ATL", bid="0.4", ask="0.42"), _prov())]
    # Same date/block under two event tickers is ambiguous only if both are
    # presented; duplicate identical event ticker is deduped by the collector.
    simulations, summary = k.exploratory_game_simulations(events=events, markets=markets, n_sims=100)
    assert len(simulations) == 1
    markets[0]["usable_yes_price"] = False
    markets[0]["yes_mid"] = None
    simulations, summary = k.exploratory_game_simulations(events=events, markets=markets, n_sims=100)
    assert simulations == [] and summary["skip_reasons"]["unusable_market_quote"] == 1
    assert summary["eligible_for_trading"] == 0


def test_no_production_or_order_path_in_isolated_module():
    source = Path(k.__file__).read_text()
    assert "https://api.kalshi.com" not in source
    assert "place_order" not in source
    assert "KALSHI-ACCESS-SIGNATURE" not in source
    assert "ALLOW_REAL_MONEY" in source  # explicit fail-closed policy check


def test_report_explicitly_marks_incomplete_kalshi_capture(tmp_path):
    base = _fake_fetcher()

    def truncated_fetch(url):
        if "external-api-read.demo.kalshi.co" in url:
            return {"markets": [_market(EVENT + "-CHI")], "cursor": "more"}
        return base(url)

    k.capture(output_dir=tmp_path, dates=["2026-12-29"], leagues=["NBA"],
              statuses=("open",), max_pages=1, include_weather=False,
              fetcher=truncated_fetch, run_id="truncated-run")
    payload = k.analyze_capture(output_dir=tmp_path, n_sims=10)
    assert payload["source_manifest"]["kalshi_complete"] is False
    assert "bounded snapshot" in k.render_report(payload)


def test_cli_analyze_mode_writes_session_report(tmp_path, capsys):
    generated = datetime(2026, 12, 29, 3, 0, tzinfo=timezone.utc)
    k.capture(output_dir=tmp_path, dates=["2026-12-29"], leagues=["NBA"], statuses=("open",),
              include_weather=False, fetcher=_fake_fetcher(), run_id="cli-run", generated_at=generated)
    report = tmp_path / "cli-report.md"
    assert k.main(["--mode", "analyze", "--output-dir", str(tmp_path), "--report", str(report),
                   "--n-sims", "100"]) == 0
    assert report.exists() and "Kalshi 4.0" in report.read_text()
    assert "analysis" in capsys.readouterr().out

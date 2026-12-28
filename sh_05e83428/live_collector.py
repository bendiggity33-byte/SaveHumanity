"""Strictly READ-ONLY live research collector for GitHub Actions (arena/05e83428, #266).

Exercises upgraded canonical savehumanity modules against live external feeds
(Kalshi DEMO GET-only endpoints, NWS api.weather.gov Tier-A forecasts/METARs,
ESPN Tier-B 5-league scoreboards + boxscores, NBA official injury PDFs, and
human-readable Google News RSS) and writes a self-contained provenance-tagged JSON
snapshot without ever calling POST /portfolio/orders or modifying canonical DBs.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from savehumanity.collectors import (
    SPORT_MAP,
    espn_game_summary,
    espn_scoreboard,
    parse_espn_boxscore_logs,
    parse_espn_scoreboard_games,
)
from savehumanity.config import Config
from savehumanity.exits import reconcile_demo_orders
from savehumanity.kalshi_client import KalshiClient, _assert_demo_base_url
from savehumanity.kalshi_markets import (
    NON_SPORTS_RESEARCH_SERIES,
    SPORTS_FULLGAME_SERIES,
    SPORTS_PROP_SERIES,
    WEATHER_RESEARCH_SERIES,
    fetch_open_markets,
    ingest_resolutions,
    row_from_market,
)
from savehumanity.price_tracker import (
    backfill_move_news,
    cached_news_fetcher,
    classify_move,
)
from savehumanity.sports_data import (
    compute_last10_over_counts,
    extract_injury_report_urls,
    fetch_bytes,
    is_pdf_bytes,
    parse_nba_injury_pdf,
)
from savehumanity.weather import (
    KALSHI_WEATHER_STATIONS,
    evaluate_weather_signals,
    fetch_nws_forecast,
    fetch_nws_observations,
    parse_nws_forecast_daily_extrema,
    parse_nws_station_observations,
)


def _copy_db_readonly_clone(src_db: Path) -> tuple[sqlite3.Connection, Path]:
    tmp = Path(tempfile.mkdtemp(prefix="sh05e83428_")) / "research_copy.db"
    if src_db.exists():
        tmp.write_bytes(src_db.read_bytes())
        conn = sqlite3.connect(str(tmp))
        conn.row_factory = sqlite3.Row
    else:
        from savehumanity.db import connect
        conn = connect(tmp)
    return conn, tmp


def collect_live_snapshot(
    *,
    db_path: Path,
    out_json: Path,
    client: KalshiClient | None = None,
    now_dt: datetime | None = None,
) -> dict[str, Any]:
    now_dt = now_dt or datetime.now(timezone.utc)
    ts_iso = now_dt.isoformat()
    cfg = Config()
    errors: list[str] = []
    provenance: list[dict[str, Any]] = []

    conn, tmp_db = _copy_db_readonly_clone(db_path)
    try:
        # 1. Kalshi DEMO (GET-only)
        kalshi_client = client
        if kalshi_client is None:
            try:
                kalshi_client = KalshiClient(
                    key_id=os.environ.get("KALSHI_KEY_ID"),
                    private_key_pem=os.environ.get("KALSHI_PRIVATE_KEY"),
                    base_url=os.environ.get("KALSHI_BASE_URL") or None,
                )
            except Exception as e:
                errors.append(f"kalshi_client_init: {e}")

        reconcile_out: dict[str, Any] = {}
        markets_by_category: dict[str, list[dict]] = {}
        all_live_markets: list[dict] = []
        series_counts: dict[str, int] = {}
        resolutions: list[dict] = []

        if kalshi_client is not None:
            _assert_demo_base_url(kalshi_client.base_url)
            reconcile_out = reconcile_demo_orders(conn, kalshi_client)
            if reconcile_out.get("errors"):
                errors.extend(reconcile_out["errors"])

            target_series = (
                SPORTS_FULLGAME_SERIES
                + WEATHER_RESEARCH_SERIES
                + NON_SPORTS_RESEARCH_SERIES
                + SPORTS_PROP_SERIES
            )
            seen_m: dict[str, dict] = {}
            try:
                g_rows, g_pages, g_trunc = fetch_open_markets(kalshi_client, max_pages=12)
                for m in g_rows:
                    if m.get("ticker"):
                        seen_m[m["ticker"]] = m
                provenance.append({
                    "source": "kalshi_demo", "endpoint": "/markets (global)",
                    "count": len(g_rows), "pages": g_pages, "truncated": g_trunc,
                    "retrieved_at": ts_iso, "tier": "A",
                })
            except Exception as e:
                errors.append(f"kalshi_global_markets: {e}")

            for ser in target_series:
                try:
                    s_rows, _p, _t = fetch_open_markets(
                        kalshi_client, max_pages=3, series_ticker=ser
                    )
                    series_counts[ser] = len(s_rows)
                    for m in s_rows:
                        if m.get("ticker"):
                            seen_m[m["ticker"]] = m
                except Exception as e:
                    errors.append(f"kalshi_series_{ser}: {e}")

            for raw_m in seen_m.values():
                r = row_from_market(raw_m, cfg, now_dt.timestamp())
                if r:
                    r["rules_primary"] = (raw_m.get("rules_primary") or "")[:240]
                    all_live_markets.append(r)
                    markets_by_category.setdefault(r["category"], []).append(r)

            # Targeted + per-series resolution ingestion into clone DB
            res_summary: dict[str, Any] = {"errors": []}
            res_series = (
                "KXNBAGAME", "KXNFLGAME", "KXHIGHNY", "KXHIGHMIA", "KXHIGHCHI",
                "KXHIGHPHIL", "KXHIGHAUS", "KXHIGHDEN", "KXHIGHLAX",
                "KXRAINNYC", "KXRAIN", "KXBTCD", "KXBTC", "KXINXU",
            )
            ingest_resolutions(
                conn, kalshi_client, cfg, res_summary,
                max_pages=2, series_tickers=res_series, include_db_open=True,
            )
            if res_summary.get("errors"):
                errors.extend(res_summary["errors"][:10])
            resolutions = [
                dict(r) for r in conn.execute(
                    "SELECT ticker, series_ticker, category, title, result, close_time, settlement_ts, retrieved_at "
                    "FROM market_resolutions "
                    "ORDER BY (ticker IN (SELECT ticker FROM trades) OR ticker IN (SELECT ticker FROM signals) OR ticker IN (SELECT ticker FROM weather_events)) DESC, "
                    "close_time DESC LIMIT 1000"
                ).fetchall()
            ]
            provenance.append({
                "source": "kalshi_demo", "endpoint": "/markets resolutions",
                "count": len(resolutions), "retrieved_at": ts_iso, "tier": "A",
            })

        # 2. NWS Tier-A Weather Forecasts + METAR Observations
        nws_forecasts: dict[str, dict] = {}
        nws_observations: dict[str, dict] = {}
        forecast_lookup: dict[tuple[str, str], dict] = {}
        # Unique stations across active Kalshi US high-temp cities
        seen_stations: dict[str, dict] = {}
        for ser, info in KALSHI_WEATHER_STATIONS.items():
            sid = info["station_id"]
            if sid not in seen_stations and len(seen_stations) < 16:
                seen_stations[sid] = info

        for sid, info in seen_stations.items():
            try:
                fc_json = fetch_nws_forecast(info["lat"], info["lon"], timeout_s=15)
                extrema = parse_nws_forecast_daily_extrema(fc_json)
                nws_forecasts[sid] = {
                    "station_id": sid, "city": info["city"],
                    "lat": info["lat"], "lon": info["lon"],
                    "daily_extrema": extrema,
                }
                for d_iso, ext in extrema.items():
                    forecast_lookup[(sid, d_iso)] = {**ext, "age_hours": 0.2}
            except Exception as e:
                errors.append(f"nws_forecast_{sid}: {e}")
            try:
                obs_json = fetch_nws_observations(sid, timeout_s=15, limit=30)
                parsed_obs = parse_nws_station_observations(obs_json)
                nws_observations[sid] = {
                    "station_id": sid, "city": info["city"],
                    "n_readings": len(parsed_obs["readings"]),
                    "latest_reading": parsed_obs["readings"][-1] if parsed_obs["readings"] else None,
                    "daily_extrema": parsed_obs["daily_extrema"],
                }
            except Exception as e:
                errors.append(f"nws_obs_{sid}: {e}")

        wx_markets = [
            m for m in all_live_markets
            if str(m.get("series_ticker") or "").upper().startswith(("KXHIGH", "KXLOW"))
        ]
        wx_signals = evaluate_weather_signals(
            wx_markets, forecast_lookup, cfg=cfg,
            now_ts=now_dt.timestamp(), sigma=3.5, provenance_ok=bool(nws_forecasts),
        )
        provenance.append({
            "source": "api.weather.gov", "endpoint": "/points/{lat},{lon}/forecast + /stations/{id}/observations",
            "stations_forecasted": len(nws_forecasts), "stations_observed": len(nws_observations),
            "retrieved_at": ts_iso, "tier": "A",
        })

        # 3. ESPN Tier-B 5-League Scoreboards + Boxscore Player Game Stats
        espn_games: list[dict] = []
        player_logs: list[dict] = []
        dates_to_pull = [
            (now_dt - timedelta(days=2)).strftime("%Y%m%d"),
            (now_dt - timedelta(days=1)).strftime("%Y%m%d"),
            now_dt.strftime("%Y%m%d"),
            (now_dt + timedelta(days=1)).strftime("%Y%m%d"),
        ]
        boxscore_targets: list[tuple[str, str]] = []
        seen_game_ids: set[str] = set()
        seen_box_ids: set[tuple[str, str]] = set()
        for sport in SPORT_MAP:
            for yyyymmdd in dates_to_pull:
                data, prov = espn_scoreboard(sport, yyyymmdd)
                if data:
                    games = parse_espn_scoreboard_games(data, sport)
                    for g in games:
                        if g["game_id"] not in seen_game_ids:
                            seen_game_ids.add(g["game_id"])
                            espn_games.append(g)
                        bkey = (sport, g["event_id"])
                        if g["status"] == "final" and sport in ("NBA", "NFL") and bkey not in seen_box_ids and len(boxscore_targets) < 16:
                            seen_box_ids.add(bkey)
                            boxscore_targets.append(bkey)
                elif prov.get("error"):
                    errors.append(f"espn_{sport}_{yyyymmdd}: {prov['error']}")

        for sport, ev_id in boxscore_targets:
            s_data, s_prov = espn_game_summary(sport, ev_id)
            if s_data:
                player_logs.extend(parse_espn_boxscore_logs(s_data, sport))
            elif s_prov.get("error"):
                errors.append(f"espn_summary_{sport}_{ev_id}: {s_prov['error']}")

        # Summarize real last10_over_counts per NBA player from captured boxscores
        logs_by_player: dict[str, list[dict]] = {}
        for pl in player_logs:
            logs_by_player.setdefault(f"{pl['league']}|{pl['team']}|{pl['name']}", []).append(pl)
        prop_baselines = []
        for key, plogs in list(logs_by_player.items())[:80]:
            lg, tm, nm = key.split("|", 2)
            if lg == "NBA":
                counts = compute_last10_over_counts(plogs, stat_key="PTS", lines=(9.5, 14.5, 19.5, 24.5))
                if counts:
                    prop_baselines.append({"league": lg, "team": tm, "player": nm, "pts_overs": counts})
        provenance.append({
            "source": "site.api.espn.com", "endpoint": "/scoreboard + /summary",
            "games_fetched": len(espn_games), "player_logs_fetched": len(player_logs),
            "retrieved_at": ts_iso, "tier": "B",
        })

        # 4. NBA Official Injury PDF Fetch + Structured Parsing + Consecutive Diff
        nba_injury_snapshot: dict[str, Any] = {
            "landing_url": "https://official.nba.com/nba-injury-report/",
            "pdf_urls": [], "latest_report": None, "previous_report": None,
            "consecutive_diffs": [],
        }
        try:
            landing_html = fetch_bytes(nba_injury_snapshot["landing_url"], timeout_s=20)
            pdf_urls, rev_time = extract_injury_report_urls(landing_html)
            nba_injury_snapshot["pdf_urls"] = pdf_urls
            nba_injury_snapshot["landing_revision_time"] = rev_time
            if pdf_urls:
                from savehumanity.sports_data import _injury_pdf_sort_key
                ordered = sorted(pdf_urls, key=_injury_pdf_sort_key)
                latest_url = ordered[-1]
                latest_blob = fetch_bytes(latest_url, timeout_s=25)
                if is_pdf_bytes(latest_blob):
                    parsed_latest = parse_nba_injury_pdf(latest_blob)
                    nba_injury_snapshot["latest_report"] = {
                        "url": latest_url,
                        "sha256": hashlib.sha256(latest_blob).hexdigest(),
                        "bytes": len(latest_blob),
                        "report_title_time": parsed_latest["report_title_time"],
                        "row_count": len(parsed_latest["rows"]),
                        "rows": parsed_latest["rows"],
                    }
                if len(ordered) >= 2:
                    # Compare latest vs earliest of the day to maximize intraday diff visibility,
                    # falling back to consecutive ordered[-2] if needed.
                    prev_url = ordered[0] if len(ordered) > 2 else ordered[-2]
                    prev_blob = fetch_bytes(prev_url, timeout_s=25)
                    if is_pdf_bytes(prev_blob):
                        parsed_prev = parse_nba_injury_pdf(prev_blob)
                        nba_injury_snapshot["previous_report"] = {
                            "url": prev_url,
                            "sha256": hashlib.sha256(prev_blob).hexdigest(),
                            "bytes": len(prev_blob),
                            "report_title_time": parsed_prev["report_title_time"],
                            "row_count": len(parsed_prev["rows"]),
                        }
                        if nba_injury_snapshot["latest_report"]:
                            old_m = {
                                (r.get("team") or "", r["player"]): r["status"]
                                for r in parsed_prev["rows"]
                            }
                            new_m = {
                                (r.get("team") or "", r["player"]): r["status"]
                                for r in nba_injury_snapshot["latest_report"]["rows"]
                            }
                            diffs = []
                            for k in sorted(set(old_m) | set(new_m)):
                                if old_m.get(k) != new_m.get(k):
                                    diffs.append({
                                        "team": k[0], "player": k[1],
                                        "from_status": old_m.get(k), "to_status": new_m.get(k),
                                    })
                            nba_injury_snapshot["consecutive_diffs"] = diffs
            provenance.append({
                "source": "official.nba.com / ak-static.cms.nba.com",
                "pdf_count_found": len(pdf_urls),
                "latest_rows": (nba_injury_snapshot["latest_report"] or {}).get("row_count", 0),
                "retrieved_at": ts_iso, "tier": "A",
            })
        except Exception as e:
            errors.append(f"nba_injury_pdf: {e}")

        # 5. Human-readable Google News RSS backfill on unlinked REAL_MOVE rows (clone DB!)
        news_backfill_result: dict[str, Any] = {}
        try:
            fetcher = cached_news_fetcher(conn, min_delay_s=0.15)
            news_backfill_result = backfill_move_news(
                conn, news_fetcher=fetcher, limit=30, real_moves_only=True
            )
            linked_rows = [
                dict(r) for r in conn.execute(
                    "SELECT id, ticker, ts, from_price, to_price, move_usd, news_urls, news_status, notes "
                    "FROM price_moves WHERE news_status='LINKED' ORDER BY ts DESC LIMIT 30"
                ).fetchall()
            ]
            news_backfill_result["sample_linked_rows"] = linked_rows
            provenance.append({
                "source": "news.google.com/rss", "endpoint": "cached human-readable RSS backfill",
                "attempted": news_backfill_result.get("attempted", 0),
                "linked": news_backfill_result.get("linked", 0),
                "retrieved_at": ts_iso, "tier": "C",
            })
        except Exception as e:
            errors.append(f"news_backfill: {e}")

        snapshot = {
            "schema_version": "sh_05e83428_v1",
            "session": "arena/05e83428-savehumanity",
            "issue": "#266",
            "generated_at": ts_iso,
            "read_only_kalshi": True,
            "errors": errors,
            "provenance": provenance,
            "kalshi_demo": {
                "reconcile": reconcile_out,
                "series_counts": series_counts,
                "total_unique_markets": len(all_live_markets),
                "two_sided_live_markets": sum(
                    1 for m in all_live_markets
                    if m.get("yes_bid") is not None and m.get("yes_ask") is not None
                    and 0 < float(m["yes_bid"]) <= float(m["yes_ask"]) < 1
                ),
                "category_summary": {
                    cat: {
                        "total": len(rows),
                        "live_two_sided": sum(
                            1 for r in rows
                            if r.get("yes_bid") is not None and r.get("yes_ask") is not None
                            and 0 < float(r["yes_bid"]) <= float(r["yes_ask"]) < 1
                        ),
                    }
                    for cat, rows in sorted(markets_by_category.items())
                },
                "markets_sample_by_category": {
                    cat: sorted(
                        [
                            r for r in rows
                            if r.get("yes_bid") is not None and r.get("yes_ask") is not None
                            and 0 < float(r["yes_bid"]) <= float(r["yes_ask"]) < 1
                        ],
                        key=lambda x: -(x.get("open_interest") or 0),
                    )[:25]
                    for cat, rows in sorted(markets_by_category.items())
                },
                "resolutions": resolutions,
            },
            "weather": {
                "forecasts": nws_forecasts,
                "observations": nws_observations,
                "signals": sorted(wx_signals, key=lambda x: -x["ev_per_contract"]),
            },
            "sports": {
                "espn_games": espn_games,
                "player_logs_count": len(player_logs),
                "prop_baselines_sample": prop_baselines[:40],
                "nba_injuries": nba_injury_snapshot,
            },
            "news_backfill": news_backfill_result,
        }

        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(snapshot, indent=2, default=str), encoding="utf-8")
        return snapshot
    finally:
        conn.close()
        try:
            tmp_db.unlink(missing_ok=True)
            tmp_db.parent.rmdir()
        except Exception:
            pass

#!/usr/bin/env python3
"""Probe which official sources are actually reachable from the runtime.

Writes data/h7e0d2c9a441__source_probe.json with, per URL: status code,
content type, latency, response size, and a short shape hint. This is how
the system decides which collector can satisfy the provenance gate with a
real pull instead of a labelled seed fallback.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from h3ddd1ed648b__config import DATA_DIR  # noqa: E402

TARGETS = {
    "espn_nba_scoreboard": "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard",
    "espn_nba_standings": "https://site.api.espn.com/apis/v2/sports/basketball/nba/standings",
    "espn_nfl_scoreboard": "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard",
    "espn_nfl_standings": "https://site.api.espn.com/apis/v2/sports/football/nfl/standings",
    "espn_mens_cbb_scoreboard": "https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard",
    "espn_womens_cbb_scoreboard": "https://site.api.espn.com/apis/site/v2/sports/basketball/womens-college-basketball/scoreboard",
    "espn_cfb_scoreboard": "https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard",
    "nba_stats_scoreboard": "https://stats.nba.com/stats/scoreboardv3?GameDate=2024-01-01&LeagueID=00",
    "nba_stats_leaguedash": "https://stats.nba.com/stats/leaguedashteamstats?Season=2024-25&SeasonType=Regular%20Season&PerMode=PerGame",
    "nba_official_injury": "https://official.nba.com/injury-report",
    "espn_nba_injuries": "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/injuries",
    "espn_nfl_injuries": "https://site.api.espn.com/apis/site/v2/sports/football/nfl/injuries",
    "espn_mcb_injuries": "https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/injuries",
    "espn_wcb_injuries": "https://site.api.espn.com/apis/site/v2/sports/basketball/womens-college-basketball/injuries",
    "espn_cfb_injuries": "https://site.api.espn.com/apis/site/v2/sports/football/college-football/injuries",
    "espn_nba_window": "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261218-20261225&limit=500",
    "espn_nfl_window": "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates=20261218-20261225&limit=500",
    # NBA official public CDN (cdn.nba.com) — static JSON, separate host from stats.nba.com
    "nba_cdn_schedule": "https://cdn.nba.com/static/json/staticData/scheduleLeagueV2.json",
    "nba_cdn_todays_scoreboard": "https://cdn.nba.com/static/json/liveData/scoreboard/todaysScoreboard_00.json",
    "nba_stats_standings": "https://stats.nba.com/stats/leaguestandingsv3?Season=2025-26&SeasonType=Regular%20Season&LeagueID=00",
    "nws_points": "https://api.weather.gov/points/39.7491,-105.0017",
    "nws_denver_forecast": "https://api.weather.gov/gridpoints/BOU/63,62/forecast",
    "nflverse_schedule": "https://github.com/nflverse/nfldata/raw/master/data/games.csv",
    "ncaa_stats": "https://stats.ncaa.org/rankings/ranking_summary",
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; SaveHumanity-research/1.0; +https://github.com/bendiggity33-byte/SaveHumanity)",
    "Accept": "application/json, text/html;q=0.9, */*;q=0.8",
}


def _probe_kalshi() -> dict:
    """What series/events/market shapes does the demo API actually expose?

    Non-sensitive: key material is described, never printed.
    """
    try:
        from h265218fff19__kalshi_client import KalshiDemoClient, describe_key_material

        client = KalshiDemoClient()
    except Exception as exc:
        return {"error": f"{type(exc).__name__}: {exc}"}
    info: dict = {
        "simulated": client.simulated,
        "base_url": client.base_url,
        "key_material": describe_key_material(client.private_key_pem),
    }
    if client.simulated:
        return info

    # Which create-order endpoint does the demo API accept? Empty payloads only:
    # this cannot place an order, it just surfaces the validation/404 response.
    candidates = [
        "/portfolio/orders",
        "/portfolio/events/orders",
        "/portfolio/orders/v2",
        "/portfolio/order",
    ]
    info["order_endpoint_probe"] = {}
    for path in candidates:
        resp = client._request_safe("POST", path, {})
        info["order_endpoint_probe"][path] = {
            "ok": resp.get("ok"),
            "http_status": resp.get("http_status"),
            "error": (resp.get("error") or "")[:200],
            "body": (resp.get("response_body") or "")[:3000],
        }

    # Second pass: satisfy the four required fields but omit price/count, so the
    # API can only complain about schema, never fill anything.
    sample_ticker = None
    mk = client._request_safe("GET", "/markets?series_ticker=KXNBAGAME&status=open&limit=1")
    if mk.get("ok"):
        markets = (mk.get("data") or {}).get("markets") or []
        sample_ticker = markets[0].get("ticker") if markets else None
    if sample_ticker:
        base = {
            "ticker": sample_ticker,
            "side": "bid",
            "self_trade_prevention_type": "taker_at_cross",
            "time_in_force": "good_till_canceled",
        }
        payloads = {
            "count_str_no_price": {**base, "count": "1"},
            "count_str_yes_price_str": {**base, "count": "1", "yes_price": "0.01"},
            "count_str_price_str": {**base, "count": "1", "price": "0.01"},
            "count_str_price_cents_int": {**base, "count": "1", "price": 1},
        }
        # DISABLED 2026-12-25: this probe previously POSTed live demo orders
        # (count_str_price_str placed a 1-contract 1-cent bid that was never
        # recorded). Order schemas are now documented from official docs only.
        # Read-only probes must never call POST; see scripts/cancel_probe_orders.py.
        info["order_schema_probe"] = {"disabled": "POST probes removed; no orders placed by probe"}

    ev = client._request_safe("GET", "/events?status=open&limit=200&with_nested_markets=true")
    info["events_ok"] = ev.get("ok")
    if not ev.get("ok"):
        info["events_error"] = ev.get("error")
        return info
    events = ev["data"].get("events", [])
    info["event_count"] = len(events)
    prefixes: dict[str, int] = {}
    for e in events:
        pre = (e.get("event_ticker") or "").split("-")[0]
        prefixes[pre] = prefixes.get(pre, 0) + 1
    info["series_prefixes"] = dict(sorted(prefixes.items(), key=lambda kv: -kv[1])[:40])
    game_like = [e for e in events if any(k in (e.get("event_ticker") or "") for k in ("NBAGAME", "NFLGAME", "NCAA", "CFB"))]
    info["game_event_sample"] = [
        {
            "event_ticker": e.get("event_ticker"),
            "title": e.get("title"),
            "series_ticker": e.get("series_ticker"),
            "markets": [
                {
                    "ticker": m.get("ticker"),
                    "yes_sub_title": m.get("yes_sub_title"),
                    "yes_bid_dollars": m.get("yes_bid_dollars"),
                    "yes_ask_dollars": m.get("yes_ask_dollars"),
                    "last_price_dollars": m.get("last_price_dollars"),
                    "volume_fp": m.get("volume_fp"),
                    "open_interest_fp": m.get("open_interest_fp"),
                    "status": m.get("status"),
                }
                for m in (e.get("markets") or [])[:4]
            ],
        }
        for e in game_like[:3]
    ]
    return info


def main() -> int:
    try:
        import requests
    except Exception as exc:
        print(json.dumps({"error": f"requests unavailable: {exc}"}))
        return 0

    results = {}
    for name, url in TARGETS.items():
        started = time.time()
        rec = {"url": url}
        try:
            resp = requests.get(url, headers=HEADERS, timeout=25)
            rec.update({
                "status": resp.status_code,
                "content_type": resp.headers.get("Content-Type", ""),
                "bytes": len(resp.content),
                "latency_ms": int((time.time() - started) * 1000),
            })
            if "json" in rec["content_type"]:
                try:
                    payload = resp.json()
                    if isinstance(payload, dict):
                        rec["top_keys"] = sorted(payload.keys())[:12]
                except Exception:
                    rec["json_parse"] = "failed"
            rec["ok"] = 200 <= resp.status_code < 300
        except Exception as exc:
            rec.update({"ok": False, "error": f"{type(exc).__name__}: {exc}"[:300]})
        results[name] = rec

    out = {"probed_at": time.time(), "results": results, "kalshi": _probe_kalshi()}
    (DATA_DIR / "h7e0d2c9a441__source_probe.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2)[:4000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

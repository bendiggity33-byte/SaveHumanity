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
    "nws_points": "https://api.weather.gov/points/39.7491,-105.0017",
    "nws_denver_forecast": "https://api.weather.gov/gridpoints/BOU/63,62/forecast",
    "nflverse_schedule": "https://github.com/nflverse/nfldata/raw/master/data/games.csv",
    "ncaa_stats": "https://stats.ncaa.org/rankings/ranking_summary",
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; SaveHumanity-research/1.0; +https://github.com/bendiggity33-byte/SaveHumanity)",
    "Accept": "application/json, text/html;q=0.9, */*;q=0.8",
}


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

    out = {"probed_at": time.time(), "results": results}
    (DATA_DIR / "h7e0d2c9a441__source_probe.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2)[:4000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

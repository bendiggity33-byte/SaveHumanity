"""Live read-only probe for session sh2622c46a (runs in GitHub Actions).

Fetches, with NO credentials and NO orders:
  * ESPN public scoreboards (NBA/NFL/NCAAF/NCAAM/NCAA W Basketball) for 2026-12-25..28
  * Kalshi DEMO public markets (GET /trade-api/v2/markets, no auth needed)
    for the requested sports + weather + crypto series
  * NWS active alerts (count only, UA header set)
Writes one JSON file. Every failure is recorded in ``errors`` — never raised.
Stdlib only. Demo hosts only; real-money Kalshi hosts are never contacted.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "data__sh2622c46a" / "live_probe__sh2622c46a.json"
UA = {"User-Agent": "SaveHumanityResearch/2622c46a (demo research; contact via GitHub issue #213)"}
KALSHI_DEMO = "https://external-api-read.demo.kalshi.co/trade-api/v2"
ESPN = "https://site.api.espn.com/apis/site/v2/sports"
LEAGUES = {
    "NBA": "basketball/nba", "NFL": "football/nfl",
    "NCAA Football": "football/college-football",
    "NCAA Men's Basketball": "basketball/mens-college-basketball",
    "NCAA Women's Basketball": "basketball/womens-college-basketball",
}
DATES = ["20261225", "20261226", "20261227", "20261228"]
SERIES = ["KXNBAGAME", "KXNFLGAME", "KXNCAAFGAME", "KXNCAAMBGAME",
          "KXHIGH", "KXLOW", "KXBTC", "KXETH", "KXNBA", "KXNFL"]


def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def probe_espn(errors):
    events = []
    for league, path in LEAGUES.items():
        for d in DATES:
            url = f"{ESPN}/{path}/scoreboard?dates={d}&limit=100"
            try:
                payload = fetch(url)
            except Exception as e:  # HTTPError/URLError/timeout — log, continue
                errors.append({"source": "espn", "url": url, "error": f"{type(e).__name__}: {e}"})
                continue
            for ev in payload.get("events", []) or []:
                try:
                    comps = (ev.get("competitions") or [{}])[0].get("competitors", [])
                    teams = {}
                    for c in comps:
                        t = c.get("team") or {}
                        teams[c.get("homeAway")] = {
                            "name": t.get("displayName"), "abbrev": t.get("abbreviation"),
                            "score": c.get("score")}
                    status = ((ev.get("competitions") or [{}])[0].get("status") or {}).get("type", {})
                    events.append({"league": league, "date_param": d, "espn_id": ev.get("id"),
                                   "date_utc": ev.get("date"), "name": ev.get("name"),
                                   "status": status.get("description") or status.get("name"),
                                   "completed": status.get("completed"),
                                   "home": teams.get("home"), "away": teams.get("away")})
                except Exception as e:
                    errors.append({"source": "espn_parse", "espn_id": ev.get("id"), "error": str(e)})
            time.sleep(0.2)
    return events


def probe_kalshi(errors):
    markets = []
    for series in SERIES:
        cursor = None
        for _page in range(3):  # cap: 300 markets/series max
            qs = {"limit": 100, "series_ticker": series}
            if cursor:
                qs["cursor"] = cursor
            url = f"{KALSHI_DEMO}/markets?{urllib.parse.urlencode(qs)}"
            try:
                payload = fetch(url)
            except Exception as e:
                errors.append({"source": "kalshi_demo_public", "url": url,
                               "error": f"{type(e).__name__}: {e}"})
                break
            for m in payload.get("markets", []) or []:
                markets.append({k: m.get(k) for k in
                                ("ticker", "event_ticker", "series_ticker", "title", "subtitle",
                                 "yes_bid_dollars", "yes_ask_dollars", "last_price_dollars",
                                 "volume", "open_interest", "close_time", "expiration_time",
                                 "status", "result") if k in m})
            cursor = payload.get("cursor")
            if not cursor:
                break
            time.sleep(0.2)
    return markets


def probe_nws(errors):
    url = "https://api.weather.gov/alerts/active?limit=5"
    try:
        payload = fetch(url)
        return {"active_alerts_sampled": len(payload.get("features", []) or []),
                "sample_ids": [f.get("id") for f in (payload.get("features") or [])[:5]]}
    except Exception as e:
        errors.append({"source": "nws", "url": url, "error": f"{type(e).__name__}: {e}"})
        return {}


def main():
    errors = []
    out = {"session": "sh2622c46a", "claim_issue": 213,
           "fetched_at": datetime.now(timezone.utc).isoformat(),
           "espn_events": probe_espn(errors),
           "kalshi_markets": probe_kalshi(errors),
           "nws": probe_nws(errors),
           "errors": errors}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1))
    finals = sum(1 for e in out["espn_events"] if e.get("completed"))
    print(json.dumps({"fetched_at": out["fetched_at"], "espn_events": len(out["espn_events"]),
                      "espn_finals": finals, "kalshi_markets": len(out["kalshi_markets"]),
                      "errors": len(errors)}, indent=2))
    return out


if __name__ == "__main__":
    main()

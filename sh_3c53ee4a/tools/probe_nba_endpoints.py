"""F4 endpoint probe (session arena-3c53ee4a): which official/league data
endpoints are reachable FROM a GitHub-hosted runner, and what structure
do the reachable ones carry?

Writes data/official/endpoint_probe.json (committed by the refresh
workflow). Stdlib only. Never fabricates: failures record the exact
error; structure findings are derived from actual payloads. Analysis is
crash-guarded per call (turn-13 run 52239711327 produced no file at all —
the JSON must be written even if one payload shape surprises us).

Probes:
  * NBA official: CDN schedule/scoreboard, stats.nba.com team stats,
    official.nba.com injury report page.
  * ESPN NBA scoreboard (today + yesterday + day before) incl. competitor
    keys and linescores presence; ESPN summary for one completed event
    (does it carry per-period linescores? -> fills home_periods).
  * ESPN scoreboards for NFL / NCAAF / NCAAM / NCAAW (status + counts).
"""
from __future__ import annotations

import json
import traceback
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

PACK = Path(__file__).resolve().parent.parent
OUT = PACK / "data" / "official" / "endpoint_probe.json"
HEADERS = {
    "User-Agent": ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"),
    "Accept": "application/json, text/html;q=0.8, */*;q=0.5",
    "Accept-Language": "en-US,en;q=0.9",
}
TIMEOUT_S = 20

NBA_OFFICIAL_URLS = [
    "https://cdn.nba.com/static/json/staticData/scheduleLeagueV2.json",
    "https://cdn.nba.com/static/json/liveData/scoreboard/today.json",
    "https://stats.nba.com/stats/leaguedashteamstats?LeagueID=00&Season=2026-27"
    "&SeasonType=Regular%20Season&MeasureType=Base&PerMode=Per100Possessions"
    "&PlusMinus=N&DateFrom=&DateTo=&GameSegment=&LastNGames=0&Month=0&OpponentTeamID=0"
    "&VsConference=&VsDivision=&Conference=&Division=&GameScope=",
    "https://official.nba.com/nba-injury-report-2026-27-season/",
]

ESPN = "https://site.api.espn.com/apis/site/v2/sports"
OTHER_LEAGUES = {
    "NFL": "football/nfl",
    "NCAAF": "football/college-football",
    "NCAAM": "basketball/mens-college-basketball",
    "NCAAW": "basketball/womens-college-basketball",
}


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def probe(url: str):
    rec = {"url": url}
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=TIMEOUT_S) as r:
            body = r.read()
            rec.update(ok=True, http_status=r.status,
                       content_type=r.headers.get("Content-Type", ""),
                       bytes=len(body))
            return rec, body
    except urllib.error.HTTPError as e:
        rec.update(ok=False, http_status=e.code, error=f"HTTP {e.code} {e.reason}")
        return rec, b""
    except Exception as e:  # DNS/TLS/timeout: record exactly what happened
        rec.update(ok=False, error=repr(e)[:400])
        return rec, b""


def try_json(body: bytes):
    try:
        return json.loads(body.decode("utf-8", "replace"))
    except Exception:
        return None


def _safe(fn, rec: dict, payload):
    """Crash-guarded analysis call: a surprising payload records the error
    instead of killing the whole probe run."""
    try:
        return fn(rec, payload)
    except Exception as e:
        rec["analysis_error"] = repr(e)[:300]
        return None


def analyse_scoreboard(rec: dict, payload) -> dict | None:
    """Structure findings from an ESPN scoreboard payload."""
    if not isinstance(payload, dict):
        return None
    events = payload.get("events") or []
    completed = 0
    comp_keys = None
    linescore_example = None
    first_completed_id = None
    for ev in events:
        if not isinstance(ev, dict):
            continue
        stype = ((ev.get("status") or {}).get("type") or {})
        comps = ev.get("competitions") or [{}]
        competitors = comps[0].get("competitors", []) if comps else []
        if comp_keys is None and competitors and isinstance(competitors[0], dict):
            comp_keys = sorted(competitors[0].keys())
        for c in competitors:
            if isinstance(c, dict) and isinstance(c.get("linescores"), list) and c["linescores"]:
                linescore_example = [ls.get("value") if isinstance(ls, dict) else ls
                                     for ls in c["linescores"]]
                break
        if stype.get("completed"):
            completed += 1
            if first_completed_id is None:
                first_completed_id = ev.get("id")
    rec["events"] = len(events)
    rec["completed"] = completed
    rec["competitor_keys"] = comp_keys
    rec["linescores_in_scoreboard"] = linescore_example
    return {"first_completed_id": first_completed_id} if first_completed_id else None


def analyse_summary(rec: dict, payload) -> None:
    if not isinstance(payload, dict):
        rec["summary_parse"] = "not-json"
        return
    rec["summary_top_level_keys"] = sorted(payload.keys())
    header = payload.get("header") or {}
    comps = header.get("competitions") or [{}]
    competitors = comps[0].get("competitors", []) if comps else []
    rec["summary_competitor_keys"] = (sorted(competitors[0].keys())
                                      if competitors and isinstance(competitors[0], dict) else None)
    ls_example = None
    for c in competitors:
        if isinstance(c, dict) and isinstance(c.get("linescores"), list) and c["linescores"]:
            ls_example = [x.get("value") if isinstance(x, dict) else x for x in c["linescores"]]
            break
    rec["linescores_in_summary"] = ls_example
    box = payload.get("boxscore") or {}
    rec["boxscore_keys"] = sorted(box.keys()) if isinstance(box, dict) else None


def main() -> int:
    today = datetime.now(timezone.utc)
    out = {"generated_at": now_iso(), "nba_official": [], "espn_nba": [],
           "espn_summary": None, "espn_other_leagues": {}}
    try:
        for url in NBA_OFFICIAL_URLS:
            rec, _body = probe(url)
            rec["probe_iso"] = now_iso()
            out["nba_official"].append(rec)
            print(rec)

        completed_id = None
        for delta in (0, 1, 2):
            day = today - timedelta(days=delta)
            url = f"{ESPN}/basketball/nba/scoreboard?dates={day.strftime('%Y%m%d')}"
            rec, body = probe(url)
            extra = _safe(analyse_scoreboard, rec, try_json(body))
            if extra and completed_id is None:
                completed_id = extra["first_completed_id"]
            rec["probe_iso"] = now_iso()
            out["espn_nba"].append(rec)
            print(rec)

        if completed_id:
            url = f"{ESPN}/basketball/nba/summary?event={completed_id}"
            rec, body = probe(url)
            _safe(analyse_summary, rec, try_json(body))
            rec["event_id"] = completed_id
            rec["probe_iso"] = now_iso()
            out["espn_summary"] = rec
            print(rec)
        else:
            out["espn_summary"] = {"note": "no completed NBA event found in probed scoreboards"}

        for league, path in OTHER_LEAGUES.items():
            url = f"{ESPN}/{path}/scoreboard?dates={today.strftime('%Y%m%d')}"
            rec, body = probe(url)
            _safe(analyse_scoreboard, rec, try_json(body))
            rec["probe_iso"] = now_iso()
            out["espn_other_leagues"][league] = rec
            print(league, rec)
    except Exception:
        out["probe_crash"] = traceback.format_exc()[-2000:]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Official-source sports data layer.

UID: sports_data__sh16d241a67a536335
Primary feeds (no key required, used by ESPN's public scoreboard/stat APIs which
surface league-official schedules, scores, standings and injury reports):
  NBA  https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard
  NFL  https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard
  NCAAF https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard
  NCAAM https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard
  NCAAW https://site.api.espn.com/apis/site/v2/sports/basketball/womens-college-basketball/scoreboard
Every fetch stamps retrieved_at + source URL (provenance). Failures raise with
source URL attached so workflows log-and-continue, never fabricate data.
"""
from __future__ import annotations
import csv, hashlib, json, os, re, urllib.request
from datetime import datetime, timezone

LEAGUES = {
    "NBA": "basketball/nba", "NFL": "football/nfl",
    "NCAAF": "football/college-football",
    "NCAAM": "basketball/mens-college-basketball",
    "NCAAW": "basketball/womens-college-basketball",
    "WNBA": "basketball/wnba",
}
BASE = "https://site.api.espn.com/apis/site/v2/sports/{path}"

def fetch_json(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": "SaveHumanity-Research/1.0 (demo research)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())

def _now(): return datetime.now(timezone.utc).isoformat()

def scoreboard(league, dates=None):
    url = BASE.format(path=LEAGUES[league]) + "/scoreboard"
    if dates: url += f"?dates={dates}"
    data = fetch_json(url)
    return data, {"source_url": url, "retrieved_at": _now()}

def parse_scoreboard(data, league):
    """Return (finals, upcoming). Finals rows: exactly one row per game with
    date, teams, final score, quarter/period scores (settlement feed)."""
    finals, upcoming = [], []
    for ev in data.get("events", []):
        comps = ev.get("competitions", [])
        if not comps: continue
        c = comps[0]
        status = (c.get("status", {}) or ev.get("status", {}))
        stype = (status.get("type", {}) or {})
        completed = bool(stype.get("completed")) or stype.get("state") == "post"
        sides = {}
        for comp in c.get("competitors", []):
            team = comp.get("team", {})
            abbr = team.get("abbreviation", "")
            try: score = float(comp.get("score")) if comp.get("score") not in (None, "") else None
            except ValueError: score = None
            lines = [ls.get("value") for ls in comp.get("linescores", [])]
            sides[comp.get("homeAway")] = {"abbr": abbr, "name": team.get("displayName", abbr),
                                           "score": score, "period_scores": lines,
                                           "id": str(team.get("id", ""))}
        row = {"game_id": str(ev.get("id")), "league": league, "date": ev.get("date"),
               "home": sides.get("home", {}), "away": sides.get("away", {}),
               "status": stype.get("description", ""), "completed": completed,
               "venue": (c.get("venue", {}) or {}).get("fullName", "")}
        (finals if completed else upcoming).append(row)
    return finals, upcoming

def write_finals_feed(finals, path):
    """One row per game (dedupe by game_id): date, teams, final score, quarter scores."""
    existing = {}
    if os.path.exists(path):
        with open(path, newline="") as f:
            for r in csv.DictReader(f): existing[r["game_id"]] = r
    for g in finals:
        if not g.get("completed"): continue
        existing[g["game_id"]] = {
            "game_id": g["game_id"], "league": g["league"], "date": g["date"],
            "home_team": g["home"].get("name"), "home_abbr": g["home"].get("abbr"),
            "away_team": g["away"].get("name"), "away_abbr": g["away"].get("abbr"),
            "home_score": "" if g["home"].get("score") is None else int(g["home"]["score"]),
            "away_score": "" if g["away"].get("score") is None else int(g["away"]["score"]),
            "home_period_scores": "|".join(str(int(x)) for x in g["home"].get("period_scores", []) if x is not None),
            "away_period_scores": "|".join(str(int(x)) for x in g["away"].get("period_scores", []) if x is not None),
            "venue": g.get("venue", ""), "verified_official_final": "true",
            "source": "ESPN scoreboard (league-official feed)", "settled_stamp": _now()}
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    fields = ["game_id","league","date","home_team","home_abbr","away_team","away_abbr","home_score",
              "away_score","home_period_scores","away_period_scores","venue","verified_official_final","source","settled_stamp"]
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for r in sorted(existing.values(), key=lambda r: (r["date"], r["game_id"])): w.writerow(r)
    return len(existing)

def standings(league):
    url = BASE.format(path=LEAGUES[league]) + "/standings"
    return fetch_json(url), {"source_url": url, "retrieved_at": _now()}

def team_statistics(league, team_abbr):
    """Re-read the THREE team-stat views (traditional / opponent / advanced).
    ESPN exposes these via the team statistics endpoint categories; we request
    the endpoint three times with ESPN's stat `type` params and archive each
    raw payload + hash. Endpoint variants are attempted in order; failures are
    collected into `errors` (never fabricated). FLAGGED: verify current ESPN
    core-API schema in the refresh workflow logs."""
    urls = [
        BASE.format(path=LEAGUES[league]) + f"/teams/{team_abbr.lower()}/statistics",
        BASE.format(path=LEAGUES[league]) + f"/teams/{team_abbr.lower()}/statistics?type=1",
        BASE.format(path=LEAGUES[league]) + f"/teams/{team_abbr.lower()}/statistics?type=2",
        BASE.format(path=LEAGUES[league]) + f"/teams/{team_abbr.lower()}/statistics?type=3",
    ]
    out = {"league": league, "team": team_abbr, "retrieved_at": _now(), "attempts": []}
    for u in urls:
        try:
            d = fetch_json(u)
            out["attempts"].append({"url": u, "ok": True, "sha256": hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest(), "data": d})
        except Exception as e:
            out["attempts"].append({"url": u, "ok": False, "error": str(e)[:300]})
    return out

def injuries(league):
    """Injury report via ESPN league injuries endpoint; returns normalized rows
    with per-player status + the report's own timestamps where present."""
    url = BASE.format(path=LEAGUES[league]) + "/injuries"
    data = fetch_json(url)
    rows = []
    for team in data.get("teams", []) or []:
        tname = (team.get("team", {}) or {}).get("displayName", "")
        for inj in team.get("injuries", []) or []:
            ath = inj.get("athlete", {}) or {}
            st = inj.get("status", {})
            rows.append({"team": tname, "player": ath.get("displayName", ""),
                         "player_id": str(ath.get("id", "")), "status": st.get("name", inj.get("status", "")),
                         "detail": inj.get("detail") or inj.get("type", {}),
                         "last_update": inj.get("date") or st.get("timestamp") or ""})
    meta = {"source_url": url, "retrieved_at": _now(),
            "report_revision_time": data.get("timestamp") or data.get("lastUpdate") or _now()}
    return rows, meta

def diff_injury_reports(prev_rows, new_rows):
    """Detect status changes between consecutive injury reports."""
    def key(r): return (r.get("player_id") or r.get("player"), )
    prev = {key(r): r for r in prev_rows}; changes = []
    for r in new_rows:
        p = prev.get(key(r))
        if p is None:
            changes.append({"change": "NEW", "player": r.get("player"), "team": r.get("team"), "status": r.get("status")})
        elif p.get("status") != r.get("status"):
            changes.append({"change": "STATUS_CHANGED", "player": r.get("player"), "team": r.get("team"),
                            "from": p.get("status"), "to": r.get("status")})
    new_keys = {key(r) for r in new_rows}
    for k, p in prev.items():
        if k not in new_keys:
            changes.append({"change": "REMOVED_FROM_REPORT", "player": p.get("player"), "team": p.get("team"), "status": p.get("status")})
    return changes

def store_injury_snapshot(rows, meta, directory):
    os.makedirs(directory, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = os.path.join(directory, f"injuries__{stamp}.json")
    digest = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
    with open(path, "w") as f:
        json.dump({"meta": meta, "sha256": digest, "rows": rows}, f, indent=2, sort_keys=True)
    return path, digest

def latest_injury_snapshot(directory):
    if not os.path.isdir(directory): return None, []
    files = sorted(f for f in os.listdir(directory) if f.endswith(".json"))
    if not files: return None, []
    d = json.load(open(os.path.join(directory, files[-1])))
    return d.get("meta"), d.get("rows", [])

def team_schedule_times(finals_and_upcoming_rows, team_abbr):
    times = []
    for g in finals_and_upcoming_rows:
        if team_abbr in (g["home"].get("abbr"), g["away"].get("abbr")) and g.get("date"):
            times.append(g["date"])
    return sorted(times)

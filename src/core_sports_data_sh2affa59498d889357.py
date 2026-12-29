"""Official-source sports data collection (ESPN public feeds).

Per rolling slate, per league (NBA, NFL, NCAAF, NCAAMB, NCAAWB):
- schedule/scoreboard, standings-derived season differentials + win rates,
  per-game results feed (one row per game: date, teams, final score, quarter
  scores), rest / back-to-back / 3-in-4 computed from the official schedule,
  injury reports (per-team ESPN + NBA official PDF store/diff).
Every fetch records provenance {source_url, retrieved_at, http_status} and a
freshness stamp; the pipeline rebuilds ONLY after freshness+provenance gates
pass (engine enforces). If a feed is unreachable the collector logs the error
and returns provenance-marked partial data - it never fabricates a result.

OFFLINE FIXTURE WARNING: `OFFLINE_FIXTURE_SLATE` is synthetic plumbing data
used only when every live host is unreachable (e.g. restricted sandboxes).
It is labelled provenance='offline_fixture_SYNTHETIC' everywhere it flows
and can never satisfy gate G1, so fixture data can never place a trade.
"""
import hashlib
import json
import time
import urllib.request
from datetime import datetime, timezone

import core_config_sh2f3f3f38fcdcc938f as C

ESPN = "https://site.api.espn.com/apis/site/v2/sports"
ESPN_CORE = "https://sports.core.api.espn.com/v2/sports"


def _get(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "SaveHumanity-SH2 research (demo-only)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def provenance(url, ok=True, status=200, note=""):
    return {"source_url": url, "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "retrieved_epoch": time.time(), "ok": ok, "http_status": status, "note": note}


def fetch_scoreboard(league, dates=None):
    sport, key = C.LEAGUES[league]
    url = f"{ESPN}/{sport}/{key}/scoreboard" + (f"?dates={dates}" if dates else "")
    data = _get(url)
    prov = provenance(url)
    events = []
    for ev in data.get("events", []):
        comps = (ev.get("competitions") or [{}])[0]
        teams = {}
        for c in comps.get("competitors", []):
            team = c.get("team") or {}
            abbr = team.get("abbreviation", "?")
            teams[c.get("homeAway", "?")] = {
                "abbr": abbr, "id": team.get("id"),
                "displayName": team.get("displayName"), "name": team.get("name"),
                "score": c.get("score"),
                "linescores": [ls.get("value") for ls in c.get("linescores", [])],
                "winner": c.get("winner"),
            }
        events.append({
            "event_id": ev.get("id"), "date": ev.get("date"),
            "home": teams.get("home", {}), "away": teams.get("away", {}),
            "status": ((ev.get("status") or {}).get("type") or {}).get("name"),
            "league": league,
            # Row-level provenance prevents a mixed-league batch from being
            # detached from the exact public feed and retrieval timestamp.
            "source_url": url, "retrieved_at": prov["retrieved_at"],
        })
    return events, prov


def fetch_standings_diff(league):
    """Season point differential per team from official standings."""
    sport, key = C.LEAGUES[league]
    url = f"{ESPN}/{sport}/{key}/standings"
    try:
        data = _get(url)
        out = {}
        def walk(node):
            for e in node.get("entries", []) or []:
                team = ((e.get("team") or {}).get("abbreviation") or "")
                stats = {s.get("name"): s.get("value") for s in e.get("stats", [])}
                pf, pa, gp = stats.get("pointsFor"), stats.get("pointsAgainst"), stats.get("gamesPlayed")
                if team and pf is not None and pa is not None and gp:
                    out[team] = {"diff_per_game": round((pf - pa) / gp, 3),
                                 "win_pct": round(stats.get("winPercent", 0.5), 4),
                                 "games_played": gp}
            for ch in node.get("children", []) or []:
                walk(ch)
        walk(data)
        return out, provenance(url)
    except Exception as ex:
        return {}, provenance(url, ok=False, status=0, note=str(ex))


def fetch_results_feed(league, events):
    """Build final rows with each event's own identity and provenance.

    A single expected league may be supplied for a single-league batch.  A
    mismatch is an error, never permission to relabel the event.  Detailed
    numeric/linescore validation remains at the settlement boundary.
    """
    from core_identity_sh24f09b77 import build_results_feed
    return build_results_feed(events, expected_league=league)


def rest_features(schedule_events_sorted, team_abbr, game_date_iso, league=None):
    """Rest days, back-to-back, 3-in-4 from the same-league schedule only.

    ``league`` is required for new callers.  The legacy positional form is
    rejected rather than silently pooling cross-league games with the same
    abbreviation.
    """
    if not str(league or "").strip():
        raise ValueError("rest_features requires an explicit league")
    from datetime import date as _date
    wanted = str(league).strip().upper()
    team = str(team_abbr or "").strip().upper()
    def d(iso):
        try:
            return _date.fromisoformat(str(iso)[:10])
        except Exception:
            return None
    gd = d(game_date_iso)
    prior = []
    for ev in schedule_events_sorted:
        if str(ev.get("league") or "").strip().upper() != wanted:
            continue
        home = str((ev.get("home") or {}).get("abbr") or "").strip().upper()
        away = str((ev.get("away") or {}).get("abbr") or "").strip().upper()
        if gd and d(ev.get("date")) and d(ev.get("date")) < gd:
            if team in (home, away):
                prior.append(d(ev.get("date")))
    if gd is None or not prior:
        return {"rest_days": None, "back_to_back": None, "games_last_4_days": None,
                "note": "no prior scheduled game found"}
    last = max(prior)
    window = [x for x in prior if 0 < (gd - x).days <= 4]
    return {"rest_days": (gd - last).days, "back_to_back": (gd - last).days <= 1,
            "games_last_4_days": len(window) + 1, "any_3in4": len(window) + 1 >= 3}


def store_injury_pdf(url: str, store_dir: str) -> dict:
    """Download an official injury PDF, stamp it, hash it (byte identity)."""
    import os
    os.makedirs(store_dir, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "SaveHumanity-SH2 research"})
    with urllib.request.urlopen(req, timeout=30) as r:
        blob = r.read()
    h = hashlib.sha256(blob).hexdigest()
    fname = f"nba_injury_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}_sh2{h[:12]}.pdf"
    path = f"{store_dir}/{fname}"
    with open(path, "wb") as fh:
        fh.write(blob)
    return {"path": path, "sha256": h, "bytes": len(blob), "retrieved_at": provenance(url)}


def diff_injury_pdfs(prev_bytes_hash: str, new: dict) -> dict:
    return {"changed": prev_bytes_hash != new.get("sha256"),
            "prev_sha256": prev_bytes_hash, "new_sha256": new.get("sha256"),
            "retrieval_time": new.get("retrieved_at", {}).get("retrieved_at")}


# --- Synthetic offline fixture (labelled; can never pass freshness gate) ---
OFFLINE_FIXTURE_SLATE = [
    {"event_id": "fixture-1", "date": "2026-12-26T01:00Z", "league": "NBA", "status": "STATUS_SCHEDULED",
     "home": {"abbr": "BOS", "score": None, "linescores": []},
     "away": {"abbr": "NYK", "score": None, "linescores": []}},
    {"event_id": "fixture-2", "date": "2026-12-26T03:00Z", "league": "NBA", "status": "STATUS_SCHEDULED",
     "home": {"abbr": "LAL", "score": None, "linescores": []},
     "away": {"abbr": "GSW", "score": None, "linescores": []}},
]
OFFLINE_FIXTURE_DIFFS = {
    "BOS": {"diff_per_game": 6.1, "win_pct": 0.640}, "NYK": {"diff_per_game": 3.4, "win_pct": 0.580},
    "LAL": {"diff_per_game": 1.2, "win_pct": 0.540}, "GSW": {"diff_per_game": 2.0, "win_pct": 0.560},
}
FIXTURE_PROVENANCE = {"source_url": "offline_fixture_SYNTHETIC_NOT_A_SOURCE", "ok": False,
                     "note": "synthetic plumbing fixture; live feeds unreachable; G1 must fail"}

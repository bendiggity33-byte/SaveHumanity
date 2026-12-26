"""Official/public feeds: ESPN scoreboard+standings (schedule/results/teams), NBA injury PDFs.
ESPN public endpoints are unofficial but keyless; provenance+fetch time are stored and gated.
NBA team-stat pages (traditional/opponent/advanced) are fetched in Actions; parser is best-effort
and freshness-gated — failure falls back to last stored stats, never silently to invented numbers
unless mode=synthetic (offline tests, explicitly labelled)."""
from __future__ import annotations
import hashlib, json, re, sqlite3, time
from datetime import datetime, timezone
from pathlib import Path
from .config import ROOT, LEAGUES
from .http_util import fetch_json, fetch_bytes

ESPN_BASE = "https://site.api.espn.com/apis/site/v2/sports"

def yyyymmdd(dt: datetime) -> str: return dt.strftime("%Y%m%d")

def fetch_scoreboard(c: sqlite3.Connection, league: str, date: datetime) -> dict:
    slug = LEAGUES[league]["espn_slug"]
    url = f"{ESPN_BASE}/{slug}/scoreboard?dates={yyyymmdd(date)}"
    data, meta = fetch_json(url)
    games = []
    if data:
        for ev in data.get("events", []):
            comp = (ev.get("competitions") or [{}])[0]
            teams = {}
            qs = {}
            for side in comp.get("competitors", []):
                nm = (side.get("team") or {}).get("displayName", "?")
                teams[side.get("homeAway")] = nm
                try: qs[side.get("homeAway")] = [int(x.get("value", 0)) for x in side.get("linescores", [])]
                except Exception: qs[side.get("homeAway")] = []
            status = ((ev.get("status") or {}).get("type") or {}).get("name", "?")
            completed = status in ("STATUS_FINAL", "STATUS_FINAL_OT")
            def score(k): 
                for s in comp.get("competitors", []):
                    if s.get("homeAway") == k:
                        try: return int(float(s.get("score") or 0))
                        except Exception: return 0
                return 0
            start = (ev.get("date") or "")
            gid = str(ev.get("id"))
            qh = (qs.get("home") or [0]*4)[:4]; qa = (qs.get("away") or [0]*4)[:4]
            row = dict(game_id=gid, league=league, date=start[:10], home_team=teams.get("home","?"), away_team=teams.get("away","?"),
                       home_score=score("home"), away_score=score("away"), status=status, verified=1 if completed else 0,
                       q_home=qh, q_away=qa, start_iso=start)
            games.append(row)
            c.execute("""INSERT OR REPLACE INTO games(game_id,league,date,home_team,away_team,home_score,away_score,q1_home,q2_home,q3_home,q4_home,q1_away,q2_away,q3_away,q4_away,status,verified,source,fetched_epoch) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                      (gid, league, row["date"], row["home_team"], row["away_team"], row["home_score"], row["away_score"],
                       *(qh+[0]*4)[:4], *(qa+[0]*4)[:4], status, 1 if completed else 0, url, time.time()))
        c.commit()
    return {"games": games, "meta": meta, "source_url": url, "ok": data is not None}

def fetch_standings(c: sqlite3.Connection, league: str) -> dict:
    slug = LEAGUES[league]["espn_slug"]
    url = f"{ESPN_BASE}/{slug}/standings"
    data, meta = fetch_json(url)
    teams = []
    if data:
        def walk(node):
            for e in node.get("entries", []) if isinstance(node, dict) else []:
                tm = ((e.get("team") or {}).get("displayName", "?"))
                stats = {s.get("name"): s.get("value") for s in e.get("stats", [])}
                w = int(stats.get("wins", 0) or 0); l = int(stats.get("losses", 0) or 0)
                pf = _stat(stats, ("pointsFor","avgPointsFor","pointsfor","PPG","ppg"))
                pa = _stat(stats, ("pointsAgainst","avgPointsAgainst","pointsagainst","oppPPG"))
                teams.append(dict(team=tm, wins=w, losses=l, home_win_rate=_home_rate(e), points_for=pf, points_against=pa))
            for ch in node.get("children", []) if isinstance(node, dict) else []: walk(ch)
            if "entries" not in node and isinstance(node, dict) and "standings" in node: walk(node["standings"])
        walk(data)
        if not teams and isinstance(data.get("children"), list):
            for ch in data["children"]: walk(ch)
    return {"teams": teams, "meta": meta, "source_url": url, "ok": bool(teams)}

def _home_rate(entry: dict) -> float | None:
    for s in entry.get("stats", []):
        if s.get("name") == "homeWinPercentage" or s.get("name") == "homeWinPct":
            try: return float(s.get("value"))
            except Exception: pass
    return None

def rest_and_travel(c: sqlite3.Connection, league: str, game_date_iso: str, home: str, away: str) -> dict:
    """Rest days / B2B / 3-in-4 computed from stored official schedule (games table)."""
    from .arenas import travel_miles
    def info(team: str, opp: str):
        try: gd = datetime.fromisoformat(game_date_iso.replace("Z","+00:00")).date()
        except Exception: gd = datetime.now(timezone.utc).date()
        rows = c.execute("SELECT date FROM games WHERE league=? AND (home_team=? OR away_team=?) AND date<? ORDER BY date DESC LIMIT 6",
                         (league, team, team, gd.isoformat())).fetchall()
        if not rows: return 2.0, False, False, 0.0
        last = datetime.fromisoformat(rows[0]["date"]).date()
        rest = (gd - last).days
        in4 = sum(1 for r in rows if 0 <= (gd - datetime.fromisoformat(r["date"]).date()).days <= 3)
        is_home = True  # caller passes home/away separately; travel only for away team meaningful
        return float(rest), rest <= 1, in4 >= 3, 0.0
    rh = info(home, away); ra = info(away, home)
    return {"rest_home_days": rh[0], "rest_away_days": ra[0], "b2b_home": rh[1], "b2b_away": ra[1],
            "three_in_four_home": rh[2], "three_in_four_away": ra[2],
            "travel_home_mi": 0.0, "travel_away_mi": travel_miles(away, home)}

NBA_INJURY_PAGE = "https://official.nba.com/nba-injury-report-2025-26-season/"

def fetch_injury_pdfs(out_dir: Path | None = None, limit: int = 3) -> dict:
    """Download latest NBA injury report PDFs linked from official page; store with timestamp+sha; diff handled by caller."""
    out_dir = out_dir or (ROOT / "data" / "injury_pdfs"); out_dir.mkdir(parents=True, exist_ok=True)
    body, meta = fetch_bytes(NBA_INJURY_PAGE)
    saved = []
    if body:
        text = body.decode("utf-8", "replace")
        links = re.findall(r'href="([^"]+\.pdf[^"]*)"', text, flags=re.I)[:limit]
        for link in links:
            url = link if link.startswith("http") else ("https://official.nba.com" + link)
            pdf, m2 = fetch_bytes(url)
            if pdf:
                sha = hashlib.sha256(pdf).hexdigest()
                name = f"nba_injury_{int(time.time())}_{sha[:12]}.pdf"
                (out_dir / name).write_bytes(pdf)
                saved.append({"path": str(out_dir / name), "sha256": sha, "url": url, "fetched_epoch": time.time()})
    return {"saved": saved, "page_meta": meta, "page_url": NBA_INJURY_PAGE}

def diff_injury_reports(prev: list[dict], curr: list[dict]) -> list[dict]:
    """prev/curr: [{player, team, status}]. Returns status-change rows."""
    pm = {r.get("player"): r for r in prev}; changes = []
    for r in curr:
        p = pm.get(r.get("player"))
        if p and p.get("status") != r.get("status"):
            changes.append({"player": r.get("player"), "team": r.get("team"), "from": p.get("status"), "to": r.get("status")})
        elif not p:
            changes.append({"player": r.get("player"), "team": r.get("team"), "from": None, "to": r.get("status")})
    return changes

def fetch_nba_team_stat_pages() -> dict:
    """Re-read the three official NBA stats pages (traditional/opponent/advanced). Best-effort HTML fetch;
    stats.nba.com API often blocks bots — failure is logged, caller freshness-gates. URLs verified structure:
    https://www.nba.com/stats/teams/traditional  /opponent  /advanced"""
    out = {}
    for kind in ("traditional", "opponent", "advanced"):
        url = f"https://www.nba.com/stats/teams/{kind}"
        body, meta = fetch_bytes(url, headers={"Accept-Language": "en-US"})
        out[kind] = {"url": url, "bytes": len(body) if body else 0, "meta": meta, "ok": body is not None and len(body) > 2000}
    return out

STATUS_KEYWORDS = ("Out", "Questionable", "Doubtful", "Probable", "Available")

def parse_injury_pdf_text(text: str) -> list[dict]:
    """Best-effort extraction from official NBA injury report PDF text.
    Official format is tabular (player, team, injury/illness, status); after PDF text
    extraction lines vary, so we only accept rows where a status keyword appears and a
    comma-separated name precedes it. Parsed rows are flagged source='nba-pdf-parsed'
    and gated by freshness — never treated as exact when parse confidence is low."""
    rows = []
    for line in text.splitlines():
        up = line
        status = next((k for k in STATUS_KEYWORDS if k in up and not up.strip().lower().startswith(k.lower() + "d")), None)
        if not status: continue
        head = up.split(status)[0].strip(" ,|")
        parts = [x.strip() for x in head.replace("|", ",").split(",") if x.strip()]
        if not parts: continue
        player = parts[0][:60]
        team = parts[1][:60] if len(parts) > 1 else ""
        if len(player) < 3 or player.lower() in ("player", "team", "status"): continue
        rows.append({"player": player, "team": team, "status": status, "reason": line.strip()[:200]})
    # de-dupe by player keeping last
    by = {}
    for r in rows: by[r["player"]] = r
    return list(by.values())

def extract_pdf_text(pdf_path) -> tuple[str | None, str]:
    try:
        from pypdf import PdfReader
        reader = PdfReader(str(pdf_path))
        return "\n".join((pg.extract_text() or "") for pg in reader.pages), "pypdf"
    except Exception as e:
        return None, f"pypdf unavailable/failed: {type(e).__name__}: {e}"

def store_injury_batch(c: sqlite3.Connection, rows: list[dict], pdf_path: str, pdf_sha: str, source_url: str) -> list[dict]:
    """Insert current batch, diff vs previous batch, persist diffs. Returns changes."""
    now = time.time()
    prev = {}
    prow = c.execute("SELECT MAX(fetched_epoch) m FROM injuries").fetchone()
    if prow and prow["m"]:
        for r in c.execute("SELECT player, team, status FROM injuries WHERE fetched_epoch=?", (prow["m"],)):
            prev[r["player"]] = dict(r)
    for r in rows:
        c.execute("INSERT INTO injuries(fetched_epoch,report_epoch,league,game_id,player,team,status,reason,pdf_path,pdf_sha256,source_url) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                  (now, now, "NBA", "", r.get("player"), r.get("team"), r.get("status"), r.get("reason",""), str(pdf_path), pdf_sha, source_url))
    changes = diff_injury_reports(list(prev.values()), rows)
    for ch in changes:
        c.execute("INSERT INTO injury_diffs(ts_epoch,player,team,from_status,to_status,source) VALUES(?,?,?,?,?,?)",
                  (now, ch.get("player"), ch.get("team"), ch.get("from"), ch.get("to"), f"diff:{pdf_path}"))
    c.commit()
    return changes

# ---------- ESPN athlete gamelogs (player props inputs; defensive best-effort) ----------
def parse_espn_gamelog(data: dict, player: str, team: str, league: str = "NBA") -> list[dict]:
    """Parse ESPN gamelog JSON -> normalized rows. Pure function (unit-tested with fixtures).
    ESPN shape (observed): {events: {eventId: {gameResult, competitions:[{competitors:[{athlete, stats:[...]}]}]}}}
    variations are tolerated; unparseable payloads yield []."""
    rows = []
    if not isinstance(data, dict): return rows
    events = data.get("events") or {}
    # stats labels vary by sport; NBA gamelog uses names like 'PTS','MIN','REB','AST' in stat dicts or categories.
    def statmap(comp_stats):
        out = {}
        for s in comp_stats or []:
            if isinstance(s, dict):
                name = (s.get("name") or s.get("label") or "").upper()
                try: out[name] = float(s.get("value")) if s.get("value") is not None else None
                except Exception: pass
        return out
    items = events.values() if isinstance(events, dict) else (events if isinstance(events, list) else [])
    for ev in items:
        if not isinstance(ev, dict): continue
        date = str(ev.get("gameDate") or ev.get("date") or "")[:10]
        for comp in ev.get("competitions", []) or []:
            for c_ in comp.get("competitors", []) or []:
                ath = c_.get("athlete") or {}
                if (ath.get("displayName") or player) != player and ath.get("displayName"):
                    continue
                sm = statmap(c_.get("statistics") or c_.get("stats"))
                # category-based shape: [{'name':'PTS','displayValue':'24'}, ...] handled by statmap via value/displayValue fallback below
                if not sm:
                    for s in c_.get("statistics", []) or []:
                        if isinstance(s, dict) and s.get("name"):
                            try: sm[str(s["name"]).upper()] = float(s.get("displayValue") or s.get("value") or 0)
                            except Exception: pass
                if sm.get("PTS") is None: continue
                rows.append({"league": league, "player": player, "team": team, "game_date": date,
                             "minutes": sm.get("MIN"), "pts": sm.get("PTS"), "reb": sm.get("REB"), "ast": sm.get("AST")})
    rows.sort(key=lambda r: r["game_date"])
    return rows

def fetch_player_gamelog(athlete_id: str, player: str, team: str, league: str = "NBA", season: int = 2026) -> dict:
    slug = LEAGUES[league]["espn_slug"]
    url = f"{ESPN_BASE}/{slug}/athletes/{athlete_id}/gamelog?season={season}"
    data, meta = fetch_json(url)
    rows = parse_espn_gamelog(data, player, team, league) if data else []
    return {"rows": rows, "meta": meta, "url": url, "ok": bool(rows)}

def store_player_rows(c: sqlite3.Connection, rows: list[dict], source: str = "espn-gamelog"):
    n = 0
    for r in rows:
        c.execute("INSERT INTO player_game_log(league,player,team,game_date,minutes,pts,reb,ast,source,fetched_epoch) VALUES(?,?,?,?,?,?,?,?,?,?)",
                  (r["league"], r["player"], r["team"], r["game_date"], r.get("minutes"), r.get("pts"), r.get("reb"), r.get("ast"), source, time.time()))
        n += 1
    c.commit(); return n


def _stat(stats: dict, names, default=None):
    for n in names:
        if stats.get(n) is not None:
            try: return float(stats[n])
            except Exception: pass
    return default

def store_standings_stats(c: sqlite3.Connection, league: str, teams: list[dict], source_url: str) -> int:
    """Store standings-derived team_inputs: off/def ratings = points for/against per game
    (per-game averages used as-is when the field is avg*, totals divided by games otherwise
    is indistinguishable here — ESPN standings exposes averages for these sports; flagged in
    LIMITATIONS). Scale-free Estimator B uses W/L only. Returns rows stored."""
    n = 0; now = time.time()
    for t_ in teams:
        pf, pa = t_.get("points_for"), t_.get("points_against")
        if pf is None or pa is None: continue
        c.execute("INSERT OR REPLACE INTO team_stats VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                  (league, t_["team"], "current", float(pf), float(pa), 100.0, int(t_.get("wins") or 0), int(t_.get("losses") or 0),
                   t_.get("home_win_rate"), source_url or "espn-standings", now))
        n += 1
    c.commit(); return n

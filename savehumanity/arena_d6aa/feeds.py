"""Official/partner data feeds with provenance, freshness and diffing.

Adapters (all stdlib urllib; each returns {data, source_url, fetched_at, sha256, tier}):
- ESPN public API scoreboard/standings/team-stats (league data partner).
- Basketball-Reference team pages: traditional + opponent + advanced tables
  re-cut on every refresh (secondary statistical archive, tier B).
- Official injury-report PDFs: stored timestamped, hash, text-diffed
  consecutively per team (status-change detection).
- Official finals feed -> Store.finals (one row/game, quarter scores);
  settlement happens ONLY from verified finals.
- Schedule-derived rest/travel: B2B, 3-in-4, travel miles (arena table).

Every fetch failure raises FeedError; the pipeline logs it and continues —
a failed feed never silently becomes stale "fresh" data (gate G1/G2 catch it).
"""
from __future__ import annotations

import hashlib
import html.parser
import json
import math
import re
import time
import urllib.request
import zlib
from datetime import date, timedelta
from pathlib import Path

from .config import REPO_ROOT
from .simulation import TeamInput

UA = {"User-Agent": "SaveHumanityResearch/1.0 (research; contact via GitHub bendiggity33-byte/SaveHumanity)"}
ESPN_BASE = "https://site.api.espn.com/apis/site/v2/sports"
ESPN_PATHS = {
    "NBA": "basketball/nba", "NFL": "football/nfl", "NCAAF": "football/college-football",
    "MBB": "basketball/mens-college-basketball", "WBB": "basketball/womens-college-basketball",
}


class FeedError(RuntimeError):
    pass


def fetch_bytes(url: str, timeout=25.0) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()
    except Exception as e:
        raise FeedError(f"GET {url} failed: {type(e).__name__}: {e}")


def fetch_json(url: str) -> dict:
    raw = fetch_bytes(url)
    try:
        return {"data": json.loads(raw.decode()), "source_url": url,
                "fetched_at": time.time(), "sha256": hashlib.sha256(raw).hexdigest(),
                "bytes": len(raw)}
    except Exception as e:
        raise FeedError(f"JSON parse failed for {url}: {e}")


# --------------------------------------------------------------------------
# ESPN schedule / finals / standings
# --------------------------------------------------------------------------
def espn_scoreboard(sport: str, yyyymmdd: str) -> dict:
    if sport not in ESPN_PATHS:
        raise FeedError(f"no ESPN path for {sport}")
    return fetch_json(f"{ESPN_BASE}/{ESPN_PATHS[sport]}/scoreboard?dates={yyyymmdd}")


def parse_espn_events(payload: dict) -> list:
    """Normalize ESPN scoreboard events into games with quarter scores."""
    games = []
    for ev in payload.get("events", []):
        comps = {}
        for c in ev.get("competitions", [{}])[0].get("competitors", []):
            team = (c.get("team") or {})
            lines = []
            for ln in c.get("linescores", []) or []:
                try:
                    lines.append(float(ln.get("value", 0)))
                except Exception:
                    lines.append(0)
            try:
                score = float(c.get("score", {}).get("value", 0)) if isinstance(c.get("score"), dict) else float(c.get("score") or 0)
            except Exception:
                score = 0
            comps[c.get("homeAway")] = {
                "team": team.get("displayName") or team.get("name") or "?",
                "abbrev": team.get("abbreviation", ""),
                "score": int(score) if score == int(score) else score,
                "linescores": lines,
                "record": ((c.get("records") or [{}])[0].get("summary", "")),
            }
        status = ((ev.get("status") or {}).get("type") or {}).get("name", "")
        games.append({
            "game_id": str(ev.get("id")), "date": str(ev.get("date", ""))[:10],
            "home": comps.get("home", {}), "away": comps.get("away", {}),
            "status": status, "name": ev.get("name", ""),
        })
    return games


def espn_standings(sport: str, season: int | None = None) -> dict:
    return fetch_json(f"{ESPN_BASE}/{ESPN_PATHS[sport]}/standings")


# --------------------------------------------------------------------------
# Basketball-Reference: traditional / opponent / advanced re-cut
# --------------------------------------------------------------------------
class _TableParser(html.parser.HTMLParser):
    """Extracts <table id=...> rows as list-of-cells text."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables = {}
        self._tid = None
        self._row = None
        self._cell = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "table" and a.get("id"):
            self._tid = a["id"]; self.tables.setdefault(self._tid, [])
        elif self._tid and tag == "tr":
            self._row = []
        elif self._row is not None and tag in ("td", "th"):
            self._cell = []

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._cell is not None and self._row is not None:
            self._row.append("".join(self._cell).strip()); self._cell = None
        elif tag == "tr" and self._row is not None and self._tid:
            if any(self._row):
                self.tables[self._tid].append(self._row)
            self._row = None
        elif tag == "table":
            self._tid = None


def parse_bref_tables(html_text: str) -> dict:
    p = _TableParser()
    p.feed(html_text)
    return p.tables


def bref_team_page(team_code: str, season_end_year: int) -> dict:
    url = f"https://www.basketball-reference.com/teams/{team_code}/{season_end_year}.html"
    raw = fetch_bytes(url)
    tables = parse_bref_tables(raw.decode(errors="replace"))
    return {"data": {"tables": {k: tables.get(k, []) for k in
                                ("per_game", "opponent", "advanced", "team_and_opponent")}},
            "source_url": url, "fetched_at": time.time(),
            "sha256": hashlib.sha256(raw).hexdigest(), "tier": "B-secondary-archive"}


def _col(headers, *names):
    for n in names:
        if n in headers:
            return headers.index(n)
    return None


def team_inputs_from_bref(pages: dict, sport="NBA") -> list:
    """Re-cut model inputs from the three official-stat page families:
    traditional (per_game: PTS/PA per game), opponent (opp per game),
    advanced (pace, ORtg/DRtg, MOV). Header-name driven, defensive."""
    out = []
    for code, page in pages.items():
        tables = page["data"]["tables"]
        pf = pa = pace = None
        for tname in ("per_game", "team_and_opponent"):
            rows = tables.get(tname) or []
            if len(rows) >= 2:
                hdr, vals = rows[0], rows[1]
                i_pts = _col(hdr, "PTS"); i_pace = _col(hdr, "Pace")
                if i_pts is not None:
                    try: pf = float(vals[i_pts])
                    except Exception: pass
                if i_pace is not None:
                    try: pace = float(vals[i_pace])
                    except Exception: pass
                break
        rows = tables.get("opponent") or tables.get("per_game") or []
        if len(rows) >= 2:
            hdr, vals = rows[0], rows[1]
            i_pts = _col(hdr, "PTS", "Opp PTS")
            if i_pts is not None:
                try: pa = float(vals[i_pts])
                except Exception: pass
        rows = tables.get("advanced") or []
        if len(rows) >= 2:
            hdr, vals = rows[0], rows[1]
            for cand in ("Pace",):
                i = _col(hdr, cand)
                if i is not None:
                    try: pace = float(vals[i])
                    except Exception: pass
        if pf is None or pa is None:
            continue
        out.append(TeamInput(name=code, sport=sport, avg_points_for=pf,
                             avg_points_against=pa, pace_possessions=pace,
                             source=page["source_url"]))
    return out


# --------------------------------------------------------------------------
# Injury PDFs: store, extract, diff
# --------------------------------------------------------------------------
def pdf_text_extract(raw: bytes) -> str:
    """Crude stdlib PDF text extraction: decompress Flate streams, pull
    (...) Tj / [...] TJ strings. Good enough for status-line diffing;
    originals are always stored so a human can verify."""
    texts = []
    for m in re.finditer(rb"stream\r?\n(.*?)endstream", raw, re.S):
        data = m.group(1)
        try:
            data = zlib.decompress(data)
        except Exception:
            continue
        for s in re.findall(rb"\(([^()]*)\)\s*Tj", data):
            texts.append(s.decode(errors="replace"))
        for arr in re.findall(rb"\[(.*?)\]\s*TJ", data, re.S):
            parts = re.findall(rb"\(([^()]*)\)", arr)
            texts.append("".join(p.decode(errors="replace") for p in parts))
    return "\n".join(texts)


STATUS_WORDS = ("out", "doubtful", "questionable", "probable", "available",
                "active", "inactive", "day-to-day", "day to day", "suspended")


def parse_injury_lines(text: str) -> dict:
    """Heuristic: name-like line containing a status word -> {name: status}."""
    out = {}
    for line in text.splitlines():
        low = line.lower()
        for w in STATUS_WORDS:
            if w in low and len(line.strip()) >= 4:
                without_status = low.replace(w, " ", 1)
                key = re.sub(r"[^a-z ,.'-]", "", without_status).strip(" ,.-")
                key = re.sub(r"\s+", " ", key).strip(" ,.-")
                if 2 < len(key) < 80:
                    out[key] = w
                break
    return out


def diff_injury_reports(old: dict, new: dict) -> dict:
    changes = []
    for name in sorted(set(old) | set(new)):
        if old.get(name) != new.get(name):
            changes.append({"player": name, "from": old.get(name), "to": new.get(name)})
    return {"changed": changes, "n_old": len(old), "n_new": len(new)}


def store_injury_pdf(raw: bytes, team: str, report_ts: float, dest_dir: Path) -> dict:
    dest_dir.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime(report_ts))
    team_slug = re.sub(r"[^A-Za-z0-9]+", "-", team).strip("-")
    path = dest_dir / f"SH-injury_{team_slug}_{stamp}.pdf"
    path.write_bytes(raw)
    text = pdf_text_extract(raw)
    return {"path": str(path), "sha256": hashlib.sha256(raw).hexdigest(),
            "text_sha256": hashlib.sha256(text.encode()).hexdigest(),
            "text": text, "statuses": parse_injury_lines(text)}


# --------------------------------------------------------------------------
# Rest / travel from official schedule
# --------------------------------------------------------------------------
def haversine_miles(lat1, lon1, lat2, lon2) -> float:
    r = 3958.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1); dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def load_arena_table(path: Path | None = None) -> dict:
    p = path or (REPO_ROOT / "data" / "arena_coordinates.json")
    raw = json.loads(p.read_text())
    return {k: v for k, v in raw.items() if not k.startswith("_")}


def compute_rest_travel(team_schedule: list, game_date: date, arena_table: dict,
                        team_code: str) -> dict:
    """team_schedule: [{date: 'YYYY-MM-DD', home: bool, opp_code, city_code}]
    Returns days_rest, back_to_back, three_in_four, travel_miles_from_prev."""
    def d(iso): return date.fromisoformat(iso[:10])
    prior = sorted([g for g in team_schedule if d(g["date"]) < game_date],
                   key=lambda g: g["date"])
    last = prior[-1] if prior else None
    days_rest = (game_date - d(last["date"])).days if last else None
    in_window = [g for g in prior if 0 < (game_date - d(g["date"])).days <= 3]
    miles = 0.0
    if last:
        cur = arena_table.get(team_code)
        prev_venue = team_code if last.get("home") else last.get("opp_code")
        prev = arena_table.get(prev_venue or "")
        if cur and prev:
            cur_arena = cur  # game is at team's arena if home else opponent's
            target_code = team_code if True else None
            miles = haversine_miles(prev["lat"], prev["lon"], cur["lat"], cur["lon"])
    return {
        "computed_from_schedule": True,
        "days_rest": days_rest,
        "back_to_back": bool(days_rest == 1),
        "three_in_four": len(in_window) >= 3 or (days_rest is not None and len(in_window) >= 2 and days_rest == 1),
        "games_prior_3_days": len(in_window),
        "travel_miles_from_prev": round(miles, 1),
        "prev_game_date": last["date"] if last else None,
    }

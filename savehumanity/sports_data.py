# file-uid: c6248aa74871e65b (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Official-source data adapters with a provenance envelope on EVERYTHING.

Provenance: {source_url, retrieved_at, sha256, http_status, source_class}.
source_class values: OFFICIAL (league/NBA CDN/NWS), EXCHANGE (Kalshi demo),
UNOFFICIAL_FLAGGED (ESPN public JSON — useful, not official, never used alone
for settlement), BUNDLED_SAMPLE (offline fixture, NOT real data).

Adapters (live fetches run in GitHub Actions where the network works; the
sandbox here can only reach github/pypi, so local runs use fixtures/mocks):
  * NBA schedule: https://cdn.nba.com/static/json/staticData/scheduleLeagueV2.json
  * NBA injury reports: landing https://www.nba.com/players/injury-report ;
    PDFs at https://ak-static.cms.nba.com/referee/injury/Injury-Report_YYYY-MM-DD_HH_MMAM.pdf
    (pattern verified 2026-12-25). Every PDF is stored with its revision time
    and retrieval time; consecutive reports are diffed for status changes.
  * Official finals: one row per game {date, teams, final score, quarter
    scores}; settlement refuses rows that are not verified finals.
  * Team stats (traditional / opponent / advanced): NBA stats endpoints must
    ALL be fetched for a slate before the freshness gate can pass
    (stats.nba.com requires browser-like headers; endpoint URLs are
    documented constants below and failures degrade to UNKNOWN, never invented).
  * ESPN scoreboard endpoint is UNOFFICIAL_FLAGGED and used only as a
    cross-check / schedule convenience, never as sole settlement source.
"""
from __future__ import annotations

import hashlib
import json
import re
import urllib.error
import urllib.request
from pathlib import Path

from .utils import now_iso, sha256_hex, uid_for_content

NBA_SCHEDULE_URL = "https://cdn.nba.com/static/json/staticData/scheduleLeagueV2.json"
NBA_INJURY_LANDING = "https://www.nba.com/players/injury-report"
NBA_INJURY_PDF = "https://ak-static.cms.nba.com/referee/injury/Injury-Report_{date}_{time}.pdf"
NBA_TEAM_STATS = {
    # stats.nba.com league team dashboards; fetched with UA/Referer headers in Actions.
    "traditional": "https://stats.nba.com/stats/leaguedashteamstats?Season={season}&SeasonType=Regular%20Season&MeasureType=Base&PerMode=Per100Possessions",
    "opponent": "https://stats.nba.com/stats/leaguedashteamstats?Season={season}&SeasonType=Regular%20Season&MeasureType=Opponent&PerMode=Per100Possessions",
    "advanced": "https://stats.nba.com/stats/leaguedashteamstats?Season={season}&SeasonType=Regular%20Season&MeasureType=Advanced&PerMode=Per100Possessions",
}
ESPN_SCOREBOARDS = {  # UNOFFICIAL_FLAGGED convenience endpoints
    "NBA": "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard",
    "NFL": "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard",
    "NCAAF": "https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard",
    "NCAAM": "https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard",
    "NBAW": "https://site.api.espn.com/apis/site/v2/sports/basketball/wnba/scoreboard",
}
_BROWSER_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Referer": "https://www.nba.com/",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Origin": "https://www.nba.com",
    "x-nba-stats-origin": "stats",
    "x-nba-stats-token": "true",
}


def envelope(source_url: str, source_class: str, body: bytes, status: int) -> dict:
    return {
        "source_url": source_url, "source_class": source_class,
        "retrieved_at": now_iso(), "sha256": sha256_hex(body), "http_status": status,
        "bytes": len(body),
    }


def fetch_bytes(url: str, timeout: int = 30, headers: dict | None = None) -> tuple[bytes, int]:
    req = urllib.request.Request(url, headers=headers or _BROWSER_HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read(), resp.status


def fetch_json(url: str, source_class: str = "OFFICIAL", timeout: int = 30,
               headers: dict | None = None) -> tuple[object, dict]:
    body, status = fetch_bytes(url, timeout=timeout, headers=headers)
    return json.loads(body.decode("utf-8")), envelope(url, source_class, body, status)


def fetch_json_retry(url: str, source_class: str = "OFFICIAL", timeout: int = 75,
                     attempts: int = 2) -> tuple[object, dict]:
    """stats.nba.com is slow/blocky from datacenter IPs (observed timeouts on
    GitHub runners, 2026-12-25). Retry once with a long timeout before failing."""
    last = None
    for _ in range(attempts):
        try:
            return fetch_json(url, source_class, timeout=timeout)
        except Exception as e:  # noqa: BLE001
            last = e
    raise last


def injury_pdf_url(date_yyyymmdd: str, hh_mm_ampm: str) -> str:
    """e.g. injury_pdf_url('2026-12-25','08_00AM') -> verified NBA CDN pattern."""
    return NBA_INJURY_PDF.format(date=date_yyyymmdd, time=hh_mm_ampm)


def store_injury_pdf(pdf_bytes: bytes, *, revision_label: str, directory: str | Path) -> dict:
    """Store every injury PDF with revision time + retrieval time (provenance)."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    uid = uid_for_content(pdf_bytes)
    retrieved = now_iso()
    fname = f"injury-report.{revision_label}.{uid}.pdf"
    path = directory / fname
    if not path.exists():
        path.write_bytes(pdf_bytes)
    meta = {
        "file": fname, "revision_label": revision_label,
        "revision_time_source": "filename timestamp in NBA PDF (ET), as published",
        "retrieved_at": retrieved, "sha256": sha256_hex(pdf_bytes),
        "source_url": NBA_INJURY_LANDING, "source_class": "OFFICIAL",
        "size_bytes": len(pdf_bytes),
    }
    (directory / f"injury-report.{revision_label}.{uid}.meta.json").write_text(
        json.dumps(meta, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    meta["_text_extracted"] = extract_pdf_text(pdf_bytes)
    return meta


def extract_pdf_text(pdf_bytes: bytes) -> str:
    """Best-effort text extraction: pypdf if installed, else raw-string scan.
    Injury diffing degrades gracefully (hash-level) when no extractor exists."""
    try:
        import io
        from pypdf import PdfReader  # optional dependency
        reader = PdfReader(io.BytesIO(pdf_bytes))
        return "\n".join((p.extract_text() or "") for p in reader.pages)
    except Exception:
        try:
            txt = pdf_bytes.decode("latin-1", errors="ignore")
            # PDF text streams are usually compressed; this only helps uncompressed PDFs.
            chunks = re.findall(r"\(([^()]*)\)\s*Tj", txt)
            return "\n".join(chunks)
        except Exception:
            return ""


_STATUS_WORDS = ("Out", "Doubtful", "Questionable", "Probable", "Available")


def parse_injury_statuses(text: str) -> dict[str, str]:
    """Parse 'Player Name | Out | ...' style lines into {player: status}.
    Conservative: only matches a status word immediately after a player-ish token."""
    out: dict[str, str] = {}
    if not text:
        return out
    for line in text.splitlines():
        for s in _STATUS_WORDS:
            m = re.search(r"([A-Z][A-Za-zÀ-ÿ.'-]+(?:\s|,)[A-Za-zÀ-ÿ.'-]+(?:\s[A-Za-zÀ-ÿ.'-]+)?)\s*(?:\||\s)\s*(" + s + r")\b(?:\s|\||$)", line)
            if m:
                out[m.group(1).strip().strip(",")] = m.group(2)
                break
    return out


def diff_injury_reports(prev: dict[str, str], curr: dict[str, str]) -> list[dict]:
    changes = []
    for player in sorted(set(prev) | set(curr)):
        a, b = prev.get(player), curr.get(player)
        if a != b:
            changes.append({"player": player, "from_status": a, "to_status": b,
                            "kind": ("NEW" if a is None else "REMOVED" if b is None else "STATUS_CHANGED")})
    return changes


def validate_official_final(row: dict) -> tuple[bool, list[str]]:
    """One row per game: date, teams, final score, quarter scores — all required,
    game must be FINAL. Settlement refuses anything else."""
    problems = []
    for k in ("date", "home_team", "away_team", "home_score", "away_score",
              "home_quarter_scores", "away_quarter_scores", "status"):
        if k not in row:
            problems.append(f"missing {k}")
    if row.get("status") != "FINAL":
        problems.append(f"status={row.get('status')!r} is not FINAL")
    for side in ("home", "away"):
        qs = row.get(f"{side}_quarter_scores") or []
        total = row.get(f"{side}_score")
        if qs and total is not None and sum(qs) != total:
            # overtime periods are included in the list, so sums must match exactly
            problems.append(f"{side} quarter scores {qs} sum != final {total}")
    return (not problems), problems


def parse_nba_schedule(payload: dict) -> list[dict]:
    """Normalize cdn scheduleLeagueV2 payload into game rows (best effort, tolerant)."""
    games = []
    try:
        league_sched = payload.get("leagueSchedule", {})
        for g in league_sched.get("gameDates", []):
            for game in g.get("games", []):
                games.append({
                    "game_id": game.get("gameId"),
                    "date": str(g.get("gameDate", ""))[:10],
                    "home_team": ((game.get("homeTeam") or {}).get("teamName")),
                    "away_team": ((game.get("awayTeam") or {}).get("teamName")),
                })
    except Exception:
        pass
    return [g for g in games if g["date"] and g["home_team"]]


NBA_STANDINGS_URL = ("https://stats.nba.com/stats/leaguestandingsv3?Season={season}"
                     "&SeasonType=Regular%20Season&LeagueID=00")
NBA_PLAYER_STATS_URL = ("https://stats.nba.com/stats/leaguedashplayerstats?Season={season}"
                        "&SeasonType=Regular%20Season&MeasureType=Base&PerMode=PerGame")
NBA_SCOREBOARD_URL = ("https://stats.nba.com/stats/scoreboardV3?GameDate={mm_dd_yyyy}"
                      "&LeagueID=00&DayOffset=0")


def parse_stats_result(payload: dict, result_index: int = 0) -> list[dict]:
    """stats.nba.com payload -> list of row dicts (headers + rowSet zip). Tolerant."""
    try:
        rs = (payload.get("resultSets") or [None] * (result_index + 1))[result_index]
        headers, rows = rs.get("headers", []), rs.get("rowSet", [])
        return [dict(zip(headers, row)) for row in rows]
    except Exception:
        return []


def team_code_map(csv_path: str | Path) -> dict[str, str]:
    import csv as _csv
    out = {}
    try:
        with open(csv_path, newline="", encoding="utf-8") as f:
            for row in _csv.DictReader(f):
                out[row["team_name"].strip().lower()] = row["team_code"]
                out[row["team_code"].lower()] = row["team_code"]
    except Exception:
        pass
    return out


def team_code_from_name(name: str, code_map: dict[str, str]) -> str | None:
    if not name:
        return None
    key = name.strip().lower()
    if key in code_map:
        return code_map[key]
    # e.g. "Los Angeles Clippers" vs csv "LA Clippers": try last-word + city variants
    for variant in (key.replace("los angeles", "la"), key.replace("la ", "los angeles ")):
        if variant in code_map:
            return code_map[variant]
    return code_map.get(key.split()[-1]) if " " in key else None


def _stats_rows(payload: dict) -> list[dict]:
    return parse_stats_result(payload, 0)


def ratings_from_stat_cuts(traditional: list[dict], opponent: list[dict],
                           advanced: list[dict], code_map: dict[str, str]) -> dict:
    """Build per-team ratings from the three cuts. Advanced OFF/DEF_RATING/PACE
    preferred; fallbacks are traditional PTS (per-100) and opponent PTS allowed.
    Returns {code: {off_rating, def_rating, pace, games_played?}} — only teams
    present in at least the advanced cut OR both traditional+opponent."""
    def by_code(rows, value_keys):
        out = {}
        for r in rows:
            code = team_code_from_name(str(r.get("TEAM_NAME") or r.get("TeamName") or ""), code_map)
            if not code:
                # row may already carry TEAM_ABBREVIATION / TEAM_CODE-like fields
                code = r.get("TEAM_ABBREVIATION") or r.get("TEAM_CODE")
            if not code:
                continue
            vals = {}
            for k in value_keys:
                if r.get(k) is not None:
                    try:
                        vals[k] = float(r[k])
                    except (TypeError, ValueError):
                        pass
            out[code] = vals
        return out

    trad = by_code(traditional, ["PTS", "GP"])
    opp = by_code(opponent, ["PTS", "GP"])
    adv = by_code(advanced, ["OFF_RATING", "DEF_RATING", "PACE", "GP"])
    ratings = {}
    for code in set(trad) | set(opp) | set(adv):
        off = adv.get(code, {}).get("OFF_RATING") or trad.get(code, {}).get("PTS")
        dfn = adv.get(code, {}).get("DEF_RATING") or opp.get(code, {}).get("PTS")
        if off is None or dfn is None:
            continue
        gp = adv.get(code, {}).get("GP") or trad.get(code, {}).get("GP") or opp.get(code, {}).get("GP") or 0
        ratings[code] = {"off_rating": float(off), "def_rating": float(dfn),
                         "pace": float(adv.get(code, {}).get("PACE") or 100.0),
                         "games_played": int(gp)}
    return ratings


def fetch_team_stats_all(season: str, code_map_path: str | Path,
                         fetcher=None) -> tuple[dict, dict]:
    """Fetch ALL THREE official cuts. completeness requires all 3 fetched."""
    if fetcher is None:
        fetcher = lambda url, sc="OFFICIAL", **kw: fetch_json_retry(url, sc, timeout=45, attempts=1)  # noqa: E731
    cuts, provs = {}, {}
    for name, template in NBA_TEAM_STATS.items():
        url = template.format(season=season)
        payload, prov = fetcher(url, "OFFICIAL")
        cuts[name] = _stats_rows(payload)
        provs[name] = prov
    code_map = team_code_map(code_map_path)
    ratings = ratings_from_stat_cuts(cuts.get("traditional", []), cuts.get("opponent", []),
                                     cuts.get("advanced", []), code_map)
    meta = {"cuts_fetched": sorted(cuts.keys()),
            "complete": set(cuts) == {"traditional", "opponent", "advanced"},
            "teams_with_ratings": len(ratings), "provenance": provs}
    return ratings, meta


def fetch_standings(season: str, code_map_path: str | Path, fetcher=None) -> tuple[dict, dict]:
    if fetcher is None:
        fetcher = lambda url, sc="OFFICIAL", **kw: fetch_json_retry(url, sc, timeout=45, attempts=1)  # noqa: E731
    payload, prov = fetcher(NBA_STANDINGS_URL.format(season=season), "OFFICIAL")
    code_map = team_code_map(code_map_path)
    out = {}
    for r in parse_stats_result(payload, 0):
        code = team_code_from_name(str(r.get("TEAM_NAME") or r.get("TeamName") or ""), code_map) \
            or r.get("TEAM_ABBREVIATION")
        if not code:
            continue
        try:
            w, l = int(r.get("W") or 0), int(r.get("L") or 0)
        except (TypeError, ValueError):
            continue
        out[code] = {"wins": w, "losses": l, "games_played": w + l}
    return out, prov


def parse_injury_rows(text: str) -> list[dict]:
    """Parse injury-report text into [{player, team, status, reason}] (tolerant).

    NBA PDF text groups rows under team headings; we track the last seen full
    team-name line as context. Falls back to team=None when unsure.
    """
    rows = []
    if not text:
        return rows
    current_team = None
    team_re = re.compile(r"^([A-Z][A-Za-z. ]+?(?:Hawks|Celtics|Nets|Hornets|Bulls|Cavaliers|Mavericks|Nuggets|Pistons|Warriors|Rockets|Pacers|Clippers|Lakers|Grizzlies|Heat|Bucks|Timberwolves|Pelicans|Knicks|Thunder|Magic|76ers|Suns|Trail Blazers|Kings|Spurs|Raptors|Jazz|Wizards))$")
    for line in text.splitlines():
        s = line.strip()
        m = team_re.match(s)
        if m:
            current_team = m.group(1)
            continue
        for status in _STATUS_WORDS:
            mm = re.search(r"([A-Z][A-Za-zÀ-ÿ.'-]+(?:\s|,)\s*[A-Za-zÀ-ÿ.'-]+(?:\s[A-Za-zÀ-ÿ.'-]+)?)\s*(?:\||\s)\s*(" + status + r")\b(.*)$", line)
            if mm:
                rows.append({"player": mm.group(1).strip().strip(","),
                             "team": current_team, "status": mm.group(2),
                             "reason": (mm.group(3) or "").strip(" |")})
                break
    return rows


def parse_official_finals_scoreboard(payload: dict) -> list[dict]:
    """Parse stats.nba.com scoreboardV3 (gameHeader + lineScore) into validated
    official-final rows. Only GAME_STATUS_TEXT == 'Final' rows are emitted."""
    headers = parse_stats_result(payload, 0)
    try:
        line_rs = (payload.get("resultSets") or [])[1]
        line_headers, line_rows = line_rs.get("headers", []), line_rs.get("rowSet", [])
        lines = [dict(zip(line_headers, r)) for r in line_rows]
    except Exception:
        lines = []
    by_game: dict[str, list[dict]] = {}
    for ln in lines:
        by_game.setdefault(str(ln.get("GAME_ID")), []).append(ln)
    out = []
    for g in headers:
        if str(g.get("GAME_STATUS_TEXT", "")).strip().lower() != "final":
            continue
        gid = str(g.get("GAME_ID"))
        team_lines = by_game.get(gid, [])
        home = next((x for x in team_lines if x.get("TEAM_CODE") == g.get("HOME_TEAM_CODE")), None)
        away = next((x for x in team_lines if x.get("TEAM_CODE") == g.get("AWAY_TEAM_CODE")), None)
        if not home or not away:
            continue

        def quarters(tl):
            qs = []
            for i in range(1, 5):
                v = tl.get(f"PTS_QTR{i}")
                if v is not None:
                    qs.append(int(v))
            ot = 1
            while tl.get(f"PTS_OT{ot}") is not None:
                qs.append(int(tl[f"PTS_OT{ot}"])); ot += 1
            return qs

        hq, aq = quarters(home), quarters(away)
        hs, as_ = int(home.get("PTS") or sum(hq)), int(away.get("PTS") or sum(aq))
        date_raw = str(g.get("GAME_DATE") or "")[:10]
        hc, ac = g.get("HOME_TEAM_CODE"), g.get("AWAY_TEAM_CODE")
        row = {
            "game_id": gid, "date": date_raw, "league": "NBA",
            "home_team": g.get("HOME_TEAM_NAME") or hc, "away_team": g.get("AWAY_TEAM_NAME") or ac,
            "home_code": hc, "away_code": ac,
            "home_score": hs, "away_score": as_,
            "home_quarter_scores": hq, "away_quarter_scores": aq, "status": "FINAL",
            "event_key": f"NBA|{date_raw}|{ac}@{hc}",
        }
        ok, _ = validate_official_final(row)
        if ok:
            out.append(row)
    return out


# --- ESPN UNOFFICIAL_FLAGGED fallback (works from cloud runners; never settlement truth) ---
ESPN_NBA_STANDINGS_URL = "https://site.api.espn.com/apis/v2/sports/basketball/nba/standings"
# NFL flagged appendix (verified shapes: cors.dev ESPN guide 2026 — site v2
# scoreboard football/nfl; standings under /apis/v2/). Same events/competitions
# shape as NBA; standings stat names (pointsFor/pointsAgainst) are ESPN-common.
ESPN_NFL_STANDINGS_URL = "https://site.api.espn.com/apis/v2/sports/football/nfl/standings"
ESPN_NFL_TEAMS_URL = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/teams"
ESPN_NFL_ROSTER_URL = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/teams/{team_id}/roster"
ESPN_NFL_GAMELOG_URL = "https://site.web.api.espn.com/apis/common/v3/sports/football/nfl/athletes/{athlete_id}/gamelog"
ESPN_NFL_SCOREBOARD_URL = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
ESPN_NFL_INJURIES_URL = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/injuries"  # ~8.7MB payload; fail-soft
ESPN_NFL_SUMMARY_URL = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/summary?event={event_id}"
ESPN_MBB_INJURIES_URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/injuries"
ESPN_WBB_INJURIES_URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/womens-college-basketball/injuries"
ESPN_CFB_INJURIES_URL = "https://site.api.espn.com/apis/site/v2/sports/football/college-football/injuries"
# NCAA appendices (UNOFFICIAL_FLAGGED_ESPN, same pattern as NFL). Kalshi game
# series verified 2026-12-28: KXNCAAMBGAME (men), KXNCAAWBGAME (women),
# KXNCAAFGAME (football). ESPN standings paths mirror the NFL v2 shape and are
# fail-soft if the payload shape differs (diag records it).
ESPN_MBB_SCOREBOARD_URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard"
ESPN_MBB_STANDINGS_URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/standings"
ESPN_WBB_SCOREBOARD_URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/womens-college-basketball/scoreboard"
ESPN_WBB_STANDINGS_URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/womens-college-basketball/standings"
ESPN_CFB_SCOREBOARD_URL = "https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard"
ESPN_CFB_STANDINGS_URL = "https://site.api.espn.com/apis/site/v2/sports/football/college-football/standings"
# Standings path candidates: the v2-shaped paths 404'd live on all three NCAA
# leagues (2026-12-28 cycle); site/v2 is the documented-stable family for
# basketball standings (hoopR). The appendix tries primary then ALT.
ESPN_MBB_STANDINGS_URL_ALT = "https://site.api.espn.com/apis/v2/sports/basketball/mens-college-basketball/standings"
ESPN_WBB_STANDINGS_URL_ALT = "https://site.api.espn.com/apis/v2/sports/basketball/womens-college-basketball/standings"
ESPN_CFB_STANDINGS_URL_ALT = "https://site.api.espn.com/apis/v2/sports/football/college-football/standings"
ESPN_NBA_SCOREBOARD_URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
ESPN_NBA_INJURIES_URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/injuries"


def _espn_stat_value(entry: dict, *names: str):
    for stat in entry.get("stats", []) or []:
        if stat.get("name") in names:
            try:
                return float(stat.get("value"))
            except (TypeError, ValueError, KeyError):
                continue
    return None


def parse_espn_standings(payload: dict) -> dict:
    """ESPN standings (entries nested directly or under standings/groups) ->
    {abbr: {name, wins, losses, games_played, ppg, opp_ppg}}.
    pointsFor/pointsAgainst are season totals when large (>200), else per-game."""
    teams: dict[str, dict] = {}

    def walk(node):
        if not isinstance(node, dict):
            return
        entries = list(node.get("entries", []) or [])
        st = node.get("standings") or {}
        if isinstance(st, dict):
            entries += list(st.get("entries", []) or [])
        for grp in node.get("groups", []) or []:
            if isinstance(grp, dict):
                entries += list(grp.get("entries", []) or [])
                entries += list((grp.get("standings") or {}).get("entries", []) or [])
        for entry in entries:
            team = entry.get("team", {}) or {}
            abbr = team.get("abbreviation") or team.get("shortDisplayName")
            if not abbr:
                continue
            wins = _espn_stat_value(entry, "wins", "winsOverall") or 0.0
            losses = _espn_stat_value(entry, "losses", "lossesOverall") or 0.0
            games = int(wins + losses)
            pf = _espn_stat_value(entry, "pointsFor", "avgPointsFor")
            pa = _espn_stat_value(entry, "pointsAgainst", "avgPointsAgainst")

            def per_game(v):
                if v is None or games == 0:
                    return None
                return round(v / games, 2) if v > 200 else round(v, 2)

            teams[abbr.upper()] = {"name": team.get("displayName"), "wins": int(wins),
                                   "losses": int(losses), "games_played": games,
                                   "ppg": per_game(pf), "opp_ppg": per_game(pa)}
        for child in node.get("children", []) or []:
            walk(child)

    walk(payload or {})
    return teams


def espn_ratings_from_standings(teams: dict) -> dict:
    """Approximate per-100 ratings from ESPN ppg/opp_ppg at pace=100.
    APPROXIMATION, flagged: ESPN does not publish possessions in standings."""
    out = {}
    for abbr, t in teams.items():
        if t.get("ppg") is None or t.get("opp_ppg") is None:
            continue
        out[abbr] = {"off_rating": float(t["ppg"]), "def_rating": float(t["opp_ppg"]),
                     "pace": 100.0, "games_played": int(t.get("games_played") or 0)}
    return out


def parse_espn_scoreboard(payload: dict) -> list[dict]:
    """ESPN scoreboard events -> normalized games (scheduled/final, quarters)."""
    games = []
    for event in (payload or {}).get("events", []) or []:
        comp = (event.get("competitions") or [{}])[0] if event.get("competitions") else {}
        competitors = comp.get("competitors") or []
        if len(competitors) < 2:
            continue
        home = next((c for c in competitors if c.get("homeAway") == "home"), competitors[0])
        away = next((c for c in competitors if c.get("homeAway") == "away"), competitors[1])

        def abbr(c):
            return ((c.get("team") or {}).get("abbreviation") or "").upper()

        def score(c):
            try:
                return int(float(c.get("score")))
            except (TypeError, ValueError):
                return None

        def quarters(c):
            qs = []
            for ln in c.get("linescores") or []:
                try:
                    qs.append(int(float(ln.get("displayValue") or ln.get("value") or 0)))
                except (TypeError, ValueError):
                    pass
            return qs

        def completed():
            st = (comp.get("status") or event.get("status") or {}).get("type") or {}
            return bool(st.get("completed"))

        games.append({
            "game_id": f"ESPN-{event.get('id')}", "date": str(event.get("date") or "")[:10],
            "tip_utc": event.get("date"), "final": completed(),
            "home_code": abbr(home), "away_code": abbr(away),
            "home_name": (home.get("team") or {}).get("displayName"),
            "away_name": (away.get("team") or {}).get("displayName"),
            "home_score": score(home), "away_score": score(away),
            "home_quarter_scores": quarters(home), "away_quarter_scores": quarters(away),
        })
    return games


def espn_games_to_schedule_payload(games: list[dict]) -> dict:
    """Transform ESPN games into the scheduleLeagueV2 shape build_live_slate consumes.
    Scheduled (non-final) games only; gameStatus=1."""
    by_date: dict[str, list[dict]] = {}
    for g in games:
        if g.get("final"):
            continue
        by_date.setdefault(g["date"], []).append({
            "gameId": g["game_id"], "gameStatus": 1, "gameDateTimeUTC": g.get("tip_utc"),
            "homeTeam": {"teamTricode": g["home_code"], "teamName": g["home_name"]},
            "awayTeam": {"teamTricode": g["away_code"], "teamName": g["away_name"]},
        })
    return {"leagueSchedule": {"gameDates": [
        {"gameDate": d, "games": gs} for d, gs in sorted(by_date.items())]}}


def espn_finals_to_rows(games: list[dict], league: str = "NBA") -> list[dict]:
    """Final ESPN games -> historical-result rows (pinning/luck only; NOT settlement).

    `league` labels the row + event_key prefix so the same builder serves the
    NBA fallback history and the multi-league flagged finals feed."""
    out = []
    for g in games:
        if not g.get("final") or g.get("home_score") is None or g.get("away_score") is None:
            continue
        row = {"game_id": g["game_id"], "date": g["date"], "league": league,
               "home_team": g["home_name"] or g["home_code"], "away_team": g["away_name"] or g["away_code"],
               "home_code": g["home_code"], "away_code": g["away_code"],
               "home_score": g["home_score"], "away_score": g["away_score"],
               "home_quarter_scores": g["home_quarter_scores"], "away_quarter_scores": g["away_quarter_scores"],
               "status": "FINAL",
               "event_key": f"{league}|{g['date']}|{g['away_code']}@{g['home_code']}"}
        ok, _ = validate_official_final(row)
        if ok:
            out.append(row)
    return out


def parse_espn_injuries(payload: dict) -> list[dict]:
    """ESPN injuries payload -> rows {player, team, status, reason}.
    Status vocabulary mapped conservatively to the system's statuses."""
    rows = []
    for team_block in (payload or {}).get("injuries", []) or []:
        team = team_block.get("team") or {}
        team_name = team.get("displayName") or team.get("abbreviation")
        for inj in team_block.get("injuries", []) or []:
            athlete = inj.get("athlete") or {}
            raw = str(inj.get("status") or "").strip()
            low = raw.lower()
            if "out" in low:
                status = "Out"
            elif "probable" in low:
                status = "Probable"
            elif "questionable" in low or "day-to-day" in low or "day to day" in low:
                status = "Questionable"
            elif "doubtful" in low:
                status = "Doubtful"
            else:
                status = raw or "Questionable"
            rows.append({"player": athlete.get("displayName") or athlete.get("shortName"),
                         "team": team_name, "status": status,
                         "reason": inj.get("type") or inj.get("details") or ""})
    return [r for r in rows if r["player"]]


NBA_CDN_SCOREBOARD_URL = "https://cdn.nba.com/static/json/liveData/scoreboard/todaysScoreboard_00.json"

# Kalshi NBA player-prop series (verified vs Kalshi public API recon 2026-11-22,
# peetah-138/nfl-combo-planner#323, and Hit Analytics 2026-27 guide): one series
# per stat, one event per game, one market per player per ladder strike ("X+").
# Ticker shape: SERIES-YYMMMDD<AWAY><HOME>-<TEAM><PLAYERCODE><JERSEY>-<STRIKE>
# (YY first: recon snapshot 2026-11-22 shows tickers like -26NOV22...)
# e.g. KXNBAPTS-26NOV22DETATL-DETDJENKINS24-20 (20+ points; floor_strike 19.5).
NBA_PROP_SERIES = ("KXNBAPTS", "KXNBAREB", "KXNBAAST", "KXNBA3PT",
                   "KXNBAPRA", "KXNBASTL", "KXNBABLK")
_PROP_STAT = {"PTS": "points", "REB": "rebounds", "AST": "assists", "3PT": "threes",
              "PRA": "points+rebounds+assists", "PR": "points+rebounds",
              "PA": "points+assists", "RA": "rebounds+assists",
              "STL": "steals", "BLK": "blocks",
              "PASSYDS": "passing yards", "RSHYDS": "rushing yards", "RECYDS": "receiving yards",
              "REC": "receptions", "RSHATT": "carries", "PASSTDS": "passing touchdowns",
              "PASSCOMP": "completions"}
# Kalshi NFL prop series (verified vs public recon/scanners, Nov 2026)
NFL_PROP_SERIES = ("KXNFLPASSYDS", "KXNFLRSHYDS", "KXNFLRECYDS", "KXNFLREC",
                   "KXNFLRSHATT", "KXNFLPASSTDS", "KXNFLPASSCOMP")
_PROP_TICKER_RE = re.compile(
    r"^(KXN(BA|FL)[A-Z0-9]+)-(\d{2})([A-Z]{3})(\d{2})([A-Z]{4,6})-([A-Z]+?)(\d*)-(\d+(?:\.\d+)?)$")
# Team-code dialect union (NBA tricodes + NFL abbreviations incl. Kalshi's JAC
# spelling; ESPN uses JAX). Splits are validated against this set because NFL
# codes may be 2 letters (TB/KC/SF...) — a fixed 3+3 split misparses them.
_TEAM_CODES = set(
    "ATL BOS BKN CHA CHI CLE DAL DEN DET GSW HOU IND LAC LAL MEM MIA MIL MIN NOP NYK OKC ORL PHI PHX POR SAC SAS TOR UTAH WAS".split())
_TEAM_CODES.update(
    "ARI ATL BAL BUF CAR CHI CIN CLE DAL DEN DET GB HOU IND JAX JAC KC LAC LAR LV MIA MIN NE NO NYG NYJ PHI PIT SEA SF TB TEN WAS".split())
_NFL_CODE_ALIASES = {"JAC": "JAX"}  # Kalshi spelling -> ESPN spelling (observed on-runner 2026-12-26)


def _split_team_pair(seg: str):
    for a_len, h_len in ((3, 3), (2, 3), (3, 2), (2, 2)):
        if len(seg) == a_len + h_len and seg[:a_len] in _TEAM_CODES and seg[a_len:] in _TEAM_CODES:
            return seg[:a_len], seg[a_len:]
    n = len(seg)
    if n == 6:
        return seg[:3], seg[3:]
    if n == 5:
        return seg[:2], seg[2:]
    if n == 4:
        return seg[:2], seg[2:]
    return None, None


def _split_team_player(seg: str):
    for t_len in (3, 2):
        if len(seg) > t_len and seg[:t_len] in _TEAM_CODES:
            return seg[:t_len], seg[t_len:]
    return (seg[:3], seg[3:]) if len(seg) > 3 else (seg, "")
_MONTHS = {"JAN": 1, "FEB": 2, "MAR": 3, "APR": 4, "MAY": 5, "JUN": 6,
           "JUL": 7, "AUG": 8, "SEP": 9, "OCT": 10, "NOV": 11, "DEC": 12}


def parse_prop_ticker(ticker: str) -> dict | None:
    """Parse a Kalshi NBA player-prop ticker into its components (None if shape differs)."""
    if not ticker:
        return None
    m = _PROP_TICKER_RE.match(ticker.strip().upper())
    if not m or m.group(4) not in _MONTHS:
        return None
    series, league_code, yy, mon, dd, event_seg, player_seg, jersey, strike = m.groups()
    league = "NBA" if league_code == "BA" else "NFL"
    away, home = _split_team_pair(event_seg)
    if away is None:
        return None
    team, player = _split_team_player(player_seg)
    if league == "NFL":  # normalize Kalshi spellings to ESPN slate codes
        away = _NFL_CODE_ALIASES.get(away, away)
        home = _NFL_CODE_ALIASES.get(home, home)
        team = _NFL_CODE_ALIASES.get(team, team)
    suffix = series[len("KXN" + league_code):]
    protected = suffix.endswith("PROT")
    if protected:
        suffix = suffix[:-len("PROT")]
    return {"ticker": ticker, "series": series, "league": league,
            "protected": protected, "stat": _PROP_STAT.get(suffix, suffix.lower()),
            "date": f"20{yy}-{_MONTHS[mon]:02d}-{int(dd):02d}",
            "away_code": away, "home_code": home, "team": team,
            "player_code": player, "jersey": int(jersey) if jersey else None,
            "strike": float(strike), "floor_strike": float(strike) - 0.5}


def parse_prop_market(market: dict) -> dict | None:
    """Kalshi prop market dict -> normalized listing entry (unpriced: no model here).

    Prefers API fields (floor_strike) when present; falls back to ticker parsing."""
    if not isinstance(market, dict):
        return None
    parsed = parse_prop_ticker(market.get("ticker") or "")
    if parsed is None:
        return None
    out = dict(parsed)
    for key in ("floor_strike",):
        v = market.get(key)
        if isinstance(v, (int, float)):
            out[key] = float(v)
    stype = market.get("strike_type")
    if isinstance(stype, str) and stype:
        out["strike_type"] = stype
    price = None
    for k in ("yes_bid_dollars", "last_price_dollars"):
        if market.get(k) is not None:
            try:
                price = float(market[k])
                break
            except (TypeError, ValueError):
                pass
    out["yes_price_usd"] = price
    out["subtitle"] = market.get("subtitle") or market.get("yes_sub_title") or ""
    out["title"] = market.get("title") or market.get("yes_sub_title") or ""
    out["event_ticker"] = market.get("event_ticker") or ""
    return out


# --- ESPN per-player inputs (UNOFFICIAL_FLAGGED_ESPN; same class as standings) ---
# Gamelog shape (verified vs public recon of ESPN common/v3, 2026-11):
#   GET https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/{id}/gamelog
#   -> {names: [...stat columns...], events: {eventId: {gameDate, opponent, atVs, gameResult}},
#       seasonTypes: [{categories: [{events: [{eventId, stats: [...aligned with names...]}]}]}]}
ESPN_TEAMS_URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams"
ESPN_ROSTER_URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/{team_id}/roster"
ESPN_GAMELOG_URL = "https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/{athlete_id}/gamelog"
ESPN_SUMMARY_URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event={event_id}"

_LABEL_TO_NAME = {"MIN": "minutes", "REB": "totalRebounds", "AST": "assists", "PTS": "points",
                  "STL": "steals", "BLK": "blocks", "3PT": "threePointFieldGoalsMade-threePointFieldGoalsAttempted"}


def _num(v) -> float | None:
    """Defensive numeric parse: '4-9' combined -> 4.0 (made part); '34:12' minutes -> 34.2."""
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip()
    if not s:
        return None
    if ":" in s:  # minutes as MM:SS
        try:
            mm, ss = s.split(":", 1)
            return float(mm) + float(ss) / 60.0
        except ValueError:
            return None
    if "-" in s:  # made-attempted combined column
        s = s.split("-", 1)[0]
    try:
        return float(s)
    except ValueError:
        return None


def parse_espn_team_ids(payload: dict) -> dict[str, str]:
    """ESPN teams payload -> {ABBR: team_id} (defensive walk; ids as strings)."""
    out: dict[str, str] = {}

    def walk(node):
        if isinstance(node, dict):
            team = node.get("team")
            if isinstance(team, dict) and team.get("id") and team.get("abbreviation"):
                out[str(team["abbreviation"]).upper()] = str(team["id"])
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(payload or {})
    return out


def _collect_athlete_dicts(node, out: list, depth: int = 0) -> None:
    """Fallback roster walker: any dict that looks like an athlete record.

    ESPN's NFL roster payload nests players differently from NBA (no plain
    'athletes' list at a shallow level); collect dicts carrying an id plus a
    display name (directly or under an 'athlete' wrapper) at any depth."""
    if depth > 8 or not isinstance(node, (dict, list)):
        return
    if isinstance(node, list):
        for v in node:
            _collect_athlete_dicts(v, out, depth + 1)
        return
    cand = node.get("athlete") if isinstance(node.get("athlete"), dict) else node
    if cand.get("id") and (cand.get("displayName") or cand.get("fullName")):
        out.append(cand)
        return
    for v in node.values():
        _collect_athlete_dicts(v, out, depth + 1)


def parse_espn_roster(payload: dict) -> list[dict]:
    """ESPN roster payload -> [{id, name, jersey}] from any nested 'athletes' list."""
    found: list = []

    def walk(node, depth=0):
        if depth > 6:
            return
        if isinstance(node, dict):
            athletes = node.get("athletes")
            if isinstance(athletes, list) and athletes and isinstance(athletes[0], dict) and (
                    "displayName" in athletes[0] or "fullName" in athletes[0] or "id" in athletes[0]):
                found.extend(athletes)
            for v in node.values():
                walk(v, depth + 1)
        elif isinstance(node, list):
            for v in node:
                walk(v, depth + 1)

    walk(payload or {})
    if not found:
        _collect_athlete_dicts(payload or {}, found)  # NFL roster shape fallback (see helper)
    out = []
    _seen_ids = set()
    for a in found:
        if isinstance(a.get("athlete"), dict):  # roster entries may wrap the athlete
            a = {**a["athlete"], **{k: v for k, v in a.items() if k != "athlete"}}
        if str(a.get("id") or "") in _seen_ids:
            continue
        _seen_ids.add(str(a.get("id") or ""))
        name = a.get("displayName") or a.get("fullName") or a.get("name") or ""
        jersey = a.get("jersey")
        out.append({"id": str(a.get("id") or ""), "name": str(name),
                    "jersey": int(jersey) if str(jersey).isdigit() else None})
    return [r for r in out if r["id"] and r["name"]]


def parse_espn_gamelog(payload: dict) -> list[dict]:
    """ESPN common/v3 gamelog -> per-game stat dicts (newest first), joined with event meta."""
    payload = payload or {}
    names = payload.get("names") or [_LABEL_TO_NAME.get(str(x).upper(), str(x)) for x in (payload.get("labels") or [])]
    events_meta = payload.get("events") or {}
    rows = []
    for st in payload.get("seasonTypes") or []:
        for cat in (st or {}).get("categories") or []:
            for ev in (cat or {}).get("events") or []:
                stats = ev.get("stats") or []
                d = {names[i]: stats[i] for i in range(min(len(names), len(stats)))}
                meta = events_meta.get(str(ev.get("eventId"))) or {}
                d["_event_id"] = str(ev.get("eventId") or "")
                d["_date"] = str(meta.get("gameDate") or "")[:10]
                rows.append(d)
    rows.sort(key=lambda r: r.get("_date", ""), reverse=True)
    return rows


_STAT_KEYS = {
    "points": ("points", "PTS"),
    "rebounds": ("totalRebounds", "REB"),
    "assists": ("assists", "AST"),
    "threes": ("threePointFieldGoalsMade-threePointFieldGoalsAttempted", "3PT"),
    "steals": ("steals", "STL"),
    "blocks": ("blocks", "BLK"),
    "minutes": ("minutes", "MIN"),
    "passing yards": ("passingYards", "passing yards"),
    "rushing yards": ("rushingYards", "rushing yards"),
    "receiving yards": ("receivingYards", "receiving yards"),
    "receptions": ("receptions",),
    "carries": ("carries", "rushingAttempts", "rushing attempts"),
    "passing touchdowns": ("passingTouchdowns", "passing touchdowns"),
    "completions": ("completions", "passCompletions"),
}


def _stat_series(rows: list[dict], stat: str) -> list[float]:
    """Per-game values for a stat (combo stats like 'points+rebounds' summed)."""
    parts = [p.strip() for p in str(stat).split("+")]
    vals = []
    for r in rows:
        total = 0.0
        ok = True
        for part in parts:
            got = None
            for key in _STAT_KEYS.get(part, (part,)):
                if key in r:
                    got = _num(r[key])
                    if got is not None:
                        break
            if got is None:
                ok = False
                break
            total += got
        if ok:
            vals.append(total)
    return vals


def player_prop_inputs(gamelog_rows: list[dict], stat: str) -> dict | None:
    """Season avg + last-10 values (+ minutes profile) for one stat from gamelog rows."""
    vals = _stat_series(gamelog_rows, stat)
    if len(vals) < 3:
        return None
    mins = _stat_series(gamelog_rows, "minutes")
    season_min = (sum(mins) / len(mins)) if mins else 30.0
    last5_min = (sum(mins[:5]) / len(mins[:5])) if mins else season_min
    return {"season_avg": round(sum(vals) / len(vals), 3),
            "games": len(vals),
            "last10_values": [round(v, 3) for v in vals[:10]],
            "season_minutes": round(season_min, 2),
            "minutes": round(last5_min, 2)}


def parse_espn_boxscore(payload: dict) -> dict[str, dict]:
    """ESPN summary/boxscore payload -> {player displayName: {stat_name: value}}.

    Shape: boxscore.players[].statistics[].{names, athletes[].{athlete, stats[]}}."""
    out: dict[str, dict] = {}
    players = (((payload or {}).get("boxscore") or {}).get("players")) or []

    def visit(block):
        names = block.get("names") or []
        for a in block.get("athletes") or []:
            athlete = a.get("athlete") or {}
            name = athlete.get("displayName") or athlete.get("fullName")
            if not name:
                continue
            stats = a.get("stats") or []
            d = {}
            for i, key in enumerate(names):
                if i < len(stats):
                    v = _num(stats[i])
                    if v is not None:
                        d[str(key)] = v
            if d:
                out[str(name)] = d

    for team_block in players:
        for block in (team_block.get("statistics") or []):
            visit(block)
    return out


def parse_cdn_scoreboard(payload: dict) -> list[dict]:
    """Official CDN todaysScoreboard -> validated FINAL rows (gameStatus==3 only).
    Format verified 2026-12-25: scoreboard.games[] with homeTeam/awayTeam
    {teamTricode, teamCity, teamName, score, periods[{period, score}]}."""
    games = ((payload or {}).get("scoreboard") or {}).get("games", []) or []
    date = str(((payload or {}).get("scoreboard") or {}).get("gameDate") or "")[:10]
    out = []
    for g in games:
        if int(g.get("gameStatus") or 0) != 3:
            continue
        home, away = g.get("homeTeam") or {}, g.get("awayTeam") or {}

        def quarters(t):
            qs = []
            for p in sorted(t.get("periods") or [], key=lambda x: x.get("period", 0)):
                if p.get("score") is not None:
                    qs.append(int(p["score"]))
            return qs

        def tname(t):
            city, name = t.get("teamCity"), t.get("teamName")
            return f"{city} {name}".strip() if city and name else (name or t.get("teamTricode"))

        hc, ac = home.get("teamTricode"), away.get("teamTricode")
        row = {"game_id": str(g.get("gameId")), "date": date, "league": "NBA",
               "home_team": tname(home), "away_team": tname(away),
               "home_code": hc, "away_code": ac,
               "home_score": home.get("score"), "away_score": away.get("score"),
               "home_quarter_scores": quarters(home), "away_quarter_scores": quarters(away),
               "status": "FINAL", "event_key": f"NBA|{date}|{ac}@{hc}"}
        ok, _ = validate_official_final(row)
        if ok:
            out.append(row)
    return out


def bundled_fixture(path: str | Path) -> tuple[dict, dict]:
    body = Path(path).read_bytes()
    data = json.loads(body.decode("utf-8"))
    prov = envelope(f"repository:{path}", "BUNDLED_SAMPLE_NOT_OFFICIAL", body, 200)
    prov["warning"] = ("Bundled sample for offline code-path verification only. "
                       "Values are illustrative, NOT official statistics. Live runs in "
                       "GitHub Actions replace this with fetched official data.")
    return data, prov

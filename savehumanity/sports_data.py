# file-uid: ace2c935412f735a (over content excluding this line; see FILE_IDENTIFIERS.json)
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
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) SaveHumanityResearch/1.0",
    "Referer": "https://www.nba.com/",
    "Accept": "application/json, text/plain, */*",
}


def envelope(source_url: str, source_class: str, body: bytes, status: int) -> dict:
    return {
        "source_url": source_url, "source_class": source_class,
        "retrieved_at": now_iso(), "sha256": sha256_hex(body), "http_status": status,
        "bytes": len(body),
    }


def fetch_bytes(url: str, timeout: int = 25, headers: dict | None = None) -> tuple[bytes, int]:
    req = urllib.request.Request(url, headers=headers or _BROWSER_HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read(), resp.status


def fetch_json(url: str, source_class: str = "OFFICIAL", timeout: int = 25,
               headers: dict | None = None) -> tuple[object, dict]:
    body, status = fetch_bytes(url, timeout=timeout, headers=headers)
    return json.loads(body.decode("utf-8")), envelope(url, source_class, body, status)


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


def bundled_fixture(path: str | Path) -> tuple[dict, dict]:
    body = Path(path).read_bytes()
    data = json.loads(body.decode("utf-8"))
    prov = envelope(f"repository:{path}", "BUNDLED_SAMPLE_NOT_OFFICIAL", body, 200)
    prov["warning"] = ("Bundled sample for offline code-path verification only. "
                       "Values are illustrative, NOT official statistics. Live runs in "
                       "GitHub Actions replace this with fetched official data.")
    return data, prov

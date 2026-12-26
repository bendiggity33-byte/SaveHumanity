"""Probe candidate official NBA CDN (cdn.nba.com) static-JSON endpoints.

Why: stats.nba.com times out from GitHub Actions egress (verified across
sessions sh98297a21/sh0672a977: headers+retries do not help), while
official.nba.com is reachable. cdn.nba.com is a different official NBA
host. NOTHING here is trusted until this probe verifies shape live:
for each candidate URL we record HTTP status, byte size, SHA-256,
content-type, top-level JSON keys, and (for scoreboards) the game count
and first game's keys. Output: data/probe_cdn_nba__sh3cd693a6.json

Session arena/3cd693a6, claim #105.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import urllib.error
import urllib.request
from pathlib import Path

UA = {"User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                     "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"),
      "Accept": "application/json, text/plain, */*"}

# Probe v2 (2026-12-26): v1 got HTTP 403 on every candidate from Actions
# egress. Try full-browser header variants before concluding the CDN is
# bot-walled for datacenter IPs: (B) stats.nba.com-style headers with
# Referer/Origin/x-nba-stats-token, (C) browser Sec-Fetch set.
HEADER_VARIANTS = {
    "B_stats_style": {
        **UA,
        "Accept-Language": "en-US,en;q=0.9",
        "Origin": "https://www.nba.com",
        "Referer": "https://www.nba.com/stats/",
        "x-nba-stats-token": "true",
        "Connection": "keep-alive",
    },
    "C_browser": {
        **UA,
        "Accept": ("text/html,application/xhtml+xml,application/xml;q=0.9,"
                   "image/avif,image/webp,*/*;q=0.8"),
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.nba.com/",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-site",
        "sec-ch-ua": '"Chromium";v="124", "Google Chrome";v="124"',
    },
}

CDN = "https://cdn.nba.com/static/json"


def candidate_urls(today: _dt.date) -> list[tuple[str, str]]:
    """(label, url) candidates. Date formats seen in the wild for the CDN
    scoreboard archive use YYYY-MMDD (e.g. todaysScoreboard_2025-1212);
    the undated todaysScoreboard.json always points at the current slate.
    The probe tries them all and records which actually verify."""
    y = today.strftime("%Y")
    md = today.strftime("%m%d")
    iso = today.isoformat()
    compact = today.strftime("%Y%m%d")
    return [
        ("scoreboard_today_undated", f"{CDN}/liveData/scoreboard/todaysScoreboard.json"),
        ("scoreboard_today_YYYY-MMDD", f"{CDN}/liveData/scoreboard/todaysScoreboard_{y}-{md}.json"),
        ("scoreboard_today_ISO", f"{CDN}/liveData/scoreboard/todaysScoreboard_{iso}.json"),
        ("scoreboard_today_compact", f"{CDN}/liveData/scoreboard/todaysScoreboard_{compact}.json"),
        ("standings_undated", f"{CDN}/liveData/standings/standings.json"),
        ("league_leaders", f"{CDN}/liveData/leagueLeaders/leagueLeaders.json"),
        ("teams_static", f"{CDN}/staticData/teams.json"),
    ]


def summarize(body: bytes, label: str) -> dict:
    out: dict = {
        "bytes": len(body),
        "sha256": hashlib.sha256(body).hexdigest(),
    }
    try:
        data = json.loads(body.decode("utf-8", errors="replace"))
    except Exception as e:  # noqa: BLE001
        out["json_error"] = f"{type(e).__name__}: {e}"
        return out
    if isinstance(data, dict):
        out["top_level_keys"] = sorted(data.keys())[:25]
        sb = data.get("scoreboard") or {}
        games = sb.get("games") if isinstance(sb, dict) else None
        if isinstance(games, list):
            out["scoreboard_games"] = len(games)
            if games and isinstance(games[0], dict):
                out["first_game_keys"] = sorted(games[0].keys())[:40]
                g0 = games[0]
                out["first_game_sample"] = {
                    k: g0.get(k) for k in
                    ("gameId", "gameStatus", "gameStatusText", "homeTeam", "awayTeam")
                    if k in g0}
                for side in ("homeTeam", "awayTeam"):
                    t = g0.get(side) or {}
                    if isinstance(t, dict):
                        out[f"first_game_sample_{side}_keys"] = sorted(t.keys())[:20]
                        out[f"first_game_sample_{side}"] = {
                            k: t.get(k) for k in ("teamId", "teamName", "teamSlug", "score")
                            if k in t}
        if isinstance(sb, dict):
            out["scoreboard_meta"] = {k: sb.get(k) for k in
                                      ("gameDate", "leagueId", "leagueName") if k in sb}
    return out


def probe(url: str, timeout_s: float = 20.0, headers: dict | None = None) -> dict:
    req = urllib.request.Request(url, headers=headers or UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as r:
            body = r.read()
            return {"url": url, "status": r.status,
                    "content_type": r.headers.get_content_type(),
                    **summarize(body, url)}
    except urllib.error.HTTPError as e:
        return {"url": url, "status": e.code, "error": f"HTTP {e.code}"}
    except Exception as e:  # noqa: BLE001 - probe must record, never crash
        return {"url": url, "status": None, "error": f"{type(e).__name__}: {e}"}


def main() -> int:
    today = _dt.date.today()
    results = [{"label": label, **probe(url)} for label, url in candidate_urls(today)]
    # v2: header variants on the two most promising URLs (undated scoreboard
    # + YYYY-MMDD dated) — v1 returned 403 everywhere with minimal headers.
    by_label = {r["label"]: r for r in results}
    for label in ("scoreboard_today_undated", "scoreboard_today_YYYY-MMDD"):
        url = by_label[label]["url"]
        for vname, hdrs in HEADER_VARIANTS.items():
            results.append({"label": f"{label}__{vname}", **probe(url, headers=hdrs)})
    doc = {
        "probe": "cdn.nba.com candidate endpoints",
        "session": "arena/3cd693a6",
        "claim": 105,
        "probed_at": _dt.datetime.now(_dt.timezone.utc).isoformat(),
        "today": today.isoformat(),
        "results": results,
    }
    out_path = Path(__file__).resolve().parents[1] / "data" / "probe_cdn_nba__sh3cd693a6.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(doc, indent=2))
    for r in results:
        print(f"{r['label']:28s} status={r['status']} bytes={r.get('bytes')} "
              f"games={r.get('scoreboard_games')} err={r.get('error', '')}")
    print(f"wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

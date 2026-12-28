# file-uid: 534c44f0beab4da8 (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Refresh official sources (GitHub Actions): NBA schedule + injury PDFs.

- Schedule: cdn.nba.com scheduleLeagueV2.json -> data/live/scheduleLeagueV2.<uid>.json
  plus a provenance sidecar. Only the latest is kept in-repo (git history retains prior).
- Injuries: tries today's published marks (00/15/30/45 ET) newest-first at the
  verified NBA CDN pattern; stores the first found PDF with revision+retrieval
  metadata via sports_data.store_injury_pdf, diffs statuses vs the previous
  stored report, and prints changes. Fails soft per source (logged, exit 0 if
  at least the schedule refreshed; exit 2 if nothing refreshed).
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from savehumanity import sports_data  # noqa: E402
from savehumanity.utils import uid_for_content  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LIVE = ROOT / "data" / "live"
INJ = ROOT / "data" / "injuries"


def refresh_schedule() -> dict:
    LIVE.mkdir(parents=True, exist_ok=True)
    payload, prov = sports_data.fetch_json(sports_data.NBA_SCHEDULE_URL, "OFFICIAL")
    body = json.dumps(payload, sort_keys=True).encode()
    uid = uid_for_content(body)
    path = LIVE / f"scheduleLeagueV2.{uid}.json"
    if not path.exists():
        path.write_bytes(body)
    (LIVE / f"scheduleLeagueV2.{uid}.provenance.json").write_text(
        json.dumps(prov, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    for old in LIVE.glob("scheduleLeagueV2.*.json"):
        if old != path and "provenance" not in old.name:
            old.unlink()
    games = sports_data.parse_nba_schedule(payload)
    return {"schedule_file": path.name, "games_parsed": len(games), "provenance": prov}


def refresh_injuries() -> dict:
    INJ.mkdir(parents=True, exist_ok=True)
    # US Eastern approx: try marks for today/yesterday ET labels (pattern uses ET clock labels)
    now_utc = datetime.now(timezone.utc)
    labels = []
    for day_offset in (0, 1):
        d = (now_utc - timedelta(days=day_offset)).strftime("%Y-%m-%d")
        for hh in range(23, -1, -1):
            for mm in (45, 30, 15, 0):
                ampm = "AM" if hh < 12 else "PM"
                h12 = hh % 12 or 12
                labels.append((d, f"{h12:02d}_{mm:02d}{ampm}"))
    found = None
    for date_s, time_s in labels[:120]:  # ~30h of marks max, then stop
        url = sports_data.injury_pdf_url(date_s, time_s)
        try:
            body, status = sports_data.fetch_bytes(url)
            if status == 200 and body[:4] == b"%PDF":
                found = (f"{date_s}_{time_s}", body, url)
                break
        except Exception:
            continue
    if not found:
        return {"injuries": "none_found_today_logged"}
    label, body, url = found
    meta = sports_data.store_injury_pdf(body, revision_label=label, directory=INJ)
    # diff vs previous stored report (by filename sort, excluding this one)
    prev_files = sorted(p for p in INJ.glob("injury-report.*.pdf") if p.name != meta["file"])
    changes = []
    if prev_files:
        prev_text = sports_data.extract_pdf_text(prev_files[-1].read_bytes())
        prev = sports_data.parse_injury_statuses(prev_text)
        curr = sports_data.parse_injury_statuses(meta.get("_text_extracted", ""))
        changes = sports_data.diff_injury_reports(prev, curr)
    return {"injuries_file": meta["file"], "revision_label": label,
            "retrieved_at": meta["retrieved_at"], "sha256": meta["sha256"],
            "status_changes": changes}


def refresh_finals() -> dict:
    """Accumulate official finals (stats.nba.com scoreboardV3) — one validated
    row per game into data/live/official_finals.jsonl (dedup by game_id)."""
    from datetime import datetime, timedelta, timezone
    LIVE.mkdir(parents=True, exist_ok=True)
    path = LIVE / "official_finals.jsonl"
    seen = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    r = json.loads(line); seen[r["game_id"]] = r
                except Exception:
                    pass
    added = 0
    # 1) Official CDN todaysScoreboard (verified format; today-only feed, so
    #    daily accumulation builds the historical official finals file).
    cdn_ok = False
    cdn_error = None
    try:
        payload, _prov = sports_data.fetch_json(sports_data.NBA_CDN_SCOREBOARD_URL, "OFFICIAL", timeout=30)
        for row in sports_data.parse_cdn_scoreboard(payload):
            if row["game_id"] not in seen:
                seen[row["game_id"]] = row; added += 1
        cdn_ok = True
    except Exception as e:
        cdn_ok = False
        cdn_error = str(e)[:200]
    # 2) stats.nba.com scoreboardV3 only when CDN failed (it blackholes runner
    #    IPs; avoid burning 45s x2 dates when CDN already succeeded).
    if not cdn_ok:
        for offset in (1, 0):
            d = datetime.now(timezone.utc) - timedelta(days=offset)
            url = sports_data.NBA_SCOREBOARD_URL.format(mm_dd_yyyy=d.strftime("%m/%d/%Y"))
            try:
                payload, _prov = sports_data.fetch_json_retry(url, "OFFICIAL", timeout=45, attempts=1)
            except Exception:
                continue
            for row in sports_data.parse_official_finals_scoreboard(payload):
                row.setdefault("league", "NBA")
                if row["game_id"] not in seen:
                    seen[row["game_id"]] = row; added += 1
    with path.open("w", encoding="utf-8") as f:
        for r in sorted(seen.values(), key=lambda x: (x["date"], x["game_id"])):
            f.write(json.dumps(r, sort_keys=True) + "\n")
    return {"official_finals_rows": len(seen), "finals_added": added, "cdn_ok": cdn_ok, "cdn_error": cdn_error}


_FLAGGED_FINALS_LEAGUES = (
    ("NBA", "ESPN_NBA_SCOREBOARD_URL"),
    ("NFL", "ESPN_NFL_SCOREBOARD_URL"),
    ("NCAA-MB", "ESPN_MBB_SCOREBOARD_URL"),
    ("NCAA-WB", "ESPN_WBB_SCOREBOARD_URL"),
    ("NCAA-FB", "ESPN_CFB_SCOREBOARD_URL"),
)


def refresh_espn_finals() -> dict:
    """Accumulate ESPN-flagged finals (yesterday+today) into
    data/live/espn_finals.jsonl for PAPER-SHADOW settlement only — never
    official settlement. Dedup by (league, game_id). Covers NBA + NFL + NCAA
    so flagged settlement stamps observations across leagues (G07/G08
    evidence accrues on unique games in every appended league)."""
    from datetime import datetime, timedelta, timezone
    LIVE.mkdir(parents=True, exist_ok=True)
    path = LIVE / "espn_finals.jsonl"
    seen = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    r = json.loads(line)
                    seen[(r.get("league", "NBA"), r["game_id"])] = r
                except Exception:
                    pass
    added = 0
    for league, url_attr in _FLAGGED_FINALS_LEAGUES:
        base_url = getattr(sports_data, url_attr, None)
        if not base_url:
            continue
        for offset in (1, 0):
            d = datetime.now(timezone.utc) - timedelta(days=offset)
            url = f"{base_url}?dates={d.strftime('%Y%m%d')}"
            try:
                payload, _prov = sports_data.fetch_json(url, "UNOFFICIAL_FLAGGED_ESPN", timeout=30)
            except Exception:
                continue
            for row in sports_data.espn_finals_to_rows(
                    sports_data.parse_espn_scoreboard(payload), league=league):
                key = (league, row["game_id"])
                if key not in seen:
                    seen[key] = row; added += 1
    with path.open("w", encoding="utf-8") as f:
        for r in sorted(seen.values(), key=lambda x: (x["date"], x["game_id"])):
            f.write(json.dumps(r, sort_keys=True) + "\n")
    by_league: dict[str, int] = {}
    for (lg, _gid) in seen:
        by_league[lg] = by_league.get(lg, 0) + 1
    return {"espn_finals_rows": len(seen), "espn_finals_added": added,
            "espn_finals_by_league": by_league}


def refresh_weather_revisions() -> dict:
    """Append current NWS forecast highs as revisions (revision->price study)."""
    from savehumanity import weather_live
    added = 0
    for series in weather_live.STATIONS:
        try:
            fh = weather_live.fetch_forecast_high(series)
        except Exception:
            fh = None
        if fh is not None:
            weather_live.accumulate_revision(series, fh, LIVE / "weather_revisions.jsonl")
            added += 1
    return {"weather_revisions_added": added}


def _record(results: dict) -> None:
    """Durable sanitized record (runner logs are not always visible; artifacts are)."""
    try:
        from datetime import datetime, timezone
        LIVE.mkdir(parents=True, exist_ok=True)
        path = LIVE / "refresh_result.json"
        merged = {}
        if path.exists():  # 6h full-refresh keys must survive 10-min finals-only records
            try:
                merged = json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                merged = {}
        merged.update(results)
        merged["recorded_at_utc"] = datetime.now(timezone.utc).isoformat()
        path.write_text(json.dumps(merged, indent=2, default=str) + "\n", encoding="utf-8")
    except Exception:
        pass


def main():
    if "--finals-only" in sys.argv:
        # 10-min tracker cadence: accumulate finals + weather revisions only
        # (full schedule/injury refresh stays on the 6h cycle).
        results = {}
        for fn, key in ((refresh_finals, "finals_error"), (refresh_espn_finals, "espn_finals_error"),
                        (refresh_weather_revisions, "weather_error")):
            try:
                results.update(fn())
            except Exception as e:
                results[key] = str(e)
        _record(results)
        print(json.dumps(results, indent=2, default=str))
        return 0
    results = {}
    try:
        results.update(refresh_schedule())
    except Exception as e:
        results["schedule_error"] = str(e)
    try:
        results.update(refresh_injuries())
    except Exception as e:
        results["injuries_error"] = str(e)
    try:
        results.update(refresh_finals())
    except Exception as e:
        results["finals_error"] = str(e)
    try:
        results.update(refresh_espn_finals())
    except Exception as e:
        results["espn_finals_error"] = str(e)
    try:
        results.update(refresh_weather_revisions())
    except Exception as e:
        results["weather_error"] = str(e)
    _record(results)
    print(json.dumps(results, indent=2, default=str))
    return 0 if "schedule_file" in results or "injuries_file" in results else 2


if __name__ == "__main__":
    raise SystemExit(main())

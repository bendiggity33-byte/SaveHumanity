"""Official NBA Injury PDF verifier, __NEXT_DATA__ URL resolver, diff engine,
and Kalshi live two-sided price-swing correlator.

Key verified finding (Issue #134):
All 40 files archived in data/injury_reports/*.pdf and data/injuries/*.pdf are
Next.js HTML landing pages from NBA.com (not %PDF binaries). Their embedded
<script id="__NEXT_DATA__"> JSON lists the real official referee PDF URLs under
https://ak-static.cms.nba.com/referee/injury/Injury-Report_YYYY-MM-DD_HH_MM{AM,PM}.pdf.
"""

from __future__ import annotations

import datetime as dt
import glob
import json
import os
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from sh_5d9766f0.naming__sh5d9766f0 import sha256_bytes

NEXT_DATA_RE = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)

STATUS_RANK = {
    "NOT_LISTED": 0,
    "Available": 1,
    "Probable": 2,
    "Questionable": 3,
    "Doubtful": 4,
    "Out": 5,
}

# Explicit, transparent impact heuristics (units = rough win-prob sensitivity prior,
# documented as UNCALIBRATED pending empirical box-score/on-off fit).
TEAM_ABBR_MAP = {
    "Atlanta Hawks": "ATL",
    "Boston Celtics": "BOS",
    "Brooklyn Nets": "BKN",
    "Charlotte Hornets": "CHA",
    "Chicago Bulls": "CHI",
    "Cleveland Cavaliers": "CLE",
    "Dallas Mavericks": "DAL",
    "Denver Nuggets": "DEN",
    "Detroit Pistons": "DET",
    "Golden State Warriors": "GSW",
    "Houston Rockets": "HOU",
    "Indiana Pacers": "IND",
    "LA Clippers": "LAC",
    "Los Angeles Lakers": "LAL",
    "Memphis Grizzlies": "MEM",
    "Miami Heat": "MIA",
    "Milwaukee Bucks": "MIL",
    "Minnesota Timberwolves": "MIN",
    "New Orleans Pelicans": "NOP",
    "New York Knicks": "NYK",
    "Oklahoma City Thunder": "OKC",
    "Orlando Magic": "ORL",
    "Philadelphia 76ers": "PHI",
    "Phoenix Suns": "PHX",
    "Portland Trail Blazers": "POR",
    "Sacramento Kings": "SAC",
    "San Antonio Spurs": "SAS",
    "Toronto Raptors": "TOR",
    "Utah Jazz": "UTA",
    "Washington Wizards": "WAS",
}


def verify_pdf_magic(raw: bytes) -> dict[str, Any]:
    """Verify whether raw bytes are an actual PDF or a disguised HTML/error page."""
    head = raw[:32]
    is_pdf = raw.startswith(b"%PDF-")
    is_html = (not is_pdf) and (b"<!doc" in head.lower() or b"<html" in head.lower())
    return {
        "is_pdf": is_pdf,
        "is_html": is_html,
        "byte_len": len(raw),
        "head_ascii": head[:16].decode("ascii", errors="replace"),
        "sha256": sha256_bytes(raw),
    }


def extract_nba_pdf_urls_from_html(html_text: str) -> dict[str, Any]:
    """Extract official ak-static.cms.nba.com PDF links from an NBA.com Next.js HTML page."""
    m = NEXT_DATA_RE.search(html_text)
    if not m:
        return {"ok": False, "error": "missing __NEXT_DATA__ script tag", "urls": []}
    try:
        data = json.loads(m.group(1))
    except json.JSONDecodeError as exc:
        return {"ok": False, "error": f"invalid __NEXT_DATA__ JSON: {exc}", "urls": []}
    pp = data.get("props", {}).get("pageProps", {})
    ir = pp.get("injuryReports", {})
    reports = ir.get("reports", [])
    urls = [
        {"label": r.get("label", ""), "url": r.get("url", "")}
        for r in reports
        if isinstance(r, dict) and str(r.get("url", "")).startswith("https://ak-static.cms.nba.com/")
    ]
    return {
        "ok": True,
        "report_date_label": ir.get("date"),
        "last_updated_utc": ir.get("lastUpdated"),
        "region": pp.get("region"),
        "report_count": len(urls),
        "urls": urls,
    }


def audit_archived_injury_files(repo_root: Path) -> dict[str, Any]:
    """Audit all archived .pdf files and ESPN injury JSON snapshots in data/."""
    pdf_paths = sorted(glob.glob(str(repo_root / "data" / "injury_reports" / "*.pdf"))) + sorted(
        glob.glob(str(repo_root / "data" / "injuries" / "*.pdf"))
    )
    magic_counts: Counter[str] = Counter()
    discovered_urls: dict[str, set[str]] = defaultdict(set)
    regions: Counter[str] = Counter()
    revision_times: list[str] = []
    sizes: list[int] = []

    for p in pdf_paths:
        raw = Path(p).read_bytes()
        info = verify_pdf_magic(raw)
        sizes.append(info["byte_len"])
        if info["is_pdf"]:
            magic_counts["REAL_PDF"] += 1
        elif info["is_html"]:
            magic_counts["HTML_DISGUISED_AS_PDF"] += 1
            parsed = extract_nba_pdf_urls_from_html(raw.decode("utf-8", errors="replace"))
            if parsed.get("ok"):
                if parsed.get("region"):
                    regions[str(parsed["region"])] += 1
                if parsed.get("last_updated_utc"):
                    revision_times.append(str(parsed["last_updated_utc"]))
                dt_label = str(parsed.get("report_date_label") or "unknown")
                for u in parsed.get("urls", []):
                    discovered_urls[dt_label].add(u["url"])
        else:
            magic_counts["OTHER"] += 1

    revision_times.sort()
    all_unique_urls = set().union(*discovered_urls.values()) if discovered_urls else set()

    # Audit ESPN injury JSON snapshots
    espn_audit: dict[str, Any] = {}
    injuries_dir = repo_root / "data" / "injuries"
    total_espn_files = 0
    total_espn_nonzero = 0
    if injuries_dir.exists():
        for league in sorted(os.listdir(injuries_dir)):
            ldir = injuries_dir / league
            if not ldir.is_dir():
                continue
            jfiles = sorted(ldir.glob("*.json"))
            if not jfiles:
                continue
            total_espn_files += len(jfiles)
            shas: set[str] = set()
            nonzero = 0
            revs: list[str] = []
            for jf in jfiles:
                obj = json.loads(jf.read_text(encoding="utf-8"))
                shas.add(str(obj.get("sha256", "")))
                rows = obj.get("rows", [])
                if rows:
                    nonzero += 1
                    total_espn_nonzero += 1
                rev = obj.get("meta", {}).get("report_revision_time")
                if rev:
                    revs.append(str(rev))
            revs.sort()
            espn_audit[league] = {
                "snapshots": len(jfiles),
                "nonzero_row_snapshots": nonzero,
                "unique_sha256": len(shas),
                "earliest_revision_utc": revs[0] if revs else None,
                "latest_revision_utc": revs[-1] if revs else None,
            }

    return {
        "archived_pdf_files_checked": len(pdf_paths),
        "magic_byte_breakdown": dict(magic_counts),
        "file_size_bytes_min": min(sizes) if sizes else 0,
        "file_size_bytes_max": max(sizes) if sizes else 0,
        "regions_seen": dict(regions),
        "earliest_html_last_updated_utc": revision_times[0] if revision_times else None,
        "latest_html_last_updated_utc": revision_times[-1] if revision_times else None,
        "unique_real_pdf_urls_discovered": len(all_unique_urls),
        "discovered_urls_by_date": {
            k: {
                "count": len(v),
                "first": Path(sorted(v)[0]).name if v else None,
                "last": Path(sorted(v)[-1]).name if v else None,
                "sample_latest_url": sorted(v)[-1] if v else None,
            }
            for k, v in sorted(discovered_urls.items())
        },
        "espn_injury_json_total_files": total_espn_files,
        "espn_injury_json_nonzero_files": total_espn_nonzero,
        "espn_injury_json_by_league": espn_audit,
    }


def _row_key(row: dict[str, Any]) -> tuple[str, str, str]:
    return (row["matchup"], row["team"], row["player"])


def classify_transition(old_status: str, new_status: str, reason: str) -> dict[str, Any]:
    old_r = STATUS_RANK.get(old_status, -1)
    new_r = STATUS_RANK.get(new_status, -1)
    is_gleague = "g league" in reason.lower()
    if old_status == "NOT_LISTED" and new_status != "NOT_LISTED":
        direction = "ADDED"
    elif new_status == "NOT_LISTED" and old_status != "NOT_LISTED":
        direction = "REMOVED"
    elif new_r < old_r:
        direction = "UPGRADED"
    elif new_r > old_r:
        direction = "DOWNGRADED"
    else:
        direction = "REASON_CHANGED"

    # Severity heuristic (explicitly flagged as UNCALIBRATED heuristic prior)
    delta_rank = 0 if (old_status == "NOT_LISTED" or new_status == "NOT_LISTED") else abs(new_r - old_r)
    if is_gleague:
        severity = "LOW_TWO_WAY"
    elif direction == "UPGRADED" and new_status == "Available":
        severity = "HIGH_CLEARED"
    elif direction == "DOWNGRADED" and new_status == "Out":
        severity = "HIGH_RULED_OUT"
    elif delta_rank >= 2:
        severity = "MEDIUM_SHIFT"
    else:
        severity = "LOW_INCREMENTAL"

    return {
        "direction": direction,
        "severity": severity,
        "is_gleague_two_way": is_gleague,
        "rank_delta": (new_r - old_r) if (old_r >= 0 and new_r >= 0) else None,
    }


def diff_injury_snapshots(prev_snap: dict[str, Any], curr_snap: dict[str, Any]) -> dict[str, Any]:
    """Diff two consecutive official NBA injury report snapshots."""
    prev_map = {_row_key(r): r for r in prev_snap["rows"]}
    curr_map = {_row_key(r): r for r in curr_snap["rows"]}
    all_keys = sorted(set(prev_map) | set(curr_map))

    transitions: list[dict[str, Any]] = []
    for key in all_keys:
        p = prev_map.get(key)
        c = curr_map.get(key)
        if p and c:
            if p["status"] == c["status"] and p["reason"] == c["reason"]:
                continue
            old_s, new_s = p["status"], c["status"]
            reason = c["reason"]
            game_date, game_time = c["game_date"], c["game_time_et"]
        elif c and not p:
            old_s, new_s = "NOT_LISTED", c["status"]
            reason = c["reason"]
            game_date, game_time = c["game_date"], c["game_time_et"]
        else:
            assert p is not None
            old_s, new_s = p["status"], "NOT_LISTED"
            reason = p["reason"]
            game_date, game_time = p["game_date"], p["game_time_et"]

        meta = classify_transition(old_s, new_s, reason)
        transitions.append(
            {
                "matchup": key[0],
                "team": key[1],
                "team_abbr": TEAM_ABBR_MAP.get(key[1], ""),
                "player": key[2],
                "game_date": game_date,
                "game_time_et": game_time,
                "from_status": old_s,
                "to_status": new_s,
                "reason": reason,
                "from_revision_utc": prev_snap["report_revision_utc"],
                "to_revision_utc": curr_snap["report_revision_utc"],
                "from_label": prev_snap["label"],
                "to_label": curr_snap["label"],
                "from_url": prev_snap["source_url"],
                "to_url": curr_snap["source_url"],
                **meta,
            }
        )

    counts = Counter(t["direction"] for t in transitions)
    sev_counts = Counter(t["severity"] for t in transitions)
    return {
        "from_label": prev_snap["label"],
        "to_label": curr_snap["label"],
        "from_revision_utc": prev_snap["report_revision_utc"],
        "to_revision_utc": curr_snap["report_revision_utc"],
        "from_url": prev_snap["source_url"],
        "to_url": curr_snap["source_url"],
        "prev_row_count": len(prev_snap["rows"]),
        "curr_row_count": len(curr_snap["rows"]),
        "transition_count": len(transitions),
        "by_direction": dict(counts),
        "by_severity": dict(sev_counts),
        "transitions": transitions,
    }


def _parse_iso_ts(ts_iso: str) -> float:
    return dt.datetime.fromisoformat(ts_iso.replace("Z", "+00:00")).timestamp()


def correlate_transitions_with_kalshi_prices(
    transitions: list[dict[str, Any]],
    db_path: Path,
    window_sec: int = 7200,
) -> list[dict[str, Any]]:
    """Cross-reference official NBA injury status transitions against live two-sided
    Kalshi KXNBAGAME ticks within +/- window_sec of the revision timestamp."""
    if not db_path.exists():
        return []
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    results: list[dict[str, Any]] = []
    # Deduplicate lookup per (matchup, to_revision_utc)
    game_ticks_cache: dict[str, list[dict[str, Any]]] = {}

    for t in transitions:
        if t["is_gleague_two_way"] or t["game_date"] != "2026-12-26":
            continue
        away_abbr, home_abbr = t["matchup"].split("@")
        # Map NBA official POR@WAS -> Kalshi event code 26DEC26PORWAS
        event_code = f"26DEC26{away_abbr}{home_abbr}"
        ticker_like = f"KXNBAGAME-{event_code}-%"
        if ticker_like not in game_ticks_cache:
            rows = conn.execute(
                """
                SELECT ticker, ts, yes_bid, yes_ask, yes_mid
                FROM price_ticks
                WHERE ticker LIKE ?
                  AND yes_bid > 0 AND yes_ask > 0 AND yes_ask < 1 AND yes_bid <= yes_ask
                ORDER BY ticker, ts
                """,
                (ticker_like,),
            ).fetchall()
            game_ticks_cache[ticker_like] = [dict(r) for r in rows]

        rev_ts = _parse_iso_ts(t["to_revision_utc"])
        team_abbr = t["team_abbr"]
        # Handle Washington WSH/WAS normalization
        candidate_suffixes = {team_abbr}
        if team_abbr == "WAS":
            candidate_suffixes.add("WSH")
        team_ticks = [
            r for r in game_ticks_cache[ticker_like]
            if r["ticker"].rsplit("-", 1)[-1] in candidate_suffixes
        ]
        pre = [r for r in team_ticks if rev_ts - window_sec <= r["ts"] <= rev_ts]
        post = [r for r in team_ticks if rev_ts < r["ts"] <= rev_ts + window_sec]

        if not pre and not post:
            # Also check any live tick on that ticker to show data coverage honestly
            any_min = min((r["ts"] for r in team_ticks), default=None)
            any_max = max((r["ts"] for r in team_ticks), default=None)
            results.append(
                {
                    **t,
                    "kalshi_ticker": f"KXNBAGAME-{event_code}-{team_abbr}",
                    "pre_ticks": 0,
                    "post_ticks": 0,
                    "pre_mid": None,
                    "post_mid": None,
                    "delta_mid_usd": None,
                    "coverage_note": (
                        "no_ticks_in_window"
                        if any_min is None
                        else f"ticks_exist_outside_window ({int(any_min)}..{int(any_max)})"
                    ),
                }
            )
            continue

        pre_mid = pre[-1]["yes_mid"] if pre else None
        post_mid = post[-1]["yes_mid"] if post else None
        delta = round(post_mid - pre_mid, 4) if (pre_mid is not None and post_mid is not None) else None
        results.append(
            {
                **t,
                "kalshi_ticker": (post[-1] if post else pre[-1])["ticker"],
                "pre_ticks": len(pre),
                "post_ticks": len(post),
                "pre_mid": round(pre_mid, 4) if pre_mid is not None else None,
                "post_mid": round(post_mid, 4) if post_mid is not None else None,
                "delta_mid_usd": delta,
                "coverage_note": "matched_pre_and_post" if delta is not None else "partial_window",
            }
        )

    conn.close()
    return results


def run_injury_analysis(repo_root: Path) -> dict[str, Any]:
    """Full injury PDF audit + official 2026-12-26 diffs + Kalshi price correlation."""
    archived_audit = audit_archived_injury_files(repo_root)
    snap_path = repo_root / "sh_5d9766f0" / "data" / "official_nba_injury_snapshots_20261226__sh5d9766f0.json"
    snap_bundle = json.loads(snap_path.read_text(encoding="utf-8"))
    snaps = snap_bundle["snapshots"]

    diffs: list[dict[str, Any]] = []
    all_transitions: list[dict[str, Any]] = []
    for i in range(len(snaps) - 1):
        d = diff_injury_snapshots(snaps[i], snaps[i + 1])
        diffs.append(d)
        all_transitions.extend(d["transitions"])

    # Also compute net morning -> afternoon diff (09:00 AM -> 04:00 PM ET)
    net_diff = diff_injury_snapshots(snaps[0], snaps[-1]) if len(snaps) >= 2 else None

    # Status distribution in latest official snapshot
    latest = snaps[-1]
    latest_status_counts = Counter(r["status"] for r in latest["rows"] if r["game_date"] == "2026-12-26")
    latest_by_game: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for r in latest["rows"]:
        if r["game_date"] == "2026-12-26":
            latest_by_game[r["matchup"]][r["status"]] += 1

    db_path = repo_root / "data" / "savehumanity.db"
    price_correlations = correlate_transitions_with_kalshi_prices(all_transitions, db_path)

    return {
        "archived_audit": archived_audit,
        "retrieved_at_utc": snap_bundle["retrieved_at_utc"],
        "latest_revision_et": latest["report_revision_et"],
        "latest_revision_utc": latest["report_revision_utc"],
        "latest_source_url": latest["source_url"],
        "snapshots_count": len(snaps),
        "snapshot_summaries": [
            {
                "label": s["label"],
                "report_revision_utc": s["report_revision_utc"],
                "source_url": s["source_url"],
                "row_count": len(s["rows"]),
                "teams_not_yet_submitted": s.get("teams_not_yet_submitted", 0),
            }
            for s in snaps
        ],
        "consecutive_diffs": diffs,
        "net_morning_to_afternoon_diff": net_diff,
        "latest_20261226_status_counts": dict(latest_status_counts),
        "latest_20261226_by_game": {k: dict(v) for k, v in sorted(latest_by_game.items())},
        "price_correlations": price_correlations,
        "total_consecutive_transitions": len(all_transitions),
        "matched_pre_post_transitions": sum(1 for r in price_correlations if r["coverage_note"] == "matched_pre_and_post"),
    }

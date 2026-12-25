# SH-UID:unique_id('sh8c4f2a9e1b7d6c/ingest.py')
"""Official-source ingest adapters + bundled-sample fallback.

Sources (all labelled with provenance URL + retrieval timestamp):
- NBA official stats (stats.nba.com): traditional / opponent / advanced
  team dashboards — re-read and re-cut before every rebuild.
- NBA official injury report PDFs (official.nba.com) — stored with
  timestamp, consecutive reports diffed for status changes.
- ESPN scoreboard JSON (results feed fallback where no league-official
  feed is machine-readable; one row per game incl. quarter scores).
- NWS api.weather.gov (official U.S. forecast/observations) for weather.
- Kalshi DEMO exchange API for market prices.

In the Arena sandbox only github.com/pypi.org are reachable, so live
fetches fail there BY DESIGN of the sandbox: failures are logged and
the clearly-labelled bundled sample snapshot is used. GitHub Actions
(runners have open internet) performs the live refresh. Nothing sample
is ever presented as live.
"""
from __future__ import annotations

import difflib
import hashlib
import json
import urllib.request
from datetime import datetime
from pathlib import Path

from .core import utcnow

NBA_STATS_BASE = "https://stats.nba.com/stats"
NBA_INJURY_PDF = "https://official.nba.com/nba-injury-report/{date}.pdf"
ESPN_SCOREBOARD = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
NWS_BASE = "https://api.weather.gov"
NBA_HEADERS = {"User-Agent": "Mozilla/5.0 (SaveHumanity research; stats.nba.com public dashboard)"}


class FetchFailure(Exception):
    pass


def fetch_json(url: str, timeout: float = 15.0, headers: dict | None = None) -> dict:
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "SaveHumanity/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
        return json.loads(resp.read().decode("utf-8"))


def fetch_bytes(url: str, timeout: float = 30.0, headers: dict | None = None) -> bytes:
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "SaveHumanity/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
        return resp.read()


def attempt_live_refresh(log: list[dict]) -> dict:
    """Try every official source; return what succeeded + a failure log.
    NEVER raises — a failed source is logged and the cycle continues."""
    now = utcnow()
    results: dict = {"attempted_at": now.isoformat(), "sources": {}}

    def attempt(name: str, url: str, fn):
        try:
            data = fn(url)
            results["sources"][name] = {"ok": True, "url": url, "retrieved_at": now.isoformat(),
                                        "bytes": len(json.dumps(data)) if isinstance(data, (dict, list)) else len(data)}
            log.append({"source": name, "url": url, "status": "OK", "at": now.isoformat()})
            return data
        except Exception as exc:
            results["sources"][name] = {"ok": False, "url": url, "error": f"{type(exc).__name__}: {exc}"}
            log.append({"source": name, "url": url, "status": "FAILED", "error": str(exc), "at": now.isoformat()})
            return None

    attempt("nba_traditional", f"{NBA_STATS_BASE}/leaguedashteamstats?MeasureType=Base&PerMode=PerGame",
            lambda u: fetch_json(u, headers=NBA_HEADERS))
    attempt("nba_opponent", f"{NBA_STATS_BASE}/leaguedashteamstats?MeasureType=Opponent&PerMode=PerGame",
            lambda u: fetch_json(u, headers=NBA_HEADERS))
    attempt("nba_advanced", f"{NBA_STATS_BASE}/leaguedashteamstats?MeasureType=Advanced&PerMode=PerGame",
            lambda u: fetch_json(u, headers=NBA_HEADERS))
    attempt("espn_scoreboard", ESPN_SCOREBOARD, lambda u: fetch_json(u))
    attempt("nws_alerts", f"{NWS_BASE}/alerts/active?limit=5", lambda u: fetch_json(u))
    results["any_live"] = any(s["ok"] for s in results["sources"].values())
    return results


def store_injury_pdf(raw: bytes, dest_dir: Path, report_date: str) -> Path:
    """Store every injury PDF with its retrieval timestamp in the name."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    stamp = utcnow().strftime("%Y%m%dT%H%M%SZ")
    sha = hashlib.sha256(raw).hexdigest()[:12]
    path = dest_dir / f"injury_{report_date}_{stamp}_{sha}.pdf"
    path.write_bytes(raw)
    (dest_dir / (path.name + ".json")).write_text(json.dumps({
        "report_date": report_date, "retrieved_at": utcnow().isoformat(),
        "sha256": hashlib.sha256(raw).hexdigest(), "source_url": NBA_INJURY_PDF.format(date=report_date),
    }), encoding="utf-8")
    return path


def parse_injury_text(text: str) -> dict[str, str]:
    """Parse 'Player — Status' lines from an injury-report text extract."""
    out: dict[str, str] = {}
    for line in text.splitlines():
        for sep in ("—", "-", ":"):
            if sep in line and len(line) < 120:
                name, _, status = line.partition(sep)
                if name.strip() and status.strip():
                    out[name.strip()] = status.strip()
                break
    return out


def diff_injury_reports(old: dict[str, str], new: dict[str, str]) -> list[dict]:
    """Status changes between consecutive reports (added/out/questionable...)."""
    changes = []
    for player in sorted(set(old) | set(new)):
        o, n = old.get(player), new.get(player)
        if o != n:
            changes.append({"player": player, "from": o, "to": n})
    return changes


def diff_text(old: str, new: str) -> list[str]:
    return list(difflib.unified_diff(old.splitlines(), new.splitlines(),
                                     fromfile="previous", tofile="current", lineterm=""))

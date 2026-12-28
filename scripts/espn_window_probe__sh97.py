#!/usr/bin/env python3
"""Read-only probe: which ESPN scoreboard date-window syntaxes are accepted.

Issue #97 follow-up. The source probe (data/h7e0d2c9a441__source_probe.json)
recorded HTTP 400 for `scoreboard?dates=20261218-20261225&limit=500`. This
script tests a small matrix of variants (range with/without `limit`, smaller
limits, single day) so the window adapter can be fixed on evidence.

Properties (audited in tests/test_espn_window_probe__sh97.py):
- GET requests only, to site.api.espn.com scoreboard paths.
- No credentials, no Kalshi host, no order or account endpoints, no DB writes.
- stdlib only; writes data/espn_window_probe__sh97.json.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "espn_window_probe__sh97.json"

ALLOWED_HOST = "site.api.espn.com"
ALLOWED_PATH_SUFFIX = "/scoreboard"

LEAGUES = {
    "nba": "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard",
    "nfl": "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard",
}

# (label, query-string). Dates are a closed past window so results are stable.
VARIANTS = [
    ("range_limit500_baseline", "dates=20261218-20261225&limit=500"),
    ("range_no_limit", "dates=20261218-20261225"),
    ("range_limit100", "dates=20261218-20261225&limit=100"),
    ("range_limit300", "dates=20261218-20261225&limit=300"),
    ("range_limit50", "dates=20261218-20261225&limit=50"),
    ("single_day_limit500", "dates=20261218&limit=500"),
    ("single_day_no_limit", "dates=20261218"),
    ("single_day_limit100", "dates=20261218&limit=100"),
    ("week_range_no_limit", "dates=20261220-20261226"),
    ("no_dates_default", ""),
]

HEADERS = {
    "User-Agent": "SaveHumanity-research/1.0 (read-only probe; +https://github.com/bendiggity33-byte/SaveHumanity)",
    "Accept": "application/json",
}


def _assert_allowed(url: str) -> None:
    from urllib.parse import urlsplit

    parts = urlsplit(url)
    if parts.scheme != "https" or parts.hostname != ALLOWED_HOST:
        raise ValueError(f"refusing non-ESPN host: {parts.hostname}")
    if not parts.path.endswith(ALLOWED_PATH_SUFFIX):
        raise ValueError(f"refusing non-scoreboard path: {parts.path}")


def probe_one(url: str, timeout: float = 25.0) -> dict:
    _assert_allowed(url)
    started = time.time()
    req = urllib.request.Request(url, headers=HEADERS, method="GET")
    out: dict = {"url": url, "fetched_at_unix": round(started, 3)}
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 (allow-listed)
            body = resp.read()
            out["http_status"] = resp.status
            out["content_type"] = resp.headers.get("Content-Type", "")
    except urllib.error.HTTPError as exc:
        body = exc.read() or b""
        out["http_status"] = exc.code
        out["content_type"] = exc.headers.get("Content-Type", "") if exc.headers else ""
    except Exception as exc:  # network failure: record, never raise
        out["http_status"] = None
        out["error"] = f"{type(exc).__name__}: {str(exc)[:200]}"
        out["latency_ms"] = round((time.time() - started) * 1000)
        out["ok"] = False
        return out
    out["latency_ms"] = round((time.time() - started) * 1000)
    out["bytes"] = len(body)
    out["ok"] = out["http_status"] == 200
    if out["ok"]:
        try:
            doc = json.loads(body)
            events = doc.get("events") or []
            dates = sorted({(e.get("date") or "")[:10] for e in events if e.get("date")})
            out["event_count"] = len(events)
            out["distinct_event_dates"] = dates[:31]
            out["distinct_event_date_count"] = len(dates)
            out["has_leagues"] = bool(doc.get("leagues"))
        except ValueError:
            out["ok"] = False
            out["error"] = "200 but body is not JSON"
    else:
        out["response_excerpt"] = body[:200].decode("utf-8", "replace")
    return out


def main() -> int:
    results: dict = {}
    for league, base in LEAGUES.items():
        for label, query in VARIANTS:
            url = base + (f"?{query}" if query else "")
            results[f"{league}:{label}"] = probe_one(url)
            time.sleep(0.5)  # be polite to a public API
    doc = {
        "probed_at_unix": round(time.time(), 3),
        "issue": "https://github.com/bendiggity33-byte/SaveHumanity/issues/97",
        "note": "Read-only GET matrix. Egress: GitHub Actions runner only.",
        "results": results,
        "summary": {
            "ok": sorted(k for k, v in results.items() if v.get("ok")),
            "http_400": sorted(k for k, v in results.items() if v.get("http_status") == 400),
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(doc["summary"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Read-only public scoreboard collection for Strategy Lab verification.

No Kalshi credentials, WebSocket clients, or order endpoints are used.  Raw
payloads are content-addressed so repeated collection preserves history.
"""
from __future__ import annotations

import hashlib
import json
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from .report import write_json


LEAGUE_PATHS = {
    "NBA": "basketball/nba",
    "NFL": "football/nfl",
    "NCAAF": "football/college-football",
    "MBB": "basketball/mens-college-basketball",
    "WBB": "basketball/womens-college-basketball",
}
BASE_URL = "https://site.api.espn.com/apis/site/v2/sports"


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def fetch_scoreboard(league: str, date: str, *, timeout: int = 30) -> tuple[bytes, dict[str, Any]]:
    if league not in LEAGUE_PATHS:
        raise ValueError(f"unsupported league {league}")
    if len(date) != 8 or not date.isdigit():
        raise ValueError(f"date must be YYYYMMDD, got {date!r}")
    url = f"{BASE_URL}/{LEAGUE_PATHS[league]}/scoreboard?dates={date}"
    request = urllib.request.Request(url, headers={
        "User-Agent": "SaveHumanityStrategyLab/1.0 (read-only public research)",
        "Accept": "application/json",
    })
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = response.read()
        status = int(response.status)
    if status != 200:
        raise RuntimeError(f"HTTP {status}")
    payload = json.loads(body.decode("utf-8"))
    if not isinstance(payload, dict) or not isinstance(payload.get("events"), list):
        raise ValueError("scoreboard response has no events list")
    metadata = {"source_url": url, "retrieved_at": _utc_now(), "http_status": status,
                "league": league, "date": date, "bytes": len(body),
                "sha256": hashlib.sha256(body).hexdigest()}
    return body, metadata


def collect_feeds(*, root: str | Path, dates: Iterable[str], leagues: Iterable[str],
                  output_dir: str | Path | None = None) -> dict[str, Any]:
    root = Path(root).resolve()
    directory = Path(output_dir) if output_dir is not None else root / "data" / "strategy_lab" / "collected_feeds"
    directory.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []
    for league in leagues:
        for date in dates:
            record: dict[str, Any] = {"league": league, "date": date, "ok": False}
            try:
                body, metadata = fetch_scoreboard(league, date)
                name = f"schedule_{league}_{date}__{metadata['sha256'][:16]}.json"
                path = directory / name
                raw_path = directory / f"raw_{name}"
                payload = json.loads(body)
                envelope = dict(payload)
                envelope.update({"source_url": metadata["source_url"],
                                 "fetched_at": metadata["retrieved_at"],
                                 "raw_payload_sha256": metadata["sha256"]})
                envelope_bytes = (json.dumps(envelope, sort_keys=True) + "\n").encode("utf-8")
                for target, expected in ((path, envelope_bytes), (raw_path, body)):
                    if target.exists() and target.read_bytes() != expected:
                        raise RuntimeError(f"content-addressed collision: {target}")
                raw_path.write_bytes(body)
                path.write_bytes(envelope_bytes)
                record.update(metadata)
                record.update({"ok": True, "path": str(path), "raw_path": str(raw_path),
                               "events": len(payload.get("events") or [])})
            except (OSError, ValueError, RuntimeError, urllib.error.URLError, json.JSONDecodeError) as exc:
                record["error"] = f"{type(exc).__name__}: {exc}"
            records.append(record)
    summary = {"generated_at": _utc_now(), "collection_policy": "READ_ONLY_PUBLIC_SCOREBOARD_NO_ORDERS",
               "records": records, "successes": sum(1 for r in records if r["ok"]),
               "failures": sum(1 for r in records if not r["ok"])}
    # Keep a stable manifest pointer; raw payload files themselves are immutable.
    write_json(directory / "collection_manifest.json", summary)
    return summary

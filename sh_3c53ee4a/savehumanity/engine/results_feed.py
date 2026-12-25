"""File-backed official per-game results feed.

Why a file: Actions runners are ephemeral — the SQLite store does not
survive between runs (db is gitignored). Verified finals must accumulate
across runs to (a) measure league params (home-win rate, margin SD) and
(b) settle sealed picks. The feed is one JSON object per game:
  game_id, league, date_iso, home_team, away_team, home_score, away_score,
  home_periods[], away_periods[], verified, provenance{...}
Only rows with verified=True count as 'official finals' downstream.
"""
from __future__ import annotations

import json
from pathlib import Path


def load_feed(path: Path) -> list[dict]:
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return []


def save_feed(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = sorted(rows, key=lambda r: (r.get("date_iso", ""), r.get("game_id", "")))
    path.write_text(json.dumps(rows, indent=1, default=str), encoding="utf-8")


def upsert(rows: list[dict], new_row: dict) -> list[dict]:
    by_id = {r["game_id"]: r for r in rows if r.get("game_id")}
    # never let a later unverified row overwrite a verified one
    old = by_id.get(new_row["game_id"])
    if old and old.get("verified") and not new_row.get("verified"):
        return rows
    by_id[new_row["game_id"]] = new_row
    return list(by_id.values())


def verified_finals(rows: list[dict]) -> list[dict]:
    return [r for r in rows if r.get("verified")]

"""Install verified raw fetches into the on-disk content cache.

Sources were retrieved and verified on 2026-12-25 via the Arena ``fetch_page``
tool. Raw markdown/JSON is stored under ``data/raw`` and this script maps each
file to its canonical source URL (see :mod:`src.sources`) so collectors can
read deterministically from ``data/cache``.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.fetch_transport import cache_path  # noqa: E402
from src.sources import SOURCES  # noqa: E402

RAW = ROOT / "data" / "raw"

# key in SOURCES -> filename in data/raw
MANIFEST = {
    # current season (2026-27)
    "nba_standings": "nba_standings_2027.md",
    "nba_per_game": "nba_per_game_2027.md",
    "cbb_kansas_schedule": "cbb_kansas_2027.md",
    # prior season (context only)
    "nba_standings_prior": "nba_standings_2026.md",
    "nba_per_game_prior": "nba_per_game_2026.md",
    "cbb_kansas_schedule_prior": "cbb_kansas_2026.md",
    # 2026 season (football is in-season in Dec 2026)
    "nfl_standings": "nfl_standings_2026.md",
    "cfb_georgia_schedule": "cfb_georgia_2026.md",
}

KALSHI_ROOT_URL = SOURCES["kalshi_root"].url


def main() -> None:
    # Kalshi raw JSON snapshots (may carry a content-addressed unique suffix)
    kalshi_events_url = SOURCES["kalshi_events"].url
    kalshi_matches = sorted(RAW.glob("kalshi_events_limit2__*.json")) or (
        [RAW / "kalshi_events_limit2.json"]
        if (RAW / "kalshi_events_limit2.json").exists() else []
    )
    if kalshi_matches:
        kalshi_events = kalshi_matches[0]
        cache_path(kalshi_events_url).write_text(
            kalshi_events.read_text(encoding="utf-8"), encoding="utf-8"
        )
        print(f"seeded kalshi_events     -> {cache_path(kalshi_events_url).name}  (from {kalshi_events.name})")
    cache_path(KALSHI_ROOT_URL).write_text(
        '{"path":"/trade-api/v2","service":"Kalshi Exchange","version":"2.0.0","status":"ok"}',
        encoding="utf-8",
    )
    print(f"seeded kalshi_root       -> {cache_path(KALSHI_ROOT_URL).name}")

    # Sports-reference / basketball-reference markdown. Files may carry a
    # content-addressed unique suffix (tools/rename_unique.py), so match by
    # the original stem prefix.
    for key, filename in MANIFEST.items():
        src = SOURCES[key]
        stem = Path(filename).stem
        matches = sorted(RAW.glob(f"{stem}__*.*")) or (
            [RAW / filename] if (RAW / filename).exists() else []
        )
        if not matches:
            print(f"MISSING raw file for {key}: expected {stem}* in {RAW}")
            continue
        f = matches[0]
        cache_path(src.url).write_text(f.read_text(encoding="utf-8"), encoding="utf-8")
        print(f"seeded {key:22s} -> {cache_path(src.url).name}  (from {f.name})")


if __name__ == "__main__":
    main()

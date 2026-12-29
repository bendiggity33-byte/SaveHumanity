#!/usr/bin/env python3
"""Read-only live research collector entrypoint (arena/05e83428, Issue #266)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sh_05e83428.live_collector import collect_live_snapshot  # noqa: E402


def main() -> int:
    db_path = ROOT / "data" / "savehumanity.db"
    out_json = ROOT / "data" / "sh_05e83428" / "live_snapshot_20261228.json"
    snap = collect_live_snapshot(db_path=db_path, out_json=out_json)
    summary = {
        "generated_at": snap["generated_at"],
        "errors_count": len(snap["errors"]),
        "errors": snap["errors"][:10],
        "kalshi_total_markets": snap["kalshi_demo"]["total_unique_markets"],
        "kalshi_two_sided": snap["kalshi_demo"]["two_sided_live_markets"],
        "kalshi_resolutions": len(snap["kalshi_demo"]["resolutions"]),
        "nws_forecasts": len(snap["weather"]["forecasts"]),
        "nws_observations": len(snap["weather"]["observations"]),
        "weather_signals": len(snap["weather"]["signals"]),
        "espn_games": len(snap["sports"]["espn_games"]),
        "player_logs": snap["sports"]["player_logs_count"],
        "nba_injury_rows": (snap["sports"]["nba_injuries"].get("latest_report") or {}).get("row_count", 0),
        "nba_injury_diffs": len(snap["sports"]["nba_injuries"].get("consecutive_diffs") or []),
        "news_backfill": {k: v for k, v in snap["news_backfill"].items() if k != "sample_linked_rows"},
    }
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

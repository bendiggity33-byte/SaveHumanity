#!/usr/bin/env python3
"""Live check of the production helper savehumanity.collectors.espn_scoreboard_window.

GET-only (ESPN public scoreboard, via the canonical collector). Writes
data/espn_window_live__sh97.json with per-day status and provenance hashes.
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from savehumanity import collectors  # noqa: E402

WINDOWS = [("NBA", "20261218", "20261221"), ("NFL", "20261218", "20261221")]


def main() -> int:
    out = {"checked_at_unix": round(time.time(), 3), "windows": {}}
    for sport, start, end in WINDOWS:
        res = collectors.espn_scoreboard_window(sport, start, end)
        out["windows"][f"{sport}:{start}-{end}"] = {
            "requested_days": res["requested_days"],
            "days_ok": sum(1 for d in res["days"] if d["ok"]),
            "unique_events": len(res["events"]),
            "errors": res["errors"],
            "days": [{"date": d["date"], "ok": d["ok"], "event_count": d["event_count"],
                      "http_status": d["provenance"].get("http_status"),
                      "sha256": d["provenance"].get("sha256"),
                      "tier": d["provenance"].get("tier")} for d in res["days"]],
        }
    path = ROOT / "data" / "espn_window_live__sh97.json"
    path.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: {"days_ok": v["days_ok"], "unique_events": v["unique_events"]}
                      for k, v in out["windows"].items()}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

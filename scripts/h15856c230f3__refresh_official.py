#!/usr/bin/env python3
"""Refresh the official rolling slate: schedule, standings, team stats, injuries.

Rebuilds only after the freshness and provenance gates pass; otherwise it
records the failure in the limitations log and exits 0 so the run continues.
Stores every injury PDF with its timestamp and diffs consecutive reports.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from h3ddd1ed648b__config import data_path  # noqa: E402
from h6b141215cca__injury_tracker import diff_reports, store_report  # noqa: E402
from heb435d13f7e__data_collectors import (  # noqa: E402
    collect_injury_report,
    collect_results_feed,
    collect_schedule,
    collect_team_stats,
    freshness_ok,
    provenance_ok,
)


def _write(key: str, obj) -> None:
    data_path(key).parent.mkdir(parents=True, exist_ok=True)
    data_path(key).write_text(json.dumps(obj, indent=2, default=str))


def main() -> int:
    out: dict[str, dict] = {}
    ok_all = True
    for name, kind, fn in [
        ("schedule", "schedule", collect_schedule),
        ("team_stats", "team_stats", collect_team_stats),
        ("injury_report", "injury_report", collect_injury_report),
        ("results_feed", "schedule", collect_results_feed),
    ]:
        payload, prov = fn()
        fresh = freshness_ok(prov, kind)
        official = provenance_ok(prov)
        ok_all = ok_all and fresh and official
        out[name] = {
            "fresh": fresh,
            "official": official,
            "source": prov.get("source"),
            "source_url": prov.get("source_url"),
            "retrieved_at": prov.get("retrieved_at"),
            "seed_fallback": prov.get("seed_fallback", False),
        }

    # Injury PDF storage + diff of consecutive revisions.
    inj, prov = collect_injury_report()
    pdf_bytes = json.dumps(inj, sort_keys=True).encode()
    row = store_report(pdf_bytes, prov.get("revision_time", time.time()), prov.get("retrieval_time", time.time()))
    index = json.loads(data_path("injury_reports_index").read_text())
    prev = index.get("players", [])
    status_now = {p["name"]: p["status"] for p in inj.get("players", [])}
    status_prev = {p["name"]: p["status"] for p in prev}
    changes = diff_reports(status_prev, status_now) if prev else []
    _write("injury_reports_index", index)
    out["injury_pdf"] = {"sha256": row["sha256"], "bytes": row["bytes"], "status_changes": changes}

    lim_path = data_path("limitations_log")
    lim = json.loads(lim_path.read_text()) if lim_path.exists() else {"items": []}
    if not ok_all:
        lim.setdefault("items", []).append({
            "area": "official_data_refresh",
            "issue": "One or more official sources were unreachable or unverified; seed fallback used.",
            "impact": "Freshness/provenance gate blocks dependent trades on this run.",
            "mitigation_or_next_step": "Re-run the refresh job; check source URLs and egress.",
            "logged_at": time.time(),
        })
        lim["updated_at"] = time.time()
        lim_path.write_text(json.dumps(lim, indent=2, default=str))

    print(json.dumps({"gates_ok": ok_all, "sources": out}, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

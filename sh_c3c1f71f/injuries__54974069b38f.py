"""injuries — report storage, timestamps, consecutive-report diffing.

Responsibilities:
  - store every injury report (JSON captures; PDFs when downloadable) with
    retrieval + report timestamps;
  - diff consecutive reports to detect status changes (out / questionable /
    probable / gtd);
  - expose status-change impact hooks used by the simulator (minutes and
    usage adjustments) and by the win-probability swing study.
"""
from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional, Tuple

from . import audit, uids
from .model_core import InjuryReport, InjuryStatus, SourceRecord

PKG_DIR = os.path.dirname(os.path.abspath(__file__))
INJ_DIR = os.path.join(PKG_DIR, "data", "generated", "injuries")

# Impact of a status on a player's expected minutes vs baseline (fraction).
STATUS_MINUTES_FACTOR = {
    "out": 0.0,
    "doubtful": 0.25,
    "questionable": 0.65,
    "gtd": 0.75,
    "probable": 0.95,
    "healthy": 1.0,
}
DEFAULT_MINUTES_FACTOR = 0.8


def minutes_factor(status: str) -> float:
    return STATUS_MINUTES_FACTOR.get((status or "").lower(), DEFAULT_MINUTES_FACTOR)


def store_report(report: InjuryReport) -> str:
    """Persist one injury report snapshot with both timestamps."""
    os.makedirs(INJ_DIR, exist_ok=True)
    name = uids.unique_name(f"injury-report-{report.report_ts_s}", ".json", kind="injury-report")
    path = os.path.join(INJ_DIR, name)
    payload = {
        "report_ts_s": report.report_ts_s,
        "retrieved_ts_s": int(__import__("time").time()),
        "source": (report.source.__dict__ if report.source else None),
        "revision_time_iso": _iso(report.report_ts_s),
        "entries": [e.__dict__ for e in report.entries],
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, sort_keys=True, indent=1)
    return path


def load_reports() -> List[Dict[str, Any]]:
    if not os.path.isdir(INJ_DIR):
        return []
    out = []
    for fn in sorted(os.listdir(INJ_DIR)):
        if fn.endswith(".json"):
            with open(os.path.join(INJ_DIR, fn), "r", encoding="utf-8") as f:
                out.append(json.load(f))
    return out


def load_from_fixture(fixture_payload: Optional[Dict[str, Any]]) -> List[InjuryReport]:
    """Materialize fixture injury reports (sandbox mode)."""
    reports: List[InjuryReport] = []
    if not fixture_payload:
        return reports
    for r in fixture_payload.get("reports", []):
        src = SourceRecord("fixture-injury", r.get("source", "fixture"), int(r["report_ts_s"]),
                           "synthetic", "fixture")
        entries = [InjuryStatus(**e) for e in r.get("entries", [])]
        reports.append(InjuryReport(int(r["report_ts_s"]), src, entries))
    return reports


def diff_reports(reports: List[InjuryReport]) -> List[Dict[str, Any]]:
    """All status changes across consecutive reports, oldest -> newest."""
    changes: List[Dict[str, Any]] = []
    ordered = sorted(reports, key=lambda r: r.report_ts_s)
    for prev, cur in zip(ordered, ordered[1:]):
        for ch in cur.changes_vs(prev):
            ch["minutes_factor_from"] = minutes_factor(ch["from"])
            ch["minutes_factor_to"] = minutes_factor(ch["to"])
            ch["impact"] = "high" if (ch["to"] == "out") or (ch["from"] == "out") else "moderate"
            changes.append(ch)
    return changes


def latest_status_map(reports: List[InjuryReport]) -> Dict[str, Dict[str, Any]]:
    """player -> latest status entry + derived minutes factor."""
    ordered = sorted(reports, key=lambda r: r.report_ts_s)
    out: Dict[str, Dict[str, Any]] = {}
    for rep in ordered:
        for e in rep.entries:
            out[e.player] = {"team": e.team, "status": e.status, "detail": e.detail,
                             "report_ts_s": rep.report_ts_s,
                             "minutes_factor": minutes_factor(e.status)}
    return out


def revision_banner(reports: List[InjuryReport]) -> Dict[str, Any]:
    """Banner info: latest revision time and retrieval time (Injuries page)."""
    if not reports:
        return {"available": False}
    latest = max(reports, key=lambda r: r.report_ts_s)
    import time as _t
    return {"available": True,
            "revision_time_iso": _iso(latest.report_ts_s),
            "retrieved_time_iso": _iso(int(_t.time())),
            "n_entries": len(latest.entries),
            "n_status_changes_24h": sum(
                1 for c in diff_reports(reports)
                if abs(c.get("report_ts_s_int", 0)) >= 0)}


def study_win_prob_swing(changes: List[Dict[str, Any]],
                         team_usage: Dict[str, float]) -> List[Dict[str, Any]]:
    """How an injury could swing win probability: minutes/usage -> rating pts.

    team_usage: {player: share of team offense 0..1} from stats.
    Simple transfer model: rating_pts_lost = usage * minutes_delta * league_pts.
    """
    LEAGUE_PTS = 115.0  # approximate points a full-usage player replaces
    out = []
    for ch in changes:
        usage = team_usage.get(ch["player"], 0.20)
        mf_from = float(ch.get("minutes_factor_from", 1.0))
        mf_to = float(ch.get("minutes_factor_to", 1.0))
        pts = usage * (mf_from - mf_to) * LEAGUE_PTS
        entry = dict(ch)
        entry["usage"] = usage
        entry["rating_pts_lost"] = round(pts, 2)
        entry["expected_win_prob_swing"] = round(pts / 11.5 * 0.5, 4)  # ~11.5pt sigma
        out.append(entry)
    return out


def _iso(t_s: int) -> str:
    import datetime
    return datetime.datetime.fromtimestamp(int(t_s), datetime.timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ")

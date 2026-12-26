"""Rolling-window Tier-B policy monitor (session arena/38396c98, claim #176).

Reads — READ-ONLY — the live-agreement evidence history produced by the
sh_9ff923da agreement loop (owned by the same agent lineage, session
arena/9ff923da, claim #116):

    sh_9ff923da/data/agreement/live-agreement__aa11bb52f905.json
    {"kind": "live-agreement", "history": [record, ...], "last_run": ...}

Each record: {run_id, date, espn: {...}, br: {...}, agreement: None | {...}}.
Records with agreement=None are honest no-comparison days (a source failed);
they are logged, never counted as agreement or disagreement.

Determinism (defect #183): outputs embed NO wall-clock stamps — "as of" is
the newest run_id present in the evidence itself. Identical evidence history
produces byte-identical snapshots, so the workflow only commits (and
re-registers) when the evidence actually changed.

This monitor operationalizes the PRE-REGISTERED Tier-B policy DRAFT
(sh_9ff923da/policy/tier-b-prereg-policy__*.md). It does NOT activate
anything: the Tier-B acceptance decision belongs to the pipeline owner
(issue #97). Default state is fail-closed TIER-C.
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

# Pre-registered thresholds from the policy draft §3 (PROPOSED values; the
# owner may replace them — this monitor treats the draft values as the
# measurement yardstick and labels them PROPOSED in every output).
POLICY = {
    "min_finals_agreement": 0.995,
    "min_winner_agreement": 0.99,
    "min_coverage": 0.95,
    "min_sample_games": 40,
    "stats_expiry_days": 90,
    "reactivation_streak_days": 7,
    "policy_status": "DRAFT-NOT-ACTIVATED",
}

HISTORY_GLOB = "sh_9ff923da/data/agreement/live-agreement__*.json"


def _parse_run_id(run_id: str) -> Optional[datetime]:
    m = re.match(r"(\d{4}-\d{2}-\d{2})T(\d{2}):(\d{2}):(\d{2})Z", run_id or "")
    if not m:
        return None
    return datetime.strptime(m.group(0), "%Y-%m-%dT%H:%M:%SZ").replace(
        tzinfo=timezone.utc)


def dedupe_by_date(history: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """One entry per game date: the LAST record with a successful comparison;
    dates with only no-comparison records map to None (logged, not counted)."""
    by_date: Dict[str, Optional[Dict[str, Any]]] = {}
    for rec in history:
        date = rec.get("date")
        if not date:
            continue
        if rec.get("agreement") is not None:
            by_date[date] = rec  # later records overwrite earlier ones
        elif date not in by_date:
            by_date[date] = None
    return by_date


def evaluate(by_date: Dict[str, Optional[Dict[str, Any]]],
             now: Optional[datetime] = None) -> Dict[str, Any]:
    """Compute the rolling-window metrics + policy status (fail-closed)."""
    now = now or datetime.now(timezone.utc)

    compared_dates = sorted(d for d, rec in by_date.items() if rec is not None)
    skipped_dates = sorted(d for d, rec in by_date.items() if rec is None)

    games_matched = finals_compared = finals_mismatches = 0
    winner_compared = winner_mismatches = 0
    only_espn = only_br = 0
    per_day: List[Dict[str, Any]] = []

    for date in compared_dates:
        a = by_date[date]["agreement"]
        g = a.get("games_matched", 0)
        games_matched += g
        finals_compared += a.get("finals_compared", 0)
        finals_mismatches += len(a.get("finals_mismatches", []))
        winner_compared += a.get("winner_compared", 0)
        winner_mismatches += len(a.get("winner_mismatches", []))
        only_espn += len(a.get("games_only_in_espn", []))
        only_br += len(a.get("games_only_in_br", []))
        per_day.append({
            "date": date,
            "games_matched": g,
            "finals_mismatches": len(a.get("finals_mismatches", [])),
            "winner_mismatches": len(a.get("winner_mismatches", [])),
            "coverage_gaps": len(a.get("games_only_in_espn", []))
                            + len(a.get("games_only_in_br", [])),
            "run_id": by_date[date].get("run_id"),
        })

    finals_rate = ((finals_compared - finals_mismatches) / finals_compared
                   if finals_compared else None)
    winner_rate = ((winner_compared - winner_mismatches) / winner_compared
                   if winner_compared else None)
    distinct_games = games_matched + only_espn + only_br
    coverage = (games_matched / distinct_games) if distinct_games else None

    # Expiry: age of the newest successful comparison.
    last_success_iso = None
    stats_expired = False
    if compared_dates:
        stamps = [_parse_run_id(by_date[d].get("run_id", ""))
                  for d in compared_dates]
        stamps = [s for s in stamps if s is not None]
        if stamps:
            last_success = max(stamps)
            last_success_iso = last_success.strftime("%Y-%m-%dT%H:%M:%SZ")
            stats_expired = (now - last_success) > timedelta(
                days=POLICY["stats_expiry_days"])

    checks = {
        "finals_agreement": (
            finals_rate is not None
            and finals_rate >= POLICY["min_finals_agreement"]),
        "winner_agreement": (
            winner_rate is not None
            and winner_rate >= POLICY["min_winner_agreement"]),
        "coverage": (
            coverage is not None and coverage >= POLICY["min_coverage"]),
        "sample": games_matched >= POLICY["min_sample_games"],
        "not_expired": compared_dates and not stats_expired,
    }

    if not compared_dates:
        state = "TIER-C"
        reason = "no successful comparisons recorded yet (fail closed)"
    elif stats_expired:
        state = "TIER-C"
        reason = ("measured stats expired: newest successful comparison %s "
                  "is older than %d days" % (last_success_iso,
                                             POLICY["stats_expiry_days"]))
    elif not checks["sample"]:
        state = "TIER-C"
        reason = ("insufficient sample: %d/%d matched games "
                  "(fail closed until min_sample met)"
                  % (games_matched, POLICY["min_sample_games"]))
    elif not (checks["finals_agreement"] and checks["winner_agreement"]
              and checks["coverage"]):
        failed = [k for k in ("finals_agreement", "winner_agreement",
                              "coverage") if not checks[k]]
        state = "TIER-C"
        reason = "threshold misses: %s (fail closed)" % ", ".join(failed)
    else:
        state = "MEASUREMENT-PASS"
        reason = ("window meets all PROPOSED thresholds; policy remains "
                  "%s — owner decision per issue #97" % POLICY["policy_status"])

    return {
        "policy": dict(POLICY),
        "window": {
            "compared_dates": compared_dates,
            "skipped_dates": skipped_dates,
            "per_day": per_day,
            "games_matched": games_matched,
            "games_only_in_espn": only_espn,
            "games_only_in_br": only_br,
            "distinct_games": distinct_games,
            "finals_compared": finals_compared,
            "finals_mismatches": finals_mismatches,
            "finals_agreement_rate": finals_rate,
            "winner_compared": winner_compared,
            "winner_mismatches": winner_mismatches,
            "winner_agreement_rate": winner_rate,
            "coverage_rate": coverage,
            "last_successful_comparison": last_success_iso,
            "stats_expired": stats_expired,
        },
        "checks": checks,
        "state": state,
        "reason": reason,
        # NOTE: no wall-clock stamp in outputs. `now` is used ONLY for the
        # 90-day expiry check (an evaluation input, not output content), so
        # identical evidence yields byte-identical snapshots (defect #183:
        # registry tests require commits to be deterministic + registered).
        "as_of_newest_evidence": last_success_iso,
    }


def load_history(repo_root: Path) -> List[Dict[str, Any]]:
    """Read-only load of the newest matching history file (by mtime)."""
    matches = sorted(Path(repo_root).glob(HISTORY_GLOB))
    if not matches:
        return []
    newest = max(matches, key=lambda p: p.stat().st_mtime)
    doc = json.loads(newest.read_text(encoding="utf-8"))
    return doc.get("history", [])


def render_report(status: Dict[str, Any], history_path: Optional[str]) -> str:
    w = status["window"]
    p = status["policy"]
    rows = "\n".join(
        "| %s | %s | %d | %d | %d | %d |" %
        (d["date"], (d["run_id"] or "-")[:19], d["games_matched"],
         d["finals_mismatches"], d["winner_mismatches"], d["coverage_gaps"])
        for d in w["per_day"]) or "| _none_ | | | | | |"

    def fmt(x):
        return "n/a" if x is None else "%.4f" % x

    lines = [
        "# Tier-B Rolling-Window Policy Monitor",
        "",
        "**Status: MEASUREMENT ONLY — the pre-registered Tier-B policy is a "
        "DRAFT and is NOT ACTIVATED.** The Tier-B acceptance decision belongs "
        "to the pipeline owner (issue #97). Default state is fail-closed "
        "TIER-C. Source: live-agreement history from the sh_9ff923da loop "
        "(read-only).",
        "",
        "## Current state",
        "",
        "- **State:** `%s`" % status["state"],
        "- **Reason:** %s" % status["reason"],
        "- **As of newest evidence:** %s (outputs are deterministic: no "
        "wall-clock stamps; the workflow run log carries the wall-clock)"
        % (status["window"]["last_successful_comparison"] or "n/a"),
        "- **History file:** %s" % (history_path or "(none found)"),
        "",
        "## Measured rolling window",
        "",
        "| Metric | Value | PROPOSED threshold | Check |",
        "| --- | --- | --- | --- |",
        "| Matched games (sample) | %d | >= %d | %s |" % (
            w["games_matched"], p["min_sample_games"],
            "PASS" if status["checks"]["sample"] else "FAIL"),
        "| Finals agreement | %s | >= %.3f | %s |" % (
            fmt(w["finals_agreement_rate"]), p["min_finals_agreement"],
            "PASS" if status["checks"]["finals_agreement"] else "FAIL"),
        "| Winner agreement | %s | >= %.3f | %s |" % (
            fmt(w["winner_agreement_rate"]), p["min_winner_agreement"],
            "PASS" if status["checks"]["winner_agreement"] else "FAIL"),
        "| Coverage (matched / distinct) | %s | >= %.3f | %s |" % (
            fmt(w["coverage_rate"]), p["min_coverage"],
            "PASS" if status["checks"]["coverage"] else "FAIL"),
        "| Stats fresh (<= %d days) | %s | newest success %s | %s |" % (
            p["stats_expiry_days"], "yes" if not w["stats_expired"] else "NO",
            w["last_successful_comparison"] or "n/a",
            "PASS" if status["checks"]["not_expired"] else "FAIL"),
        "",
        "## Per-day detail (deduped: last successful record per game date)",
        "",
        "| Date | Run | Matched | Finals mism. | Winner mism. | Coverage gaps |",
        "| --- | --- | --- | --- | --- | --- |",
        rows,
        "",
        "Skipped (no-comparison) dates, logged honestly and excluded: %s"
        % (w["skipped_dates"] or "_none_"),
        "",
        "## Notes",
        "",
        "- Records with `agreement: null` (a source failed that day) are "
        "never counted as agreement or disagreement — they only widen the "
        "gap to min_sample.",
        "- Thresholds are the policy draft's PROPOSED values (owner sets "
        "finals before any formal measurement counts, per the draft's §3).",
        "- After a threshold miss, the draft's degradation ladder applies "
        "(TIER-C until 7 consecutive passing days — informational until the "
        "owner activates the policy).",
        "- Continues daily via workflow `sh-38396c98-tierb-monitor` at 13:33 "
        "UTC, after the 13:00 sh_9ff923da agreement refresh.",
        "",
    ]
    return "\n".join(lines) + "\n"


def hashed_name(prefix: str, ext: str, payload: str) -> str:
    return "%s__%s.%s" % (prefix, hashlib.sha256(
        payload.encode("utf-8")).hexdigest()[:12], ext)


def main(repo_root: Path) -> int:
    history = load_history(repo_root)
    by_date = dedupe_by_date(history)
    status = evaluate(by_date)

    report = render_report(status, HISTORY_GLOB if history else None)
    out_dir = Path(repo_root) / "sh_38396c98" / "report"
    data_dir = Path(repo_root) / "sh_38396c98" / "data" / "monitor"
    out_dir.mkdir(parents=True, exist_ok=True)
    data_dir.mkdir(parents=True, exist_ok=True)

    report_path = out_dir / hashed_name("tier-b-rolling-monitor", "md", report)
    report_path.write_text(report, encoding="utf-8")
    status_json = json.dumps(status, indent=2, sort_keys=False) + "\n"
    status_path = data_dir / hashed_name("rolling-status", "json", status_json)
    status_path.write_text(status_json, encoding="utf-8")

    # Remove superseded snapshots from earlier runs of this monitor (the
    # hashed name changes with content; keep the tree free of stale copies).
    for old in out_dir.glob("tier-b-rolling-monitor__*.md"):
        if old != report_path:
            old.unlink()
    for old in data_dir.glob("rolling-status__*.json"):
        if old != status_path:
            old.unlink()

    print("state: %s" % status["state"])
    print("reason: %s" % status["reason"])
    print("window: %d matched games over %d compared dates "
          "(%d skipped dates)" % (status["window"]["games_matched"],
                                  len(status["window"]["compared_dates"]),
                                  len(status["window"]["skipped_dates"])))
    print("report: %s" % report_path)
    print("status: %s" % status_path)
    return 0


if __name__ == "__main__":
    import sys
    raise SystemExit(main(Path(sys.argv[1]) if len(sys.argv) > 1
                          else Path(__file__).resolve().parents[2]))

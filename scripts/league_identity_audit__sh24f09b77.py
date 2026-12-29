#!/usr/bin/env python3
"""Read-only cross-league audit of a stored legacy engine snapshot.

Session arena/24f09b77 / issue #312.  No network, database, ledger, order, or
source-artefact writes.  Corrected rows are derived into a separate file.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from core_identity_sh24f09b77 import build_results_feed, validate_final_result  # noqa: E402


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def display_path(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def atomic_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, sort_keys=True, default=str)
            handle.write("\n")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def audit(source: Path) -> tuple[dict, dict]:
    before = digest(source)
    state = json.loads(source.read_text(encoding="utf-8"))
    events = state.get("sports_events") or []
    original = state.get("results_feed") or []

    corrected = []
    rejected = []
    for event in events:
        try:
            corrected.extend(build_results_feed([event]))
        except (TypeError, ValueError) as exc:
            rejected.append({
                "event_id": event.get("event_id"),
                "league": event.get("league"),
                "reason": str(exc),
            })

    original_by_id = defaultdict(list)
    for row in original:
        original_by_id[str(row.get("event_id") or "")].append(row)
    comparisons = []
    for row in corrected:
        event_id = str(row.get("event_id") or "")
        candidates = original_by_id.get(event_id, [])
        comparison = {
            "event_id": event_id,
            "corrected_league": row.get("league"),
            "original_rows": len(candidates),
        }
        if len(candidates) == 1:
            old = candidates[0]
            comparison.update({
                "original_league": old.get("league"),
                "league_mismatch": old.get("league") != row.get("league"),
                "home_mismatch": old.get("home") != row.get("home"),
                "away_mismatch": old.get("away") != row.get("away"),
                "home_score_mismatch": str(old.get("home_score")) != str(row.get("home_score")),
                "away_score_mismatch": str(old.get("away_score")) != str(row.get("away_score")),
            })
        comparisons.append(comparison)

    league_by_abbr = defaultdict(set)
    for event in events:
        league = str(event.get("league") or "").upper()
        for side in ("home", "away"):
            abbr = str((event.get(side) or {}).get("abbr") or "").upper()
            if abbr:
                league_by_abbr[abbr].add(league)
    shared = {abbr: sorted(leagues) for abbr, leagues in league_by_abbr.items()
              if len(leagues) > 1}

    def pair_collisions(rows):
        pairs = defaultdict(list)
        for event in rows:
            home = str((event.get("home") or {}).get("abbr") or "").upper()
            away = str((event.get("away") or {}).get("abbr") or "").upper()
            league = str(event.get("league") or "").upper()
            if home and away:
                pairs[(away, home)].append({
                    "event_id": event.get("event_id"), "league": league,
                    "date": event.get("date"), "status": event.get("status"),
                })
        duplicate_groups = {pair: entries for pair, entries in pairs.items() if len(entries) > 1}
        return {
            "unique_pairs": len(pairs),
            "duplicate_pair_group_count": len(duplicate_groups),
            "cross_league_pairs": sum(
                len({entry["league"] for entry in entries}) > 1 for entries in pairs.values()),
            "examples": [
                {"away": pair[0], "home": pair[1], "events": entries}
                for pair, entries in duplicate_groups.items()
            ][:20],
        }

    finals = [e for e in events if "FINAL" in str(e.get("status") or "").upper()]
    validations = [validate_final_result(row) for row in corrected]
    mislabeled = [c for c in comparisons if c.get("league_mismatch")]
    summary = {
        "source_path": display_path(source),
        "source_sha256_before": before,
        "source_generated_at": state.get("generated_at"),
        "event_count": len(events),
        "final_event_count": len(finals),
        "original_result_count": len(original),
        "corrected_result_count": len(corrected),
        "rejected_event_count": len(rejected),
        "original_league_counts": dict(sorted(Counter(
            str(row.get("league") or "") for row in original).items())),
        "corrected_league_counts": dict(sorted(Counter(
            str(row.get("league") or "") for row in corrected).items())),
        "league_mismatch_count": len(mislabeled),
        "mislabeled_actual_league_counts": dict(sorted(Counter(
            str(row.get("corrected_league") or "") for row in mislabeled).items())),
        "missing_original_event_id_count": sum(c["original_rows"] == 0 for c in comparisons),
        "duplicate_original_event_id_count": sum(c["original_rows"] > 1 for c in comparisons),
        "home_mismatch_count": sum(bool(c.get("home_mismatch")) for c in comparisons),
        "away_mismatch_count": sum(bool(c.get("away_mismatch")) for c in comparisons),
        "home_score_mismatch_count": sum(bool(c.get("home_score_mismatch")) for c in comparisons),
        "away_score_mismatch_count": sum(bool(c.get("away_score_mismatch")) for c in comparisons),
        "valid_corrected_final_count": sum(v["ok"] for v in validations),
        "linescore_status_counts": dict(sorted(Counter(
            v["linescore_status"] for v in validations).items())),
        "shared_abbreviation_count": len(shared),
        "shared_abbreviations": dict(sorted(shared.items())),
        "all_event_pair_collisions": pair_collisions(events),
        "final_event_pair_collisions": pair_collisions(finals),
        "mode": "read-only derivation; no network, DB, ledger, source mutation, or orders",
    }
    report = {
        "audit_schema": "sh24f09b77-league-identity-v1",
        "derived_at": datetime.now(timezone.utc).isoformat(),
        "summary": summary,
        "rejected_events": rejected,
        "comparisons": comparisons,
    }
    corrected_payload = {
        "derivation_schema": "sh24f09b77-corrected-results-v1",
        "source_path": display_path(source),
        "source_sha256": before,
        "derived_at": report["derived_at"],
        "warning": "Derived audit copy only; not a live feed and not independently re-fetched.",
        "results_feed": corrected,
        "rejected_events": rejected,
    }
    after = digest(source)
    if after != before:
        raise RuntimeError("source artifact changed during read-only audit")
    report["summary"]["source_sha256_after"] = after
    report["summary"]["source_unchanged"] = True
    corrected_payload["source_sha256_verified_after"] = after
    return report, corrected_payload


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input", type=Path,
        default=ROOT / "data/league_identity_source_snapshot__sh24f09b77.json",
        help="stored snapshot to audit (defaults to the preserved original; use --input for newer snapshots)",
    )
    parser.add_argument("--output", type=Path, default=ROOT / "data/league_identity_audit__sh24f09b77.json")
    parser.add_argument("--corrected-output", type=Path,
                        default=ROOT / "data/league_identity_results__sh24f09b77.json")
    args = parser.parse_args()
    source = args.input.resolve()
    if source in (args.output.resolve(), args.corrected_output.resolve()):
        parser.error("output paths must differ from the source artifact")
    report, corrected = audit(source)
    atomic_json(args.output, report)
    atomic_json(args.corrected_output, corrected)
    print(json.dumps(report["summary"], indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

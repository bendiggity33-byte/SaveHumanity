#!/usr/bin/env python3
"""Read-only simulation duplicate census for #277/#293; never writes the DB."""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data/savehumanity.db"
OUT = ROOT / "data/simulation_duplicate_audit__sh24f09b77.json"
PIPELINE_KEY = ("game_id", "n_sims", "estimator_a_home_win", "estimator_b_home_win",
                "disagreement", "final_home_win")


def digest() -> str:
    return hashlib.sha256(DB.read_bytes()).hexdigest()


def key(row: dict, columns: tuple[str, ...]) -> tuple:
    return tuple(json.dumps(row[c], sort_keys=True, default=str) for c in columns)


def duplicate_stats(rows: list[dict], columns: tuple[str, ...]) -> tuple[dict, dict]:
    groups = defaultdict(list)
    for row in rows:
        groups[key(row, columns)].append(row)
    duplicates = [members for members in groups.values() if len(members) > 1]
    stats = {
        "key_columns": list(columns),
        "distinct_payloads": len(groups),
        "duplicate_groups": len(duplicates),
        "excess_rows": sum(len(members) - 1 for members in duplicates),
        "rows_in_duplicate_groups": sum(len(members) for members in duplicates),
        "group_size_counts": dict(sorted(Counter(len(members) for members in duplicates).items())),
    }
    return stats, groups


def main() -> int:
    before = digest()
    conn = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    columns = tuple(r[1] for r in conn.execute("PRAGMA table_info(simulations)"))
    rows = [dict(r) for r in conn.execute("SELECT * FROM simulations")]
    full_columns = tuple(c for c in columns if c not in ("id", "ts"))
    numeric_columns = tuple(c for c in full_columns if c != "notes")
    full, full_groups = duplicate_stats(rows, full_columns)
    numeric, numeric_groups = duplicate_stats(rows, numeric_columns)
    pipeline, pipeline_groups = duplicate_stats(rows, PIPELINE_KEY)

    by_game = defaultdict(list)
    for row in rows:
        by_game[row["game_id"]].append(row)
    numeric_per_game = {}
    pipeline_per_game = {}
    group_sizes_per_game = {}
    conflicting_fields_per_game = {}
    comparison_columns = tuple(c for c in numeric_columns if c != "game_id")
    for game_id, members in by_game.items():
        numeric_variants = defaultdict(list)
        pipeline_variants = defaultdict(list)
        for row in members:
            numeric_variants[key(row, comparison_columns)].append(row)
            pipeline_variants[key(row, tuple(c for c in PIPELINE_KEY if c != "game_id"))].append(row)
        numeric_per_game[str(game_id)] = len(numeric_variants)
        pipeline_per_game[str(game_id)] = len(pipeline_variants)
        group_sizes_per_game[str(game_id)] = sorted(
            (len(v) for v in pipeline_variants.values()), reverse=True)
        ordered = sorted(numeric_variants.values(), key=len, reverse=True)
        baseline = ordered[0][0]
        differing = set()
        for variant in ordered[1:]:
            for row in variant:
                differing.update(c for c in comparison_columns if row[c] != baseline[c])
        conflicting_fields_per_game[str(game_id)] = sorted(differing)
    split_numeric_groups = 0
    for members in numeric_groups.values():
        full_variants = {key(r, full_columns) for r in members}
        if len(full_variants) > 1:
            split_numeric_groups += 1

    # Reproduce the pipeline's absolute-tolerance self-join independently of
    # the exact-tuple grouping above.  Pair counts are not excess-row counts.
    tolerance_pairs = conn.execute(
        "SELECT COUNT(*) FROM simulations a JOIN simulations b ON a.id < b.id "
        "AND a.game_id=b.game_id AND a.n_sims=b.n_sims "
        "AND abs(a.estimator_a_home_win-b.estimator_a_home_win)<1e-12 "
        "AND abs(a.estimator_b_home_win-b.estimator_b_home_win)<1e-12 "
        "AND abs(a.disagreement-b.disagreement)<1e-12 "
        "AND abs(a.final_home_win-b.final_home_win)<1e-12").fetchone()[0]
    conn.close()
    after = digest()
    if before != after:
        raise RuntimeError("source DB changed during read-only audit")
    result = {
        "audit_schema": "sh24f09b77-simulation-duplicates-v1",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_db": "data/savehumanity.db",
        "source_db_sha256_before": before,
        "source_db_sha256_after": after,
        "source_db_unchanged": True,
        "mode": "SQLite mode=ro + PRAGMA query_only; no canonical code/DB edits",
        "row_count": len(rows),
        "game_count_including_null": len(by_game),
        "null_game_id_rows": sum(r["game_id"] is None for r in rows),
        "full_payload_excluding_id_ts": full,
        "numeric_payload_excluding_id_ts_notes": numeric,
        "pipeline_predicate_exact_stored_values": pipeline,
        "pipeline_tolerance_self_join_pair_count": tolerance_pairs,
        "numeric_groups_with_multiple_full_payload_variants": split_numeric_groups,
        "distinct_numeric_payloads_per_game": numeric_per_game,
        "distinct_pipeline_payloads_per_game": pipeline_per_game,
        "pipeline_group_sizes_per_game": group_sizes_per_game,
        "games_with_conflicting_numeric_payloads": sum(v > 1 for v in numeric_per_game.values()),
        "games_with_conflicting_pipeline_payloads": sum(v > 1 for v in pipeline_per_game.values()),
        "conflicting_numeric_fields_per_game": conflicting_fields_per_game,
        "interpretation": (
            "Full-payload and numeric dedup are different operations. Notes/provenance variation "
            "and conflicting n_sims/model values must be archived and reviewed; no rows were "
            "deleted or collapsed by this audit."),
        "handoff": "Issues #277 and #293; integration owner must review any migration on a DB copy.",
    }
    assert full["excess_rows"] == len(rows) - full["distinct_payloads"]
    assert numeric["excess_rows"] == len(rows) - numeric["distinct_payloads"]
    assert pipeline["excess_rows"] == len(rows) - pipeline["distinct_payloads"]
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

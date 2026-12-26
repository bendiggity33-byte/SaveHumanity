"""Artifact-integrity ordering regressions (session sh685652bf, 2026-12-25).

Defect pinned: CI reported a stale file_registry.json (724 recorded vs 826
actual files). Two causes, both in the pipeline's integration step:

1. The registry was hashed *before* the final ``pipeline_run`` ledger entry was
   appended. The ledger lives inside ``data/savehumanity.db``, which is itself
   a registered file, so the DB's recorded hash was always one write behind —
   the registry was stale the instant a run finished.
2. Each report run deleted the previous content-addressed snapshot
   (keep-latest-only), churning +/-9 registered files per cycle and destroying
   audit evidence that the tamper-evident ledger depends on.

No network, no credentials; every write lands under tmp_path. The DB is placed
*inside* the artifact root to mirror the Actions layout (ROOT/data/*.db).
"""
import json
from pathlib import Path

import pytest

from savehumanity import db as dbmod
from savehumanity.config import Config
from savehumanity.ids import build_registry
from savehumanity.ledger import verify_chain
from savehumanity.pipeline import run_pipeline
from savehumanity.reports import SNAPSHOT_RETENTION, generate_all_reports


@pytest.fixture
def env(tmp_path):
    """artifact_root == where the DB lives, exactly like the repo/Actions run."""
    root = tmp_path / "artifacts"
    (root / "data").mkdir(parents=True)
    return root, root / "data" / "savehumanity.db"


def _load(path: Path) -> dict:
    return json.loads(path.read_text())


def test_seed_run_leaves_registry_matching_tree(env):
    root, db_path = env
    summary = run_pipeline(mode="seed", db_path=db_path, cfg=Config.from_env(),
                           kalshi_client=None, artifact_root=root)
    assert summary["signals"] > 0, summary

    registry = root / "file_registry.json"
    assert registry.exists(), "pipeline must publish the content-addressed registry"
    assert not summary["file_registry_collisions"], summary["file_registry_collisions"]

    recorded = {r["path"]: r["sha256"] for r in _load(registry)["files"]}
    fresh = {r["path"]: r["sha256"] for r in build_registry(root)["files"]}
    assert "data/savehumanity.db" in recorded, "the DB must be registered"
    assert recorded == fresh, (
        "registry is stale relative to the tree the run just wrote: "
        f"only-in-registry={sorted(set(recorded) - set(fresh))} "
        f"only-in-tree={sorted(set(fresh) - set(recorded))} "
        f"hash-mismatch={sorted(p for p in set(recorded) & set(fresh) if recorded[p] != fresh[p])}"
    )


def test_ledger_still_verifies_after_run(env):
    root, db_path = env
    run_pipeline(mode="seed", db_path=db_path, cfg=Config.from_env(),
                 kalshi_client=None, artifact_root=root)
    conn = dbmod.connect(db_path)
    try:
        assert verify_chain(conn)["ok"], "sealed hash chain must stay valid across runs"
        assert conn.execute("SELECT COUNT(*) c FROM ledger").fetchone()["c"] > 0
    finally:
        conn.close()


def test_report_snapshots_are_append_only(tmp_path):
    conn = dbmod.connect(tmp_path / "reports.db")
    cfg = Config.from_env()
    out = tmp_path / "reports"
    generate_all_reports(conn, cfg, out)
    first = sorted(p.name for p in (out / "snapshots").glob("RANKINGS__sh-*.md"))
    assert len(first) == 1

    dbmod.log_limitation(conn, "ordering", "content changed", "no impact",
                         "verify append-only snapshots", "closed")
    generate_all_reports(conn, cfg, out)
    second = sorted(p.name for p in (out / "snapshots").glob("RANKINGS__sh-*.md"))
    assert set(first) <= set(second), "a published snapshot was deleted by a later run"
    for name in first:
        assert (out / "snapshots" / name).exists()
    conn.close()


def test_snapshot_retention_bounds_disk_but_keeps_history(tmp_path):
    conn = dbmod.connect(tmp_path / "retention.db")
    cfg = Config.from_env()
    out = tmp_path / "reports"
    for i in range(SNAPSHOT_RETENTION + 5):
        dbmod.log_limitation(conn, "retention", f"cut {i}", "no impact", "bounded history", "open")
        generate_all_reports(conn, cfg, out)
    kept = list((out / "snapshots").glob("LIMITATIONS__sh-*.md"))
    assert len(kept) == SNAPSHOT_RETENTION, (
        f"expected the retention window ({SNAPSHOT_RETENTION}) to be full, got {len(kept)}")
    assert len({p.read_bytes() for p in kept}) == len(kept), "snapshots must be distinct cuts"
    conn.close()

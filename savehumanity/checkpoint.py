"""Safe SQLite checkpoint / recovery procedure (Priority 3).

The canonical DB (``data/savehumanity.db``) is both the working store
and committed evidence. A bad cycle, a partial write, or a botched
merge can corrupt it — and because workflows commit it back, the
damage propagates. This module provides the missing safety primitive:

    python -m savehumanity.checkpoint create --db data/savehumanity.db
    python -m savehumanity.checkpoint verify --checkpoint <file>
    python -m savehumanity.checkpoint restore --checkpoint <file> --db <target>

* ``create`` uses SQLite's online-backup API (consistent snapshot even
  if a writer is active), writes ``<db>.checkpoint-<UTC>.db`` plus a
  ``<...>.manifest.json`` (SHA-256 of DB + ledger head + row counts +
  schema version), and REFUSES to overwrite an existing checkpoint.
* ``verify`` re-hashes the checkpoint DB and checks the manifest;
  with ``--check-ledger`` it also re-verifies the tamper-evident
  ledger chain inside the checkpoint when a ledger table exists.
* ``restore`` copies a VERIFIED checkpoint over a target path
  (``--force`` required; the target's current file is first preserved
  as ``<target>.pre-restore-<UTC>`` so a restore is itself reversible).

Checkpoints are operator/runner artifacts, not committed data: the
canonical workflow uploads the pre-run checkpoint as a workflow
artifact instead of committing 40 MB of duplicate DB to git.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _stamp(ts: float | None = None) -> str:
    return datetime.fromtimestamp(ts or time.time(), tz=timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _db_facts(db_path: Path) -> dict:
    facts: dict = {"tables": {}}
    try:
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        try:
            tables = [r[0] for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
            facts["tables"] = {
                t: conn.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0] for t in tables}
            if "meta" in tables:
                row = conn.execute(
                    "SELECT value FROM meta WHERE key='schema_version'").fetchone()
                facts["schema_version"] = row[0] if row else None
            if "ledger" in tables:
                head = conn.execute(
                    "SELECT entry_hash FROM ledger ORDER BY seq DESC LIMIT 1").fetchone()
                facts["ledger_entries"] = facts["tables"].get("ledger", 0)
                facts["ledger_head_hash"] = head[0] if head else None
        finally:
            conn.close()
    except Exception as e:  # keep the manifest honest about unreadable DBs
        facts["error"] = f"{type(e).__name__}: {e}"
    return facts


def create_checkpoint(db_path: str | Path, out_dir: str | Path | None = None,
                      *, ts: float | None = None) -> dict:
    """Create a verified checkpoint of ``db_path``. Never overwrites."""
    src = Path(db_path)
    if not src.exists():
        raise FileNotFoundError(f"checkpoint source does not exist: {src}")
    out_dir = Path(out_dir) if out_dir else src.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = _stamp(ts)
    dest = out_dir / f"{src.stem}.checkpoint-{stamp}{src.suffix}"
    if dest.exists():
        raise FileExistsError(f"checkpoint already exists (refusing to overwrite): {dest}")
    # Online backup API: consistent snapshot without locking writers out.
    sconn = sqlite3.connect(str(src))
    try:
        dconn = sqlite3.connect(str(dest))
        try:
            with dconn:
                sconn.backup(dconn)
        finally:
            dconn.close()
    finally:
        sconn.close()
    facts = _db_facts(dest)
    manifest = {
        "kind": "savehumanity_checkpoint",
        "version": 1,
        "created_at_utc": datetime.fromtimestamp(ts or time.time(), tz=timezone.utc).isoformat(),
        "source_db": str(src),
        "checkpoint_db": str(dest),
        "size_bytes": dest.stat().st_size,
        "sha256": _sha256_file(dest),
        **facts,
    }
    manifest_path = dest.with_suffix(dest.suffix + ".manifest.json")
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    manifest["manifest_path"] = str(manifest_path)
    return manifest


def verify_checkpoint(checkpoint_path: str | Path, *, manifest_path: str | Path | None = None,
                      check_ledger: bool = False) -> dict:
    """Verify a checkpoint DB against its manifest (hash + row counts)."""
    ckpt = Path(checkpoint_path)
    result: dict = {"checkpoint": str(ckpt), "ok": False, "errors": []}
    if not ckpt.exists():
        result["errors"].append(f"checkpoint missing: {ckpt}")
        return result
    mpath = Path(manifest_path) if manifest_path else ckpt.with_suffix(ckpt.suffix + ".manifest.json")
    if not mpath.exists():
        result["errors"].append(f"manifest missing: {mpath}")
        return result
    manifest = json.loads(mpath.read_text())
    actual_sha = _sha256_file(ckpt)
    result["manifest"] = manifest
    if actual_sha != manifest.get("sha256"):
        result["errors"].append(
            f"sha256 mismatch: file {actual_sha} != manifest {manifest.get('sha256')}")
    facts = _db_facts(ckpt)
    if facts.get("tables") != manifest.get("tables"):
        result["errors"].append("table row-count mismatch vs manifest")
    if manifest.get("ledger_head_hash") and facts.get("ledger_head_hash") != manifest["ledger_head_hash"]:
        result["errors"].append("ledger head hash mismatch vs manifest")
    if check_ledger and "ledger" in facts.get("tables", {}):
        if facts.get("ledger_entries", 0) > 0:
            try:
                from .ledger import verify_chain
                conn = sqlite3.connect(f"file:{ckpt}?mode=ro", uri=True)
                conn.row_factory = sqlite3.Row
                try:
                    v = verify_chain(conn)
                finally:
                    conn.close()
                result["ledger_chain"] = v
                if not v["ok"]:
                    result["errors"].append(f"ledger chain broken: {v['reason']}")
            except Exception as e:
                result["errors"].append(f"ledger verify failed: {e}")
    result["ok"] = not result["errors"]
    return result


def restore_checkpoint(checkpoint_path: str | Path, target_db: str | Path, *,
                       force: bool = False, ts: float | None = None) -> dict:
    """Restore a VERIFIED checkpoint over ``target_db`` (reversibly)."""
    if not force:
        raise ValueError("restore requires force=True (pass --force): it overwrites the target DB")
    ckpt = Path(checkpoint_path)
    target = Path(target_db)
    v = verify_checkpoint(ckpt, check_ledger=True)
    if not v["ok"]:
        raise ValueError(f"refusing to restore unverified checkpoint: {v['errors']}")
    preserved = None
    if target.exists():
        preserved = target.parent / f"{target.name}.pre-restore-{_stamp(ts)}"
        if preserved.exists():
            raise FileExistsError(f"preservation copy already exists: {preserved}")
        shutil.copy2(target, preserved)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ckpt, target)
    return {"restored_from": str(ckpt), "target": str(target),
            "preserved_previous": str(preserved) if preserved else None,
            "sha256": _sha256_file(target)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m savehumanity.checkpoint", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("create", help="checkpoint a DB (online backup + manifest)")
    c.add_argument("--db", default="data/savehumanity.db")
    c.add_argument("--out-dir", default=None)
    v = sub.add_parser("verify", help="verify a checkpoint against its manifest")
    v.add_argument("--checkpoint", required=True)
    v.add_argument("--check-ledger", action="store_true")
    r = sub.add_parser("restore", help="restore a verified checkpoint over a target DB")
    r.add_argument("--checkpoint", required=True)
    r.add_argument("--db", required=True, help="target DB path to overwrite")
    r.add_argument("--force", action="store_true")
    args = ap.parse_args(argv)
    if args.cmd == "create":
        m = create_checkpoint(args.db, args.out_dir)
        print(json.dumps({k: m[k] for k in ("checkpoint_db", "manifest_path", "sha256", "size_bytes")}, indent=2))
        return 0
    if args.cmd == "verify":
        res = verify_checkpoint(args.checkpoint, check_ledger=args.check_ledger)
        print(json.dumps({k: res.get(k) for k in ("checkpoint", "ok", "errors", "ledger_chain")}, indent=2))
        return 0 if res["ok"] else 1
    if args.cmd == "restore":
        try:
            res = restore_checkpoint(args.checkpoint, args.db, force=args.force)
        except (ValueError, FileExistsError) as e:
            print(f"restore refused: {e}", file=sys.stderr)
            return 2
        print(json.dumps(res, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

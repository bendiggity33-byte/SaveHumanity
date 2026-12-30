"""Tamper-evident hash-chained ledger + strategy pre-registrations.

Every published pick is hashed and appended BEFORE tip-off (ts recorded);
after settlement the chain is re-verified end-to-end. Any edit, deletion or
reordering breaks the chain and ``verify_chain`` reports the first bad seq.
Pre-registration freezes signal/thresholds/universe/settlement-rule per
strategy before its first bet; the frozen payload hash is stored with the
strategy so later threshold edits are detectable."""
from __future__ import annotations

import hashlib
import json
import time

GENESIS = "0" * 64


def _entry_hash(prev_hash: str, ts: float, kind: str, payload: str) -> str:
    material = f"{prev_hash}|{ts:.6f}|{kind}|{payload}".encode("utf-8")
    return hashlib.sha256(material).hexdigest()


def append_entry(conn, kind: str, payload_obj, ts: float | None = None) -> dict:
    ts = time.time() if ts is None else ts
    payload = json.dumps(payload_obj, sort_keys=True, default=str)
    # Serialize chain appends across concurrent writers (15+ agents /
    # overlapping workflows): without holding the write lock between
    # reading the chain tip and inserting, two writers can both read the
    # same prev_hash and fork the tamper-evident chain. BEGIN IMMEDIATE
    # takes the reserved lock up front; busy_timeout makes rivals wait.
    # If the caller already holds a transaction (their earlier writes in
    # this call stack hold the reserved lock), we join it and preserve the
    # historical commit-at-end behavior.
    _own_txn = getattr(conn, "in_transaction", True) is False
    if _own_txn:
        conn.execute("BEGIN IMMEDIATE")
    try:
        last = conn.execute("SELECT entry_hash FROM ledger ORDER BY seq DESC LIMIT 1").fetchone()
        prev = last["entry_hash"] if last else GENESIS
        h = _entry_hash(prev, ts, kind, payload)
        cur = conn.execute(
            "INSERT INTO ledger(ts,kind,payload,prev_hash,entry_hash) VALUES(?,?,?,?,?)",
            (ts, kind, payload, prev, h))
    except Exception:
        if _own_txn:
            conn.rollback()
        raise
    conn.commit()
    return {"seq": cur.lastrowid, "ts": ts, "kind": kind, "payload": payload,
            "prev_hash": prev, "entry_hash": h}


def verify_chain(conn) -> dict:
    """Recompute every hash. Returns {ok, entries, first_bad_seq, reason}."""
    rows = conn.execute("SELECT * FROM ledger ORDER BY seq ASC").fetchall()
    prev = GENESIS
    for r in rows:
        if r["prev_hash"] != prev:
            return {"ok": False, "entries": len(rows), "first_bad_seq": r["seq"],
                    "reason": f"prev_hash mismatch at seq {r['seq']}"}
        expect = _entry_hash(r["prev_hash"], r["ts"], r["kind"], r["payload"])
        if expect != r["entry_hash"]:
            return {"ok": False, "entries": len(rows), "first_bad_seq": r["seq"],
                    "reason": f"entry_hash mismatch at seq {r['seq']}"}
        prev = r["entry_hash"]
    return {"ok": True, "entries": len(rows), "first_bad_seq": None, "reason": ""}


def export_ledger_jsonl(conn, path) -> dict:
    """Write the hash-chained ledger to an append-only TEXT mirror (#182).

    The canonical GitHub Actions commit step historically rebased a binary
    SQLite DB over a fast-moving ``main``; binary conflicts made every
    retry fail and one live cycle's artifacts were lost entirely. The DB
    stays the working store, but this deterministic text export (one JSON
    object per ledger seq, in chain order) is committed alongside it: even
    if the binary DB push fails, the tamper-evident audit trail — every
    published pick hash before tip and every settlement after — survives
    in git as diffable text that can be re-imported and re-verified with
    ``verify_chain`` semantics (hashes recomputed here on export; a broken
    chain raises instead of exporting a false trail).
    """
    from pathlib import Path as _P
    v = verify_chain(conn)
    if not v["ok"]:
        raise ValueError(f"refusing to export broken ledger chain: {v}")
    rows = conn.execute(
        "SELECT seq, ts, kind, payload, prev_hash, entry_hash FROM ledger ORDER BY seq ASC"
    ).fetchall()
    p = _P(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(dict(r), sort_keys=True) + "\n")
    return {"path": p.as_posix(), "entries": len(rows), "head_hash": rows[-1]["entry_hash"] if rows else GENESIS}


def freeze_preregistration(conn, strategy_id: str, spec: dict) -> dict:
    payload = json.dumps(spec, sort_keys=True, default=str)
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    existing = conn.execute(
        "SELECT payload_sha256 FROM preregistrations WHERE strategy_id=?",
        (strategy_id,)).fetchone()
    if existing and existing["payload_sha256"] != digest:
        raise ValueError(
            f"strategy {strategy_id!r} already frozen with a different spec; "
            "create a new strategy_id for changed thresholds (versioned strategies).")
    ts = time.time()
    conn.execute(
        "INSERT OR REPLACE INTO preregistrations(strategy_id,frozen_at,payload,payload_sha256) "
        "VALUES(?,?,?,?)", (strategy_id, ts, payload, digest))
    conn.commit()
    append_entry(conn, "preregistration", {"strategy_id": strategy_id, "sha256": digest}, ts=ts)
    return {"strategy_id": strategy_id, "frozen_at": ts, "sha256": digest}


def publish_pick_hash(conn, pick: dict) -> dict:
    """Hash a pick and append it to the ledger BEFORE the event starts."""
    digest = hashlib.sha256(
        json.dumps(pick, sort_keys=True, default=str).encode("utf-8")).hexdigest()
    entry = append_entry(conn, "pick", {"pick_sha256": digest, **pick})
    return {"pick_sha256": digest, **entry}

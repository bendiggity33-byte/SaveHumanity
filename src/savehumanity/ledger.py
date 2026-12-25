"""Tamper-evident sealed ledger: hash-chain picks BEFORE tip, verify AFTER settlement."""
from __future__ import annotations
import json, sqlite3, time, uuid
from .db import jdump
from .strategy import sha256_hex

def last_chain_hash(c: sqlite3.Connection) -> str:
    row = c.execute("SELECT chain_hash FROM picks ORDER BY sealed_epoch DESC LIMIT 1").fetchone()
    return row["chain_hash"] if row else "0" * 64

def seal_pick(c: sqlite3.Connection, pick: dict) -> dict:
    pick_id = pick.get("pick_id") or ("pick-" + uuid.uuid4().hex[:12])
    payload = jdump({k: pick.get(k) for k in sorted(pick) if k not in ("pick_id",)})
    payload_hash = sha256_hex(payload)
    prev = last_chain_hash(c)
    chain = sha256_hex(prev + "|" + payload_hash)
    now = pick.get("sealed_epoch") or time.time()
    c.execute("""INSERT OR REPLACE INTO picks(pick_id,sealed_epoch,tip_epoch,league,event_key,market_ticker,side,
        model_prob,market_prob,prob_a,prob_b,disagreement,ev,stake_units,strategy_id,payload,payload_sha256,prev_hash,chain_hash,surface)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (pick_id, now, pick.get("tip_epoch"), pick.get("league"), pick.get("event_key"), pick.get("market_ticker"),
         pick.get("side"), pick.get("model_prob"), pick.get("market_prob"), pick.get("prob_a"), pick.get("prob_b"),
         pick.get("disagreement"), pick.get("ev"), pick.get("stake_units"), pick.get("strategy_id"),
         payload, payload_hash, prev, chain, pick.get("surface", "bet")))
    c.commit()
    return {"pick_id": pick_id, "payload_sha256": payload_hash, "chain_hash": chain, "prev_hash": prev, "sealed_epoch": now}

def verify_chain(c: sqlite3.Connection) -> dict:
    rows = c.execute("SELECT * FROM picks ORDER BY sealed_epoch ASC, rowid ASC").fetchall()
    prev, ok, bad = "0" * 64, True, []
    for r in rows:
        ph = sha256_hex(r["payload"])
        ch = sha256_hex(prev + "|" + ph)
        if ph != r["payload_sha256"] or ch != r["chain_hash"] or r["prev_hash"] != prev:
            ok = False; bad.append(r["pick_id"])
        prev = r["chain_hash"]
    return {"ok": ok, "count": len(rows), "broken_at": bad[:5], "head_hash": prev}

def verify_pick_before_tip(c: sqlite3.Connection, pick_id: str) -> bool:
    r = c.execute("SELECT sealed_epoch,tip_epoch FROM picks WHERE pick_id=?", (pick_id,)).fetchone()
    if not r: return False
    return r["tip_epoch"] is None or r["sealed_epoch"] < r["tip_epoch"]

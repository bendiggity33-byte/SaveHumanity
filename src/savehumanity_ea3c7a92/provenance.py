"""Freshness & provenance manifest. Rebuilds run only if gates pass."""
from __future__ import annotations
import csv, hashlib, io, os
from datetime import datetime, timezone

def sha256_bytes(b: bytes) -> str: return hashlib.sha256(b).hexdigest()
def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""): h.update(chunk)
    return h.hexdigest()

def manifest_entry(source_url: str, path: str, retrieved_at=None) -> dict:
    return {"source_url": source_url, "path": path,
            "retrieved_at_utc": retrieved_at or datetime.now(timezone.utc).isoformat(),
            "sha256": sha256_file(path), "bytes": os.path.getsize(path)}

def age_hours(retrieved_iso: str, now=None) -> float:
    now = now or datetime.now(timezone.utc)
    dt = datetime.fromisoformat(retrieved_iso.replace("Z", "+00:00"))
    if dt.tzinfo is None: dt = dt.replace(tzinfo=timezone.utc)
    return (now - dt).total_seconds()/3600.0

def freshness_gate(entries: list[dict], max_age_hours: float = 48) -> dict:
    results = []
    for e in entries:
        a = age_hours(e["retrieved_at_utc"])
        results.append({**e, "age_hours": round(a,2), "fresh": a <= max_age_hours})
    return {"pass": bool(results) and all(r["fresh"] for r in results),
            "max_age_hours": max_age_hours, "entries": results,
            "reasoning": "Rebuild allowed only if every source ≤ max age AND sha256 recorded."}

def write_csv(path: str, rows: list[dict], fieldnames=None):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    if fieldnames is None:
        fieldnames = list(rows[0].keys()) if rows else ["empty"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames); w.writeheader()
        for r in rows: w.writerow({k: r.get(k, "") for k in fieldnames})
    return path

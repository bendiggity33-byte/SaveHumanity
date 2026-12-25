#!/usr/bin/env python3
"""Freeze pre-registration files: write <file>.sha256 sidecars and append to
strategies/prereg/PREREG_INDEX.csv. Run BEFORE first demo bet per strategy.
A changed prereg file = new version required; editing a frozen file changes
its hash and breaks the index — that is the tamper-evidence working as intended."""
import csv, hashlib, os, sys
ROOT = os.path.join(os.path.dirname(__file__), "..", "strategies", "prereg")
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(8192), b""): h.update(c)
    return h.hexdigest()
rows = []
for fn in sorted(os.listdir(ROOT)):
    if fn.endswith(".json"):
        p = os.path.join(ROOT, fn); s = sha(p)
        with open(p + ".sha256", "w") as f: f.write(s + "\n")
        rows.append({"file": fn, "sha256": s})
with open(os.path.join(ROOT, "PREREG_INDEX.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["file", "sha256"]); w.writeheader(); w.writerows(rows)
print(f"froze {len(rows)} preregistrations")
for r in rows: print(r["file"], r["sha256"][:16] + "…")

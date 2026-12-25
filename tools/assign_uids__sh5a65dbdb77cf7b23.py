"""Unique-identifier file naming (Windows-safe, parallel-project proof).

UID: assign_uids__sh5a65dbdb77cf7b23
Scheme: <slug>__sh<16 hex>.ext where hex = sha256("savehumanity-v1:<slug>")[:16].
- Only [a-z0-9_], hyphens avoided in code stems, no Windows-forbidden chars
  (<>:"/\\|?*), no trailing dots/spaces, total name << 255 chars.
- The namespace ("savehumanity-v1") makes collisions with parallel projects
  working on the same topic effectively impossible (different namespace ->
  different hash for the same slug), while remaining deterministic.
- Platform-required exceptions (documented in FILE_MANIFEST.json): README.md,
  SUPREME_MASTER_RESEARCH_LINKS.md, index.html (Pages entry), requirements.txt,
  .github/* directory structure, data append-only stores (audit_log.json,
  sealed_ledger.jsonl, official_finals_feed.csv) whose paths are hard-coded in
  workflows/pipeline.
Run: python3 tools/assign_uids__sh5a65dbdb77cf7b23.py  -> writes FILE_MANIFEST.json
"""
import hashlib, json, os, re, sys

NS = "savehumanity-v1"
EXCEPTIONS = {"README.md", "SUPREME_MASTER_RESEARCH_LINKS.md", "index.html", "requirements.txt",
              "FILE_MANIFEST.json", "audit_log.json", "sealed_ledger.jsonl", "official_finals_feed.csv",
              "dedupe_store.json", "collection_log.json", "suggestions.json", "kalshi_auth_check_latest.json",
              "seed_snapshot.json", "price_time_snapshots.jsonl"}
FORBIDDEN = set('<>:"/\\|?*')

def uid_for(slug):
    return hashlib.sha256(f"{NS}:{slug}".encode()).hexdigest()[:16]

def expected_name(path):
    base = os.path.basename(path)
    if base in EXCEPTIONS or base.startswith("."): return base
    stem, dot, ext = base.partition(".")
    # strip existing __sh<hex> suffix if present
    stem = re.sub(r"__sh[0-9a-f]{16}$", "", stem)
    return f"{stem}__sh{uid_for(stem.upper()) if False else uid_for(stem)}{dot+ext if dot else ''}"

def check_windows_safe(name):
    return not any(c in FORBIDDEN for c in name) and not name.endswith((".", " ")) and len(name) < 200

def main(root="."):
    rows = []
    for dirpath, dirs, files in os.walk(root):
        if ".git" in dirpath or "__pycache__" in dirpath: continue
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules")]
        for f in files:
            p = os.path.join(dirpath, f)
            exp = expected_name(p)
            rows.append({"path": p.replace("\\", "/"), "expected_uid_name": exp,
                         "conforms": exp == f, "windows_safe": check_windows_safe(f)})
    manifest = {"namespace": NS, "scheme": "<slug>__sh<sha256(namespace:slug)[:16]>.<ext>",
                "exceptions": sorted(EXCEPTIONS), "files": rows}
    with open(os.path.join(root, "FILE_MANIFEST.json"), "w") as fh:
        json.dump(manifest, fh, indent=2, sort_keys=True)
    bad = [r for r in rows if not r["conforms"] and not r["path"].endswith("FILE_MANIFEST.json")]
    print(f"Files: {len(rows)} | non-conforming (rename candidates/exceptions to review): {len(bad)}")
    for r in bad[:40]: print(" ", r["path"], "->", r["expected_uid_name"])
    return 1 if any(not r["windows_safe"] for r in rows) else 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else "."))

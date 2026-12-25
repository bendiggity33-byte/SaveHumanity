"""Windows-safe unique file naming.
Scheme:  stem__<first 16 hex of sha256(content)>__<first 8 hex of sha256(path)>.ext
- Only [A-Za-z0-9._-] characters; no <>:"/\\|?* ; no trailing dot/space.
- Reserved DOS names (CON, PRN, AUX, NUL, COM1..) get a leading '_' guard.
- Total name capped < 200 chars (Windows 255 limit), safe to download on Windows.
Canonical source files keep readable names (tooling/GitHub Pages entrypoints
require e.g. index.html); this module produces a hashed EXPORT set with a
registry CSV mapping original <-> hashed name. Renaming in-place would break
Pages/tooling links — flagged in docs/13 with this rationale.
"""
from __future__ import annotations
import csv, hashlib, os, re, shutil

RESERVED = {"CON","PRN","AUX","NUL"} | {f"COM{i}" for i in range(1,10)} | {f"LPT{i}" for i in range(1,10)}
SAFE_RE = re.compile(r'^[A-Za-z0-9._-]+$')

def content_hash(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(8192), b""): h.update(c)
    return h.hexdigest()

def hashed_name(path: str, root: str = ".") -> str:
    base = os.path.basename(path)
    stem, ext = os.path.splitext(base)
    ch = content_hash(path)[:16]
    ph = hashlib.sha256(os.path.relpath(path, root).encode()).hexdigest()[:8]
    stem = re.sub(r'[^A-Za-z0-9._-]', '_', stem)[:60].rstrip(". ")
    if stem.upper() in RESERVED: stem = "_" + stem
    name = f"{stem}__{ch}__{ph}{ext.lower()}"
    return name[:200]

def is_windows_safe(name: str) -> bool:
    stem = os.path.splitext(name)[0].split("__")[0]
    return bool(SAFE_RE.match(name)) and stem.upper() not in RESERVED and len(name) < 200 and not name.endswith((".", " "))

def export_hashed(src_root: str, dest_root: str, exclude_dirs=(".git","__pycache__","node_modules")) -> list[dict]:
    rows = []
    for dirpath, dirs, files in os.walk(src_root):
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        rel_dir = os.path.relpath(dirpath, src_root)
        for fn in files:
            if fn == "FILE_HASH_REGISTRY.csv": continue
            src = os.path.join(dirpath, fn)
            new = hashed_name(src, src_root)
            dest_dir = dest_root if rel_dir == "." else os.path.join(dest_root, rel_dir)
            os.makedirs(dest_dir, exist_ok=True)
            dest = os.path.join(dest_dir, new)
            shutil.copy2(src, dest)
            rows.append({"original_relative_path": os.path.relpath(src, src_root),
                         "hashed_file_name": new, "windows_safe": is_windows_safe(new),
                         "sha256_full": content_hash(src), "bytes": os.path.getsize(src)})
    os.makedirs(dest_root, exist_ok=True)
    with open(os.path.join(dest_root, "FILE_HASH_REGISTRY.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["original_relative_path"]); w.writeheader()
        for r in rows: w.writerow(r)
    return rows

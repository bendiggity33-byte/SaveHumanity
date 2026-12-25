#!/usr/bin/env python3
"""Unique file identifiers: stable ID = sha256(repo-relative path)[:12] (Windows-safe [a-z0-9]).
Generated artifacts additionally carry content-hash suffixes (see reports naming).
Writes docs/FILE_IDENTIFIERS.md mapping every file -> ID + suggested download-safe name
(name.<id>.ext). Code files keep importable names; ID is the collision-proof identifier
across parallel projects. Run: python scripts/file_identifiers.py"""
import hashlib, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
def fid(rel: str) -> str: return hashlib.sha256(rel.encode()).hexdigest()[:12]
def main():
    files = [p.relative_to(ROOT).as_posix() for p in sorted(ROOT.rglob("*"))
             if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts and ".pytest_cache" not in p.parts
             and p.name != "FILE_IDENTIFIERS.md"]
    lines = ["# File Identifiers — SaveHumanity (Windows-safe, collision-resistant)", "",
             "ID = first 12 hex of sha256(repo-relative path). Download-safe renamed form: `name.<id>.ext`",
             "(only `[a-z0-9._-]`; no reserved Windows device names, no trailing dots/spaces, <240 chars).",
             "Code/layout-required filenames keep their names so imports/workflows/Pages keep working;",
             "generated artifacts created by the pipeline embed the *content* sha256[:12] in their filenames.", "",
             "| File | File-ID | Download-safe name |", "|---|---|---|"]
    for f in files:
        p = Path(f); safe = f"{p.stem}.{fid(f)}{p.suffix}" if p.suffix else f"{p.name}.{fid(f)}"
        lines.append(f"| `{f}` | `{fid(f)}` | `{safe}` |")
    out = ROOT / "docs" / "FILE_IDENTIFIERS.md"; out.write_text("\n".join(lines)+"\n", encoding="utf-8")
    print(f"wrote {out} ({len(files)} files)"); return 0
if __name__ == "__main__": raise SystemExit(main())

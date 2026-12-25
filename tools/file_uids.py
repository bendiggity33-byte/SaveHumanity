# file-uid: 9d1a7ad3b7270736 (over content excluding this line; see FILE_IDENTIFIERS.json)
"""File UID manifest/stamper. See docs/FILE_IDENTIFIERS.md.

Usage:
  python tools/file_uids.py manifest [--root .]
  python tools/file_uids.py stamp
  python tools/file_uids.py verify
  python tools/file_uids.py artifact <path>   # suggested UID-renamed copy name
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from savehumanity.utils import file_uid, uid_stamp_line  # noqa: E402

EXCLUDE_DIRS = {".git", ".venv", "__pycache__", ".pytest_cache", "node_modules"}
STAMPABLE = {".py", ".md", ".yml", ".yaml", ".html", ".css", ".js"}
MANIFEST_NAME = "FILE_IDENTIFIERS.json"


def iter_files(root: Path):
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root)
        if any(part in EXCLUDE_DIRS for part in rel.parts):
            continue
        if rel.name == MANIFEST_NAME:
            continue
        if rel.parts[0] == "data" and rel.suffix == ".sqlite3":
            continue
        yield p


def build_manifest(root: Path) -> dict:
    files = {}
    for p in iter_files(root):
        rel = str(p.relative_to(root))
        files[rel] = {"uid": file_uid(p), "bytes": p.stat().st_size}
    return {"scheme": "sha256-first-16-hex-of-content-excluding-file-uid-line",
            "file_count": len(files), "files": files}


def write_manifest(root: Path) -> Path:
    m = build_manifest(root)
    out = root / MANIFEST_NAME
    out.write_text(json.dumps(m, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return out


def stamp(root: Path) -> int:
    n = 0
    for p in iter_files(root):
        if p.suffix not in STAMPABLE:
            continue
        if p.relative_to(root).parts[0] in ("site", "reports"):
            continue  # runner-regenerated artifacts; manifest still tracks them
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, ValueError):
            continue
        uid = file_uid(p)
        line = uid_stamp_line(uid)
        if p.suffix == ".html":
            line = f"<!-- file-uid: {uid} -->"
        new = re.sub(r"(?m)^(#[ ]?file-uid:.*|<!-- file-uid:.*-->)$", line, text, count=1) if \
            re.search(r"(?m)^(#[ ]?file-uid:|<!-- file-uid:)", text) else None
        if new is None:
            if p.suffix in (".yml", ".yaml", ".css", ".js"):
                line = line if p.suffix in (".yml", ".yaml") else f"/* file-uid: {uid} */"
            new = line + "\n" + text
        if new != text:
            p.write_text(new, encoding="utf-8")
            n += 1
    return n


def verify(root: Path) -> bool:
    manifest_path = root / MANIFEST_NAME
    if not manifest_path.exists():
        print(f"missing {MANIFEST_NAME}", file=sys.stderr)
        return False
    stored = json.loads(manifest_path.read_text(encoding="utf-8"))["files"]
    current = build_manifest(root)["files"]
    ok = True
    for rel, meta in current.items():
        if rel not in stored:
            print(f"UNLISTED {rel} uid={meta['uid']}")
            ok = False
        elif stored[rel]["uid"] != meta["uid"]:
            print(f"CHANGED  {rel} manifest={stored[rel]['uid']} current={meta['uid']}")
            ok = False
    for rel in stored:
        if rel not in current:
            print(f"MISSING  {rel}")
            ok = False
    print("OK" if ok else "MISMATCHES ABOVE")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["manifest", "stamp", "verify", "artifact"])
    ap.add_argument("path", nargs="?")
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    if args.cmd == "manifest":
        out = write_manifest(root)
        print(f"wrote {out}")
    elif args.cmd == "stamp":
        n = stamp(root)
        write_manifest(root)
        print(f"stamped {n} files; manifest rebuilt")
    elif args.cmd == "verify":
        raise SystemExit(0 if verify(root) else 1)
    elif args.cmd == "artifact":
        src = Path(args.path)
        uid = file_uid(src)
        dest = src.with_name(f"{src.stem}.{uid}{src.suffix}")
        shutil.copy2(src, dest)
        print(dest)


if __name__ == "__main__":
    main()

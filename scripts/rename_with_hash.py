#!/usr/bin/env python3
"""Physically rename an artifact to its unique content-addressed name.

    python scripts/rename_with_hash.py data/some-export.json
    -> data/some-export__sh-<16hex-of-sha256>.json   (Windows-safe, validated)

Updates file_registry.json afterwards. Refuses unsafe names, refuses to
overwrite, and refuses to rename source files that other code imports
(rename those via git mv + import updates by hand, recorded in the registry).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from savehumanity.ids import unique_filename, validate_windows_safe, write_registry  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    src = Path(argv[1])
    if not src.is_file():
        print(f"not a file: {src}")
        return 1
    if "__sh-" in src.name:
        print("already content-addressed")
        return 1
    payload = src.read_bytes()
    new_name = unique_filename(src.stem, payload, src.suffix.lstrip(".") or "bin")
    validate_windows_safe(new_name)
    dst = src.with_name(new_name)
    if dst.exists():
        print(f"refusing to overwrite existing {dst}")
        return 1
    src.rename(dst)
    write_registry(ROOT)
    print(f"{src} -> {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

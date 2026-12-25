"""Windows-safe SHA-256 unique identifier naming & manifest generator.

Every file created in the SaveHumanity sh_3dcf8352 namespace carries a
deterministic 12-hex-character SHA-256 suffix (<slug>__<sha256_12>.<ext>) so
that collisions with parallel agents or parallel repositories are effectively
impossible while keeping filenames strictly ASCII and downloadable on Windows.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

NAMESPACE_SALT = "savehumanity-3dcf8352"
WINDOWS_RESERVED = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *{f"COM{i}" for i in range(1, 10)},
    *{f"LPT{i}" for i in range(1, 10)},
}
WINDOWS_FORBIDDEN_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
SAFE_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
WINDOWS_MAX_PATH = 240  # conservative margin below 260 MAX_PATH


def short_uid(logical_name: str, length: int = 12) -> str:
    """Compute a deterministic lowercase hex SHA-256 identifier."""
    digest = hashlib.sha256(f"{NAMESPACE_SALT}:{logical_name}".encode("utf-8")).hexdigest()
    return digest[:length]


def content_sha256(path: Path) -> str:
    """Compute full SHA-256 hex digest of a file's bytes."""
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def make_unique_filename(slug: str, ext: str, length: int = 12) -> str:
    """Build a Windows-safe unique filename '<slug>__<uid>.<ext>'."""
    clean_slug = re.sub(r"[^a-z0-9_]+", "_", slug.lower()).strip("_") or "artifact"
    clean_ext = ext.lstrip(".").lower()
    if not clean_ext:
        raise ValueError("Extension must be non-empty.")
    candidate = f"{clean_slug}__{short_uid(clean_slug, length)}.{clean_ext}"
    errors = validate_windows_filename(candidate)
    if errors:
        raise ValueError(f"Generated invalid Windows filename '{candidate}': {errors}")
    return candidate


def validate_windows_filename(name: str, relative_path: str | None = None) -> list[str]:
    """Return a list of Windows compatibility issues (empty list means safe)."""
    issues: list[str] = []
    if not name:
        return ["empty filename"]
    if not all(ord(ch) < 128 for ch in name):
        issues.append("non-ASCII characters present")
    if WINDOWS_FORBIDDEN_CHARS.search(name):
        issues.append("contains Windows-forbidden characters")
    if name.endswith(" ") or name.endswith("."):
        issues.append("ends with space or dot")
    stem = name.split(".", 1)[0].upper()
    if stem in WINDOWS_RESERVED:
        issues.append(f"reserved Windows device name: {stem}")
    if len(name) > 120:
        issues.append(f"filename length {len(name)} exceeds 120-char safe limit")
    if relative_path and len(relative_path) > WINDOWS_MAX_PATH:
        issues.append(
            f"relative path length {len(relative_path)} exceeds {WINDOWS_MAX_PATH}"
        )
    return issues


def build_uid_manifest(root: Path, scan_dir: Path, out_path: Path) -> dict[str, Any]:
    """Hash every file under scan_dir and verify Windows download compatibility."""
    entries: list[dict[str, Any]] = []
    all_issues: dict[str, list[str]] = {}
    seen_names: dict[str, str] = {}

    for path in sorted(p for p in scan_dir.rglob("*") if p.is_file()):
        if path.resolve() == out_path.resolve():
            continue
        if "__pycache__" in path.parts or ".pytest_cache" in path.parts:
            continue
        rel = path.relative_to(root).as_posix()
        issues = validate_windows_filename(path.name, relative_path=rel)
        if issues:
            all_issues[rel] = issues
        if path.name in seen_names:
            all_issues[rel] = [*all_issues.get(rel, []), f"duplicate basename with {seen_names[path.name]}"]
        seen_names[path.name] = rel

        digest = content_sha256(path)
        has_uid_tag = bool(re.search(r"__[0-9a-f]{12}\.", path.name))
        entries.append(
            {
                "relative_path": rel,
                "filename": path.name,
                "bytes": path.stat().st_size,
                "content_sha256": digest,
                "uid_tagged": has_uid_tag,
                "windows_safe": len(issues) == 0,
            }
        )

    manifest = {
        "schema_version": "1.0.0",
        "namespace": NAMESPACE_SALT,
        "total_files": len(entries),
        "all_windows_safe": len(all_issues) == 0,
        "all_uid_tagged": all(e["uid_tagged"] for e in entries),
        "issues": all_issues,
        "files": entries,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest

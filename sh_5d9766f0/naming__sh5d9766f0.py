"""Windows-safe unique identifier naming & tamper-evident SHA-256 hash-chain utilities."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from sh_5d9766f0 import SESSION_TOKEN

WINDOWS_RESERVED_NAMES = {
    "CON", "PRN", "AUX", "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}
SAFE_SEGMENT_RE = re.compile(r"^[A-Za-z0-9._-]+$")
MAX_WINDOWS_COMPONENT = 120
MAX_WINDOWS_RELPATH = 180


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_json(obj: Any) -> str:
    canonical = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def make_unique_filename(stem: str, ext: str, content_hash: str | None = None, token: str = SESSION_TOKEN) -> str:
    """Create a collision-resistant, Windows-safe filename: <stem>__<token>_<hash12>.<ext>."""
    clean_stem = re.sub(r"[^A-Za-z0-9_-]+", "_", stem).strip("._-") or "artifact"
    clean_ext = ext.lstrip(".").lower()
    if not clean_ext or not re.match(r"^[a-z0-9]+$", clean_ext):
        raise ValueError(f"Invalid extension: {ext!r}")
    if clean_stem.upper() in WINDOWS_RESERVED_NAMES:
        clean_stem = f"file_{clean_stem}"
    suffix = f"__{token}"
    if content_hash:
        suffix += f"_{content_hash[:12].lower()}"
    max_stem = MAX_WINDOWS_COMPONENT - len(suffix) - len(clean_ext) - 1
    clean_stem = clean_stem[: max(8, max_stem)]
    candidate = f"{clean_stem}{suffix}.{clean_ext}"
    validate_windows_path(candidate)
    return candidate


def validate_windows_path(rel_path: str) -> dict[str, Any]:
    """Validate that a relative path is safe to download and open on Windows."""
    issues: list[str] = []
    if len(rel_path) > MAX_WINDOWS_RELPATH:
        issues.append(f"path length {len(rel_path)} > {MAX_WINDOWS_RELPATH}")
    parts = Path(rel_path).parts
    for part in parts:
        if part in (".", ".."):
            issues.append(f"traversal segment {part!r}")
        if part.endswith(".") or part.endswith(" "):
            issues.append(f"trailing dot/space in {part!r}")
        if not SAFE_SEGMENT_RE.match(part):
            issues.append(f"unsafe characters in {part!r}")
        base = part.split(".")[0].upper()
        if base in WINDOWS_RESERVED_NAMES:
            issues.append(f"Windows reserved device name {part!r}")
        if len(part) > MAX_WINDOWS_COMPONENT:
            issues.append(f"component length {len(part)} > {MAX_WINDOWS_COMPONENT}")
    return {"path": rel_path, "valid": len(issues) == 0, "issues": issues}


class HashChainLedger:
    """Append-only SHA-256 hash-chained tamper-evident ledger."""

    GENESIS = "0" * 64

    def __init__(self, path: Path) -> None:
        self.path = path
        self.entries: list[dict[str, Any]] = []

    def append(self, event_type: str, ts_utc: str, payload: dict[str, Any]) -> dict[str, Any]:
        prev_hash = self.entries[-1]["entry_hash"] if self.entries else self.GENESIS
        seq = len(self.entries) + 1
        body = {
            "seq": seq,
            "event_type": event_type,
            "ts_utc": ts_utc,
            "payload": payload,
            "prev_hash": prev_hash,
        }
        entry_hash = sha256_json(body)
        record = {**body, "entry_hash": entry_hash}
        self.entries.append(record)
        return record

    def write(self) -> str:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", encoding="utf-8") as f:
            for rec in self.entries:
                f.write(json.dumps(rec, sort_keys=True, ensure_ascii=True) + "\n")
        return sha256_file(self.path)

    @classmethod
    def verify_file(cls, path: Path) -> dict[str, Any]:
        prev = cls.GENESIS
        count = 0
        with path.open("r", encoding="utf-8") as f:
            for line_no, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                if rec.get("prev_hash") != prev:
                    return {
                        "valid": False,
                        "entries": count,
                        "error": f"prev_hash mismatch at line {line_no}",
                    }
                claimed = rec.get("entry_hash")
                body = {k: v for k, v in rec.items() if k != "entry_hash"}
                computed = sha256_json(body)
                if claimed != computed:
                    return {
                        "valid": False,
                        "entries": count,
                        "error": f"entry_hash mismatch at line {line_no}",
                    }
                prev = computed
                count += 1
        return {"valid": True, "entries": count, "head_hash": prev}

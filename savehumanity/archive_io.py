"""Small, dependency-free readers for persisted SaveHumanity archives.

The research code must never turn a missing timestamp or price into a current
value.  These helpers deliberately return ``None`` for invalid evidence and
stream JSONL (including gzip JSONL) one row at a time.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator


def open_archive_text(path: str | Path):
    """Open plain or gzip JSONL as text, detecting gzip by its magic bytes."""
    path = Path(path)
    with path.open("rb") as handle:
        magic = handle.read(2)
    if magic == b"\x1f\x8b":
        return gzip.open(path, "rt", encoding="utf-8")
    return path.open("r", encoding="utf-8")


def iter_archive_rows(path: str | Path, counters: dict[str, int] | None = None) -> Iterator[dict[str, Any]]:
    """Yield valid JSON objects without loading the archive into memory.

    ``counters`` is updated in place with ``rows`` (non-empty lines),
    ``bad_json`` and ``non_object`` counts.  Invalid rows are skipped, never
    replaced with synthetic data.
    """
    if counters is None:
        counters = {}
    counters.setdefault("rows", 0)
    counters.setdefault("bad_json", 0)
    counters.setdefault("non_object", 0)
    with open_archive_text(path) as handle:
        for line in handle:
            if not line.strip():
                continue
            counters["rows"] += 1
            try:
                row = json.loads(line)
            except (json.JSONDecodeError, TypeError):
                counters["bad_json"] += 1
                continue
            if not isinstance(row, dict):
                counters["non_object"] += 1
                continue
            yield row


def parse_timestamp(value: Any) -> float | None:
    """Return UTC epoch seconds for an epoch or ISO-8601 value, else None."""
    if value is None or value == "" or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        result = float(value)
        return result if math.isfinite(result) else None
    text = str(value).strip()
    if not text:
        return None
    try:
        result = float(text)
        return result if math.isfinite(result) else None
    except ValueError:
        pass
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc).timestamp()


def iso_utc(value: float | str | None) -> str | None:
    timestamp = parse_timestamp(value)
    if timestamp is None:
        return None
    return datetime.fromtimestamp(timestamp, timezone.utc).isoformat().replace("+00:00", "Z")


def finite_float(value: Any, default: float | None = None) -> float | None:
    """Convert a numeric field to a finite float without guessing a value."""
    if value is None or value == "" or isinstance(value, bool):
        return default
    try:
        result = float(value)
    except (TypeError, ValueError):
        return default
    return result if math.isfinite(result) else default


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def sha256_json(value: Any) -> str:
    return sha256_text(canonical_json(value))


def file_sha256(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

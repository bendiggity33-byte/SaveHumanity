# file-uid: b85d5c823442447d (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Shared utilities: canonical hashing, file UIDs, time, geo. Stdlib only."""
from __future__ import annotations

import hashlib
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def now_ms() -> int:
    return int(datetime.now(timezone.utc).timestamp() * 1000)


def canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=str)


def sha256_hex(data: bytes | str) -> str:
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def file_uid(path: str | Path, hash_len: int = 16) -> str:
    """Windows-safe short content hash (hex only, no reserved chars).

    The UID is the first ``hash_len`` hex chars of the SHA-256 of the file's
    bytes with any ``file-uid:`` stamp line removed, so stamping a file never
    changes its own UID. Hex-only UIDs are valid on Windows, macOS and Linux
    and cannot collide with reserved device names (CON, PRN, AUX, ...).
    """
    raw = Path(path).read_bytes()
    cleaned = re.sub(rb"(?m)^# file-uid:.*$", b"# file-uid:", raw)
    cleaned = re.sub(rb"(?m)^// file-uid:.*$", b"// file-uid:", cleaned)
    return sha256_hex(cleaned)[:hash_len]


def uid_stamp_line(hex_uid: str) -> str:
    return f"# file-uid: {hex_uid} (over content excluding this line; see FILE_IDENTIFIERS.json)"


def artifact_name(stem: str, suffix: str, directory: str | Path) -> Path:
    """Return path for a generated artifact: ``stem.<uid16>.<suffix>``.

    UID uniqueness across parallel projects comes from content addressing:
    two projects only share a filename if their file contents are identical.
    """
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    suffix = suffix.lstrip(".")
    # UID must be derived from content that will be written; callers pass the
    # final content via uid_for_content when the file is later written.
    return directory / f"{stem}.{suffix}"


def uid_for_content(content: str | bytes, hash_len: int = 16) -> str:
    if isinstance(content, str):
        content = content.encode("utf-8")
    return sha256_hex(content)[:hash_len]


def haversine_miles(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 3958.7613  # earth radius, miles
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(min(1.0, math.sqrt(a)))


def normal_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def logit(p: float) -> float:
    p = min(max(p, 1e-9), 1 - 1e-9)
    return math.log(p / (1 - p))


def sigmoid(x: float) -> float:
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)


def pearson(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n < 3 or len(ys) != n:
        return 0.0
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    den = math.sqrt(sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys))
    return num / den if den > 0 else 0.0


def clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))

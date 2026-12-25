"""Time helpers. All persisted timestamps are UTC ISO-8601 with 'Z'.

'Price in USD and time in seconds' requirement: every tick/order/trade row
stores BOTH an ISO timestamp and integer epoch seconds (ts_epoch_s and,
where millisecond precision matters for Kalshi signing, ts_epoch_ms).
"""
from __future__ import annotations

from datetime import datetime, timezone


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def iso_z(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def now_iso() -> str:
    return iso_z(now_utc())


def epoch_s(dt: datetime | None = None) -> int:
    return int((dt or now_utc()).timestamp())


def epoch_ms(dt: datetime | None = None) -> int:
    return int((dt or now_utc()).timestamp() * 1000)


def parse_iso(text: str) -> datetime:
    text = text.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    dt = datetime.fromisoformat(text)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def hours_between(a_iso: str, b_iso: str) -> float:
    return (parse_iso(b_iso) - parse_iso(a_iso)).total_seconds() / 3600.0

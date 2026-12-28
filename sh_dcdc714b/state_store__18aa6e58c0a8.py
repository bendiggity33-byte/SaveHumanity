"""Day-rotated, deduplicated, auditable persistence for demo WS events.

The important integrity rule is: *do not discard a tick merely because its
integer receive second and price match another tick*.  Exchange event/trade
IDs and sequence numbers provide stable identity when present.  Otherwise the
complete event fingerprint is used, including receive time and raw-frame
hash, so ambiguous observations are retained.  Exact duplicates can still be
removed across reconnects and process restarts.

Layout under the state directory (all generated names are Windows-safe and
hash-suffixed by ``uids``)::

    ticks-YYYYMMDD__<uid>.jsonl       normalized event rows
    raw-sample-YYYYMMDD__<uid>.jsonl  bounded raw-frame schema evidence
    stats-YYYYMMDD__<uid>.json        per-day statistics snapshot

The raw sample is intentionally capped; normalized event rows are append-only
within the retention window.  No network I/O or order placement occurs here.
"""
from __future__ import annotations

import hashlib
import json
import os
import time

from . import uids


def _utc_day(ts: float | None = None) -> str:
    return time.strftime("%Y%m%d", time.gmtime(ts or time.time()))


def _fingerprint(event: dict, *, exclude_receive: bool = False) -> str:
    """Stable SHA-256 fingerprint for an event, optionally ignoring receipt time."""
    ignored = {"_raw"}
    if exclude_receive:
        ignored.update({"t", "received_at"})
    payload = {k: v for k, v in event.items() if k not in ignored}
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                         default=str).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def event_key(event: dict) -> tuple:
    """Return a collision-resistant identity key for deduplication.

    A changed payload with the same exchange ID is retained and can be
    audited as a conflict; it is not silently treated as a duplicate.  For
    events without exchange identity, the full fingerprint (including
    ``received_at``) is the fallback, favoring losslessness over aggressive
    deduplication.
    """
    if not isinstance(event, dict):
        raise TypeError("tick event must be a dict")
    ticker = str(event.get("ticker") or "")
    raw_hash = event.get("raw_sha256")
    for field in ("event_id", "trade_id"):
        value = event.get(field)
        if value is not None:
            fingerprint = raw_hash or _fingerprint(event, exclude_receive=True)
            return ("exchange_identity", ticker, field, str(value), fingerprint)
    if event.get("seq") is not None:
        fingerprint = raw_hash or _fingerprint(event, exclude_receive=True)
        scope = event.get("sid") or event.get("channel") or ""
        return ("exchange_sequence", ticker, str(scope), str(event["seq"]), fingerprint)
    if raw_hash and event.get("srv_ts") is not None:
        # Server timestamp distinguishes repeated identical frames at
        # different times; raw hash distinguishes different payloads.
        return ("raw_server", ticker, str(raw_hash), str(event["srv_ts"]))
    # Legacy events and frames without server identity use the complete
    # event, including the high-resolution receive timestamp when present.
    return ("canonical", _fingerprint(event))


class TickStore:
    def __init__(self, state_dir: str, keep_days: int = 7,
                 dedup: bool = True, raw_sample_cap: int = 50,
                 today: str | None = None):
        self.state_dir = state_dir
        self.keep_days = keep_days
        self.dedup = dedup
        self.raw_sample_cap = raw_sample_cap
        self.today = today or _utc_day()
        os.makedirs(state_dir, exist_ok=True)
        self._buffer: list[dict] = []
        self._raw_buffer: list[str] = []
        self._raw_count = 0
        self._seen: set[tuple] = set()
        self.stats = {
            "kept": 0, "new_kept": 0, "deduped": 0, "flushes": 0,
        }
        self._load_today_keys()
        self._prune_old()

    # -- file names -------------------------------------------------------
    def _name(self, prefix: str, day: str, ext: str) -> str:
        return os.path.join(
            self.state_dir,
            uids.unique_name(f"{prefix}-{day}", ext, kind="day"))

    def ticks_path(self, day: str | None = None) -> str:
        return self._name("ticks", day or self.today, ".jsonl")

    def raw_path(self, day: str | None = None) -> str:
        return self._name("raw-sample", day or self.today, ".jsonl")

    def stats_path(self, day: str | None = None) -> str:
        return self._name("stats", day or self.today, ".json")

    # -- init helpers -----------------------------------------------------
    def _load_today_keys(self) -> None:
        raw = self.raw_path()
        if os.path.exists(raw):
            with open(raw, encoding="utf-8") as fh:
                self._raw_count = sum(1 for _ in fh)
        path = self.ticks_path()
        if not os.path.exists(path):
            return
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    event = json.loads(line)
                    self._seen.add(event_key(event))
                    # Count rows, not unique keys: a pre-existing duplicate
                    # must not make the on-disk row count disappear.
                    self.stats["kept"] += 1
                except (ValueError, KeyError, TypeError):
                    continue

    def _prune_old(self) -> None:
        try:
            days = sorted({fn.split("__")[0].removeprefix("ticks-")
                           for fn in os.listdir(self.state_dir)
                           if fn.startswith("ticks-")} | {self.today})
            # Keep the N most recent days INCLUDING today.
            for old in days[:-self.keep_days] if self.keep_days > 0 else []:
                for prefix in ("ticks-", "raw-sample-", "stats-"):
                    for fn in os.listdir(self.state_dir):
                        if fn.startswith(f"{prefix}{old}__"):
                            os.remove(os.path.join(self.state_dir, fn))
        except OSError:
            # Retention is best-effort; a failure must not discard new ticks.
            pass

    # -- writing ----------------------------------------------------------
    def append(self, evt: dict) -> bool:
        """Record one event; return ``False`` only for an exact duplicate.

        A private ``_raw`` field is accepted for callers that want the raw
        frame captured together with the normalized event.  It is removed
        before persistence and does not become part of the event fingerprint.
        """
        if not isinstance(evt, dict):
            raise TypeError("tick event must be a dict")
        event = dict(evt)
        raw = event.pop("_raw", None)
        if raw is not None:
            self.append_raw(raw)
        key = event_key(event)
        if self.dedup and key in self._seen:
            self.stats["deduped"] += 1
            return False
        self._seen.add(key)
        self._buffer.append(event)
        self.stats["kept"] += 1
        self.stats["new_kept"] += 1
        return True

    def append_raw(self, raw) -> bool:
        """Keep up to the configured number of raw frames for schema review."""
        if self._raw_count >= self.raw_sample_cap:
            return False
        if isinstance(raw, bytes):
            raw = raw.decode("utf-8", "replace")
        elif not isinstance(raw, str):
            raw = json.dumps(raw, sort_keys=True, separators=(",", ":"))
        self._raw_buffer.append(raw)
        self._raw_count += 1
        return True

    def flush(self) -> None:
        if self._buffer:
            with open(self.ticks_path(), "a", encoding="utf-8") as fh:
                for event in self._buffer:
                    fh.write(json.dumps(event, separators=(",", ":"), default=str) + "\n")
                fh.flush()
                os.fsync(fh.fileno())
            self._buffer.clear()
        if self._raw_buffer:
            with open(self.raw_path(), "a", encoding="utf-8") as fh:
                for raw in self._raw_buffer:
                    # JSONL requires one physical line per frame.  WS JSON
                    # frames are normally compact; escape any literal breaks.
                    fh.write(raw.replace("\r", "\\r").replace("\n", "\\n") + "\n")
                fh.flush()
                os.fsync(fh.fileno())
            self._raw_buffer.clear()
        self.stats["flushes"] += 1
        self.write_stats()

    def write_stats(self) -> None:
        day_rows = 0
        path = self.ticks_path()
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                day_rows = sum(1 for _ in fh)
        raw_rows = 0
        raw_path = self.raw_path()
        if os.path.exists(raw_path):
            with open(raw_path, encoding="utf-8") as fh:
                raw_rows = sum(1 for _ in fh)
        snap = {
            "day": self.today,
            "session": "arena-dcdc714b-savehumanity",
            "rows_total": day_rows,
            "raw_rows_total": raw_rows,
            "kept_this_process": self.stats.get("new_kept", 0),
            "rows_loaded_from_disk": self.stats["kept"] - self.stats.get("new_kept", 0),
            "deduped_this_process": self.stats["deduped"],
            "flushes": self.stats["flushes"],
            "dedup_policy": "exchange identity/sequence when available; full event fingerprint otherwise",
            "updated_at": round(time.time(), 3),
            "files": {
                "ticks": os.path.basename(path),
                "raw_sample": os.path.basename(raw_path),
            },
        }
        tmp = self.stats_path() + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(snap, fh, indent=1)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, self.stats_path())

    # -- inspection -------------------------------------------------------
    def day_summary(self, day: str | None = None) -> dict:
        path = self.ticks_path(day)
        rows: list[dict] = []
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                for line in fh:
                    try:
                        rows.append(json.loads(line))
                    except ValueError:
                        continue
        raw_path = self.raw_path(day)
        raw_rows = 0
        if os.path.exists(raw_path):
            with open(raw_path, encoding="utf-8") as fh:
                raw_rows = sum(1 for _ in fh)
        tickers = sorted({r.get("ticker") for r in rows if r.get("ticker")})
        return {
            "day": day or self.today,
            "rows": len(rows),
            "raw_rows": raw_rows,
            "tickers": tickers,
            "t_min": min((r["t"] for r in rows if r.get("t") is not None), default=None),
            "t_max": max((r["t"] for r in rows if r.get("t") is not None), default=None),
        }

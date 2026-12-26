"""state_store — day-rotated, deduplicated tick persistence.

Layout under the state dir (all filenames hash-suffixed, deterministic per
day so the tracker and the workflow find them):

    ticks-YYYYMMDD__<uid>.jsonl     one JSON tick event per line
    raw-sample-YYYYMMDD__<uid>.jsonl  first N raw frames (schema evidence)
    stats-YYYYMMDD__<uid>.json       per-day stats snapshot (overwritten)

Design points:
- append-only JSONL, buffered in memory, flushed on segment boundaries;
- dedup on (ticker, t, price) keeps restarts and reconnects idempotent
  (a re-delivered tick at the same second is not a new observation at
  1-second price-time granularity — documented in the runbook);
- rotation at UTC midnight; files older than keep_days are pruned;
- on init the current day file's keys are loaded so a restarted segment
  does not duplicate the earlier part of the day.
"""
from __future__ import annotations

import json
import os
import time

from . import uids


def _utc_day(ts: float | None = None) -> str:
    return time.strftime("%Y%m%d", time.gmtime(ts or time.time()))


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
        self.stats = {"kept": 0, "deduped": 0, "flushes": 0}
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
                    evt = json.loads(line)
                    self._seen.add((evt["ticker"], evt["t"],
                                    evt.get("price")))
                except (ValueError, KeyError, TypeError):
                    continue
        self.stats["kept"] = len(self._seen)

    def _prune_old(self) -> None:
        try:
            days = sorted({fn.split("__")[0].removeprefix("ticks-")
                           for fn in os.listdir(self.state_dir)
                           if fn.startswith("ticks-")} | {self.today})
            # keep the N most recent days INCLUDING today (today's file is
            # about to be written by this process).
            for old in days[:-self.keep_days] if self.keep_days > 0 else []:
                for prefix in ("ticks-", "raw-sample-", "stats-"):
                    for fn in os.listdir(self.state_dir):
                        if fn.startswith(f"{prefix}{old}__"):
                            os.remove(os.path.join(self.state_dir, fn))
        except OSError:
            pass

    # -- writing ----------------------------------------------------------
    def append(self, evt: dict) -> bool:
        """Record one tick event; returns True if kept (not deduped)."""
        if self.dedup:
            key = (evt.get("ticker"), evt.get("t"), evt.get("price"))
            if key in self._seen:
                self.stats["deduped"] += 1
                return False
            self._seen.add(key)
        self._buffer.append(evt)
        self.stats["kept"] += 1
        return True

    def append_raw(self, raw: str) -> None:
        """Keep the first raw_sample_cap raw frames of the day (capped)."""
        if self._raw_count >= self.raw_sample_cap:
            return
        self._raw_buffer.append(raw)
        self._raw_count += 1

    def flush(self) -> None:
        if self._buffer:
            with open(self.ticks_path(), "a", encoding="utf-8") as fh:
                for evt in self._buffer:
                    fh.write(json.dumps(evt, separators=(",", ":")) + "\n")
            self._buffer.clear()
        if self._raw_buffer:
            with open(self.raw_path(), "a", encoding="utf-8") as fh:
                for raw in self._raw_buffer:
                    fh.write(raw.replace("\n", " ") + "\n")
            self._raw_buffer.clear()
        self.stats["flushes"] += 1
        self.write_stats()

    def write_stats(self) -> None:
        day_rows = 0
        path = self.ticks_path()
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                day_rows = sum(1 for _ in fh)
        snap = {
            "day": self.today,
            "session": "arena-dcdc714b-savehumanity",
            "rows_total": day_rows,
            "kept_this_process": self.stats["kept"],
            "deduped_this_process": self.stats["deduped"],
            "flushes": self.stats["flushes"],
            "updated_at": round(time.time(), 3),
            "files": {
                "ticks": os.path.basename(path),
                "raw_sample": os.path.basename(self.raw_path()),
            },
        }
        tmp = self.stats_path() + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(snap, fh, indent=1)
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
        tickers = sorted({r.get("ticker") for r in rows if r.get("ticker")})
        return {"day": day or self.today, "rows": len(rows),
                "tickers": tickers,
                "t_min": min((r["t"] for r in rows), default=None),
                "t_max": max((r["t"] for r in rows), default=None)}

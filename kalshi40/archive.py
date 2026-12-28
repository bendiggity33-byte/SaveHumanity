"""Unified price-time archive loader.

Every committed price source is normalised into one shape: for each market
ticker, a time-ordered list of *executable* quotes (yes_bid, yes_ask) and a
time-ordered list of *prints* (last trade price + size).  Nothing in this
module interprets the data; interpretation lives in `events.py`,
`strategies.py` and `backtest.py`.

Sources merged (all read-only, all already committed to the repository):

===========================  ==================================================
source                       what it contributes
===========================  ==================================================
``…time_price__full_archive`` WS ``ticker`` channel (bid/ask) + ``trade``
                              channel (prints) + lifecycle result events
``…time_price.jsonl``         rotated tail of the same stream
``data/price_time__…jsonl``   polled snapshots with seconds_to_close
``data/prices/price_time_snapshots.jsonl``  market snapshots (bid/ask/title)
``data/official/price_ticks/*.csv``         official per-cycle tick exports
``data/savehumanity.db``      ``price_ticks`` table (bid/ask/mid/last)
===========================  ==================================================

Design rules
------------
* **Deterministic** — output ordering is by ``(ts, bid, ask)`` so a rerun on
  the same inputs produces byte-identical event lists.
* **Provenance kept** — every quote keeps the source tag; a report can always
  answer "where did this price come from".
* **No silent gaps** — a market with quotes but no prints (or vice versa) is
  still loaded; consumers must check `Series.has_quotes` / `has_prints`.
* **Cheap** — stdlib only, one pass per source, ~500k rows in a few seconds.
"""
from __future__ import annotations

import csv
import gzip
import json
import sqlite3
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from savehumanity.config import Config, categorize_series

ROOT = Path(__file__).resolve().parents[1]

FULL_ARCHIVE = ROOT / "data" / "sh8b3f2a9c_8753329b_time_price__full_archive__50f58bf3d28d.jsonl.gz"
ROTATED = ROOT / "data" / "sh8b3f2a9c_8753329b_time_price.jsonl"
POLL_JSONL = ROOT / "data" / "price_time__sh9531e0ea.jsonl"
SNAPSHOT_JSONL = ROOT / "data" / "prices" / "price_time_snapshots.jsonl"
OFFICIAL_TICKS = ROOT / "data" / "official" / "price_ticks"
DB_PATH = ROOT / "data" / "savehumanity.db"

#: Shared read-only Config used by the category classifier.
_CATEGORY_CFG = Config()


def iso_to_epoch(value: str | None) -> float | None:
    """Parse an ISO-8601 timestamp into epoch seconds (UTC). ``None`` on junk."""
    if not value:
        return None
    text = str(value).strip().replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


def series_prefix(ticker: str) -> str:
    """``KXNBAGAME-26DEC29MILOKC-OKC`` -> ``KXNBAGAME``."""
    return (ticker or "").split("-", 1)[0].upper()


def category_for(ticker: str) -> str:
    """Reuse the single canonical classifier instead of re-inventing it.

    ``categorize_series`` is prefix-longest-first and takes the shared Config;
    one module-level instance keeps 50k lookups cheap (the dict is read-only).
    """
    try:
        return categorize_series(series_prefix(ticker), _CATEGORY_CFG)
    except Exception:  # pragma: no cover - classifier never raises by contract
        return "Other"


@dataclass(slots=True)
class Series:
    """All price information for one market ticker."""

    ticker: str
    category: str = "Other"
    quotes: list[tuple[float, float, float, str]] = field(default_factory=list)
    prints: list[tuple[float, float, float]] = field(default_factory=list)
    #: (ts, status, result) from lifecycle / poll channels
    results: list[tuple[float, str, str]] = field(default_factory=list)
    titles: list[str] = field(default_factory=list)

    # ---- derived helpers ------------------------------------------------
    @property
    def has_quotes(self) -> bool:
        return len(self.quotes) >= 1

    @property
    def has_prints(self) -> bool:
        return len(self.prints) >= 1

    @property
    def first_ts(self) -> float | None:
        stamps = [q[0] for q in self.quotes] + [p[0] for p in self.prints]
        return min(stamps) if stamps else None

    @property
    def last_ts(self) -> float | None:
        stamps = [q[0] for q in self.quotes] + [p[0] for p in self.prints]
        return max(stamps) if stamps else None

    def mid(self, bid: float, ask: float) -> float:
        return (bid + ask) / 2.0

    def sort_and_dedupe(self) -> None:
        """Deterministic order; identical (ts,bid,ask) repeats collapse.

        Real WS feeds resend the same quote repeatedly; keeping one copy keeps
        event counts honest (a "move" must be a genuine price change).
        """
        seen: set[tuple] = set()
        clean: list[tuple[float, float, float, str]] = []
        for row in sorted(self.quotes, key=lambda r: (r[0], r[1], r[2])):
            key = (round(row[0], 3), round(row[1], 4), round(row[2], 4))
            if key in seen:
                continue
            seen.add(key)
            clean.append(row)
        self.quotes = clean
        self.prints.sort(key=lambda r: (r[0], r[1]))
        self.results.sort(key=lambda r: r[0])


class Archive:
    """In-memory store of `Series`, built from every committed source."""

    def __init__(self) -> None:
        self.series: dict[str, Series] = {}
        self.loaded_sources: list[str] = []
        self.row_counts: dict[str, int] = {}
        self.errors: list[str] = []

    # ---- construction ---------------------------------------------------
    def _series(self, ticker: str) -> Series:
        s = self.series.get(ticker)
        if s is None:
            s = Series(ticker=ticker, category=category_for(ticker))
            self.series[ticker] = s
        return s

    def _note(self, source: str, rows: int) -> None:
        self.row_counts[source] = self.row_counts.get(source, 0) + rows
        if source not in self.loaded_sources:
            self.loaded_sources.append(source)

    # ---- individual loaders --------------------------------------------
    def load_full_archive(self, path: Path = FULL_ARCHIVE) -> int:
        """WS stream: quote updates, trade prints, lifecycle results."""
        if not path.exists():
            self.errors.append(f"missing {path.name}")
            return 0
        rows = 0
        opener = gzip.open if path.suffix == ".gz" else open
        with opener(path, "rt", encoding="utf-8") as handle:  # type: ignore[operator]
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue
                ticker = d.get("ticker")
                ts = d.get("ts")
                if not ticker or not ts:
                    continue
                s = self._series(ticker)
                channel = d.get("channel") or ""
                if channel == "ticker":
                    bid, ask = d.get("yes_bid"), d.get("yes_ask")
                    if bid is not None and ask is not None:
                        s.quotes.append((float(ts), float(bid), float(ask), "ws_ticker"))
                        rows += 1
                elif channel == "trade":
                    price = d.get("price_usd")
                    if price is not None:
                        size = _fp(d.get("count_fp")) or 0.0
                        s.prints.append((float(ts), float(price), size))
                        rows += 1
                elif d.get("kind") == "lifecycle" or d.get("result"):
                    status = d.get("status") or ""
                    result = (d.get("result") or "").lower()
                    if status or result:
                        s.results.append((float(ts), status, result))
                        rows += 1
                else:
                    # Polled snapshot rows carry bid/ask dollars as strings.
                    bid = _fp(d.get("yes_bid_dollars"))
                    ask = _fp(d.get("yes_ask_dollars"))
                    if bid is not None and ask is not None and (bid or ask):
                        s.quotes.append((float(ts), bid, ask, "ws_poll"))
                        rows += 1
                    status, result = d.get("status") or "", (d.get("result") or "").lower()
                    if status or result:
                        s.results.append((float(ts), status, result))
                title = d.get("title")
                if title:
                    s.titles.append(str(title))
        self._note("ws_time_price_archive", rows)
        return rows

    def load_rotated_jsonl(self, path: Path = ROTATED) -> int:
        if not path.exists():
            return 0
        rows = 0
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue
                ticker, ts = d.get("ticker"), d.get("ts")
                if not ticker or not ts:
                    continue
                bid, ask = d.get("yes_bid"), d.get("yes_ask")
                if bid is None or ask is None:
                    continue
                self._series(ticker).quotes.append((float(ts), float(bid), float(ask), "rotated"))
                rows += 1
        self._note("rotated_time_price", rows)
        return rows

    def load_poll_jsonl(self, path: Path = POLL_JSONL) -> int:
        if not path.exists():
            return 0
        rows = 0
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue
                ticker, ts = d.get("ticker"), d.get("ts")
                if not ticker or not ts:
                    continue
                bid = d.get("yes_bid_usd")
                ask = d.get("yes_ask_usd")
                if bid is None or ask is None:
                    continue
                s = self._series(ticker)
                s.quotes.append((float(ts), float(bid), float(ask), "poll"))
                if d.get("title"):
                    s.titles.append(str(d["title"]))
                rows += 1
        self._note("poll_snapshots", rows)
        return rows

    def load_snapshot_jsonl(self, path: Path = SNAPSHOT_JSONL) -> int:
        """Market snapshots: bid/ask + close_time, timestamped by retrieved_at."""
        if not path.exists():
            return 0
        rows = 0
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue
                ticker = d.get("ticker")
                ts = d.get("ts") or iso_to_epoch(d.get("retrieved_at"))
                if not ticker or not ts:
                    continue
                bid, ask = d.get("yes_bid_usd"), d.get("yes_ask_usd")
                if bid is None or ask is None:
                    continue
                s = self._series(ticker)
                s.quotes.append((float(ts), float(bid), float(ask), "snapshot"))
                if d.get("title"):
                    s.titles.append(str(d["title"]))
                rows += 1
        self._note("market_snapshots", rows)
        return rows

    def load_official_ticks(self, folder: Path = OFFICIAL_TICKS) -> int:
        if not folder.exists():
            return 0
        rows = 0
        for csv_path in sorted(folder.glob("ticks__*.csv")):
            with open(csv_path, newline="", encoding="utf-8") as handle:
                for d in csv.DictReader(handle):
                    ticker = d.get("ticker")
                    ts = iso_to_epoch(d.get("retrieved_at_utc"))
                    if not ticker or not ts:
                        continue
                    bid = _fp(d.get("yes_bid_usd"))
                    ask = _fp(d.get("yes_ask_usd"))
                    if bid is None or ask is None:
                        continue
                    s = self._series(ticker)
                    s.quotes.append((float(ts), bid, ask, "official_csv"))
                    result = (d.get("result") or "").strip().lower()
                    if result in ("yes", "no"):
                        s.results.append((float(ts), d.get("status") or "", result))
                    rows += 1
        self._note("official_tick_csv", rows)
        return rows

    def load_db_ticks(self, db_path: Path = DB_PATH) -> int:
        if not db_path.exists():
            return 0
        rows = 0
        try:
            conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        except sqlite3.Error as exc:  # pragma: no cover
            self.errors.append(f"db ticks: {exc}")
            return 0
        try:
            for ticker, ts, bid, ask in conn.execute(
                "SELECT ticker, ts, yes_bid, yes_ask FROM price_ticks "
                "WHERE yes_bid IS NOT NULL AND yes_ask IS NOT NULL"
            ):
                if not ticker or not ts:
                    continue
                self._series(ticker).quotes.append((float(ts), float(bid), float(ask), "db_ticks"))
                rows += 1
        except sqlite3.Error as exc:  # pragma: no cover
            self.errors.append(f"db ticks: {exc}")
        finally:
            conn.close()
        self._note("db_price_ticks", rows)
        return rows

    # ---- entry point -----------------------------------------------------
    def load_all(self, *, include_db: bool = True, include_official: bool = True) -> "Archive":
        self.load_full_archive()
        self.load_rotated_jsonl()
        self.load_poll_jsonl()
        self.load_snapshot_jsonl()
        if include_official:
            self.load_official_ticks()
        if include_db:
            self.load_db_ticks()
        for s in self.series.values():
            s.sort_and_dedupe()
        return self

    # ---- queries ---------------------------------------------------------
    def quote_count(self) -> int:
        return sum(len(s.quotes) for s in self.series.values())

    def print_count(self) -> int:
        return sum(len(s.prints) for s in self.series.values())

    def tickers(self) -> list[str]:
        return sorted(self.series)

    def categories(self) -> dict[str, int]:
        out: dict[str, int] = {}
        for s in self.series.values():
            out[s.category] = out.get(s.category, 0) + 1
        return dict(sorted(out.items(), key=lambda kv: -kv[1]))

    def summary(self) -> dict:
        quotes = self.quote_count()
        prints = self.print_count()
        stamps = [t for s in self.series.values() for t in (s.first_ts, s.last_ts) if t]
        return {
            "tickers": len(self.series),
            "quotes": quotes,
            "prints": prints,
            "sources": list(self.loaded_sources),
            "row_counts": dict(self.row_counts),
            "span_hours": round((max(stamps) - min(stamps)) / 3600.0, 2) if stamps else 0.0,
            "first_ts": min(stamps) if stamps else None,
            "last_ts": max(stamps) if stamps else None,
            "categories": self.categories(),
            "errors": list(self.errors),
        }


def _fp(value) -> float | None:
    """Kalshi fixed-point fields arrive as strings ('0.6900'); tolerate both."""
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def load_archive(**kwargs) -> Archive:
    return Archive().load_all(**kwargs)


if __name__ == "__main__":  # pragma: no cover - manual inspection helper
    import pprint

    pprint.pprint(load_archive().summary())

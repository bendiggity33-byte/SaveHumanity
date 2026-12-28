"""Settled-market outcome collector for Kalshi DEMO (issue #280, session arena/04453c81).

What it does
------------
* Lists **settled** binary markets with their verified ``result`` (yes/no) and
  ``settlement_value_dollars`` via PUBLIC, UNSIGNED ``GET /markets?status=settled``.
* Joins category from PUBLIC ``GET /events?status=settled`` (``category`` field).
* For a deterministic, capped, checkpointed sample, pulls candlesticks and
  records the executable quotes at a fixed horizon before close
  (T-15m / T-60m / T-24h, see the pre-registration).  Candles for markets that
  settled before the live-history cutoff are read from the documented
  ``/historical/markets/{ticker}/candlesticks`` route when the live route refuses.

What it does NOT do
-------------------
* No credentials are read or sent, nothing is signed, and no order, portfolio or
  account endpoint is ever requested.  ``_guard_path`` refuses every path that
  is not on the allow-list, before any transport is touched.
* It never uses a production host.  Only the demo hosts from ``config`` are
  accepted (``kalshi_client._assert_demo_base_url``).
* It does not place, price, or evaluate trades.  Strategy evaluation lives in
  ``settled_analysis__sh04453c81.py`` and runs only against the frozen spec in
  ``strategies_prereg/PREREG_sh04453c81_settled_gate_sweep.json``.

Storage (durable, gzip to keep git small; all under ``data/settled_history/``)
-----------------------------------------------------------------------------
* ``settled_markets__sh04453c81.jsonl.gz``  full settled-market snapshot, merged by ticker
* ``entries__sh04453c81.jsonl.gz``          one row per (ticker, horizon) attempt, incl. failures
* ``run_log__sh04453c81.jsonl``             append-only run provenance (page hashes, counts, errors)
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from urllib.parse import quote, urlencode

from .config import KALSHI_DEMO_BASE_URLS
from .kalshi_client import _assert_demo_base_url

DATA_DIR = os.path.join("data", "settled_history")
MARKETS_PATH = os.path.join(DATA_DIR, "settled_markets__sh04453c81.jsonl.gz")
ENTRIES_PATH = os.path.join(DATA_DIR, "entries__sh04453c81.jsonl.gz")
RUN_LOG_PATH = os.path.join(DATA_DIR, "run_log__sh04453c81.jsonl")

# Only these request shapes may be issued.  Anything else raises PermissionError.
ALLOWED_PATH_PREFIXES = (
    "/markets?",
    "/events?",
    "/exchange/status",
    "/series/",            # only .../markets/{ticker}/candlesticks is requested
    "/historical/markets/",  # only .../{ticker}/candlesticks is requested
)
FORBIDDEN_FRAGMENTS = (
    "/orders", "/order", "/portfolio", "/cancel", "/amend", "/batched",
    "/api_keys", "/account", "/apikeys", "/communications", "/order_groups",
)
MARKET_PAGE_LIMIT = 1000
EVENT_PAGE_LIMIT = 200
# v2 addendum (PREREG ..._v2_sampler_addendum): listing caps raised; v1 used 400/400 (truncated).
V2_MAX_MARKET_PAGES = 1000
V2_MAX_EVENT_PAGES = 1000
SAMPLER_VERSION = "v2_volume_desc"   # candidate order: highest settled volume first (see addendum C1)
SAMPLER_V1 = "v1_recent_first"        # rows written before the addendum carry no tag
HORIZONS_MINUTES = (15, 60, 1440)  # primary 60 (prereg); 15 and 1440 are secondary
ONE_MIN_MAX_LIFE_S = int(3.4 * 86400)  # 1-minute candles only when life <= 3.4 days
MAX_PERIODS_PER_REQUEST = 5000        # Kalshi cap; see candlestick docs
DEFAULT_MIN_INTERVAL_S = 0.12         # ~8 requests/second, well inside public limits
RETRY_BACKOFF_S = (1, 2, 4, 8, 16)
USER_AGENT = "savehumanity-settled-history/sh04453c81 (public GET, demo only)"


class CollectorError(Exception):
    pass


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _guard_path(path: str) -> str:
    """Refuse anything that is not an allow-listed public read. Runs before I/O."""
    if not isinstance(path, str) or not path.startswith("/"):
        raise PermissionError("path must be an absolute API path")
    if not path.startswith(ALLOWED_PATH_PREFIXES):
        raise PermissionError(f"path not on the public read allow-list: {path.split('?')[0]}")
    lowered = path.lower()
    for fragment in FORBIDDEN_FRAGMENTS:
        if fragment in lowered:
            raise PermissionError(f"forbidden fragment in path: {fragment}")
    return path


def _demo_base() -> str:
    last_error = None
    for candidate in KALSHI_DEMO_BASE_URLS:
        if "/trade-api/v2" not in candidate or candidate.startswith("wss"):
            continue
        try:
            return _assert_demo_base_url(candidate)
        except Exception as exc:  # pragma: no cover - config guard
            last_error = exc
    raise CollectorError(f"no allow-listed demo base URL: {last_error}")


class PublicTransport:
    """Unsigned GET over urllib. Returns (status, parsed_json_or_None, raw_bytes)."""

    def __init__(self, base_url: str | None = None, min_interval_s: float = DEFAULT_MIN_INTERVAL_S,
                 timeout_s: float = 30.0):
        # Explicit URLs are validated too: no caller can point the collector at a production host.
        self.base_url = _assert_demo_base_url(base_url or _demo_base())
        self.min_interval_s = min_interval_s
        self.timeout_s = timeout_s
        self._last = 0.0
        self.requests_made = 0

    def get(self, path: str):
        _guard_path(path)
        for attempt in range(len(RETRY_BACKOFF_S) + 1):
            wait = self.min_interval_s - (time.monotonic() - self._last)
            if wait > 0:
                time.sleep(wait)
            self._last = time.monotonic()
            self.requests_made += 1
            req = urllib.request.Request(self.base_url + path, method="GET",
                                         headers={"Accept": "application/json", "User-Agent": USER_AGENT})
            try:
                with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
                    raw = resp.read()
                    return resp.status, _loads(raw), raw
            except urllib.error.HTTPError as exc:
                raw = exc.read() if hasattr(exc, "read") else b""
                if exc.code in (429, 500, 502, 503, 504) and attempt < len(RETRY_BACKOFF_S):
                    time.sleep(RETRY_BACKOFF_S[attempt])
                    continue
                return exc.code, _loads(raw), raw
            except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
                if attempt < len(RETRY_BACKOFF_S):
                    time.sleep(RETRY_BACKOFF_S[attempt])
                    continue
                return 0, None, str(exc).encode()
        return 0, None, b""  # pragma: no cover


def _loads(raw: bytes):
    try:
        return json.loads(raw.decode("utf-8")) if raw else None
    except (ValueError, UnicodeDecodeError):
        return None


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _dollars(value):
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _epoch(iso: str | None):
    if not iso:
        return None
    try:
        return int(datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp())
    except ValueError:
        return None


def paginate(transport, path_base: str, items_key: str, page_limit: int, max_pages: int,
             extra_params: dict | None = None):
    """Cursor pagination. Returns (items, page_meta, truncated)."""
    items, pages, cursor = [], [], None
    truncated = False
    for page_no in range(1, max_pages + 1):
        params = {"limit": page_limit, **(extra_params or {})}
        if cursor:
            params["cursor"] = cursor
        path = f"{path_base}?{urlencode(params)}"
        status, payload, raw = transport.get(path)
        meta = {"page": page_no, "path": path.split("?")[0], "status": status,
                "sha256": _sha(raw), "bytes": len(raw), "retrieved_at": utc_now_iso()}
        pages.append(meta)
        if status != 200 or not isinstance(payload, dict):
            meta["error"] = (payload or {}).get("message") if isinstance(payload, dict) else "non-json or non-200"
            break
        page_items = payload.get(items_key) or []
        items.extend(page_items)
        meta["count"] = len(page_items)
        cursor = payload.get("cursor") or None
        if not cursor or not page_items:
            break
        if page_no == max_pages:
            truncated = True
    return items, pages, truncated


def fetch_settled_events(transport, max_pages: int):
    items, pages, truncated = paginate(transport, "/events", "events", EVENT_PAGE_LIMIT, max_pages,
                                       {"status": "settled"})
    return items, pages, truncated


def fetch_settled_markets(transport, max_pages: int):
    items, pages, truncated = paginate(transport, "/markets", "markets", MARKET_PAGE_LIMIT, max_pages,
                                       {"status": "settled"})
    return items, pages, truncated


def build_market_rows(markets: list[dict], events: list[dict]) -> list[dict]:
    """Normalise raw market objects. Category join is by event_ticker; missing -> 'unknown'."""
    event_by_ticker = {}
    for ev in events:
        if isinstance(ev, dict) and ev.get("event_ticker"):
            event_by_ticker[ev["event_ticker"]] = ev
    rows = {}
    for m in markets:
        if not isinstance(m, dict) or not m.get("ticker"):
            continue
        ticker = m["ticker"]
        event_ticker = m.get("event_ticker") or ""
        ev = event_by_ticker.get(event_ticker, {})
        if ev.get("series_ticker"):
            series, series_source = ev["series_ticker"], "events"
        elif m.get("series_ticker"):
            series, series_source = m["series_ticker"], "markets"
        else:
            series, series_source = (event_ticker.split("-")[0] if event_ticker else ""), "ticker_prefix"
        category = ev.get("category") or "unknown"
        rows[ticker] = {
            "ticker": ticker,
            "event_ticker": event_ticker,
            "series_ticker": series,
            "series_source": series_source,
            "category": category,
            "title": (m.get("title") or "")[:160],
            "market_type": m.get("market_type"),
            "status": m.get("status"),
            "result": (m.get("result") or "").lower(),
            "settlement_value": _dollars(m.get("settlement_value_dollars")),
            "last_price": _dollars(m.get("last_price_dollars")),
            "open_time": m.get("open_time"),
            "close_time": m.get("close_time"),
            "open_epoch": _epoch(m.get("open_time") or m.get("created_time")),
            "close_epoch": _epoch(m.get("close_time")),
            "settlement_ts": m.get("settlement_ts"),
            "volume": _dollars(m.get("volume_fp")),
            "open_interest": _dollars(m.get("open_interest_fp")),
            "strike_type": m.get("strike_type"),
            "retrieved_at": utc_now_iso(),
        }
    return list(rows.values())


def parse_candles(payload) -> list[dict]:
    """Flatten the candlestick payload into comparable dicts (dollars as floats)."""
    out = []
    if not isinstance(payload, dict):
        return out
    for c in payload.get("candlesticks") or []:
        if not isinstance(c, dict) or c.get("end_period_ts") is None:
            continue
        yb = c.get("yes_bid") or {}
        ya = c.get("yes_ask") or {}
        pr = c.get("price") or {}
        out.append({
            "end_ts": int(c["end_period_ts"]),
            "yes_bid_close": _dollars(yb.get("close_dollars")),
            "yes_ask_close": _dollars(ya.get("close_dollars")),
            "price_close": _dollars(pr.get("close_dollars")),
            "volume": _dollars(c.get("volume_fp")),
            "open_interest": _dollars(c.get("open_interest_fp")),
        })
    out.sort(key=lambda r: r["end_ts"])
    return out


def pick_entry_candle(candles: list[dict], close_epoch: int, horizon_min: int):
    """Last candle whose end is at or before close - horizon (prereg entry rule)."""
    cutoff = close_epoch - horizon_min * 60
    eligible = [c for c in candles if c["end_ts"] <= cutoff]
    return eligible[-1] if eligible else None


def candle_period_for(open_epoch: int, close_epoch: int) -> int:
    life = max(0, close_epoch - open_epoch)
    return 1 if life <= ONE_MIN_MAX_LIFE_S else 60


def fetch_candles(transport, row: dict, period: int):
    """Try the live route, then the documented historical route. Returns (endpoint, candles, meta)."""
    open_e, close_e = row["open_epoch"], row["close_epoch"]
    start = max(open_e or close_e, close_e - period * 60 * MAX_PERIODS_PER_REQUEST + 60)
    qs = urlencode({"start_ts": start, "end_ts": close_e, "period_interval": period})
    ticker_q = quote(row["ticker"], safe="")
    series_q = quote(row["series_ticker"], safe="")
    routes = [
        ("live", f"/series/{series_q}/markets/{ticker_q}/candlesticks?{qs}"),
        ("historical", f"/historical/markets/{ticker_q}/candlesticks?{qs}"),
    ]
    last = None
    for name, path in routes:
        status, payload, raw = transport.get(path)
        last = {"route": name, "status": status, "sha256": _sha(raw), "retrieved_at": utc_now_iso()}
        if status == 200 and isinstance(payload, dict):
            return name, parse_candles(payload), last
    return None, [], last


def entry_row(row: dict, horizon_min: int, period: int, candles: list[dict], endpoint, meta: dict) -> dict:
    """Build the (ticker, horizon) record with executable quotes and exclusion reasons."""
    base = {"ticker": row["ticker"], "horizon_min": horizon_min, "candle_period_min": period,
            "endpoint": endpoint, "fetch": meta, "retrieved_at": utc_now_iso(),
            "result": row["result"], "close_epoch": row["close_epoch"], "open_epoch": row["open_epoch"],
            "category": row["category"], "series_ticker": row["series_ticker"],
            "volume": row["volume"], "close_time": row["close_time"]}
    if row["close_epoch"] is None or row["open_epoch"] is None:
        return {**base, "status": "excluded", "reason": "missing_times", "entry": None}
    if not candles:
        return {**base, "status": "no_candles", "reason": "no_candles_returned", "entry": None}
    cand = pick_entry_candle(candles, row["close_epoch"], horizon_min)
    if cand is None:
        return {**base, "status": "excluded", "reason": "no_candle_before_horizon", "entry": None}
    bid, ask = cand["yes_bid_close"], cand["yes_ask_close"]
    two_sided = bid is not None and ask is not None and 0 < bid <= ask < 1
    entry = {"end_ts": cand["end_ts"], "yes_bid": bid, "yes_ask": ask,
             "price_close": cand["price_close"], "candle_volume": cand["volume"],
             "age_s": row["close_epoch"] - cand["end_ts"] - horizon_min * 60,
             "two_sided": two_sided}
    if not two_sided:
        return {**base, "status": "excluded", "reason": "not_two_sided_at_entry", "entry": entry}
    return {**base, "status": "ok", "reason": "", "entry": entry}


def _read_gz_jsonl(path: str) -> list[dict]:
    if not os.path.exists(path):
        return []
    out = []
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def _write_gz_jsonl(path: str, rows: list[dict]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    # mtime=0 keeps the gzip byte-stable for identical content (reproducible diffs).
    with open(tmp, "wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
            for r in rows:
                gz.write((json.dumps(r, sort_keys=True) + "\n").encode("utf-8"))
    os.replace(tmp, path)


def _append_jsonl(path: str, row: dict) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, sort_keys=True) + "\n")


def select_candle_targets(rows: list[dict], attempted: set[str], limit: int,
                          order: str = "volume") -> list[dict]:
    """Deterministic candidate selection: binary, decided, traded markets not yet attempted.

    order="volume" (v2 addendum, default): highest settled volume first, ties by most recent close,
    then ticker.  order="recent" (v1, kept for the archived run and its tests): most recent close first.
    """
    pool = [r for r in rows
            if r["result"] in ("yes", "no")
            and (r["market_type"] in (None, "binary"))
            and (r["volume"] or 0) > 0
            and r["close_epoch"] is not None and r["open_epoch"] is not None
            and r["ticker"] not in attempted]
    if order == "recent":
        pool.sort(key=lambda r: (-r["close_epoch"], r["ticker"]))
    elif order == "volume":
        pool.sort(key=lambda r: (-(r["volume"] or 0), -r["close_epoch"], r["ticker"]))
    else:
        raise ValueError(f"unknown sampler order: {order}")
    return pool[:limit]


def _aggregates(rows: list[dict]) -> dict:
    """Counts over EVERY listed market (not only the traded rows that are persisted)."""
    traded = [r for r in rows if (r.get("volume") or 0) > 0]
    return {
        "listed_total": len(rows),
        "listed_result_counts": _count(rows, "result"),
        "listed_category_counts": _count(rows, "category"),
        "listed_with_volume": len(traded),
        "listed_with_volume_share": round(len(traded) / len(rows), 4) if rows else None,
    }


def run(max_market_pages: int, max_event_pages: int, max_candle_requests: int,
        time_budget_s: float, transport=None, data_root: str = ".",
        order: str = "volume") -> dict:
    started = time.monotonic()
    started_at = utc_now_iso()
    transport = transport or PublicTransport()
    summary: dict = {"started_at": started_at, "base_url": getattr(transport, "base_url", "injected")}

    events, ev_pages, ev_trunc = fetch_settled_events(transport, max_event_pages)
    markets, mk_pages, mk_trunc = fetch_settled_markets(transport, max_market_pages)
    summary.update({"events_seen": len(events), "events_truncated": ev_trunc,
                    "markets_seen": len(markets), "markets_truncated": mk_trunc,
                    "event_pages": ev_pages, "market_pages": mk_pages})

    new_rows = build_market_rows(markets, events)
    summary["sampler_version"] = SAMPLER_VERSION if order == "volume" else "v1_recent_first_replay"
    summary.update({f"run_{k}": v for k, v in _aggregates(new_rows).items()})
    # Compact persistence (addendum C3): keep traded rows only; untraded rows are counted above.
    snapshot_path = os.path.join(data_root, MARKETS_PATH)
    merged = {r["ticker"]: r for r in _read_gz_jsonl(snapshot_path)}
    for r in new_rows:
        merged[r["ticker"]] = r
    # Compact the WHOLE merged set, so rows written before the addendum are dropped too.
    all_rows = sorted((r for r in merged.values() if (r.get("volume") or 0) > 0),
                      key=lambda r: r["ticker"])
    _write_gz_jsonl(snapshot_path, all_rows)
    summary["markets_stored_total"] = len(all_rows)
    summary["binary_decided"] = sum(1 for r in all_rows if r["result"] in ("yes", "no"))
    summary["result_counts"] = _count(all_rows, "result")
    summary["category_counts"] = _count(all_rows, "category")

    entries_path = os.path.join(data_root, ENTRIES_PATH)
    prior_entries = _read_gz_jsonl(entries_path)
    attempted = {e["ticker"] for e in prior_entries}
    targets = select_candle_targets(all_rows, attempted, max_candle_requests, order=order)
    summary["candle_targets_pending_before_run"] = len(
        select_candle_targets(all_rows, attempted, 10**9, order=order))

    new_entries: list[dict] = []
    endpoint_counts: dict = {}
    markets_attempted = 0
    stopped_reason = "completed_targets"
    for row in targets:
        if time.monotonic() - started > time_budget_s:
            stopped_reason = "time_budget"
            break
        period = candle_period_for(row["open_epoch"], row["close_epoch"])
        endpoint, candles, meta = fetch_candles(transport, row, period)
        markets_attempted += 1
        endpoint_counts[endpoint or "none"] = endpoint_counts.get(endpoint or "none", 0) + 1
        for horizon in HORIZONS_MINUTES:
            rec = entry_row(row, horizon, period, candles, endpoint, meta)
            rec["sampler_version"] = summary["sampler_version"]
            new_entries.append(rec)
        attempted.add(row["ticker"])

    if new_entries:
        _write_gz_jsonl(entries_path, prior_entries + new_entries)
    summary.update({"candle_markets_attempted_this_run": markets_attempted,
        "entry_rows_written": len(new_entries), "stopped_reason": stopped_reason,
        "endpoint_counts": endpoint_counts,
        "entry_status_counts": _count(new_entries, "status"),
        "entry_reason_counts": _count(new_entries, "reason"),
        "requests_made": getattr(transport, "requests_made", None),
        "elapsed_s": round(time.monotonic() - started, 1), "finished_at": utc_now_iso()})
    _append_jsonl(os.path.join(data_root, RUN_LOG_PATH), summary)
    return summary


def _count(rows: list[dict], key: str) -> dict:
    out: dict = {}
    for r in rows:
        k = str(r.get(key))
        out[k] = out.get(k, 0) + 1
    return dict(sorted(out.items()))


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Public settled-market collector (demo, read-only GET).")
    p.add_argument("--max-market-pages", type=int, default=V2_MAX_MARKET_PAGES)
    p.add_argument("--max-event-pages", type=int, default=V2_MAX_EVENT_PAGES)
    p.add_argument("--max-candle-markets", type=int, default=1500)
    p.add_argument("--time-budget-s", type=float, default=1800.0)
    args = p.parse_args(argv)
    try:
        summary = run(args.max_market_pages, args.max_event_pages, args.max_candle_markets, args.time_budget_s)
    except (CollectorError, PermissionError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())

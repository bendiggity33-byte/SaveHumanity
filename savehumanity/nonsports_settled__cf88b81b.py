"""Series-scoped settled-outcome + pre-close quote collector for NON-SPORTS categories.

Issue #302, session arena/cf88b81b. Implements the sampling frame of the frozen
spec ``strategies_prereg/PREREG_cf88b81b_category_calibration_v2_series_frame.json``.

Why it exists
-------------
The #280 listing is capped at 1,000,000 settled markets and sorted by volume, so
the Elections and Mentions series never reach the sample (v1 analysis: 0 outcomes).
This collector lists settled markets PER SERIES (``/markets?status=settled&series_ticker=``)
for the non-sports series named in the public category probe, then fetches
executable YES quotes before close (candlesticks), using the same rules as #280.

Output schema is IDENTICAL to the #280 files, so
``savehumanity.category_research__cf88b81b.settled_calibration`` reads them unchanged.

What it does NOT do
-------------------
* Public, UNSIGNED GET only. No credentials are read. Paths are allow-listed and
  order/portfolio/account fragments are refused before any I/O.
* Demo hosts only (``kalshi_client._assert_demo_base_url``).
* It never places, prices or evaluates trades.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from urllib.parse import quote, urlencode

from urllib.parse import urlsplit

from .category_research__cf88b81b import canonical_category

# Kalshi demo READ host (HTTP 410 read_endpoint_moved on the legacy host from
# 2026-12-28; the server names this host). Read-only GETs only. Trading hosts are
# refused here on purpose. Shared client routing is owned by issue #294.
DEMO_READ_BASE_URL = "https://external-api-read.demo.kalshi.co/trade-api/v2"
DEMO_READ_HOSTS = frozenset({"external-api-read.demo.kalshi.co"})


def assert_demo_read_base(url: str) -> str:
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.hostname not in DEMO_READ_HOSTS:
        raise PermissionError(f"not an allow-listed demo READ host: {parts.hostname}")
    if not parts.path.rstrip("/").endswith("/trade-api/v2"):
        raise PermissionError("read base must end with /trade-api/v2")
    return url.rstrip("/")

DEFAULT_PROBE = os.path.join("data", "category_probe", "category_probe__sh41d75d7f.json")
DEFAULT_OUT_DIR = os.path.join("data", "category_research")
ENTRIES_NAME = "nonsports_entries__cf88b81b.jsonl.gz"
MARKETS_NAME = "nonsports_markets__cf88b81b.jsonl.gz"
RUN_LOG_NAME = "nonsports_run_log__cf88b81b.jsonl"

FRAME_CATEGORIES = ("Politics", "Elections", "Mentions", "Entertainment",
                    "Science and Technology", "Companies")
HORIZONS_MINUTES = (15, 60, 1440)
ONE_MIN_MAX_LIFE_S = int(3.4 * 86400)
MAX_PERIODS_PER_REQUEST = 5000
MARKET_PAGE_LIMIT = 1000
DEFAULT_MAX_MARKET_PAGES = 20
DEFAULT_CANDLE_CAP = 800
DEFAULT_MIN_INTERVAL_S = 0.12
RETRY_BACKOFF_S = (1, 2, 4, 8, 16)
USER_AGENT = "savehumanity-nonsports-settled/cf88b81b (public GET, demo only)"

ALLOWED_PATH_PREFIXES = (
    "/markets?",
    "/series/",               # only /series/{S}/markets/{T}/candlesticks is requested
    "/historical/markets/",   # only /historical/markets/{T}/candlesticks is requested
    "/exchange/status",
)
FORBIDDEN_FRAGMENTS = (
    "/orders", "/order", "/portfolio", "/cancel", "/amend", "/batched",
    "/api_keys", "/account", "/apikeys", "/communications", "/order_groups",
)


class CollectorError(Exception):
    pass


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def guard_path(path: str) -> str:
    """Refuse anything that is not an allow-listed public read. Runs before I/O."""
    if not isinstance(path, str) or not path.startswith("/"):
        raise PermissionError("path must be an absolute API path")
    if not path.startswith(ALLOWED_PATH_PREFIXES):
        raise PermissionError(f"path not on the public read allow-list: {path.split('?')[0]}")
    lowered = path.lower()
    for frag in FORBIDDEN_FRAGMENTS:
        if frag in lowered:
            raise PermissionError(f"forbidden fragment in path: {frag}")
    return path


def _loads(raw: bytes):
    try:
        return json.loads(raw.decode("utf-8")) if raw else None
    except (ValueError, UnicodeDecodeError):
        return None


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


class PublicTransport:
    """Unsigned GET over urllib. ``get`` returns (status, parsed_json_or_None, raw_bytes)."""

    def __init__(self, base_url: str | None = None, min_interval_s: float = DEFAULT_MIN_INTERVAL_S,
                 timeout_s: float = 30.0):
        self.base_url = assert_demo_read_base(base_url or DEMO_READ_BASE_URL)
        self.min_interval_s = min_interval_s
        self.timeout_s = timeout_s
        self._last = 0.0
        self.requests_made = 0

    def get(self, path: str):
        guard_path(path)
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


# --- frame --------------------------------------------------------------------
def load_frame(probe_path: str, categories=FRAME_CATEGORIES, per_category_cap: int = 25) -> list[dict]:
    """(series, category) pairs from the public probe snapshot's top_series lists."""
    probe = json.load(open(probe_path, encoding="utf-8"))
    frame, seen = [], set()
    wanted = set(categories)
    for cat in probe.get("categories", []):
        label = cat.get("category")
        canon = canonical_category(label)
        if canon not in wanted:
            continue
        for s in (cat.get("top_series") or [])[:per_category_cap]:
            ser = s.get("series")
            if ser and ser not in seen:
                seen.add(ser)
                frame.append({"series": ser, "category": canon, "probe_open_markets": s.get("open_markets")})
    return frame


# --- listing ------------------------------------------------------------------
def paginate_markets(transport, series: str, max_pages: int):
    """Cursor pagination over settled markets of one series. Returns (items, pages, truncated)."""
    items, pages, cursor, truncated = [], [], None, False
    for page_no in range(1, max_pages + 1):
        params = {"status": "settled", "series_ticker": series, "limit": MARKET_PAGE_LIMIT}
        if cursor:
            params["cursor"] = cursor
        path = f"/markets?{urlencode(params)}"
        status, payload, raw = transport.get(path)
        meta = {"page": page_no, "series": series, "status": status, "sha256": _sha(raw),
                "bytes": len(raw), "retrieved_at": utc_now_iso()}
        pages.append(meta)
        if status != 200 or not isinstance(payload, dict):
            meta["error"] = (payload or {}).get("message") if isinstance(payload, dict) else "non-json or non-200"
            break
        page_items = payload.get("markets") or []
        items.extend(page_items)
        meta["count"] = len(page_items)
        cursor = payload.get("cursor") or None
        if not cursor or not page_items:
            break
        if page_no == max_pages:
            truncated = True
    return items, pages, truncated


def build_market_rows(markets: list[dict], series: str, category: str) -> list[dict]:
    rows = {}
    for m in markets:
        if not isinstance(m, dict) or not m.get("ticker"):
            continue
        t = m["ticker"]
        rows[t] = {
            "ticker": t,
            "event_ticker": m.get("event_ticker") or "",
            "series_ticker": series,
            "series_source": "series_listing",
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
            "volume": _dollars(m.get("volume_fp") if m.get("volume_fp") is not None else m.get("volume")),
            "open_interest": _dollars(m.get("open_interest_fp")),
            "strike_type": m.get("strike_type"),
            "retrieved_at": utc_now_iso(),
        }
    return list(rows.values())


# --- candles (same rules as #280) ----------------------------------------------
def parse_candles(payload) -> list[dict]:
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


def select_candle_targets(rows: list[dict], cap: int):
    """Settled markets with volume > 0, largest volume first. Returns (targets, not_attempted)."""
    traded = [r for r in rows if r["result"] in ("yes", "no") and r["close_epoch"] is not None
              and r["open_epoch"] is not None and (r["volume"] or 0) > 0]
    traded.sort(key=lambda r: (-(r["volume"] or 0), r["ticker"]))
    return traded[:cap], max(0, len(traded) - cap)


# --- orchestration ----------------------------------------------------------------
def _write_gz_jsonl(path: str, rows: list[dict]) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, sort_keys=True) + "\n")


def run(transport, probe_path: str, out_dir: str, candle_cap: int = DEFAULT_CANDLE_CAP,
        max_market_pages: int = DEFAULT_MAX_MARKET_PAGES, frame: list[dict] | None = None,
        run_id: str | None = None) -> dict:
    frame = frame if frame is not None else load_frame(probe_path)
    run_id = run_id or utc_now_iso()
    all_markets, all_entries, pages_log, series_log = [], [], [], []
    for item in frame:
        ser, cat = item["series"], item["category"]
        listed, pages, truncated = paginate_markets(transport, ser, max_market_pages)
        pages_log.extend(pages)
        rows = build_market_rows(listed, ser, cat)
        all_markets.extend(rows)
        series_log.append({"series": ser, "category": cat, "listed": len(listed),
                           "listing_truncated": truncated,
                           "settled_with_volume": sum(1 for r in rows if (r["volume"] or 0) > 0),
                           "error": next((p.get("error") for p in pages if p.get("error")), None)})
    targets, not_attempted = select_candle_targets(all_markets, candle_cap)
    attempts, route_counts = 0, {"live": 0, "historical": 0, "none": 0}
    for row in targets:
        if row["open_epoch"] is None or row["close_epoch"] is None:
            continue
        period = candle_period_for(row["open_epoch"], row["close_epoch"])
        endpoint, candles, meta = fetch_candles(transport, row, period)
        attempts += 1
        route_counts[endpoint or "none"] += 1
        for h in HORIZONS_MINUTES:
            all_entries.append(entry_row(row, h, period, candles, endpoint, meta))
    _write_gz_jsonl(os.path.join(out_dir, MARKETS_NAME), all_markets)
    _write_gz_jsonl(os.path.join(out_dir, ENTRIES_NAME), all_entries)
    summary = {
        "run_id": run_id,
        "frame_series": len(frame),
        "markets_listed": len(all_markets),
        "markets_settled_with_volume": sum(1 for r in all_markets if (r["volume"] or 0) > 0),
        "candle_targets": len(targets),
        "candle_requests_attempted": attempts,
        "candle_route_counts": route_counts,
        "not_attempted_due_to_cap": not_attempted,
        "entries_written": len(all_entries),
        "entries_status": {s: sum(1 for e in all_entries if e["status"] == s)
                           for s in sorted({e["status"] for e in all_entries})},
        "requests_made": getattr(transport, "requests_made", None),
        "series": series_log,
        "generated_at_utc": utc_now_iso(),
    }
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, RUN_LOG_NAME), "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"summary": summary, "pages": pages_log}, sort_keys=True) + "\n")
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Series-scoped settled + quote collector (non-sports, public GET).")
    ap.add_argument("--probe", default=DEFAULT_PROBE)
    ap.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    ap.add_argument("--candle-cap", type=int, default=DEFAULT_CANDLE_CAP)
    ap.add_argument("--max-market-pages", type=int, default=DEFAULT_MAX_MARKET_PAGES)
    args = ap.parse_args(argv)
    summary = run(PublicTransport(), args.probe, args.out_dir, args.candle_cap, args.max_market_pages)
    print(json.dumps({k: v for k, v in summary.items() if k != "series"}, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

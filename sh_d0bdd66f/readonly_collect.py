"""Isolated, GET-only Kalshi DEMO evidence collection for arena/d0bdd66f.

The collector authenticates with Ed25519 before any market read.  It has no
order/cancel method and no non-GET request path.  Raw API payloads are recursively
sanitized before persistence; authentication balance contents are never saved.
Every page has a checkpoint, and pagination truncation is explicit.
"""
from __future__ import annotations

import argparse
import base64
import gzip
import hashlib
import json
import os
import re
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Iterable

from .read_only_auth import (
    ALLOWED_DEMO_HOSTS,
    _load_key_with_format,
    assert_demo_url,
    build_auth_headers,
)

READ_BASE = "https://external-api-read.demo.kalshi.co/trade-api/v2"
MAX_RESPONSE_BYTES = 25 * 1024 * 1024
SAFE_CODE = re.compile(r"^[A-Za-z0-9_.-]{1,100}$")
TICKER = r"[A-Za-z0-9_.-]+"
EXACT_READ_PATHS = {
    "/portfolio/balance",
    "/historical/cutoff",
    "/series",
    "/events",
    "/markets",
    "/historical/markets",
}
DETAIL_PATH = re.compile(rf"^/markets/({TICKER})$")
EVENT_PATH = re.compile(rf"^/events/({TICKER})$")
ORDERBOOK_PATH = re.compile(rf"^/markets/({TICKER})/orderbook$")
CANDLE_PATH = re.compile(
    rf"^/series/({TICKER})/markets/({TICKER})/candlesticks$"
)
SENSITIVE_KEY = re.compile(
    r"(^|_)(key|token|secret|signature|password|credential|account|subaccount)(_|$)",
    re.IGNORECASE,
)
SENSITIVE_EXACT = {
    "client_order_id", "private_key", "public_key", "access_key", "key_id",
    "primary_participant_key", "api_key", "api_key_id",
}
REQUESTED_CATEGORY_ALIASES = {
    "sports": {"sports"}, "weather": {"climate and weather", "weather"},
    "culture": {"culture"}, "elections": {"elections"}, "politics": {"politics"},
    "mentions": {"mentions"}, "crypto": {"crypto"}, "economics": {"economics"},
    "finance": {"finance", "financials"}, "commodities": {"commodities"},
    "companies": {"companies"}, "technology": {"science and technology", "technology"},
    "science": {"science and technology", "science"},
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def run_identifier() -> str:
    return "sh-d0bdd66f-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + f"-{os.getpid()}"


def sanitize(value: Any) -> Any:
    """Recursively remove credential/account-like fields from JSON data."""
    if isinstance(value, dict):
        clean: dict[str, Any] = {}
        for key, item in value.items():
            if key in SENSITIVE_EXACT or SENSITIVE_KEY.search(str(key)):
                continue
            clean[str(key)] = sanitize(item)
        return clean
    if isinstance(value, list):
        return [sanitize(item) for item in value]
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def append_jsonl(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    compressed = path.with_name(path.name + ".gz")
    if not path.exists() and compressed.exists():
        # A resumed run may start after finalization compressed the prior pages.
        # Restore the old raw stream before appending so it is not lost on read.
        with gzip.open(compressed, "rt", encoding="utf-8") as source, path.open("w", encoding="utf-8") as target:
            shutil.copyfileobj(source, target)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists() and path.suffix == ".jsonl":
        compressed = path.with_name(path.name + ".gz")
        if compressed.exists():
            path = compressed
    if not path.exists():
        return []
    rows = []
    opener = gzip.open if path.suffix == ".gz" else Path.open
    if path.suffix == ".gz":
        handle = opener(path, "rt", encoding="utf-8")
    else:
        handle = opener(path, encoding="utf-8")
    with handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    temporary = path.with_name(path.name + ".tmp")
    path.parent.mkdir(parents=True, exist_ok=True)
    with temporary.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    os.replace(temporary, path)


def compress_jsonl(output: Path) -> list[Path]:
    """Deterministically gzip every JSONL evidence file and remove the raw copy."""
    compressed_paths = []
    for path in sorted(output.rglob("*.jsonl")):
        compressed = path.with_name(path.name + ".gz")
        with path.open("rb") as source, compressed.open("wb") as raw:
            with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as target:
                shutil.copyfileobj(source, target)
        path.unlink()
        compressed_paths.append(compressed)
    return compressed_paths


def validate_read_path(path: str) -> str:
    """Allow only documented read paths; never accept a mutation path."""
    parsed = urllib.parse.urlsplit(path)
    if parsed.scheme or parsed.netloc or parsed.query or parsed.fragment:
        raise PermissionError("read path must be a local path without query/fragment")
    if any(segment in {".", ".."} for segment in parsed.path.split("/")):
        raise PermissionError("dot path segments are refused")
    if parsed.path in {"/markets/trades", "/events/multivariate"}:
        raise PermissionError("this listing is outside the collector's allowlist")
    if parsed.path in EXACT_READ_PATHS:
        return parsed.path
    if DETAIL_PATH.fullmatch(parsed.path) or EVENT_PATH.fullmatch(parsed.path) or ORDERBOOK_PATH.fullmatch(parsed.path):
        return parsed.path
    if CANDLE_PATH.fullmatch(parsed.path):
        return parsed.path
    raise PermissionError("path is not on the isolated read-only allowlist")


def safe_error_code(payload: Any) -> str | None:
    if not isinstance(payload, dict):
        return None
    error = payload.get("error")
    candidates = [payload.get("code")]
    if isinstance(error, dict):
        candidates.append(error.get("code"))
    for candidate in candidates:
        if isinstance(candidate, str) and SAFE_CODE.fullmatch(candidate):
            return candidate
    return None


class DemoRedirectError(Exception):
    pass


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise DemoRedirectError("redirect refused")


@dataclass
class Response:
    path: str
    query: str
    status: int | None
    payload: dict[str, Any] | None
    attempts: int
    error_code: str | None
    received_utc: str

    def metadata(self) -> dict[str, Any]:
        return {
            "method": "GET",
            "path": self.path,
            "query": self.query,
            "status": self.status,
            "attempts": self.attempts,
            "error_code": self.error_code,
            "received_utc": self.received_utc,
        }


class DemoReadClient:
    """A client exposing only signed or unsigned GET operations."""

    def __init__(self, key_id: str, private_key: Any, *, timeout: float = 20.0,
                 max_attempts: int = 3, opener: Any = None):
        self.key_id = key_id
        self.private_key = private_key
        self.timeout = timeout
        self.max_attempts = max_attempts
        self.opener = opener or urllib.request.build_opener(_NoRedirect())

    def get(self, path: str, params: dict[str, Any] | None = None, *,
            authenticated: bool = True) -> Response:
        path = validate_read_path(path)
        query = urllib.parse.urlencode({k: v for k, v in (params or {}).items() if v is not None})
        url = READ_BASE + path + (("?" + query) if query else "")
        parsed = urllib.parse.urlsplit(url)
        # The auth helper deliberately rejects queries; validate the same origin
        # and path after removing only the query for that check.
        assert_demo_url(urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, parsed.path, "", "")))
        if parsed.query and len(parsed.query) > 8192:
            raise PermissionError("query string is too long")
        last_response: Response | None = None
        for attempt in range(1, self.max_attempts + 1):
            headers = {"Accept": "application/json", "User-Agent": "SaveHumanity-d0bdd66f-readonly/1.0"}
            if authenticated:
                timestamp = str(int(time.time() * 1000))
                headers.update(build_auth_headers(self.key_id, self.private_key, "GET", parsed.path, timestamp))
            request = urllib.request.Request(url, headers=headers, method="GET")
            try:
                with self.opener.open(request, timeout=self.timeout) as response:
                    status = response.status
                    raw = response.read(MAX_RESPONSE_BYTES + 1)
                    if len(raw) > MAX_RESPONSE_BYTES:
                        return Response(path, query, status, None, attempt, "response_too_large", utc_now())
                    try:
                        payload = json.loads(raw.decode("utf-8"))
                    except (ValueError, UnicodeDecodeError):
                        return Response(path, query, status, None, attempt, "invalid_json", utc_now())
                    if not isinstance(payload, dict):
                        return Response(path, query, status, None, attempt, "non_object_response", utc_now())
                    return Response(path, query, status, payload, attempt, None, utc_now())
            except urllib.error.HTTPError as exc:
                status = exc.code
                try:
                    payload = json.loads(exc.read(65536).decode("utf-8", errors="replace"))
                except (ValueError, UnicodeDecodeError):
                    payload = None
                code = "redirect_refused" if 300 <= status < 400 else (safe_error_code(payload) or "http_error")
                last_response = Response(path, query, status, None, attempt, code, utc_now())
                if status in {429, 500, 502, 503, 504} and attempt < self.max_attempts:
                    time.sleep(min(2 ** (attempt - 1), 4))
                    continue
                return last_response
            except DemoRedirectError:
                return Response(path, query, None, None, attempt, "redirect_refused", utc_now())
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                last_response = Response(
                    path, query, None, None, attempt, "transport_" + type(exc).__name__, utc_now()
                )
                if attempt < self.max_attempts:
                    time.sleep(min(2 ** (attempt - 1), 4))
                    continue
                return last_response
        return last_response or Response(path, query, None, None, self.max_attempts, "request_failed", utc_now())


def new_result(run_id: str) -> dict[str, Any]:
    return {
        "schema": "arena-d0bdd66f.readonly-collection.v1",
        "run_id": run_id,
        "started_utc": utc_now(),
        "updated_utc": utc_now(),
        "mode": "read_only",
        "read_only": True,
        "orders_placed": 0,
        "authenticated": False,
        "ok": False,
        "complete": False,
        "credentials_present": False,
        "key_type": "unverified",
        "key_secret_format": "unverified",
        "demo_base_url": READ_BASE,
        "balance_values_recorded": False,
        "requests": [],
        "stages": {},
        "errors": [],
        "limitations": [],
    }


def call(client: DemoReadClient, result: dict[str, Any], output: Path, path: str,
         params: dict[str, Any] | None = None, *, authenticated: bool = True,
         persist: bool = True) -> Response:
    response = client.get(path, params, authenticated=authenticated)
    result["requests"].append(response.metadata())
    if persist and response.status == 200 and response.payload is not None:
        append_jsonl(output / "responses.jsonl", {
            "request": response.metadata(), "payload": sanitize(response.payload),
        })
    result["updated_utc"] = utc_now()
    write_json(output / "run_summary.json", result)
    return response


def save_checkpoint(output: Path, result: dict[str, Any], status: str = "running") -> None:
    write_json(output / "checkpoint.json", {
        "version": 1,
        "run_id": result["run_id"],
        "status": status,
        "updated_utc": utc_now(),
        "stages": result["stages"],
    })


def paginate(client: DemoReadClient, result: dict[str, Any], output: Path, *,
             stage: str, path: str, params: dict[str, Any], key: str,
             id_field: str, max_pages: int, resume: bool) -> None:
    state = result["stages"].setdefault(stage, {
        "status": "pending", "next_page": 0, "cursor": "", "rows": 0,
    })
    if state.get("status") == "complete":
        return
    page = int(state.get("next_page", 0)) if resume else 0
    cursor = str(state.get("cursor", "")) if resume else ""
    if not resume:
        state.update({"status": "running", "next_page": 0, "cursor": "", "rows": 0})
    else:
        state["status"] = "running"
    seen_cursors = {cursor} if cursor else set()
    while page < max_pages:
        query = dict(params)
        if cursor:
            query["cursor"] = cursor
        response = call(client, result, output, path, query)
        if response.status != 200 or response.payload is None:
            state.update({"status": "error", "error_code": response.error_code or "bad_response"})
            result["errors"].append({"stage": stage, "page": page + 1,
                                     "status": response.status, "error_code": response.error_code})
            save_checkpoint(output, result)
            return
        rows = response.payload.get(key)
        if not isinstance(rows, list):
            state.update({"status": "error", "error_code": "missing_response_list"})
            result["errors"].append({"stage": stage, "page": page + 1,
                                     "error_code": "missing_response_list"})
            save_checkpoint(output, result)
            return
        missing_ids = 0
        for row in rows:
            if not isinstance(row, dict):
                continue
            identifier = row.get(id_field)
            if not identifier:
                missing_ids += 1
            append_jsonl(output / f"{stage}.jsonl", {
                "id": str(identifier) if identifier else None,
                "received_utc": response.received_utc,
                "data": sanitize(row),
            })
        state["rows"] = int(state.get("rows", 0)) + len(rows)
        state["missing_ids"] = int(state.get("missing_ids", 0)) + missing_ids
        page += 1
        state["next_page"] = page
        cursor = str(response.payload.get("cursor") or "")
        state["cursor"] = cursor
        if not cursor:
            state["status"] = "complete"
            state["truncated"] = False
            save_checkpoint(output, result)
            return
        if cursor in seen_cursors:
            state.update({"status": "error", "error_code": "cursor_repeated"})
            result["errors"].append({"stage": stage, "page": page, "error_code": "cursor_repeated"})
            save_checkpoint(output, result)
            return
        seen_cursors.add(cursor)
        save_checkpoint(output, result)
    state["status"] = "complete_partial" if cursor else "complete"
    state["truncated"] = bool(cursor)
    result["limitations"].append(f"{stage}: page cap reached; truncation={bool(cursor)}")
    save_checkpoint(output, result)


def fetch_one(client: DemoReadClient, result: dict[str, Any], output: Path, *,
              stage: str, path: str, params: dict[str, Any] | None = None,
              key: str | None = None) -> dict[str, Any] | None:
    state = result["stages"].setdefault(stage, {"status": "pending"})
    if state.get("status") in {"complete", "complete_partial"}:
        return None
    response = call(client, result, output, path, params)
    if response.status != 200 or response.payload is None:
        state.update({"status": "error", "error_code": response.error_code or "bad_response"})
        result["errors"].append({"stage": stage, "status": response.status,
                                 "error_code": response.error_code})
        save_checkpoint(output, result)
        return None
    payload = response.payload
    if key is not None and not isinstance(payload.get(key), list):
        state.update({"status": "error", "error_code": "missing_response_list"})
        result["errors"].append({"stage": stage, "error_code": "missing_response_list"})
        save_checkpoint(output, result)
        return None
    if key is not None:
        for row in payload[key]:
            if isinstance(row, dict):
                append_jsonl(output / f"{stage}.jsonl", {
                    "id": str(row.get("ticker") or ""), "received_utc": response.received_utc,
                    "data": sanitize(row),
                })
    else:
        write_json(output / f"{stage}.json", sanitize(payload))
    state.update({"status": "complete", "rows": len(payload.get(key, [])) if key else 1})
    save_checkpoint(output, result)
    return payload


def parse_decimal(value: Any) -> Decimal | None:
    try:
        return Decimal(str(value)) if value is not None else None
    except (InvalidOperation, ValueError, TypeError):
        return None


def parse_time(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        pass
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def quote_state(market: dict[str, Any]) -> str:
    bid = parse_decimal(market.get("yes_bid_dollars"))
    ask = parse_decimal(market.get("yes_ask_dollars"))
    if bid is None or ask is None:
        return "missing"
    if bid <= 0 or ask >= 1 or bid == 0 or ask == 0:
        return "boundary"
    if bid > ask:
        return "crossed"
    return "two_sided_strict"


def row_identity(row: dict[str, Any]) -> str:
    if row.get("id"):
        return str(row["id"])
    return "json:" + hashlib.sha256(
        json.dumps(row.get("data", {}), sort_keys=True).encode("utf-8")
    ).hexdigest()


def dedup(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], int]:
    selected: dict[str, dict[str, Any]] = {}
    duplicates = 0
    for row in rows:
        identity = row_identity(row)
        if identity in selected:
            duplicates += 1
            previous = selected[identity]
            if str(row.get("received_utc", "")) >= str(previous.get("received_utc", "")):
                selected[identity] = row
        else:
            selected[identity] = row
    return list(selected.values()), duplicates


def context_for(data: dict[str, Any], events: dict[str, dict[str, Any]],
                series: dict[str, dict[str, Any]]) -> tuple[dict[str, Any], dict[str, Any]]:
    event = events.get(str(data.get("event_ticker") or ""), {})
    series_ticker = str(event.get("series_ticker") or data.get("series_ticker") or "")
    series_data = series.get(series_ticker, {})
    return event, series_data


def category_for(event: dict[str, Any], series: dict[str, Any]) -> tuple[str, str]:
    if event.get("category"):
        return str(event["category"]), "event.category"
    if series.get("category"):
        return str(series["category"]), "series.category"
    categories = series.get("categories")
    if isinstance(categories, list) and categories:
        return str(categories[0]), "series.categories[0]"
    return "unmapped", "unmapped"


def event_map(output: Path) -> dict[str, dict[str, Any]]:
    """Join listing events with explicitly fetched metadata-only event details."""
    events: dict[str, dict[str, Any]] = {}
    for filename in ("events.jsonl", "event_details.jsonl"):
        for row in read_jsonl(output / filename):
            data = row.get("data") or {}
            event_ticker = str(data.get("event_ticker") or "")
            if event_ticker:
                events[event_ticker] = data
    return events


def normalized_markets(output: Path, *, historical: bool = False) -> tuple[list[dict[str, Any]], int]:
    stage = "historical_markets" if historical else "open_markets"
    rows = read_jsonl(output / f"{stage}.jsonl")
    event_rows = read_jsonl(output / "events.jsonl")
    series_rows = read_jsonl(output / "series.jsonl")
    events = event_map(output)
    series: dict[str, dict[str, Any]] = {}
    nested: list[dict[str, Any]] = []
    for row in event_rows:
        data = row.get("data") or {}
        for market in data.get("markets") or []:
            if isinstance(market, dict) and market.get("ticker"):
                nested.append({"id": str(market["ticker"]), "received_utc": row.get("received_utc"),
                               "data": sanitize(market)})
    for row in series_rows:
        data = row.get("data") or {}
        if data.get("ticker"):
            series[str(data["ticker"])] = data
    if not historical:
        rows = rows + nested
    combined, duplicates = dedup(rows)
    normalized = []
    for row in combined:
        data = row.get("data") or {}
        event, series_data = context_for(data, events, series)
        category, category_source = category_for(event, series_data)
        normalized.append({
            "ticker": data.get("ticker") or row.get("id"),
            "data": data,
            "event": {k: v for k, v in event.items() if k != "markets"},
            "series": series_data,
            "category": category,
            "category_source": category_source,
            "received_utc": row.get("received_utc"),
        })
    return normalized, duplicates


def market_rank(row: dict[str, Any]) -> tuple[int, Decimal, str]:
    market = row.get("data") or {}
    volume = parse_decimal(market.get("volume_24h_fp") or market.get("volume_fp")) or Decimal(0)
    return (0 if quote_state(market) == "two_sided_strict" else 1, -volume, str(row.get("ticker")))


def select_detail_markets(markets: list[dict[str, Any]], limit: int) -> list[dict[str, Any]]:
    return sorted(markets, key=market_rank)[:limit]


def select_event_markets(markets: list[dict[str, Any]], known_events: dict[str, dict[str, Any]],
                         limit: int) -> tuple[list[dict[str, Any]], int, int]:
    """Choose one market per missing/incomplete event, without ticker guessing."""
    eligible: dict[str, dict[str, Any]] = {}
    invalid = 0
    for row in markets:
        market = row.get("data") or {}
        event_ticker = str(market.get("event_ticker") or "")
        if not event_ticker or not re.fullmatch(TICKER, event_ticker):
            invalid += 1
            continue
        known = known_events.get(event_ticker, {})
        if event_ticker in known_events and known.get("series_ticker") and known.get("category"):
            continue
        eligible.setdefault(event_ticker, row)
    selected = sorted(eligible.values(), key=market_rank)[:max(0, limit)]
    return selected, invalid, max(0, len(eligible) - len(selected))


def select_candle_markets(markets: list[dict[str, Any]], limit: int,
                          existing_tickers: set[str] | None = None) -> tuple[list[dict[str, Any]], int]:
    """Only select rows whose explicit event and series records both joined."""
    existing_tickers = existing_tickers or set()
    candidates = []
    for row in markets:
        market = row.get("data") or {}
        event = row.get("event") or {}
        series = row.get("series") or {}
        event_series = str(event.get("series_ticker") or "")
        ticker = str(market.get("ticker") or row.get("ticker") or "")
        if ticker in existing_tickers:
            continue
        if (not event_series or series.get("ticker") != event_series
                or not re.fullmatch(TICKER, event_series) or not re.fullmatch(TICKER, ticker)):
            continue
        candidates.append(row)
    selected = sorted(candidates, key=market_rank)[:max(0, limit)]
    return selected, max(0, len(candidates) - len(selected))


def series_category_names(data: dict[str, Any]) -> list[str]:
    """Return only explicit Kalshi category labels; never infer from tickers."""
    categories = data.get("categories")
    if isinstance(categories, list):
        return [str(value) for value in categories if value]
    if data.get("category"):
        return [str(data["category"])]
    return []


def requested_series_coverage(series_rows: list[dict[str, Any]]) -> tuple[dict[str, Any], dict[str, Any]]:
    aliases = REQUESTED_CATEGORY_ALIASES
    category_counts: dict[str, int] = {}
    requested: dict[str, dict[str, Any]] = {}
    for label, accepted in aliases.items():
        requested[label] = {
            "status": "not_observed_in_this_snapshot", "series_count": 0,
            "observed_categories": [], "series_tickers": [],
        }
    for row in series_rows:
        data = row.get("data") or {}
        ticker = str(data.get("ticker") or row.get("id") or "")
        if not ticker:
            continue
        names = series_category_names(data)
        for name in names:
            category_counts[name] = category_counts.get(name, 0) + 1
        lowered_names = {name.lower(): name for name in names}
        for label, accepted in aliases.items():
            matches = sorted({lowered_names[name] for name in lowered_names.keys() & accepted})
            if not matches:
                continue
            entry = requested[label]
            entry["series_count"] += 1
            entry["observed_categories"] = sorted(set(entry["observed_categories"]) | set(matches))
            if len(entry["series_tickers"]) < 5:
                entry["series_tickers"].append(ticker)
            entry["status"] = "observed"
    return category_counts, requested


def aggregate(output: Path, result: dict[str, Any]) -> dict[str, Any]:
    open_markets, open_duplicates = normalized_markets(output)
    historical_markets, historical_duplicates = normalized_markets(output, historical=True)
    events, event_duplicates = dedup(read_jsonl(output / "events.jsonl"))
    series, series_duplicates = dedup(read_jsonl(output / "series.jsonl"))
    write_jsonl(output / "markets_dedup.jsonl", open_markets)
    write_jsonl(output / "historical_markets_dedup.jsonl", historical_markets)
    write_jsonl(output / "events_dedup.jsonl", events)
    write_jsonl(output / "series_dedup.jsonl", series)

    categories: dict[str, dict[str, Any]] = {}
    # Derive offsets from the recorded run clock, not the machine running a report
    # regeneration, so identical evidence produces identical derived metrics.
    now = parse_time(result.get("completed_utc") or result.get("updated_utc") or result.get("started_utc"))
    if now is None:
        now = time.time()
    for row in open_markets:
        market = row.get("data") or {}
        category = str(row.get("category") or "unmapped")
        bucket = categories.setdefault(category, {
            "category": category, "open_markets": 0, "strict_two_sided": 0,
            "boundary_quotes": 0, "crossed_quotes": 0, "missing_quotes": 0,
            "close_offsets_seconds": [], "quote_ages_seconds": [], "sample_tickers": [],
            "kalshi_settlement_fields_present": 0,
        })
        bucket["open_markets"] += 1
        state = quote_state(market)
        if state == "two_sided_strict":
            bucket["strict_two_sided"] += 1
        elif state == "boundary":
            bucket["boundary_quotes"] += 1
        elif state == "crossed":
            bucket["crossed_quotes"] += 1
        else:
            bucket["missing_quotes"] += 1
        close = parse_time(market.get("close_time"))
        if close is not None:
            bucket["close_offsets_seconds"].append(close - now)
        updated = parse_time(market.get("updated_time"))
        received = parse_time(row.get("received_utc"))
        if updated is not None and received is not None:
            bucket["quote_ages_seconds"].append(max(0.0, received - updated))
        if market.get("result") and market.get("settlement_ts") and (
            market.get("rules_primary") or market.get("rules_secondary")
        ):
            bucket["kalshi_settlement_fields_present"] += 1
        if len(bucket["sample_tickers"]) < 5:
            bucket["sample_tickers"].append({
                "ticker": market.get("ticker"), "title": market.get("title"),
                "close_time": market.get("close_time"),
                "yes_bid_dollars": market.get("yes_bid_dollars"),
                "yes_ask_dollars": market.get("yes_ask_dollars"),
                "quote_state": state,
            })
    category_rows = []
    for category, bucket in sorted(categories.items()):
        for field in ("close_offsets_seconds", "quote_ages_seconds"):
            values = sorted(bucket.pop(field))
            bucket[field.replace("_seconds", "_seconds_median")] = (
                values[len(values) // 2] if values else None
            )
        category_rows.append(bucket)
    write_json(output / "category_summary.json", category_rows)

    aliases = REQUESTED_CATEGORY_ALIASES
    universe = {}
    for label, accepted in aliases.items():
        matches = [row for row in category_rows if row["category"].lower() in accepted]
        universe[label] = {
            "observed_categories": [row["category"] for row in matches],
            "open_markets": sum(row["open_markets"] for row in matches),
            "strict_two_sided": sum(row["strict_two_sided"] for row in matches),
            "status": "observed" if matches else "not_observed_in_this_snapshot",
        }
    series_category_counts, series_universe = requested_series_coverage(series)
    settlement_rows = sum(
        1 for row in historical_markets
        if (row.get("data") or {}).get("result")
        and (row.get("data") or {}).get("settlement_ts")
    )
    result["aggregation"] = {
        "open_markets_unique": len(open_markets),
        "open_market_duplicates_removed": open_duplicates,
        "historical_markets_unique": len(historical_markets),
        "historical_duplicates_removed": historical_duplicates,
        "events_unique": len(events), "event_duplicates_removed": event_duplicates,
        "series_unique": len(series), "series_duplicates_removed": series_duplicates,
        "categories": category_rows,
        "requested_universe_coverage": universe,
        "series_category_counts": dict(sorted(series_category_counts.items())),
        "requested_series_coverage": series_universe,
        "historical_kalshi_settlement_fields_present": settlement_rows,
        "settlement_verification": "Kalshi fields only; not independently verified official outcomes",
        "boundary_quotes_preserved_not_midpointed": True,
    }
    return result["aggregation"]


def write_report(output: Path, result: dict[str, Any]) -> None:
    aggregation = result.get("aggregation", {})
    lines = [
        "# Kalshi DEMO read-only collection — arena/d0bdd66f", "",
        f"- Run: `{result['run_id']}`", f"- Started: `{result.get('started_utc')}`",
        f"- Authenticated: **{result.get('authenticated')}**; orders placed: **{result.get('orders_placed')}**",
        f"- Open markets unique: **{aggregation.get('open_markets_unique', 0)}**",
        f"- Historical markets unique: **{aggregation.get('historical_markets_unique', 0)}**",
        "- All Kalshi requests were GETs to allowlisted DEMO hosts; redirects were refused.",
        "- Balance values, credentials, signatures, and raw authentication payloads were not persisted.",
        "- Settlement fields are Kalshi-provided fields, not independent official-outcome proof.", "",
        "## Categories", "", "| Category | Open markets | Strict two-sided | Boundary | Crossed | Missing | Median sec to close |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in aggregation.get("categories", []):
        lines.append(
            f"| {row['category']} | {row['open_markets']} | {row['strict_two_sided']} | "
            f"{row['boundary_quotes']} | {row['crossed_quotes']} | {row['missing_quotes']} | "
            f"{row.get('close_offsets_seconds_median')} |"
        )
    lines += ["", "## Requested universe coverage", "", "| Requested label | Status | Observed categories | Open markets |",
              "|---|---|---|---:|"]
    for label in REQUESTED_CATEGORY_ALIASES:
        row = aggregation.get("requested_universe_coverage", {}).get(label)
        if row is None:
            continue
        lines.append(f"| {label} | {row['status']} | {', '.join(row['observed_categories']) or '—'} | {row['open_markets']} |")
    lines += [
        "", "## Requested series coverage", "",
        "The `/series` listing is complete when its stage has no cursor. Counts below are",
        "unique series with explicit Kalshi category labels, not inferred ticker matches.",
        "", "| Requested label | Status | Series | Observed categories |",
        "|---|---|---:|---|",
    ]
    for label in REQUESTED_CATEGORY_ALIASES:
        row = aggregation.get("requested_series_coverage", {}).get(label)
        if row is None:
            continue
        lines.append(
            f"| {label} | {row['status']} | {row['series_count']} | "
            f"{', '.join(row['observed_categories']) or '—'} |"
        )
    lines += ["", "## Limitations and errors", ""]
    lines.extend(f"- {item}" for item in result.get("limitations", []))
    lines.extend(f"- {json.dumps(item, sort_keys=True)}" for item in result.get("errors", []))
    if not result.get("limitations") and not result.get("errors"):
        lines.append("- No pagination or request errors recorded.")
    lines += ["", "No profitability, trade, ROI, or composite ranking is claimed by this collection run.", ""]
    (output / "report.md").write_text("\n".join(lines), encoding="utf-8")


def finalize(output: Path, result: dict[str, Any]) -> None:
    aggregate(output, result)
    result["limitations"] = list(dict.fromkeys(result.get("limitations", [])))
    successful_stages = [s for s in result["stages"].values() if s.get("status") in {"complete", "complete_partial"}]
    result["complete"] = bool(result["stages"]) and all(
        s.get("status") == "complete" for s in result["stages"].values()
    ) and not result["errors"]
    result["ok"] = bool(result["authenticated"] and successful_stages)
    result["completed_utc"] = utc_now()
    result["updated_utc"] = result["completed_utc"]
    write_report(output, result)
    result["storage_format"] = "JSONL evidence is deterministic gzip (.jsonl.gz); raw JSONL is removed at finalize"
    write_json(output / "run_summary.json", result)
    compress_jsonl(output)
    files = []
    for path in sorted(output.rglob("*")):
        if path.is_file() and path.name not in {"manifest.json", "checkpoint.json"}:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            files.append({"path": str(path.relative_to(output)), "sha256": digest,
                          "bytes": path.stat().st_size})
    write_json(output / "manifest.json", {"run_id": result["run_id"], "files": files})
    save_checkpoint(output, result, "complete" if result["complete"] else "complete_with_limitations")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", default=run_identifier())
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--max-open-pages", type=int, default=20)
    parser.add_argument("--max-event-pages", type=int, default=20)
    parser.add_argument("--max-settled-pages", type=int, default=3)
    parser.add_argument("--max-historical-pages", type=int, default=5)
    parser.add_argument("--detail-limit", type=int, default=20)
    parser.add_argument("--event-detail-limit", type=int, default=100)
    parser.add_argument("--candle-limit", type=int, default=20)
    args = parser.parse_args(argv)
    for name in ("detail_limit", "event_detail_limit", "candle_limit"):
        value = getattr(args, name)
        if value < 0 or (name != "detail_limit" and value > 500):
            parser.error(f"--{name.replace('_', '-')} must be between 0 and 500")
    output = args.output_dir or Path("research/arena-d0bdd66f/runs") / args.run_id
    output.mkdir(parents=True, exist_ok=True)
    summary_path = output / "run_summary.json"
    if args.resume and summary_path.exists():
        result = json.loads(summary_path.read_text(encoding="utf-8"))
        if result.get("run_id") != args.run_id:
            print(json.dumps({"ok": False, "error_code": "run_id_mismatch"}))
            return 2
        if result.get("complete") and (output / "manifest.json").exists():
            print(json.dumps({"ok": True, "resumed_complete": True, "run_id": args.run_id}, sort_keys=True))
            return 0
        result["resumed_utc"] = utc_now()
    else:
        result = new_result(args.run_id)
    key_id = os.environ.get("KALSHI_KEY_ID", "").strip()
    private_pem = os.environ.get("KALSHI_PRIVATE_KEY", "").strip()
    result["credentials_present"] = bool(key_id and private_pem)
    if not key_id or not private_pem:
        result["errors"].append({"stage": "auth", "error_code": "missing_secrets"})
        write_json(summary_path, result)
        save_checkpoint(output, result, "failed")
        print(json.dumps({"ok": False, "authenticated": False, "error_code": "missing_secrets"}, sort_keys=True))
        return 2
    try:
        private_key, format_label = _load_key_with_format(private_pem)
        result["key_type"] = "ed25519"
        result["key_secret_format"] = format_label
        client = DemoReadClient(key_id, private_key)
        balance = call(client, result, output, "/portfolio/balance", persist=False)
        result["authenticated"] = balance.status == 200 and balance.payload is not None
        result["balance_http"] = balance.status
        if not result["authenticated"]:
            result["errors"].append({"stage": "auth", "status": balance.status,
                                     "error_code": balance.error_code or "balance_authentication_failed"})
            write_json(summary_path, result)
            save_checkpoint(output, result, "failed")
            print(json.dumps({"ok": False, "authenticated": False,
                              "balance_http": balance.status}, sort_keys=True))
            return 1
    except Exception as exc:
        result["errors"].append({"stage": "auth", "error_code": "private_key_" + type(exc).__name__})
        write_json(summary_path, result)
        save_checkpoint(output, result, "failed")
        print(json.dumps({"ok": False, "authenticated": False,
                          "error_code": "private_key_" + type(exc).__name__}, sort_keys=True))
        return 2

    fetch_one(client, result, output, stage="historical_cutoff", path="/historical/cutoff")
    paginate(client, result, output, stage="series", path="/series",
             params={"include_product_metadata": "true", "include_volume": "true"},
             key="series", id_field="ticker", max_pages=1, resume=args.resume)
    paginate(client, result, output, stage="events", path="/events",
             params={"status": "open", "limit": 200, "with_nested_markets": "true"},
             key="events", id_field="event_ticker", max_pages=args.max_event_pages, resume=args.resume)
    paginate(client, result, output, stage="open_markets", path="/markets",
             params={"status": "open", "limit": 1000, "mve_filter": "exclude"},
             key="markets", id_field="ticker", max_pages=args.max_open_pages, resume=args.resume)
    paginate(client, result, output, stage="settled_markets", path="/markets",
             params={"status": "settled", "limit": 1000, "mve_filter": "exclude"},
             key="markets", id_field="ticker", max_pages=args.max_settled_pages, resume=args.resume)
    paginate(client, result, output, stage="historical_markets", path="/historical/markets",
             params={"limit": 1000}, key="markets", id_field="ticker",
             max_pages=args.max_historical_pages, resume=args.resume)

    open_markets, _ = normalized_markets(output)
    selected = select_detail_markets(open_markets, max(0, args.detail_limit))
    detail_state = result["stages"].setdefault("detail_markets", {"status": "pending", "rows": 0})
    if detail_state.get("status") not in {"complete", "complete_partial"}:
        detail_state["status"] = "running"
        for row in selected:
            ticker = str(row.get("ticker") or "")
            if not ticker or not re.fullmatch(TICKER, ticker):
                continue
            encoded = urllib.parse.quote(ticker, safe="")
            detail = call(client, result, output, f"/markets/{encoded}")
            if detail.status == 200 and detail.payload is not None:
                append_jsonl(output / "detail_markets.jsonl", {
                    "ticker": ticker, "kind": "market", "received_utc": detail.received_utc,
                    "data": sanitize(detail.payload),
                })
                detail_state["rows"] = int(detail_state.get("rows", 0)) + 1
            book = call(client, result, output, f"/markets/{encoded}/orderbook")
            if book.status == 200 and book.payload is not None:
                append_jsonl(output / "detail_orderbooks.jsonl", {
                    "ticker": ticker, "kind": "orderbook", "received_utc": book.received_utc,
                    "data": sanitize(book.payload),
                })
        detail_state["status"] = "complete"
        save_checkpoint(output, result)

    event_detail_limit = max(0, args.event_detail_limit)
    event_detail_state = result["stages"].setdefault(
        "event_details", {"status": "pending", "rows": 0}
    )
    # A larger cap on resume is an explicit request for another bounded pass.
    if event_detail_state.get("event_detail_limit") != event_detail_limit:
        event_detail_state["status"] = "pending"
    if event_detail_state.get("status") not in {"complete", "complete_partial"}:
        event_detail_state["status"] = "running"
        event_detail_state["event_detail_limit"] = event_detail_limit
        known_events = event_map(output)
        event_selected, invalid_events, event_pending = select_event_markets(
            open_markets, known_events, event_detail_limit
        )
        event_detail_state["selected"] = len(event_selected)
        event_detail_state["skipped_invalid"] = invalid_events
        event_detail_state["pending"] = event_pending
        if invalid_events:
            result["limitations"].append(
                f"event metadata skipped for {invalid_events} market(s): invalid event ticker"
            )
        had_error = False
        for row in event_selected:
            market = row.get("data") or {}
            event_ticker = str(market.get("event_ticker") or "")
            encoded_event = urllib.parse.quote(event_ticker, safe="")
            response = call(client, result, output, f"/events/{encoded_event}",
                            {"exclude_markets": "true"})
            payload_event = response.payload.get("event") if response.payload else None
            if (payload_event is None and response.payload
                    and response.payload.get("event_ticker")):
                payload_event = response.payload
            if (response.status == 200 and isinstance(payload_event, dict)
                    and str(payload_event.get("event_ticker") or "") == event_ticker):
                clean_event = sanitize(payload_event)
                append_jsonl(output / "event_details.jsonl", {
                    "id": event_ticker, "received_utc": response.received_utc,
                    "data": clean_event,
                })
                known_events[event_ticker] = clean_event
                event_detail_state["rows"] = int(event_detail_state.get("rows", 0)) + 1
            else:
                had_error = True
                code = response.error_code or (
                    "invalid_event_response" if response.status == 200 else "missing_event"
                )
                result["errors"].append({
                    "stage": "event_details", "event_ticker": event_ticker,
                    "status": response.status, "error_code": code,
                })
        if had_error:
            event_detail_state["status"] = "error"
        elif event_detail_state["pending"]:
            event_detail_state["status"] = "complete_partial"
            result["limitations"].append(
                f"event_details: page cap reached; {event_detail_state['pending']} event(s) remain"
            )
        else:
            event_detail_state["status"] = "complete"
        save_checkpoint(output, result)

    # Re-normalize after event details so candlesticks cannot use an unverified join.
    open_markets, _ = normalized_markets(output)
    candle_limit = max(0, args.candle_limit)
    candle_state = result["stages"].setdefault("candlesticks", {"status": "pending", "rows": 0})
    if candle_state.get("candle_limit") != candle_limit:
        candle_state["status"] = "pending"
    if candle_state.get("status") not in {"complete", "complete_partial"}:
        candle_state["status"] = "running"
        candle_state["candle_limit"] = candle_limit
        existing_candles = {
            str(row.get("ticker") or "") for row in read_jsonl(output / "candlesticks.jsonl")
            if row.get("ticker")
        }
        candle_selected, candle_pending = select_candle_markets(
            open_markets, candle_limit, existing_candles
        )
        candle_state["selected"] = len(candle_selected)
        candle_state["pending"] = candle_pending
        candle_state["skipped"] = 0
        had_error = False
        for row in candle_selected:
            market = row.get("data") or {}
            event = row.get("event") or {}
            series_data = row.get("series") or {}
            series_ticker = str(series_data.get("ticker") or "")
            ticker = str(market.get("ticker") or row.get("ticker") or "")
            if not series_ticker or series_ticker != str(event.get("series_ticker") or ""):
                candle_state["skipped"] += 1
                result["limitations"].append(
                    f"candlestick skipped for {ticker or 'unknown'}: no verified series join"
                )
                continue
            end_ts = int(time.time())
            response = call(client, result, output,
                            f"/series/{urllib.parse.quote(series_ticker, safe='')}/markets/{urllib.parse.quote(ticker, safe='')}/candlesticks",
                            {"start_ts": end_ts - 3600, "end_ts": end_ts,
                             "period_interval": 1, "include_latest_before_start": "true"})
            if response.status == 200 and response.payload is not None:
                append_jsonl(output / "candlesticks.jsonl", {
                    "ticker": ticker, "series_ticker": series_ticker,
                    "received_utc": response.received_utc, "data": sanitize(response.payload),
                })
                candle_state["rows"] = int(candle_state.get("rows", 0)) + 1
            else:
                had_error = True
                result["errors"].append({
                    "stage": "candlesticks", "ticker": ticker,
                    "status": response.status, "error_code": response.error_code,
                })
        if had_error or candle_state["skipped"]:
            candle_state["status"] = "error" if had_error else "complete_partial"
        elif candle_pending:
            candle_state["status"] = "complete_partial"
            result["limitations"].append(
                f"candlesticks: page cap reached; {candle_pending} eligible market(s) remain"
            )
        else:
            candle_state["status"] = "complete"
        save_checkpoint(output, result)

    finalize(output, result)
    print(json.dumps({
        "ok": result["ok"], "authenticated": result["authenticated"],
        "complete": result["complete"], "run_id": result["run_id"],
        "open_markets": result.get("aggregation", {}).get("open_markets_unique", 0),
        "historical_markets": result.get("aggregation", {}).get("historical_markets_unique", 0),
        "orders_placed": 0,
    }, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

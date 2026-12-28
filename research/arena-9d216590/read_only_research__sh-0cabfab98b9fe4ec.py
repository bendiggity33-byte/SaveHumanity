#!/usr/bin/env python3
"""Read-only Kalshi DEMO evidence collection for session arena/9d216590.

This is deliberately a separate, non-integrating research pack.  It does not
write the canonical SQLite database, reports, dashboard, registry, or ledger.
The client wrapper rejects every non-GET request, including calls to inherited
order methods, and only accepts the two exact HTTPS demo hosts.

The optional historical view opens SQLite with URI mode=ro.  It renders existing
records; it does not perform a new backtest or audit (Issue #64 owns that work).
No live order is placed by this module, and mock output is always labelled
SYNTHETIC_MOCK rather than presented as verified market evidence.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import os
import re
import sqlite3
import statistics
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlencode, urlparse

# Allow direct execution as ``python research/arena-9d216590/<file>.py`` while
# keeping all imports pointed at the repository's existing canonical package.
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from savehumanity.config import Config, KALSHI_DEMO_BASE_URLS  # noqa: E402
from savehumanity.ids import unique_filename, validate_windows_safe  # noqa: E402
from savehumanity.kalshi_client import (  # noqa: E402
    KalshiClient,
    KalshiError,
    MockKalshiTransport,
    normalize_pem,
)
from savehumanity.kalshi_markets import (  # noqa: E402
    SPORTS_FULLGAME_SERIES,
    row_from_market,
)

SESSION_ID = "arena/9d216590-savehumanity"
ISSUE_URL = "https://github.com/bendiggity33-byte/SaveHumanity/issues/86"
AUDIT_ISSUE_URL = "https://github.com/bendiggity33-byte/SaveHumanity/issues/64"
DEMO_HOSTS = frozenset({"external-api.demo.kalshi.co", "demo-api.kalshi.co"})
API_PREFIX = "/trade-api/v2"
_MAX_API_RESPONSE_BYTES = 16 * 1024 * 1024
_SERIES_TICKER_PATTERN = re.compile(r"[A-Za-z0-9_.-]{1,120}")


def _is_series_ticker(value: Any) -> bool:
    return isinstance(value, str) and _SERIES_TICKER_PATTERN.fullmatch(value) is not None


def _require_series_ticker(value: Any) -> str:
    if not _is_series_ticker(value):
        raise KalshiError("invalid or unsafe Kalshi series ticker")
    return value


# Observed demo series whose names are more specific than the canonical
# prefix map.  This remains a heuristic label, not official league metadata.
CATEGORY_PREFIX_OVERRIDES = {"KXCRYPTOLEAD15M": "Crypto"}
# Reuse the canonical five-series list rather than maintaining a divergent
# copy.  These are API identifiers to verify, not league names to infer.

# A small, explicitly fictional mock universe.  These rows are never used in
# live mode and are labelled as synthetic in every emitted artifact.
MOCK_MARKETS = (
    {
        "ticker": "MOCK-NBA-GAME",
        "event_ticker": "MOCK-NBA-EVENT",
        "series_ticker": "KXNBAGAME",
        "title": "SYNTHETIC NBA game example",
        "status": "active",
        "yes_bid_dollars": "0.5100",
        "yes_ask_dollars": "0.5500",
        "last_price_dollars": "0.5300",
        "open_interest_fp": "25.00",
        "volume_fp": "100.00",
        "close_time": "2026-12-29T00:00:00Z",
    },
    {
        "ticker": "MOCK-WEATHER-HIGH",
        "event_ticker": "MOCK-WEATHER-EVENT",
        "series_ticker": "KXHIGH",
        "title": "SYNTHETIC weather threshold example",
        "status": "active",
        "yes_bid_dollars": "0.4000",
        "yes_ask_dollars": "0.4400",
        "last_price_dollars": "0.4200",
        "open_interest_fp": "10.00",
        "volume_fp": "50.00",
        "close_time": "2026-12-26T12:00:00Z",
    },
    {
        "ticker": "MOCK-CRYPTO-BTC",
        "event_ticker": "MOCK-CRYPTO-EVENT",
        "series_ticker": "KXBTC",
        "title": "SYNTHETIC crypto contract example",
        "status": "active",
        "yes_bid_dollars": "0.6000",
        "yes_ask_dollars": "0.6200",
        "last_price_dollars": "0.6100",
        "open_interest_fp": "5.00",
        "volume_fp": "20.00",
        "close_time": "2026-12-27T00:00:00Z",
    },
)

_FORBIDDEN_PAYLOAD_KEY = re.compile(
    r"(?i)(private.?key|access.?key|signature|secret|token|password|credential|"
    r"user.?id|client.?order.?id|order.?id|sub.?account|account.?id|account.?number|account.?identifier|"
    r"event.?positions|market.?positions|balance(?:_?dollars)?|portfolio.?value|"
    r"position.?fp|event.?exposure|market.?exposure|cursor|pem|(?:^|_)key(?:$|_))"
)
_SAFE_PAYLOAD_KEY = re.compile(r"^[A-Za-z0-9_ .-]{1,80}$")


def signing_key_type(private_key_pem: Any) -> str | None:
    """Return only the key algorithm label; never return key material."""
    if not private_key_pem:
        return None
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric import ec, ed25519, rsa

        key = serialization.load_pem_private_key(
            normalize_pem(str(private_key_pem)).encode(), password=None
        )
        if isinstance(key, ed25519.Ed25519PrivateKey):
            return "ed25519"
        if isinstance(key, rsa.RSAPrivateKey):
            return "rsa-pss-sha256"
        if isinstance(key, ec.EllipticCurvePrivateKey):
            return "ecdsa-p256"
    except Exception:
        return "unknown"
    return "unknown"


class _RejectRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Reject every HTTP redirect without copying its destination or headers."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise KalshiError(
            "redirect rejected; read-only demo requests must stay on the exact API host",
            status=code,
        )


class ReadOnlyDemoClient(KalshiClient):
    """Kalshi client with an exact demo-host allowlist and GET-only transport.

    The parent class remains useful for signing and response handling, but this
    subclass makes the safety property independent of caller discipline.  An
    inherited ``place_order`` call reaches ``request(POST)`` and is rejected
    before any transport or network call can occur.  The low-level method and
    supplied transport are guarded too, so a direct private-method call cannot
    bypass the read-only boundary.
    """

    @staticmethod
    def _check_read_only(method: str, body: dict | None) -> None:
        if str(method).upper() != "GET" or body is not None:
            raise KalshiError(
                f"read-only client rejected {str(method).upper()} request; "
                "only bodyless GET requests are allowed"
            )

    @staticmethod
    def _validate_demo_url(url: str) -> None:
        """Allow only credential-free HTTPS URLs on the exact demo API prefix."""
        if not isinstance(url, str) or any(char in url for char in "\r\n\t\\"):
            raise KalshiError("read-only client rejected an unsafe request URL")
        try:
            parsed = urlparse(url)
            port = parsed.port
        except (TypeError, ValueError):
            raise KalshiError("read-only client rejected an unsafe request URL") from None
        path = parsed.path
        if (
            parsed.scheme != "https"
            or parsed.hostname not in DEMO_HOSTS
            or (path != API_PREFIX and not path.startswith(API_PREFIX + "/"))
            or "//" in path[len(API_PREFIX):]
            or any(segment in {".", ".."} for segment in path.split("/"))
            or parsed.params
            or parsed.fragment
            or parsed.username is not None
            or parsed.password is not None
            or port not in (None, 443)
        ):
            raise KalshiError("read-only client rejected a non-exact demo API URL")

    def _validate_request_path(self, path: str) -> None:
        if (
            not isinstance(path, str)
            or not path.startswith("/")
            or path.startswith("//")
        ):
            raise KalshiError("read-only client rejected an unsafe request path")
        parsed = urlparse(path)
        if parsed.scheme or parsed.netloc or parsed.params or parsed.fragment:
            raise KalshiError("read-only client rejected an unsafe request path")
        self._validate_demo_url(self.base_url + path)

    def __init__(self, *, base_url: str | None = None, **kwargs: Any):
        base = (base_url or KALSHI_DEMO_BASE_URLS[0]).rstrip("/")
        parsed = urlparse(base)
        if (
            parsed.scheme != "https"
            or parsed.hostname not in DEMO_HOSTS
            or parsed.path.rstrip("/") != API_PREFIX
            or parsed.query
            or parsed.fragment
            or parsed.username is not None
            or parsed.password is not None
            or parsed.port not in (None, 443)
        ):
            raise KalshiError(
                "refusing non-exact Kalshi DEMO base URL; real-money and lookalike hosts are disabled"
            )
        # Apply the same validation to the configured base URL as to every
        # request, including parameters/control characters not covered by the
        # legacy constructor check above.
        self._validate_demo_url(base)
        if kwargs.get("allow_live_trading") is True:
            raise KalshiError("live trading is disabled in the read-only research client")
        kwargs.pop("allow_live_trading", None)
        super().__init__(base_url=base, **kwargs)
        transport = self.transport
        if transport is None:
            # Route real network reads through the same guarded transport as
            # injected mocks.  The parent client then retains its GET retry
            # policy without ever using urllib's default redirect handling.
            self.transport = self._network_transport
        else:
            def read_only_transport(method, url, headers, body):
                self._check_read_only(method, body)
                self._validate_demo_url(url)
                return transport(method, url, headers, body)

            self.transport = read_only_transport
        self.signing_key_type = signing_key_type(kwargs.get("private_key_pem"))

    def _network_transport(self, method, url, headers, body):
        """Perform a bounded GET without redirects or credential forwarding."""
        self._check_read_only(method, body)
        self._validate_demo_url(url)
        try:
            request = urllib.request.Request(
                url, data=None, headers=headers, method="GET"
            )
            opener = urllib.request.build_opener(_RejectRedirectHandler())
            with opener.open(request, timeout=self.timeout_s) as response:
                final_url = response.geturl()
                self._validate_demo_url(final_url)
                if final_url != url:
                    raise KalshiError(
                        "redirect rejected; response URL changed during a demo request"
                    )
                raw = response.read(_MAX_API_RESPONSE_BYTES + 1)
                if len(raw) > _MAX_API_RESPONSE_BYTES:
                    raise KalshiError("demo API response exceeded the safe size limit")
                text = raw.decode("utf-8")
                payload = json.loads(text) if text else {}
                if not isinstance(payload, dict):
                    raise KalshiError("demo API response was not a JSON object")
                status = int(getattr(response, "status", 200) or 200)
                return status, payload
        except urllib.error.HTTPError as exc:
            # Do not copy an HTTP error body: it can contain account or request
            # details.  The parent client turns this status into its retryable
            # KalshiError with the endpoint-relative path only.
            status = exc.code
            exc.close()
            return status, {}
        except KalshiError:
            raise
        except (TypeError, ValueError, UnicodeDecodeError) as exc:
            raise KalshiError("invalid JSON response from the demo API") from exc
        except Exception as exc:
            # Keep diagnostics useful without serializing URLs with query
            # cursors, response bodies, or authentication headers.
            path = urlparse(url).path
            raise KalshiError(
                f"network failure GET {path} ({type(exc).__name__})"
            ) from exc

    def _request_once(
        self,
        method: str,
        path: str,
        body: dict | None = None,
        signed: bool = True,
    ) -> dict:
        self._check_read_only(method, body)
        self._validate_request_path(path)
        return super()._request_once(method, path, body=None, signed=signed)

    def request(
        self,
        method: str,
        path: str,
        body: dict | None = None,
        signed: bool = True,
    ) -> dict:
        self._check_read_only(method, body)
        return super().request(method, path, body=None, signed=signed)

    def get_markets(
        self, *, status="open", limit=100, cursor=None, series_ticker=None,
        event_ticker=None, mve_filter=None,
    ) -> dict:
        """Build a market query without allowing raw query-string injection."""
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
            raise KalshiError("market page limit must be a positive integer")
        if series_ticker is not None and series_ticker != "":
            _require_series_ticker(series_ticker)
        if event_ticker is not None and event_ticker != "":
            _require_series_ticker(event_ticker)
        if cursor is not None and cursor != "":
            if not isinstance(cursor, str):
                raise KalshiError("pagination cursor must be a string")
        params: dict[str, Any] = {"status": status, "limit": limit}
        if cursor:
            params["cursor"] = cursor
        if series_ticker:
            params["series_ticker"] = series_ticker
        if event_ticker:
            params["event_ticker"] = event_ticker
        if mve_filter:
            params["mve_filter"] = mve_filter
        return self.request("GET", "/markets?" + urlencode(params), signed=False)

    def get_events(self, *, status="open", limit=100, cursor=None, series_ticker=None) -> dict:
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
            raise KalshiError("event page limit must be a positive integer")
        if series_ticker is not None and series_ticker != "":
            _require_series_ticker(series_ticker)
        if cursor is not None and cursor != "":
            if not isinstance(cursor, str):
                raise KalshiError("pagination cursor must be a string")
        params: dict[str, Any] = {"status": status, "limit": limit}
        if cursor:
            params["cursor"] = cursor
        if series_ticker:
            params["series_ticker"] = series_ticker
        return self.request("GET", "/events?" + urlencode(params), signed=False)

    def get_market(self, ticker: str) -> dict:
        if (
            not isinstance(ticker, str)
            or not ticker
            or ticker in {".", ".."}
            or any(char in ticker for char in "/?#\\\r\n\t")
        ):
            raise KalshiError("invalid or unsafe market ticker")
        return self.request("GET", "/markets/" + quote(ticker, safe=""), signed=False)

    def get_orders(self, *, status="resting") -> dict:
        _require_series_ticker(status)
        return self.request(
            "GET", "/portfolio/orders?" + urlencode({"status": status}), signed=True
        )


def utc_iso(epoch: float) -> str:
    return dt.datetime.fromtimestamp(epoch, tz=dt.timezone.utc).isoformat().replace("+00:00", "Z")


def _close_time_delta(close_time: Any, captured_at: float) -> float | None:
    """Return the unrounded capture-to-close delta for quality classification."""
    if close_time in (None, ""):
        return None
    try:
        if isinstance(close_time, (int, float)):
            close_epoch = float(close_time)
        else:
            text = str(close_time).strip()
            if re.fullmatch(r"\d+(?:\.\d+)?", text):
                close_epoch = float(text)
            else:
                parsed = dt.datetime.fromisoformat(text.replace("Z", "+00:00"))
                if parsed.tzinfo is None:
                    parsed = parsed.replace(tzinfo=dt.timezone.utc)
                close_epoch = parsed.timestamp()
        delta = close_epoch - captured_at
        return delta if math.isfinite(delta) else None
    except (TypeError, ValueError, OverflowError):
        return None


def parse_seconds_to_close(close_time: Any, captured_at: float) -> float | None:
    """Return seconds from capture to close, rounded for compact evidence."""
    delta = _close_time_delta(close_time, captured_at)
    return round(delta, 3) if delta is not None else None


def classify_close_time(close_time: Any, captured_at: float) -> tuple[float | None, str]:
    """Return rounded seconds-to-close plus an unrounded-delta quality label."""
    if close_time in (None, ""):
        return None, "missing"
    delta = _close_time_delta(close_time, captured_at)
    if delta is None:
        return None, "invalid"
    seconds = round(delta, 3)
    if delta < 0:
        return seconds, "past"
    if delta > 0:
        return seconds, "future"
    return seconds, "at_close"


def sanitize_payload(
    value: Any,
    depth: int = 0,
    *,
    truncate_lists: bool = True,
    truncate_strings: bool = True,
) -> Any:
    """Keep small scalar API fields while removing credential-like keys.

    Raw request headers, signatures, private keys, and unknown nested objects
    are never copied into evidence.  This is intentionally conservative: a
    missing field is preferable to accidentally publishing a secret.  Public
    historical views can disable list truncation because their rows are
    already allowlisted/normalized; ordinary API payloads remain capped.
    """
    if depth > 4:
        return "[truncated]"
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for key, item in value.items():
            key_text = str(key)
            if not _SAFE_PAYLOAD_KEY.fullmatch(key_text) or _FORBIDDEN_PAYLOAD_KEY.search(key_text):
                continue
            out[key_text] = sanitize_payload(
                item,
                depth + 1,
                truncate_lists=truncate_lists,
                truncate_strings=truncate_strings,
            )
        return out
    if isinstance(value, (list, tuple)):
        items = value if not truncate_lists else value[:100]
        return [
            sanitize_payload(
                item,
                depth + 1,
                truncate_lists=truncate_lists,
                truncate_strings=truncate_strings,
            )
            for item in items
        ]
    if value is None or isinstance(value, (bool, int, float)):
        return value
    text = _redact_sensitive_text(str(value))
    return text if not truncate_strings else text[:300]


def _redact_sensitive_text(text: str) -> str:
    text = re.sub(
        r"-----BEGIN[^\n]*-----.*?-----END[^\n]*-----",
        "[REDACTED_PRIVATE_KEY]",
        text,
        flags=re.S,
    )
    return re.sub(
        r"(?i)(private.?key|access.?key|signature|secret|token|password|user.?id|client.?order.?id|order.?id|sub.?account|account.?id|account.?number|account.?identifier|cursor)\s*[:=]\s*\S+",
        "[REDACTED]",
        text,
    )


def sanitize_error(exc: BaseException | str) -> dict[str, Any]:
    """Return a troubleshooting record without copying key material."""
    return {
        "error_type": type(exc).__name__ if isinstance(exc, BaseException) else "Error",
        "status": getattr(exc, "status", None) if isinstance(exc, BaseException) else None,
        "message": _redact_sensitive_text(str(exc))[:500],
    }


def error_record(area: str, exc: BaseException | str) -> dict[str, Any]:
    return {"area": area, **sanitize_error(exc)}


def _returned_rows(payload: Any, key: str) -> list[Any]:
    if not isinstance(payload, dict) or not isinstance(payload.get(key), list):
        return []
    return payload[key]


def summarize_portfolio(payloads: Any) -> dict[str, Any]:
    """Reduce account responses to counts, never publishing account state.

    The input may be a raw API response (including an old evidence artifact) or
    an already summarized dictionary.  Counts describe returned rows only;
    they are not a complete account total or a session trade history.
    """
    payloads = payloads if isinstance(payloads, dict) else {}
    positions = payloads.get("positions")
    orders = payloads.get("orders")

    def count(summary_key: str, payload: Any, row_key: str) -> int:
        value = payloads.get(summary_key)
        if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
            return value
        return len(_returned_rows(payload, row_key))

    scope = payloads.get("scope") or "PRE_EXISTING_DEMO_ACCOUNT_STATE_NOT_SESSION_PERFORMANCE"
    return {
        "scope": scope,
        "balance_payload_received": bool(
            payloads.get("balance_payload_received") or payloads.get("balance") is not None
        ),
        "positions_payload_received": bool(
            payloads.get("positions_payload_received") or positions is not None
        ),
        "resting_orders_payload_received": bool(
            payloads.get("resting_orders_payload_received") or orders is not None
        ),
        "event_position_rows": count("event_position_rows", positions, "event_positions"),
        "market_position_rows": count("market_position_rows", positions, "market_positions"),
        "resting_order_rows": count("resting_order_rows", orders, "orders"),
        "session_orders_placed": 0,
        "session_trade_attribution": False,
        "raw_account_state_published": False,
        "count_basis": "returned payload rows; not a complete account total",
    }


_PUBLIC_MARKET_FIELDS = (
    "ticker", "event_ticker", "series_ticker", "title", "category", "league",
    "status", "yes_bid_usd", "yes_ask_usd", "yes_mid_usd", "last_price_usd",
    "open_interest", "volume", "close_time", "close_time_status", "captured_at_epoch_s",
    "seconds_to_close_s", "source",
)
_PUBLIC_TICK_FIELDS = (
    "ticker", "category", "capture", "captured_at_epoch_s", "seconds_to_close_s",
    "yes_bid_usd", "yes_ask_usd", "yes_mid_usd", "last_price_usd",
    "close_time", "close_time_status", "source",
)
_PUBLIC_LISTING_FIELDS = ("label", "series_ticker", "pages", "duplicates", "truncated", "capture")
_PUBLIC_CAPTURE_METADATA_FIELDS = (
    "capture", "captured_at_epoch_s", "captured_at_utc", "market_rows",
    "priced_markets", "unpriced_markets", "listings_truncated", "authenticated", "error_count",
)
_PUBLIC_CAPTURE_WINDOW_FIELDS = (
    "first_captured_at_epoch_s", "last_captured_at_epoch_s",
    "first_captured_at_utc", "last_captured_at_utc",
)
_PUBLIC_COVERAGE_FIELDS = (
    "unique_markets", "priced_markets", "unpriced_markets", "with_parseable_close_time",
    "with_nonnegative_seconds_to_close", "negative_seconds_to_close",
    "missing_close_time", "invalid_close_time",
    "duplicate_rows_removed", "listings_truncated", "universe_scope", "complete_universe",
    "capture_count", "tick_rows", "captures_with_rows", "empty_captures", "distinct_capture_epochs",
)
_LIVE_JUMP_SERIES_FIELDS = (
    "ticker", "points", "first_price_usd", "last_price_usd",
    "first_seconds_to_close_s", "last_seconds_to_close_s", "observation_span_s",
    "price_change_count", "threshold_jump_count", "max_abs_jump_usd",
    "max_jump_from_capture", "max_jump_to_capture",
)
_LIVE_JUMP_EVENT_FIELDS = (
    "ticker", "from_price_usd", "to_price_usd", "delta_usd", "abs_delta_usd",
    "from_capture", "to_capture", "from_captured_at_epoch_s", "to_captured_at_epoch_s",
    "from_captured_at_utc", "to_captured_at_utc",
    "from_seconds_to_close_s", "to_seconds_to_close_s",
)
_LIVE_JUMP_SUMMARY_FIELDS = (
    "scope", "threshold_usd", "tickers_with_rows", "series_with_prices",
    "series_without_prices", "series_with_price_change", "series_with_threshold_jump",
    "threshold_jump_events", "max_abs_jump_usd", "duplicate_timestamp_rows_excluded",
    "report_series_limit", "report_series_omitted", "report_event_limit", "report_event_omitted",
)
_PUBLIC_SCALAR_FIELDS = (
    "schema_version", "session_id", "issue_url", "mode", "data_class",
    "captured_at_epoch_s", "captured_at_utc", "official_sports_provenance_verified",
    "orders_placed", "targeted_series_source",
)


def _public_scalar_mapping(value: Any, fields: tuple[str, ...]) -> dict[str, Any]:
    if not isinstance(value, dict):
        return {}
    result: dict[str, Any] = {}
    for key in fields:
        if key not in value:
            continue
        item = value[key]
        if item is None or isinstance(item, (int, float, bool)):
            result[key] = item
        elif isinstance(item, str):
            # Allowlists restrict field names, not the trustworthiness of a
            # legacy value.  Redact text before it reaches a public artifact.
            result[key] = _redact_sensitive_text(item)[:300]
    return result


def _public_scalar_rows(
    value: Any, fields: tuple[str, ...], required: tuple[str, ...] = ()
) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        return []
    rows = []
    for row in value:
        if not isinstance(row, dict):
            continue
        clean = _public_scalar_mapping(row, fields)
        if all(field in clean for field in required):
            rows.append(clean)
    return rows


def _public_live_jump_review(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        return {}
    result = _public_scalar_mapping(value, ("threshold_usd",))
    result["series"] = _public_scalar_rows(
        value.get("series"), _LIVE_JUMP_SERIES_FIELDS, required=("ticker",)
    )
    result["jump_events"] = _public_scalar_rows(
        value.get("jump_events"), _LIVE_JUMP_EVENT_FIELDS, required=("ticker",)
    )
    result["summary"] = _public_scalar_mapping(
        value.get("summary"), _LIVE_JUMP_SUMMARY_FIELDS
    )
    return result


def _public_demo_url(value: Any, *, base: bool = False) -> str | None:
    """Retain only credential-free URLs on the exact demo API hosts."""
    if not isinstance(value, str):
        return None
    try:
        parsed = urlparse(value)
        port = parsed.port
    except ValueError:
        return None
    paths = {API_PREFIX} if base else {
        API_PREFIX,
        API_PREFIX + "/portfolio/balance",
        API_PREFIX + "/exchange/status",
        API_PREFIX + "/markets",
        API_PREFIX + "/portfolio/positions",
        API_PREFIX + "/portfolio/orders",
    }
    if (
        parsed.scheme != "https"
        or parsed.hostname not in DEMO_HOSTS
        or parsed.path.rstrip("/") not in paths
        or parsed.query
        or parsed.fragment
        or parsed.username is not None
        or parsed.password is not None
        or port not in (None, 443)
    ):
        return None
    return value


def public_evidence(evidence: dict[str, Any]) -> dict[str, Any]:
    """Build a publication allowlist instead of shallow-copying raw payloads.

    Normalized market/tick rows retain their research fields, while unknown
    top-level fields, raw listing rows, credentials, account identifiers, and
    raw balance/position fields are discarded.  This is applied at artifact
    write time as a second boundary for legacy evidence dictionaries.
    """
    result: dict[str, Any] = _public_scalar_mapping(
        evidence, _PUBLIC_SCALAR_FIELDS
    )

    base_url = _public_demo_url(evidence.get("base_url"), base=True)
    if base_url is not None:
        result["base_url"] = base_url
    source_urls = []
    raw_source_urls = evidence.get("source_urls")
    if not isinstance(raw_source_urls, list):
        raw_source_urls = []
    for value in raw_source_urls:
        url = _public_demo_url(value)
        if url is not None:
            source_urls.append(url)
    result["source_urls"] = source_urls

    authentication = evidence.get("authentication") or {}
    if not isinstance(authentication, dict):
        authentication = {}
    safe_authentication = _public_scalar_mapping(
        authentication, ("attempted", "authenticated", "key_type")
    )
    if "error" in authentication:
        safe_authentication["error"] = sanitize_payload(authentication["error"])
    if authentication.get("balance") is not None:
        safe_authentication["balance"] = {"received": True}
    if evidence.get("mode") == "mock" and "key_type" not in safe_authentication:
        safe_authentication["key_type"] = "synthetic"
    result["authentication"] = safe_authentication
    result["portfolio"] = summarize_portfolio(evidence.get("portfolio") or {})
    if result["portfolio"].get("scope") not in {
        "PRE_EXISTING_DEMO_ACCOUNT_STATE_NOT_SESSION_PERFORMANCE",
        "SYNTHETIC_MOCK_NO_ACCOUNT_STATE",
        "AUTH_BALANCE_CHECK_ONLY_NO_POSITION_OR_ORDER_READS",
    }:
        result["portfolio"]["scope"] = "PRE_EXISTING_DEMO_ACCOUNT_STATE_NOT_SESSION_PERFORMANCE"
    if evidence.get("mode") == "mock":
        result["portfolio"]["scope"] = "SYNTHETIC_MOCK_NO_ACCOUNT_STATE"

    result["exchange_status"] = sanitize_payload(evidence.get("exchange_status"), truncate_lists=False)
    result["markets"] = _public_scalar_rows(
        evidence.get("markets"),
        _PUBLIC_MARKET_FIELDS,
        required=("ticker", "category", "captured_at_epoch_s", "seconds_to_close_s"),
    )
    if "price_ticks" in evidence:
        result["price_ticks"] = _public_scalar_rows(
            evidence.get("price_ticks"),
            _PUBLIC_TICK_FIELDS,
            required=("ticker", "captured_at_epoch_s", "seconds_to_close_s"),
        )
    result["market_listings"] = _public_scalar_rows(evidence.get("market_listings"), _PUBLIC_LISTING_FIELDS)
    if "capture_metadata" in evidence:
        result["capture_metadata"] = _public_scalar_rows(
            evidence.get("capture_metadata"),
            _PUBLIC_CAPTURE_METADATA_FIELDS,
            required=("capture", "captured_at_epoch_s"),
        )
    if "capture_window" in evidence:
        result["capture_window"] = _public_scalar_mapping(
            evidence.get("capture_window"), _PUBLIC_CAPTURE_WINDOW_FIELDS
        )
    result["coverage"] = _public_scalar_mapping(evidence.get("coverage"), _PUBLIC_COVERAGE_FIELDS)
    result["errors"] = sanitize_payload(evidence.get("errors") or [], truncate_lists=False)
    result["notes"] = sanitize_payload(evidence.get("notes") or [], truncate_lists=False)
    raw_candidates = evidence.get("targeted_series_candidates")
    if not isinstance(raw_candidates, list):
        raw_candidates = []
    result["targeted_series_candidates"] = [
        _redact_sensitive_text(item)[:120]
        for item in raw_candidates
        if isinstance(item, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,120}", item)
    ]
    raw_write_methods = evidence.get("write_methods_attempted")
    if raw_write_methods is None:
        raw_write_methods = []
    if not isinstance(raw_write_methods, list):
        # A malformed non-list is still an attempted/unknown write state; do
        # not turn it into an empty list and accidentally pass the invariant.
        result["write_methods_attempted"] = ["[REDACTED_WRITE_ATTEMPT]"]
    else:
        result["write_methods_attempted"] = [
            item
            if isinstance(item, str) and re.fullmatch(r"[A-Z]{3,10}", item)
            else "[REDACTED_WRITE_ATTEMPT]"
            for item in raw_write_methods
        ]
    if "live_price_jump_review" in evidence:
        result["live_price_jump_review"] = _public_live_jump_review(
            evidence.get("live_price_jump_review")
        )
    if "historical_view" in evidence:
        result["historical_view"] = sanitize_payload(
            evidence.get("historical_view"), truncate_lists=False, truncate_strings=False
        )
    return result


def base_evidence(mode: str, captured_at: float) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "session_id": SESSION_ID,
        "issue_url": ISSUE_URL,
        "mode": mode,
        "data_class": "SYNTHETIC_MOCK" if mode == "mock" else "KALSHI_DEMO_LIVE_ATTEMPT",
        "captured_at_epoch_s": round(captured_at, 6),
        "captured_at_utc": utc_iso(captured_at),
        "base_url": KALSHI_DEMO_BASE_URLS[0],
        "source_urls": [
            KALSHI_DEMO_BASE_URLS[0] + "/portfolio/balance",
            KALSHI_DEMO_BASE_URLS[0] + "/exchange/status",
            KALSHI_DEMO_BASE_URLS[0] + "/markets",
        ],
        "authentication": {"attempted": False, "authenticated": False},
        "exchange_status": None,
        "portfolio": {},
        "markets": [],
        "market_listings": [],
        "targeted_series_candidates": [],
        "targeted_series_source": "none",
        "coverage": {},
        "errors": [],
        "orders_placed": 0,
        "write_methods_attempted": [],
        "official_sports_provenance_verified": False,
        "notes": [
            "Read-only research capture; no orders, cancellations, or portfolio writes.",
            "Portfolio responses are reduced to returned-row counts; raw balances, positions, orders, tickers, prices, exposures, and PnL are withheld from public artifacts.",
            "Portfolio rows are pre-existing account state, not session trades; this capture created none.",
            "Market categories are series-prefix heuristics, not verified league classifications.",
            "One capture cannot estimate a causal time-price relationship; repeated ticks are required.",
        ],
    }


def normalize_market(
    raw: dict[str, Any], captured_at: float, cfg: Config, *, market_source: str = "kalshi_demo"
) -> dict[str, Any] | None:
    if not isinstance(raw, dict) or not raw.get("ticker"):
        return None
    row = row_from_market(raw, cfg, captured_at)
    if row is None:
        return None
    close_time = raw.get("close_time")
    seconds_to_close, close_time_status = classify_close_time(close_time, captured_at)
    category = row.get("category") or "Other"
    series = str(row.get("series_ticker") or row.get("ticker") or "").upper()
    for prefix, override in CATEGORY_PREFIX_OVERRIDES.items():
        if series.startswith(prefix):
            category = override
            break
    return {
        "ticker": row["ticker"],
        "event_ticker": row.get("event_ticker"),
        "series_ticker": row.get("series_ticker"),
        "title": row.get("title"),
        "category": category,
        "league": row.get("league"),
        "status": raw.get("status"),
        "yes_bid_usd": row.get("yes_bid"),
        "yes_ask_usd": row.get("yes_ask"),
        "yes_mid_usd": row.get("yes_mid"),
        "last_price_usd": row.get("last_price"),
        "open_interest": row.get("open_interest"),
        "volume": row.get("volume"),
        "close_time": close_time,
        "close_time_status": close_time_status,
        "captured_at_epoch_s": round(captured_at, 6),
        "seconds_to_close_s": seconds_to_close,
        "source": market_source,
    }


def fetch_listing(
    client: Any,
    *,
    label: str,
    series_ticker: str | None,
    max_pages: int,
    page_size: int,
    errors: list[dict[str, Any]],
) -> dict[str, Any]:
    """Fetch one cursor-paged listing with dedupe and repeated-cursor protection."""
    if series_ticker is not None and series_ticker != "":
        _require_series_ticker(series_ticker)
    rows: list[dict[str, Any]] = []
    seen_tickers: set[str] = set()
    seen_cursors: set[str] = set()
    cursor: Any = None
    pages = 0
    duplicates = 0
    truncated = False
    while pages < max_pages:
        kwargs: dict[str, Any] = {
            "status": "open",
            "limit": page_size,
            "cursor": cursor,
        }
        if series_ticker:
            kwargs["series_ticker"] = series_ticker
        # Do not exclude multivariate markets by default: parlays are part of
        # the requested research universe.  The caller can narrow by series.
        try:
            response = client.get_markets(**kwargs)
        except Exception as exc:  # continue other listings after a failed feed
            errors.append(error_record(f"markets:{label}", exc))
            truncated = True
            break
        pages += 1
        if not isinstance(response, dict):
            errors.append(error_record(f"markets:{label}", "response was not a JSON object"))
            truncated = True
            break
        page_rows = response.get("markets") or []
        if not isinstance(page_rows, list):
            errors.append(error_record(f"markets:{label}", "markets field was not a list"))
            truncated = True
            break
        for raw in page_rows:
            if not isinstance(raw, dict) or not raw.get("ticker"):
                continue
            ticker = str(raw["ticker"])
            if ticker in seen_tickers:
                duplicates += 1
                continue
            seen_tickers.add(ticker)
            rows.append(raw)
        next_cursor = response.get("cursor") or response.get("next_cursor") or None
        if next_cursor in (None, ""):
            truncated = False
            break
        cursor_key = str(next_cursor)
        if cursor_key in seen_cursors:
            errors.append(
                error_record(
                    f"markets:{label}",
                    "repeated pagination cursor; stopping to prevent a loop (cursor value withheld)",
                )
            )
            truncated = True
            break
        seen_cursors.add(cursor_key)
        cursor = next_cursor
    else:
        truncated = True
    return {
        "label": label,
        "series_ticker": series_ticker,
        "rows": rows,
        "pages": pages,
        "duplicates": duplicates,
        "truncated": truncated,
    }


def collect_markets(
    client: Any,
    *,
    captured_at: float,
    include_sports_series: bool,
    max_pages: int,
    series_max_pages: int,
    page_size: int,
    errors: list[dict[str, Any]],
    market_source: str = "kalshi_demo",
    extra_series: list[str] | None = None,
    include_global: bool = True,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], int]:
    listings = [("global", None)] if include_global else []
    if include_sports_series:
        listings.extend((series, series) for series in SPORTS_FULLGAME_SERIES)
    existing_series = {series for _, series in listings if series}
    for series in extra_series or []:
        if series is not None and series != "":
            _require_series_ticker(series)
        if series and series not in existing_series:
            listings.append((f"extra:{series}", series))
            existing_series.add(series)
    merged: dict[str, dict[str, Any]] = {}
    stats: list[dict[str, Any]] = []
    duplicate_count = 0
    cfg = Config()
    for label, series in listings:
        result = fetch_listing(
            client,
            label=label,
            series_ticker=series,
            max_pages=series_max_pages if series else max_pages,
            page_size=page_size,
            errors=errors,
        )
        stats.append({k: v for k, v in result.items() if k != "rows"})
        duplicate_count += result["duplicates"]
        for raw in result["rows"]:
            ticker = str(raw["ticker"])
            if ticker in merged:
                duplicate_count += 1
                continue
            merged[ticker] = raw
    normalized: list[dict[str, Any]] = []
    for raw in merged.values():
        try:
            row = normalize_market(raw, captured_at, cfg, market_source=market_source)
        except Exception as exc:
            errors.append(error_record(f"market-normalize:{raw.get('ticker', '?')}", exc))
            continue
        if row is not None:
            normalized.append(row)
    normalized.sort(key=lambda row: (row["category"], row["ticker"]))
    return normalized, stats, duplicate_count


PRICE_FIELDS = ("yes_bid_usd", "yes_ask_usd", "yes_mid_usd", "last_price_usd")


def _finite_float(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if math.isfinite(number) else None


def _row_close_time_status(row: dict[str, Any]) -> str:
    status = row.get("close_time_status")
    if status in {"future", "at_close", "past", "invalid", "missing"}:
        return str(status)
    seconds = _finite_float(row.get("seconds_to_close_s"))
    if seconds is not None:
        if seconds < 0:
            return "past"
        if seconds == 0:
            return "at_close"
        return "future"
    if row.get("close_time") in (None, ""):
        return "missing"
    return "invalid"


def summarize_close_times(rows: list[dict[str, Any]]) -> dict[str, int]:
    """Summarize parseable, usable, past, missing, and invalid close times."""
    seconds_values = [_finite_float(row.get("seconds_to_close_s")) for row in rows]
    parseable = [value for value in seconds_values if value is not None]
    statuses = [_row_close_time_status(row) for row in rows]
    return {
        "with_parseable_close_time": len(parseable),
        "with_nonnegative_seconds_to_close": sum(
            status in {"future", "at_close"} and seconds is not None
            for status, seconds in zip(statuses, seconds_values)
        ),
        "negative_seconds_to_close": sum(
            status == "past" and seconds is not None
            for status, seconds in zip(statuses, seconds_values)
        ),
        "missing_close_time": sum(status == "missing" for status in statuses),
        "invalid_close_time": sum(status == "invalid" for status in statuses),
    }


def _positive_number(value: Any) -> bool:
    number = _finite_float(value)
    return number is not None and number > 0


def has_observed_price(row: dict[str, Any]) -> bool:
    """A zero/missing quote is not a priced market; zero is a real API value."""
    return any(_positive_number(row.get(key)) for key in PRICE_FIELDS)


def capture_read_only(
    client: Any,
    *,
    mode: str = "live_demo",
    include_sports_series: bool = False,
    extra_series: list[str] | None = None,
    max_pages: int = 3,
    series_max_pages: int = 2,
    page_size: int = 200,
    include_portfolio: bool = True,
    include_global: bool = True,
    captured_at: float | None = None,
    initial_errors: list[dict[str, Any]] | None = None,
    series_source: str = "explicit_cli",
) -> dict[str, Any]:
    """Collect sanitized evidence, always attempting authentication first."""
    captured_at = captured_at if captured_at is not None else time.time()
    evidence = base_evidence(mode, captured_at)
    actual_base_url = getattr(client, "base_url", KALSHI_DEMO_BASE_URLS[0])
    evidence["base_url"] = actual_base_url
    evidence["source_urls"] = [
        actual_base_url + "/portfolio/balance",
        actual_base_url + "/exchange/status",
        actual_base_url + "/markets",
    ]
    if include_portfolio:
        evidence["source_urls"].extend(
            [actual_base_url + "/portfolio/positions", actual_base_url + "/portfolio/orders"]
        )
    errors = list(initial_errors or [])
    evidence["errors"] = errors
    portfolio_payloads: dict[str, Any] = {}
    evidence["targeted_series_candidates"] = list(extra_series or [])
    evidence["targeted_series_source"] = series_source if extra_series else "none"
    if extra_series:
        if series_source == "read_only_db":
            evidence["notes"].append(
                "Additional series are candidates discovered from a read-only existing demo DB; current API rows are live demo data, but series provenance still requires verification. Zero rows do not prove absence."
            )
        else:
            evidence["notes"].append(
                "Additional exact series were supplied by the caller; current API rows are live demo data, but series provenance still requires verification. Zero rows do not prove absence."
            )

    # Authentication is intentionally the first API operation.  In live mode
    # with no complete key pair, record the skip and continue with public reads.
    can_authenticate = mode == "mock" or bool(getattr(client, "key_id", None) and getattr(client, "_signer", None))
    if can_authenticate:
        try:
            balance = client.get_balance()
            # Keep the raw response only in memory for a count summary.  It is
            # never copied into the public evidence dictionary.
            portfolio_payloads["balance"] = balance
            evidence["authentication"] = {
                "attempted": True,
                "authenticated": True,
                "key_type": getattr(client, "signing_key_type", None)
                or ("synthetic" if mode == "mock" else "unknown"),
                "balance": {"received": True},
            }
        except Exception as exc:
            errors.append(error_record("auth:GET:/portfolio/balance", exc))
            evidence["authentication"] = {
                "attempted": True,
                "authenticated": False,
                "error": sanitize_error(exc),
            }
    else:
        errors.append(
            error_record(
                "auth",
                "KALSHI_KEY_ID and KALSHI_PRIVATE_KEY are not both present; authenticated check skipped",
            )
        )

    try:
        evidence["exchange_status"] = sanitize_payload(client.exchange_status())
    except Exception as exc:
        errors.append(error_record("exchange:GET:/exchange/status", exc))

    markets, listings, duplicates = collect_markets(
        client,
        captured_at=captured_at,
        include_sports_series=include_sports_series,
        max_pages=max_pages,
        series_max_pages=series_max_pages,
        page_size=page_size,
        errors=errors,
        market_source="SYNTHETIC_MOCK" if mode == "mock" else "kalshi_demo",
        extra_series=extra_series,
        include_global=include_global,
    )
    evidence["markets"] = markets
    evidence["market_listings"] = listings
    evidence["coverage"] = {
        "unique_markets": len(markets),
        "priced_markets": sum(has_observed_price(row) for row in markets),
        "unpriced_markets": sum(not has_observed_price(row) for row in markets),
        **summarize_close_times(markets),
        "duplicate_rows_removed": duplicates,
        "listings_truncated": sum(bool(item["truncated"]) for item in listings),
        "universe_scope": "global_and_targeted" if include_global else "targeted_series",
        "complete_universe": bool(listings) and include_global and not any(item["truncated"] for item in listings),
    }

    if include_portfolio and evidence["authentication"].get("authenticated"):
        for label, method in (
            ("positions", client.get_positions),
            ("orders", client.get_orders),
        ):
            try:
                # Do not retain the raw response in evidence.  In particular,
                # old API payloads can contain account tickers and order prices.
                portfolio_payloads[label] = method()
            except Exception as exc:
                errors.append(error_record(f"portfolio:GET:/{label}", exc))
    evidence["portfolio"] = summarize_portfolio(portfolio_payloads)
    if mode == "mock":
        evidence["portfolio"]["scope"] = "SYNTHETIC_MOCK_NO_ACCOUNT_STATE"
    elif not include_portfolio:
        evidence["portfolio"]["scope"] = "AUTH_BALANCE_CHECK_ONLY_NO_POSITION_OR_ORDER_READS"

    if mode != "mock":
        market_errors = [
            e for e in errors
            if str(e.get("area", "")).startswith("markets:")
            or str(e.get("area", "")).startswith("market-normalize:")
        ]
        if not evidence["authentication"].get("authenticated") or market_errors:
            evidence["data_class"] = "KALSHI_DEMO_LIVE_DEGRADED"
        elif not markets:
            evidence["data_class"] = "KALSHI_DEMO_LIVE_EMPTY"
        elif not include_global or evidence["coverage"]["listings_truncated"]:
            evidence["data_class"] = "KALSHI_DEMO_LIVE_PARTIAL"
        else:
            evidence["data_class"] = "KALSHI_DEMO_LIVE_CAPTURED"

    # These fields are invariants, not measurements of a successful trade.
    evidence["orders_placed"] = 0
    evidence["write_methods_attempted"] = []
    evidence["errors"] = errors
    return evidence


def capture_repeated_ticks(
    client: Any,
    *,
    targeted_series: list[str],
    captures: int = 3,
    delay_s: float = 2.0,
    page_size: int = 200,
    initial_errors: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Collect a small, explicitly partial time series using GETs only."""
    if isinstance(targeted_series, (str, bytes)):
        raise ValueError("targeted series must be a list of exact tickers")
    targeted_series = list(targeted_series)
    for series in targeted_series:
        _require_series_ticker(series)
    targeted_series = list(dict.fromkeys(targeted_series))
    if not targeted_series:
        raise ValueError("at least one exact targeted series is required")
    if (
        not 1 <= captures <= 20
        or page_size < 1
        or not math.isfinite(delay_s)
        or not 0 <= delay_s <= 60
    ):
        raise ValueError("captures must be 1..20, page size positive, and delay finite in 0..60 seconds")

    base: dict[str, Any] | None = None
    ticks: list[dict[str, Any]] = []
    listings: list[dict[str, Any]] = []
    # Initial setup errors are global; each capture's own errors are numbered.
    errors: list[dict[str, Any]] = list(initial_errors or [])
    duplicates = 0
    truncated = 0
    capture_metadata: list[dict[str, Any]] = []
    tick_fields = (
        "ticker", "category", "captured_at_epoch_s", "seconds_to_close_s",
        "yes_bid_usd", "yes_ask_usd", "yes_mid_usd", "last_price_usd",
        "close_time", "close_time_status", "source",
    )
    for index in range(captures):
        if index:
            time.sleep(delay_s)
        captured_at = time.time()
        evidence = capture_read_only(
            client,
            mode="live_demo",
            include_sports_series=False,
            extra_series=targeted_series,
            max_pages=1,
            series_max_pages=1,
            page_size=page_size,
            include_portfolio=False,
            include_global=False,
            captured_at=captured_at,
            series_source="explicit_cli",
        )
        if base is None:
            base = evidence
        capture_metadata.append({
            "capture": index + 1,
            "captured_at_epoch_s": round(captured_at, 6),
            "captured_at_utc": utc_iso(captured_at),
            "market_rows": len(evidence["markets"]),
            "priced_markets": evidence["coverage"].get("priced_markets", 0),
            "unpriced_markets": evidence["coverage"].get("unpriced_markets", 0),
            "listings_truncated": evidence["coverage"].get("listings_truncated", 0),
            "authenticated": evidence["authentication"].get("authenticated"),
            "error_count": len(evidence["errors"]),
        })
        for error in evidence["errors"]:
            item = dict(error)
            item["area"] = f"capture-{index + 1}:{item.get('area', 'unknown')}"
            errors.append(item)
        for listing in evidence["market_listings"]:
            item = dict(listing)
            item["capture"] = index + 1
            listings.append(item)
        duplicates += int(evidence["coverage"].get("duplicate_rows_removed", 0))
        truncated += int(evidence["coverage"].get("listings_truncated", 0))
        for row in evidence["markets"]:
            tick = {key: row.get(key) for key in tick_fields}
            tick["capture"] = index + 1
            ticks.append(tick)

    if base is None:
        raise RuntimeError("no capture was created")
    base["capture_metadata"] = capture_metadata
    base["capture_window"] = {
        "first_captured_at_epoch_s": capture_metadata[0]["captured_at_epoch_s"],
        "last_captured_at_epoch_s": capture_metadata[-1]["captured_at_epoch_s"],
        "first_captured_at_utc": capture_metadata[0]["captured_at_utc"],
        "last_captured_at_utc": capture_metadata[-1]["captured_at_utc"],
    }
    latest: dict[str, dict[str, Any]] = {}
    for tick in ticks:
        latest[str(tick["ticker"])] = tick
    base["markets"] = sorted(latest.values(), key=lambda row: (row["category"], row["ticker"]))
    base["price_ticks"] = ticks
    base["live_price_jump_review"] = analyze_live_price_jumps(ticks)
    base["market_listings"] = listings
    base["errors"] = errors
    base["coverage"] = dict(base["coverage"])
    base["coverage"].update({
        "unique_markets": len(latest),
        "priced_markets": sum(has_observed_price(row) for row in latest.values()),
        "unpriced_markets": sum(not has_observed_price(row) for row in latest.values()),
        **summarize_close_times(list(latest.values())),
        "duplicate_rows_removed": duplicates,
        "listings_truncated": truncated,
        "universe_scope": "targeted_series_repeated_rest",
        "complete_universe": False,
        "capture_count": captures,
        "tick_rows": len(ticks),
        "captures_with_rows": sum(item["market_rows"] > 0 for item in capture_metadata),
        "empty_captures": sum(item["market_rows"] == 0 for item in capture_metadata),
        "distinct_capture_epochs": len({tick["captured_at_epoch_s"] for tick in ticks}),
    })
    if errors:
        base["data_class"] = "KALSHI_DEMO_LIVE_DEGRADED"
    elif not latest:
        base["data_class"] = "KALSHI_DEMO_LIVE_EMPTY"
    else:
        base["data_class"] = "KALSHI_DEMO_LIVE_PARTIAL"
    base["notes"] = list(base["notes"]) + [
        "Targeted repeated REST ticks are a small observational sample, not a persistent WebSocket tracker or a complete market universe.",
        "Each tick retains its capture epoch, capture ID, and seconds-to-close; no causal time-price conclusion is implied.",
        "The live price-jump review flags consecutive changes of at least $0.10 for manual review only; it does not attribute them to news, forecasts, or resolution events.",
        "Empty captures are counted explicitly; zero rows do not prove that a series or market is absent.",
    ]
    base["orders_placed"] = 0
    base["write_methods_attempted"] = []
    return base


def pearson(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) != len(ys) or len(xs) < 3:
        return None
    if not all(math.isfinite(value) for value in (*xs, *ys)):
        return None
    # Exact constant vectors must be undefined.  Checking only the computed
    # variance is insufficient: fmean rounding can leave a tiny nonzero
    # variance for repeated decimal prices and produce a spurious -0.0.
    if len(set(xs)) < 2 or len(set(ys)) < 2:
        return None
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    numerator = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    variance_x = sum((x - mx) ** 2 for x in xs)
    variance_y = sum((y - my) ** 2 for y in ys)
    if variance_x <= 0 or variance_y <= 0:
        return None
    denominator = (variance_x * variance_y) ** 0.5
    if denominator == 0 or not math.isfinite(denominator):
        return None
    correlation = numerator / denominator
    return round(correlation, 6) if math.isfinite(correlation) else None


def _tick_price(row: dict[str, Any]) -> float | None:
    for key in ("yes_mid_usd", "last_price_usd", "yes_bid_usd", "yes_ask_usd"):
        if _positive_number(row.get(key)):
            return float(row[key])
    return None


def analyze_price_ticks(ticks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Compute descriptive price/time statistics for repeated REST ticks."""
    grouped: dict[str, list[dict[str, Any]]] = {}
    for tick in ticks:
        grouped.setdefault(str(tick.get("ticker") or ""), []).append(tick)
    results: list[dict[str, Any]] = []
    for ticker, rows in sorted(grouped.items()):
        points: list[tuple[float, float, float]] = []
        for row in rows:
            price = _tick_price(row)
            seconds = row.get("seconds_to_close_s")
            captured = row.get("captured_at_epoch_s")
            if price is not None and isinstance(seconds, (int, float)) and isinstance(captured, (int, float)):
                points.append((float(seconds), price, float(captured)))
        points.sort(key=lambda point: point[2])
        if not points:
            continue
        xs = [point[0] for point in points]
        ys = [point[1] for point in points]
        correlation = pearson(xs, ys) if len(points) >= 3 else None
        mean_x, mean_y = statistics.fmean(xs), statistics.fmean(ys)
        variance = sum((value - mean_x) ** 2 for value in xs)
        slope = None
        if variance > 0 and len(points) >= 2:
            slope = round(3600 * sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys)) / variance, 8)
        results.append({
            "ticker": ticker,
            "n": len(points),
            "correlation_seconds_to_close_vs_price": correlation,
            "slope_usd_per_hour": slope,
            "first_price_usd": ys[0],
            "last_price_usd": ys[-1],
            "first_seconds_to_close_s": xs[0],
            "last_seconds_to_close_s": xs[-1],
            "reliable": len(points) >= 10 and len({point[2] for point in points}) >= 3,
        })
    return results


_LIVE_JUMP_REPORT_SERIES_LIMIT = 25
_LIVE_JUMP_REPORT_EVENT_LIMIT = 100


def analyze_live_price_jumps(
    ticks: list[dict[str, Any]], threshold_usd: float = 0.10
) -> dict[str, Any]:
    """Describe consecutive live-demo price changes without news/causal claims.

    This function is intentionally separate from the historical DB analysis in
    Issue #64.  It uses only the current repeated REST capture, excludes
    zero/unpriced rows, and suppresses later rows with a duplicate capture/epoch
    key so a repeated response cannot manufacture a price jump. Distinct capture
    IDs are retained even when their rounded timestamps are identical.
    """
    if not math.isfinite(threshold_usd) or threshold_usd < 0:
        raise ValueError("price-jump threshold must be finite and nonnegative")
    grouped: dict[str, list[tuple[float, Any, float, dict[str, Any]]]] = {}
    tickers_with_rows: set[str] = set()
    for row in ticks:
        ticker = str(row.get("ticker") or "")
        if ticker:
            tickers_with_rows.add(ticker)
        price = _tick_price(row)
        captured = row.get("captured_at_epoch_s")
        if (
            not ticker
            or price is None
            or not isinstance(captured, (int, float))
            or not math.isfinite(float(captured))
        ):
            continue
        grouped.setdefault(ticker, []).append(
            (float(captured), row.get("capture"), price, row)
        )

    series_rows: list[dict[str, Any]] = []
    jump_events: list[dict[str, Any]] = []
    duplicate_timestamps = 0
    for ticker, rows in sorted(grouped.items()):
        rows.sort(key=lambda item: (item[0], str(item[1] or "")))
        points: list[tuple[float, Any, float, dict[str, Any]]] = []
        seen_observations: set[tuple[str, float]] = set()
        for captured, capture, price, raw in rows:
            epoch = round(captured, 6)
            observation_key = (str(capture) if capture is not None else "", epoch)
            if observation_key in seen_observations:
                duplicate_timestamps += 1
                continue
            seen_observations.add(observation_key)
            points.append((captured, capture, price, raw))
        if not points:
            continue

        changes: list[dict[str, Any]] = []
        for previous, current in zip(points, points[1:]):
            delta = current[2] - previous[2]
            if abs(delta) < 1e-12:
                continue
            event = {
                "ticker": ticker,
                "from_price_usd": round(previous[2], 6),
                "to_price_usd": round(current[2], 6),
                "delta_usd": round(delta, 6),
                "abs_delta_usd": round(abs(delta), 6),
                "from_capture": previous[1],
                "to_capture": current[1],
                "from_captured_at_epoch_s": round(previous[0], 6),
                "to_captured_at_epoch_s": round(current[0], 6),
                "from_captured_at_utc": utc_iso(previous[0]),
                "to_captured_at_utc": utc_iso(current[0]),
                "from_seconds_to_close_s": previous[3].get("seconds_to_close_s"),
                "to_seconds_to_close_s": current[3].get("seconds_to_close_s"),
            }
            changes.append(event)
            if event["abs_delta_usd"] >= threshold_usd:
                jump_events.append(event)

        max_change = max(changes, key=lambda item: item["abs_delta_usd"]) if changes else None
        series_rows.append({
            "ticker": ticker,
            "points": len(points),
            "first_price_usd": round(points[0][2], 6),
            "last_price_usd": round(points[-1][2], 6),
            "first_seconds_to_close_s": points[0][3].get("seconds_to_close_s"),
            "last_seconds_to_close_s": points[-1][3].get("seconds_to_close_s"),
            "observation_span_s": round(points[-1][0] - points[0][0], 3),
            "price_change_count": len(changes),
            "threshold_jump_count": sum(
                item["abs_delta_usd"] >= threshold_usd for item in changes
            ),
            "max_abs_jump_usd": max_change["abs_delta_usd"] if max_change else 0.0,
            "max_jump_from_capture": max_change["from_capture"] if max_change else None,
            "max_jump_to_capture": max_change["to_capture"] if max_change else None,
        })

    jump_events.sort(key=lambda item: (
        -item["abs_delta_usd"], item["ticker"], item["to_captured_at_epoch_s"]
    ))
    summary = {
        "scope": "LIVE_DEMO_DESCRIPTIVE_NOT_NEWS_OR_CAUSAL_EVIDENCE",
        "threshold_usd": round(threshold_usd, 6),
        "tickers_with_rows": len(tickers_with_rows),
        "series_with_prices": len(series_rows),
        "series_without_prices": len(tickers_with_rows - {row["ticker"] for row in series_rows}),
        "series_with_price_change": sum(row["price_change_count"] > 0 for row in series_rows),
        "series_with_threshold_jump": sum(row["threshold_jump_count"] > 0 for row in series_rows),
        "threshold_jump_events": len(jump_events),
        "max_abs_jump_usd": max((row["max_abs_jump_usd"] for row in series_rows), default=0.0),
        "duplicate_timestamp_rows_excluded": duplicate_timestamps,
        "report_series_limit": _LIVE_JUMP_REPORT_SERIES_LIMIT,
        "report_series_omitted": max(0, len(series_rows) - _LIVE_JUMP_REPORT_SERIES_LIMIT),
        "report_event_limit": _LIVE_JUMP_REPORT_EVENT_LIMIT,
        "report_event_omitted": max(0, len(jump_events) - _LIVE_JUMP_REPORT_EVENT_LIMIT),
    }
    return {
        "threshold_usd": round(threshold_usd, 6),
        "series": series_rows,
        "jump_events": jump_events,
        "summary": summary,
    }


def _read_only_connection(path: str | Path) -> sqlite3.Connection:
    resolved = Path(path).expanduser().resolve()
    # as_uri also quotes spaces and other path characters correctly.
    conn = sqlite3.connect(resolved.as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def discover_targeted_series(db_path: str | Path) -> list[str]:
    """Read candidate weather/crypto series without modifying the source DB.

    These are candidates only.  The subsequent live API response, not the DB
    row's existence, determines whether a current market is captured.
    """
    conn = _read_only_connection(db_path)
    try:
        rows = conn.execute(
            """
            SELECT DISTINCT series_ticker FROM markets
            WHERE series_ticker IS NOT NULL AND (
                category = 'Weather'
                OR series_ticker LIKE 'KXHIGH%'
                OR series_ticker LIKE 'KXLOW%'
                OR series_ticker = 'KXCRYPTOLEAD15M'
            )
            ORDER BY series_ticker
            """
        ).fetchall()
        result = []
        for row in rows:
            if not row[0]:
                continue
            value = str(row[0])
            if not _is_series_ticker(value):
                raise ValueError("unsafe series ticker in read-only DB candidate")
            result.append(value)
        return result
    finally:
        conn.close()


def _table_exists(conn: sqlite3.Connection, table: str) -> bool:
    return bool(
        conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone()
    )


def _trade_view(row: dict[str, Any]) -> dict[str, Any]:
    contracts = float(row.get("contracts") or 0)
    price = float(row.get("price_usd") or 0)
    cost = contracts * price
    pnl = row.get("pnl_usd")
    status = row.get("status")
    realized = status in ("settled", "closed") and pnl is not None
    return {
        "id": row.get("id"),
        "signal_id": row.get("signal_id"),
        "ticker": row.get("ticker"),
        "side": row.get("side"),
        "strategy_id": row.get("strategy_id"),
        "category": row.get("category") or "Other",
        "league": row.get("league"),
        "contracts": contracts,
        "entry_price_usd": price,
        "units": row.get("units"),
        "status": status,
        "outcome": row.get("outcome"),
        "pnl_usd": pnl,
        "cost_basis_usd": cost if realized else None,
        "roi": (float(pnl) / cost if realized and cost > 0 else None),
        "entry_reason": row.get("entry_reason"),
        "exit_reason": row.get("exit_reason"),
        "placed_at_epoch_s": row.get("placed_at"),
        "placed_at_utc": utc_iso(float(row["placed_at"])) if row.get("placed_at") else None,
        "source": row.get("source"),
    }


_HISTORICAL_HARD_GATES = ("PROVENANCE", "RISK_LIMITS")
_OBSERVED_GATE_THRESHOLD = 0.75


def summarize_gate_audit(signals: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate historical gate outcomes without changing their decisions.

    ``hard_ok`` is computed by ``historical_summary`` from the actual gate rows
    using the canonical validator's hard-gate names.  The 0.75 value here is an
    observation of the existing records, not a newly authorized threshold.
    """
    decision_counts: dict[str, int] = {}
    failure_counts: dict[str, int] = {}
    hard_failure_counts = {name: 0 for name in _HISTORICAL_HARD_GATES}
    threshold_met = 0
    threshold_met_but_rejected = 0
    threshold_met_with_hard_failure = 0
    hard_failure = 0
    ten_gate_rows = 0
    for signal in signals:
        decision = str(signal.get("decision") or "UNKNOWN")
        decision_counts[decision] = decision_counts.get(decision, 0) + 1
        gate_count = int(signal.get("gate_count") or 0)
        passed = int(signal.get("passed_gates") or 0)
        fraction = passed / gate_count if gate_count else 0.0
        failed = {str(name) for name in signal.get("failed_gates") or []}
        for name in failed:
            failure_counts[name] = failure_counts.get(name, 0) + 1
        for name in _HISTORICAL_HARD_GATES:
            if name in failed:
                hard_failure_counts[name] += 1
        is_hard_ok = signal.get("hard_ok") is True
        if not is_hard_ok:
            hard_failure += 1
        if gate_count == 10:
            ten_gate_rows += 1
        if gate_count and fraction >= _OBSERVED_GATE_THRESHOLD:
            threshold_met += 1
            if decision == "REJECT":
                threshold_met_but_rejected += 1
            if not is_hard_ok:
                threshold_met_with_hard_failure += 1
    return {
        "signal_rows": len(signals),
        "ten_gate_rows": ten_gate_rows,
        "decision_counts": decision_counts,
        "gate_failure_counts": failure_counts,
        "hard_gate_failure_counts": hard_failure_counts,
        "signals_with_hard_gate_failure": hard_failure,
        "observed_threshold_met": threshold_met,
        "observed_threshold_met_but_rejected": threshold_met_but_rejected,
        "observed_threshold_met_with_hard_failure": threshold_met_with_hard_failure,
        "hard_gate_interpretation": "PROVENANCE+RISK_LIMITS (canonical historical validator)",
        "observed_threshold": _OBSERVED_GATE_THRESHOLD,
    }


def wilson_interval(wins: int, n: int) -> dict[str, float] | None:
    """Return a 95% Wilson interval for a binomial win-rate estimate."""
    if n <= 0 or wins < 0 or wins > n:
        return None
    z = 1.959963984540054
    proportion = wins / n
    denominator = 1 + z * z / n
    center = (proportion + z * z / (2 * n)) / denominator
    half_width = z * math.sqrt(
        proportion * (1 - proportion) / n + z * z / (4 * n * n)
    ) / denominator
    return {
        "low": round(max(0.0, center - half_width), 6),
        "high": round(min(1.0, center + half_width), 6),
    }


def _rank_bucket(rows: list[dict[str, Any]], key: str) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault(str(row.get(key) or "Other"), []).append(row)
    output = []
    for name, items in grouped.items():
        realized = [r for r in items if r.get("roi") is not None]
        cost = sum(float(r.get("cost_basis_usd") or 0) for r in realized)
        pnl = sum(float(r.get("pnl_usd") or 0) for r in realized)
        wins = sum(
            1
            for r in realized
            if r.get("outcome") == "win" or (r.get("outcome") is None and float(r.get("pnl_usd") or 0) > 0)
        )
        returns = [float(r["roi"]) for r in realized if r.get("roi") is not None]
        output.append(
            {
                key: name,
                "n": len(items),
                "realized": len(realized),
                "wins": wins,
                "win_rate": wins / len(realized) if realized else None,
                "win_rate_ci_95": wilson_interval(wins, len(realized)),
                "mean_roi_per_trade": statistics.fmean(returns) if returns else None,
                "median_roi_per_trade": statistics.median(returns) if returns else None,
                "roi_standard_error": (
                    statistics.stdev(returns) / math.sqrt(len(returns))
                    if len(returns) >= 2
                    else None
                ),
                "pnl_usd": pnl,
                "cost_basis_usd": cost,
                "roi": pnl / cost if cost > 0 else None,
                "reliable": len(realized) >= 5,
            }
        )
    return sorted(output, key=lambda r: (r["roi"] is None, -(r["roi"] or 0), r[key]))


def historical_summary(db_path: str | Path | None) -> dict[str, Any]:
    """Render existing DB records through a strictly read-only connection.

    This is a descriptive historical view, not the provenance/backtest audit
    owned by Issue #64.  Synthetic source labels are retained and surfaced.
    """
    if not db_path:
        return {"available": False, "read_only": True, "reason": "no database supplied"}
    result: dict[str, Any] = {
        "available": False,
        "read_only": True,
        "performance_scope": "DESCRIPTIVE_HISTORICAL_ROWS_NOT_VERIFIED_DEMO_PERFORMANCE",
        "database_label": Path(db_path).name,
        "trades": [],
        "signals": [],
        "ranked_trades": [],
        "event_type_ranking": [],
        "strategy_ranking": [],
        "correlations": {},
        "price_time": [],
        "price_time_summary": {
            "source": "kalshi_demo", "tick_rows": 0, "eligible_series": 0,
            "provenance_verified": False, "inference_ready_series": 0,
            "eligibility_note": "Structural parseability only; not verified provenance or inference-ready trading evidence",
            "reliable_series": 0, "displayed_series": 0, "omitted_series": 0,
            "display_limit": 25, "point_count_distribution": {},
            "duplicate_timestamps_excluded": 0, "excluded_negative_seconds": 0,
            "excluded_invalid_rows": 0, "selection": "reliable series first, then absolute Pearson correlation; bounded display",
            "median_seconds_to_close_correlation": None,
            "median_observation_time_correlation": None,
            "defined_correlation_series": 0,
            "undefined_correlation_series": 0,
            "constant_price_series": 0,
            "positive_seconds_correlation_series": 0,
            "negative_seconds_correlation_series": 0,
            "zero_seconds_correlation_series": 0,
            "series_with_first_last_price_change": 0,
            "median_observation_span_s": None,
            "reliability_rule": "n>=10 and positive observation span; descriptive only",
        },
        "gate_audit": summarize_gate_audit([]),
        "source_counts": {},
    }
    try:
        conn = _read_only_connection(db_path)
    except Exception as exc:
        result["error"] = sanitize_error(exc)
        return result
    try:
        if _table_exists(conn, "trades"):
            raw_trades = [dict(r) for r in conn.execute("SELECT * FROM trades ORDER BY id")]
            result["trades"] = [_trade_view(r) for r in raw_trades]
            realized = [r for r in result["trades"] if r["roi"] is not None]
            result["ranked_trades"] = sorted(
                realized,
                key=lambda r: (r["roi"] is None, -(r["roi"] or 0), -(r["pnl_usd"] or 0)),
            )
            result["event_type_ranking"] = _rank_bucket(result["trades"], "category")
            result["strategy_ranking"] = _rank_bucket(result["trades"], "strategy_id")
            result["source_counts"]["trades"] = {
                str(source): count
                for source, count in conn.execute(
                    "SELECT source, COUNT(*) FROM trades GROUP BY source"
                ).fetchall()
            }
        if _table_exists(conn, "games"):
            result["source_counts"]["games"] = {
                str(source): count
                for source, count in conn.execute(
                    "SELECT source, COUNT(*) FROM games GROUP BY source"
                ).fetchall()
            }
        if _table_exists(conn, "signals") and _table_exists(conn, "validation_gates"):
            gate_rows = [dict(r) for r in conn.execute("SELECT * FROM validation_gates")]
            by_signal: dict[int, list[dict[str, Any]]] = {}
            for gate in gate_rows:
                by_signal.setdefault(gate["signal_id"], []).append(gate)
            signals = []
            for row in conn.execute("SELECT * FROM signals ORDER BY id DESC"):
                signal = dict(row)
                gates = by_signal.get(signal["id"], [])
                gate_count = len(gates)
                passed_gates = sum(bool(g["passed"]) for g in gates)
                failed_gates = [g["gate_name"] for g in gates if not g["passed"]]
                gate_by_name = {str(g.get("gate_name")): bool(g.get("passed")) for g in gates}
                hard_ok = all(gate_by_name.get(name, False) for name in _HISTORICAL_HARD_GATES)
                signals.append(
                    {
                        "id": signal["id"],
                        "ticker": signal.get("ticker"),
                        "strategy_id": signal.get("strategy_id"),
                        "decision": signal.get("decision"),
                        "decision_reason": signal.get("decision_reason"),
                        "ev_per_contract": signal.get("ev_per_contract"),
                        "model_prob": signal.get("model_prob"),
                        "price_usd": signal.get("price_usd"),
                        "units": signal.get("units"),
                        "gate_count": gate_count,
                        "passed_gates": passed_gates,
                        "pass_fraction": passed_gates / gate_count if gate_count else 0.0,
                        "hard_ok": hard_ok,
                        "failed_gates": failed_gates,
                    }
                )
            result["signals"] = signals
            result["gate_audit"] = summarize_gate_audit(signals)
        if _table_exists(conn, "trades") and _table_exists(conn, "signals"):
            joined = [
                dict(r)
                for r in conn.execute(
                    """SELECT t.id AS trade_id, t.contracts, t.pnl_usd, t.status,
                              s.ev_per_contract, s.id AS signal_id
                       FROM trades t JOIN signals s ON s.id=t.signal_id
                       WHERE t.pnl_usd IS NOT NULL AND t.contracts > 0"""
                )
            ]
            ev_x = [float(r["ev_per_contract"]) for r in joined if r.get("ev_per_contract") is not None]
            ev_y = [
                float(r["pnl_usd"]) / float(r["contracts"])
                for r in joined
                if r.get("ev_per_contract") is not None
            ]
            result["correlations"]["predicted_ev_vs_realized_pnl_per_contract"] = {
                "n": len(ev_x),
                "pearson": pearson(ev_x, ev_y),
                "alignment": "signal_id",
            }
        if _table_exists(conn, "price_ticks"):
            tick_rows = [
                dict(r)
                for r in conn.execute(
                    """SELECT ticker, ts, seconds_to_close, yes_mid, last_price, source
                       FROM price_ticks WHERE source='kalshi_demo'
                       ORDER BY ticker, ts"""
                )
            ]
            result["source_counts"]["price_ticks_demo"] = len(tick_rows)
            by_ticker: dict[str, list[tuple[float, float, float]]] = {}
            excluded_invalid = 0
            excluded_negative = 0
            for tick in tick_rows:
                timestamp = _finite_float(tick.get("ts"))
                seconds = _finite_float(tick.get("seconds_to_close"))
                price = _finite_float(tick.get("yes_mid"))
                if price is None:
                    price = _finite_float(tick.get("last_price"))
                ticker = str(tick.get("ticker") or "")
                if not ticker or timestamp is None or seconds is None or price is None:
                    excluded_invalid += 1
                    continue
                if seconds < 0:
                    excluded_negative += 1
                    continue
                by_ticker.setdefault(ticker, []).append((timestamp, seconds, price))
            price_time = []
            point_counts: dict[int, int] = {}
            duplicate_timestamps_excluded = 0
            for ticker, raw_points in by_ticker.items():
                raw_points.sort(key=lambda point: point[0])
                points: list[tuple[float, float, float]] = []
                seen_timestamps: set[float] = set()
                duplicates = 0
                for point in raw_points:
                    if point[0] in seen_timestamps:
                        duplicates += 1
                        continue
                    seen_timestamps.add(point[0])
                    points.append(point)
                duplicate_timestamps_excluded += duplicates
                if len(points) < 3 or len({point[1] for point in points}) < 2:
                    continue
                timestamps = [point[0] for point in points]
                xs = [point[1] for point in points]
                ys = [point[2] for point in points]
                corr = pearson(xs, ys)
                timestamp_corr = pearson(timestamps, ys)
                mx, my = statistics.fmean(xs), statistics.fmean(ys)
                variance = sum((x - mx) ** 2 for x in xs)
                slope_per_second = (
                    sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / variance
                    if variance
                    else None
                )
                observation_span = timestamps[-1] - timestamps[0]
                point_counts[len(points)] = point_counts.get(len(points), 0) + 1
                price_time.append(
                    {
                        "ticker": ticker,
                        "n": len(points),
                        "correlation_seconds_to_close_vs_price": corr,
                        "correlation_observation_time_vs_price": timestamp_corr,
                        "slope_usd_per_hour": slope_per_second * 3600 if slope_per_second is not None else None,
                        "first_price_usd": ys[0],
                        "last_price_usd": ys[-1],
                        "price_range_usd": max(ys) - min(ys),
                        "first_seconds_to_close_s": xs[0],
                        "last_seconds_to_close_s": xs[-1],
                        "first_ts": timestamps[0],
                        "last_ts": timestamps[-1],
                        "observation_span_s": observation_span,
                        "distinct_timestamps": len(seen_timestamps),
                        "duplicate_timestamps_excluded": duplicates,
                        "reliable": len(points) >= 10 and observation_span > 0,
                    }
                )
            display_limit = 25
            ordered = sorted(
                price_time,
                key=lambda row: (
                    not row["reliable"],
                    -abs(row["correlation_seconds_to_close_vs_price"] or 0),
                    row["ticker"],
                ),
            )
            result["price_time"] = ordered[:display_limit]
            seconds_correlations = [
                float(row["correlation_seconds_to_close_vs_price"])
                for row in price_time
                if row.get("correlation_seconds_to_close_vs_price") is not None
            ]
            timestamp_correlations = [
                float(row["correlation_observation_time_vs_price"])
                for row in price_time
                if row.get("correlation_observation_time_vs_price") is not None
            ]
            observation_spans = [float(row["observation_span_s"]) for row in price_time]
            result["price_time_summary"].update({
                "tick_rows": len(tick_rows),
                "eligible_series": len(price_time),
                "reliable_series": sum(bool(row["reliable"]) for row in price_time),
                "displayed_series": len(result["price_time"]),
                "omitted_series": len(price_time) - len(result["price_time"]),
                "display_limit": display_limit,
                "point_count_distribution": {
                    str(count): point_counts[count] for count in sorted(point_counts)
                },
                "duplicate_timestamps_excluded": duplicate_timestamps_excluded,
                "excluded_negative_seconds": excluded_negative,
                "excluded_invalid_rows": excluded_invalid,
                "selection": "reliable series first, then absolute Pearson correlation; bounded display",
                "median_seconds_to_close_correlation": statistics.median(seconds_correlations) if seconds_correlations else None,
                "median_observation_time_correlation": statistics.median(timestamp_correlations) if timestamp_correlations else None,
                "defined_correlation_series": len(seconds_correlations),
                "undefined_correlation_series": len(price_time) - len(seconds_correlations),
                "constant_price_series": sum(row["price_range_usd"] == 0 for row in price_time),
                "positive_seconds_correlation_series": sum(value > 0 for value in seconds_correlations),
                "negative_seconds_correlation_series": sum(value < 0 for value in seconds_correlations),
                "zero_seconds_correlation_series": sum(value == 0 for value in seconds_correlations),
                "series_with_first_last_price_change": sum(
                    row["first_price_usd"] != row["last_price_usd"] for row in price_time
                ),
                "median_observation_span_s": statistics.median(observation_spans) if observation_spans else None,
            })
        result["available"] = True
    except Exception as exc:
        result["available"] = False
        result["error"] = sanitize_error(exc)
    finally:
        conn.close()
    return result


def _cell(value: Any) -> str:
    if value is None:
        return "—"
    if isinstance(value, float):
        value = f"{value:.6f}".rstrip("0").rstrip(".")
    return str(value).replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def _table(headers: list[str], rows: list[list[Any]]) -> str:
    if not rows:
        return "_No rows._\n"
    lines = [
        "| " + " | ".join(headers) + " |",
        "|" + "|".join("---" for _ in headers) + "|",
    ]
    lines.extend("| " + " | ".join(_cell(value) for value in row) + " |" for row in rows)
    return "\n".join(lines) + "\n"


def _price(value: Any) -> str:
    return f"{value:.4f}" if isinstance(value, (int, float)) else "—"


def _pct(value: Any) -> str:
    return f"{value:.2%}" if isinstance(value, (int, float)) else "—"


def _interval(value: Any) -> str:
    if not isinstance(value, dict):
        return "—"
    return f"{_pct(value.get('low'))} to {_pct(value.get('high'))}"


def _question_list(historical: dict[str, Any] | None) -> list[str]:
    questions = [
        "Does estimator disagreement predict calibration error out-of-sample, rather than only in-sample?",
        "Does the market-anchored blend beat model-only and market-only log-loss on held-out games?",
        "Which validation gate blocks the most genuinely positive-EV signals, and is that a data or edge problem?",
        "Does the pinned home-court estimate remain calibrated as official finals accumulate?",
        "Do injury-report revisions change simulated minutes, game flow, and win probability by the predicted amount?",
        "Are rest, back-to-back, three-in-four, and travel penalties calibrated out-of-sample?",
        "Does rho-adjusted parlay pricing beat the naive product on held-out settled parlays?",
        "How do NWS forecast revisions and unexpected weather affect contract prices and resolution?",
        "Does price converge toward model probability as seconds-to-close approaches zero?",
        "Which live demo price jumps of at least $0.10 coincide with verifiable official news, forecast revisions, or resolution events, and which remain unexplained?",
        "How many eligible series have constant prices or undefined correlations, and can additional timestamped quotes resolve them?",
        "Do reliable series with at least 10 unique timestamped points show stable out-of-sample correlation after controlling for settlement and duplicate ticks?",
        "Are 9-of-10 player form screens persistent after multiple-testing correction?",
        "Do actual Kalshi fees and spread at fills match the assumed EV formula?",
        "What settled sample size is needed before ROI rankings are distinguishable from luck?",
        "Do event and strategy ROI rankings remain stable after uncertainty intervals, multiple-comparison correction, and out-of-sample validation?",
    ]
    if historical and historical.get("available"):
        n = len([t for t in historical.get("trades", []) if t.get("roi") is not None])
        if n < 30:
            questions.append(
                f"Only {n} realized historical trade row(s) are available; should data collection take priority over threshold tuning?"
            )
        corr = historical.get("correlations", {}).get("predicted_ev_vs_realized_pnl_per_contract", {})
        if corr.get("pearson") is not None:
            questions.append(
                f"Predicted EV versus realized PnL/contract has r={corr['pearson']} (n={corr['n']}); is the relationship stable out-of-sample?"
            )
    return questions


def render_report(evidence: dict[str, Any], historical: dict[str, Any] | None = None) -> str:
    """Render the main trade-analysis and market-evidence Markdown report."""
    evidence = public_evidence(evidence)
    historical = sanitize_payload(
        historical or {"available": False}, truncate_lists=False, truncate_strings=False
    )
    close_quality = summarize_close_times(evidence.get("markets", []))
    lines = [
        "# TRADE ANALYSIS & STRATEGY RESEARCH — arena/9d216590\n\n",
        f"_Captured {evidence['captured_at_utc']} (epoch {evidence['captured_at_epoch_s']} s). Session: `{SESSION_ID}`._\n\n",
        "> **READ-ONLY Kalshi DEMO RESEARCH — 0 orders placed.**  "
        + (
            "**SYNTHETIC_MOCK:** all market rows in this artifact are fictional; no live claim.\n\n"
            if evidence["mode"] == "mock"
            else f"Live demo attempt state: **{evidence['data_class']}**. Authentication and public market reads are reported separately; no official sports provenance is implied.\n\n"
        ),
        "This report is branch-local evidence for integration review. It does not modify the canonical database, dashboard, ledger, or shared reports.\n\n",
        "## Capture and provenance\n\n",
        _table(
            ["Field", "Value"],
            [
                ["Mode", evidence["mode"]],
                ["Data class", evidence["data_class"]],
                ["Authenticated", evidence["authentication"].get("authenticated")],
                ["Authentication attempted", evidence["authentication"].get("attempted")],
                ["Signing key type", evidence["authentication"].get("key_type", "unknown")],
                ["Unique markets", evidence["coverage"].get("unique_markets", 0)],
                ["Nonzero-price markets", evidence["coverage"].get("priced_markets", 0)],
                ["Zero/unpriced markets", evidence["coverage"].get("unpriced_markets", 0)],
                ["Parseable close times (including past)", evidence["coverage"].get("with_parseable_close_time", close_quality["with_parseable_close_time"])],
                ["Nonnegative seconds-to-close", evidence["coverage"].get("with_nonnegative_seconds_to_close", close_quality["with_nonnegative_seconds_to_close"])],
                ["Negative seconds-to-close", evidence["coverage"].get("negative_seconds_to_close", close_quality["negative_seconds_to_close"])],
                ["Missing close times", evidence["coverage"].get("missing_close_time", close_quality["missing_close_time"])],
                ["Invalid close times", evidence["coverage"].get("invalid_close_time", close_quality["invalid_close_time"])],
                ["Repeated tick rows", evidence["coverage"].get("tick_rows", 0)],
                ["Capture count", evidence["coverage"].get("capture_count", 1)],
                ["Captures with rows", evidence["coverage"].get("captures_with_rows", 1)],
                ["Empty captures", evidence["coverage"].get("empty_captures", 0)],
                ["Distinct capture epochs", evidence["coverage"].get("distinct_capture_epochs", 1)],
                ["Capture window first UTC", evidence.get("capture_window", {}).get("first_captured_at_utc", "—")],
                ["Capture window last UTC", evidence.get("capture_window", {}).get("last_captured_at_utc", "—")],
                ["Listings truncated", evidence["coverage"].get("listings_truncated", 0)],
                ["Targeted series candidates", len(evidence.get("targeted_series_candidates", []))],
                ["Orders placed", evidence["orders_placed"]],
                ["Official sports provenance verified", evidence["official_sports_provenance_verified"]],
            ],
        ),
    ]
    lines.append("_Close-time quality: negative seconds-to-close values are retained for audit but are not counted as nonnegative time-to-close observations. Missing and invalid values are counted separately; no close time is inferred._\n")
    if evidence.get("capture_metadata"):
        lines.append("\n### Repeated capture audit\n\n")
        lines.append(_table(
            ["Capture", "UTC", "Epoch s", "Markets", "Priced", "Unpriced", "Truncated", "Authenticated", "Errors"],
            [[
                item.get("capture"), item.get("captured_at_utc"), item.get("captured_at_epoch_s"),
                item.get("market_rows"), item.get("priced_markets"), item.get("unpriced_markets"),
                item.get("listings_truncated"), item.get("authenticated"), item.get("error_count"),
            ] for item in evidence["capture_metadata"]],
        ))
    lines.append("\n## Portfolio read summary (demo only; raw account state withheld)\n\n")
    portfolio = summarize_portfolio(evidence.get("portfolio") or {})
    account_note = "synthetic mock; no account state" if evidence["mode"] == "mock" else "pre-existing account state"
    positions_summary = (
        f"{portfolio['event_position_rows']} event + {portfolio['market_position_rows']} market rows; {account_note}"
        if portfolio["positions_payload_received"]
        else "not fetched; no position rows claimed"
    )
    orders_summary = (
        f"{portfolio['resting_order_rows']} rows; {account_note}"
        if portfolio["resting_orders_payload_received"]
        else "not fetched; no resting-order rows claimed"
    )
    lines.append(
        _table(
            ["Component", "Safe summary"],
            [
                ["Balance payload", "received; amounts withheld" if portfolio["balance_payload_received"] else "not fetched"],
                ["Position rows returned", positions_summary],
                ["Resting order rows returned", orders_summary],
                ["Session attribution", "0 orders placed by this capture; prior rows are not session performance"],
            ],
        )
    )
    privacy_note = (
        "_Synthetic mock only; no real account state or portfolio performance is represented._\n"
        if evidence["mode"] == "mock"
        else "_Raw balances, position/order tickers, prices, exposures, PnL, and account identifiers are deliberately withheld. Counts are returned payload rows, not complete account totals. Use the authenticated private integration view for portfolio performance._\n"
    )
    lines.append(privacy_note)
    lines.append("\n## Market coverage by category\n\n")
    by_category: dict[str, list[dict[str, Any]]] = {}
    for market in evidence.get("markets", []):
        by_category.setdefault(market["category"], []).append(market)
    coverage_rows = []
    for category, markets in sorted(by_category.items()):
        seconds = [m["seconds_to_close_s"] for m in markets if m["seconds_to_close_s"] is not None]
        coverage_rows.append(
            [
                category,
                len(markets),
                sum(has_observed_price(m) for m in markets),
                sum(not has_observed_price(m) for m in markets),
                round(statistics.median(seconds), 1) if seconds else "—",
                min(seconds) if seconds else "—",
                max(seconds) if seconds else "—",
            ]
        )
    lines.append(_table(["Category (heuristic)", "Markets", "Nonzero price", "Zero/unpriced", "Median sec to close", "Min sec", "Max sec"], coverage_rows))

    lines.append("\n## Price USD and time in seconds — captured markets\n\n")
    markets = evidence.get("markets", [])
    detail_limit = 500
    detail = markets[:detail_limit]
    market_rows = [
        [
            m["ticker"],
            m["category"],
            m.get("title"),
            _price(m.get("yes_bid_usd")),
            _price(m.get("yes_ask_usd")),
            _price(m.get("yes_mid_usd")),
            _price(m.get("last_price_usd")),
            m["captured_at_epoch_s"],
            m.get("seconds_to_close_s"),
            m.get("open_interest"),
        ]
        for m in detail
    ]
    lines.append(
        _table(
            ["Ticker", "Category", "Title", "Yes bid $", "Yes ask $", "Mid $", "Last $", "Captured epoch s", "Seconds to close", "OI"],
            market_rows,
        )
    )
    if len(markets) > detail_limit:
        lines.append(f"\n_Showing {detail_limit} of {len(markets)} markets; the content-addressed JSON snapshot contains the complete captured list._\n")
    if not markets:
        lines.append("_No market rows captured. See the error table below; no prices are inferred._\n")

    lines.append("\n## Historical trades — existing records only\n\n")
    if not historical.get("available"):
        lines.append("_No historical database was supplied or it could not be opened read-only. No trade performance is inferred._\n")
    else:
        trades = historical.get("trades", [])
        realized = [t for t in trades if t.get("roi") is not None]
        total_pnl = sum(float(t.get("pnl_usd") or 0) for t in realized)
        total_cost = sum(float(t.get("cost_basis_usd") or 0) for t in realized)
        lines.append(
            _table(
                ["Metric", "Value"],
                [
                    ["Database (read-only)", historical.get("database_label")],
                    ["Trade rows", len(trades)],
                    ["Realized rows", len(realized)],
                    ["Realized PnL $", round(total_pnl, 4)],
                    ["Cost basis $", round(total_cost, 4)],
                    ["ROI on cost", f"{total_pnl / total_cost:.2%}" if total_cost else "—"],
                    ["Synthetic game sources", historical.get("source_counts", {}).get("games", {})],
                ],
            )
        )
        if any("seed" in str(source).lower() or "synthetic" in str(source).lower() for source in historical.get("source_counts", {}).get("games", {})):
            lines.append("\n> **Flagged:** the historical database contains synthetic game source labels. Its rows are not verified live performance.\n")
        lines.append("\n### Every recorded trade and its reasoning\n\n")
        trade_rows = [
            [
                t["id"], t["ticker"], t["side"], t["strategy_id"], t["status"], t["outcome"],
                _price(t.get("entry_price_usd")), t.get("units"), t.get("pnl_usd"), _pct(t.get("roi")),
                t.get("entry_reason"), t.get("exit_reason"), t.get("placed_at_utc"), t.get("source"),
            ]
            for t in trades
        ]
        lines.append(_table(["#", "Ticker", "Side", "Strategy", "Status", "Outcome", "Entry $", "Units", "PnL $", "ROI", "Entry reasoning", "Exit reasoning", "Placed UTC", "Source"], trade_rows))
        if not trades:
            lines.append("_No trades are present. Empty rankings are intentional; no synthetic bet is presented as a verified demo fill._\n")

    lines.append("\n## Best performing trades and event types\n\n")
    lines.append("_Aggregate ROI is PnL divided by realized cost basis. Mean/median per-trade ROI are unweighted and can differ; Wilson intervals describe win-rate uncertainty only. The n>=5 flag is descriptive, not proof of predictive edge or out-of-sample performance. These are descriptive historical rows, not verified demo performance; the separate provenance/backtest audit is [Issue #64](" + AUDIT_ISSUE_URL + ")._\n\n")
    lines.append("### Ranked realized trades (ROI; small samples are provisional)\n\n")
    lines.append(_table(["#", "Ticker", "Strategy", "PnL $", "ROI", "Outcome"], [[t["id"], t["ticker"], t["strategy_id"], t["pnl_usd"], _pct(t["roi"]), t["outcome"]] for t in historical.get("ranked_trades", [])]))
    lines.append("\n### Event-type ranking\n\n")
    lines.append(_table(
        ["Event type", "Rows", "Realized", "Wins", "Win rate", "95% CI", "Mean ROI/trade", "Median ROI/trade", "ROI SE", "PnL $", "ROI", "Reliable (n>=5)"],
        [[
            r["category"], r["n"], r["realized"], r["wins"], _pct(r["win_rate"]),
            _interval(r.get("win_rate_ci_95")), _pct(r.get("mean_roi_per_trade")),
            _pct(r.get("median_roi_per_trade")), _pct(r.get("roi_standard_error")),
            round(r["pnl_usd"], 4), _pct(r["roi"]), r["reliable"],
        ] for r in historical.get("event_type_ranking", [])],
    ))
    lines.append("\n### Strategy ranking\n\n")
    lines.append(_table(
        ["Strategy", "Rows", "Realized", "Win rate", "95% CI", "Mean ROI/trade", "Median ROI/trade", "ROI SE", "PnL $", "ROI", "Reliable"],
        [[
            r["strategy_id"], r["n"], r["realized"], _pct(r["win_rate"]),
            _interval(r.get("win_rate_ci_95")), _pct(r.get("mean_roi_per_trade")),
            _pct(r.get("median_roi_per_trade")), _pct(r.get("roi_standard_error")),
            round(r["pnl_usd"], 4), _pct(r["roi"]), r["reliable"],
        ] for r in historical.get("strategy_ranking", [])],
    ))

    lines.append("\n## Validation-gate record and 1-unit confidence staking\n\n")
    lines.append("The existing implementation describes ten gates per signal, at least 75% passed (>=75%, normally 8/10), with PROVENANCE and RISK_LIMITS hard gates. **Flagged semantics:** the standing request wording is 'up to 75%', which differs from that existing >=75% behavior. This read-only pack preserves the implementation and does not create a new signal, relax a gate, or resolve the policy discrepancy; the integration/safety owners must decide it. Historical gate rows are rendered below for review; they are not re-evaluated or promoted. Historical rows may include frozen v1 strategy IDs and unit ladders; those values are audit history, not authorization for a new trade.\n\n")
    gate_audit = historical.get("gate_audit") or {}
    if historical.get("available") and gate_audit:
        lines.append("\n### Historical gate audit (aggregate; decisions preserved)\n\n")
        lines.append(_table(
            ["Audit metric", "Value"],
            [
                ["Signal rows", gate_audit.get("signal_rows", 0)],
                ["Rows with exactly 10 gates", gate_audit.get("ten_gate_rows", 0)],
                ["Signals with a hard-gate failure", gate_audit.get("signals_with_hard_gate_failure", 0)],
                ["Observed pass fraction >=75%", gate_audit.get("observed_threshold_met", 0)],
                ["Observed >=75% but decision=REJECT", gate_audit.get("observed_threshold_met_but_rejected", 0)],
                ["Observed >=75% with hard-gate failure", gate_audit.get("observed_threshold_met_with_hard_failure", 0)],
                ["PROVENANCE failures", gate_audit.get("hard_gate_failure_counts", {}).get("PROVENANCE", 0)],
                ["RISK_LIMITS failures", gate_audit.get("hard_gate_failure_counts", {}).get("RISK_LIMITS", 0)],
                ["Decision counts", gate_audit.get("decision_counts", {})],
                ["All gate failure counts", gate_audit.get("gate_failure_counts", {})],
            ],
        ))
        lines.append("_The 75% column is an observation of existing rows, not a new trade threshold or authorization. Hard-gate status is evaluated from PROVENANCE and RISK_LIMITS in the canonical historical validator; verify strategy-specific provenance before reuse._\n")
    signal_rows = [
        [
            s["id"], s["ticker"], s["strategy_id"], s["decision"],
            f"{s['passed_gates']}/{s['gate_count']}", s.get("pass_fraction"), s.get("hard_ok"),
            ", ".join(s["failed_gates"]) or "none", s["decision_reason"],
        ]
        for s in historical.get("signals", [])[:100]
    ]
    lines.append(_table(["Signal", "Ticker", "Strategy", "Decision", "Gates passed", "Pass fraction", "Hard gates OK", "Failed gates", "Reason"], signal_rows))
    if not historical.get("signals"):
        lines.append("_No historical signals supplied. No new gate evaluation was performed in read-only mode._\n")
    lines.append("\n**1 unit = 1% of demo bankroll.** Existing canonical tiers are High 1.0u, Medium 0.5u, Low 0.25u, and 0u when EV is non-positive; disagreement and after-fee EV determine the tier. This capture places **0 contracts and 0 units** because it has no model probabilities, verified official sports provenance, or order authorization. Fractional Kelly is never allowed to exceed the one-unit cap.\n")

    lines.append("\n## Repeated targeted REST tick sample (observational)\n\n")
    tick_rows = analyze_price_ticks(evidence.get("price_ticks") or [])
    if tick_rows:
        lines.append(_table(["Ticker", "n", "r(seconds,price)", "Slope USD/hour", "First price $", "Last price $", "First sec", "Last sec", "Reliable (n>=10)"], [[p["ticker"], p["n"], p["correlation_seconds_to_close_vs_price"], p["slope_usd_per_hour"], p["first_price_usd"], p["last_price_usd"], p["first_seconds_to_close_s"], p["last_seconds_to_close_s"], p.get("reliable", False)] for p in tick_rows]))
        lines.append("_This is a small targeted REST sample, not a persistent stream or proof of causation. Zero/unpriced rows are excluded from the price series._\n")
    else:
        lines.append("_No repeated targeted tick sample was collected. A single snapshot cannot estimate a time-price slope._\n")

    review = evidence.get("live_price_jump_review")
    if not review and evidence.get("price_ticks"):
        review = analyze_live_price_jumps(evidence["price_ticks"])
    lines.append("\n### Live price-jump review (at least $0.10; descriptive only)\n\n")
    if review:
        summary = review.get("summary") or {}
        lines.append(_table(
            ["Metric", "Value"],
            [
                ["Scope", summary.get("scope", "LIVE_DEMO_DESCRIPTIVE_NOT_NEWS_OR_CAUSAL_EVIDENCE")],
                ["Tickers with rows / series with prices", [
                    summary.get("tickers_with_rows", 0), summary.get("series_with_prices", 0),
                ]],
                ["Series with any price change", summary.get("series_with_price_change", 0)],
                ["Series with a threshold jump", summary.get("series_with_threshold_jump", 0)],
                ["Threshold jump events", summary.get("threshold_jump_events", 0)],
                ["Maximum absolute consecutive jump $", summary.get("max_abs_jump_usd", 0)],
                ["Duplicate timestamp rows excluded", summary.get("duplicate_timestamp_rows_excluded", 0)],
            ],
        ))
        series_rows = sorted(
            review.get("series") or [],
            key=lambda row: (-float(row.get("max_abs_jump_usd") or 0), str(row.get("ticker"))),
        )
        lines.append(_table(
            ["Ticker", "Points", "Max abs jump $", "Threshold jumps", "First $", "Last $", "Span s"],
            [[
                row.get("ticker"), row.get("points"), row.get("max_abs_jump_usd"),
                row.get("threshold_jump_count"), row.get("first_price_usd"),
                row.get("last_price_usd"), row.get("observation_span_s"),
            ] for row in series_rows[:_LIVE_JUMP_REPORT_SERIES_LIMIT]],
        ))
        if summary.get("report_series_omitted"):
            lines.append(f"_Showing {_LIVE_JUMP_REPORT_SERIES_LIMIT} of {len(series_rows)} priced series; {summary['report_series_omitted']} additional series are retained in JSON._\n")
        events = review.get("jump_events") or []
        lines.append("\n#### Timestamped threshold jump events\n\n")
        lines.append(_table(
            ["Ticker", "From $", "To $", "Delta $", "Abs $", "From capture", "To capture", "From UTC", "To UTC", "From sec", "To sec"],
            [[
                event.get("ticker"), event.get("from_price_usd"), event.get("to_price_usd"),
                event.get("delta_usd"), event.get("abs_delta_usd"), event.get("from_capture"),
                event.get("to_capture"), event.get("from_captured_at_utc"), event.get("to_captured_at_utc"),
                event.get("from_seconds_to_close_s"), event.get("to_seconds_to_close_s"),
            ] for event in events[:_LIVE_JUMP_REPORT_EVENT_LIMIT]],
        ))
        if not events:
            lines.append("_No consecutive priced observation changed by at least $0.10 in this sample; this is not evidence that no market moved outside the captured rows._\n")
        if summary.get("report_event_omitted"):
            lines.append(f"_Showing {_LIVE_JUMP_REPORT_EVENT_LIMIT} of {len(events)} threshold events; {summary['report_event_omitted']} additional events are retained in JSON._\n")
        lines.append("_These are consecutive observations from a finite live DEMO REST sample. No news, forecast revision, actual weather, resolution, or other causal attribution is made; official sources and a larger out-of-sample sample are required._\n")
    else:
        lines.append("_No repeated live tick review is available. A single snapshot cannot establish price jumps or their causes._\n")

    lines.append("\n## Time-price research (observational)\n\n")
    if evidence.get("price_ticks"):
        lines.append("The repeated targeted sample above supplements the historical DB view. The table below uses only `source='kalshi_demo'` database ticks, requires at least three unique timestamps and two distinct seconds-to-close values per ticker, and reports Pearson correlations plus slope in USD/hour. Synthetic ticks are excluded.\n\n")
    else:
        lines.append("The current capture supplies seconds-to-close for each market but only one timestamp per market. It therefore cannot estimate a time-price slope or claim causation. If a read-only historical DB was supplied, the table below uses only `source='kalshi_demo'` ticks, requires at least three unique timestamps and two distinct seconds-to-close values per ticker, and reports Pearson correlations plus slope in USD/hour. Synthetic ticks are excluded.\n\n")
    price_time_summary = historical.get("price_time_summary") or {}
    if historical.get("available") and price_time_summary:
        lines.append("### Time-price coverage and quality\n\n")
        lines.append(_table(
            ["Metric", "Value"],
            [
                ["Demo tick rows", price_time_summary.get("tick_rows", 0)],
                ["Structurally eligible series (not inference-ready)", price_time_summary.get("eligible_series", 0)],
                ["Inference-ready series with verified provenance", price_time_summary.get("inference_ready_series", 0)],
                ["Reliable series (n>=10 and positive span)", price_time_summary.get("reliable_series", 0)],
                ["Displayed series", price_time_summary.get("displayed_series", 0)],
                ["Eligible series omitted by display cap", price_time_summary.get("omitted_series", 0)],
                ["Point-count distribution", price_time_summary.get("point_count_distribution", {})],
                ["Median r(seconds-to-close, price)", price_time_summary.get("median_seconds_to_close_correlation")],
                ["Median r(observation time, price)", price_time_summary.get("median_observation_time_correlation")],
                ["Defined / undefined correlation series", [
                    price_time_summary.get("defined_correlation_series", 0),
                    price_time_summary.get("undefined_correlation_series", 0),
                ]],
                ["Constant-price series", price_time_summary.get("constant_price_series", 0)],
                ["Positive / negative / zero r(seconds, price)", [
                    price_time_summary.get("positive_seconds_correlation_series", 0),
                    price_time_summary.get("negative_seconds_correlation_series", 0),
                    price_time_summary.get("zero_seconds_correlation_series", 0),
                ]],
                ["Series with first/last price change", price_time_summary.get("series_with_first_last_price_change", 0)],
                ["Median observation span (s)", price_time_summary.get("median_observation_span_s")],
                ["Duplicate timestamps excluded", price_time_summary.get("duplicate_timestamps_excluded", 0)],
                ["Negative seconds-to-close rows excluded", price_time_summary.get("excluded_negative_seconds", 0)],
                ["Invalid rows excluded", price_time_summary.get("excluded_invalid_rows", 0)],
            ],
        ))
        lines.append("_Display is reliable-first, then absolute seconds-to-close correlation, capped at 25. Omissions are counted; the displayed rows are not a representative sample or an out-of-sample test._\n")
        lines.append("> **Provenance boundary:** structural eligibility and a `kalshi_demo` source label are not verified live provenance. The separate [#64 audit](" + AUDIT_ISSUE_URL + ") reports wide/locked/invalid tick exclusions and zero inference-ready series; these descriptive calculations must not be used as trading evidence until that audit is reconciled.\n\n")
    lines.append(_table(
        ["Ticker", "n", "r(seconds,price)", "r(timestamp,price)", "Span s", "Slope USD/hour", "First price $", "Last price $", "Range $", "First sec", "Last sec", "Reliable"],
        [[
            p["ticker"], p["n"], p.get("correlation_seconds_to_close_vs_price"),
            p.get("correlation_observation_time_vs_price"), p.get("observation_span_s"),
            p.get("slope_usd_per_hour"), p.get("first_price_usd"), p.get("last_price_usd"),
            p.get("price_range_usd"), p.get("first_seconds_to_close_s"), p.get("last_seconds_to_close_s"), p.get("reliable", False),
        ] for p in historical.get("price_time", [])],
    ))
    lines.append("_Three-point correlations are displayed only to expose data-quality questions; they are not reliable trading evidence. Require at least 10 unique timestamped points, a positive observation span, and out-of-sample validation before strategy use._\n")
    correlations = historical.get("correlations", {})
    lines.append("\n### Aligned trade correlations\n\n")
    lines.append(_table(["Analysis", "n", "Pearson r", "Alignment"], [["Predicted EV vs realized PnL/contract", correlations.get("predicted_ev_vs_realized_pnl_per_contract", {}).get("n", 0), correlations.get("predicted_ev_vs_realized_pnl_per_contract", {}).get("pearson"), "signal_id"]]))
    lines.append("_Correlations are descriptive, not causal; n<3 or zero variance yields no coefficient._\n")

    weather = [m for m in markets if m["category"] == "Weather"]
    lines.append("\n## Weather-market watchlist\n\n")
    lines.append(_table(["Ticker", "Title", "Mid $", "Last $", "Seconds to close"], [[m["ticker"], m.get("title"), _price(m.get("yes_mid_usd")), _price(m.get("last_price_usd")), m.get("seconds_to_close_s")] for m in weather]))
    lines.append("_No forecast revision or actual-weather series was collected by this pack. Forecast revisions, actual conditions, and news attribution remain required before a weather trading conclusion._\n")

    lines.append("\n## Questions to answer to significantly increase performance\n\n")
    for index, question in enumerate(_question_list(historical), 1):
        lines.append(f"{index}. {question}\n")

    lines.append("\n## Errors and Flagged for Review\n\n")
    lines.append(_table(["Area", "Type", "HTTP", "Sanitized message"], [[e.get("area"), e.get("error_type"), e.get("status"), e.get("message")] for e in evidence.get("errors", [])]))
    lines.append("\n- Live verification requires the Actions artifact/result; sandbox network restrictions are not evidence that Kalshi itself failed.\n- A single snapshot is not a 24/7 tracker and does not establish news causation.\n- Market category/league labels are heuristics until checked against official series metadata.\n- Historical synthetic rows, if present, are flagged and never used as verified performance.\n- See the sibling `RESEARCH_LIMITATIONS` artifact and GitHub Issue #86 for manual review and integration handoff.\n")
    return "".join(lines)


def render_limitations(evidence: dict[str, Any], historical: dict[str, Any] | None = None) -> str:
    evidence = public_evidence(evidence)
    historical = sanitize_payload(
        historical or {"available": False}, truncate_lists=False, truncate_strings=False
    )
    lines = [
        "# RESEARCH LIMITATIONS & FLAGGED FOR REVIEW — arena/9d216590\n\n",
        "_Manual review is required for the items below. They do not authorize orders or suppress other research._\n\n",
        "## Connected-tool and environment limitations\n\n",
        _table(
            ["Limitation", "Impact", "Workaround / status"],
            [
                ["Sandbox outbound allowlist", "Kalshi and official sports hosts may be unreachable locally", "Run the isolated Actions workflow; never claim local live verification without its result"],
                ["GitHub Actions secrets", "Authenticated demo balance/positions may be unavailable", "Secrets presence is checked without printing values; missing secrets produce a labelled mock capture"],
                ["Account-state publication", "Raw demo balances, positions, and orders can expose prior account state", "Public artifacts contain returned-row counts only; raw payloads are withheld and legacy raw copies are removed from the current branch"],
                ["Price-field coverage", "A present zero quote is not a nonzero market price", "Coverage separately reports nonzero-price and zero/unpriced market counts"],
                ["Gate threshold semantics", "Request wording 'up to 75%' differs from the existing >=75% (8/10) implementation", "Preserved and flagged for integration/safety review; no gate policy was changed by this pack"],
                ["WebSocket / 24/7 tracking", "This pack is a finite REST capture, not a persistent stream", "Persistent tracker ownership remains with Issue #83/#39; the finite repeated REST sample is observational only"],
                ["Pagination and rate limits", "The captured universe can be incomplete", "Record pages, truncation, repeated cursors, and errors; narrow by verified series rather than guessing"],
                ["Time-price sample coverage", "Eligible series can have constant prices, undefined correlations, or be omitted by the bounded display", "Report eligible/defined/undefined/reliable/omitted counts; require at least 10 unique timestamped points and out-of-sample validation before strategy use"],
                ["Targeted series provenance", "Weather/crypto candidates may be stale or return zero rows", "The snapshot records read-only DB discovery versus explicit CLI input; verify current Kalshi series metadata before interpretation"],
                ["Official sports provenance", "No official schedule/stats/injury verification is performed by this pack", "PROVENANCE remains false for new signals; no order authorization"],
                ["Historical DB provenance", "Seed/synthetic rows and unverified demo labels can contaminate performance interpretation", f"SQLite mode=ro; descriptive rows are not verified performance; reconcile with [Issue #64]({AUDIT_ISSUE_URL}); inference_ready_series=0 in this pack"],
                ["ROI ranking uncertainty", "Small settled samples and multiple event/strategy comparisons can make ROI leaders look better than they are", "Report Wilson win-rate intervals and per-trade ROI dispersion; n>=5 is descriptive only and out-of-sample validation remains required"],
                ["Short-sample time-price analysis", "A few REST captures cannot establish a reliable causal or lagged relationship", "Retain capture metadata and collect a longer timestamped series plus news evidence before drawing conclusions"],
                ["Shared-output coordination", "Another agent owns canonical integration and the general audit", "Only branch-local files are written; handoff through Issue #86 and Issue #64/#5"],
            ],
        ),
        "\n## Capture errors requiring review\n\n",
        _table(["Area", "Type", "HTTP", "Message"], [[e.get("area"), e.get("error_type"), e.get("status"), e.get("message")] for e in evidence.get("errors", [])]),
        "\n## Manual review checklist\n\n",
        "- [ ] Confirm the Actions run used the intended current branch and demo secrets.\n- [ ] Confirm no POST/order/cancel request appears in the capture evidence.\n- [ ] Verify any live market ticker against Kalshi's current official series metadata.\n- [ ] Verify official sports results and provenance before any future execution.\n- [ ] Reconcile this branch-local report with the integration agent's canonical report.\n- [ ] Review synthetic/source labels before using any historical ROI.\n",
        "\n## Integration handoff\n\n",
        f"Issue: {ISSUE_URL}. No shared data, dashboard, registry, or canonical source file was modified by this pack.\n",
    ]
    if historical.get("error"):
        lines.append("\n## Historical read error\n\n" + _table(["Type", "Message"], [[historical["error"].get("error_type"), historical["error"].get("message")]]))
    return "".join(lines)


def write_artifacts(
    evidence: dict[str, Any],
    historical: dict[str, Any] | None,
    output_dir: str | Path,
) -> dict[str, str]:
    """Write content-addressed, Windows-safe JSON/Markdown/manifest artifacts."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    publication_input = dict(evidence)
    if historical and historical.get("available"):
        # Make the artifact self-contained through the same publication allowlist.
        publication_input["historical_view"] = historical
    snapshot_evidence = public_evidence(publication_input)
    snapshot_bytes = (json.dumps(snapshot_evidence, indent=2, sort_keys=True, default=str) + "\n").encode()
    snapshot_name = unique_filename("read_only_demo_snapshot", snapshot_bytes, "json")
    (out / snapshot_name).write_bytes(snapshot_bytes)

    report_text = render_report(evidence, historical)
    report_name = unique_filename("TRADE_ANALYSIS_AND_STRATEGY_RESEARCH", report_text.encode(), "md")
    (out / report_name).write_text(report_text, encoding="utf-8")

    limitations_text = render_limitations(evidence, historical)
    limitations_name = unique_filename("RESEARCH_LIMITATIONS", limitations_text.encode(), "md")
    (out / limitations_name).write_text(limitations_text, encoding="utf-8")

    manifest = {
        "schema_version": 1,
        "session_id": SESSION_ID,
        "issue_url": ISSUE_URL,
        "created_utc": utc_iso(time.time()),
        "mode": evidence["mode"],
        "orders_placed": 0,
        "shared_outputs_modified": False,
        "artifacts": {
            "snapshot": snapshot_name,
            "trade_analysis": report_name,
            "limitations": limitations_name,
        },
        "sha256": {
            snapshot_name: hashlib.sha256(snapshot_bytes).hexdigest(),
            report_name: hashlib.sha256(report_text.encode()).hexdigest(),
            limitations_name: hashlib.sha256(limitations_text.encode()).hexdigest(),
        },
    }
    manifest_bytes = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    manifest_name = unique_filename("research_manifest", manifest_bytes, "json")
    (out / manifest_name).write_bytes(manifest_bytes)
    return {
        "snapshot": str(out / snapshot_name),
        "trade_analysis": str(out / report_name),
        "limitations": str(out / limitations_name),
        "manifest": str(out / manifest_name),
    }


_ARTIFACT_RAW_MARKERS = (
    "-----BEGIN PRIVATE KEY-----",
    "KALSHI-ACCESS-KEY",
    "KALSHI-ACCESS-SIGNATURE",
    "KALSHI-ACCESS-TIMESTAMP",
    "subaccount_number",
    "account_id",
    "order_id",
    "client_order_id",
    "balance_dollars",
    "portfolio_value_dollars",
    "event_positions",
    "market_positions",
)

# Publication accepts only the flat, content-addressed layout emitted by
# write_artifacts.  This prevents an unrelated or nested file from being
# smuggled into an evidence upload while the verifier is checking hashes.
_GENERATED_ARTIFACT_NAME = re.compile(
    r"^(?:(?:read_only_demo_snapshot|research_manifest)__sh-[0-9a-f]{16}\.json|"
    r"(?:TRADE_ANALYSIS_AND_STRATEGY_RESEARCH|RESEARCH_LIMITATIONS)"
    r"__sh-[0-9a-f]{16}\.md)$"
)
_CONTENT_ADDRESS = re.compile(r"__sh-([0-9a-f]{16})\.[^.]+$")
_MAX_ARTIFACT_BYTES = 16 * 1024 * 1024


def _reject_duplicate_json_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Build a JSON object without silently accepting duplicate keys."""
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON object key")
        result[key] = value
    return result


def _reject_nonfinite_json(value: str) -> None:
    raise ValueError(f"non-finite JSON number: {value}")


def _safe_artifact_name(name: Any) -> bool:
    """Return whether a manifest reference is one safe, flat filename."""
    if not isinstance(name, str) or name in {"", ".", ".."} or Path(name).name != name:
        return False
    try:
        validate_windows_safe(name)
    except (TypeError, ValueError):
        return False
    return True


def _scan_artifact_json(value: Any, file_name: str, findings: list[dict[str, str]]) -> None:
    """Record privacy findings without copying keys or values into output."""
    if isinstance(value, dict):
        for key, item in value.items():
            key_text = str(key)
            safe_received_balance = (
                key_text == "balance"
                and isinstance(item, dict)
                and set(item) == {"received"}
                and isinstance(item.get("received"), bool)
            )
            safe_balance_metadata = (
                key_text == "balance_payload_received" and isinstance(item, bool)
            )
            if key_text != "key_type" and not safe_received_balance and not safe_balance_metadata and (
                not _SAFE_PAYLOAD_KEY.fullmatch(key_text)
                or _FORBIDDEN_PAYLOAD_KEY.search(key_text)
            ):
                findings.append({"file": file_name, "kind": "forbidden_key"})
            _scan_artifact_json(item, file_name, findings)
    elif isinstance(value, list):
        for item in value:
            _scan_artifact_json(item, file_name, findings)
    elif isinstance(value, str):
        for marker in _ARTIFACT_RAW_MARKERS:
            if marker in value:
                findings.append({"file": file_name, "kind": "raw_marker", "marker": marker})
                break


def verify_artifact_directory(output_dir: str | Path) -> dict[str, Any]:
    """Fail-closed, read-only publication audit for a generated artifact set.

    The verifier deliberately accepts only the flat, content-addressed layout
    produced by :func:`write_artifacts`.  It checks privacy markers, write
    invariants, JSON structure, manifest linkage, and every SHA-256 reference.
    Findings contain no artifact values; malformed or unknown files are not
    silently ignored.
    """
    out = Path(output_dir)
    findings: list[dict[str, str]] = []
    if out.is_symlink() or not out.is_dir():
        kind = "unsafe_output_directory" if out.is_symlink() else "missing_directory"
        return {
            "ok": False, "files_scanned": 0, "json_files_scanned": 0,
            "manifests_checked": 0, "snapshots_checked": 0,
            "finding_count": 1,
            "findings": [{"file": "<artifact-directory>", "kind": kind}],
        }

    files: list[Path] = []

    def walk_error(exc: OSError) -> None:
        findings.append({"file": "<artifact-directory>", "kind": "unreadable_directory"})

    for root, dir_names, file_names in os.walk(
        out, topdown=True, followlinks=False, onerror=walk_error
    ):
        root_path = Path(root)
        for dirname in list(dir_names):
            candidate = root_path / dirname
            if candidate.is_symlink():
                findings.append({"file": "<nested-directory>", "kind": "symlink"})
                dir_names.remove(dirname)
        for filename in file_names:
            candidate = root_path / filename
            if candidate.is_symlink():
                findings.append({"file": "<artifact-file>", "kind": "symlink"})
                continue
            if not candidate.is_file():
                findings.append({"file": "<artifact-file>", "kind": "not_regular_file"})
                continue
            files.append(candidate)
    # Parse manifests after all referenced artifacts have been hashed; do not
    # rely on lexicographic ordering between different artifact prefixes.
    files.sort(key=lambda path: (
        path.name.startswith("research_manifest__"),
        path.relative_to(out).as_posix(),
    ))
    if not files:
        findings.append({"file": "<artifact-directory>", "kind": "empty_directory"})

    file_hashes: dict[str, str] = {}
    json_count = 0
    manifest_count = 0
    snapshot_count = 0
    snapshot_names: set[str] = set()
    artifact_names: set[str] = set()
    referenced_artifacts: set[str] = set()
    manifest_snapshots: set[str] = set()
    casefolded_names: dict[str, str] = {}

    for path in files:
        relative = path.relative_to(out).as_posix()
        # Generated evidence is intentionally flat.  Do not read an unknown
        # path whose name itself could contain sensitive information.
        if relative != path.name:
            findings.append({"file": "<nested-artifact>", "kind": "nested_artifact"})
            continue
        if not _safe_artifact_name(path.name):
            findings.append({"file": "<unsafe-artifact>", "kind": "unsafe_artifact_path"})
            continue
        if not _GENERATED_ARTIFACT_NAME.fullmatch(path.name):
            findings.append({"file": "<unexpected-artifact>", "kind": "unexpected_artifact_file"})
            continue
        folded = relative.casefold()
        if folded in casefolded_names:
            findings.append({"file": relative, "kind": "windows_case_collision"})
        else:
            casefolded_names[folded] = relative

        is_snapshot = path.name.startswith("read_only_demo_snapshot__")
        is_manifest = path.name.startswith("research_manifest__")
        if is_snapshot:
            snapshot_count += 1
            snapshot_names.add(relative)
            artifact_names.add(relative)
        elif is_manifest:
            manifest_count += 1
        else:
            artifact_names.add(relative)

        try:
            if path.stat().st_size > _MAX_ARTIFACT_BYTES:
                findings.append({"file": relative, "kind": "artifact_too_large"})
                continue
            data = path.read_bytes()
            text = data.decode("utf-8")
        except (OSError, UnicodeDecodeError):
            findings.append({"file": relative, "kind": "unreadable_or_non_utf8"})
            continue
        digest = hashlib.sha256(data).hexdigest()
        file_hashes[relative] = digest
        address = _CONTENT_ADDRESS.search(path.name)
        if address is None or digest[:16] != address.group(1):
            findings.append({"file": relative, "kind": "content_address_mismatch"})
        for marker in _ARTIFACT_RAW_MARKERS:
            if marker in text:
                findings.append({"file": relative, "kind": "raw_marker", "marker": marker})
                break
        if path.suffix.lower() != ".json":
            continue
        json_count += 1
        try:
            payload = json.loads(
                text,
                object_pairs_hook=_reject_duplicate_json_keys,
                parse_constant=_reject_nonfinite_json,
            )
        except (TypeError, ValueError, RecursionError):
            findings.append({"file": relative, "kind": "invalid_json"})
            continue
        try:
            _scan_artifact_json(payload, relative, findings)
        except RecursionError:
            findings.append({"file": relative, "kind": "invalid_json_nesting"})
            continue

        if is_snapshot:
            if not isinstance(payload, dict):
                findings.append({"file": relative, "kind": "invalid_snapshot"})
                continue
            orders = payload.get("orders_placed")
            if isinstance(orders, bool) or orders != 0:
                findings.append({"file": relative, "kind": "nonzero_orders"})
            if payload.get("write_methods_attempted") != []:
                findings.append({"file": relative, "kind": "write_attempts"})
            portfolio = payload.get("portfolio")
            if not isinstance(portfolio, dict):
                findings.append({"file": relative, "kind": "invalid_portfolio_summary"})
            else:
                session_orders = portfolio.get("session_orders_placed")
                if isinstance(session_orders, bool) or session_orders != 0:
                    findings.append({"file": relative, "kind": "nonzero_orders"})
                if portfolio.get("raw_account_state_published") is not False:
                    findings.append({"file": relative, "kind": "account_state_claim"})
                if portfolio.get("session_trade_attribution") is not False:
                    findings.append({"file": relative, "kind": "trade_attribution_claim"})
            continue

        if not is_manifest:
            continue
        if not isinstance(payload, dict):
            findings.append({"file": relative, "kind": "invalid_manifest"})
            continue
        orders = payload.get("orders_placed")
        if isinstance(orders, bool) or orders != 0:
            findings.append({"file": relative, "kind": "nonzero_orders"})
        if payload.get("shared_outputs_modified") is not False:
            findings.append({"file": relative, "kind": "shared_output_claim"})
        if payload.get("schema_version") != 1:
            findings.append({"file": relative, "kind": "invalid_manifest_schema"})
        if payload.get("session_id") != SESSION_ID or payload.get("issue_url") != ISSUE_URL:
            findings.append({"file": relative, "kind": "wrong_manifest_owner"})
        if payload.get("mode") not in {"mock", "live_demo"}:
            findings.append({"file": relative, "kind": "invalid_manifest_mode"})

        artifacts = payload.get("artifacts")
        expected_hashes = payload.get("sha256")
        if not isinstance(artifacts, dict) or set(artifacts) != {
            "snapshot", "trade_analysis", "limitations"
        }:
            findings.append({"file": relative, "kind": "invalid_manifest_links"})
            artifacts = artifacts if isinstance(artifacts, dict) else {}
        if not isinstance(expected_hashes, dict) or not expected_hashes:
            findings.append({"file": relative, "kind": "missing_manifest_hashes"})
            expected_hashes = {}

        manifest_names: list[str] = []
        role_prefixes = {
            "snapshot": "read_only_demo_snapshot__",
            "trade_analysis": "TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__",
            "limitations": "RESEARCH_LIMITATIONS__",
        }
        for role, name in artifacts.items():
            if role not in role_prefixes or not _safe_artifact_name(name):
                findings.append({"file": relative, "kind": "unsafe_manifest_path"})
                continue
            manifest_names.append(name)
            referenced_artifacts.add(name)
            if not name.startswith(role_prefixes[role]):
                findings.append({"file": relative, "kind": "invalid_manifest_link"})
            if role == "snapshot":
                manifest_snapshots.add(name)
        if len(manifest_names) != len(set(manifest_names)):
            findings.append({"file": relative, "kind": "duplicate_manifest_link"})
        if set(expected_hashes) != set(manifest_names):
            findings.append({"file": relative, "kind": "manifest_hash_linkage"})

        for name, expected in expected_hashes.items():
            if not _safe_artifact_name(name):
                findings.append({"file": relative, "kind": "unsafe_manifest_path"})
                continue
            if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
                findings.append({"file": relative, "kind": "invalid_manifest_hash"})
                continue
            if name not in file_hashes:
                findings.append({"file": relative, "kind": "missing_hashed_file"})
            elif file_hashes[name] != expected:
                findings.append({"file": relative, "kind": "hash_mismatch"})
        for name in manifest_names:
            if name not in expected_hashes:
                findings.append({"file": relative, "kind": "missing_manifest_hash"})

    if snapshot_count == 0:
        findings.append({"file": "<artifact-directory>", "kind": "no_snapshots"})
    if manifest_count == 0:
        findings.append({"file": "<artifact-directory>", "kind": "no_manifests"})
    for name in sorted(snapshot_names - manifest_snapshots):
        findings.append({"file": name, "kind": "unreferenced_snapshot"})
    for name in sorted((artifact_names - snapshot_names) - referenced_artifacts):
        findings.append({"file": name, "kind": "unreferenced_artifact"})

    # Keep output bounded even if a malicious artifact contains many findings.
    finding_count = len(findings)
    return {
        "ok": finding_count == 0,
        "files_scanned": len(files),
        "json_files_scanned": json_count,
        "manifests_checked": manifest_count,
        "snapshots_checked": snapshot_count,
        "finding_count": finding_count,
        "findings": findings[:100],
    }


def _mock_client() -> ReadOnlyDemoClient:
    markets = {m["ticker"]: m for m in MOCK_MARKETS}
    return ReadOnlyDemoClient(transport=MockKalshiTransport(markets=markets))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("live_demo", "mock"), default="mock")
    parser.add_argument("--output-dir", default="research/arena-9d216590/artifacts")
    parser.add_argument(
        "--verify-artifacts",
        action="store_true",
        help="read-only privacy, manifest, and write-invariant audit; no network or writes",
    )
    parser.add_argument("--db-path", help="optional existing SQLite DB; opened mode=ro")
    parser.add_argument(
        "--series-from-db",
        help="discover weather/crypto candidate series from an existing DB opened mode=ro",
    )
    parser.add_argument("--include-sports-series", action="store_true")
    parser.add_argument(
        "--series",
        action="append",
        default=[],
        help="additional exact Kalshi series ticker; repeat for targeted candidate captures",
    )
    parser.add_argument("--max-pages", type=int, default=3)
    parser.add_argument("--series-max-pages", type=int, default=2)
    parser.add_argument("--page-size", type=int, default=200)
    parser.add_argument("--targeted-only", action="store_true", help="use exact series only; never fetch the global listing")
    parser.add_argument("--targeted-series", help="comma-separated exact Kalshi series tickers for targeted-only mode")
    parser.add_argument("--repeat-captures", type=int, default=1, help="number of targeted REST captures; requires --targeted-only when >1")
    parser.add_argument("--repeat-delay-s", type=float, default=2.0, help="delay between repeated targeted captures")
    args = parser.parse_args(argv)
    if args.verify_artifacts:
        output_dir = Path(args.output_dir).expanduser()
        if not output_dir.is_absolute():
            output_dir = ROOT / output_dir
        result = verify_artifact_directory(output_dir)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result["ok"] else 2
    if min(args.max_pages, args.series_max_pages, args.page_size, args.repeat_captures) < 1:
        parser.error("page counts, capture count, and page size must be positive")
    if args.repeat_captures > 20:
        parser.error("repeat captures must be between 1 and 20")
    if not math.isfinite(args.repeat_delay_s) or not 0 <= args.repeat_delay_s <= 60:
        parser.error("repeat delay must be finite and between 0 and 60 seconds")
    if args.repeat_captures > 1 and not args.targeted_only:
        parser.error("repeated captures require --targeted-only")
    targeted_series = [item.strip() for item in (args.targeted_series or "").split(",") if item.strip()]
    if any(not _is_series_ticker(item) for item in [*args.series, *targeted_series]):
        parser.error("series tickers must contain only ASCII letters, digits, dot, underscore, or hyphen")
    if args.targeted_only:
        if args.mode != "live_demo":
            parser.error("--targeted-only requires --mode live_demo")
        if not targeted_series:
            parser.error("--targeted-only requires --targeted-series")
        if args.series_from_db:
            parser.error("--series-from-db cannot be combined with exact --targeted-only series")
        if args.include_sports_series:
            parser.error("--include-sports-series cannot be combined with exact --targeted-only series")
        if any(not _is_series_ticker(item) for item in targeted_series):
            parser.error("targeted series must contain only ASCII letters, digits, dot, underscore, or hyphen")
    elif targeted_series:
        parser.error("--targeted-series requires --targeted-only")

    captured_at = time.time()
    initial_errors: list[dict[str, Any]] = []
    client: ReadOnlyDemoClient | None = None
    if args.mode == "mock":
        client = _mock_client()
    else:
        key_id = os.environ.get("KALSHI_KEY_ID")
        private_key = os.environ.get("KALSHI_PRIVATE_KEY")
        try:
            if key_id and private_key:
                client = ReadOnlyDemoClient(key_id=key_id, private_key_pem=private_key)
            else:
                client = ReadOnlyDemoClient()
                initial_errors.append(
                    error_record("auth", "live credentials are incomplete; authenticated check will be skipped")
                )
        except Exception as exc:
            initial_errors.append(error_record("client-construction", exc))
            # Preserve meaningful public-market research even if key parsing
            # fails; the fallback has no signer and cannot authenticate.
            try:
                client = ReadOnlyDemoClient()
            except Exception as fallback_exc:
                initial_errors.append(error_record("client-fallback", fallback_exc))

    if args.targeted_only:
        extra_series = targeted_series + [item for item in args.series if item not in targeted_series]
    else:
        extra_series = list(args.series)
        if args.series_from_db:
            try:
                extra_series.extend(discover_targeted_series(args.series_from_db))
            except Exception as exc:
                initial_errors.append(error_record("series-discovery", exc))

    if client is None:
        evidence = base_evidence(args.mode, captured_at)
        evidence["errors"] = initial_errors
        evidence["targeted_series_candidates"] = extra_series
        evidence["targeted_series_source"] = (
            "explicit_cli" if args.targeted_only or extra_series else "none"
        )
        if not args.targeted_only:
            evidence["source_urls"] = [
                KALSHI_DEMO_BASE_URLS[0] + "/portfolio/balance",
                KALSHI_DEMO_BASE_URLS[0] + "/exchange/status",
                KALSHI_DEMO_BASE_URLS[0] + "/markets",
            ]
            if args.mode == "live_demo":
                evidence["source_urls"].extend(
                    [KALSHI_DEMO_BASE_URLS[0] + "/portfolio/positions", KALSHI_DEMO_BASE_URLS[0] + "/portfolio/orders"]
                )
    elif args.mode == "live_demo" and args.targeted_only and args.repeat_captures > 1:
        evidence = capture_repeated_ticks(
            client,
            targeted_series=extra_series,
            captures=args.repeat_captures,
            delay_s=args.repeat_delay_s,
            page_size=args.page_size,
            initial_errors=initial_errors,
        )
    else:
        evidence = capture_read_only(
            client,
            mode=args.mode,
            include_sports_series=args.include_sports_series,
            extra_series=extra_series,
            max_pages=args.max_pages,
            series_max_pages=args.series_max_pages,
            page_size=args.page_size,
            include_portfolio=args.mode == "live_demo" and not args.targeted_only,
            include_global=not args.targeted_only,
            captured_at=captured_at,
            initial_errors=initial_errors,
            series_source="read_only_db" if args.series_from_db else "explicit_cli",
        )
    historical = historical_summary(args.db_path) if args.db_path else {"available": False}
    output_dir = Path(args.output_dir)
    if not output_dir.is_absolute():
        output_dir = ROOT / output_dir
    paths = write_artifacts(evidence, historical, output_dir)
    print(json.dumps({"evidence": {k: evidence[k] for k in ("mode", "data_class", "captured_at_utc", "coverage", "orders_placed")}, "errors": len(evidence["errors"]), "artifacts": paths}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""GET-only Kalshi DEMO authentication/read capture for the isolated audit.

No method in this file can place, cancel, or modify an order.  The exact demo
read base is allowlisted, redirects are refused, and only selected response
fields are written.  Credentials are read from KALSHI_KEY_ID and
KALSHI_PRIVATE_KEY and are never included in the snapshot or logs.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import sqlite3
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlencode, urlsplit

SESSION_ID = "arena/25d88863-savehumanity"
PREFIX = "sh-25d88863"
ROOT = Path(__file__).resolve().parents[2]
READ_BASE = "https://external-api-read.demo.kalshi.co/trade-api/v2"
# The second host is also a documented Kalshi DEMO host.  GET-only enforcement
# remains in force even when it is explicitly selected.
DEMO_BASE_URLS = (
    READ_BASE,
    "https://external-api.demo.kalshi.co/trade-api/v2",
    "https://demo-api.kalshi.co/trade-api/v2",
)
RETRY_STATUSES = {429, 500, 502, 503, 504}
ORDER_FIELDS = (
    "order_id", "client_order_id", "ticker", "status", "outcome_side", "book_side",
    "side", "action", "yes_price_dollars", "no_price_dollars", "fill_count_fp",
    "remaining_count_fp", "initial_count_fp", "taker_fill_cost_dollars",
    "maker_fill_cost_dollars", "taker_fees_dollars", "maker_fees_dollars",
    "created_time", "last_update_time", "expiration_time",
)
MARKET_FIELDS = (
    "ticker", "event_ticker", "series_ticker", "title", "status", "result",
    "yes_bid_dollars", "yes_ask_dollars", "last_price_dollars", "close_time",
    "expected_expiration_time", "latest_expiration_time", "settlement_ts",
    "settlement_value_dollars", "open_interest_fp", "volume_fp",
)
POSITION_FIELDS = (
    "ticker", "event_ticker", "count", "count_fp", "side", "outcome_side",
    "book_side", "avg_price_dollars", "current_price_dollars", "realized_pnl_dollars",
)
SPORT_SERIES = ("KXNBAGAME", "KXNFLGAME", "KXNCAAMBGAME", "KXNCAAWBGAME", "KXNCAAFGAME")


class CaptureError(Exception):
    pass


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def validate_base_url(value: str) -> str:
    """Fail closed on production, lookalike hosts, credentials, and redirects."""
    if not isinstance(value, str) or not value.strip():
        raise CaptureError("empty Kalshi base URL")
    normalized = value.strip().rstrip("/")
    try:
        parsed = urlsplit(normalized)
        port = parsed.port
    except (TypeError, ValueError) as exc:
        raise CaptureError("invalid Kalshi base URL") from exc
    if normalized not in {x.rstrip("/") for x in DEMO_BASE_URLS}:
        raise CaptureError("refusing non-allowlisted Kalshi URL; DEMO only")
    if (
        parsed.scheme != "https"
        or parsed.hostname not in {
            "external-api-read.demo.kalshi.co", "external-api.demo.kalshi.co", "demo-api.kalshi.co"
        }
        or parsed.path.rstrip("/") != "/trade-api/v2"
        or parsed.query or parsed.fragment or parsed.username or parsed.password
        or port not in (None, 443)
    ):
        raise CaptureError("invalid Kalshi DEMO URL components")
    return normalized


def validate_get_path(base_url: str, path: str) -> str:
    """Only known read endpoints are accepted; order mutation paths are refused."""
    if not isinstance(path, str) or not path.startswith("/"):
        raise CaptureError("read path must be absolute")
    parsed = urlsplit(path)
    if parsed.scheme or parsed.netloc or parsed.fragment:
        raise CaptureError("read path must be local to the demo host")
    clean = parsed.path
    allowed_exact = {
        "/portfolio/balance", "/portfolio/orders", "/historical/orders",
        "/portfolio/positions", "/markets",
    }
    if clean not in allowed_exact and not re.fullmatch(r"/markets/[A-Za-z0-9_.-]+", clean):
        raise CaptureError(f"refusing non-read-only Kalshi path: {clean}")
    # A mutation endpoint can never become valid through query parameters.
    if "order" in clean.lower() and clean not in {"/portfolio/orders", "/historical/orders"}:
        raise CaptureError("refusing order mutation path")
    validate_base_url(base_url)
    return path


def normalize_pem(raw: str) -> str:
    value = (raw or "").strip().strip('"').strip("'")
    value = value.replace("\\r\\n", "\n").replace("\\n", "\n").replace("\r\n", "\n").replace("\r", "\n")
    match = re.search(r"-----BEGIN ([A-Z0-9 ]+)-----(.*?)-----END \1-----", value, re.S)
    if match:
        body = re.sub(r"[^A-Za-z0-9+/=]", "", match.group(2))
        lines = [body[i:i + 64] for i in range(0, len(body), 64)]
        return f"-----BEGIN {match.group(1)}-----\n" + "\n".join(lines) + f"\n-----END {match.group(1)}-----\n"
    body = re.sub(r"[^A-Za-z0-9+/=]", "", value)
    if not body:
        raise CaptureError("private key secret is empty")
    lines = [body[i:i + 64] for i in range(0, len(body), 64)]
    return "-----BEGIN PRIVATE KEY-----\n" + "\n".join(lines) + "\n-----END PRIVATE KEY-----\n"


def load_signer(private_key_pem: str) -> Callable[[bytes], str]:
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec, ed25519, padding, rsa
    key = serialization.load_pem_private_key(normalize_pem(private_key_pem).encode(), password=None)
    if isinstance(key, ed25519.Ed25519PrivateKey):
        return lambda message: base64.b64encode(key.sign(message)).decode()
    if isinstance(key, rsa.RSAPrivateKey):
        return lambda message: base64.b64encode(key.sign(
            message, padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.DIGEST_LENGTH),
            hashes.SHA256(),
        )).decode()
    if isinstance(key, ec.EllipticCurvePrivateKey):
        from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
        def sign(message: bytes) -> str:
            der = key.sign(message, ec.ECDSA(hashes.SHA256()))
            r, s = decode_dss_signature(der)
            return base64.b64encode(r.to_bytes(32, "big") + s.to_bytes(32, "big")).decode()
        return sign
    raise CaptureError(f"unsupported private key type: {type(key).__name__}")


def selected(mapping: dict | None, fields: tuple[str, ...]) -> dict:
    mapping = mapping or {}
    return {key: mapping[key] for key in fields if key in mapping and mapping[key] is not None}


def list_payload(payload: dict | None, key: str) -> list[dict]:
    if not payload:
        return []
    value = payload.get(key)
    if isinstance(value, list):
        return [x for x in value if isinstance(x, dict)]
    if isinstance(value, dict):
        for nested in ("data", "orders", "markets", "positions", "event_positions"):
            if isinstance(value.get(nested), list):
                return [x for x in value[nested] if isinstance(x, dict)]
    return []


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise CaptureError(f"refusing redirect to {newurl}")


class ReadOnlyDemoClient:
    def __init__(self, *, base_url: str = READ_BASE, key_id: str | None = None,
                 private_key: str | None = None, timeout_s: float = 20.0,
                 transport: Callable | None = None, sleeper: Callable[[float], None] = time.sleep):
        self.base_url = validate_base_url(base_url)
        self.key_id = key_id
        self.private_key = private_key
        self.timeout_s = timeout_s
        self.transport = transport
        self.sleeper = sleeper
        self._signer = load_signer(private_key) if private_key else None
        self.requests: list[dict] = []

    def _headers(self, path: str) -> dict:
        headers = {"Accept": "application/json"}
        if self.key_id and self._signer:
            timestamp = str(int(time.time() * 1000))
            signature_path = urlsplit(self.base_url).path.rstrip("/") + urlsplit(path).path
            message = f"{timestamp}GET{signature_path}".encode()
            headers.update({
                "KALSHI-ACCESS-KEY": self.key_id,
                "KALSHI-ACCESS-TIMESTAMP": timestamp,
                "KALSHI-ACCESS-SIGNATURE": self._signer(message),
            })
        return headers

    def get(self, path: str, *, signed: bool = True) -> dict:
        # Revalidate on every request, not just construction.
        path = validate_get_path(self.base_url, path)
        method = "GET"  # deliberately cannot be supplied by a caller
        attempts = 4
        last_error = None
        for attempt in range(attempts):
            url = self.base_url + path
            headers = self._headers(path) if signed else {"Accept": "application/json"}
            record = {"method": method, "url": url, "signed": bool(signed), "attempt": attempt + 1}
            self.requests.append(record)
            try:
                if self.transport is not None:
                    status, payload = self.transport(method, url, headers, None)
                    if status >= 400:
                        raise CaptureError(f"HTTP {status} for GET {urlsplit(path).path}")
                    payload = payload or {}
                    record["response_sha256"] = hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode()).hexdigest()
                    return payload
                request = urllib.request.Request(url, headers=headers, method=method)
                opener = urllib.request.build_opener(NoRedirect())
                with opener.open(request, timeout=self.timeout_s) as response:
                    final = urlsplit(response.geturl())
                    base = urlsplit(self.base_url)
                    if (final.scheme, final.netloc) != (base.scheme, base.netloc):
                        raise CaptureError("refusing non-demo response origin")
                    raw = response.read()
                    record["response_sha256"] = hashlib.sha256(raw).hexdigest()
                    return json.loads(raw.decode()) if raw else {}
            except (CaptureError, urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError) as exc:
                status = getattr(exc, "code", None)
                last_error = exc
                if status not in RETRY_STATUSES or attempt + 1 >= attempts:
                    raise CaptureError(f"GET failed for {urlsplit(path).path}: {type(exc).__name__}") from exc
                self.sleeper(0.5 * (2 ** attempt))
        raise CaptureError(f"GET failed for {urlsplit(path).path}: {last_error}")


def read_trade_tickers(db_path: str | Path) -> list[str]:
    """Read only ticker/client-order identifiers; never open a writable DB."""
    path = Path(db_path).resolve()
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        rows = conn.execute("SELECT DISTINCT ticker FROM trades WHERE ticker IS NOT NULL ORDER BY ticker").fetchall()
        return [str(row[0]) for row in rows]
    except sqlite3.OperationalError:
        return []
    finally:
        conn.close()


def paged_get(client: ReadOnlyDemoClient, path: str, *, key: str, page_size: int = 100,
              max_pages: int = 20, extra: dict | None = None) -> tuple[list[dict], int, bool]:
    output: list[dict] = []
    seen: set[str] = set()
    cursor = None
    pages = 0
    extra = extra or {}
    while pages < max_pages:
        query = dict(extra)
        query["limit"] = str(page_size)
        if cursor:
            query["cursor"] = cursor
        full_path = path + "?" + urlencode(query)
        payload = client.get(full_path)
        pages += 1
        items = list_payload(payload, key)
        for item in items:
            identity = str(item.get("order_id") or item.get("client_order_id") or item.get("ticker") or json.dumps(item, sort_keys=True))
            if identity not in seen:
                seen.add(identity)
                output.append(item)
        cursor = payload.get("cursor") or None
        if not cursor or not items:
            return output, pages, False
    return output, pages, True


def collect_snapshot(*, base_url: str = READ_BASE, key_id: str | None = None,
                     private_key: str | None = None, db_path: str | Path | None = None,
                     transport: Callable | None = None, max_market_pages: int = 5,
                     max_order_pages: int = 10, include_sports_series: bool = True) -> dict:
    client = ReadOnlyDemoClient(base_url=base_url, key_id=key_id, private_key=private_key, transport=transport)
    snapshot: dict = {
        "schema_version": "1.0", "session_id": SESSION_ID, "generated_at": utc_now(),
        "mode": "kalshi_demo_read_only", "demo": True, "read_only": True,
        "base_url": client.base_url, "authenticated": False, "orders": [], "markets": [],
        "positions": [], "errors": [], "requests": [], "pages": {},
        "source_urls": [], "notes": "GET-only capture; raw payloads are hashed, not persisted. No order mutation endpoint is called.",
    }
    # Authentication is always the first signed request in collect mode.  A
    # failure is recorded; public market reads can still be attempted safely.
    if not key_id or not private_key:
        error = "KALSHI_KEY_ID/KALSHI_PRIVATE_KEY not configured; no signed request made"
        snapshot["errors"].append({"stage": "auth_check", "error": error})
        snapshot["auth_check"] = {"authenticated": False, "error": error}
    else:
        try:
            balance = client.get("/portfolio/balance", signed=True)
            snapshot["authenticated"] = True
            snapshot["auth_check"] = {
                "authenticated": True,
                "response_sha256": hashlib.sha256(json.dumps(balance, sort_keys=True, default=str).encode()).hexdigest(),
                "updated_ts": balance.get("updated_ts"),
            }
        except Exception as exc:
            snapshot["errors"].append({"stage": "auth_check", "error": str(exc)})
            snapshot["auth_check"] = {"authenticated": False, "error": str(exc)}
    # Signed portfolio reads are skipped when authentication failed; public
    # market reads remain useful and are explicitly labeled unauthenticated.
    if snapshot["authenticated"]:
        for status in ("resting", "canceled", "executed"):
            try:
                orders, pages, truncated = paged_get(client, "/portfolio/orders", key="orders", max_pages=max_order_pages, extra={"status": status})
                snapshot["orders"].extend(selected(order, ORDER_FIELDS) for order in orders)
                snapshot["pages"][f"orders:{status}"] = {"pages": pages, "truncated": truncated}
            except Exception as exc:
                snapshot["errors"].append({"stage": f"orders:{status}", "error": str(exc)})
        # Historical closed orders are a separate documented GET surface.  If
        # unavailable, the error is retained rather than hidden or substituted.
        try:
            orders, pages, truncated = paged_get(client, "/historical/orders", key="orders", max_pages=max_order_pages)
            snapshot["orders"].extend(selected(order, ORDER_FIELDS) for order in orders)
            snapshot["pages"]["historical_orders"] = {"pages": pages, "truncated": truncated}
        except Exception as exc:
            snapshot["errors"].append({"stage": "historical_orders", "error": str(exc)})
        try:
            positions = list_payload(client.get("/portfolio/positions"), "positions")
            snapshot["positions"] = [selected(position, POSITION_FIELDS) for position in positions]
        except Exception as exc:
            snapshot["errors"].append({"stage": "positions", "error": str(exc)})
    # Fetch exact tickers from the read-only local DB when supplied, so trade
    # reconciliation does not depend on a crowded global market listing.
    tickers = read_trade_tickers(db_path) if db_path else []
    for ticker in tickers:
        try:
            payload = client.get("/markets/" + ticker, signed=False)
            market = payload.get("market") if isinstance(payload, dict) else None
            if market:
                snapshot["markets"].append(selected(market, MARKET_FIELDS))
        except Exception as exc:
            snapshot["errors"].append({"stage": f"market:{ticker}", "error": str(exc)})
    # Bounded global open-market capture covers the broader research universe.
    try:
        markets, pages, truncated = paged_get(client, "/markets", key="markets", max_pages=max_market_pages, extra={"status": "open", "mve_filter": "exclude"})
        snapshot["markets"].extend(selected(market, MARKET_FIELDS) for market in markets)
        snapshot["pages"]["markets:open"] = {"pages": pages, "truncated": truncated}
    except Exception as exc:
        snapshot["errors"].append({"stage": "markets:open", "error": str(exc)})
    if include_sports_series:
        for series in SPORT_SERIES:
            try:
                markets, pages, truncated = paged_get(client, "/markets", key="markets", max_pages=2, extra={"status": "open", "series_ticker": series, "mve_filter": "exclude"})
                snapshot["markets"].extend(selected(market, MARKET_FIELDS) for market in markets)
                snapshot["pages"][f"markets:{series}"] = {"pages": pages, "truncated": truncated}
            except Exception as exc:
                snapshot["errors"].append({"stage": f"markets:{series}", "error": str(exc)})
    # Deduplicate by ticker without dropping API lifecycle evidence.
    by_ticker = {}
    for market in snapshot["markets"]:
        if market.get("ticker"):
            by_ticker[str(market["ticker"])] = market
    snapshot["markets"] = list(by_ticker.values())
    by_order = {}
    for order in snapshot["orders"]:
        identity = str(order.get("order_id") or order.get("client_order_id") or "")
        if identity:
            by_order[identity] = order
    snapshot["orders"] = list(by_order.values())
    snapshot["requests"] = client.requests
    snapshot["source_urls"] = sorted({r["url"] for r in client.requests})
    snapshot["complete"] = not snapshot["errors"] and not any(p.get("truncated") for p in snapshot["pages"].values())
    return snapshot


def unique_snapshot_name() -> str:
    digest = hashlib.sha256(b"SaveHumanity:arena/25d88863:read_only_demo_snapshot.json:v1").hexdigest()[:16]
    return f"read_only_demo_snapshot__{PREFIX}-{digest}.json"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("auth-check", "collect"), default="auth-check")
    parser.add_argument("--base-url", default=READ_BASE)
    parser.add_argument("--db", default=str(ROOT / "data" / "savehumanity.db"))
    parser.add_argument("--out-dir", default=str(Path(__file__).resolve().parent))
    parser.add_argument("--max-market-pages", type=int, default=5)
    parser.add_argument("--max-order-pages", type=int, default=10)
    parser.add_argument("--no-sports-series", action="store_true")
    parser.add_argument("--require-auth", action="store_true")
    args = parser.parse_args(argv)
    # Refuse accidental production configuration before reading credentials.
    try:
        base_url = validate_base_url(args.base_url)
    except CaptureError as exc:
        parser.error(str(exc))
    key_id = os.environ.get("KALSHI_KEY_ID")
    private_key = os.environ.get("KALSHI_PRIVATE_KEY")
    if args.mode == "collect":
        snapshot = collect_snapshot(
            base_url=base_url, key_id=key_id, private_key=private_key, db_path=args.db,
            max_market_pages=args.max_market_pages, max_order_pages=args.max_order_pages,
            include_sports_series=not args.no_sports_series,
        )
    else:
        client = ReadOnlyDemoClient(base_url=base_url, key_id=key_id, private_key=private_key)
        if not key_id or not private_key:
            error = "KALSHI_KEY_ID/KALSHI_PRIVATE_KEY not configured; no signed request made"
            snapshot = {
                "schema_version": "1.0", "session_id": SESSION_ID, "generated_at": utc_now(),
                "mode": "kalshi_demo_auth_check", "demo": True, "read_only": True,
                "authenticated": False, "base_url": client.base_url,
                "auth_check": {"authenticated": False, "error": error},
                "orders": [], "markets": [], "positions": [], "errors": [{"stage": "auth_check", "error": error}],
                "requests": [], "source_urls": [],
                "notes": "No credentials configured; no request was made and no credentials were persisted.",
            }
        else:
            try:
                balance = client.get("/portfolio/balance", signed=True)
                snapshot = {
                    "schema_version": "1.0", "session_id": SESSION_ID, "generated_at": utc_now(),
                    "mode": "kalshi_demo_auth_check", "demo": True, "read_only": True,
                    "authenticated": True, "base_url": client.base_url,
                    "auth_check": {"authenticated": True, "response_sha256": hashlib.sha256(json.dumps(balance, sort_keys=True, default=str).encode()).hexdigest(), "updated_ts": balance.get("updated_ts")},
                    "orders": [], "markets": [], "positions": [], "errors": [], "requests": client.requests,
                    "source_urls": [r["url"] for r in client.requests],
                    "notes": "GET /portfolio/balance only; no account identifier or private key persisted.",
                }
            except Exception as exc:
                snapshot = {
                    "schema_version": "1.0", "session_id": SESSION_ID, "generated_at": utc_now(),
                    "mode": "kalshi_demo_auth_check", "demo": True, "read_only": True,
                    "authenticated": False, "base_url": client.base_url,
                    "auth_check": {"authenticated": False, "error": str(exc)},
                    "orders": [], "markets": [], "positions": [], "errors": [{"stage": "auth_check", "error": str(exc)}],
                    "requests": client.requests, "source_urls": [r["url"] for r in client.requests],
                    "notes": "GET /portfolio/balance only; no credentials persisted.",
                }
    if args.require_auth and not snapshot.get("authenticated"):
        # Still write the evidence artifact, then return a nonzero status.
        pass
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / unique_snapshot_name()
    content = (json.dumps(snapshot, indent=2, sort_keys=True, default=str) + "\n").encode()
    path.write_bytes(content)
    print(json.dumps({"snapshot": str(path), "authenticated": snapshot.get("authenticated"), "orders": len(snapshot.get("orders", [])), "markets": len(snapshot.get("markets", [])), "errors": len(snapshot.get("errors", []))}, indent=2))
    return 2 if args.require_auth and not snapshot.get("authenticated") else 0


if __name__ == "__main__":
    raise SystemExit(main())

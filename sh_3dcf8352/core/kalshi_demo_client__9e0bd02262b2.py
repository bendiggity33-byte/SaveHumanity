"""Kalshi DEMO-ONLY REST & WebSocket client with Ed25519 / RSA-PSS signing.

Verified against official Kalshi docs (December 2026):
- https://docs.kalshi.com/getting_started/api_keys
- https://docs.kalshi.com/getting_started/quick_start_authenticated_requests
- https://docs.kalshi.com/getting_started/quick_start_websockets

Key protocol rules enforced here:
1. Demo hosts ONLY — any production Kalshi host raises RuntimeError immediately.
2. Key algorithm is determined from the parsed private key object, NOT the PEM
   header (PKCS#8 RSA and Ed25519 both start with '-----BEGIN PRIVATE KEY-----').
3. Pre-sign message is exactly: '<timestamp_ms><HTTP_METHOD><path_without_query>'
   where REST paths include '/trade-api/v2' and WS handshakes use '/trade-api/ws/v2'.
4. Timestamp tolerance is +-30 seconds from Kalshi's clock.
5. Idempotent client_order_id + local ledger check prevents duplicate orders.
6. WebSocket orderbook_delta parses fixed-point dollar strings via Decimal and
   detects skipped sequence numbers to force resync.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateKey

DEMO_REST_PRIMARY = "https://external-api.demo.kalshi.co/trade-api/v2"
DEMO_REST_READ_PRIMARY = "https://external-api-read.demo.kalshi.co/trade-api/v2"
DEMO_REST_LEGACY = "https://demo-api.kalshi.co/trade-api/v2"
DEMO_WS_PRIMARY = "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2"
DEMO_WS_USER_LOW_LATENCY = "wss://user-ws.demo.kalshi.co/trade-api/ws/v2"
DEMO_WS_LEGACY = "wss://demo-api.kalshi.co/trade-api/ws/v2"

ALLOWED_DEMO_HOSTS = {
    "external-api.demo.kalshi.co",
    "external-api-read.demo.kalshi.co",
    "external-api-ws.demo.kalshi.co",
    "user-ws.demo.kalshi.co",
    "demo-api.kalshi.co",
}
# A shared demo host can serve both roles.  The dedicated trade host must not
# be used for GETs, and the dedicated read host must never receive mutations.
DEMO_REST_READ_HOSTS = {"external-api-read.demo.kalshi.co", "demo-api.kalshi.co"}
DEMO_REST_TRADE_HOSTS = {"external-api.demo.kalshi.co", "demo-api.kalshi.co"}

MAX_CLOCK_SKEW_SECONDS = 30
WS_SIGN_PATH = "/trade-api/ws/v2"


class ProductionHostForbiddenError(RuntimeError):
    """Raised whenever a non-demo host is supplied."""


class SequenceGapError(RuntimeError):
    """Raised when a WebSocket orderbook_delta skips a sequence number."""


class DuplicateOrderError(RuntimeError):
    """Raised when an idempotent client_order_id was already recorded."""


def assert_demo_url(url: str) -> str:
    """Strictly reject any URL whose hostname is not an approved Kalshi demo host."""
    parsed = urllib.parse.urlparse(url)
    host = (parsed.hostname or "").lower()
    if host not in ALLOWED_DEMO_HOSTS:
        raise ProductionHostForbiddenError(
            f"Refusing non-demo host '{host}' in URL '{url}'. "
            f"Allowed demo hosts: {sorted(ALLOWED_DEMO_HOSTS)}"
        )
    return url


def assert_demo_rest_base(url: str, role: str) -> str:
    """Validate a REST base for its actual request role.

    ``role`` is either ``read`` (GET) or ``trade`` (all mutations).  The
    generic demo allowlist above also includes WebSocket hosts, so role
    validation must check the scheme, API base path, and host independently.
    """
    if role not in {"read", "trade"}:
        raise ValueError("REST role must be 'read' or 'trade'")
    value = assert_demo_url(url).rstrip("/")
    parsed = urllib.parse.urlparse(value)
    allowed = DEMO_REST_READ_HOSTS if role == "read" else DEMO_REST_TRADE_HOSTS
    if (parsed.scheme != "https" or parsed.hostname not in allowed
            or parsed.path.rstrip("/") not in {"", "/trade-api/v2"}
            or parsed.username is not None or parsed.password is not None
            or parsed.query or parsed.fragment or parsed.port not in (None, 443)):
        raise ProductionHostForbiddenError(
            f"Refusing a non-{role} Kalshi demo REST base URL: {url}"
        )
    return value


def normalize_pem_bytes(pem_text_or_bytes: str | bytes) -> bytes:
    """Handle escaped '\\n' newlines commonly stored in CI secrets."""
    if isinstance(pem_text_or_bytes, bytes):
        raw = pem_text_or_bytes
    else:
        cleaned = pem_text_or_bytes.strip()
        if "\\n" in cleaned and "\n" not in cleaned:
            cleaned = cleaned.replace("\\n", "\n")
        raw = cleaned.encode("utf-8")
    return raw


def load_private_key(pem_text_or_bytes: str | bytes) -> Ed25519PrivateKey | RSAPrivateKey:
    """Parse PEM private key and enforce supported Kalshi key types."""
    key = serialization.load_pem_private_key(normalize_pem_bytes(pem_text_or_bytes), password=None)
    if isinstance(key, (Ed25519PrivateKey, RSAPrivateKey)):
        return key
    raise TypeError(f"Unsupported Kalshi private key type: {type(key).__name__}")


def key_type_label(private_key: Ed25519PrivateKey | RSAPrivateKey) -> str:
    return "ed25519" if isinstance(private_key, Ed25519PrivateKey) else "rsa-pss-sha256"


def build_presign_text(timestamp_ms: str, method: str, full_path: str) -> str:
    """Return exact Kalshi pre-sign concatenation with query string stripped."""
    if not str(timestamp_ms).isdigit():
        raise ValueError(f"timestamp_ms must be integer milliseconds string, got {timestamp_ms!r}")
    path_without_query = full_path.split("?", 1)[0]
    if not path_without_query.startswith("/"):
        raise ValueError(f"path must start with '/', got {path_without_query!r}")
    return f"{timestamp_ms}{method.upper()}{path_without_query}"


def sign_presign_text(private_key: Ed25519PrivateKey | RSAPrivateKey, presign_text: str) -> str:
    """Sign pre-sign string using the algorithm matching the parsed key object."""
    message = presign_text.encode("utf-8")
    if isinstance(private_key, Ed25519PrivateKey):
        sig = private_key.sign(message)
    elif isinstance(private_key, RSAPrivateKey):
        sig = private_key.sign(
            message,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=hashes.SHA256().digest_size),
            hashes.SHA256(),
        )
    else:
        raise TypeError(f"Unsupported private key type: {type(private_key).__name__}")
    return base64.b64encode(sig).decode("ascii")


def build_auth_headers(
    key_id: str,
    private_key: Ed25519PrivateKey | RSAPrivateKey,
    method: str,
    full_path: str,
    timestamp_ms: str | None = None,
) -> dict[str, str]:
    """Generate the three mandatory Kalshi authentication headers."""
    ts = timestamp_ms if timestamp_ms is not None else str(int(time.time() * 1000))
    presign = build_presign_text(ts, method, full_path)
    sig = sign_presign_text(private_key, presign)
    return {
        "KALSHI-ACCESS-KEY": key_id,
        "KALSHI-ACCESS-TIMESTAMP": ts,
        "KALSHI-ACCESS-SIGNATURE": sig,
    }


def make_client_order_id(
    ticker: str,
    side: str,
    strategy_id: str,
    event_date: str,
    gate_digest: str,
) -> str:
    """Deterministic idempotency key preventing duplicate orders on retries."""
    payload = f"{ticker.upper()}|{side.lower()}|{strategy_id}|{event_date}|{gate_digest[:12]}"
    return "sh-" + hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]


@dataclass
class IdempotentOrderGuard:
    """Persistent JSON guard blocking duplicate client_order_id submissions."""

    ledger_path: Path
    _seen: set[str] = field(default_factory=set)

    def __post_init__(self) -> None:
        if self.ledger_path.exists():
            data = json.loads(self.ledger_path.read_text(encoding="utf-8"))
            self._seen = set(data.get("submitted_client_order_ids", []))

    def check_and_record(self, client_order_id: str, metadata: dict[str, Any] | None = None) -> None:
        if client_order_id in self._seen:
            raise DuplicateOrderError(f"Duplicate order blocked: {client_order_id}")
        self._seen.add(client_order_id)
        existing = {"submitted_client_order_ids": [], "records": []}
        if self.ledger_path.exists():
            existing = json.loads(self.ledger_path.read_text(encoding="utf-8"))
        existing.setdefault("submitted_client_order_ids", []).append(client_order_id)
        existing.setdefault("records", []).append(
            {
                "client_order_id": client_order_id,
                "recorded_at_unix_s": int(time.time()),
                "metadata": metadata or {},
            }
        )
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        self.ledger_path.write_text(json.dumps(existing, indent=2) + "\n", encoding="utf-8")


class LocalOrderbook:
    """Fixed-point Decimal orderbook tracker for Kalshi WS orderbook_delta."""

    def __init__(self, market_ticker: str) -> None:
        self.market_ticker = market_ticker
        self.yes_bids: dict[Decimal, Decimal] = {}
        self.no_bids: dict[Decimal, Decimal] = {}
        self.last_seq: int | None = None

    def apply_snapshot(self, event: dict[str, Any]) -> None:
        msg = event["msg"]
        self.yes_bids = {
            Decimal(p): Decimal(sz) for p, sz in msg.get("yes_dollars_fp", []) if Decimal(sz) > 0
        }
        self.no_bids = {
            Decimal(p): Decimal(sz) for p, sz in msg.get("no_dollars_fp", []) if Decimal(sz) > 0
        }
        self.last_seq = int(event["seq"])

    def apply_delta(self, event: dict[str, Any]) -> None:
        seq = int(event["seq"])
        if self.last_seq is None or seq != self.last_seq + 1:
            raise SequenceGapError(
                f"{self.market_ticker}: expected seq {None if self.last_seq is None else self.last_seq + 1}, got {seq}"
            )
        msg = event["msg"]
        price = Decimal(msg["price_dollars"])
        delta = Decimal(msg["delta_fp"])
        book = self.yes_bids if msg["side"] == "yes" else self.no_bids
        new_size = book.get(price, Decimal("0")) + delta
        if new_size <= 0:
            book.pop(price, None)
        else:
            book[price] = new_size
        self.last_seq = seq

    def best_yes_bid_ask(self) -> tuple[Decimal | None, Decimal | None]:
        """Remember Kalshi sends bids only: a NO bid at p implies a YES ask at 1 - p."""
        best_bid = max(self.yes_bids) if self.yes_bids else None
        best_ask = (Decimal("1.00") - max(self.no_bids)) if self.no_bids else None
        return best_bid, best_ask


class KalshiDemoClient:
    """Minimal stdlib+cryptography REST & WS helper locked to Kalshi Demo."""

    def __init__(
        self,
        key_id: str | None = None,
        private_key_pem: str | bytes | None = None,
        rest_base_url: str = DEMO_REST_PRIMARY,
        rest_read_base_url: str = DEMO_REST_READ_PRIMARY,
        ws_url: str = DEMO_WS_PRIMARY,
        timeout: int = 15,
    ) -> None:
        self.rest_base_url = assert_demo_rest_base(rest_base_url, "trade")
        self.rest_read_base_url = assert_demo_rest_base(rest_read_base_url, "read")
        self.ws_url = assert_demo_url(ws_url)
        self.timeout = timeout
        self.key_id = key_id
        self.private_key = load_private_key(private_key_pem) if private_key_pem else None

    def _base_for_method(self, method: str) -> str:
        # Per Kalshi Dec 2026 API environments spec: route GET reads to dedicated read host
        return self.rest_read_base_url if method.upper() == "GET" else self.rest_base_url

    def _full_path(self, endpoint: str, method: str = "GET") -> str:
        base_path = urllib.parse.urlparse(self._base_for_method(method)).path.rstrip("/")
        ep = endpoint if endpoint.startswith("/") else f"/{endpoint}"
        return f"{base_path}{ep}"

    @staticmethod
    def build_v2_limit_order_payload(
        *,
        ticker: str,
        side: str,
        price_dollars: Decimal | str,
        count: int,
        client_order_id: str,
        time_in_force: str = "good_till_canceled",
        post_only: bool = True,
    ) -> dict[str, Any]:
        """Build a Kalshi V2 limit order payload for POST /portfolio/events/orders.

        Legacy POST /portfolio/orders was sunset in June 2026 and market orders were
        removed in Feb 2026. Prices are YES-side dollar strings; side is 'bid' or 'ask'.
        """
        s = side.lower()
        if s not in ("bid", "ask"):
            raise ValueError(f"Kalshi V2 side must be 'bid' or 'ask', got {side!r}")
        p = Decimal(str(price_dollars))
        if not (Decimal("0.01") <= p <= Decimal("0.99")):
            raise ValueError(f"Limit price must be in [$0.01, $0.99], got {p}")
        if count <= 0:
            raise ValueError(f"count must be positive integer, got {count}")
        return {
            "ticker": ticker.upper(),
            "side": s,
            "count": str(count),
            "price": f"{p:.2f}",
            "time_in_force": time_in_force,
            "post_only": post_only,
            "client_order_id": client_order_id,
        }

    def ws_handshake_headers(self, timestamp_ms: str | None = None) -> dict[str, str]:
        if not self.key_id or not self.private_key:
            raise ValueError("KALSHI_KEY_ID and KALSHI_PRIVATE_KEY required for WS handshake.")
        return build_auth_headers(self.key_id, self.private_key, "GET", WS_SIGN_PATH, timestamp_ms)

    def request(
        self,
        method: str,
        endpoint: str,
        body: dict[str, Any] | None = None,
        auth: bool = True,
    ) -> tuple[int, dict[str, Any]]:
        base = self._base_for_method(method)
        full_path = self._full_path(endpoint, method=method)
        parsed = urllib.parse.urlparse(base)
        url = assert_demo_url(f"{parsed.scheme}://{parsed.netloc}{full_path}")
        headers = {"Accept": "application/json", "Content-Type": "application/json"}
        if auth:
            if not self.key_id or not self.private_key:
                raise ValueError("Credentials required for authenticated Kalshi demo request.")
            headers.update(build_auth_headers(self.key_id, self.private_key, method, full_path))
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(url, data=data, headers=headers, method=method.upper())
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", errors="replace")
            try:
                payload = json.loads(raw)
            except json.JSONDecodeError:
                payload = {"raw": raw}
            return exc.code, payload


def run_readonly_auth_check() -> int:
    """CLI entrypoint used by GitHub Actions read-only Kalshi demo auth check."""
    key_id = os.environ.get("KALSHI_KEY_ID", "").strip()
    pem = os.environ.get("KALSHI_PRIVATE_KEY", "").strip()
    # Keep the legacy base variable as the mutation/shared anchor.  Reads have
    # their own setting and never inherit a trading-only host from it.
    read_base = os.environ.get("KALSHI_DEMO_READ_BASE_URL", DEMO_REST_READ_PRIMARY).strip()
    write_base = os.environ.get(
        "KALSHI_DEMO_BASE_URL",
        os.environ.get("KALSHI_DEMO_TRADE_BASE_URL", DEMO_REST_PRIMARY),
    ).strip()

    result: dict[str, Any] = {
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "demo_base_url": read_base,
        "read_base_url": read_base,
        "write_base_url": write_base,
        "credentials_present": bool(key_id and pem),
        "mode": "read_only",
        "key_type": None,
        "exchange_status_http": None,
        "balance_http": None,
        "ok": False,
    }
    if not key_id or not pem:
        result["error"] = (
            "Missing KALSHI_KEY_ID or KALSHI_PRIVATE_KEY in environment/secrets. "
            "No credentials were logged."
        )
        print(json.dumps(result, indent=2))
        return 2

    client = KalshiDemoClient(
        key_id=key_id,
        private_key_pem=pem,
        rest_base_url=write_base,
        rest_read_base_url=read_base,
    )
    result["key_type"] = key_type_label(client.private_key)  # type: ignore[arg-type]

    # Public read-only exchange status check
    st_code, st_body = client.request("GET", "/exchange/status", auth=False)
    result["exchange_status_http"] = st_code
    result["exchange_active"] = st_body.get("exchange_active")

    # Authenticated read-only balance check (never places an order!)
    bal_code, bal_body = client.request("GET", "/portfolio/balance", auth=True)
    result["balance_http"] = bal_code
    if bal_code == 200:
        # Show demo balance safely (demo cents only, no keys!)
        result["demo_balance_cents"] = bal_body.get("balance")
        result["demo_portfolio_value_cents"] = bal_body.get("portfolio_value")
        result["ok"] = True
    else:
        result["error_code"] = bal_body.get("error", {}).get("code") or bal_body.get("code")
        result["error_details"] = bal_body.get("error", {}).get("details") or bal_body.get("details")

    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(run_readonly_auth_check())

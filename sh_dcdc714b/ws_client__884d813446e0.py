"""Kalshi DEMO WebSocket v2 client with lossless, auditable tick events.

The production endpoints are allow-listed.  Loopback ``ws://`` URLs are
accepted only for the in-process mock exchange used by the offline tests;
they are never used by the default daemon configuration.

Authentication follows Kalshi's official starter client: the HTTP upgrade
uses ``timestamp_ms + "GET" + "/trade-api/ws/v2"`` and the three
``KALSHI-ACCESS-*`` headers.  See
https://github.com/Kalshi/kalshi-starter-code-python/blob/main/clients.py
(the source was checked on 2026-12-28).  No order or portfolio write method
is implemented in this module.

The live payload schema is not assumed to be one single shape.  Legacy
cent-valued mock fields, explicit cent fields, and explicit dollar fields
are normalized side-by-side.  The original raw frame is offered to the
stream's ``on_raw`` callback before parsing, so schema surprises remain
available for review instead of being silently discarded.
"""
from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import math
import time
from urllib.parse import urlparse

WS_URLS = [
    "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2",
    "wss://demo-api.kalshi.co/trade-api/ws/v2",
]
WS_SIGN_PATH = "/trade-api/ws/v2"
DEMO_WS_HOSTS = {
    "external-api-ws.demo.kalshi.co",
    "demo-api.kalshi.co",
}
LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}

# Kept for compatibility with the original mock and with callers that used
# these constants.  New code should prefer the explicit unit-specific fields.
PRICE_FIELDS = ("price", "yes_price", "last_price", "price_cents")
SIDE_FIELDS = ("yes_bid", "yes_ask", "bid", "ask")

_DOLLAR_PRICE_FIELDS = (
    "price_dollars", "yes_price_dollars", "last_price_dollars",
    "price_usd", "yes_price_usd", "last_price_usd",
)
_CENT_PRICE_FIELDS = (
    "price_cents", "yes_price_cents", "last_price_cents",
)
_LEGACY_PRICE_FIELDS = ("price", "yes_price", "last_price")
_DOLLAR_BID_FIELDS = ("bid_dollars", "yes_bid_dollars", "bid_usd", "yes_bid_usd")
_DOLLAR_ASK_FIELDS = ("ask_dollars", "yes_ask_dollars", "ask_usd", "yes_ask_usd")
_CENT_BID_FIELDS = ("bid_cents", "yes_bid_cents")
_CENT_ASK_FIELDS = ("ask_cents", "yes_ask_cents")
_LEGACY_BID_FIELDS = ("yes_bid", "bid")
_LEGACY_ASK_FIELDS = ("yes_ask", "ask")


def _normalize_pem(text: str) -> str:
    """Repair common secret framing without ever logging key material."""
    value = (text or "").strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        value = value[1:-1].strip()
    value = value.replace("\\\\n", "\n").replace("\\n", "\n")
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    if "-----BEGIN" not in value:
        # A raw PKCS#8 key is sometimes pasted as one base64 line.
        compact = "".join(value.split())
        if compact:
            body = "\n".join(compact[i:i + 64] for i in range(0, len(compact), 64))
            value = f"-----BEGIN PRIVATE KEY-----\n{body}\n-----END PRIVATE KEY-----"
    return value + ("\n" if not value.endswith("\n") else "")


def _sign(private_key_pem: str, payload: bytes) -> str:
    """Sign with Ed25519 (project default) or RSA-PSS/SHA-256."""
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ed25519, padding, rsa

    key = serialization.load_pem_private_key(
        _normalize_pem(private_key_pem).encode("utf-8"), password=None)
    if isinstance(key, ed25519.Ed25519PrivateKey):
        signature = key.sign(payload)
    elif isinstance(key, rsa.RSAPrivateKey):
        signature = key.sign(
            payload,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.DIGEST_LENGTH,
            ),
            hashes.SHA256(),
        )
    else:
        raise TypeError("expected an Ed25519 or RSA private key")
    return base64.b64encode(signature).decode("ascii")


def build_headers(key_id: str, private_key_pem: str, signer=None,
                  timestamp_ms: int | str | None = None,
                  strict: bool = False) -> dict | None:
    """Build signed upgrade headers, or ``None`` when inputs are absent.

    ``signer`` is an injectable callable accepting the exact bytes to sign;
    it is useful for offline verification.  With ``strict=True`` an invalid
    supplied credential raises instead of silently disabling authentication.
    Missing credentials still return ``None`` for public/mock use.
    """
    if not key_id or not private_key_pem:
        return None
    ts = str(timestamp_ms if timestamp_ms is not None else int(time.time() * 1000))
    try:
        sign = signer or (lambda payload: _sign(private_key_pem, payload))
        signature = sign(f"{ts}GET{WS_SIGN_PATH}".encode("utf-8"))
        if not isinstance(signature, str) or not signature:
            raise ValueError("signer returned an empty signature")
        return {
            "KALSHI-ACCESS-KEY": key_id,
            "KALSHI-ACCESS-TIMESTAMP": ts,
            "KALSHI-ACCESS-SIGNATURE": signature,
        }
    except Exception:
        if strict:
            raise
        return None


def validate_ws_url(url: str, *, allow_loopback: bool = True) -> str:
    """Return an allow-listed URL or raise ``ValueError`` before I/O.

    Loopback is deliberately limited to the offline mock transport.  Remote
    lookalike hosts, production Kalshi hosts, userinfo, query strings and
    fragments are rejected.
    """
    if not isinstance(url, str) or not url.strip():
        raise ValueError("WebSocket URL is empty")
    value = url.strip()
    try:
        parsed = urlparse(value)
        port = parsed.port
    except (TypeError, ValueError) as exc:
        raise ValueError("invalid WebSocket URL") from exc
    if (parsed.username is not None or parsed.password is not None
            or parsed.query or parsed.fragment):
        raise ValueError("WebSocket URL must not contain userinfo, query, or fragment")
    if (parsed.scheme == "wss" and parsed.hostname in DEMO_WS_HOSTS
            and parsed.path.rstrip("/") == WS_SIGN_PATH
            and port in (None, 443)):
        return value
    if (allow_loopback and parsed.scheme == "ws"
            and parsed.hostname in LOOPBACK_HOSTS):
        return value
    raise ValueError("only Kalshi DEMO wss endpoints or loopback mock endpoints are allowed")


def _number(value):
    if value is None or isinstance(value, bool):
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _first(body: dict, fields: tuple[str, ...]):
    for field in fields:
        if field in body and body[field] is not None:
            return field, body[field]
    return None, None


def _usd(value, unit: str) -> float | None:
    number = _number(value)
    if number is None:
        return None
    return number / 100.0 if unit == "cents" else number


def _side(body: dict, kind: str):
    if kind == "bid":
        groups = (
            (_DOLLAR_BID_FIELDS, "usd"),
            (_CENT_BID_FIELDS, "cents"),
            (_LEGACY_BID_FIELDS, None),
        )
    else:
        groups = (
            (_DOLLAR_ASK_FIELDS, "usd"),
            (_CENT_ASK_FIELDS, "cents"),
            (_LEGACY_ASK_FIELDS, None),
        )
    for fields, unit in groups:
        field, value = _first(body, fields)
        if field is not None:
            if unit is None:
                hint = str(body.get("price_unit") or body.get("unit") or "").lower()
                unit = "usd" if hint in {"usd", "dollar", "dollars"} else "cents"
            return field, value, unit, _usd(value, unit)
    return None, None, None, None


def _metadata(obj: dict, body: dict, event: dict) -> None:
    """Copy exchange identity fields without confusing them with prices."""
    for key in ("seq", "sid"):
        if key in obj:
            event[key] = obj[key]
        elif key in body:
            event[key] = body[key]
    for key in ("event_id", "trade_id", "order_id"):
        if key in body:
            event[key] = body[key]
        elif key in obj:
            event[key] = obj[key]
    for key in ("ts", "timestamp"):
        if key in body:
            event["srv_ts"] = body[key]
            break
        if key in obj:
            event["srv_ts"] = obj[key]
            break


def parse_message(raw, received_at: float | None = None) -> dict | None:
    """Normalize one ticker/trade/lifecycle/orderbook frame.

    The legacy ``price`` value is preserved for compatibility.  ``price_usd``
    is always a dollar value when a price can be determined; ``price_unit``
    records the unit of the legacy/generic ``price`` field.  Explicit
    dollar and cent fields are never mixed during conversion.
    """
    if isinstance(raw, bytes):
        raw_text = raw.decode("utf-8", "replace")
    elif isinstance(raw, str):
        raw_text = raw
    elif isinstance(raw, dict):
        raw_text = json.dumps(raw, sort_keys=True, separators=(",", ":"))
    else:
        return None
    try:
        obj = json.loads(raw_text)
    except (TypeError, ValueError):
        return None
    if not isinstance(obj, dict):
        return None
    body = obj.get("msg") if isinstance(obj.get("msg"), dict) else obj
    if not isinstance(body, dict) or not body.get("market_ticker"):
        return None

    now = time.time() if received_at is None else float(received_at)
    channel = str(obj.get("type") or body.get("type") or body.get("channel") or "ticker")
    event = {
        "t": int(now),
        "received_at": now,
        "ticker": str(body["market_ticker"]),
        "src": "ws",
        "channel": channel,
        "raw_sha256": hashlib.sha256(raw_text.encode("utf-8")).hexdigest(),
    }
    _metadata(obj, body, event)

    # Preserve legacy side fields exactly as supplied (old mock consumers
    # rely on their integer values), while adding normalized USD aliases.
    for field in SIDE_FIELDS:
        if field in body:
            event[field] = body[field]

    bid_field, bid_value, bid_unit, bid_usd = _side(body, "bid")
    ask_field, ask_value, ask_unit, ask_usd = _side(body, "ask")
    if bid_field is not None:
        event["bid_usd"] = bid_usd
        event["bid_unit"] = bid_unit
        event["yes_bid_usd"] = bid_usd
        if bid_field not in SIDE_FIELDS:
            event["yes_bid"] = _number(bid_value)
    if ask_field is not None:
        event["ask_usd"] = ask_usd
        event["ask_unit"] = ask_unit
        event["yes_ask_usd"] = ask_usd
        if ask_field not in SIDE_FIELDS:
            event["yes_ask"] = _number(ask_value)

    dollar_field, dollar_value = _first(body, _DOLLAR_PRICE_FIELDS)
    cent_field, cent_value = _first(body, _CENT_PRICE_FIELDS)
    legacy_field, legacy_value = _first(body, _LEGACY_PRICE_FIELDS)
    hint = str(body.get("price_unit") or body.get("unit") or "").lower()
    chosen = None
    if dollar_field is not None:
        chosen = (dollar_field, dollar_value, "usd", False)
    elif cent_field is not None:
        chosen = (cent_field, cent_value, "cents", False)
    elif legacy_field is not None:
        unit = "usd" if hint in {"usd", "dollar", "dollars"} else "cents"
        chosen = (legacy_field, legacy_value, unit, True)

    if chosen is not None:
        field, value, unit, legacy = chosen
        event["price"] = value if legacy else _number(value)
        event["price_usd"] = _usd(value, unit)
        event["price_unit"] = unit
        event["price_field"] = field
    elif bid_usd is not None or ask_usd is not None:
        if bid_usd is not None and ask_usd is not None:
            event["price_usd"] = (bid_usd + ask_usd) / 2.0
        else:
            event["price_usd"] = ask_usd if ask_usd is not None else bid_usd
        event["price"] = event["price_usd"]
        event["price_unit"] = "usd"
        event["price_field"] = "derived_from_book"

    lowered = channel.lower()
    if "trade" in lowered or "trade_id" in body:
        event["kind"] = "trade"
        for key in ("count_fp", "size_fp", "side", "trade_id"):
            if key in body:
                event[key] = body[key]
    elif "lifecycle" in lowered or "result" in body or "status" in body:
        event["kind"] = "lifecycle"
        for key in ("status", "result", "close_time", "settlement_ts"):
            if key in body:
                event[key] = body[key]
    elif "orderbook" in lowered:
        event["kind"] = "orderbook"
        for key in ("side", "delta_fp", "depth", "sequence"):
            if key in body:
                event[key] = body[key]
    else:
        event["kind"] = "ticker"
    return event


async def stream(url: str, tickers: list[str], on_event,
                 should_stop, headers: dict | None = None,
                 heartbeat_timeout: float = 30.0,
                 subscribe_id: int = 1, on_raw=None) -> dict:
    """Receive a bounded segment and return structured statistics.

    ``on_raw`` is called for every received frame, including frames that do
    not parse as ticks.  ``on_event`` receives normalized events.  Sequence
    gaps are marked on the event and counted; messages are not dropped.
    Connection-level failures are returned rather than raised so the daemon
    can apply its reconnect policy.
    """
    stats = {
        "url": url, "connected_at": None, "received": 0, "events": 0,
        "raw_frames": 0, "sequence_gaps": 0, "close_reason": None,
    }
    try:
        validate_ws_url(url)
    except Exception as exc:
        stats["error"] = f"{type(exc).__name__}: {exc}"
        stats["close_reason"] = "invalid_url"
        return stats
    try:
        from websockets.asyncio.client import connect
    except ImportError:
        stats["error"] = "websockets library not installed"
        stats["close_reason"] = "dependency_missing"
        return stats

    last_sequence: dict[tuple, int] = {}
    try:
        async with connect(url, additional_headers=headers,
                           ping_interval=20, ping_timeout=20,
                           close_timeout=5) as ws:
            stats["connected_at"] = round(time.time(), 3)
            await ws.send(json.dumps({
                "id": subscribe_id, "cmd": "subscribe",
                "params": {"channels": ["ticker"],
                           "market_tickers": tickers},
            }))
            while not should_stop():
                try:
                    raw = await asyncio.wait_for(
                        ws.recv(), timeout=heartbeat_timeout)
                except asyncio.TimeoutError:
                    stats["close_reason"] = "heartbeat_timeout"
                    break
                stats["received"] += 1
                raw_text = (raw.decode("utf-8", "replace")
                            if isinstance(raw, bytes) else str(raw))
                stats["raw_frames"] += 1
                if on_raw is not None:
                    on_raw(raw_text)
                event = parse_message(raw_text)
                if event is None:
                    continue
                seq = event.get("seq")
                if seq is not None:
                    try:
                        sequence_number = int(seq)
                    except (TypeError, ValueError):
                        sequence_number = None
                    if sequence_number is not None:
                        key = (event.get("channel"), event.get("ticker"), event.get("sid"))
                        previous = last_sequence.get(key)
                        if previous is not None and sequence_number != previous + 1:
                            stats["sequence_gaps"] += 1
                            event["sequence_gap"] = {
                                "previous": previous, "current": sequence_number,
                            }
                        last_sequence[key] = sequence_number
                on_event(event)
                stats["events"] += 1
            if stats["close_reason"] is None:
                stats["close_reason"] = "stop_requested"
    except Exception as exc:  # connection-level: daemon records and retries
        stats["error"] = f"{type(exc).__name__}: {exc}"
        if stats["close_reason"] is None:
            stats["close_reason"] = "error"
    return stats

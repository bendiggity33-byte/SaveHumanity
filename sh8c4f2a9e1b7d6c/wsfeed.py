# SH-UID:unique_id('sh8c4f2a9e1b7d6c/wsfeed.py')
"""Minimal RFC 6455 WebSocket client for the Kalshi DEMO streaming feed
(stdlib only — no `websockets` dependency; runs in GitHub Actions).

- Handshake: HTTP Upgrade with Kalshi Ed25519 signed headers (same
  signature scheme as REST; timestamp + GET + /trade-api/ws/v2).
- Frames: masked client frames on send; server frame parser handles
  7-bit/16-bit/64-bit lengths, ping→pong, close, and fragmentation.
- Kalshi ticker-channel messages are normalised to price-time rows by
  `rows_from_message` (pure function, unit-tested offline).
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import socket
import ssl
import struct
import time
import urllib.parse
from datetime import datetime, timezone

from .config import KALSHI_DEMO_WS
from .kalshi import KalshiDemoClient

OP_CONT, OP_TEXT, OP_BINARY, OP_CLOSE, OP_PING, OP_PONG = 0x0, 0x1, 0x2, 0x8, 0x9, 0xA


def encode_client_frame(payload: bytes, opcode: int = OP_TEXT,
                        mask_key: bytes | None = None) -> bytes:
    key = mask_key or os.urandom(4)
    header = bytearray([0x80 | opcode])
    n = len(payload)
    if n < 126:
        header.append(0x80 | n)
    elif n <= 0xFFFF:
        header.append(0x80 | 126)
        header += struct.pack(">H", n)
    else:
        header.append(0x80 | 127)
        header += struct.pack(">Q", n)
    header += key
    masked = bytes(b ^ key[i % 4] for i, b in enumerate(payload))
    return bytes(header) + masked


def decode_server_frames(buffer: bytes) -> tuple[list[tuple[int, bytes, bool]], bytes]:
    """Parse complete frames from `buffer`; returns (frames, remainder).
    Each frame: (opcode, payload, fin). Server frames are unmasked."""
    frames = []
    buf = buffer
    while len(buf) >= 2:
        fin = bool(buf[0] & 0x80)
        opcode = buf[0] & 0x0F
        masked = bool(buf[1] & 0x80)
        length = buf[1] & 0x7F
        offset = 2
        if length == 126:
            if len(buf) < offset + 2:
                break
            length = struct.unpack(">H", buf[offset:offset + 2])[0]
            offset += 2
        elif length == 127:
            if len(buf) < offset + 8:
                break
            length = struct.unpack(">Q", buf[offset:offset + 8])[0]
            offset += 8
        mask = b""
        if masked:
            if len(buf) < offset + 4:
                break
            mask = buf[offset:offset + 4]
            offset += 4
        if len(buf) < offset + length:
            break
        payload = buf[offset:offset + length]
        if mask:
            payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        frames.append((opcode, payload, fin))
        buf = buf[offset + length:]
    return frames, buf


def reassemble(frames: list[tuple[int, bytes, bool]]) -> list[tuple[int, bytes]]:
    out, current, opcode = [], bytearray(), None
    for op, payload, fin in frames:
        if op in (OP_TEXT, OP_BINARY):
            opcode, current = op, bytearray(payload)
        elif op == OP_CONT:
            current += payload
        elif op in (OP_PING, OP_PONG, OP_CLOSE):
            out.append((op, payload))
            continue
        if fin and opcode is not None:
            out.append((opcode, bytes(current)))
            opcode, current = None, bytearray()
    return out


def build_handshake(client: KalshiDemoClient, host: str, path: str) -> bytes:
    ts = int(time.time() * 1000)
    sig = client._sign("GET", path, ts) if client.configured else ""
    key = base64.b64encode(os.urandom(16)).decode()
    lines = [
        f"GET {path} HTTP/1.1",
        f"Host: {host}",
        "Upgrade: websocket",
        "Connection: Upgrade",
        f"Sec-WebSocket-Key: {key}",
        "Sec-WebSocket-Version: 13",
    ]
    if client.configured:
        lines += [
            f"KALSHI-ACCESS-KEY: {client.key_id}",
            f"KALSHI-ACCESS-TIMESTAMP: {ts}",
            f"KALSHI-ACCESS-SIGNATURE: {sig}",
        ]
    return ("\r\n".join(lines) + "\r\n\r\n").encode()


def subscribe_message(tickers: list[str]) -> bytes:
    msg = {"id": 1, "cmd": "subscribe",
           "params": {"channels": ["ticker", "trade"], "market_tickers": tickers}}
    return json.dumps(msg).encode()


def _as_number(v):
    """float for numbers and numeric strings; None otherwise (bools excluded)."""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        try:
            return float(v)
        except ValueError:
            return None
    return None


def rows_from_message(payload: bytes, ts: datetime | None = None) -> list[dict]:
    """Normalise a Kalshi WS message to price-time rows (pure, testable)."""
    ts = ts or datetime.now(timezone.utc)
    try:
        msg = json.loads(payload.decode("utf-8", errors="ignore"))
    except (ValueError, UnicodeDecodeError):
        return []
    rows = []
    candidates = []
    if isinstance(msg, dict):
        candidates.append(msg)
        for v in msg.values():
            if isinstance(v, dict):
                candidates.append(v)
    for m in candidates:
        ticker = m.get("market_ticker") or m.get("ticker")
        if not ticker:
            continue
        cents = None
        # Kalshi sends dollar fields as fixed-point STRINGS (e.g. "0.4800"); the
        # old isinstance(int, float) check silently dropped every such frame.
        for field in ("price_dollars", "yes_bid_dollars", "yes_ask_dollars", "last_price_dollars"):
            v = _as_number(m.get(field))
            if v is not None:
                cents = v * 100
                break
        if cents is None:
            for field in ("yes_ask", "yes_bid", "last_price", "yes_price"):
                v = m.get(field)
                if isinstance(v, (int, float)):
                    cents = v if v > 1 else v * 100
                    break
        if cents is not None:
            rows.append({
                "epoch_seconds": int(ts.timestamp()), "iso": ts.isoformat(),
                "ticker": ticker, "price_cents": cents,
                "price_usd": cents / 100, "source": "kalshi_demo_ws",
            })
    return rows


def _ws_signature(client: KalshiDemoClient, path: str, ts: int) -> str:
    """Sign '{ts}GET{path}' with the private key.

    Prefers the `cryptography` library over the PEM exactly like the
    canonical clients (the recipe proven from the GitHub Actions runner);
    falls back to the package's pure-python Ed25519 (verified against the
    reference implementation offline) when cryptography is unavailable."""
    payload = f"{ts}GET{path}".encode()
    try:
        pem = getattr(client, "private_key_b64", "") or ""
        import base64
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import (
            Ed25519PrivateKey)
        if "BEGIN" in (pem or ""):
            key = serialization.load_pem_private_key(pem.encode(), password=None)
            if isinstance(key, Ed25519PrivateKey):
                return base64.b64encode(key.sign(payload)).decode()
        # raw base64 seed form
        raw = base64.b64decode("".join(
            l for l in pem.splitlines() if "-----" not in l))
        seed = raw[:32] if len(raw) >= 32 else raw
        derived = Ed25519PrivateKey.from_private_bytes(seed)
        return base64.b64encode(derived.sign(payload)).decode()
    except Exception:
        # library absent OR key not in a cryptography-readable form —
        # fall back to the package's pure-python signer (offline-verified
        # against the reference implementation).
        return client._sign("GET", path, ts)


def select_watchlist(client: KalshiDemoClient, limit: int = 50) -> list[str]:
    """Top open non-combo markets by trailing-24h volume (unsigned REST).

    Quiet/settled markets send no ticker frames — a static watchlist of
    already-settled games collected 0 rows per run forever. Mirrors the
    proven selection in scripts/hc2c89f791f0__live_ws_tracker.py:
    status=open (settled markets subscribe silently), mve_filter=exclude,
    rank by volume_24h (fixed-point string or numeric). Raises on REST
    failure; the caller falls back to the static default."""
    markets = client.list_markets(limit=1000, status="open",
                                  mve_filter="exclude").get("markets", [])
    def _vol(m: dict) -> float:
        for key in ("volume_24h_fp", "volume_24h"):
            try:
                if m.get(key) not in (None, ""):
                    return float(m[key])
            except (TypeError, ValueError):
                continue
        return 0.0
    ranked = sorted((m for m in markets if m.get("ticker")),
                    key=_vol, reverse=True)
    return [m["ticker"] for m in ranked[:limit]]


def _ws_auth_headers(client: KalshiDemoClient, path: str) -> dict:
    """Signed handshake headers for the websockets-library transport.

    Same scheme as build_handshake: sign the BARE WS path
    ('/trade-api/ws/v2') — going through the REST helper would prefix the
    REST base path and sign '/trade-api/v2/trade-api/ws/v2' -> HTTP 401
    (the 2026-12-26 scheduled-run failures, regression-tested by
    tests/test_sh8c_ws_handshake_headers__ed3217f3.py)."""
    ts = int(time.time() * 1000)
    headers = {}
    if client.configured:
        headers = {
            "KALSHI-ACCESS-KEY": client.key_id,
            "KALSHI-ACCESS-TIMESTAMP": str(ts),
            "KALSHI-ACCESS-SIGNATURE": _ws_signature(client, path, ts),
        }
    return headers


def run_ws_loop(watchlist: list[str], seconds: int, out_path,
                client: KalshiDemoClient | None = None) -> dict:
    """Connect to the DEMO WS, subscribe, append price-time rows for
    `seconds` seconds. Any failure is returned (logged), never raised
    into the caller — cron/workflow retries are the supervisor.

    Transport: prefers the `websockets` library (the PROVEN recipe from
    scripts/hc2c89f791f0__live_ws_tracker.py, which streams live demo data
    from the GitHub Actions runner every 15 minutes; the hand-rolled
    raw-socket handshake below has never completed a connection from the
    runner — workflow ws-tracker__sh-411b692f6e42df65 had 0 successful
    runs since creation, even after the official-header fix in PR #237).
    Falls back to the raw-socket path only when the library is missing."""
    try:
        import websockets  # noqa: F401
    except ImportError:
        result = _run_raw_socket_loop(watchlist, seconds, out_path, client)
        result["transport"] = "raw-socket (websockets library unavailable)"
        return result
    result = run_ws_loop_websockets(watchlist, seconds, out_path, client)
    result.setdefault("transport", "websockets")
    if result.get("ok"):
        return result
    # The library path failed (e.g. a transient handshake 401 — observed
    # 2026-12-28 05:42Z) — fall through to the raw-socket transport, which
    # streamed 4,060 live rows from the runner on the same day. Only red
    # if BOTH transports fail.
    fallback = _run_raw_socket_loop(watchlist, seconds, out_path, client)
    fallback["transport"] = "raw-socket (fallback after websockets failure)"
    fallback["websockets_error"] = result.get("error", "")
    return fallback


def run_ws_loop_websockets(watchlist: list[str], seconds: int, out_path,
                           client: KalshiDemoClient | None = None) -> dict:
    """Stream via the websockets library with reconnect-until-budget.

    Mirrors the proven tracker recipe: connect with signed headers, send
    the subscribe frame, read until the time budget; on idle server
    closes, reconnect with a short backoff instead of ending early. A
    handshake failure (401 etc.) is returned as ok:false — the caller's
    state file records it and the workflow stays honest (exit 2)."""
    import asyncio
    import websockets
    from pathlib import Path
    from .tracker import append_price_row

    client = client or KalshiDemoClient()
    out_path = Path(out_path)
    # primary host, then the documented alternate (config.KALSHI_DEMO_WS_ALT)
    from .config import KALSHI_DEMO_WS, KALSHI_DEMO_WS_ALT
    urls = [KALSHI_DEMO_WS, KALSHI_DEMO_WS_ALT]
    deadline = time.time() + max(1, int(seconds))
    stats = {"rows": 0, "connects": 0, "reconnects": 0, "last_error": "",
             "url_used": "", "connected": False}

    def _handle(raw) -> int:
        written = 0
        payload = raw if isinstance(raw, bytes) else str(raw).encode()
        for row in rows_from_message(payload):
            if row["ticker"] in watchlist or not watchlist:
                append_price_row(out_path, row["ticker"],
                                 row["price_cents"], row["source"])
                written += 1
        return written

    async def _stream_one(url: str) -> None:
        stats["connects"] += 1
        stats["url_used"] = url
        path = urllib.parse.urlparse(url).path or "/trade-api/ws/v2"
        async with websockets.connect(
                url, additional_headers=_ws_auth_headers(client, path)) as ws:
            stats["connected"] = True  # handshake accepted
            await ws.send(subscribe_message(watchlist))
            while time.time() < deadline:
                try:
                    raw = await asyncio.wait_for(
                        ws.recv(), timeout=min(30.0, max(1.0, deadline - time.time())))
                except asyncio.TimeoutError:
                    continue
                stats["rows"] += _handle(raw)

    # Transient 401 bursts (observed 05:42Z / 06:01Z, clustering around
    # rapid re-dispatches, recovering within minutes at 05:55Z): retry
    # both URLs across 5 rounds with growing backoff before giving up.
    HANDSHAKE_ROUNDS = 5

    async def _run() -> None:
        last_handshake_error = None
        handshake_round = 0
        while time.time() < deadline:
            for url in urls:
                try:
                    await _stream_one(url)
                    return  # budget exhausted inside the stream
                except websockets.ConnectionClosed as exc:
                    stats["last_error"] = f"ConnectionClosed: {exc}"[:300]
                    stats["reconnects"] += 1
                    await asyncio.sleep(2.0)
                    break  # retry from the primary URL
                except Exception as exc:  # handshake/401/etc.
                    last_handshake_error = f"{type(exc).__name__}: {exc}"[:300]
                    stats["last_error"] = last_handshake_error
                    continue  # try the alternate URL
            else:
                # both URLs refused the handshake this round
                handshake_round += 1
                if last_handshake_error and handshake_round < HANDSHAKE_ROUNDS:
                    await asyncio.sleep(3.0 * handshake_round)
                    continue  # backoff, then retry both URLs
                if last_handshake_error:
                    raise ConnectionError(last_handshake_error)
                return

    try:
        asyncio.run(_run())
        ended = "time_budget" if stats.get("connected") else "never_connected"
        ok = bool(stats.get("connected"))
        out = {"ok": ok, "rows": stats["rows"], "ended": ended, **stats}
        if not ok and stats["last_error"]:
            out["error"] = stats["last_error"]
        return out
    except Exception as exc:
        return {"ok": False,
                "error": f"{type(exc).__name__}: {exc}"[:300],
                "rows": stats["rows"], **stats}


def _run_raw_socket_loop(watchlist: list[str], seconds: int, out_path,
                         client: KalshiDemoClient | None = None) -> dict:
    """Original raw-socket transport (kept as the no-library fallback and
    for offline unit tests of the frame codec)."""
    client = client or KalshiDemoClient()
    url = urllib.parse.urlparse(client.ws_url)
    host = url.hostname
    path = url.path or "/trade-api/ws/v2"
    try:
        ctx = ssl.create_default_context()
        raw = socket.create_connection((host, 443), timeout=15)
        sock = ctx.wrap_socket(raw, server_hostname=host)
        sock.sendall(build_handshake(client, host, path))
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}", "rows": 0}
    buf = b""
    # read handshake response headers
    try:
        while b"\r\n\r\n" not in buf:
            chunk = sock.recv(4096)
            if not chunk:
                return {"ok": False, "error": "connection closed during handshake", "rows": 0}
            buf += chunk
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}", "rows": 0}
    head, buf = buf.split(b"\r\n\r\n", 1)
    status_line = head.split(b"\r\n", 1)[0].decode(errors="ignore")
    if "101" not in status_line:
        return {"ok": False, "error": f"handshake refused: {status_line}", "rows": 0}
    sock.sendall(encode_client_frame(subscribe_message(watchlist)))
    # write rows via tracker (deferred import to avoid cycle)
    from pathlib import Path
    from .tracker import append_price_row
    out_path = Path(out_path)
    deadline = time.time() + seconds
    sock.settimeout(5)
    rows_written = 0
    pending: list[tuple[int, bytes]] = []
    while time.time() < deadline:
        try:
            chunk = sock.recv(65536)
        except socket.timeout:
            # liveness ping
            sock.sendall(encode_client_frame(b"ping", OP_PING))
            continue
        if not chunk:
            break
        frames, buf = decode_server_frames(buf + chunk)
        for opcode, payload in reassemble(frames):
            if opcode == OP_PING:
                sock.sendall(encode_client_frame(payload, OP_PONG))
            elif opcode == OP_CLOSE:
                return {"ok": True, "rows": rows_written, "ended": "server close"}
            elif opcode in (OP_TEXT, OP_BINARY):
                for row in rows_from_message(payload):
                    if row["ticker"] in watchlist or not watchlist:
                        append_price_row(out_path, row["ticker"], row["price_cents"], row["source"])
                        rows_written += 1
    try:
        sock.close()
    except OSError:
        pass
    return {"ok": True, "rows": rows_written, "ended": "time_budget"}

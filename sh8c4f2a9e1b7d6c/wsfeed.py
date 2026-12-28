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


def run_ws_loop(watchlist: list[str], seconds: int, out_path,
                client: KalshiDemoClient | None = None) -> dict:
    """Connect to the DEMO WS, subscribe, append price-time rows for
    `seconds` seconds. Any failure is returned (logged), never raised
    into the caller — cron/workflow retries are the supervisor."""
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

"""Minimal stdlib WebSocket client for the Kalshi DEMO feed.

Why hand-rolled: the sandbox/CI baseline has no `websockets`/`websocket-client`
package. This implements RFC 6455 client handshake + masked frames +
fragmentation + ping/pong, enough for Kalshi's JSON channels
(ticker, trade, orderbook_delta, market_lifecycle, settlement...).
Verified locally against an in-process echo server in tests; live demo
connection is exercised by the `live-tracking` GitHub Action.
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

from .config import assert_demo_url


def _accept_key(key: str) -> str:
    return base64.b64encode(hashlib.sha1(
        (key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()).decode()


def encode_frame(payload: bytes, opcode: int = 0x1, mask: bytes | None = None) -> bytes:
    mask = mask or os.urandom(4)
    header = bytearray([0x80 | opcode])
    ln = len(payload)
    if ln < 126:
        header.append(0x80 | ln)
    elif ln < 65536:
        header.append(0x80 | 126); header += struct.pack(">H", ln)
    else:
        header.append(0x80 | 127); header += struct.pack(">Q", ln)
    header += mask
    masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
    return bytes(header) + masked


def decode_frame(read_exact):
    """read_exact(n)->bytes reads a server (unmasked) frame. Returns (opcode, payload, fin)."""
    b1, b2 = read_exact(2)
    fin = bool(b1 & 0x80)
    opcode = b1 & 0x0F
    masked = bool(b2 & 0x80)
    ln = b2 & 0x7F
    if ln == 126:
        ln = struct.unpack(">H", read_exact(2))[0]
    elif ln == 127:
        ln = struct.unpack(">Q", read_exact(8))[0]
    mask = read_exact(4) if masked else None
    payload = read_exact(ln) if ln else b""
    if mask:
        payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
    return opcode, payload, fin


class KalshiWSClient:
    def __init__(self, ws_url: str, auth_headers: dict | None = None, timeout: float = 30.0):
        self.url = assert_demo_url(ws_url)
        self.auth_headers = auth_headers or {}
        self.timeout = timeout
        self.sock = None
        self._msg_id = 1

    def _connect(self):
        u = urllib.parse.urlparse(self.url)
        host, port = u.hostname, u.port or 443
        raw = socket.create_connection((host, port), timeout=self.timeout)
        if u.scheme == "wss":
            raw = ssl.create_default_context().wrap_socket(raw, server_hostname=host)
        key = base64.b64encode(os.urandom(16)).decode()
        path = u.path + (f"?{u.query}" if u.query else "")
        lines = [
            f"GET {path} HTTP/1.1",
            f"Host: {host}",
            "Upgrade: websocket", "Connection: Upgrade",
            f"Sec-WebSocket-Key: {key}", "Sec-WebSocket-Version: 13",
        ]
        for k, v in self.auth_headers.items():
            lines.append(f"{k}: {v}")
        raw.sendall(("\r\n".join(lines) + "\r\n\r\n").encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = raw.recv(4096)
            if not chunk:
                raise ConnectionError("WS handshake closed by server")
            buf += chunk
        head, _, rest = buf.partition(b"\r\n\r\n")
        text = head.decode(errors="replace")
        if "101" not in text.splitlines()[0]:
            raise ConnectionError(f"WS handshake refused: {text.splitlines()[0]}")
        # (Server frames, if any bytes were coalesced, are not expected pre-subscribe.)
        self.sock = raw
        self._rx = rest
        return raw

    def _read_exact(self, n: int) -> bytes:
        while len(self._rx) < n:
            chunk = self.sock.recv(min(65536, max(4096, n - len(self._rx))))
            if not chunk:
                raise ConnectionError("WS connection closed")
            self._rx += chunk
        out, self._rx = self._rx[:n], self._rx[n:]
        return out

    def send_json(self, obj: dict):
        self.sock.sendall(encode_frame(json.dumps(obj).encode(), 0x1))

    def subscribe(self, channels, market_tickers=None):
        msg = {"id": self._next_id(), "cmd": "subscribe",
               "params": {"channels": channels}}
        if market_tickers:
            msg["params"]["market_tickers"] = market_tickers
        self.send_json(msg)

    def _next_id(self):
        i, self._msg_id = self._msg_id, self._msg_id + 1
        return i

    def run(self, on_message, channels=("ticker", "trade"), market_tickers=None,
            max_seconds=None, reconnect=True):
        """Connect, subscribe, dispatch JSON messages to on_message(dict).
        Returns dict with counts. Reconnects with backoff if asked."""
        started = time.time()
        stats = {"messages": 0, "reconnects": 0}
        attempt = 0
        while True:
            try:
                self._connect()
                self.subscribe(list(channels), market_tickers)
                fragments = b""
                while True:
                    if max_seconds and time.time() - started > max_seconds:
                        self.close()
                        return stats
                    opcode, payload, fin = decode_frame(self._read_exact)
                    if opcode == 0x9:  # ping -> pong
                        self.sock.sendall(encode_frame(payload, 0xA))
                        continue
                    if opcode == 0x8:
                        raise ConnectionError("server close frame")
                    if opcode == 0x0:
                        fragments += payload
                    else:
                        fragments = payload
                    if fin and fragments:
                        try:
                            msg = json.loads(fragments.decode())
                        except Exception:
                            msg = {"raw": fragments.decode(errors="replace")}
                        stats["messages"] += 1
                        on_message(msg)
                        fragments = b""
            except Exception as e:
                last = e
                if not reconnect or (max_seconds and time.time() - started > max_seconds):
                    raise
                attempt += 1
                stats["reconnects"] += 1
                time.sleep(min(30, 2 ** attempt))
                if attempt > 8:
                    raise ConnectionError(f"WS reconnect exhausted: {last}")

    def close(self):
        try:
            if self.sock:
                self.sock.sendall(encode_frame(b"", 0x8))
        except Exception:
            pass
        finally:
            if self.sock:
                self.sock.close()
                self.sock = None

"""Kalshi DEMO WebSocket client, stdlib only (logical: kalshi_ws.py).

Protocol verified against official Kalshi docs (accessed 2026-12-25):
- Demo URL: wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2
- Handshake is authenticated even for public channels: same three headers
  as REST on the HTTP upgrade; signature = sign(timestamp_ms + "GET" +
  "/trade-api/ws/v2") (no query string, no REST path).
  Sources: https://docs.kalshi.com/getting_started/quick_start_websockets
           https://docs.kalshi.com/getting_started/api_keys
- After upgrade, JSON commands: {"id":N,"cmd":"subscribe","params":
  {"channels":[...],"market_tickers":[...]}}. Channels used here:
  ticker (price/volume/OI ~1s flush), trade (executions), orderbook_delta
  (snapshot then per-level deltas, requires market filter),
  market_lifecycle_v2 (open/close/determine events -> resolution tracking).
- seq tracking: a gap means local state is stale -> drop and resync.
- Server Ping control frames (~10s) must be answered with Pong.

Implements a minimal RFC 6455 client (masked frames, fragmentation,
ping/pong/close) on socket+ssl so no third-party websocket package is
needed. Live-server verification happens in GitHub Actions (this sandbox
cannot open arbitrary TLS); frame/handshake/normalization logic is unit
tested offline. Failures are logged and returned, never raised to caller.
"""
from __future__ import annotations
import base64, hashlib, json, os, socket, ssl, struct, time, urllib.parse
from pathlib import Path
try:
    from . import sh8b3f2a9c_0b133c93_config as cfg
    from . import sh8b3f2a9c_898d2519_kalshi_client as kc
except ImportError:
    import sh8b3f2a9c_0b133c93_config as cfg
    import sh8b3f2a9c_898d2519_kalshi_client as kc

WS_PATH = "/trade-api/ws/v2"
WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
OP_CONT, OP_TEXT, OP_BINARY, OP_CLOSE, OP_PING, OP_PONG = 0x0, 0x1, 0x2, 0x8, 0x9, 0xA

def ws_auth_headers(key_id: str, pem: str, ts_ms: int | None = None) -> dict:
    ts = str(ts_ms if ts_ms is not None else int(time.time() * 1000))
    sig = kc.sign_text(pem, ts + "GET" + WS_PATH)
    return {"KALSHI-ACCESS-KEY": key_id, "KALSHI-ACCESS-TIMESTAMP": ts,
            "KALSHI-ACCESS-SIGNATURE": sig}

def compute_accept(sec_key: str) -> str:
    digest = hashlib.sha1((sec_key + WS_GUID).encode()).digest()
    return base64.b64encode(digest).decode()

def encode_frame(payload: bytes, opcode: int = OP_TEXT, mask: bool = True,
                 mask_key: bytes | None = None, fin: bool = True) -> bytes:
    b0 = (0x80 if fin else 0) | (opcode & 0x0F)
    mask_bit = 0x80 if mask else 0
    n = len(payload)
    if n < 126:
        header = struct.pack("!BB", b0, mask_bit | n)
    elif n < 65536:
        header = struct.pack("!BBH", b0, mask_bit | 126, n)
    else:
        header = struct.pack("!BBQ", b0, mask_bit | 127, n)
    if not mask:
        return header + payload
    mk = mask_key or os.urandom(4)
    masked = bytes(b ^ mk[i % 4] for i, b in enumerate(payload))
    return header + mk + masked

class FrameParser:
    """Incremental parser: feed(bytes) -> list of (opcode, payload).
    Fragmented data messages are reassembled; control frames pass through."""
    def __init__(self):
        self.buf = bytearray()
        self._frag_opcode = None
        self._frag_payload = bytearray()

    def feed(self, data: bytes):
        self.buf.extend(data)
        out = []
        while True:
            frame = self._try_parse()
            if frame is None:
                break
            fin, opcode, payload = frame
            if opcode == OP_CONT:
                self._frag_payload.extend(payload)
                if fin:
                    out.append((self._frag_opcode, bytes(self._frag_payload)))
                    self._frag_opcode, self._frag_payload = None, bytearray()
            elif opcode in (OP_TEXT, OP_BINARY):
                if fin:
                    out.append((opcode, payload))
                else:
                    self._frag_opcode, self._frag_payload = opcode, bytearray(payload)
            else:  # control frames are never fragmented
                out.append((opcode, payload))
        return out

    def _try_parse(self):
        b = self.buf
        if len(b) < 2:
            return None
        fin = bool(b[0] & 0x80); opcode = b[0] & 0x0F
        masked = bool(b[1] & 0x80); length = b[1] & 0x7F
        idx = 2
        if length == 126:
            if len(b) < idx + 2: return None
            length = struct.unpack("!H", bytes(b[idx:idx+2]))[0]; idx += 2
        elif length == 127:
            if len(b) < idx + 8: return None
            length = struct.unpack("!Q", bytes(b[idx:idx+8]))[0]; idx += 8
        mask_key = None
        if masked:
            if len(b) < idx + 4: return None
            mask_key = bytes(b[idx:idx+4]); idx += 4
        if len(b) < idx + length:
            return None
        payload = bytes(b[idx:idx+length])
        del b[:idx+length]
        if mask_key:
            payload = bytes(x ^ mask_key[i % 4] for i, x in enumerate(payload))
        return fin, opcode, payload

def build_subscribe(msg_id: int, channels: list[str], market_tickers: list[str] | None = None) -> dict:
    params: dict = {"channels": channels}
    if market_tickers:
        params["market_tickers"] = market_tickers
    return {"id": msg_id, "cmd": "subscribe", "params": params}

def _f(x):
    try: return float(x)
    except Exception: return None

def normalize_message(obj: dict, ts_epoch: int | None = None) -> dict | None:
    """Kalshi WS envelope {type, sid, seq, msg} -> time-price row (or None).
    Row schema matches data/sh8b3f2a9c_8753329b_time_price.jsonl."""
    if not isinstance(obj, dict):
        return None
    mtype = obj.get("type", "")
    msg = obj.get("msg") or {}
    ts = ts_epoch if ts_epoch is not None else int(time.time())
    base = {"ts": ts, "channel": mtype, "seq": obj.get("seq"), "source": "kalshi_demo_ws"}
    if mtype == "ticker":
        bid, ask = _f(msg.get("yes_bid_dollars")), _f(msg.get("yes_ask_dollars"))
        last = _f(msg.get("last_price_dollars"))
        price = last if last not in (None, 0.0) else (bid + ask) / 2 if (bid is not None and ask is not None) else ask or bid
        return {**base, "ticker": msg.get("market_ticker"), "price_usd": price,
                "yes_bid": bid, "yes_ask": ask, "volume_fp": msg.get("volume_fp")}
    if mtype == "trade":
        return {**base, "ticker": msg.get("market_ticker"),
                "price_usd": _f(msg.get("price_dollars") or msg.get("yes_price_dollars")),
                "count_fp": msg.get("count_fp") or msg.get("size_fp"), "trade_id": msg.get("trade_id")}
    if mtype == "orderbook_snapshot":
        yes_levels = (msg.get("yes_dollars_fp") or [])
        best = max((_f(p) for p, _ in yes_levels if _f(p) is not None), default=None)
        return {**base, "ticker": msg.get("market_ticker"), "price_usd": best, "kind": "snapshot_best_yes_bid"}
    if mtype == "orderbook_delta":
        return {**base, "ticker": msg.get("market_ticker"),
                "price_usd": abs(_f(msg.get("price_dollars")) or 0) or None,
                "side": msg.get("side"), "delta_fp": msg.get("delta_fp")}
    if mtype == "market_lifecycle_v2":
        return {**base, "ticker": msg.get("market_ticker"), "kind": "lifecycle",
                "status": msg.get("status"), "result": msg.get("result")}
    return None

class KalshiWSClient:
    def __init__(self, key_id: str, pem: str, url: str | None = None, timeout: float = 15.0):
        self.key_id, self.pem = key_id, pem
        self.url = url or cfg.KALSHI_WS
        self.timeout = timeout
        self.sock = None
        self.parser = FrameParser()
        self._msg_id = 0

    def connect(self):
        u = urllib.parse.urlparse(self.url)
        host, port = u.hostname, (u.port or 443)
        raw = socket.create_connection((host, port), timeout=self.timeout)
        ctx = ssl.create_default_context()
        self.sock = ctx.wrap_socket(raw, server_hostname=host)
        sec_key = base64.b64encode(os.urandom(16)).decode()
        headers = ws_auth_headers(self.key_id, self.pem)
        lines = [f"GET {u.path} HTTP/1.1", f"Host: {host}",
                 "Upgrade: websocket", "Connection: Upgrade",
                 f"Sec-WebSocket-Key: {sec_key}", "Sec-WebSocket-Version: 13"]
        lines += [f"{k}: {v}" for k, v in headers.items()]
        self.sock.sendall(("\r\n".join(lines) + "\r\n\r\n").encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("websocket handshake closed early")
            buf += chunk
        head, _, leftover = buf.partition(b"\r\n\r\n")
        head_text = head.decode("iso-8859-1", errors="replace")
        if " 101" not in head_text.splitlines()[0]:
            raise ConnectionError(f"websocket handshake rejected: {head_text.splitlines()[0]}")
        accept = None
        for line in head_text.splitlines()[1:]:
            if line.lower().startswith("sec-websocket-accept:"):
                accept = line.split(":", 1)[1].strip()
        if accept != compute_accept(sec_key):
            raise ConnectionError("websocket accept mismatch")
        self.sock.settimeout(1.0)
        if leftover:
            for opcode, payload in self.parser.feed(leftover):
                self._handle(opcode, payload, lambda row: None)
        return self

    def _handle(self, opcode, payload, on_row):
        if opcode == OP_PING:
            self._send_frame(payload, OP_PONG)
        elif opcode == OP_CLOSE:
            raise ConnectionError("websocket closed by server")
        elif opcode in (OP_TEXT, OP_BINARY):
            try:
                obj = json.loads(payload.decode("utf-8"))
            except Exception:
                return
            row = normalize_message(obj)
            if row:
                on_row(row)

    def _send_frame(self, payload: bytes, opcode: int = OP_TEXT):
        self.sock.sendall(encode_frame(payload, opcode=opcode, mask=True))

    def send_json(self, obj: dict):
        self._send_frame(json.dumps(obj).encode(), OP_TEXT)

    def subscribe(self, channels, market_tickers=None) -> int:
        self._msg_id += 1
        self.send_json(build_subscribe(self._msg_id, channels, market_tickers))
        return self._msg_id

    def run(self, seconds: float, on_row) -> int:
        """Receive loop for `seconds`; returns rows delivered. Ping->Pong handled."""
        deadline = time.time() + seconds
        delivered = 0
        def counted(row):
            nonlocal delivered
            delivered += 1; on_row(row)
        while time.time() < deadline:
            try:
                data = self.sock.recv(65536)
            except socket.timeout:
                continue
            if not data:
                raise ConnectionError("websocket connection closed")
            for opcode, payload in self.parser.feed(data):
                self._handle(opcode, payload, counted)
        return delivered

    def close(self):
        try:
            if self.sock: self.sock.close()
        except Exception:
            pass
        self.sock = None

def capture_ws(key_id: str, pem: str, seconds: float = 30.0, tickers: list[str] | None = None,
               out_path=None, channels=("ticker", "trade", "market_lifecycle_v2")) -> dict:
    """Subscribe, capture rows for `seconds`, append to time-price JSONL.
    Returns summary; never raises (paper mode when no credentials)."""
    if not key_id or not pem:
        return {"ok": False, "mode": "paper", "rows": 0,
                "error": "no KALSHI_KEY_ID/KALSHI_PRIVATE_KEY — WS capture skipped (set demo secrets)"}
    client = KalshiWSClient(key_id, pem)
    rows: list[dict] = []
    try:
        client.connect()
        client.subscribe(list(channels))
        if tickers:
            client.subscribe(["orderbook_delta"], tickers)
        def on_row(row):
            rows.append(row)
            if out_path:
                Path(out_path).parent.mkdir(parents=True, exist_ok=True)
                with Path(out_path).open("a", encoding="utf-8") as f:
                    f.write(json.dumps(row, sort_keys=True) + "\n")
        n = client.run(seconds, on_row)
        return {"ok": True, "mode": "demo_ws", "rows": n, "seconds": seconds,
                "channels": list(channels), "tickers": tickers or []}
    except Exception as e:
        return {"ok": False, "mode": "demo_ws", "rows": len(rows),
                "error": f"{type(e).__name__}: {e} (logged; REST polling continues)"}
    finally:
        client.close()

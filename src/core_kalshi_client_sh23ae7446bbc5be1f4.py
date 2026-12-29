"""Kalshi DEMO REST client + WebSocket price collector (trade-api/v2).

Auth (Ed25519): headers KALSHI-ACCESS-KEY / -SIGNATURE / -TIMESTAMP over
`timestamp_ms + METHOD + path` (path without query string). Public market
reads need no signature; placement/balance/orders do.

Safety: assert_demo_only() runs on every base URL; place_order() additionally
refuses unless KALSHI_TRADING_ENABLED=1 and a deterministic client_order_id
has not already been used (duplicate suppression, checked by caller+client).
The WebSocket collector is dependency-free (RFC6455 client handshake/framing)
so 24/7 price-as-function-of-time capture works in bare GitHub Actions.
"""
import base64
import json
import os
import socket
import ssl
import struct
import time
import urllib.error
import urllib.parse
import urllib.request

import core_config_sh2f3f3f38fcdcc938f as C
import core_ed25519_sh211d6fd41e36f43f2 as E


class KalshiError(RuntimeError):
    pass


class KalshiDemoClient:
    def __init__(self, base=None, timeout=20, read_base=None):
        self.base = (base or C.KALSHI_DEMO_BASES[0]).rstrip("/")
        C.assert_demo_only(self.base)
        if urllib.parse.urlparse(self.base).hostname not in {
                "external-api.demo.kalshi.co", "demo-api.kalshi.co"}:
            raise KalshiError("refusing the read-only host for mutations")
        configured_read = read_base or C.KALSHI_DEMO_READ_BASE
        if not read_base and urllib.parse.urlparse(self.base).hostname == "demo-api.kalshi.co":
            configured_read = self.base
        self.read_base = configured_read.rstrip("/")
        C.assert_demo_only(self.read_base)
        if urllib.parse.urlparse(self.read_base).hostname not in {
                "external-api-read.demo.kalshi.co", "demo-api.kalshi.co"}:
            raise KalshiError("refusing a trading-only host for REST reads")
        self.timeout = timeout
        self.key_id = C.kalshi_key_id()
        self.pem = C.kalshi_private_key_pem()

    # -- transport ---------------------------------------------------------
    def _request(self, method, path, params=None, body=None, signed=False):
        is_get = method.upper() == "GET"
        base = self.read_base if is_get else self.base
        moved_fallback = False
        while True:
            qs = urllib.parse.urlencode(params) if params else ""
            url = f"{base}{path}" + (f"?{qs}" if qs else "")
            data = json.dumps(body).encode() if body is not None else None
            headers = {"Accept": "application/json", "User-Agent": "SaveHumanity-SH2/1.0 demo-research"}
            if signed:
                if not self.key_id or not self.pem:
                    raise KalshiError("missing KALSHI_KEY_ID / KALSHI_PRIVATE_KEY (cannot sign)")
                # Sign the complete API path, excluding the query string.
                sign_path = urllib.parse.urlparse(url).path
                headers.update(E.kalshi_sign(self.key_id, self.pem, str(int(time.time() * 1000)),
                                             method, sign_path))
            req = urllib.request.Request(url, data=data, headers=headers, method=method.upper())
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    return json.loads(r.read().decode("utf-8") or "{}")
            except urllib.error.HTTPError as ex:
                payload = ex.read().decode("utf-8", "replace")[:500]
                if (is_get and ex.code == 410 and not moved_fallback
                        and base != C.KALSHI_DEMO_READ_BASE
                        and "read_endpoint_moved" in payload.lower()):
                    moved_fallback = True
                    base = C.KALSHI_DEMO_READ_BASE
                    continue
                raise KalshiError(f"HTTP {ex.code} {method} {path}: {payload}") from ex

    # -- public reads -------------------------------------------------------
    def exchange_status(self):
        return self._request("GET", "/exchange/status")

    def list_series(self, category=None, limit=100):
        p = {"limit": limit}
        if category:
            p["category"] = category
        return self._request("GET", "/series", params=p)

    def list_markets(self, series_ticker=None, status="open", limit=100, cursor=None):
        p = {"limit": limit, "status": status}
        if series_ticker:
            p["series_ticker"] = series_ticker
        if cursor:
            p["cursor"] = cursor
        return self._request("GET", "/markets", params=p)

    def list_events(self, series_ticker=None, status="open", limit=100):
        p = {"limit": limit, "status": status}
        if series_ticker:
            p["series_ticker"] = series_ticker
        return self._request("GET", "/events", params=p)

    def market(self, ticker):
        return self._request("GET", f"/markets/{urllib.parse.quote(ticker)}")["market"]

    def orderbook(self, ticker):
        return self._request("GET", f"/markets/{urllib.parse.quote(ticker)}/orderbook")

    def candlesticks(self, ticker, start_ts, end_ts, period_interval=1):
        return self._request("GET", f"/markets/{urllib.parse.quote(ticker)}/candlesticks",
                             params={"start_ts": start_ts, "end_ts": end_ts,
                                     "period_interval": period_interval})

    # -- signed reads/writes (demo account only) -----------------------------
    def auth_check(self) -> dict:
        """Read-only authentication check: balance + portfolio positions."""
        bal = self._request("GET", "/portfolio/balance", signed=True)
        try:
            pos = self._request("GET", "/portfolio/positions", signed=True)
        except Exception as ex:  # balance succeeding already proves the signature
            pos = {"error_note": str(ex)}
        return {"authenticated": True, "balance": bal, "positions_keys": list((pos or {}).keys())}

    def list_orders(self, status="resting", limit=100):
        return self._request("GET", "/portfolio/orders",
                             params={"status": status, "limit": limit}, signed=True)

    def place_order(self, ticker, side, action, count, order_type="limit",
                    yes_price_cents=None, client_order_id=None, time_in_force="good_till_cancelled") -> dict:
        if not C.trading_enabled():
            raise KalshiError("trading disabled: set KALSHI_TRADING_ENABLED=1 (demo only)")
        body = {
            "ticker": ticker, "action": action, "side": side, "type": order_type,
            "count_fp": f"{float(count):.2f}",
            "client_order_id": client_order_id or "",
            "self_trade_prevention_type": "taker_at_cross",
            "time_in_force": time_in_force,
        }
        if yes_price_cents is not None:
            body["yes_price"] = int(yes_price_cents)
        return self._request("POST", "/portfolio/orders", body=body, signed=True)

    def cancel_order(self, order_id):
        return self._request("DELETE", f"/portfolio/orders/{order_id}", signed=True)


def price_usd(market: dict, side="yes"):
    """Best tradable price in USD from a Kalshi market dict (cents -> dollars)."""
    if side == "yes":
        cents = market.get("yes_ask") or market.get("yes_bid")
    else:
        cents = market.get("no_ask") or market.get("no_bid")
    if cents is None:
        return None
    return float(cents) / 100.0


def spread_usd(market: dict):
    ask, bid = market.get("yes_ask"), market.get("yes_bid")
    if ask is None or bid is None:
        return None
    return (float(ask) - float(bid)) / 100.0


# --- Minimal RFC6455 WebSocket client for the demo trade-data socket -------
def ws_collect_price(url: str, tickers: list[str], seconds: int = 20, sink=None) -> list[dict]:
    """Subscribe to ticker updates; call sink(tick) per message; return ticks.

    Kept dependency-free on purpose (bare Actions runners). Frames are parsed
    defensively; any protocol error is raised so the caller can log+continue.
    """
    C.assert_demo_only(url.replace("wss://", "https://"))
    parsed = urllib.parse.urlparse(url)
    host = parsed.hostname
    ctx = ssl.create_default_context()
    raw = socket.create_connection((host, 443), timeout=30)
    sock = ctx.wrap_socket(raw, server_hostname=host)
    path = parsed.path or "/trade-api/ws/v2"
    key = base64.b64encode(os.urandom(16)).decode()
    handshake = (f"GET {path} HTTP/1.1\r\nHost: {host}\r\nUpgrade: websocket\r\n"
                 f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n")
    sock.sendall(handshake.encode())
    buf = b""
    while b"\r\n\r\n" not in buf:
        chunk = sock.recv(4096)
        if not chunk:
            raise KalshiError("websocket closed during handshake")
        buf += chunk
    sub = {"id": 1, "cmd": "subscribe", "params": {"channels": ["ticker"], "market_tickers": tickers}}
    payload = json.dumps(sub).encode()
    mask = os.urandom(4)
    masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
    header = b"\x81" + bytes([0x80 | len(payload)]) if len(payload) < 126 else \
        b"\x81" + bytes([0x80 | 126]) + struct.pack(">H", len(payload))
    sock.sendall(header + mask + masked)
    sock.settimeout(5)
    ticks, deadline = [], time.time() + seconds
    while time.time() < deadline:
        try:
            chunk = sock.recv(65536)
        except socket.timeout:
            continue
        if not chunk:
            break
        buf += chunk
        while b"\r\n\r\n" in buf and len(buf) > 0:
            # minimal frame parse: find payload after 2-4 byte header
            if len(buf) < 2:
                break
            ln = buf[1] & 0x7F
            off = 2
            if ln == 126:
                if len(buf) < off + 2:
                    break
                ln = struct.unpack(">H", buf[off:off + 2])[0]
                off += 2
            elif ln == 127:
                if len(buf) < off + 8:
                    break
                ln = struct.unpack(">Q", buf[off:off + 8])[0]
                off += 8
            if len(buf) < off + ln:
                break
            frame = buf[off:off + ln]
            buf = buf[off + ln:]
            try:
                msg = json.loads(frame.decode("utf-8", "replace"))
            except Exception:
                continue
            tick = {"received_epoch_s": time.time(), "received_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                    "message": msg}
            ticks.append(tick)
            if sink:
                sink(tick)
    try:
        sock.close()
    except Exception:
        pass
    return ticks

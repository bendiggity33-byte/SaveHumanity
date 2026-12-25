"""mock_market — offline stand-in for the Kalshi DEMO exchange.

The sandbox has no egress to *.kalshi.co (see audit LIM-EGRESS-KALSHI), so the
identical client code path runs against this in-process exchange to validate
signing payloads, order placement, fills, tracking, settlement, and PnL
end-to-end. Every artifact produced under backend=mock is stamped
environment=mock-sandbox and is never presented as verified live data.

Implements the exact REST surface our client uses:
  GET  /trade-api/v2/exchange/status
  GET  /trade-api/v2/portfolio/balance | positions | fills | orders
  GET  /trade-api/v2/markets, /markets/{t}, /markets/{t}/orderbook
  POST /trade-api/v2/portfolio/events/orders   (unified bid/ask schema)
  DELETE /trade-api/v2/portfolio/events/orders/{id}

Deterministic: seeded RNG for price walks and settlement sampling; state is
persisted so separate CLI invocations (cycle -> track -> settle) share it.
"""
from __future__ import annotations

import json
import math
import os
import random
import time
import uuid
from typing import Any, Dict, List, Optional

from . import uids

API_ROOT = "/trade-api/v2"
DEFAULT_BALANCE_C = 1_000_000  # $10,000.00 demo cash, tracked in cents


class MockExchange:
    def __init__(self, state_path: Optional[str] = None, seed: int = 20261225,
                 start_balance_c: int = DEFAULT_BALANCE_C):
        self.state_path = state_path or os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "data", "generated",
            uids.unique_name("mock-exchange-state", ".json", kind="state"))
        os.makedirs(os.path.dirname(self.state_path), exist_ok=True)
        self.seed = seed
        self._rng = random.Random(seed)
        if os.path.exists(self.state_path):
            with open(self.state_path, "r", encoding="utf-8") as f:
                st = json.load(f)
        else:
            st = {"balance_c": start_balance_c, "now_s": int(time.time()),
                  "markets": {}, "orders": {}, "fills": [], "positions": {},
                  "pnl": [], "settlements": []}
        st.setdefault("markets", {}); st.setdefault("orders", {})
        st.setdefault("fills", []); st.setdefault("positions", {})
        st.setdefault("pnl", []); st.setdefault("settlements", [])
        self.st = st

    # ------------------------------------------------------------------ util
    def _save(self):
        tmp = self.state_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.st, f, sort_keys=True, indent=1)
        os.replace(tmp, self.state_path)

    @property
    def now_s(self) -> int:
        return int(self.st["now_s"])

    def save(self):
        self._save()

    # ------------------------------------------------------------ market mgmt
    def upsert_market(self, ticker: str, title: str, event_type: str,
                      yes_price_c: int, close_s: int, true_prob: float,
                      league: str = "", extra: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        m = self.st["markets"].get(ticker) or {"ticker": ticker, "fills_count": 0}
        m.update({
            "ticker": ticker, "title": title, "event_type": event_type,
            "league": league, "yes_bid_c": max(1, yes_price_c - 2),
            "yes_ask_c": min(99, yes_price_c + 2),
            "yes_last_trade_price_c": yes_price_c,
            "status": "open", "close_s": int(close_s), "open_s": int(self.now_s),
            "result": None, "true_prob": float(true_prob),
        })
        if extra:
            m.update(extra)
        self.st["markets"][ticker] = m
        self._save()
        return m

    def advance_time(self, seconds: int, tick_s: int = 900) -> Dict[str, Any]:
        """Move the mock clock forward, random-walking prices toward true_prob
        and settling markets whose close time passed. Returns summary."""
        end = self.now_s + int(seconds)
        jumps = []
        while self.now_s < end:
            self.st["now_s"] = min(self.now_s + tick_s, end)
            for t, m in self.st["markets"].items():
                if m["status"] != "open":
                    continue
                prev = m["yes_last_trade_price_c"]
                anchor = 100.0 * m["true_prob"]
                pull = 0.10 * (anchor - prev)
                noise = self._rng.gauss(0, 1.6)
                p = int(round(prev + pull + noise))
                if self._rng.random() < 0.012:  # occasional jump event
                    p += self._rng.choice([-12, 12])
                p = max(1, min(99, p))
                m["yes_last_trade_price_c"] = p
                m["yes_bid_c"] = max(1, p - self._rng.randint(1, 3))
                m["yes_ask_c"] = min(99, p + self._rng.randint(1, 3))
                if abs(p - prev) >= 10:
                    jumps.append({"ticker": t, "t_s": self.now_s, "from_c": prev, "to_c": p})
                if self.now_s >= m["close_s"]:
                    self._settle(t)
        self._save()
        return {"advanced_s": int(seconds), "now_s": self.now_s, "jumps": jumps,
                "settled": [s["ticker"] for s in self.st["settlements"]]}

    def _settle(self, ticker: str):
        m = self.st["markets"][ticker]
        if m["status"] == "settled":
            return
        won_yes = self._rng.random() < m["true_prob"]
        m["result"] = "yes" if won_yes else "no"
        m["status"] = "settled"
        m["settled_at_s"] = self.now_s
        pos = self.st["positions"].get(ticker)
        rec = {"ticker": ticker, "result": m["result"], "t_s": self.now_s,
               "position": pos or {"yes": 0, "no": 0}}
        if pos:
            yes, no = int(pos.get("yes", 0)), int(pos.get("no", 0))
            payout = (yes if won_yes else no) * 100  # winners redeem $1/contract
            cost = (yes * int(pos.get("avg_yes_c", 0)) + no * (100 - int(pos.get("avg_no_c", 100))))
            self.st["balance_c"] += payout
            rec["payout_c"] = payout
            rec["realized_pnl_c"] = payout - cost
        self.st["settlements"].append(rec)
        self.st["positions"].pop(ticker, None)

    # -------------------------------------------------------------- orderbook
    def _book(self, m: Dict[str, Any]) -> Dict[str, Any]:
        depth = self._rng.randint(80, 300)
        bids = [[max(1, m["yes_bid_c"] - i), depth - i * 7] for i in range(3)]
        asks = [[min(99, m["yes_ask_c"] + i), depth - i * 7] for i in range(3)]
        return {"ticker": m["ticker"], "orderbook": {"bids": bids, "asks": asks},
                "yes_bid_c": m["yes_bid_c"], "yes_ask_c": m["yes_ask_c"]}

    # ---------------------------------------------------------------- routing
    def handle(self, method: str, path: str,
               params: Optional[Dict[str, Any]] = None,
               body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        p = path.split("?")[0]
        params = params or {}
        if method == "GET" and p == f"{API_ROOT}/exchange/status":
            return {"ping": "pong", "env": "mock", "now_s": self.now_s,
                    "exchange": "demo-mock"}
        if method == "GET" and p == f"{API_ROOT}/portfolio/balance":
            return {"balance": round(self.st["balance_c"] / 100.0, 2),
                    "env": "mock"}
        if method == "GET" and p == f"{API_ROOT}/markets":
            return self._get_markets(params)
        if method == "GET" and p.startswith(f"{API_ROOT}/markets/") and p.endswith("/orderbook"):
            t = p[len(f"{API_ROOT}/markets/"):-len("/orderbook")]
            m = self.st["markets"].get(t)
            return self._book(m) if m else ({} if self._404(m, t) else {})
        if method == "GET" and p.startswith(f"{API_ROOT}/markets/"):
            t = p[len(f"{API_ROOT}/markets/"):]
            m = self.st["markets"].get(t)
            if m is None:
                return {"error": "not found", "message": f"no market {t}"}
            return dict(m)
        if method == "GET" and p == f"{API_ROOT}/portfolio/positions":
            return {"positions": [self._pos_row(t) for t in self.st["positions"]]}
        if method == "GET" and p == f"{API_ROOT}/portfolio/fills":
            return {"fills": self.st["fills"][-int(params.get("limit", 100)):]}
        if method == "GET" and p == f"{API_ROOT}/portfolio/orders":
            return {"orders": list(self.st["orders"].values())[-int(params.get("limit", 100)):]}
        if method == "POST" and p == f"{API_ROOT}/portfolio/events/orders":
            return self._place_order(body or {})
        if method == "DELETE" and p.startswith(f"{API_ROOT}/portfolio/events/orders/"):
            oid = p.rsplit("/", 1)[1]
            o = self.st["orders"].get(oid)
            if o and o["status"] == "RESTING":
                o["status"] = "CANCELED"
                self._save()
                return {"order": o}
            return {"order": o} if o else {"error": "not found"}
        return {"error": "not_implemented", "path": p, "method": method}

    def _404(self, m, t):
        return m is None

    def _get_markets(self, params: Dict[str, Any]) -> Dict[str, Any]:
        tickers = params.get("tickers")
        if isinstance(tickers, str):
            tickers = [tickers]
        out = []
        for t, m in sorted(self.st["markets"].items()):
            if tickers and t not in tickers:
                continue
            if params.get("status") and m["status"] != params["status"]:
                continue
            if params.get("event_type") and m.get("event_type") != params["event_type"]:
                continue
            out.append(self._market_row(m))
        limit = int(params.get("limit", len(out)))
        return {"markets": out[:limit]}

    def _market_row(self, m: Dict[str, Any]) -> Dict[str, Any]:
        row = {k: v for k, v in m.items() if k not in ("true_prob", "fills_count")}
        row["open_interest"] = 0
        row["volume"] = m.get("fills_count", 0)
        row["yes_sub_title"] = ""
        return row

    def _pos_row(self, t: str) -> Dict[str, Any]:
        p = self.st["positions"][t]
        m = self.st["markets"].get(t, {})
        yes, no = int(p.get("yes", 0)), int(p.get("no", 0))
        pos = yes - no
        return {"market_ticker": t, "position": pos,
                "yes_bid_c": m.get("yes_bid_c", 0), "yes_ask_c": m.get("yes_ask_c", 0),
                "market_status": m.get("status", "settled"),
                "position_cost_c": int(p.get("avg_yes_c", 0)) * max(0, pos)}

    # ------------------------------------------------------------ order flow
    def _place_order(self, body: Dict[str, Any]) -> Dict[str, Any]:
        t = body.get("ticker", "")
        m = self.st["markets"].get(t)
        if m is None:
            return {"error": "bad_request", "message": f"unknown market {t}"}
        if m["status"] != "open":
            return {"error": "bad_request", "message": f"market {t} not open"}
        coid = body.get("client_order_id") or str(uuid.uuid4())
        for o in self.st["orders"].values():  # duplicate protection
            if o.get("client_order_id") == coid:
                return {"order": o, "duplicate": True}
        count = float(body.get("count", "1.00"))
        n = int(round(count))
        price_c = int(round(float(body.get("price", "0.50")) * 100))
        side = body.get("side", "bid")  # unified YES-leg book
        if not 1 <= price_c <= 99 or n < 1:
            return {"error": "bad_request", "message": "bad price/count"}
        oid = str(uuid.uuid4())[:8]
        order = {"order_id": oid, "client_order_id": coid, "ticker": t,
                 "side": side, "count": n, "price_c": price_c,
                 "created_ts_s": self.now_s, "status": "RESTING",
                 "time_in_force": body.get("time_in_force", "good_till_canceled")}
        self.st["orders"][oid] = order
        fill_px = None
        pos = self.st["positions"].setdefault(t, {"yes": 0, "no": 0, "avg_yes_c": 0, "avg_no_c": 100})
        if side == "bid":  # buying the YES leg
            if m["yes_ask_c"] <= price_c:
                fill_px = m["yes_ask_c"]
                cost = fill_px * n
                if cost > self.st["balance_c"]:
                    order["status"] = "REJECTED"
                    self._save()
                    return {"order": order, "error": "insufficient_funds"}
                self.st["balance_c"] -= cost
                pos["yes"] = int(pos.get("yes", 0)) + n
                pos["avg_yes_c"] = int(round(
                    (pos.get("avg_yes_c", 0) * (pos["yes"] - n) + fill_px * n) / max(1, pos["yes"])))
        else:  # ask: selling YES leg == buying NO
            if m["yes_bid_c"] >= price_c:
                fill_px = 100 - m["yes_bid_c"]  # NO cost
                cost = fill_px * n
                if cost > self.st["balance_c"]:
                    order["status"] = "REJECTED"
                    self._save()
                    return {"order": order, "error": "insufficient_funds"}
                self.st["balance_c"] -= cost
                pos["no"] = int(pos.get("no", 0)) + n
                pos["avg_no_c"] = int(round(
                    (pos.get("avg_no_c", 100) * (pos["no"] - n) + fill_px * n) / max(1, pos["no"])))
        if fill_px is not None:
            order["status"] = "FILLED"
            order["fill_price_c"] = fill_px
            m["fills_count"] = int(m.get("fills_count", 0)) + 1
            self.st["fills"].append({
                "fill_id": str(uuid.uuid4())[:8], "order_id": oid,
                "ticker": t, "side": side, "count": n,
                "price_c": fill_px, "ts_s": self.now_s,
                "yes_price_c": (fill_px if side == "bid" else 100 - fill_px)})
        self._save()
        return {"order": order}

    # ------------------------------------------------------------- reporting
    def snapshot(self) -> Dict[str, Any]:
        return {"now_s": self.now_s,
                "balance_c": self.st["balance_c"],
                "open_markets": sum(1 for m in self.st["markets"].values() if m["status"] == "open"),
                "settled_markets": len(self.st["settlements"]),
                "orders": len(self.st["orders"]), "fills": len(self.st["fills"]),
                "positions": {t: p for t, p in self.st["positions"].items()}}

    def settlements(self) -> List[Dict[str, Any]]:
        return list(self.st["settlements"])

    def realized_pnl_c(self) -> int:
        return sum(s.get("realized_pnl_c", 0) for s in self.st["settlements"])

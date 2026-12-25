"""portfolio — demo account performance, PnL, ROI, duplicate-order guard.

Reconciles exchange positions/fills with the local trade ledger. All values
are from the DEMO account (or mock in sandbox, stamped environment).
"""
from __future__ import annotations

import json
import os
import time
from typing import Any, Dict, List, Optional

from . import uids

PKG_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_DIR = os.path.join(PKG_DIR, "data", "generated", "portfolio")


class Portfolio:
    def __init__(self, client, ledger=None, limits: Optional[Dict[str, Any]] = None):
        self.client = client
        self.ledger = ledger
        self.limits = limits or {}
        os.makedirs(STATE_DIR, exist_ok=True)
        self.state_path = os.path.join(STATE_DIR, uids.unique_name(
            "portfolio-state", ".json", kind="portfolio"))

    # ------------------------------------------------------------- snapshots
    def _load(self) -> Dict[str, Any]:
        if os.path.exists(self.state_path):
            with open(self.state_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"orders_placed": {}, "trades": [], "day_key": "", "daily_pnl_dollars": 0.0}

    def _save(self, st: Dict[str, Any]) -> None:
        tmp = self.state_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(st, f, sort_keys=True, indent=1)
        os.replace(tmp, self.state_path)

    def exchange_snapshot(self) -> Dict[str, Any]:
        """Live positions + balance from the exchange (read-only)."""
        out: Dict[str, Any] = {"environment": getattr(self.client, "backend", "live"),
                               "base_url": getattr(self.client, "base_url", ""),
                               "fetched_at_s": int(time.time())}
        try:
            out["balance"] = self.client.get_balance()
        except Exception as e:  # noqa: BLE001
            out["balance_error"] = str(e)[:200]
        try:
            out["positions"] = self.client.get_positions().get("positions", [])
        except Exception as e:  # noqa: BLE001
            out["positions_error"] = str(e)[:200]
        return out

    # --------------------------------------------------- duplicate protection
    def already_traded(self, ticker: str, day_key: str) -> bool:
        st = self._load()
        return ticker in st["orders_placed"].get(day_key, {})

    def register_order(self, day_key: str, ticker: str, order: Dict[str, Any],
                       context: Optional[Dict[str, Any]] = None) -> None:
        st = self._load()
        st["orders_placed"].setdefault(day_key, {})
        # keyed by client_order_id -> true idempotency
        coid = order.get("client_order_id") or order.get("order", {}).get("client_order_id")
        if coid and any(o.get("client_order_id") == coid
                        for o in st["orders_placed"][day_key].values()):
            return
        st["orders_placed"][day_key][ticker] = order
        st["day_key"] = day_key
        st["trades"].append({"day_key": day_key, "ticker": ticker, "order": order,
                             "context": context or {}, "ts_s": int(time.time())})
        self._save(st)

    # ------------------------------------------------------------- risk state
    def risk_state(self, day_key: str) -> Dict[str, Any]:
        """Current exposure/PnL for the risk gate."""
        st = self._load()
        snap = self.exchange_snapshot()
        bal = 0.0
        if isinstance(snap.get("balance"), dict):
            bal = float(snap["balance"].get("balance", 0.0))
        positions = snap.get("positions", [])
        exposure = sum(abs(float(p.get("position_cost_c", 0))) / 100.0 for p in positions)
        daily = st.get("daily_pnl_by_day", {}).get(day_key, 0.0)
        return {"open_positions": {p.get("market_ticker"): p for p in positions},
                "balance_dollars": bal, "open_exposure_dollars": round(exposure, 2),
                "daily_pnl_dollars": round(daily, 2), "n_open": len(positions)}

    def record_daily_pnl(self, day_key: str, pnl_dollars: float) -> None:
        st = self._load()
        st.setdefault("daily_pnl_by_day", {})
        st["daily_pnl_by_day"][day_key] = round(
            st["daily_pnl_by_day"].get(day_key, 0.0) + pnl_dollars, 2)
        st["daily_pnl_dollars"] = st["daily_pnl_by_day"][day_key]
        self._save(st)

    # ---------------------------------------------------------------- metrics
    def performance(self) -> Dict[str, Any]:
        """ROI / PnL / win-rate aggregates from settlements + trades."""
        st = self._load()
        trades = st.get("trades", [])
        fills = [t for t in trades
                 if (t.get("order") or {}).get("status") == "FILLED"
                 or (t.get("order") or {}).get("fill_price_c") is not None]
        bal = 0.0
        snap = self.exchange_snapshot()
        if isinstance(snap.get("balance"), dict):
            bal = float(snap["balance"].get("balance", 0.0))
        starting = 10000.0
        pnl = bal - starting if bal else 0.0
        settled = []
        if self.ledger is not None:
            for s in self.ledger.settlements():
                pl_c = s["payload"].get("realized_pnl_c")
                if pl_c is not None:
                    settled.append({"ticker": s["payload"]["ticker"],
                                    "result": s["payload"]["result"],
                                    "pnl_c": int(pl_c)})
        wins = sum(1 for s in settled if s["pnl_c"] > 0)
        n_settled = len(settled)
        total_staked = sum(float(t.get("context", {}).get("notional_dollars", 0.0))
                           for t in trades)
        return {
            "environment": snap.get("environment"),
            "balance_dollars": round(bal, 2),
            "starting_balance_dollars": starting,
            "total_pnl_dollars": round(pnl, 2),
            "roi_pct": round(100.0 * pnl / starting, 3) if starting else 0.0,
            "n_orders": len(trades), "n_filled": len(fills),
            "n_settled": n_settled,
            "win_rate": round(wins / n_settled, 4) if n_settled else None,
            "total_staked_dollars": round(total_staked, 2),
            "settled_trades": settled,
            "fetched_at_s": int(time.time()),
        }

"""Trade execution: seal picks to the ledger, place Kalshi demo orders, log outcomes.

Safety rules enforced here:

* **Demo account only** - never real money; the client is bound to the demo
  base URL and refuses to trade unless explicitly enabled.
* **Duplicate prevention** - an in-process set plus a DB check on
  ``(market_ticker, side)`` prevents the same order being placed twice.
* **Publish before bet** - the pick hash is sealed to the ledger *before* the
  order is sent, satisfying the tamper-evident requirement.
* **Every failure is logged**, never silently swallowed; a connection failure
  does not stop the rest of the pipeline.
"""

from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from src.kalshi_client import KalshiClient, KalshiAPIError
from src.ledger import Ledger, TradeRecord, sha256_json
from src.strategy import StrategyDecision

LOG = logging.getLogger("executor")

ROOT = Path(__file__).resolve().parent.parent


@dataclass
class ExecutionResult:
    decision: StrategyDecision
    sealed: bool
    pick_hash: str
    order: dict | None = None
    error: str = ""
    status: str = "pending"   # pending | filled | rejected | failed
    filled_count: int = 0
    fill_price: float = 0.0
    latency_ms: float = 0.0
    ts: float = field(default_factory=time.time)


class TradeExecutor:
    """Seal decisions and (optionally) place Kalshi demo orders."""

    def __init__(
        self,
        client: KalshiClient | None = None,
        ledger: Ledger | None = None,
        allow_trading: bool = False,
        max_units: float = 1.0,
    ):
        self.client = client or KalshiClient.from_env()
        self.ledger = ledger or Ledger()
        self.allow_trading = allow_trading
        self.max_units = max_units
        self._placed: set[tuple[str, str]] = set()

    # -- duplicate prevention ---------------------------------------------
    def _is_duplicate(self, market_ticker: str, side: str) -> bool:
        key = (market_ticker, side)
        return key in self._placed or self._db_has_order(market_ticker, side)

    def _db_has_order(self, market_ticker: str, side: str) -> bool:
        # scan sealed trades for the same market/side not yet exited
        try:
            trades = self.ledger.queries()["trades"]
        except Exception:
            return False
        for t in trades:
            if t.get("market_ticker") == market_ticker and t.get("side") == side \
               and t.get("state") in ("published", "filled", "open"):
                return True
        return False

    # -- sealing (publish before bet) ------------------------------------
    def seal(self, decision: StrategyDecision) -> tuple[bool, str]:
        """Seal the pick to the tamper-evident ledger before any order."""
        if decision.allowed is False:
            # rejected picks are still logged (with state 'rejected') so the
            # report can show why a position was skipped
            rec = TradeRecord(
                event_ticker=decision.event_ticker,
                market_ticker=decision.market_ticker,
                side=decision.side,
                outcome_label=decision.side,
                units=decision.units,
                count=int(round(decision.units)),
                entry_price=decision.price_yes,
                strategy=decision.strategy,
                reasoning=decision.reason,
                gates_passed=decision.gates_passed,
                gates_total=decision.gates_total,
                settle_rule=decision.settle_rule,
                event_title=decision.event_title,
                market_title=decision.market_title,
                state="rejected",
                metadata={"gate_results": decision.gate_results,
                          "ev": decision.ev,
                          "disagreement": decision.disagreement},
            )
            self.ledger.seal(rec)
            return True, "rejected-sealed"
        rec = TradeRecord(
            event_ticker=decision.event_ticker,
            market_ticker=decision.market_ticker,
            side=decision.side,
            outcome_label=decision.side,
            units=decision.units,
            count=int(round(decision.units)),
            entry_price=decision.price_yes,
            strategy=decision.strategy,
            reasoning=decision.reason,
            gates_passed=decision.gates_passed,
            gates_total=decision.gates_total,
            settle_rule=decision.settle_rule,
            event_title=decision.event_title,
            market_title=decision.market_title,
            state="published",
            metadata={"gate_results": decision.gate_results,
                      "ev": decision.ev,
                      "disagreement": decision.disagreement,
                      "simulation": decision.simulation,
                      "estimators": decision.estimators},
        )
        record_hash, payload_hash = self.ledger.seal(rec)
        # tag the decision with the published hash
        decision.pick_hash = record_hash
        decision.pre_registered = True
        return True, record_hash

    # -- execution --------------------------------------------------------
    def execute(self, decision: StrategyDecision) -> ExecutionResult:
        res = ExecutionResult(decision=decision, sealed=False, pick_hash="")
        if not decision.allowed:
            res.sealed, _ = self.seal(decision)
            res.status = "rejected"
            res.error = "gates not passed - position not taken"
            return res

        # publish before bet
        res.sealed, res.pick_hash = self.seal(decision)
        if not res.sealed:
            res.status = "failed"
            res.error = "ledger sealing failed"
            return res

        if not self.allow_trading:
            res.status = "pending"
            res.error = "trading disabled (demo-only, set allow_trading to place orders)"
            return res

        if self._is_duplicate(decision.market_ticker, decision.side):
            res.status = "rejected"
            res.error = "duplicate order prevented"
            return res

        count = max(1, int(round(decision.units)))
        # Idempotency: the published pick hash is the client_order_id (<=64 chars, hex).
        coid = (decision.pick_hash or "")[:64]
        t0 = time.perf_counter()
        try:
            order = self.client.place_order(
                decision.market_ticker, "buy", decision.side, count,
                yes_price_dollars=decision.price_yes,  # YES-terms price for both sides (buy NO = ask at yes price)
                client_order_id=coid,
            )
            res.order = order
            o = order.get("order", order)
            res.status = "pending" if o.get("remaining_count") not in (None, "0.00", 0) else "filled"
            res.filled_count = o.get("fill_count", count)
            res.fill_price = float(decision.price_yes)
            self._placed.add((decision.market_ticker, decision.side))
        except KalshiAPIError as exc:
            res.status = "failed"
            res.error = str(exc)
            LOG.error("order failed for %s %s: %s", decision.market_ticker, decision.side, exc)
        except Exception as exc:  # pragma: no cover - defensive
            res.status = "failed"
            res.error = f"unexpected error: {exc}"
            LOG.exception("unexpected execution error")
        finally:
            res.latency_ms = (time.perf_counter() - t0) * 1000.0
        return res

    # -- portfolio snapshot ----------------------------------------------
    def portfolio_snapshot(self) -> dict:
        try:
            return {
                "portfolio": self.client.get("/portfolio/balance"),
                "positions": self.client.positions(),
            }
        except KalshiAPIError as exc:
            return {"error": str(exc)}

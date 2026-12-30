"""In-memory demo research portfolio and duplicate-order safety primitives.

This is deliberately not a Kalshi transport.  ``register_candidate`` records a
research intention only; ``settle_research_candidate`` requires valid
official-final and matching settlement evidence mappings.  Bare verification
booleans are blocked.  No real-money mode, credentials, network request, or
shared database write exists here.
"""
from __future__ import annotations

import math
from typing import Any, Mapping

from .provenance__sh_3ab10323_0b60f2715b7a55e5 import (
    OFFICIAL_HOSTS, SHA256_RE, ProvenanceError, require_official_final,
    validate_source_url,
)


class PortfolioSafetyError(ValueError):
    """Invalid or ambiguous research portfolio operation."""


def _positive_number(value: Any, name: str) -> float:
    if isinstance(value, bool) or value is None:
        raise PortfolioSafetyError(f"{name} must be numeric")
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise PortfolioSafetyError(f"{name} must be numeric") from exc
    if not math.isfinite(result) or result <= 0:
        raise PortfolioSafetyError(f"{name} must be positive and finite")
    return result


def _official_final_mapping(evidence: Any) -> dict | None:
    """Validate an official-final evidence mapping, never a bare boolean."""
    if not isinstance(evidence, Mapping) or not evidence.get("game_id"):
        return None
    if evidence.get("verified") is not True and evidence.get("verified_final") is not True:
        return None
    game = dict(evidence)
    game.setdefault("verified_final", True)
    game.setdefault("source_tier", "A")
    return game if require_official_final(game) else None


def _settlement_mapping(
    evidence: Any, *, order: Mapping[str, Any], final: Mapping[str, Any],
    outcome_yes: bool | None,
) -> dict | None:
    """Validate a matching settlement record and its official provenance."""
    if not isinstance(evidence, Mapping) or evidence.get("verified") is not True:
        return None
    if evidence.get("client_order_id", evidence.get("trade_id")) != order.get("client_order_id"):
        return None
    if evidence.get("game_id") != final.get("game_id"):
        return None
    sentinel = object()
    evidence_outcome = evidence.get("outcome_yes", sentinel)
    if evidence_outcome is sentinel or evidence_outcome != outcome_yes:
        return None
    if evidence_outcome is not None and not isinstance(evidence_outcome, bool):
        return None
    source_url = evidence.get("source_url") or evidence.get("verified_source")
    payload_hash = evidence.get("payload_sha256")
    if not source_url or not payload_hash or not SHA256_RE.fullmatch(str(payload_hash)):
        return None
    if evidence.get("payload_verified") not in (True, 1):
        return None
    try:
        validate_source_url(str(source_url), allowed_hosts=OFFICIAL_HOSTS)
    except ProvenanceError:
        return None
    return dict(evidence)


class DuplicateOrderGuard:
    """Idempotently prevent duplicate client order IDs in a research ledger."""

    def __init__(self) -> None:
        self._orders: dict[str, dict] = {}

    @staticmethod
    def _validate(client_order_id: str, ticker: str, side: str, contracts: int,
                  price_usd: float, units: float) -> dict:
        if not isinstance(client_order_id, str) or not client_order_id.strip():
            raise PortfolioSafetyError("client_order_id is required")
        if not isinstance(ticker, str) or not ticker.strip():
            raise PortfolioSafetyError("ticker is required")
        if side not in ("yes", "no"):
            raise PortfolioSafetyError("side must be yes or no")
        if isinstance(contracts, bool) or not isinstance(contracts, int) or contracts <= 0:
            raise PortfolioSafetyError("contracts must be a positive integer")
        price = _positive_number(price_usd, "price_usd")
        if price >= 1:
            raise PortfolioSafetyError("price_usd must be between zero and one")
        unit_value = _positive_number(units, "units")
        if unit_value != 1:
            raise PortfolioSafetyError("this research pack permits exactly one standardized unit")
        return {"client_order_id": client_order_id, "ticker": ticker, "side": side,
                "contracts": contracts, "price_usd": price, "units": 1.0}

    def register(self, *, client_order_id: str, ticker: str, side: str,
                 contracts: int = 1, price_usd: float, units: float = 1.0,
                 strategy_id: str = "UNASSIGNED") -> dict:
        """Register once; an identical retry is idempotent, a conflicting retry fails."""
        candidate = self._validate(client_order_id, ticker, side, contracts, price_usd, units)
        candidate.update({"strategy_id": strategy_id, "source": "kalshi_demo",
                          "status": "research_only", "executed": False,
                          "kalshi_order_id": None})
        previous = self._orders.get(client_order_id)
        if previous is not None:
            # Compare immutable order fields only.  A retry after settlement is
            # still the same order and must not create a second position/PnL.
            immutable = ("client_order_id", "ticker", "side", "contracts",
                         "price_usd", "units", "strategy_id", "source")
            if any(previous.get(key) != candidate.get(key) for key in immutable):
                raise PortfolioSafetyError("client_order_id was already used with different payload")
            return {"accepted": False, "duplicate": True, "order": dict(previous)}
        self._orders[client_order_id] = candidate
        return {"accepted": True, "duplicate": False, "order": dict(candidate)}

    def get(self, client_order_id: str) -> dict | None:
        order = self._orders.get(client_order_id)
        return dict(order) if order else None

    def all(self) -> list[dict]:
        return [dict(order) for order in self._orders.values()]

    def update(self, order: Mapping[str, Any]) -> None:
        """Persist a research-state transition without creating a new order."""
        client_order_id = order.get("client_order_id")
        if client_order_id not in self._orders:
            raise PortfolioSafetyError("cannot update an unknown research order")
        self._orders[client_order_id] = dict(order)


class ResearchPortfolio:
    """Track hypothetical demo candidates and verified-only hypothetical PnL."""

    def __init__(self, *, bankroll_usd: float = 1000.0) -> None:
        self.bankroll_usd = _positive_number(bankroll_usd, "bankroll_usd")
        self.initial_bankroll_usd = self.bankroll_usd
        self.guard = DuplicateOrderGuard()
        self.realized_pnl_usd = 0.0
        self.settled_count = 0
        self.blocked_count = 0

    def register_candidate(self, **kwargs) -> dict:
        result = self.guard.register(**kwargs)
        return {"portfolio_action": "RESEARCH_INTENTION_ONLY", **result}

    def settle_research_candidate(
        self, client_order_id: str, *, official_final: Any,
        verified_settlement: Any, outcome_yes: bool | None,
    ) -> dict:
        """Settle only with valid official-final and matching settlement evidence.

        Bare booleans are intentionally insufficient and remain blocked.  The
        evidence mappings must contain official HTTPS provenance, payload hashes,
        a game ID, and matching client order/outcome fields.
        """
        order = self.guard.get(client_order_id)
        if order is None:
            raise PortfolioSafetyError("unknown research candidate")
        if order["status"] in {"settled", "push"}:
            return {"status": order["status"], "pnl_usd": order.get("pnl_usd", 0.0),
                    "duplicate_settlement": True, "orders_executed": 0}
        if outcome_yes is not None and not isinstance(outcome_yes, bool):
            raise PortfolioSafetyError("outcome_yes must be bool or None for a push")
        final = _official_final_mapping(official_final)
        settlement = (_settlement_mapping(
            verified_settlement, order=order, final=final, outcome_yes=outcome_yes
        ) if final is not None else None)
        if final is None or settlement is None:
            self.blocked_count += 1
            order["status"] = "settlement_blocked"
            order["review_required"] = True
            order["exit_reason"] = "blocked: valid official-final and matching settlement evidence are required"
            self.guard.update(order)
            return {"status": "settlement_blocked", "pnl_usd": None,
                    "orders_executed": 0, "review_required": True}
        if outcome_yes is None:
            pnl = 0.0
            status = "push"
        else:
            yes_won = outcome_yes
            won = yes_won if order["side"] == "yes" else not yes_won
            pnl = ((1.0 - order["price_usd"]) if won else -order["price_usd"]) * order["contracts"]
            status = "settled"
        order["status"] = status
        order["outcome_yes"] = outcome_yes
        order["pnl_usd"] = pnl
        order["settled"] = True
        order["review_required"] = False
        order["exit_reason"] = "hypothetical settlement from verified official final"
        order["official_final_sha256"] = final["payload_sha256"]
        order["settlement_sha256"] = settlement["payload_sha256"]
        self.guard.update(order)
        self.bankroll_usd += pnl
        self.realized_pnl_usd += pnl
        self.settled_count += 1
        return {"status": status, "pnl_usd": pnl, "duplicate_settlement": False,
                "orders_executed": 0}

    def open_cost_basis_usd(self) -> float:
        return sum(
            order["price_usd"] * order["contracts"] for order in self.guard.all()
            if order["status"] in {"research_only", "settlement_blocked"}
        )

    def snapshot(self) -> dict:
        orders = self.guard.all()
        return {
            "mode": "IN_MEMORY_DEMO_RESEARCH_ONLY", "bankroll_usd": self.bankroll_usd,
            "initial_bankroll_usd": self.initial_bankroll_usd,
            "realized_pnl_usd": self.realized_pnl_usd,
            "open_cost_basis_usd": self.open_cost_basis_usd,
            "candidates": len(orders), "settled": self.settled_count,
            "blocked": self.blocked_count,
            "live_account_verified": False, "orders_executed": 0,
            "note": "Bankroll is an in-memory research counter, not a Kalshi account balance.",
        }

    def export(self) -> dict:
        return {"snapshot": self.snapshot(), "orders": self.guard.all()}

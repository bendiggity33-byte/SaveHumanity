"""Read-only gross-vs-fee-adjusted P&L audit (sh22b68fa5).

Pure functions. No I/O, no network, no credentials. The CLI wrapper in
``scripts/fee_pnl_audit__sh22b68fa5.py`` loads the data and writes reports.

What it answers:
  * For every REAL demo row (``source='kalshi_demo'``) that has realized P&L,
    what is the fee-adjusted P&L under Kalshi's published schedule, and how
    much does the fee-free convention used by ``settlement.py`` /
    ``exits.py`` overstate ROI?
  * Does the legacy paper ledger's ``fees_estimate`` and ``pnl_dollars``
    reconcile to the official formula?
  * What does a fee do to the break-even win probability at each entry price?

Two fee scenarios are reported for every realized row because the maker
or taker role of each fill is not stored in the database:
  * ``taker``  : both fills taker (upper bound on fees; the gate's assumption).
  * ``maker_m1``: both fills maker with series maker multiplier 1 (lower bound
    used only as a scenario; the real multiplier for each series is NOT
    verified here).
"""
from __future__ import annotations

from decimal import Decimal
from typing import Iterable, Optional

from .kalshi_fees__sh22b68fa5 import (
    fill_fee_usd,
    net_binary_pnl,
    taker_fee_usd,
)

Z = Decimal("0")
REAL_SOURCE = "kalshi_demo"
REALIZED_STATUSES = ("closed", "settled")


def is_realized(row: dict) -> bool:
    return (str(row.get("source") or "") == REAL_SOURCE
            and str(row.get("status") or "").lower() in REALIZED_STATUSES
            and row.get("pnl_usd") is not None)


def held_exit_price(row: dict) -> Decimal:
    """Exit price on the held-side convention used by exits.py:
    pnl = (exit - entry) x contracts, so exit = entry + pnl / contracts."""
    entry = Decimal(str(row["price_usd"]))
    contracts = Decimal(str(row["contracts"]))
    pnl = Decimal(str(row["pnl_usd"]))
    if contracts <= 0:
        raise ValueError(f"trade {row.get('id')}: non-positive contracts")
    exit_px = entry + pnl / contracts
    if not (Decimal("0") < exit_px < Decimal("1")):
        raise ValueError(f"trade {row.get('id')}: implied exit {exit_px} outside (0,1)")
    return exit_px.quantize(Decimal("0.0001"))


def realized_view(row: dict) -> dict:
    """Gross and fee-adjusted P&L for one realized real-demo row."""
    entry = Decimal(str(row["price_usd"]))
    contracts = int(row["contracts"])
    exit_px = held_exit_price(row)
    taker = net_binary_pnl(entry_price=entry, contracts=contracts, won=False,
                           exit_price=exit_px, entry_maker=False, exit_maker=False)
    maker = net_binary_pnl(entry_price=entry, contracts=contracts, won=False,
                           exit_price=exit_px, entry_maker=True, exit_maker=True,
                           multiplier=1)
    stored = Decimal(str(row["pnl_usd"]))
    return {
        "id": row.get("id"),
        "ticker": row.get("ticker"),
        "strategy_id": row.get("strategy_id"),
        "contracts": contracts,
        "entry_price": entry,
        "exit_price": exit_px,
        "stored_pnl_usd": stored,
        "gross_pnl_usd": taker["gross_pnl_usd"],
        "stored_matches_gross": abs(stored - taker["gross_pnl_usd"]) <= Decimal("0.0001"),
        "cost_usd": taker["cost_usd"],
        "fees_taker_usd": taker["fees_usd"],
        "net_taker_usd": taker["net_pnl_usd"],
        "fees_maker_m1_usd": maker["fees_usd"],
        "net_maker_m1_usd": maker["net_pnl_usd"],
    }


def resting_exposure(row: dict) -> Optional[dict]:
    """Unrealized order: fee exposure if the full order filled as taker."""
    if str(row.get("source") or "") != REAL_SOURCE:
        return None
    if str(row.get("status") or "").lower() not in ("resting", "placed", "placed_local"):
        return None
    entry = Decimal(str(row["price_usd"]))
    contracts = int(row["contracts"])
    return {
        "id": row.get("id"),
        "ticker": row.get("ticker"),
        "contracts": contracts,
        "limit_price": entry,
        "cost_usd": entry * contracts,
        "taker_fee_if_filled_usd": taker_fee_usd(entry, contracts),
    }


def summarise_realized(views: Iterable[dict]) -> dict:
    views = list(views)
    cost = sum((v["cost_usd"] for v in views), Z)
    gross = sum((v["gross_pnl_usd"] for v in views), Z)
    net_t = sum((v["net_taker_usd"] for v in views), Z)
    net_m = sum((v["net_maker_m1_usd"] for v in views), Z)
    fees_t = sum((v["fees_taker_usd"] for v in views), Z)
    return {
        "n": len(views),
        "cost_usd": cost,
        "gross_pnl_usd": gross,
        "fees_taker_usd": fees_t,
        "net_taker_pnl_usd": net_t,
        "net_maker_m1_pnl_usd": net_m,
        "roi_gross": (gross / cost) if cost else None,
        "roi_net_taker": (net_t / cost) if cost else None,
        "roi_net_maker_m1": (net_m / cost) if cost else None,
        "roi_drag_taker_pp": (((net_t - gross) / cost) * 100) if cost else None,
    }


def reconcile_ledger_settlements(published: dict, settled: Iterable[dict],
                                 *, tol: Decimal = Decimal("0.0001")) -> dict:
    """Recompute net P&L and fee for each legacy PICK_SETTLED TRADE record.

    ``published``: pick_id -> PICK_PUBLISHED payload (contracts, side,
    price_dollars, decision, ticker, event_label).
    ``settled``: PICK_SETTLED payloads (outcome_yes, pnl{fees_estimate,
    pnl_dollars}, pick_id).
    Records are split into synthetic (SYN token in ticker/label) and real-ticker
    paper picks. This function never treats paper picks as executed.
    """
    out = {"n_trade_settled": 0, "n_synthetic": 0, "n_real_ticker_paper": 0,
           "n_fee_mismatch": 0, "n_pnl_mismatch": 0, "max_fee_abs_diff": Z,
           "max_pnl_abs_diff": Z, "unmatched_pick_ids": 0,
           "real_ticker_paper_stake_usd": Z, "mismatches": []}
    for s in settled:
        pid = s.get("pick_id")
        pub = published.get(pid)
        if pub is None:
            out["unmatched_pick_ids"] += 1
            continue
        if str(pub.get("decision")) != "TRADE":
            continue
        out["n_trade_settled"] += 1
        ticker = str(pub.get("ticker") or "")
        label = str(pub.get("event_label") or "")
        if "SYN" in ticker.upper() or "SYN" in label.upper():
            out["n_synthetic"] += 1
        else:
            out["n_real_ticker_paper"] += 1
            out["real_ticker_paper_stake_usd"] += (
                Decimal(str(pub["price_dollars"])) * int(pub["contracts"]))
        side = str(pub.get("side") or "").lower()
        won = (s.get("outcome_yes") is True) == (side == "yes")
        pnl = s.get("pnl") or {}
        fee_rec = Decimal(str(pnl.get("fees_estimate")))
        pnl_rec = Decimal(str(pnl.get("pnl_dollars")))
        off = net_binary_pnl(entry_price=Decimal(str(pub["price_dollars"])),
                             contracts=int(pub["contracts"]), won=won)
        d_fee = abs(off["fees_usd"] - fee_rec)
        d_pnl = abs(off["net_pnl_usd"] - pnl_rec)
        out["max_fee_abs_diff"] = max(out["max_fee_abs_diff"], d_fee)
        out["max_pnl_abs_diff"] = max(out["max_pnl_abs_diff"], d_pnl)
        if d_fee > tol:
            out["n_fee_mismatch"] += 1
        if d_pnl > tol:
            out["n_pnl_mismatch"] += 1
        if d_fee > tol or d_pnl > tol:
            out["mismatches"].append({"pick_id": pid, "official_fee": str(off["fees_usd"]),
                                      "ledger_fee": str(fee_rec),
                                      "official_net": str(off["net_pnl_usd"]),
                                      "ledger_pnl": str(pnl_rec)})
    return out


def breakeven_table(prices: Iterable[str] = ("0.02", "0.05", "0.10", "0.25",
                                             "0.50", "0.75", "0.90", "0.95")) -> list[dict]:
    """Per-price taker economics for ONE contract (per-contract fee, unrounded
    exact value rounded up to the centicent by the official rule)."""
    rows = []
    for p in prices:
        px = Decimal(p)
        fee = fill_fee_usd(px, 1, maker=False)
        rows.append({
            "price": px,
            "taker_fee_1_contract_usd": fee,
            "breakeven_win_prob": px + fee,
            "fee_share_of_stake_pct": (fee / px) * 100,
        })
    return rows

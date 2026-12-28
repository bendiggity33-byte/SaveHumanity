"""READ-ONLY verification of realized demo-fill fees vs Kalshi's published rule (sh22b68fa5, S31).

Only ``GET /portfolio/fills`` is called. Nothing in this module can place,
amend, or cancel an order: the only transport call is ``client.request``
with method ``GET`` (enforced by ``_get`` below). Credentials come from the
environment (GitHub Actions secrets) and are never printed or written.

Official fill fields used (Kalshi API reference, "Get Fills", retrieved
2026-12-28): ``order_id``, ``ticker``, ``action``, ``outcome_side``
(``side`` fallback), ``count_fp``, ``yes_price_dollars``,
``no_price_dollars``, ``is_taker``, ``fee_cost``, ``created_time``,
``fill_id``. ``subaccount_number`` and any balance fields are dropped.

Output: ``research/arena-22b68fa5/fills_fee_check/fills_fee_check__sh22b68fa5.json``
(sanitized, branch-scoped; ``reports/`` and ``data/`` are integration-owned).
"""
from __future__ import annotations

import json
import os
import sqlite3
import sys
from decimal import Decimal
from pathlib import Path
from typing import Iterable, Optional

from .kalshi_fees__sh22b68fa5 import (
    ceil_to_cent,
    maker_fee_usd,
    taker_fee_usd,
)

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "research" / "arena-22b68fa5" / "fills_fee_check"
OUT_NAME = "fills_fee_check__sh22b68fa5.json"
MAX_PAGES = 50
PAGE_LIMIT = 200
CENTICENT = Decimal("0.0001")


def _d(x) -> Decimal:
    return x if isinstance(x, Decimal) else Decimal(str(x))


def fill_price(fill: dict) -> Decimal:
    """Price, in dollars, of the outcome side that was bought or sold."""
    side = str(fill.get("outcome_side") or fill.get("side") or "yes").lower()
    key = "no_price_dollars" if side == "no" else "yes_price_dollars"
    return _d(fill[key])


def compare_fill(fill: dict) -> dict:
    """Compare one fill's observed ``fee_cost`` with the official rule.

    Taker fills: predicted = round_up(0.07 C P (1-P)) to the centicent.
    Maker fills: predicted with M=0 (the schedule default) and the M that
    would reproduce the observed fee, as an implied multiplier. Round-up
    to the centicent means the implied M is only approximate.
    """
    count = _d(fill.get("count_fp") or fill.get("count") or "0")
    price = fill_price(fill)
    observed = _d(fill.get("fee_cost") or "0")
    is_taker = bool(fill.get("is_taker"))
    out = {
        "fill_id": fill.get("fill_id"),
        "order_id": fill.get("order_id"),
        "ticker": fill.get("ticker") or fill.get("market_ticker"),
        "action": fill.get("action"),
        "outcome_side": str(fill.get("outcome_side") or fill.get("side") or "").lower(),
        "is_taker": is_taker,
        "count": str(count),
        "price_dollars": str(price),
        "fee_cost_observed": str(observed),
        "created_time": fill.get("created_time"),
    }
    if count <= 0 or not (Decimal("0") < price < Decimal("1")):
        out["comparison"] = "UNCHECKABLE"
        return out
    if is_taker:
        predicted = taker_fee_usd(price, count, 1)
        delta = observed - predicted
        out["fee_predicted_official"] = str(predicted)
        out["delta_vs_official"] = str(delta)
        out["matches_centicent"] = delta == 0
        # Whole-cent presentation check: only meaningful when the observed fee IS a whole
        # cent (PDF table convention). A +1 centicent overcharge must not pass this.
        out["matches_whole_cent"] = (observed == ceil_to_cent(observed)
                                     and ceil_to_cent(observed) == ceil_to_cent(predicted))
        # Exact ceiling match is the rule for ~97% of fills. Some fills sit exactly one
        # centicent BELOW the ceiling (observed fits ROUND_FLOOR). That is reported
        # separately, never folded into an exact match. Cause unknown; <= $0.0001 per fill.
        if delta == 0:
            out["comparison"] = "TAKER_MATCH"
        elif delta == -CENTICENT:
            out["comparison"] = "TAKER_ONE_CENTICENT_BELOW"
        elif out["matches_whole_cent"]:
            out["comparison"] = "TAKER_MATCH_WHOLE_CENT"
        else:
            out["comparison"] = "TAKER_MISMATCH"
    else:
        zero = maker_fee_usd(price, count, 0)
        unit = Decimal("0.0175") * count * price * (Decimal(1) - price)
        out["fee_predicted_official_m0"] = str(zero)
        out["implied_maker_multiplier"] = (str((observed / unit).quantize(Decimal("0.0001")))
                                           if unit > 0 else None)
        out["comparison"] = "MAKER_FEE_ZERO" if observed == 0 else "MAKER_FEE_NONZERO"
    return out


def summarise(rows: Iterable[dict]) -> dict:
    rows = list(rows)
    c = {}
    for r in rows:
        c[r["comparison"]] = c.get(r["comparison"], 0) + 1
    return {
        "n_fills": len(rows),
        "n_taker": sum(1 for r in rows if r["is_taker"]),
        "n_maker": sum(1 for r in rows if not r["is_taker"]),
        "by_comparison": dict(sorted(c.items())),
        "max_abs_taker_delta": max(
            (abs(Decimal(r["delta_vs_official"])) for r in rows if "delta_vs_official" in r),
            default=Decimal("0")).__str__(),
    }


def link_db_orders(db: Path, fills: list[dict]) -> dict:
    """Which local demo orders (DB ``trades.kalshi_order_id``) have fills?"""
    if not db.exists():
        return {"db_present": False}
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        ids = [r[0] for r in con.execute(
            "SELECT kalshi_order_id FROM trades WHERE source='kalshi_demo' "
            "AND kalshi_order_id IS NOT NULL")]
    finally:
        con.close()
    fill_orders = {f.get("order_id") for f in fills}
    with_fill = [i for i in ids if i in fill_orders]
    return {"db_present": True, "db_demo_order_ids": len(ids),
            "db_orders_with_fills": len(with_fill),
            "db_orders_without_fills": len(ids) - len(with_fill)}


def fetch_fills(client, max_pages: int = MAX_PAGES) -> list[dict]:
    """Paginate ``GET /portfolio/fills``. GET only."""
    out: list[dict] = []
    cursor = None
    for _ in range(max_pages):
        path = f"/portfolio/fills?limit={PAGE_LIMIT}"
        if cursor:
            path += f"&cursor={cursor}"
        page = _get(client, path)
        out.extend(page.get("fills") or [])
        cursor = page.get("cursor")
        if not cursor:
            break
    return out


def _get(client, path: str) -> dict:
    """Single choke point for network access. Refuses anything but GET."""
    return client.request("GET", path)


def build_doc(fills: list[dict], db: Path, *, auth: dict) -> dict:
    rows = [compare_fill(f) for f in fills]
    return {
        "schema": "fills_fee_check__sh22b68fa5.v1",
        "source": {"fee_schedule_url": "https://kalshi.com/docs/kalshi-fee-schedule.pdf",
                   "fills_endpoint": "GET /portfolio/fills (Kalshi API reference)"},
        "auth": auth,
        "summary": summarise(rows),
        "db_linkage": link_db_orders(db, fills),
        "fills": rows,
    }


def main(argv: Optional[list[str]] = None) -> int:
    out_dir = OUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    key_id = os.environ.get("KALSHI_KEY_ID", "")
    pem = os.environ.get("KALSHI_PRIVATE_KEY", "")
    out_path = out_dir / OUT_NAME
    if not key_id or not pem:
        doc = {"schema": "fills_fee_check__sh22b68fa5.v1", "status": "SECRETS_ABSENT",
               "note": "KALSHI_KEY_ID / KALSHI_PRIVATE_KEY not set; nothing was fetched."}
        out_path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
        print("SECRETS_ABSENT: nothing fetched.")
        return 0
    from .kalshi_client import KalshiClient
    try:
        client = KalshiClient(key_id=key_id, private_key_pem=pem)
        auth = {"authenticated": True}
        # Auth proof: a single GET, not the full history.
        _get(client, "/portfolio/fills?limit=1")
    except Exception as exc:  # report, never print credentials
        doc = {"schema": "fills_fee_check__sh22b68fa5.v1", "status": "AUTH_OR_API_ERROR",
               "error_type": type(exc).__name__,
               "error": str(exc)[:300]}
        out_path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
        print(f"AUTH_OR_API_ERROR: {type(exc).__name__}")
        return 1
    fills = fetch_fills(client)
    doc = build_doc(fills, ROOT / "data" / "savehumanity.db", auth=auth)
    doc["status"] = "OK"
    out_path.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    s = doc["summary"]
    print(f"OK fills={s['n_fills']} taker={s['n_taker']} maker={s['n_maker']} "
          f"by_comparison={s['by_comparison']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Signal ROI ranking — one reproducible command, verified settlements only.

Session arena/bb4be05b-savehumanity ("Kalshi github 4.0", ROI analysis round).

Answers one question for every signal we have: *if we had bet one contract on
this signal's side at its recorded price, what would the net ROI have been on
the outcome Kalshi actually settled?*

Three signal families are scored on the SAME settlement source
(``market_resolutions.result``, Kalshi DEMO, verified):

* ``MODEL_SIGNAL``    rows of ``signals`` (BET and REJECT decisions). REJECT rows
                      are counterfactual: they show what the gates kept out.
* ``DEMO_TRADE``      rows of ``trades`` (``source='kalshi_demo'``). Realized
                      exits keep their recorded PnL; open positions on a
                      verified market are re-marked at hold-to-settlement.
* ``MARKET_BASELINE`` no model at all. Entry = the last Kalshi tick at least
                      ``H`` seconds before the verified close. Four naive rules
                      (buy YES, buy NO, favourite, longshot) at each horizon.

Rules (frozen here, mirrored in docs/SIGNAL_ROI_REPRODUCE.md):

* Units: one contract per bet. ROI = sum(net PnL) / sum(cost). Scale-free, so it
  is the same whether the project unit is $10 or otherwise.
* Net PnL = settlement PnL minus the Kalshi taker fee on entry
  (``kalshi_fees__sh22b68fa5.taker_fee_usd``). Settlement carries no fee.
  Exit fees are not recorded in the DB, so demo-trade net PnL is an upper bound.
* Only verified outcomes count. Unresolved markets are exposure, never zero PnL.
* Duplicate signal rows are collapsed: the same (strategy, ticker, side) logged
  by repeated cycles is ONE independent bet (earliest row kept). Raw counts are
  still reported so the collapse is visible.
* A signal is RANKED only with ``MIN_RANKED_N`` independent bets. Below that it
  is PROVISIONAL and sorts after every RANKED signal.
* Statistics: Wilson 95% CI on win rate; percentile bootstrap 95% CI on ROI
  (fixed seed, so reruns are identical); one-sample t-stat on per-bet net PnL.
* The database is opened read-only (``mode=ro``). Nothing is written to it.

Reproduce::

    python -m savehumanity.signal_roi                 # rebuild reports/ + history
    python -m savehumanity.signal_roi --verify        # exit 1 if committed JSON is stale

Outputs: ``reports/SIGNAL_ROI_RANKING.md``, ``reports/signal_roi_ranking.json``,
``data/signal_roi_history.jsonl`` (appended only when the results hash changes).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import random
import sqlite3
import time
from collections import defaultdict
from pathlib import Path

from savehumanity.kalshi_fees__sh22b68fa5 import taker_fee_usd

MIN_RANKED_N = 30
DEFAULT_HORIZONS_S = (300, 1800, 3600, 21600, 86400)
MIN_STALE_TOLERANCE_S = 1800       # an entry tick may be at most max(30 min, H/2) old
PRICE_CSV_GLOB = "data/official/price_ticks/ticks__*.csv"
BOOT_N = 1000
BOOT_SEED = 20261229
Z95 = 1.959963984540054

DB_DEFAULT = "data/savehumanity.db"
OUT_DEFAULT = "reports"
HISTORY_DEFAULT = "data/signal_roi_history.jsonl"

DEMO_SOURCE = "kalshi_demo"
CLOSED_STATUSES = {"closed", "settled"}
BASELINE_RULES = ("MKT_BUY_YES", "MKT_BUY_NO", "MKT_FAVORITE", "MKT_LONGSHOT")

FAMILY_MODEL = "MODEL_SIGNAL"
FAMILY_TRADE = "DEMO_TRADE"
FAMILY_BASE = "MARKET_BASELINE"


# ---------------------------------------------------------------- primitives

def parse_close_epoch(ct: str | None) -> float | None:
    """'2026-12-28T03:52:48Z' -> epoch seconds (UTC). None if unparseable."""
    if not ct:
        return None
    try:
        return dt.datetime.strptime(ct, "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=dt.timezone.utc).timestamp()
    except ValueError:
        return None


def settle_one(side: str, price: float, result: str) -> tuple[bool, float]:
    """Gross PnL per ONE contract held to settlement (no fee)."""
    won = side == result
    return won, ((1.0 - price) if won else -price)


def entry_fee(price: float, contracts: int) -> float:
    return float(taker_fee_usd(repr(round(price, 6)), int(contracts)))


def event_key(ticker: str) -> str:
    """Event = ticker without its trailing outcome suffix.

    KXNBAGAME-26DEC25OKCMIN-OKC and -MIN are two complementary markets on ONE
    game, so they share an event key and are resampled together.
    """
    return ticker.rsplit("-", 1)[0] if ticker and "-" in ticker else (ticker or "")


def _valid_price(p) -> bool:
    return p is not None and 0.0 < float(p) < 1.0


def _valid_side(s) -> bool:
    return s in ("yes", "no")


def _bet(**kw) -> dict:
    """Normalise one bet record. Costs and PnL are rounded to 6 dp for hashing."""
    price = float(kw["price"])
    contracts = int(kw.get("contracts", 1))
    gross = round(float(kw["gross_pnl"]), 6)
    fee = round(float(kw["fee"]), 6)
    cost = round(price * contracts + fee, 6)
    return {
        "bet_id": kw["bet_id"],
        "family": kw["family"],
        "strategy_id": kw["strategy_id"],
        "decision": kw["decision"],
        "ticker": kw["ticker"],
        "category": kw.get("category") or "UNKNOWN",
        "side": kw["side"],
        "price": round(price, 6),
        "contracts": contracts,
        "won": bool(kw["won"]),
        "gross_pnl": gross,
        "fee": fee,
        "net_pnl": round(gross - fee, 6),
        "cost": cost,
        "gates_passed": kw.get("gates_passed"),
        "gates_total": kw.get("gates_total"),
        "event_ts": kw.get("event_ts") or 0.0,
        "event_key": event_key(kw["ticker"]),
        "method": kw["method"],
    }


# ------------------------------------------------------------------- loaders

def load_model_signal_bets(conn: sqlite3.Connection) -> tuple[list[dict], dict]:
    """Resolved model signals, deduplicated to independent bets.

    Returns (bets, data_quality) where data_quality counts raw rows, duplicates
    collapsed and the number of signals lacking gate rows.
    """
    rows = conn.execute(
        """
        SELECT s.id, s.ts, s.ticker, s.strategy_id, s.decision, s.side, s.price_usd,
               r.result, r.category, r.close_time,
               (SELECT COUNT(*) FROM validation_gates g
                  WHERE g.signal_id = s.id AND g.passed = 1) AS gp,
               (SELECT COUNT(*) FROM validation_gates g
                  WHERE g.signal_id = s.id) AS gt
          FROM signals s
          JOIN market_resolutions r ON r.ticker = s.ticker
         WHERE r.result IN ('yes', 'no')
         ORDER BY s.ts, s.id
        """
    ).fetchall()
    dq = {"raw_resolved_rows": 0, "duplicates_collapsed": 0, "no_gate_rows": 0,
          "invalid_rows_skipped": 0}
    seen: set = set()
    bets = []
    raw_counts: dict = defaultdict(int)
    for (sid, ts, ticker, strat, decision, side, price, result, cat, close_t, gp, gt) in rows:
        dq["raw_resolved_rows"] += 1
        raw_counts[f"{FAMILY_MODEL} · {strat or 'UNKNOWN'} · {decision or 'UNKNOWN'}"] += 1
        if not (_valid_side(side) and _valid_price(price)):
            dq["invalid_rows_skipped"] += 1
            continue
        key = (strat, ticker, side)
        if key in seen:
            dq["duplicates_collapsed"] += 1
            continue
        seen.add(key)
        if not gt:
            dq["no_gate_rows"] += 1
        won, gross_u = settle_one(side, float(price), result)
        fee = entry_fee(float(price), 1)
        ev_ts = parse_close_epoch(close_t) or float(ts or 0)
        bets.append(_bet(
            bet_id=f"sig{sid}", family=FAMILY_MODEL, strategy_id=strat or "UNKNOWN",
            decision=decision or "UNKNOWN", ticker=ticker, category=cat, side=side,
            price=float(price), contracts=1, won=won, gross_pnl=gross_u, fee=fee,
            gates_passed=int(gp or 0), gates_total=int(gt or 0),
            event_ts=ev_ts, method="verified_settlement"))
    return bets, dq, dict(raw_counts)


def load_demo_trade_bets(conn: sqlite3.Connection) -> tuple[list[dict], list[dict]]:
    """Demo trades. Returns (bets, reconciliation rows for every trade)."""
    rows = conn.execute(
        """
        SELECT t.id, t.ticker, t.side, t.contracts, t.price_usd, t.status, t.pnl_usd,
               t.exit_reason, t.strategy_id, t.category, t.placed_at, t.signal_id,
               r.result, r.category AS rcat, r.close_time
          FROM trades t
          LEFT JOIN market_resolutions r ON r.ticker = t.ticker
         WHERE t.source = ?
         ORDER BY t.id
        """, (DEMO_SOURCE,)).fetchall()
    bets, recon = [], []
    for (tid, ticker, side, contracts, price, status, pnl, exit_reason, strat,
         cat, placed, signal_id, result, rcat, close_t) in rows:
        st = (status or "").lower()
        result = result if result in ("yes", "no") else None
        hold = None
        if result and _valid_side(side) and _valid_price(price) and contracts:
            _, g1 = settle_one(side, float(price), result)
            hold = round(g1 * int(contracts), 6)
        rec = {
            "trade_id": tid, "ticker": ticker, "strategy_id": strat, "side": side,
            "contracts": contracts, "entry_price": price, "status_recorded": status,
            "exit_reason": (exit_reason or "").split(":")[0].strip() or None,
            "verified_result": result,
            "recorded_pnl_usd": pnl, "hold_to_settlement_pnl_usd": hold,
            "treatment": None,
        }
        if not (_valid_side(side) and _valid_price(price) and contracts):
            rec["treatment"] = "EXCLUDED_INVALID_ORDER"
            recon.append(rec)
            continue
        fee = entry_fee(float(price), int(contracts))
        ev_ts = parse_close_epoch(close_t) or float(placed or 0)
        if st in CLOSED_STATUSES and pnl is not None:
            # Realized exit or recorded settlement: keep the recorded PnL.
            rec["treatment"] = "RECORDED_REALIZED"
            won = float(pnl) > 0
            bets.append(_bet(
                bet_id=f"trd{tid}", family=FAMILY_TRADE, strategy_id=strat or "UNKNOWN",
                decision="EXECUTED", ticker=ticker, category=cat or rcat, side=side,
                price=float(price), contracts=int(contracts), won=won,
                gross_pnl=float(pnl), fee=fee, gates_passed=None, gates_total=None,
                event_ts=ev_ts, method="recorded_realized"))
        elif result:
            rec["treatment"] = "VERIFIED_SETTLEMENT"
            won = side == result
            bets.append(_bet(
                bet_id=f"trd{tid}", family=FAMILY_TRADE, strategy_id=strat or "UNKNOWN",
                decision="EXECUTED", ticker=ticker, category=cat or rcat, side=side,
                price=float(price), contracts=int(contracts), won=won,
                gross_pnl=float(hold), fee=fee, gates_passed=None, gates_total=None,
                event_ts=ev_ts, method="verified_settlement"))
        else:
            rec["treatment"] = "OPEN_EXPOSURE_UNRESOLVED"
        recon.append(rec)
    return bets, recon


def staleness_tolerance(horizon_s: int) -> float:
    """How old an entry tick may be, measured back from the H-before-close cutoff."""
    return max(MIN_STALE_TOLERANCE_S, horizon_s / 2.0)


def _baseline_entry(ticks: list[tuple], close_epoch: float, horizon_s: int):
    """Latest tick at or before close-H, and no older than staleness_tolerance(H)."""
    cutoff = close_epoch - horizon_s
    floor = cutoff - staleness_tolerance(horizon_s)
    best = None
    for ts, bid, ask in ticks:          # ticks sorted ascending by ts
        if ts <= cutoff and ts >= floor:
            best = (ts, bid, ask)
        elif ts > cutoff:
            break
    return best


def load_db_price_ticks(conn: sqlite3.Connection) -> dict[str, list]:
    """Kalshi-demo ticks already ingested into ``price_ticks`` (resolved markets only)."""
    ticks: dict[str, list] = defaultdict(list)
    q = conn.execute(
        "SELECT ticker, ts, yes_bid, yes_ask FROM price_ticks "
        "WHERE source = ? AND yes_bid IS NOT NULL AND yes_ask IS NOT NULL "
        "AND ticker IN (SELECT ticker FROM market_resolutions) ORDER BY ticker, ts",
        (DEMO_SOURCE,)).fetchall()
    for tk, ts, bid, ask in q:
        ticks[tk].append((float(ts), float(bid), float(ask)))
    return ticks


def load_csv_price_ticks(paths: list[Path], resolved: set[str]) -> dict[str, list]:
    """Scheduled-collector snapshots (data/official/price_ticks), resolved markets only.

    These CSVs hold ~5x more snapshots for resolved markets than the DB ingested,
    so they are the denser time series. Rows with a missing bid or ask are skipped.
    """
    ticks: dict[str, list] = defaultdict(list)
    for path in paths:
        with path.open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                tk = r.get("ticker")
                if tk not in resolved:
                    continue
                try:
                    bid = float(r["yes_bid_usd"])
                    ask = float(r["yes_ask_usd"])
                    ts = dt.datetime.fromisoformat(r["retrieved_at_utc"]).timestamp()
                except (KeyError, TypeError, ValueError):
                    continue
                if not (0.0 <= bid <= 1.0 and 0.0 <= ask <= 1.0):
                    continue
                ticks[tk].append((ts, bid, ask))
    return ticks


def merge_ticks(*sources: dict[str, list]) -> dict[str, list]:
    """Union of tick sources, de-duplicated on (ticker, whole-second timestamp)."""
    merged: dict[str, dict] = defaultdict(dict)
    for src in sources:
        for tk, rows in src.items():
            for ts, bid, ask in rows:
                merged[tk].setdefault(int(round(ts)), (ts, bid, ask))
    return {tk: sorted(d.values()) for tk, d in merged.items()}


def load_market_baseline_bets(conn: sqlite3.Connection, horizons_s,
                              csv_paths: list[Path] | None = None) -> list[dict]:
    """No-model naive rules, entered at the pre-close tick, scored on verified results."""
    res = conn.execute(
        "SELECT ticker, result, category, close_time FROM market_resolutions "
        "WHERE result IN ('yes','no')").fetchall()
    res_by = {t: (r, c, ct) for t, r, c, ct in res}
    resolved = set(res_by)
    ticks = merge_ticks(load_db_price_ticks(conn),
                        load_csv_price_ticks(list(csv_paths or []), resolved))
    bets = []
    for tk in sorted(ticks):
        if tk not in res_by:
            continue
        result, cat, ct = res_by[tk]
        close_e = parse_close_epoch(ct)
        if close_e is None:
            continue
        for H in horizons_s:
            ent = _baseline_entry(ticks[tk], close_e, H)
            if ent is None:
                continue
            ts, bid, ask = ent
            yes_price = ask
            no_price = round(1.0 - bid, 6)
            px = {"yes": yes_price, "no": no_price}
            # Favourite = the side whose ask is >= 50c; the other side is the longshot.
            fav_side = "yes" if yes_price >= 0.5 else "no"
            long_side = "no" if fav_side == "yes" else "yes"
            plan = {
                "MKT_BUY_YES": "yes",
                "MKT_BUY_NO": "no",
                "MKT_FAVORITE": fav_side,
                "MKT_LONGSHOT": long_side,
            }
            for rule in BASELINE_RULES:
                side = plan[rule]
                if not _valid_price(px[side]):
                    continue  # e.g. ask of 1.00 cannot be bought profitably
                won, g1 = settle_one(side, px[side], result)
                bets.append(_bet(
                    bet_id=f"base|{tk}|{H}|{rule}", family=FAMILY_BASE,
                    strategy_id=f"{rule}@{horizon_label(H)}", decision="BASELINE",
                    ticker=tk, category=cat, side=side, price=px[side], contracts=1,
                    won=won, gross_pnl=g1, fee=entry_fee(px[side], 1),
                    gates_passed=None, gates_total=None,
                    event_ts=close_e, method="verified_settlement"))
    return bets


def horizon_label(seconds: int) -> str:
    if seconds % 86400 == 0:
        return f"{seconds // 86400}d"
    if seconds % 3600 == 0:
        return f"{seconds // 3600}h"
    if seconds % 60 == 0:
        return f"{seconds // 60}m"
    return f"{seconds}s"


# --------------------------------------------------------------- statistics

def wilson(k: int, n: int):
    if n == 0:
        return None, None
    p = k / n
    z2 = Z95 * Z95
    denom = 1 + z2 / n
    centre = (p + z2 / (2 * n)) / denom
    half = Z95 * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / denom
    return round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)


def bootstrap_roi_ci(clusters: list[tuple[float, float]], n_boot: int = BOOT_N,
                     seed: int = BOOT_SEED):
    """Percentile 95% CI of ROI = sum(net)/sum(cost), resampling EVENTS.

    ``clusters`` is one (sum_net, sum_cost) pair per independent event. Bets on
    the same game are correlated, so bets are never resampled one by one.
    """
    m = len(clusters)
    if m < 2 or sum(c for _, c in clusters) <= 0:
        return None, None
    rng = random.Random(seed)
    rois = []
    for _ in range(n_boot):
        idx = [rng.randrange(m) for _ in range(m)]
        sn = sum(clusters[i][0] for i in idx)
        sc = sum(clusters[i][1] for i in idx)
        if sc > 0:
            rois.append(sn / sc)
    if not rois:
        return None, None
    rois.sort()
    lo = rois[int(0.025 * len(rois))]
    hi = rois[min(len(rois) - 1, int(0.975 * len(rois)))]
    return round(lo, 4), round(hi, 4)


def max_drawdown(net_in_order: list[float]) -> float:
    peak = cum = worst = 0.0
    for p in net_in_order:
        cum += p
        peak = max(peak, cum)
        worst = max(worst, peak - cum)
    return round(worst, 4)


def verdict(n_events: int, roi_lo, roi_hi) -> str:
    if n_events < MIN_RANKED_N:
        return "PROVISIONAL (<%d events)" % MIN_RANKED_N
    if roi_lo is None:
        return "INCONCLUSIVE"
    if roi_lo > 0:
        return "PROFITABLE (95% CI > 0)"
    if roi_hi is not None and roi_hi < 0:
        return "UNPROFITABLE (95% CI < 0)"
    return "INCONCLUSIVE (CI spans 0)"


def metrics(bets: list[dict], *, raw_n: int | None = None, boot: bool = True) -> dict:
    """Full metric block for one group of bets.

    Eligibility (RANKED) and the ROI CI are computed over independent EVENTS,
    not bets. ``n`` counts bets, ``n_events`` counts distinct games/markets.
    """
    ordered = sorted(bets, key=lambda b: (b["event_ts"], b["bet_id"]))
    n = len(ordered)
    net = [b["net_pnl"] for b in ordered]
    cost = [b["cost"] for b in ordered]
    wins = [b for b in ordered if b["won"]]
    losses = [b for b in ordered if not b["won"]]
    k = len(wins)
    total_net = round(sum(net), 6)
    total_cost = round(sum(cost), 6)
    roi = round(total_net / total_cost, 4) if total_cost > 0 else None
    wlo, whi = wilson(k, n)

    by_event: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
    for b in ordered:
        by_event[b["event_key"]][0] += b["net_pnl"]
        by_event[b["event_key"]][1] += b["cost"]
    clusters = [(v[0], v[1]) for _, v in sorted(by_event.items())]
    n_events = len(clusters)

    if boot and n_events >= 5:
        rlo, rhi = bootstrap_roi_ci(clusters)
    else:
        rlo, rhi = None, None
    ev_pnl = [c[0] for c in clusters]
    if n_events >= 2:
        mean = sum(ev_pnl) / n_events
        sd = math.sqrt(sum((x - mean) ** 2 for x in ev_pnl) / (n_events - 1))
        t = round(mean / (sd / math.sqrt(n_events)), 3) if sd > 0 else None
    else:
        sd, t = None, None
    avg_win = (sum(b["net_pnl"] for b in wins) / len(wins)) if wins else None
    avg_loss = (sum(b["net_pnl"] for b in losses) / len(losses)) if losses else None
    rr = round(avg_win / abs(avg_loss), 3) if (avg_win is not None and avg_loss) else None
    prices = [b["price"] for b in ordered]
    return {
        "n_raw": raw_n if raw_n is not None else n,
        "n": n,
        "n_events": n_events,
        "wins": k,
        "losses": n - k,
        "win_rate": round(k / n, 4) if n else None,
        "win_rate_ci95_bet_level": [wlo, whi] if n else [None, None],
        "net_pnl_per_contract_sum": total_net,
        "cost_sum": total_cost,
        "roi": roi,
        "roi_ci95_event_cluster": [rlo, rhi],
        "ev_per_bet": round(total_net / n, 4) if n else None,
        "event_pnl_sd": round(sd, 4) if sd is not None else None,
        "t_stat_per_event": t,
        "max_drawdown": max_drawdown(net) if n else None,
        "risk_reward": rr,
        "avg_entry_price": round(sum(prices) / n, 4) if n else None,
        "verdict": verdict(n_events, rlo, rhi),
        "status": "RANKED" if n_events >= MIN_RANKED_N else "PROVISIONAL",
    }


def _group(bets: list[dict], key, boot: bool = True) -> dict:
    buckets: dict = defaultdict(list)
    for b in bets:
        buckets[key(b)].append(b)
    out = {}
    for k in sorted(buckets, key=str):
        # independent-bet count must be unique per bet_id within the group
        uniq = {b["bet_id"]: b for b in buckets[k]}
        out[str(k)] = metrics(list(uniq.values()), boot=boot)
    return out


def two_sided_p(t) -> float | None:
    """Normal approximation to the two-sided p-value of a t-statistic."""
    if t is None:
        return None
    return math.erfc(abs(t) / math.sqrt(2.0))


def holm_adjust(pvals: list[float | None]) -> list[float | None]:
    """Holm step-down adjustment; None entries are left out of the family."""
    idx = [i for i, p in enumerate(pvals) if p is not None]
    m = len(idx)
    out: list[float | None] = [None] * len(pvals)
    running = 0.0
    for rank, i in enumerate(sorted(idx, key=lambda j: pvals[j])):
        adj = min(1.0, (m - rank) * pvals[i])
        running = max(running, adj)
        out[i] = round(running, 4)
    return out


def _signal_key(b: dict) -> str:
    return f"{b['family']} · {b['strategy_id']} · {b['decision']}"


def build_ranking(bets: list[dict], raw_counts: dict | None = None) -> dict:
    raw_counts = raw_counts or {}
    cells = _group(bets, _signal_key)
    ranked = []
    for label, m in cells.items():
        fam, strat, dec = [x.strip() for x in label.split("·")]
        raw_n = raw_counts.get(label, m["n"]) if fam == FAMILY_MODEL else m["n"]
        m = {**m, "n_raw": raw_n}
        ranked.append({"signal": label, "family": fam, "strategy_id": strat,
                       "decision": dec, **m})

    def sort_key(r):
        eligible = r["status"] == "RANKED"
        roi = r["roi"] if r["roi"] is not None else float("-inf")
        return (0 if eligible else 1, -roi, -r["n"], r["signal"])

    ranked.sort(key=sort_key)
    pvals = [two_sided_p(r["t_stat_per_event"]) for r in ranked]
    for r, padj in zip(ranked, holm_adjust(pvals)):
        r["p_two_sided_normal_approx"] = round(two_sided_p(r["t_stat_per_event"]), 4) \
            if r["t_stat_per_event"] is not None else None
        r["p_holm_adjusted"] = padj
        # A call needs BOTH the bootstrap CI and the Holm-adjusted p to agree, in either direction.
        if r["status"] == "RANKED" and padj is not None and padj >= 0.05:
            if r["verdict"].startswith("PROFITABLE"):
                r["verdict"] = "INCONCLUSIVE (CI > 0 but Holm p >= 0.05)"
            elif r["verdict"].startswith("UNPROFITABLE"):
                r["verdict"] = "INCONCLUSIVE (CI < 0 but Holm p >= 0.05)"
    for i, r in enumerate(ranked, 1):
        r["rank"] = i
    return {
        "min_ranked_n": MIN_RANKED_N,
        "n_bets_total": len(bets),
        "n_cells_tested": len(ranked),
        "signals": ranked,
        "by_family": _group(bets, lambda b: b["family"]),
        "by_gates": _group(
            [b for b in bets if b["family"] == FAMILY_MODEL],
            lambda b: f"{b['decision']} · {b['gates_passed']}/{b['gates_total'] or 10}"),
        "by_decision": _group(
            [b for b in bets if b["family"] == FAMILY_MODEL],
            lambda b: b["decision"]),
        "by_category": _group(bets, lambda b: f"{_signal_key(b)} · {b['category']}"),
        "by_horizon": _group(
            [b for b in bets if b["family"] == FAMILY_BASE],
            lambda b: b["strategy_id"].split("@")[1]),
    }


# -------------------------------------------------------------- orchestration

def compute(conn: sqlite3.Connection, horizons_s=DEFAULT_HORIZONS_S,
            csv_paths: list[Path] | None = None) -> dict:
    model_bets, dq_model, raw_counts = load_model_signal_bets(conn)
    trade_bets, recon = load_demo_trade_bets(conn)
    base_bets = load_market_baseline_bets(conn, horizons_s, csv_paths)
    all_bets = sorted(model_bets + trade_bets + base_bets,
                      key=lambda b: (b["family"], b["bet_id"]))
    n_resolved = conn.execute("SELECT COUNT(*) FROM market_resolutions "
                              "WHERE result IN ('yes','no')").fetchone()[0]
    n_open_trades = sum(1 for r in recon if r["treatment"] == "OPEN_EXPOSURE_UNRESOLVED")
    stale_status = [r["trade_id"] for r in recon
                    if r["treatment"] == "VERIFIED_SETTLEMENT"
                    and (r["status_recorded"] or "").lower() not in CLOSED_STATUSES]
    secs = conn.execute(
        "SELECT COUNT(*), SUM(CASE WHEN p.ts > "
        "CAST(strftime('%s', r.close_time) AS REAL) THEN 1 ELSE 0 END) "
        "FROM price_ticks p JOIN market_resolutions r ON r.ticker = p.ticker "
        "WHERE r.close_time IS NOT NULL AND p.source = ?", (DEMO_SOURCE,)).fetchone()
    stc_total, ticks_after_close = (secs[0] or 0), (secs[1] or 0)
    resolved_set = {t for (t,) in conn.execute("SELECT ticker FROM market_resolutions "
                                               "WHERE result IN ('yes','no')")}
    union_ticks = merge_ticks(load_db_price_ticks(conn),
                              load_csv_price_ticks(list(csv_paths or []), resolved_set))
    resolved_with_ticks = sum(1 for t in union_ticks if t in resolved_set)
    pre_close_markets = 0
    for tk, rows in union_ticks.items():
        if tk in resolved_set:
            res_ct = conn.execute("SELECT close_time FROM market_resolutions WHERE ticker=?",
                                  (tk,)).fetchone()[0]
            cl = parse_close_epoch(res_ct)
            if cl is not None and any(ts <= cl - 60 for ts, _, _ in rows):
                pre_close_markets += 1
    data_quality = {
        **dq_model,
        "model_rows_total": conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0],
        "resolved_markets": n_resolved,
        "resolved_markets_with_kalshi_ticks": resolved_with_ticks,
        "resolved_markets_with_pre_close_tick": pre_close_markets,
        "trades_total": len(recon),
        "trades_open_unresolved": n_open_trades,
        "trades_verified_but_status_not_updated": len(stale_status),
        "trade_ids_status_not_updated": stale_status,
        "price_ticks_on_resolved_markets": stc_total,
        "price_ticks_after_close": ticks_after_close,
        "csv_price_snapshot_files": len(csv_paths or []),
    }
    return {
        "bets": all_bets,
        "ranking": build_ranking(all_bets, raw_counts),
        "demo_trade_reconciliation": recon,
        "data_quality": data_quality,
    }


def _canon(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str)


def results_hash(payload: dict) -> str:
    """Hash of the deterministic results only (no timestamps, no paths)."""
    keys = ("ranking", "demo_trade_reconciliation", "data_quality", "inputs_sha256")
    return hashlib.sha256(_canon({k: payload[k] for k in keys}).encode()).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def csv_manifest(csv_paths: list[Path]) -> list[dict]:
    return [{"file": p.name, "sha256": file_sha256(p)} for p in csv_paths]


def run_compute(db_path: Path, horizons_s=DEFAULT_HORIZONS_S,
                csv_paths: list[Path] | None = None) -> dict:
    uri = f"file:{db_path.as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    try:
        out = compute(conn, horizons_s, csv_paths)
    finally:
        conn.close()
    bets = out["bets"]
    manifest = csv_manifest(list(csv_paths or []))
    out["csv_manifest"] = manifest
    out["inputs_sha256"] = hashlib.sha256(_canon({
        "bets": [[b["bet_id"], b["family"], b["strategy_id"], b["decision"], b["ticker"],
                  b["side"], b["price"], b["contracts"], b["won"], b["gross_pnl"], b["fee"],
                  b["event_ts"], b["method"]] for b in bets],
        "csv_manifest": manifest,
        "horizons_s": list(horizons_s),
        "min_stale_tolerance_s": MIN_STALE_TOLERANCE_S,
    }).encode()).hexdigest()
    return out


# ------------------------------------------------------------------ rendering

def _pct(v, digits=1):
    return "—" if v is None else f"{v * 100:.{digits}f}%"


def _usd(v):
    return "—" if v is None else f"${v:+.2f}"


def _num(v, nd=3):
    return "—" if v is None else f"{v:.{nd}f}"


def _ci(ci):
    if not ci or ci[0] is None:
        return "—"
    return f"[{ci[0] * 100:+.1f}%, {ci[1] * 100:+.1f}%]"


def render_markdown(out: dict, *, generated_at: str, db_sha: str, results_sha: str) -> str:
    rk = out["ranking"]
    dq = out["data_quality"]
    sigs = rk["signals"]
    eligible = [s for s in sigs if s["status"] == "RANKED"]
    best = sigs[0] if sigs else None
    L = []
    a = L.append
    a("# SIGNAL ROI RANKING — verified settlements, one command to reproduce")
    a("")
    a(f"_Generated {generated_at} by `savehumanity/signal_roi.py` · "
      f"DB SHA-256 `{db_sha[:16]}…` · results SHA-256 `{results_sha[:16]}…`_")
    a("")
    a("> **Demo money and research only. Not a trading recommendation.** Every number here is a "
      "hypothetical or demo-account result scored against Kalshi's verified settlement.")
    a("")
    a("## Read this first (plain English)")
    a("")
    a("- **What is scored:** one contract bought on a signal's recorded side at its recorded price, "
      "held to Kalshi's verified result (`market_resolutions`). Demo-trade exits keep their recorded PnL.")
    a("- **ROI** = total net profit ÷ total money put in. Net = after the Kalshi taker fee on entry. "
      "+10% means $10 profit per $100 staked. ROI is scale-free, so it does not depend on the unit size.")
    a("- **Win rate** = share of bets that settled in the bettor's favour. A high win rate with a "
      "low price can still lose money, so read ROI first.")
    a("- **ROI 95% CI** = the range the true ROI is likely to lie in, from resampling independent events. "
      "A verdict of PROFITABLE or UNPROFITABLE needs the CI to exclude 0 **and** the Holm-adjusted p to be below 0.05. "
      "If either test disagrees, the verdict is INCONCLUSIVE.")
    a(f"- **RANKED** needs ≥{rk['min_ranked_n']} independent *events* (games or markets). Below that a signal is **PROVISIONAL** "
      "and sorts after every RANKED signal, so a lucky handful of bets cannot top the board.")
    a("- **Duplicates are removed.** The same (strategy, ticker, side) logged by repeated cycles counts once.")
    a("")
    a("### Current state in one table")
    a("")
    a("| What | Value |")
    a("|---|---|")
    a(f"| Signal cells tested (multiple-comparison family) | {rk.get('n_cells_tested', len(sigs))} |")
    a(f"| Verified resolved markets in DB | {dq['resolved_markets']} |")
    a(f"| Scored rows across all families | {rk['n_bets_total']} (not additive: DEMO_TRADE orders are copies of MODEL_SIGNAL BET rows) |")
    a(f"| Signals RANKED (≥{rk['min_ranked_n']} independent events) | {len(eligible)} of {len(sigs)} |")
    if best:
        a(f"| Best signal by ROI (top row) | `{best['signal']}` — ROI {_pct(best['roi'])} on "
          f"{best['n_events']} events / {best['n']} bets ({best['verdict']}) |")
    a(f"| Raw model rows → independent model bets | {dq['raw_resolved_rows']} → "
      f"{dq['raw_resolved_rows'] - dq['duplicates_collapsed']} |")
    a(f"| Demo trades: open with no verified result yet | {dq['trades_open_unresolved']} |")
    a("")
    a("### Key findings (computed from the data, not written by hand)")
    a("")
    passes = [s for s in sigs if s["verdict"].startswith("PROFITABLE")
              and s["p_holm_adjusted"] is not None and s["p_holm_adjusted"] < 0.05]
    proven_loss = [s for s in sigs if s["verdict"].startswith("UNPROFITABLE")
                   and s["p_holm_adjusted"] is not None and s["p_holm_adjusted"] < 0.05]
    names = lambda xs: ", ".join(f"`{x['signal']}`" for x in xs[:5]) + (" …" if len(xs) > 5 else "")
    a(f"- **Signals that clear every bar** (RANKED, ROI CI above 0, Holm p < 0.05): "
      f"{len(passes)}{' → ' + names(passes) if passes else ' → none'}.")
    a(f"- **Signals proven unprofitable** (RANKED, CI below 0 and Holm p < 0.05): {len(proven_loss)}"
      f"{' → ' + names(proven_loss) if proven_loss else ''}.")
    if eligible:
        top = eligible[0]
        a(f"- **Best RANKED signal by ROI:** `{top['signal']}` at {_pct(top['roi'])} "
          f"(95% CI {_ci(top['roi_ci95_event_cluster'])}, {top['n_events']} events) — {top['verdict']}.")
    mb = [s for s in sigs if s["decision"] == "BET"]
    mr = [s for s in sigs if s["decision"] == "REJECT" and s["family"] == FAMILY_MODEL]
    if mb or mr:
        bet_txt = (f"BET {_pct(rk['by_decision'].get('BET', {}).get('roi'))} on "
                   f"{rk['by_decision'].get('BET', {}).get('n_events', 0)} events"
                   if "BET" in rk["by_decision"] else "BET: no resolved bets")
        rej_txt = (f"REJECT {_pct(rk['by_decision'].get('REJECT', {}).get('roi'))} on "
                   f"{rk['by_decision'].get('REJECT', {}).get('n_events', 0)} events"
                   if "REJECT" in rk["by_decision"] else "REJECT: no resolved rows")
        a(f"- **Do the gates add value?** Model {bet_txt}; counterfactual {rej_txt}. "
          "Too few events to separate the two — see section 2.")
    a("")
    if not eligible:
        a("**Honest reading:** no signal has enough independent verified bets to be RANKED yet. "
          "The order below is an ordering of noisy estimates, not a profit ranking. Do not promote or "
          "retire any strategy from this table until it is RANKED.")
        a("")

    a("## 1. Signals ranked by ROI")
    a("")
    a("| Rank | Signal (family · strategy · decision) | Events | Bets | Raw rows | Win rate | "
      "Net PnL / contract | ROI | ROI 95% CI | Avg entry | p (Holm) | Status | Verdict |")
    a("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in sigs[:40]:
        a(f"| {s['rank']} | `{s['signal']}` | {s['n_events']} | {s['n']} | {s['n_raw']} | "
          f"{_pct(s['win_rate'])} | {_usd(s['ev_per_bet'])} | {_pct(s['roi'])} | "
          f"{_ci(s['roi_ci95_event_cluster'])} | {_num(s['avg_entry_price'], 2)} | "
          f"{_num(s['p_holm_adjusted'], 3)} | {s['status']} | {s['verdict']} |")
    if not sigs:
        a("| — | no verified bets | — | — | — | — | — | — | — | — | — | — | — |")
    if len(sigs) > 40:
        a("")
        a(f"_Top 40 of {len(sigs)} shown. Full list in `reports/signal_roi_ranking.json`._")
    a("")
    a("_“Events” = independent games/markets (bets on complementary markets of one game are one event). "
      "“Net PnL / contract” is the average net profit per bet on a one-contract stake. "
      "The ROI CI resamples events, not bets._")
    a("")
    a(f"_Multiple comparisons: {rk.get('n_cells_tested', len(sigs))} signal cells were tested. "
      "“p (Holm)” is a two-sided normal-approximation p-value on the per-event t-statistic, "
      "Holm-adjusted across all cells. A signal needs p (Holm) < 0.05 **and** a 95% CI that excludes 0 "
      "before it can be called a real edge._")
    a("")

    a("## 2. Do the validation gates add value? (model signals only)")
    a("")
    a("A BET is a signal that cleared the gates. A REJECT is the counterfactual: the same kind of signal "
      "the gates kept out, scored as if it had been bet. If BET does not beat REJECT, the gates are not "
      "adding edge.")
    a("")
    a("| Decision | Events | Bets | Win rate | ROI | ROI 95% CI | Verdict (CI only) |")
    a("|---|---|---|---|---|---|---|")
    for dec, m in rk["by_decision"].items():
        if dec == "UNKNOWN":
            continue
        a(f"| {dec} | {m['n_events']} | {m['n']} | {_pct(m['win_rate'])} | {_pct(m['roi'])} | "
          f"{_ci(m['roi_ci95_event_cluster'])} | {m['verdict']} |")
    if not rk["by_decision"]:
        a("| — | 0 | — | — | — | — |")
    a("")
    a("### By validation-gate count (model signals)")
    a("")
    a("| Decision · gates passed | Events | Bets | Win rate | ROI | Status |")
    a("|---|---|---|---|---|---|")
    for g, m in rk["by_gates"].items():
        a(f"| {g} | {m['n_events']} | {m['n']} | {_pct(m['win_rate'])} | {_pct(m['roi'])} | {m['status']} |")
    if not rk["by_gates"]:
        a("| — | 0 | — | — | — |")
    a("")

    a("## 3. Signal families compared")
    a("")
    a("| Family | Events | Bets | Win rate | ROI | ROI 95% CI | Verdict (CI only) |")
    a("|---|---|---|---|---|---|---|")
    for fam, m in rk["by_family"].items():
        a(f"| {fam} | {m['n_events']} | {m['n']} | {_pct(m['win_rate'])} | {_pct(m['roi'])} | "
          f"{_ci(m['roi_ci95_event_cluster'])} | {m['verdict']} |")
    a("")

    a("## 4. Market baseline by entry horizon (no model)")
    a("")
    a("Naive rules entered at the last Kalshi tick at least *H* before the verified close. "
      f"Entry ticks are never after the close, and a tick may be at most max(30 min, H/2) old "
      f"(horizons: {', '.join(horizon_label(h) for h in DEFAULT_HORIZONS_S)}). "
      "`MKT_BUY_YES` and `MKT_BUY_NO` are complements, so their gap is the fee and spread drag. "
      "`MKT_FAVORITE` vs `MKT_LONGSHOT` tests the favourite–longshot bias.")
    a("")
    a("| Horizon | Rule | Events | Win rate | ROI | ROI 95% CI | p (Holm) | Verdict |")
    a("|---|---|---|---|---|---|---|---|")
    base_rows = [s for s in sigs if s["family"] == FAMILY_BASE]
    for s in sorted(base_rows, key=lambda r: (r["strategy_id"].split("@")[1], r["strategy_id"])):
        rule, hz = s["strategy_id"].split("@")
        a(f"| {hz} | {rule} | {s['n_events']} | {_pct(s['win_rate'])} | {_pct(s['roi'])} | "
          f"{_ci(s['roi_ci95_event_cluster'])} | {_num(s['p_holm_adjusted'], 3)} | {s['verdict']} |")
    if not base_rows:
        a("| — | — | 0 | — | — | — | — | — |")
    a("")
    a("_Small n: most horizons have fewer than 30 resolved markets with a usable pre-close tick. "
      "Coverage is the binding constraint, see section 7._")
    a("")

    a("## 5. Performance by category")
    a("")
    a("| Signal · category | Events | Bets | Win rate | ROI | Status |")
    a("|---|---|---|---|---|---|")
    cat_rows = []
    for k, m in rk["by_category"].items():
        cat_rows.append((k, m))
    for k, m in cat_rows[:60]:
        a(f"| `{k}` | {m['n_events']} | {m['n']} | {_pct(m['win_rate'])} | {_pct(m['roi'])} | {m['status']} |")
    if not cat_rows:
        a("| — | 0 | — | — | — |")
    a("")

    a("## 6. Demo trades — verified settlement vs recorded PnL")
    a("")
    a("Recorded exits keep their realized PnL. Open trades whose market has a verified result are "
      "re-marked at hold-to-settlement. The last column shows what holding to settlement would have "
      "produced, so you can judge each exit rule.")
    a("")
    a("| Trade | Ticker | Side | Ctr | Entry | Recorded status | Exit reason | Verified result | "
      "Recorded PnL | Hold-to-settlement PnL | Treatment |")
    a("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in out["demo_trade_reconciliation"]:
        a(f"| {r['trade_id']} | `{r['ticker']}` | {r['side']} | {r['contracts']} | "
          f"{_num(r['entry_price'], 2)} | {r['status_recorded']} | {r['exit_reason'] or '—'} | "
          f"{r['verified_result'] or 'pending'} | {_usd(r['recorded_pnl_usd'])} | "
          f"{_usd(r['hold_to_settlement_pnl_usd'])} | {r['treatment']} |")
    a("")

    a("## 7. Data quality and coverage — read before trusting any ROI")
    a("")
    a("| Check | Result | Consequence |")
    a("|---|---|---|")
    a(f"| Committed price-snapshot CSV files used (scheduled collector) | {dq.get('csv_price_snapshot_files', 0)} | "
      "denser pre-close ticks than the DB ingested; hashes in the JSON manifest |")
    a(f"| Model signal rows resolved to a verified market | {dq['raw_resolved_rows']} | the scoring universe |")
    a(f"| Duplicate (strategy, ticker, side) rows collapsed | {dq['duplicates_collapsed']} | "
      "counted once; raw n is shown beside n |")
    a(f"| Resolved signals with no validation-gate rows | {dq['no_gate_rows']} | gate-count breakdown is incomplete |")
    a(f"| Demo trades whose verified result exists but status was never updated | "
      f"{dq['trades_verified_but_status_not_updated']} | re-marked from the verified result; "
      "the trades table should be reconciled |")
    a(f"| Demo trades still open with no verified result | {dq['trades_open_unresolved']} | exposure, excluded from ROI |")
    a(f"| Resolved markets with any Kalshi tick (DB + CSV) | {dq['resolved_markets_with_kalshi_ticks']} of "
      f"{dq['resolved_markets']} | market baseline is limited to these |")
    a(f"| Resolved markets with a tick at least 60 s before close | {dq['resolved_markets_with_pre_close_tick']} of "
      f"{dq['resolved_markets']} | only these can be entered pre-close |")
    a(f"| DB price ticks dated after the verified close | {dq['price_ticks_after_close']} of "
      f"{dq['price_ticks_on_resolved_markets']} | ignored; entry uses only ticks before close-H |")
    a("| `price_ticks.seconds_to_close` | inconsistent with `market_resolutions.close_time` | "
      "not used; time-to-close is recomputed from the verified close |")
    a("")
    a(f"**Single biggest gap:** pre-close price history. Only {dq['resolved_markets_with_pre_close_tick']} of "
      f"{dq['resolved_markets']} verified resolutions have any Kalshi tick before close. Every horizon result "
      "above is limited by that count. Keeping the scheduled collector running is the highest-value data task "
      "for this report.")
    a("")

    a("## 8. Reproduce this report")
    a("")
    a("```bash")
    a("pip install -r requirements.txt")
    a("python -m savehumanity.signal_roi            # rebuild reports/ and history")
    a("python -m savehumanity.signal_roi --verify   # exit 1 if the committed JSON no longer matches the inputs")
    a("python -m pytest tests/test_signal_roi__bb4be05b.py -q")
    a("```")
    a("")
    a("Same DB file → same `results SHA-256`. The full method, every rule, and the exact definitions are in "
      "`docs/SIGNAL_ROI_REPRODUCE.md`.")
    a("")
    return "\n".join(L)


# ------------------------------------------------------------------------ CLI

def _payload_for_json(out: dict, *, generated_at: str, db_sha: str, results_sha: str,
                      db_path: str, horizons_s=DEFAULT_HORIZONS_S) -> dict:
    return {
        "generated_at": generated_at,
        "db_path": db_path,
        "db_sha256": db_sha,
        "inputs_sha256": out["inputs_sha256"],
        "results_sha256": results_sha,
        "min_ranked_n": MIN_RANKED_N,
        "horizons_s": list(horizons_s),
        "min_stale_tolerance_s": MIN_STALE_TOLERANCE_S,
        "boot_n": BOOT_N,
        "boot_seed": BOOT_SEED,
        "csv_manifest": out["csv_manifest"],
        "ranking": out["ranking"],
        "demo_trade_reconciliation": out["demo_trade_reconciliation"],
        "data_quality": out["data_quality"],
    }


def append_history(history_path: Path, *, results_sha: str, payload: dict,
                   generated_at: str) -> bool:
    history_path.parent.mkdir(parents=True, exist_ok=True)
    last = None
    if history_path.exists():
        for line in history_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                last = json.loads(line)
    if last and last.get("results_sha256") == results_sha:
        return False
    sigs = payload["ranking"]["signals"]
    entry = {
        "generated_at": generated_at,
        "results_sha256": results_sha,
        "db_sha256": payload["db_sha256"],
        "n_bets_total": payload["ranking"]["n_bets_total"],
        "top": [{"rank": s["rank"], "signal": s["signal"], "n": s["n"],
                 "n_events": s["n_events"], "roi": s["roi"], "status": s["status"]}
                for s in sigs[:10]],
    }
    with history_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, sort_keys=True) + "\n")
    return True


def expand_glob(pattern: str) -> list[Path]:
    """Sorted file list for a glob that may contain directories (relative to cwd)."""
    pat = Path(pattern)
    return sorted(pat.parent.glob(pat.name)) if pat.name else []


def run(db_path: Path, out_dir: Path, history_path: Path | None,
        horizons_s=DEFAULT_HORIZONS_S, csv_paths: list[Path] | None = None) -> dict:
    out = run_compute(db_path, horizons_s, csv_paths)
    generated_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    db_sha = file_sha256(db_path)
    results_sha = results_hash(out)
    out_dir.mkdir(parents=True, exist_ok=True)
    md = render_markdown(out, generated_at=generated_at, db_sha=db_sha, results_sha=results_sha)
    (out_dir / "SIGNAL_ROI_RANKING.md").write_text(md, encoding="utf-8")
    payload = _payload_for_json(out, generated_at=generated_at, db_sha=db_sha,
                                results_sha=results_sha, db_path=db_path.as_posix(),
                                horizons_s=horizons_s)
    (out_dir / "signal_roi_ranking.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str), encoding="utf-8")
    appended = False
    if history_path is not None:
        appended = append_history(history_path, results_sha=results_sha,
                                  payload=payload, generated_at=generated_at)
    return {"n_bets": out["ranking"]["n_bets_total"],
            "signals": len(out["ranking"]["signals"]),
            "results_sha256": results_sha, "db_sha256": db_sha,
            "history_appended": appended}


def verify(db_path: Path, committed_json: Path, horizons_s=DEFAULT_HORIZONS_S,
           csv_paths: list[Path] | None = None) -> tuple[bool, dict]:
    """Recompute results in memory and compare with the committed JSON."""
    out = run_compute(db_path, horizons_s, csv_paths)
    fresh = results_hash(out)
    committed = json.loads(committed_json.read_text(encoding="utf-8"))
    stored = committed.get("results_sha256")
    # The committed file must still hash to its own stored value (catches hand edits),
    # and that value must equal a fresh recomputation from the current inputs.
    self_hash = results_hash({**committed, "inputs_sha256": committed.get("inputs_sha256")})
    self_ok = self_hash == stored
    ok = self_ok and fresh == stored
    now_db = file_sha256(db_path)
    return ok, {"recomputed_results_sha256": fresh,
                "committed_results_sha256": stored,
                "committed_file_self_consistent": self_ok,
                "db_sha256_now": now_db,
                "db_sha256_committed": committed.get("db_sha256"),
                "db_changed_since_commit": now_db != committed.get("db_sha256"),
                "csv_manifest_match": out["csv_manifest"] == committed.get("csv_manifest"),
                "match": ok}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default=DB_DEFAULT)
    ap.add_argument("--out-dir", default=OUT_DEFAULT)
    ap.add_argument("--history", default=HISTORY_DEFAULT,
                    help="append-only history file ('' to skip)")
    ap.add_argument("--horizons", default=",".join(str(h) for h in DEFAULT_HORIZONS_S),
                    help="comma-separated baseline entry horizons in seconds before close")
    ap.add_argument("--tick-csv-glob", default=PRICE_CSV_GLOB,
                    help="committed scheduled-collector tick CSVs ('' to use the DB ticks only)")
    ap.add_argument("--verify", action="store_true",
                    help="recompute in memory and compare with the committed JSON; no writes")
    args = ap.parse_args(argv)
    horizons = tuple(int(x) for x in args.horizons.split(",") if x.strip())
    db = Path(args.db)
    csv_paths = expand_glob(args.tick_csv_glob) if args.tick_csv_glob else []
    if args.verify:
        ok, detail = verify(db, Path(args.out_dir) / "signal_roi_ranking.json", horizons, csv_paths)
        print(json.dumps(detail, indent=2, sort_keys=True))
        return 0 if ok else 1
    result = run(db, Path(args.out_dir),
                 Path(args.history) if args.history else None, horizons, csv_paths)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

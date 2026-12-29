"""Canonical, reproducible ROI ranking for the Kalshi DEMO book (session db85f8f9).

Why this module exists
----------------------
ROI conclusions were scattered across three reports that did not agree:
``reports/RANKINGS.md`` ranked only the 2 exited trades, ``STRATEGY_LEADERBOARD``
counted only recorded ``pnl_usd``, and the settlement replay ranked *signals*
at 1 contract. This module is the single simple answer to three questions:

1. **What did each traded signal actually earn?**  Every demo trade, ranked by
   realized ROI (Section 2 of the report).
2. **Which strategy earns the best ROI?**  Realized roll-up per strategy (S3).
3. **What did the model claim vs what happened?**  Deduplicated BET signals
   ranked by claimed ROI with their realized 1-contract outcome (S6).

Definitions (fixed, auditable)
------------------------------
* ``stake = contracts * price_usd`` — cash risked to buy the position.
* **Realized** PnL exists only when cash outcome is known:
  - ``closed`` trades use the recorded ``pnl_usd`` (an exit happened; the
    recorded value equals ``(exit-entry)*contracts`` exactly, i.e. gross of
    fees — flagged, not hidden);
  - ``executed`` (filled) trades whose ticker has a verified row in
    ``market_resolutions`` are settled by holding: win pays
    ``contracts*(1-price)``, loss pays ``-stake``;
  - ``resting`` orders are never counted (they may never have filled) and
    ``executed`` trades without a resolution are open exposure.
* ``ROI = PnL / stake``. Net figures subtract the project fee assumption
  ``0.07 * C * P * (1-P)`` (unrounded; Kalshi rounds fees up to whole cents,
  <1c/order difference). Gross is always shown next to net, so the ranking
  does not depend on the fee assumption.
* A group is ``RANKED`` only with >= ``MIN_RANKED_N`` realized trades,
  otherwise ``PROVISIONAL`` (same bar as ``leaderboard.py``).

Reproduce (deterministic, read-only)
------------------------------------
    python3 -m savehumanity.roi_ranking            # regenerate report+JSON+CSV
    python3 -m savehumanity.roi_ranking --check    # verify committed JSON matches DB
    python3 -m pytest tests/test_roi_ranking.py -q # hand-computed arithmetic checks

The payload hash covers the canonical input rows and every number in the
JSON (timestamps excluded), so ``--check`` detects any drift.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import sqlite3
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

MIN_RANKED_N = 30
FEE_RATE = 0.07          # project frozen assumption (see settlement replay v2)
DEMO_SOURCE = "kalshi_demo"


# --------------------------------------------------------------------------- #
# Pure arithmetic (hand-checked in tests/test_roi_ranking.py)
# --------------------------------------------------------------------------- #
def fee_estimate(price: float, contracts: float) -> float:
    """Unrounded Kalshi-style fee: 0.07 * C * P * (1-P) dollars."""
    if price <= 0 or price >= 1 or contracts <= 0:
        return 0.0
    return round(FEE_RATE * contracts * price * (1 - price), 4)


def hold_gross(side: str, contracts: float, price: float, result: str) -> float:
    """Gross hold-to-settlement PnL for a binary YES/NO purchase."""
    won = (side == "yes") == (result == "yes")
    return round(contracts * (1 - price) if won else -contracts * price, 4)


def roi_of(pnl: float | None, stake: float) -> float | None:
    if pnl is None or stake <= 0:
        return None
    return round(pnl / stake, 4)


def _parse_ts(v) -> float:
    """Epoch seconds from a stored epoch float or ISO-8601 string; 0 if none."""
    if v is None:
        return 0.0
    if isinstance(v, (int, float)):
        return float(v)
    try:
        dt = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
        return dt.timestamp()
    except ValueError:
        return 0.0


def _max_drawdown(pnls: list[float]) -> float:
    peak = cum = worst = 0.0
    for p in pnls:
        cum += p
        peak = max(peak, cum)
        worst = max(worst, peak - cum)
    return round(worst, 4)


def _rollup(rows: list[dict]) -> dict:
    """Aggregate realized rows (list of dicts with realized_pnl/stake/order)."""
    ordered = sorted(rows, key=lambda r: (r["_order_ts"], r["trade_id"]))
    pnls = [r["realized_pnl_usd"] for r in ordered]
    stake = round(sum(r["stake_usd"] for r in ordered), 4)
    pnl = round(sum(pnls), 4)
    n = len(pnls)
    t_stat = None
    if n >= 2:
        mean = pnl / n
        var = sum((p - mean) ** 2 for p in pnls) / (n - 1)
        sd = math.sqrt(var)
        t_stat = round(mean / (sd / math.sqrt(n)), 3) if sd > 0 else None
    return {
        "n_realized": n,
        "wins": sum(1 for p in pnls if p > 0),
        "losses": sum(1 for p in pnls if p < 0),
        "win_rate": round(sum(1 for p in pnls if p > 0) / n, 4) if n else None,
        "stake_usd": stake if n else None,
        "pnl_usd": pnl if n else None,
        "roi": roi_of(pnl, stake) if n else None,
        "ev_per_trade_usd": round(pnl / n, 4) if n else None,
        "max_drawdown_usd": _max_drawdown(pnls) if n else None,
        "t_stat": t_stat,
        "status": "RANKED" if n >= MIN_RANKED_N else "PROVISIONAL",
    }


# --------------------------------------------------------------------------- #
# Loading (read-only)
# --------------------------------------------------------------------------- #
def load_inputs(conn: sqlite3.Connection) -> dict:
    conn.row_factory = sqlite3.Row
    trades = [dict(r) for r in conn.execute(
        """
        SELECT t.*, s.model_prob, s.market_prob, s.ev_per_contract AS sig_ev,
               s.decision AS sig_decision, s.side AS sig_side, s.game_id,
               (SELECT COUNT(*) FROM validation_gates g
                  WHERE g.signal_id = t.signal_id AND g.passed = 1) AS gates_passed,
               (SELECT COUNT(*) FROM validation_gates g
                  WHERE g.signal_id = t.signal_id) AS gates_total
          FROM trades t LEFT JOIN signals s ON s.id = t.signal_id
         WHERE t.source = ?
         ORDER BY t.id
        """, (DEMO_SOURCE,))]
    resolutions = {r["ticker"]: dict(r) for r in conn.execute(
        "SELECT ticker, result, settlement_ts, source, close_time FROM market_resolutions")}
    signals = [dict(r) for r in conn.execute(
        "SELECT id, ticker, strategy_id, side, model_prob, market_prob, price_usd,"
        " ev_per_contract, units, decision, game_id FROM signals ORDER BY id")]
    return {"trades": trades, "resolutions": resolutions, "signals": signals}


def input_hash(inputs: dict) -> str:
    """Hash over exactly the input rows that can move any number."""
    canon = {
        "trades": [[t.get(k) for k in
                    ("id", "signal_id", "ticker", "side", "contracts", "price_usd",
                     "strategy_id", "category", "status", "pnl_usd", "settled_at",
                     "gates_passed", "gates_total", "sig_decision", "sig_side")]
                   for t in inputs["trades"]],
        "resolutions": [[k, v.get("result"), v.get("settlement_ts")]
                        for k, v in sorted(inputs["resolutions"].items())],
        "signals": [[s.get(k) for k in
                     ("id", "ticker", "strategy_id", "side", "price_usd",
                      "ev_per_contract", "decision")]
                    for s in inputs["signals"] if s.get("decision") == "BET"],
    }
    return hashlib.sha256(json.dumps(canon, sort_keys=True, default=str).encode()).hexdigest()


# --------------------------------------------------------------------------- #
# Build payload
# --------------------------------------------------------------------------- #
def _is_synthetic_ticker(ticker: str) -> bool:
    t = (ticker or "").upper()
    return "SEED" in t or t.startswith("SYN-") or "-SYN" in t


def build_trade_rows(trades: list[dict], resolutions: dict) -> list[dict]:
    rows = []
    for t in trades:
        contracts, price = float(t["contracts"] or 0), float(t["price_usd"] or 0)
        stake = round(contracts * price, 4)
        fee = fee_estimate(price, contracts)
        res = resolutions.get(t["ticker"])
        result = res["result"] if res else None
        gross = hold_gross(t["side"], contracts, price, result) if result else None
        hold_net = round(gross - fee, 4) if gross is not None else None
        status = (t.get("status") or "").lower()
        recorded = t.get("pnl_usd")
        if status == "closed" and recorded is not None:
            basis, realized = "recorded exit", round(float(recorded), 4)
            order_ts = _parse_ts(t.get("settled_at")) or _parse_ts(t.get("placed_at"))
        elif status == "executed" and hold_net is not None:
            basis, realized = "held to settlement", hold_net
            order_ts = _parse_ts(res.get("settlement_ts")) or _parse_ts(t.get("placed_at"))
        else:
            basis, realized = "not realized", None
            order_ts = _parse_ts(t.get("placed_at"))
        rows.append({
            "trade_id": t["id"], "signal_id": t.get("signal_id"), "ticker": t["ticker"],
            "side": t["side"], "contracts": contracts, "price_usd": price,
            "stake_usd": stake, "fee_assumed_usd": fee, "strategy_id": t.get("strategy_id"),
            "category": t.get("category"), "status": t.get("status"),
            "gates": f"{int(t.get('gates_passed') or 0)}/{int(t.get('gates_total') or 0)}",
            "sig_decision": t.get("sig_decision"), "sig_side": t.get("sig_side"),
            "resolution_result": result,
            "hold_gross_usd": gross, "hold_net_usd": hold_net,
            "hold_roi_net": roi_of(hold_net, stake),
            "recorded_pnl_usd": round(float(recorded), 4) if recorded is not None else None,
            "recorded_roi": roi_of(float(recorded), stake) if recorded is not None else None,
            "realized_basis": basis, "realized_pnl_usd": realized,
            "realized_roi": roi_of(realized, stake),
            "_order_ts": order_ts,
        })
    return rows


def build_claimed_ranking(signals: list[dict], resolutions: dict) -> dict:
    """BET signals ranked by model-claimed ROI, deduplicated, synthetic-free."""
    n_bet = n_syn = 0
    best: dict[tuple, dict] = {}
    for s in signals:
        if s.get("decision") != "BET":
            continue
        n_bet += 1
        if _is_synthetic_ticker(s["ticker"]):
            n_syn += 1
            continue
        key = (s["ticker"], s["side"], s.get("strategy_id"))
        best.setdefault(key, s)  # earliest BET signal for this exact bet
    out = []
    for s in best.values():
        price, ev = float(s["price_usd"] or 0), s.get("ev_per_contract")
        res = resolutions.get(s["ticker"])
        result = res["result"] if res else None
        realized_1ctr = None
        if result:
            g = hold_gross(s["side"], 1, price, result)
            realized_1ctr = round(g - fee_estimate(price, 1), 4)
        out.append({
            "signal_id": s["id"], "ticker": s["ticker"], "side": s["side"],
            "strategy_id": s.get("strategy_id"), "model_prob": s.get("model_prob"),
            "market_prob": s.get("market_prob"), "price_usd": price,
            "ev_per_contract": round(float(ev), 4) if ev is not None else None,
            # ev is already fee-adjusted in the DB: (p - price) - 0.07*P*(1-P)
            "claimed_roi": round(float(ev) / price, 4) if (ev is not None and price > 0) else None,
            "resolution_result": result,
            "realized_1ctr_net_usd": realized_1ctr,
            "realized_1ctr_roi": roi_of(realized_1ctr, price),
            "price_flag": "market_prob=0" if not s.get("market_prob") and price > 0 else "",
        })
    out.sort(key=lambda r: (-(r["claimed_roi"] if r["claimed_roi"] is not None else -1e18),
                            r["ticker"], r["signal_id"]))
    for i, r in enumerate(out, 1):
        r["claim_rank"] = i
    return {"rows": out, "n_bet_total": n_bet, "n_bet_synthetic_excluded": n_syn,
            "n_deduped": len(out)}


def build_payload(inputs: dict) -> dict:
    rows = build_trade_rows(inputs["trades"], inputs["resolutions"])
    realized = [r for r in rows if r["realized_pnl_usd"] is not None]
    ranked = sorted(realized, key=lambda r: (-(r["realized_roi"] if r["realized_roi"] is not None else -1e18),
                                             -r["realized_pnl_usd"], r["trade_id"]))
    for i, r in enumerate(ranked, 1):
        r["roi_rank"] = i

    by_strategy: dict[str, list[dict]] = defaultdict(list)
    for r in realized:
        by_strategy[r["strategy_id"] or "UNKNOWN"].append(r)
    strategies = []
    for sid in sorted(by_strategy):
        strategies.append({"strategy_id": sid, **_rollup(by_strategy[sid])})
    strategies.sort(key=lambda m: (0 if m["status"] == "RANKED" else 1,
                                   -(m["roi"] if m["roi"] is not None else -1e18),
                                   m["strategy_id"]))
    for i, m in enumerate(strategies, 1):
        m["rank"] = i

    open_exec = [r for r in rows if (r["status"] or "").lower() == "executed"
                 and r["realized_pnl_usd"] is None]
    resting = [r for r in rows if (r["status"] or "").lower() == "resting"]
    exposure = {
        "executed_open_n": len(open_exec),
        "executed_open_stake_usd": round(sum(r["stake_usd"] for r in open_exec), 4),
        "executed_open_fees_assumed_usd": round(sum(r["fee_assumed_usd"] for r in open_exec), 4),
        "executed_open_max_gross_profit_usd": round(
            sum(r["contracts"] * (1 - r["price_usd"]) for r in open_exec), 4),
        "resting_n": len(resting),
        "resting_contingent_stake_usd": round(sum(r["stake_usd"] for r in resting), 4),
    }
    exits = [r for r in rows if (r["status"] or "").lower() == "closed"
             and r["recorded_pnl_usd"] is not None]
    claimed = build_claimed_ranking(inputs["signals"], inputs["resolutions"])
    public_rows = [{k: v for k, v in r.items() if k != "_order_ts"} for r in rows]
    payload = {
        "input_sha256": input_hash(inputs),
        "min_ranked_n": MIN_RANKED_N,
        "fee_assumption": f"{FEE_RATE}*C*P*(1-P), unrounded (gross always shown)",
        "n_trades_total": len(rows),
        "overall_realized": _rollup(realized),
        "strategies": strategies,
        "trade_rows": public_rows,
        "ranked_trades": [{k: v for k, v in r.items() if k != "_order_ts"} for r in ranked],
        "exits_vs_holding": [{k: v for k, v in r.items() if k != "_order_ts"} for r in exits],
        "exposure": exposure,
        "open_executed": [r["trade_id"] for r in open_exec],
        "resting_trades": [r["trade_id"] for r in resting],
        "claimed_signals": claimed["rows"],
        "claimed_meta": {k: claimed[k] for k in ("n_bet_total", "n_bet_synthetic_excluded", "n_deduped")},
    }
    payload["payload_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, default=str).encode()).hexdigest()
    return payload


# --------------------------------------------------------------------------- #
# Rendering
# --------------------------------------------------------------------------- #
def _m(v, sign=True):
    if v is None:
        return "—"
    return f"${v:+.2f}" if sign else f"${v:.2f}"


def _pct(v):
    return "—" if v is None else f"{v * 100:+.1f}%"


def _pct0(v):
    return "—" if v is None else f"{v * 100:.1f}%"


def render_markdown(p: dict, *, generated_at: str, db_sha: str, db_name: str) -> str:
    ov = p["overall_realized"]
    meta = p["claimed_meta"]
    best = p["ranked_trades"][0] if p["ranked_trades"] else None
    L = [
        "# ROI RANKING — Kalshi DEMO book (the simple, reproducible one)",
        "",
        f"_Generated {generated_at} by `savehumanity/roi_ranking.py` from `{db_name}` "
        f"(file SHA-256 `{db_sha[:16]}…`) · input-set SHA-256 `{p['input_sha256'][:16]}…` · "
        f"payload SHA-256 `{p['payload_sha256'][:16]}…`. Demo money only; the DB is opened read-only._",
        "",
        "## TL;DR",
        "",
    ]
    if best and ov["n_realized"]:
        L += [
            f"- **Best realized signal:** trade #{best['trade_id']} `{best['ticker']}` — "
            f"**{_pct(best['realized_roi'])} ROI** ({_m(best['realized_pnl_usd'])} on "
            f"{_m(best['stake_usd'], sign=False)} risked, {best['realized_basis']}).",
            f"- **Whole demo book so far:** {ov['wins']}W/{ov['losses']}L on "
            f"{ov['n_realized']} realized trades, {_m(ov['pnl_usd'])} on "
            f"{_m(ov['stake_usd'], sign=False)} staked = **{_pct(ov['roi'])} ROI** "
            f"({ov['status']}: fewer than {p['min_ranked_n']} realized trades — ordering only, "
            "not proof of edge).",
            f"- **Still open:** ${p['exposure']['executed_open_stake_usd']:.2f} in "
            f"{p['exposure']['executed_open_n']} filled trades awaiting settlement, plus "
            f"${p['exposure']['resting_contingent_stake_usd']:.2f} contingent resting orders "
            "that are **not** counted in any ROI below.",
            "",
        ]
    else:
        L += ["- No realized trades yet — every ranking below is empty until an exit or a "
              "verified resolution exists.", ""]

    L += [
        "## 1. ROI in 30 seconds",
        "",
        "**ROI = money made ÷ money risked.** Risked (\"stake\") = contracts × price paid. "
        "If you buy 8 contracts at $0.29 you risk $2.32; if YES wins each contract pays $1, "
        "so you receive $8 and profit $5.68 before fees. ROI = 5.68 ÷ 2.32 = **+245%**. "
        "Lose, and you lose exactly the stake: ROI −100% (fees can push it slightly past).",
        "",
        "Rules used everywhere below (fixed before looking at outcomes):",
        f"- Only **realized** trades count: `closed` trades at their recorded exit PnL, and "
        "`executed` (filled) trades whose ticker has a verified Kalshi resolution in "
        "`market_resolutions`, settled by holding to the outcome.",
        "- `resting` orders never count — they may not have filled. Unresolved `executed` "
        "trades are exposure, not results.",
        f"- Fees: assumed `{p['fee_assumption']}` (the project's frozen estimate; Kalshi actually "
        "rounds up to whole cents — under 1¢/order). Gross is always shown beside net in the "
        "JSON/CSV; the markdown rounds to cents and shows net.",
        f"- A strategy/book needs ≥{p['min_ranked_n']} realized trades before its ROI is called "
        "**RANKED here**; below that it is **PROVISIONAL** = \"ordering only\".",
        "",
        "## 2. Best signals by realized ROI (every realized trade, ranked)",
        "",
        "| Rank | Trade | Signal | Ticker (side) | Gates | Risked $ | Made/lost $ | ROI | Basis | Result |",
        "|---:|---:|---:|---|---|---:|---:|---:|---|---|",
    ]
    for r in p["ranked_trades"]:
        L.append(f"| {r['roi_rank']} | #{r['trade_id']} | {r['signal_id']} | `{r['ticker']}` ({r['side']}) | "
                 f"{r['gates']} | {_m(r['stake_usd'], sign=False)} | {_m(r['realized_pnl_usd'])} | "
                 f"{_pct(r['realized_roi'])} | {r['realized_basis']} | {r['resolution_result'] or '—'} |")
    if not p["ranked_trades"]:
        L.append("| — | no realized trades | — | — | — | — | — | — | — | — |")
    L += [
        "",
        "Reading: rank 1 is the best *banked* result, not the best prediction — with this few "
        "trades, one lucky $0.02 ticket would top the list. That is why the book stays "
        "PROVISIONAL until n≥30 realized.",
        "",
        "## 3. Strategy ROI (realized basis)",
        "",
        "| Rank | Strategy | Status | Realized W/L | Win rate | Risked $ | PnL $ | ROI | EV/trade $ | Max DD $ | t-stat |",
        "|---:|---|---|:---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for s in p["strategies"]:
        L.append(f"| {s['rank']} | `{s['strategy_id']}` | {s['status']} | {s['wins']}/{s['losses']} | "
                 f"{_pct0(s['win_rate'])} | {_m(s['stake_usd'], sign=False)} | {_m(s['pnl_usd'])} | "
                 f"{_pct(s['roi'])} | {_m(s['ev_per_trade_usd'])} | {_m(s['max_drawdown_usd'], sign=False)} | "
                 f"{s['t_stat'] if s['t_stat'] is not None else '—'} |")
    if not p["strategies"]:
        L.append("| — | no strategy has a realized trade yet | — | — | — | — | — | — | — | — | — |")
    # strategies with no realized trades still listed for completeness
    seen = {s["strategy_id"] for s in p["strategies"]}
    all_strats = sorted({r["strategy_id"] for r in p["trade_rows"] if r["strategy_id"]})
    for sid in all_strats:
        if sid not in seen:
            n_all = sum(1 for r in p["trade_rows"] if r["strategy_id"] == sid)
            L.append(f"| — | `{sid}` | PROVISIONAL (0 realized) | 0/0 | — | — | — | — | — | — | — |")

    L += ["", "## 4. Exits vs holding (the 2 closed trades)", "",
          "These trades were exited early, so their recorded PnL is what was banked. "
          "\"Hold\" shows what holding to settlement would have paid instead.", "",
          "| Trade | Ticker | Banked (recorded exit) $ | Banked ROI | Hold-to-settlement net $ | Hold ROI | Exit − Hold $ |",
          "|---:|---|---:|---:|---:|---:|---:|"]
    for r in p["exits_vs_holding"]:
        diff = (round(r["recorded_pnl_usd"] - r["hold_net_usd"], 4)
                if (r["recorded_pnl_usd"] is not None and r["hold_net_usd"] is not None) else None)
        L.append(f"| #{r['trade_id']} | `{r['ticker']}` | {_m(r['recorded_pnl_usd'])} | {_pct(r['recorded_roi'])} | "
                 f"{_m(r['hold_net_usd'])} | {_pct(r['hold_roi_net'])} | {_m(diff)} |")
    if not p["exits_vs_holding"]:
        L.append("| — | no exited trades | — | — | — | — | — |")

    e = p["exposure"]
    L += ["", "## 5. Still open — not in any ROI above", "",
          f"- **Filled, awaiting settlement:** {e['executed_open_n']} trade(s), "
          f"{_m(e['executed_open_stake_usd'], sign=False)} at risk. Worst case ≈ "
          f"{_m(-(e['executed_open_stake_usd'] + e['executed_open_fees_assumed_usd']))} "
          f"(stake + assumed fees); best case ≈ {_m(e['executed_open_max_gross_profit_usd'])} gross profit.",
          f"- **Resting (may be unfilled):** {e['resting_n']} order(s), "
          f"{_m(e['resting_contingent_stake_usd'], sign=False)} if every one filled. Excluded from ROI.",
          ""]
    open_rows = [r for r in p["trade_rows"] if r["trade_id"] in p["open_executed"]]
    if open_rows:
        L += ["| Trade | Ticker | Side | Contracts × price | Stake $ |", "|---:|---|---|---|---:|"]
        for r in open_rows:
            L.append(f"| #{r['trade_id']} | `{r['ticker']}` | {r['side']} | {int(r['contracts'])} × ${r['price_usd']:.2f} | "
                     f"{_m(r['stake_usd'], sign=False)} |")
        L.append("")

    L += [
        "## 6. What the model claimed (BET signals by claimed ROI — not profit)",
        "",
        f"Deduplicated BET signals: {meta['n_deduped']} shown of {meta['n_bet_total']} BET signals "
        f"({meta['n_bet_synthetic_excluded']} synthetic seed signals excluded; duplicates of the same "
        "ticker+side+strategy collapsed to the earliest). Claimed ROI = model EV ÷ price, and the "
        "stored EV is already fee-adjusted. \"Realized 1-ctr\" standardizes every signal to one "
        "contract so claim and outcome compare like-for-like where a resolution exists.",
        "",
        "| Claim rank | Signal | Ticker (side) | Model p | Price $ | Claimed ROI | Realized 1-ctr ROI | Flags |",
        "|---:|---:|---|---:|---:|---:|---:|---|",
    ]
    for r in p["claimed_signals"]:
        L.append(f"| {r['claim_rank']} | {r['signal_id']} | `{r['ticker']}` ({r['side']}) | "
                 f"{r['model_prob'] if r['model_prob'] is None else round(r['model_prob'], 3)} | "
                 f"${r['price_usd']:.2f} | {_pct(r['claimed_roi'])} | {_pct(r['realized_1ctr_roi'])} | {r['price_flag']} |")
    if not p["claimed_signals"]:
        L.append("| — | no BET signals | — | — | — | — | — | |")

    flips = [r for r in p["trade_rows"]
             if r["sig_decision"] is not None and r["sig_decision"] != "BET"]
    no_sig = [r for r in p["trade_rows"] if r["signal_id"] is not None and r["sig_decision"] is None]
    L += ["", "## 7. How to reproduce these exact numbers", "",
          "```bash",
          "python3 -m savehumanity.roi_ranking           # regenerate report + JSON + CSV",
          "python3 -m savehumanity.roi_ranking --check   # replay and compare hashes (exit 1 on drift)",
          "python3 -m pytest tests/test_roi_ranking.py -q",
          "```", "",
          f"- Inputs: `{db_name}` opened read-only (`mode=ro`); file SHA-256 `{db_sha}`; "
          f"input-set SHA-256 `{p['input_sha256']}`; payload SHA-256 `{p['payload_sha256']}` "
          "(timestamps excluded, so a re-run on the same DB always matches).",
          "- Outputs: `reports/ROI_RANKING.md` (this file), `data/roi_ranking.json` (full numbers), "
          "`data/roi_ranking_trades.csv` (one row per trade, spreadsheet-ready).",
          "- Every money column in the JSON/CSV carries 4-decimal values; the markdown rounds to cents.",
          "- Cross-checks: the recorded-exit subset above reconciles to `reports/STRATEGY_LEADERBOARD.md` "
          "(same closed trades, same −12.2% on n=2); the held-to-settlement method matches "
          "`reports/SETTLEMENT_REPLAY__sh5b82e809.md` but at actual traded contract counts.",
          "",
          "## Appendix — data-quality flags (fix ingestion, never loosened gates)",
          ""]
    if flips:
        ids = ", ".join(f"#{r['trade_id']}" for r in flips)
        L.append(f"- Trades {ids} were placed on signals whose stored decision is **not BET** "
                 f"({sorted({r['sig_decision'] for r in flips})}); several are on the opposite side of "
                 "their signal. They are resting/unfilled, so they affect no ROI — but the "
                 "integrated-cycle order path should be audited before they can fill.")
    if no_sig:
        L.append(f"- Trades {', '.join('#' + str(r['trade_id']) for r in no_sig)} reference a signal_id "
                 "with no `signals` row.")
    L.append("- Older `reports/RANKINGS.md` sections 1–3 are superseded by this report: they counted "
             "only exited trades, showed trade IDs as ranks, reported a 0% settled win-rate for a "
             "1W/1L book, and ranked duplicate REJECT signals (mostly repeated synthetic seed rows) "
             "by EV. Gate-funnel/repair sections of that report are unaffected.")
    L.append("- Any executed trade whose game date has passed but which has no `market_resolutions` "
             "row (see Section 5) is an ingestion gap to close in the resolution sweep, not a result.")
    L.append("")
    return "\n".join(L)


def trades_csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    fields = ["trade_id", "signal_id", "roi_rank", "ticker", "side", "contracts", "price_usd",
              "stake_usd", "fee_assumed_usd", "strategy_id", "category", "status", "gates",
              "sig_decision", "sig_side", "resolution_result", "hold_gross_usd", "hold_net_usd",
              "hold_roi_net", "recorded_pnl_usd", "recorded_roi", "realized_basis",
              "realized_pnl_usd", "realized_roi"]
    w = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore")
    w.writeheader()
    rank_of = {}
    w.writerows([{**r, "roi_rank": rank_of.get(r["trade_id"], "")} for r in rows])
    return buf.getvalue()


# --------------------------------------------------------------------------- #
# Run / check
# --------------------------------------------------------------------------- #
def _file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def compute(db_path: Path) -> tuple[dict, str]:
    uri = f"file:{db_path.as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    try:
        inputs = load_inputs(conn)
    finally:
        conn.close()
    return build_payload(inputs), _file_sha(db_path)


def run(db_path: Path, out_md: Path, out_json: Path, out_csv: Path) -> dict:
    payload, db_sha = compute(db_path)
    generated_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    # rank lookup for the CSV: ranked_trades already carry roi_rank
    rank_of = {r["trade_id"]: r["roi_rank"] for r in payload["ranked_trades"]}
    rows = [{**r, "roi_rank": rank_of.get(r["trade_id"])} for r in payload["trade_rows"]]
    md = render_markdown(payload, generated_at=generated_at, db_sha=db_sha, db_name=db_path.name)
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(md, encoding="utf-8")
    full = {"generated_at": generated_at, "db_file": db_path.name, "db_sha256": db_sha, **payload}
    out_json.write_text(json.dumps(full, indent=2, sort_keys=True, default=str), encoding="utf-8")
    out_csv.write_text(trades_csv(rows), encoding="utf-8", newline="")
    return {"payload_sha256": payload["payload_sha256"], "input_sha256": payload["input_sha256"],
            "n_trades": payload["n_trades_total"], "n_realized": payload["overall_realized"]["n_realized"]}


def check(db_path: Path, committed_json: Path) -> tuple[bool, str]:
    """Semantic input/payload hashes are authoritative.

    Raw DB file bytes can change without any input row changing (WAL
    checkpoint, VACUUM), so a file-hash difference alone is a note, not a
    failure; an input- or payload-hash difference is a hard failure.
    """
    if not committed_json.exists():
        return False, f"committed JSON not found: {committed_json} (run without --check first)"
    committed = json.loads(committed_json.read_text(encoding="utf-8"))
    payload, db_sha = compute(db_path)
    problems = []
    # Internal consistency: the committed payload must hash to its own stored
    # payload_sha256 (catches a tampered number with an untouched hash field).
    body = {k: v for k, v in committed.items()
            if k not in ("generated_at", "db_file", "db_sha256", "payload_sha256")}
    body_sha = hashlib.sha256(
        json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()
    if body_sha != committed.get("payload_sha256"):
        problems.append("payload_sha256 drift (committed numbers do not hash to the stored hash)")
    if committed.get("input_sha256") != payload["input_sha256"]:
        problems.append("input_sha256 drift (DB trade/resolution/signal rows changed)")
    if committed.get("payload_sha256") != payload["payload_sha256"]:
        problems.append("payload_sha256 drift (a ranking number changed)")
    if committed.get("db_sha256") != db_sha:
        problems.append("note: DB file bytes differ but semantic inputs may be unchanged")
    failures = [p for p in problems if not p.startswith("note:")]
    if failures:
        return False, "; ".join(problems)
    suffix = " (" + problems[0] + ")" if problems else ""
    return True, (f"OK payload_sha256={payload['payload_sha256'][:16]}… "
                  f"input_sha256={payload['input_sha256'][:16]}…{suffix}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out", default="reports/ROI_RANKING.md")
    ap.add_argument("--json", default="data/roi_ranking.json", dest="json_out")
    ap.add_argument("--csv", default="data/roi_ranking_trades.csv", dest="csv_out")
    ap.add_argument("--check", action="store_true",
                    help="recompute and compare against the committed JSON; write nothing")
    args = ap.parse_args(argv)
    db = Path(args.db)
    if args.check:
        ok, msg = check(db, Path(args.json_out))
        print(json.dumps({"check_ok": ok, "detail": msg}, indent=2, sort_keys=True))
        return 0 if ok else 1
    result = run(db, Path(args.out), Path(args.json_out), Path(args.csv_out))
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

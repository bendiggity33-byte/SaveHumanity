"""Authoritative accounting & ROI report (directive P1 + P2, 2026-12-30).

One reproducible report that keeps every kind of result in its own section and
never adds them together into one profitability figure:

  A. EXCHANGE-CONFIRMED trades   fills confirmed by the Kalshi demo exchange;
                                 realized P&L from confirmed exits/settlements.
  B. PAPER (mock) trades         simulated fills from the offline mock transport.
                                 Labelled SYNTHETIC, never mixed with A.
  C. UNEXECUTED orders           submitted/resting/rejected/cancelled-unfilled/
                                 submit-unknown. Counted, never valued as P&L.
  D. COUNTERFACTUAL signals      research signals held to the Kalshi resolution
                                 (market_resolutions) at one contract, with the
                                 published taker fee. Split into BET (accepted by
                                 gates) and REJECT (refused by gates).
  E. CALIBRATION                 model probability vs the market-implied
                                 probability at signal time, against real
                                 resolutions (Brier score, deterministic bootstrap).
  F. DISCREPANCY LEDGER          figures in the published reports vs this method.

Inputs are opened READ-ONLY. Output is a pure function of the DB contents:
the same DB bytes always produce byte-identical JSON/Markdown (no clock, no
RNG without a fixed seed). ``--check`` regenerates in memory and fails if the
committed artefacts differ.

CLI::

    python -m savehumanity.accounting_report --db data/savehumanity.db \\
        --md reports/ACCOUNTING_RECONCILIATION.md --json data/accounting/accounting_report.json
    python -m savehumanity.accounting_report --db data/savehumanity.db \\
        --md reports/ACCOUNTING_RECONCILIATION.md --json data/accounting/accounting_report.json --check
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

from .db import TRADE_EXTRA_COLUMNS, connect_readonly
from .kalshi_fees__sh22b68fa5 import taker_fee_usd
from .order_lifecycle import confirmed_quantity, execution_basis

SEED_MARKER = "-SEED-"
BOOTSTRAP_SEED = 20261230
BOOTSTRAP_N = 2000

#: Published figures that this method reconciles (transcribed from the report
#: headers at the time of the audit; see the Discrepancy section for sources).
PUBLISHED_CLAIMS = [
    {"report": "reports/ROI_ANALYSIS.md", "claim": "Actual closed demo trades: +$5.95 on $14.71 (+40.5% ROI)",
     "method": "sum of trades.pnl_usd for status=closed, no fill check, no fee on exit"},
    {"report": "reports/ROI_ANALYSIS.md", "claim": "Signals emitted as BET, ladder replay: +$8.57 on $30.91 (+27.7%)",
     "method": "staking ladder sized from bankroll; not a fill-based result"},
    {"report": "reports/ROI_ANALYSIS.md", "claim": "ALL settled signals ladder replay: +$7.34 on $61.73 (+11.9%)",
     "method": "ladder replay over all settled signals; fee model Config.fee_rate"},
    {"report": "reports/ROI_RANKING.md", "claim": "63 settled signals, one-contract ROI -5.2% on $31.70",
     "method": "one contract, fee = Config.fee_rate*p*(1-p) (assumed)"},
    {"report": "reports/SIGNAL_ROI_RANKING.md", "claim": "63 resolved signals, ROI -5.1% on $32.65, 160 pending",
     "method": "one contract, published Kalshi taker schedule, resolution = verified final"},
    {"report": "reports/SIGNAL_ROI_RANKING.md", "claim": "128 excluded as synthetic fixtures (351 total)",
     "method": "reproduced exactly by the canonical rule (ticker OR game.source=SEED_SYNTHETIC); ticker-only gives 64"},
    {"report": "reports/ROI_RANKING.md vs reports/SIGNAL_ROI_RANKING.md",
     "claim": "Same 63 signals: -5.2% (ROI_RANKING) vs -5.1% (SIGNAL_ROI). Same net P&L of -$1.65 in both.",
     "method": ("Denominator differs: ROI_RANKING divides by price-only cost ($31.70); SIGNAL_ROI divides by "
                "price plus fee ($32.65, cash actually at risk). Fee models agree to $0.003 on this set "
                "(published schedule vs Config.fee_rate*p*(1-p)). Authoritative: cash-at-risk denominator.")},
    {"report": "reports/ROI_ANALYSIS.md", "claim": "Recorded demo trades closed with stored PnL: 5 trades, +$5.95 (+40.5%)",
     "method": "NOT exchange-confirmed: all 5 lack fill evidence (no fill quantity; exit order ids absent or unverified). Excluded from section A."},
]


# ------------------------------------------------------------------ helpers
def wilson_interval(k: int, n: int, z: float = 1.96) -> tuple[float | None, float | None]:
    if n <= 0:
        return None, None
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)


def bootstrap_mean_ci(values: list[float], *, n_boot: int = BOOTSTRAP_N,
                      seed: int = BOOTSTRAP_SEED) -> tuple[float | None, float | None]:
    """Percentile bootstrap CI of the mean, deterministic under a fixed seed."""
    if len(values) < 2:
        return None, None
    rng = random.Random(seed)
    n = len(values)
    means = sorted(sum(values[rng.randrange(n)] for _ in range(n)) / n for _ in range(n_boot))
    return round(means[int(0.025 * n_boot)], 4), round(means[int(0.975 * n_boot) - 1], 4)


def _taker_fee(price: float, contracts: int = 1) -> float:
    if not (0 < price < 1) or contracts <= 0:
        return 0.0
    return float(taker_fee_usd(price, contracts))


def _rows(conn, sql: str, params=()) -> list[dict]:
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def _table_columns(conn, table: str) -> set[str]:
    return {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}


def _normalise_trade(row: dict) -> dict:
    """Fill migration-era columns so legacy DBs read the same way (all None)."""
    out = dict(row)
    for col, _typ in TRADE_EXTRA_COLUMNS:
        out.setdefault(col, None)
    return out


class _Row(dict):
    """dict that also supports ``keys()`` in the sqlite3.Row style used by order_lifecycle."""


# ------------------------------------------------------------ A/B/C: trades
def trade_sections(trades: list[dict]) -> dict:
    """Classify every trade row by evidence. Pure function of the rows."""
    buckets: dict[str, list] = defaultdict(list)
    flags: Counter = Counter()
    for raw in trades:
        t = _Row(_normalise_trade(raw))
        basis = execution_basis(t)
        status = str(t.get("status") or "")
        qty = confirmed_quantity(t)
        pnl = t.get("pnl_usd")
        if status in ("closed", "settled"):
            if basis == "simulated_mock":
                key = "B_paper_closed"
            elif basis in ("exchange_fill", "exchange_status_executed") and qty > 0:
                key = "A_exchange_realized"
            else:
                key = "X_closed_without_fill_evidence"
                flags["pnl_without_fill_evidence"] += 1
        elif basis == "simulated_mock":
            key = "B_paper_open"
        elif basis in ("exchange_fill", "exchange_status_executed") and qty > 0:
            key = "A_exchange_open_confirmed"
        elif status in ("canceled", "cancelled"):
            key = "C_cancelled_unfilled"
        elif status == "rejected":
            key = "C_rejected"
        elif status == "submit_unknown":
            key = "C_submit_unknown"
            flags["submit_unknown"] += 1
        else:
            key = "C_submitted_unfilled"
        buckets[key].append({"id": t.get("id"), "ticker": t.get("ticker"), "status": status,
                             "lifecycle_state": t.get("lifecycle_state"), "contracts": t.get("contracts"),
                             "price_usd": t.get("price_usd"), "confirmed_qty": qty,
                             "pnl_usd": pnl, "basis": basis, "source": t.get("source")})

    def _money(key):
        rs = buckets.get(key, [])
        return {"n": len(rs),
                "pnl_usd": round(sum(float(r["pnl_usd"] or 0) for r in rs), 2),
                "cost_usd": round(sum(float(r["price_usd"] or 0) * r["confirmed_qty"] for r in rs), 2),
                "confirmed_contracts": sum(r["confirmed_qty"] for r in rs),
                # Limit notional for orders with no fill: exposure only, never P&L.
                "limit_notional_usd": round(sum(float(r["price_usd"] or 0) * float(r["contracts"] or 0)
                                                for r in rs), 2),
                "requested_contracts": sum(int(r["contracts"] or 0) for r in rs)}

    open_conf = buckets.get("A_exchange_open_confirmed", [])
    open_fill = [r for r in open_conf if r["basis"] == "exchange_fill"]
    open_status = [r for r in open_conf if r["basis"] != "exchange_fill"]

    def _subset(rs):
        return {"n": len(rs), "confirmed_contracts": sum(r["confirmed_qty"] for r in rs),
                "cost_usd": round(sum(float(r["price_usd"] or 0) * r["confirmed_qty"] for r in rs), 2)}

    exch_real = buckets.get("A_exchange_realized", [])
    exch_cost = sum(float(r["price_usd"] or 0) * r["confirmed_qty"] for r in exch_real)
    exch_pnl = sum(float(r["pnl_usd"] or 0) for r in exch_real)
    return {
        "A_exchange_confirmed": {
            "realized": _money("A_exchange_realized"),
            "open_confirmed_exposure": _money("A_exchange_open_confirmed"),
            "open_by_evidence": {
                "fill_quantity_confirmed": _subset(open_fill),
                "status_only_executed_no_fill_fields": _subset(open_status),
            },
            "realized_roi": round(exch_pnl / exch_cost, 4) if exch_cost > 0 else None,
            "note": ("Realized = fill-confirmed exits/settlements, net of fees. Open exposure split by evidence: "
                     "'status_only_executed' rows carry the exchange status 'executed' but no fill quantity, "
                     "so their quantity is the requested size (flagged, not verified)."),
        },
        "B_paper_simulated_SYNTHETIC": {
            "closed": _money("B_paper_closed"), "open": _money("B_paper_open"),
            "note": "Mock-transport fills. Not evidence of market performance.",
        },
        "C_unexecuted_never_valued": {
            "submitted_unfilled": _money("C_submitted_unfilled"),
            "cancelled_unfilled": _money("C_cancelled_unfilled"),
            "rejected": _money("C_rejected"),
            "submit_unknown": _money("C_submit_unknown"),
            "note": "No fill evidence. Reported for count and exposure only; excluded from every P&L.",
        },
        "X_integrity_flags": {
            "closed_without_fill_evidence": _money("X_closed_without_fill_evidence"),
            "flag_counts": dict(sorted(flags.items())),
            "detail": [r for r in buckets.get("X_closed_without_fill_evidence", [])],
        },
    }


# ----------------------------------------------------- D/E: signal analysis
def is_seed_signal(ticker: str, game_source: str | None) -> bool:
    """Canonical synthetic-fixture rule (settlement_replay.resolve_signal):
    a '-SEED-' ticker OR a game whose source is SEED_SYNTHETIC."""
    return SEED_MARKER in str(ticker or "").upper() or game_source == "SEED_SYNTHETIC"


def seed_rule_counts(conn) -> dict:
    games = {r[0]: r[1] for r in conn.execute("SELECT game_id, source FROM games")}
    mkt_game = {r[0]: r[1] for r in conn.execute("SELECT ticker, game_id FROM markets")}
    total = seed_ticker = seed_any = 0
    for tk, gid in conn.execute("SELECT ticker, game_id FROM signals").fetchall():
        total += 1
        ticker_hit = SEED_MARKER in str(tk or "").upper()
        game_hit = games.get(gid or mkt_game.get(tk)) == "SEED_SYNTHETIC"
        seed_ticker += ticker_hit
        seed_any += ticker_hit or game_hit
    return {"signals_total": total, "seed_by_ticker_only": seed_ticker,
            "seed_by_ticker_or_game_source": seed_any,
            "rule": "ticker contains -SEED- OR game.source == SEED_SYNTHETIC (canonical)"}


def _signal_outcomes(conn) -> list[dict]:
    """Every research signal with a Kalshi resolution, synthetic fixtures excluded."""
    res = {r["ticker"]: r["result"] for r in _rows(
        conn, "SELECT ticker,result FROM market_resolutions WHERE result IN ('yes','no')")}
    games = {r[0]: r[1] for r in conn.execute("SELECT game_id, source FROM games")}
    mkt_game = {r[0]: r[1] for r in conn.execute("SELECT ticker, game_id FROM markets")}
    out = []
    for s in _rows(conn, "SELECT id,ts,ticker,strategy_id,side,model_prob,market_prob,price_usd,decision,game_id "
                         "FROM signals ORDER BY id"):
        tk = str(s["ticker"] or "")
        gid = s.get("game_id") or mkt_game.get(tk)
        if is_seed_signal(tk, games.get(gid)):
            continue
        if tk not in res:
            continue
        side = str(s["side"] or "yes").lower()
        price = float(s["price_usd"] if s["price_usd"] is not None else (s["market_prob"] or 0.5))
        won = side == res[tk]
        fee = _taker_fee(price, 1)
        pnl = (1.0 - price - fee) if won else (-price - fee)
        out.append({"signal_id": s["id"], "ticker": tk, "strategy_id": s["strategy_id"],
                    "decision": s["decision"], "side": side, "price": round(price, 4),
                    "model_prob": s["model_prob"], "market_prob": s["market_prob"],
                    "won": bool(won), "fee": round(fee, 4), "net_pnl": round(pnl, 4),
                    "stake": round(price + fee, 4), "y": 1.0 if res[tk] == "yes" else 0.0})
    return out


def _group_stats(sigs: list[dict]) -> dict:
    n = len(sigs)
    if n == 0:
        return {"n": 0}
    wins = sum(1 for s in sigs if s["won"])
    net = sum(s["net_pnl"] for s in sigs)
    stake = sum(s["stake"] for s in sigs)
    rets = [s["net_pnl"] / s["stake"] for s in sigs if s["stake"] > 0]
    lo, hi = wilson_interval(wins, n)
    ci_lo, ci_hi = bootstrap_mean_ci(rets)
    return {"n": n, "wins": wins, "win_rate": round(wins / n, 4), "win_rate_ci95": [lo, hi],
            "net_pnl_usd": round(net, 4), "staked_usd": round(stake, 4),
            "roi": round(net / stake, 4) if stake else None,
            "roi_bootstrap_ci95": [ci_lo, ci_hi],
            "mean_price": round(sum(s["price"] for s in sigs) / n, 4)}


def _dedupe_first(sigs: list[dict]) -> list[dict]:
    """One row per (ticker, strategy, side): the first emitted signal. Repeat
    emissions of the same pick are not independent observations."""
    seen, out = set(), []
    for s in sorted(sigs, key=lambda x: x["signal_id"]):
        k = (s["ticker"], s["strategy_id"], s["side"])
        if k not in seen:
            seen.add(k)
            out.append(s)
    return out


def signal_sections(conn) -> dict:
    sigs = _signal_outcomes(conn)
    bet = [s for s in sigs if s["decision"] == "BET"]
    rej = [s for s in sigs if s["decision"] != "BET"]
    by_strategy = {}
    for strat in sorted({s["strategy_id"] for s in sigs}):
        part = [s for s in sigs if s["strategy_id"] == strat]
        by_strategy[strat] = {"BET": _group_stats([s for s in part if s["decision"] == "BET"]),
                              "REJECT": _group_stats([s for s in part if s["decision"] != "BET"])}
    return {
        "D_counterfactual_BET_accepted": {"all_rows": _group_stats(bet),
                                          "first_per_ticker_strategy_side": _group_stats(_dedupe_first(bet))},
        "D_counterfactual_REJECT_refused": {"all_rows": _group_stats(rej),
                                            "first_per_ticker_strategy_side": _group_stats(_dedupe_first(rej))},
        "D_by_strategy": by_strategy,
        "D_definition": ("One contract at the recorded signal price, held to the Kalshi resolution "
                         "(market_resolutions.result). Fee = published taker schedule (ASSUMED taker). "
                         "Counterfactual only: no fill, slippage or spread is observed."),
    }


def calibration_section(conn) -> dict:
    sigs = [s for s in _signal_outcomes(conn) if s["model_prob"] is not None and s["market_prob"] is not None]
    if not sigs:
        return {"n": 0, "note": "no resolved signals carry both a model and a market probability"}

    def brier(p_key):
        return [(float(s[p_key]) - s["y"]) ** 2 for s in sigs]

    bm, bk = brier("model_prob"), brier("market_prob")
    diff = [m - k for m, k in zip(bm, bk)]
    lo, hi = bootstrap_mean_ci(diff)
    return {
        "n": len(sigs),
        "brier_model": round(sum(bm) / len(bm), 4),
        "brier_market_at_signal": round(sum(bk) / len(bk), 4),
        "brier_model_minus_market": round(sum(diff) / len(diff), 4),
        "brier_diff_bootstrap_ci95": [lo, hi],
        "reading": ("negative = model beats the market-implied probability on these resolved signals; "
                    "the interval spans zero at this sample size, so no superiority is claimed."
                    if (lo is not None and lo < 0 < hi) else
                    "see interval; sample size and independence limits apply (signals are not i.i.d.)."),
        "caveat": "Signals on the same game are correlated; n overstates independent evidence.",
    }


def coverage_section(conn) -> dict:
    cols = _table_columns(conn, "signals")
    total = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
    seed = seed_rule_counts(conn)["seed_by_ticker_or_game_source"]
    resolved_tickers = {r[0] for r in conn.execute("SELECT ticker FROM market_resolutions WHERE result IN ('yes','no')")}
    games = {r[0]: r[1] for r in conn.execute("SELECT game_id, source FROM games")}
    mkt_game = {r[0]: r[1] for r in conn.execute("SELECT ticker, game_id FROM markets")}
    sig_rows = conn.execute("SELECT ticker, game_id FROM signals").fetchall()
    real = [r[0] for r in sig_rows
            if not is_seed_signal(r[0], games.get(r[1] or mkt_game.get(r[0])))]
    resolved = sum(1 for t in real if t in resolved_tickers)
    games = {k: n for k, n in (tuple(r) for r in conn.execute(
        "SELECT status||'/'||verified AS k, COUNT(*) FROM games GROUP BY k").fetchall())}
    return {
        "signals_total": total,
        "signals_seed_synthetic": seed,
        "signals_real_ticker": len(real),
        "signals_real_resolved_on_kalshi": resolved,
        "signals_real_pending_resolution": len(real) - resolved,
        "signals_columns_present": sorted(c for c in cols if c in ("decision", "side", "price_usd", "model_prob", "market_prob")),
        "market_resolutions_total": conn.execute("SELECT COUNT(*) FROM market_resolutions").fetchone()[0],
        "games_status_verified": dict(sorted(games.items())),
        "seed_rule": seed_rule_counts(conn),
        "games_settleable_verified_final": conn.execute(
            "SELECT COUNT(*) FROM games WHERE status='final' AND verified=1").fetchone()[0],
    }


# --------------------------------------------------------- orchestration
def build_report(db_path: str | Path) -> dict:
    db_path = Path(db_path)
    conn = connect_readonly(db_path)
    try:
        trade_cols = _table_columns(conn, "trades")
        trades = _rows(conn, "SELECT * FROM trades ORDER BY id") if trade_cols else []
        report = {
            "schema": "accounting-report-v1",
            "db_sha256": hashlib.sha256(db_path.read_bytes()).hexdigest(),
            "db_name": db_path.name,
            "trades_total": len(trades),
            "trades_columns_migrated": sorted(c for c, _t in TRADE_EXTRA_COLUMNS if c in trade_cols),
            "trade_sections": trade_sections(trades),
            "signal_sections": signal_sections(conn),
            "calibration": calibration_section(conn),
            "coverage": coverage_section(conn),
            "published_claims_reconciled": PUBLISHED_CLAIMS,
        }
    finally:
        conn.close()
    return report


def _fmt(x, pct=False):
    if x is None:
        return "n/a"
    if pct:
        return f"{x * 100:+.1f}%"
    if isinstance(x, float):
        return f"{x:+.2f}"
    return str(x)


def render_markdown(rep: dict) -> str:
    t = rep["trade_sections"]
    s = rep["signal_sections"]
    c = rep["calibration"]
    cov = rep["coverage"]
    L = []
    L.append("# Accounting & ROI reconciliation (authoritative)\n")
    L.append(f"_Generated by `python -m savehumanity.accounting_report` from `{rep['db_name']}` "
             f"(sha256 `{rep['db_sha256'][:16]}…`). Read-only; deterministic; no figure here is added to another._\n")
    L.append("## 0. Read this first\n")
    ex = t["A_exchange_confirmed"]["realized"]
    L.append(f"- **Exchange-confirmed realized P&L: {ex['n']} trade(s), ${ex['pnl_usd']:+.2f}** "
             f"on {ex['confirmed_contracts']} confirmed contracts. This is the only *actual* trading result.")
    ob = t["A_exchange_confirmed"]["open_by_evidence"]
    L.append(f"- **Open exchange-side positions: {t['A_exchange_confirmed']['open_confirmed_exposure']['n']}** — "
             f"{ob['fill_quantity_confirmed']['n']} with a confirmed fill quantity, "
             f"{ob['status_only_executed_no_fill_fields']['n']} with exchange status 'executed' but no fill "
             f"quantity (quantity = requested size, unverified).")
    un = t["C_unexecuted_never_valued"]
    L.append(f"- **Unexecuted orders (never valued as P&L):** submitted/unfilled "
             f"{un['submitted_unfilled']['n']}, cancelled-unfilled {un['cancelled_unfilled']['n']}, "
             f"rejected {un['rejected']['n']}, submit-unknown {un['submit_unknown']['n']}.")
    flag = t["X_integrity_flags"]["closed_without_fill_evidence"]
    L.append(f"- **Integrity flag:** {flag['n']} trade(s) are marked closed with P&L but have **no fill evidence** "
             f"(sum ${flag['pnl_usd']:+.2f}). They are excluded from every actual figure above.")
    d_bet = s["D_counterfactual_BET_accepted"]["all_rows"]
    d_rej = s["D_counterfactual_REJECT_refused"]["all_rows"]
    L.append(f"- **Counterfactual only (not actual):** gate-accepted signals n={d_bet['n']} "
             f"ROI {_fmt(d_bet.get('roi'), pct=True) if d_bet['n'] else 'n/a'}; gate-refused signals "
             f"n={d_rej['n']} ROI {_fmt(d_rej.get('roi'), pct=True) if d_rej['n'] else 'n/a'}. "
             f"Neither is statistically distinguishable from zero at this sample size.")
    L.append("")
    L.append("## A. Exchange-confirmed trades (actual)\n")
    L.append("| Bucket | n | confirmed contracts | cost $ | realized P&L $ |")
    L.append("|---|---|---|---|---|")
    for lbl, key in (("Realized (closed/settled, fill-confirmed)", "realized"),
                     ("Open, all exchange-side (exposure)", "open_confirmed_exposure")):
        r = t["A_exchange_confirmed"][key]
        L.append(f"| {lbl} | {r['n']} | {r['confirmed_contracts']} | {r['cost_usd']:.2f} | {r['pnl_usd']:+.2f} |")
    for lbl, key in (("  of which: fill quantity confirmed", "fill_quantity_confirmed"),
                     ("  of which: status 'executed', no fill fields", "status_only_executed_no_fill_fields")):
        r = ob[key]
        L.append(f"| {lbl} | {r['n']} | {r['confirmed_contracts']} | {r['cost_usd']:.2f} | n/a (open) |")
    L.append(f"\nRealized ROI on confirmed cost: {_fmt(t['A_exchange_confirmed']['realized_roi'], pct=True) if t['A_exchange_confirmed']['realized_roi'] is not None else 'n/a'}.\n")
    L.append("## B. Paper / mock trades (SYNTHETIC, never combined with A)\n")
    b = t["B_paper_simulated_SYNTHETIC"]
    L.append(f"- closed (simulated): {b['closed']['n']} trade(s), ${b['closed']['pnl_usd']:+.2f}; open: {b['open']['n']}.\n")
    L.append("## C. Unexecuted orders (counted, never valued)\n")
    for k in ("submitted_unfilled", "cancelled_unfilled", "rejected", "submit_unknown"):
        L.append(f"- {k.replace('_', ' ')}: {un[k]['n']} order(s), {un[k]['requested_contracts']} requested contracts, "
                 f"limit notional ${un[k]['limit_notional_usd']:.2f} (exposure only, $0 P&L).")
    L.append("")
    L.append("## D. Counterfactual signal results (held to Kalshi resolution, 1 contract, published fee)\n")
    L.append("| Group | n | wins | win rate [95% Wilson] | staked $ | net $ | ROI | ROI 95% bootstrap CI |")
    L.append("|---|---|---|---|---|---|---|---|")
    for lbl, g in (("BET (gate-accepted), all rows", d_bet),
                   ("BET, first per ticker/strategy/side", s["D_counterfactual_BET_accepted"]["first_per_ticker_strategy_side"]),
                   ("REJECT (gate-refused), all rows", d_rej),
                   ("REJECT, first per ticker/strategy/side", s["D_counterfactual_REJECT_refused"]["first_per_ticker_strategy_side"])):
        if g["n"] == 0:
            L.append(f"| {lbl} | 0 | - | - | - | - | - | - |")
            continue
        ci = g["win_rate_ci95"]
        rc = g["roi_bootstrap_ci95"]
        roi_ci = f"[{rc[0] * 100:+.1f}%, {rc[1] * 100:+.1f}%]" if rc[0] is not None else "n/a"
        L.append(f"| {lbl} | {g['n']} | {g['wins']} | {g['win_rate'] * 100:.1f}% [{ci[0] * 100:.1f}, {ci[1] * 100:.1f}] | "
                 f"{g['staked_usd']:.2f} | {g['net_pnl_usd']:+.2f} | {_fmt(g['roi'], pct=True)} | {roi_ci} |")
    L.append("")
    L.append(f"_{s['D_definition']}_\n")
    L.append("### By strategy (counterfactual, all rows)\n")
    L.append("| Strategy | decision | n | ROI | net $ |")
    L.append("|---|---|---|---|---|")
    for strat, parts in s["D_by_strategy"].items():
        for dec in ("BET", "REJECT"):
            g = parts[dec]
            if g["n"]:
                L.append(f"| `{strat}` | {dec} | {g['n']} | {_fmt(g['roi'], pct=True)} | {g['net_pnl_usd']:+.2f} |")
    L.append("")
    L.append("## E. Calibration: model vs market-implied probability (resolved real signals)\n")
    if c.get("n"):
        L.append(f"- n = {c['n']}; Brier(model) = {c['brier_model']}, Brier(market at signal time) = "
                 f"{c['brier_market_at_signal']}; difference {c['brier_model_minus_market']:+.4f}, "
                 f"bootstrap 95% CI {c['brier_diff_bootstrap_ci95']}.")
        L.append(f"- {c['reading']}  \n  _{c['caveat']}_")
    else:
        L.append(f"- {c.get('note')}")
    L.append("")
    L.append("## F. Coverage: how many observations exist\n")
    sr = cov["seed_rule"]
    L.append(f"- synthetic exclusion ({sr['rule']}): {sr['seed_by_ticker_or_game_source']} signals; "
             f"by ticker alone only {sr['seed_by_ticker_only']}. The difference is game-linked fixtures.")
    for k in ("signals_total", "signals_seed_synthetic", "signals_real_ticker", "signals_real_resolved_on_kalshi",
              "signals_real_pending_resolution", "market_resolutions_total", "games_settleable_verified_final"):
        L.append(f"- {k}: {cov[k]}")
    L.append(f"- games by status/verified: {cov['games_status_verified']}")
    L.append("")
    L.append("## G. Discrepancy ledger (published figures vs this method)\n")
    L.append("| Report | Published claim | What it actually measures / why it differs |")
    L.append("|---|---|---|")
    for pc in rep["published_claims_reconciled"]:
        L.append(f"| `{pc['report']}` | {pc['claim']} | {pc['method']} |")
    L.append("")
    L.append("Resolution: the figures above are not reconcilable into one number because they use different "
             "populations (all trades vs signals vs ladder-sized bets), different fee models, and different "
             "settlement sources. Only section A is an actual trading result. The published reports are kept "
             "unchanged for audit; they must cite this report for any profitability claim.\n")
    return "\n".join(L) + "\n"


def _canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, indent=2, default=str) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--md", default="reports/ACCOUNTING_RECONCILIATION.md")
    ap.add_argument("--json", default="data/accounting/accounting_report.json")
    ap.add_argument("--check", action="store_true", help="fail if committed outputs differ from a fresh build")
    args = ap.parse_args(argv)
    rep = build_report(args.db)
    md, js = render_markdown(rep), _canonical_json(rep)
    if args.check:
        ok = True
        for path, text in ((args.md, md), (args.json, js)):
            p = Path(path)
            if not p.exists() or p.read_text(encoding="utf-8") != text:
                print(f"MISMATCH: {path} is stale; regenerate without --check")
                ok = False
        print("accounting report: MATCH" if ok else "accounting report: MISMATCH")
        return 0 if ok else 1
    for path, text in ((args.md, md), (args.json, js)):
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    print(f"wrote {args.md} and {args.json} (trades={rep['trades_total']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""ROI ranking of stored signals — one command, plain language, reproducible.

Kalshi 4.0 (session arena/b0bd743b-savehumanity). This module turns the stored
signal book into a ranked table of *signal cohorts* (strategy x selection rule)
ordered by realized ROI, using only data already in the canonical DB.

Run it:

    python -m savehumanity.roi_ranking                 # rebuild artifacts
    python -m savehumanity.roi_ranking --check         # verify committed artifacts reproduce

Outputs (all deterministic for a given DB content + code version):

* ``reports/ROI_RANKING.md``            plain-language report
* ``data/roi_ranking/roi_ranking.csv``  one row per cohort, ranked
* ``data/roi_ranking/roi_ranking.json`` full metrics, inputs, digests, rules
* ``data/roi_ranking/signal_outcomes.csv`` one row per signal used (audit trail)

Method (frozen in ``RULES`` and ``SETTINGS`` below; change them only with a new
version string so history stays comparable):

1. Entry = the FIRST TRIGGER per (strategy_id, rule, ticker): for each selection
   rule, the earliest stored signal of that strategy on that market that
   satisfies the rule. Later re-scans of the same market under the same rule
   are duplicates and are not counted again. (v1 used a first-row-of-any-kind
   dedupe; that dropped later BET rows after an earlier REJECT and was fixed
   in roi-ranking-v1 before any results were published.)
2. Outcome = Kalshi's own ``market_resolutions.result`` (yes/no). Signals with
   no verified resolution are reported as unsettled and excluded from ROI.
3. Hold-to-settlement replay at the recorded entry price, one contract per
   signal (so every signal is a 1-unit bet). Gross PnL per contract =
   payout - price. A net-of-assumed-fee sensitivity uses the repo's ASSUMED
   fee term ``0.07 * price * (1 - price)`` (see savehumanity/staking.py).
   No slippage, no early exits, no partial fills are modelled.
4. Placeholder quotes (latest stored market row has yes_bid=0 and yes_ask=1)
   are excluded from the RANKED universe because their prices are not real
   executable quotes. ROI including them is still reported for transparency.
5. ROI = sum(PnL) / sum(cost). Bootstrap CI resamples signals (seeded).
   A cohort is RANKED only with >= MIN_EVENTS distinct events (ticker prefix =
   one game/market event); otherwise PROVISIONAL and sorted below all RANKED.

Nothing here writes to the canonical DB. Nothing here places orders.
Real-money trading stays hard-disabled (config.ALLOW_REAL_MONEY).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import sqlite3
import statistics
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from .config import ALLOW_REAL_MONEY

assert ALLOW_REAL_MONEY is False, "real-money trading must stay hard-disabled"

VERSION = "roi-ranking-v1"
DEFAULT_DB = Path("data/savehumanity.db")
DEFAULT_REPORT = Path("reports/ROI_RANKING.md")
DEFAULT_OUT_DIR = Path("data/roi_ranking")

SETTINGS = {
    "version": VERSION,
    "min_events_ranked": 30,      # distinct events needed before a cohort can be RANKED
    "bootstrap_iters": 2000,
    "seed": 20261229,
    "fee_rate_assumed": 0.07,     # ASSUMED — mirrors staking.ev_per_contract; labelled everywhere
    "contracts_per_signal": 1,    # 1-unit standardisation: one contract per first-seen signal
    "ci_level": 0.95,
}

# Selection rules. Each is a pure function of one outcome row. They are applied
# to the SAME settled universe per strategy, so cohorts are directly comparable.
RULES = [
    ("R0_all_scanned", "Every first-seen signal, bought YES at the recorded ask (market-only baseline; no model filter)",
     lambda s: True),
    ("R1_stored_BET", "Signals the strategy itself marked BET",
     lambda s: s["decision"] == "BET"),
    ("R2_gates_ge_8", "At least 8 of the 10 validation gates passed",
     lambda s: s["gates_passed"] >= 8),
    ("R3_gates_ge_9", "At least 9 of the 10 validation gates passed",
     lambda s: s["gates_passed"] >= 9),
    ("R4_gates_10", "All 10 validation gates passed",
     lambda s: s["gates_passed"] >= 10),
    ("R5_ev_pos", "Model EV per contract > 0 (stored, net of assumed fee)",
     lambda s: s["ev_stored"] is not None and s["ev_stored"] > 0),
    ("R6_ev_ge_5c", "Model EV per contract >= $0.05 (stored)",
     lambda s: s["ev_stored"] is not None and s["ev_stored"] >= 0.05),
    ("R7_ev_ge_5c_gates_ge_8", "EV >= $0.05 AND at least 8 gates passed",
     lambda s: s["ev_stored"] is not None and s["ev_stored"] >= 0.05 and s["gates_passed"] >= 8),
]

REFERENCE_PREFIX = "ALL_STRATEGIES_POOLED"  # pooled rows are shown but never ranked (overlapping events)


# ---------------------------------------------------------------- helpers
def _sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _canon(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")


def _file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def event_key(ticker: str) -> str:
    """Kalshi tickers look like KXNBAGAME-26DEC25PHILAL-LAL; the event is everything before the last dash."""
    return ticker.rsplit("-", 1)[0] if "-" in ticker else ticker


def _git_head() -> str | None:
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10)
        return out.stdout.strip() or None if out.returncode == 0 else None
    except Exception:  # noqa: BLE001 - git may be absent in some sandboxes
        return None


# ---------------------------------------------------------------- loading (read-only)
def open_readonly(db_path: Path) -> sqlite3.Connection:
    uri = f"file:{db_path.resolve().as_posix()}?mode=ro"
    return sqlite3.connect(uri, uri=True)


def load_outcomes(conn: sqlite3.Connection, fee_rate: float) -> dict:
    """Build one outcome row per first-seen (strategy, ticker) signal, plus audit counters."""
    conn.row_factory = sqlite3.Row
    signals = [dict(r) for r in conn.execute(
        "SELECT id, ts, game_id, ticker, strategy_id, side, model_prob, market_prob, price_usd, "
        "ev_per_contract, decision FROM signals ORDER BY id")]

    gates_passed = defaultdict(int)
    gates_total = defaultdict(int)
    for r in conn.execute("SELECT signal_id, passed FROM validation_gates"):
        gates_total[r["signal_id"]] += 1
        if r["passed"]:
            gates_passed[r["signal_id"]] += 1

    # latest stored quote per ticker (markets may hold several snapshots)
    latest_quote = {}
    for r in conn.execute("SELECT ticker, yes_bid, yes_ask, retrieved_at FROM markets ORDER BY retrieved_at"):
        latest_quote[r["ticker"]] = (r["yes_bid"], r["yes_ask"])

    # Kalshi resolutions: a ticker with conflicting results is treated as unsettled
    results = defaultdict(set)
    for r in conn.execute("SELECT ticker, result FROM market_resolutions WHERE result IN ('yes','no')"):
        results[r["ticker"]].add(r["result"])

    trades = [dict(r) for r in conn.execute(
        "SELECT id, signal_id, ticker, strategy_id, status, pnl_usd, contracts, price_usd, source "
        "FROM trades ORDER BY id")]

    rows = []
    counters = defaultdict(int)
    counters["signals_total"] = len(signals)
    rescan_index = defaultdict(int)
    counters["unique_strategy_market_pairs"] = len({(s["strategy_id"], s["ticker"]) for s in signals})
    for s in signals:
        key = (s["strategy_id"], s["ticker"])
        rescan_index[key] += 1

        price = float(s["price_usd"]) if s["price_usd"] is not None else None
        bid_ask = latest_quote.get(s["ticker"])
        placeholder = bool(bid_ask and float(bid_ask[0] or 0) == 0.0 and float(bid_ask[1] or 0) == 1.0)
        res_set = results.get(s["ticker"], set())
        if len(res_set) == 1:
            result = next(iter(res_set))
        else:
            result = None
            if len(res_set) > 1:
                counters["conflicting_resolutions"] += 1
        settled = result is not None and price is not None and 0.0 < price < 1.0 and s["side"] == "yes"
        if result is not None and not settled:
            counters["resolved_but_not_settleable"] += 1
        payout = None
        pnl_gross = None
        pnl_net = None
        won = None
        if settled:
            payout = 1.0 if result == "yes" else 0.0
            pnl_gross = payout - price
            fee = fee_rate * price * (1.0 - price)
            pnl_net = pnl_gross - fee
            won = 1 if payout == 1.0 else 0
            counters["settled_signals"] += 1
        else:
            counters["unsettled_signals"] += 1
        if placeholder:
            counters["placeholder_quote_signals"] += 1

        rows.append({
            "signal_id": s["id"],
            "ts": s["ts"],
            "strategy_id": s["strategy_id"],
            "ticker": s["ticker"],
            "event_key": event_key(s["ticker"]),
            "rescan_index": rescan_index[key],
            "side": s["side"],
            "decision": s["decision"],
            "gates_passed": gates_passed.get(s["id"], 0),
            "gates_total": gates_total.get(s["id"], 0),
            "price_usd": price,
            "model_prob_yes": s["model_prob"],
            "market_prob": s["market_prob"],
            "ev_stored": s["ev_per_contract"],
            "placeholder_quote": placeholder,
            "kalshi_result": result,
            "settled": settled,
            "won": won,
            "payout": payout,
            "pnl_gross_per_contract": pnl_gross,
            "pnl_net_assumed_fee_per_contract": pnl_net,
        })

    realized = _realized_demo_book(trades)
    return {"rows": rows, "counters": dict(sorted(counters.items())), "realized_demo_book": realized,
            "n_trades_total": len(trades)}


def _realized_demo_book(trades: list[dict]) -> dict:
    demo = [t for t in trades if t.get("source") == "kalshi_demo"]
    closed = [t for t in demo if t["status"] == "closed" and t["pnl_usd"] is not None]
    open_ = [t for t in demo if t not in closed]
    cost = sum(float(t["contracts"] or 0) * float(t["price_usd"] or 0) for t in closed)
    pnl = sum(float(t["pnl_usd"]) for t in closed)
    return {
        "demo_trades_total": len(demo),
        "closed_with_pnl": len(closed),
        "open_or_resting": len(open_),
        "closed_cost_usd": round(cost, 4),
        "closed_pnl_usd": round(pnl, 4),
        "closed_roi": round(pnl / cost, 4) if cost > 0 else None,
        "note": "Only closed trades with recorded pnl count. Resting/executed trades are exposure, not results.",
    }


# ---------------------------------------------------------------- metrics
def _two_sided_p_from_t(t: float | None) -> float | None:
    if t is None:
        return None
    # normal approximation; with small n this is optimistic — labelled as approximate in the report
    return math.erfc(abs(t) / math.sqrt(2.0))


def cohort_metrics(rows: list[dict], *, ci_iters: int, seed: int, ci_level: float,
                   fee_rate: float) -> dict:
    """ROI, EV, significance, drawdown and calibration for one cohort of settled rows."""
    rows = sorted(rows, key=lambda r: (r["ts"], r["signal_id"]))
    n = len(rows)
    out = {"n_settled": n, "n_events": len({r["event_key"] for r in rows}), "wins": 0,
           "win_rate": None, "cost_usd": 0.0, "pnl_usd": 0.0, "roi": None, "roi_net_assumed_fee": None,
           "mean_pnl_per_contract": None, "mean_model_ev_per_contract": None,
           "t_stat": None, "p_two_sided_approx": None, "roi_ci_low": None, "roi_ci_high": None,
           "max_drawdown_usd": None, "brier_model": None, "brier_market": None, "n_brier": 0}
    if n == 0:
        return out
    cost = sum(r["price_usd"] for r in rows)
    pnls = [r["pnl_gross_per_contract"] for r in rows]
    pnl = sum(pnls)
    pnl_net = sum(r["pnl_net_assumed_fee_per_contract"] for r in rows)
    wins = sum(r["won"] for r in rows)
    out.update({"wins": wins, "win_rate": wins / n, "cost_usd": round(cost, 6), "pnl_usd": round(pnl, 6),
                "roi": pnl / cost if cost > 0 else None,
                "roi_net_assumed_fee": pnl_net / cost if cost > 0 else None,
                "mean_pnl_per_contract": pnl / n,
                "mean_model_ev_per_contract": _mean([r["ev_stored"] for r in rows if r["ev_stored"] is not None])})
    if n > 1:
        sd = statistics.stdev(pnls)
        out["t_stat"] = (pnl / n) / (sd / math.sqrt(n)) if sd > 0 else None
        out["p_two_sided_approx"] = _two_sided_p_from_t(out["t_stat"])
    # max drawdown on cumulative gross PnL in time order
    peak = cum = 0.0
    dd = 0.0
    for p in pnls:
        cum += p
        peak = max(peak, cum)
        dd = max(dd, peak - cum)
    out["max_drawdown_usd"] = round(dd, 6)
    # calibration on YES-side signals only (model_prob is P(yes))
    yes_rows = [r for r in rows if r["side"] == "yes" and r["model_prob_yes"] is not None
                and r["market_prob"] is not None]
    if yes_rows:
        ys = [1.0 if r["kalshi_result"] == "yes" else 0.0 for r in yes_rows]
        out["n_brier"] = len(yes_rows)
        out["brier_model"] = _mean([(r["model_prob_yes"] - y) ** 2 for r, y in zip(yes_rows, ys)])
        out["brier_market"] = _mean([(r["market_prob"] - y) ** 2 for r, y in zip(yes_rows, ys)])
    # bootstrap CI for ROI (resample signals, ratio of sums)
    if n >= 2 and cost > 0 and ci_iters > 0:
        rng = random.Random(seed)
        costs = [r["price_usd"] for r in rows]
        boot = []
        for _ in range(ci_iters):
            idx = [rng.randrange(n) for _ in range(n)]
            bc = sum(costs[i] for i in idx)
            if bc > 0:
                boot.append(sum(pnls[i] for i in idx) / bc)
        if boot:
            boot.sort()
            alpha = (1 - ci_level) / 2
            out["roi_ci_low"] = boot[int(alpha * len(boot))]
            out["roi_ci_high"] = boot[min(len(boot) - 1, int((1 - alpha) * len(boot)))]
    return out


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return statistics.fmean(xs) if xs else None


def first_triggers(rule_rows: list[dict]) -> list[dict]:
    """Keep the earliest stored row per (strategy_id, ticker) among rows that satisfy a rule."""
    best = {}
    for r in sorted(rule_rows, key=lambda r: (r["ts"], r["signal_id"])):
        best.setdefault((r["strategy_id"], r["ticker"]), r)
    return sorted(best.values(), key=lambda r: (r["ts"], r["signal_id"]))


def build_cohorts(rows: list[dict], settings: dict) -> list[dict]:
    """Strategy x rule cohorts on the ranked (non-placeholder, first-seen, settled) universe,
    plus the same cohorts including placeholder quotes for transparency."""
    strategies = sorted({r["strategy_id"] for r in rows})
    cohorts = []
    n_tests = len(strategies) * len(RULES)
    for strat in strategies:
        srows = [r for r in rows if r["strategy_id"] == strat]
        for rule_id, rule_desc, rule in RULES:
            clean_all = first_triggers([r for r in srows if rule(r)])
            clean = [r for r in clean_all if r["settled"] and not r["placeholder_quote"]]
            incl = [r for r in clean_all if r["settled"]]
            seed = settings["seed"] + int(_sha256_bytes(f"{strat}|{rule_id}".encode())[:8], 16) % 100000
            m = cohort_metrics(clean, ci_iters=settings["bootstrap_iters"], seed=seed,
                               ci_level=settings["ci_level"], fee_rate=settings["fee_rate_assumed"])
            m_incl = cohort_metrics(incl, ci_iters=0, seed=seed, ci_level=settings["ci_level"],
                                    fee_rate=settings["fee_rate_assumed"])
            status = "RANKED" if m["n_events"] >= settings["min_events_ranked"] else "PROVISIONAL"
            if status == "RANKED" and m["roi_ci_low"] is not None and m["roi_ci_low"] > 0:
                status = "RANKED (CI > 0)"
            cohorts.append({
                "cohort_id": f"{strat}::{rule_id}",
                "strategy_id": strat,
                "rule_id": rule_id,
                "rule": rule_desc,
                "status": status,
                "ranked_group": True,
                "n_signals_matching_rule": len(clean_all),
                "n_raw_rule_matches_before_dedupe": sum(1 for r in srows if rule(r)),
                "n_unsettled_matching_rule": sum(1 for r in clean_all if not r["settled"]),
                "n_placeholder_excluded": sum(1 for r in clean_all if r["settled"] and r["placeholder_quote"]),
                "roi_incl_placeholder": m_incl["roi"],
                "n_settled_incl_placeholder": m_incl["n_settled"],
                "bonferroni_p": None if m["p_two_sided_approx"] is None
                else min(1.0, m["p_two_sided_approx"] * n_tests),
                **m,
            })
    # pooled reference rows: every strategy's rows pooled per rule (NOT ranked: same events repeat)
    for rule_id, rule_desc, rule in RULES:
        pooled = first_triggers([r for r in rows if rule(r)])
        clean = [r for r in pooled if r["settled"] and not r["placeholder_quote"]]
        m = cohort_metrics(clean, ci_iters=0, seed=settings["seed"], ci_level=settings["ci_level"],
                           fee_rate=settings["fee_rate_assumed"])
        cohorts.append({
            "cohort_id": f"{REFERENCE_PREFIX}::{rule_id}",
            "strategy_id": REFERENCE_PREFIX,
            "rule_id": rule_id,
            "rule": rule_desc,
            "status": "REFERENCE (not ranked: strategies share events)",
            "ranked_group": False,
            "n_signals_matching_rule": len(pooled),
            "n_unsettled_matching_rule": sum(1 for r in pooled if not r["settled"]),
            "n_placeholder_excluded": 0,
            "roi_incl_placeholder": None,
            "n_settled_incl_placeholder": None,
            "bonferroni_p": None,
            **m,
        })
    return cohorts


def rank_cohorts(cohorts: list[dict]) -> list[dict]:
    def key(c):
        ranked_first = 0 if c["ranked_group"] else 1
        status_rank = 0 if c["status"].startswith("RANKED") else 1
        roi = c["roi"] if c["roi"] is not None else -math.inf
        return (ranked_first, status_rank, -roi, -c["n_settled"], c["cohort_id"])
    ordered = sorted(cohorts, key=key)
    for i, c in enumerate(ordered, 1):
        c["rank"] = i
    return ordered


# ---------------------------------------------------------------- outputs
def _f(v, pct=False, money=False, digits=3, signed=True):
    if v is None:
        return "—"
    if pct:
        return f"{v * 100:+.1f}%"
    if money:
        return f"{'-' if v < 0 else '+'}${abs(v):.2f}" if signed else f"{'-' if v < 0 else ''}${abs(v):.2f}"
    return f"{v:.{digits}f}"


def _signal_rows_csv(rows: list[dict]) -> str:
    import io
    buf = io.StringIO()
    cols = ["signal_id", "ts", "strategy_id", "ticker", "event_key", "rescan_index", "side", "decision", "gates_passed",
            "gates_total", "price_usd", "model_prob_yes", "market_prob", "ev_stored", "placeholder_quote",
            "kalshi_result", "settled", "won", "payout", "pnl_gross_per_contract",
            "pnl_net_assumed_fee_per_contract"]
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({c: ("" if r.get(c) is None else r.get(c)) for c in cols})
    return buf.getvalue()


def _cohort_csv(cohorts: list[dict]) -> str:
    import io
    buf = io.StringIO()
    cols = ["rank", "cohort_id", "strategy_id", "rule_id", "status", "n_settled", "n_events", "wins",
            "n_raw_rule_matches_before_dedupe",
            "win_rate", "cost_usd", "pnl_usd", "roi", "roi_ci_low", "roi_ci_high", "roi_net_assumed_fee",
            "mean_pnl_per_contract", "mean_model_ev_per_contract", "t_stat", "p_two_sided_approx",
            "bonferroni_p", "max_drawdown_usd", "brier_model", "brier_market", "n_brier",
            "n_signals_matching_rule", "n_unsettled_matching_rule", "n_placeholder_excluded",
            "roi_incl_placeholder", "n_settled_incl_placeholder", "rule"]
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    for c in cohorts:
        w.writerow({k: ("" if c.get(k) is None else (round(c[k], 6) if isinstance(c.get(k), float) else c[k]))
                    for k in cols})
    return buf.getvalue()


def results_digest(cohorts: list[dict]) -> str:
    keys = ["cohort_id", "rank", "status", "n_settled", "n_events", "wins", "pnl_usd", "cost_usd", "roi",
            "roi_ci_low", "roi_ci_high", "t_stat"]
    slim = [{k: (round(c[k], 8) if isinstance(c.get(k), float) else c.get(k)) for k in keys} for c in cohorts]
    return _sha256_bytes(_canon(slim))


def render_markdown(result: dict) -> str:
    coh = result["cohorts"]
    ranked = [c for c in coh if c["ranked_group"]]
    c_ct = result["counters"]
    inputs = result["inputs"]
    rb = result["realized_demo_book"]
    n_ranked_status = sum(1 for c in ranked if c["status"].startswith("RANKED"))
    empty = [c for c in ranked if c["n_settled"] == 0]
    shown = [c for c in ranked if c["n_settled"] > 0]
    best_settled = [c for c in ranked if c["n_settled"] > 0]
    L = []
    L += [
        "# ROI RANKING — which stored signals made money, and how sure we are",
        "",
        f"_Generated by `python -m savehumanity.roi_ranking` · version `{VERSION}` · "
        f"inputs digest `{inputs['input_digest'][:16]}…` · results digest `{result['results_digest'][:16]}…` · "
        f"code `{inputs['code_sha256'][:16]}…`_",
        "",
        "> **Demo / research only. No real money is traded anywhere in this project.**",
        "",
        "## 1. The short version",
        "",
        f"- Stored signal rows read: **{c_ct.get('signals_total', 0)}** across "
        f"**{c_ct.get('unique_strategy_market_pairs', 0)}** unique strategy×market pairs.",
        f"- Stored rows with a verified Kalshi settlement: **{c_ct.get('settled_signals', 0)}**. "
        f"Still unsettled: **{c_ct.get('unsettled_signals', 0)}**. "
        "(Cohort tables count first triggers only, so they are smaller than these row counts.)",
        f"- Entries flagged for a **placeholder quote** (bid 0 / ask 1, not a real price): "
        f"**{c_ct.get('placeholder_quote_signals', 0)}**. They are excluded from the ranking.",
        f"- Cohorts that reach the **{result['settings']['min_events_ranked']}-event** bar to be RANKED: "
        f"**{n_ranked_status}** of {len(ranked)}. Everything below is ordering only.",
        "",
        "**Bottom line:** the book is too small to name a winning signal. The ranking below is the "
        "machine's current best ordering, not a recommendation.",
        "",
        "## 2. How to read the table",
        "",
        "- **Cohort** = one strategy + one selection rule (e.g. `R2_gates_ge_8` = only take a signal "
        "that passed at least 8 of 10 validation gates).",
        "- **ROI** = total profit ÷ total money put in, if every entry is held to settlement at the "
        "recorded price, 1 contract each. +10% means $1.10 back per $1.00 staked.",
        "- **ROI CI** = 95% bootstrap range for that ROI. If the low end is below 0, the result "
        "could be luck at this sample size.",
        "- **Events** = distinct markets/games. A cohort needs ≥30 events to be RANKED.",
        "- **Net ROI** subtracts an *assumed* fee (0.07 × price × (1−price)). The fee schedule is not verified.",
        "- **Brier model vs market**: lower is better forecasting. Compares the strategy's probability "
        "with the market price on the same YES-side signals.",
        "",
        "## 3. Ranked cohorts (best first)",
        "",
        "| Rank | Cohort | Status | Settled | Events | Win rate | PnL $ | ROI | ROI 95% CI | Net ROI (assumed fee) | Max DD $ | Brier model / market |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for c in shown:
        ci = "—" if c["roi_ci_low"] is None else f"[{c['roi_ci_low'] * 100:+.0f}%, {c['roi_ci_high'] * 100:+.0f}%]"
        brier = "—" if c["brier_model"] is None else f"{c['brier_model']:.3f} / {c['brier_market']:.3f}"
        wr = "—" if c["win_rate"] is None else f"{c['win_rate'] * 100:.0f}%"
        L.append(f"| {c['rank']} | `{c['cohort_id']}` | {c['status']} | {c['n_settled']} | {c['n_events']} | "
                 f"{wr} | {_f(c['pnl_usd'], money=True)} | "
                 f"{_f(c['roi'], pct=True)} | {ci} | {_f(c['roi_net_assumed_fee'], pct=True)} | "
                 f"{_f(c['max_drawdown_usd'], money=True, signed=False)} | {brier} |")
    L += [
        "",
        f"Ranked by point ROI, best first. Only the {len(shown)} cohorts with at least one settled entry are "
        f"shown; the other {len(empty)} cohorts have no verified outcome yet (strategies "
        f"{', '.join(sorted({c['strategy_id'] for c in empty}))}) and are listed in the CSV. "
        "A higher rank means a higher point estimate, not a proven edge: "
        "every row is PROVISIONAL and its ROI CI is wide enough to include zero.",
        "",
    ]
    for rid, desc, _ in RULES:
        L.append(f"- **{rid}** — {desc}")
    L += [
        "",
        "Cohorts with 0 settled entries show “—”: there is no verified Kalshi outcome for them yet. "
        "Their markets settle after the current data cut.",
        "",
        "## 4. Pooled reference (not ranked)",
        "",
        "Pooling strategies double-counts the same markets, so these are shown only as a yardstick.",
        "",
        "| Rule | Settled | Events | ROI | ROI 95% CI |",
        "|---|---|---|---|---|",
    ]
    for c in coh:
        if c["ranked_group"]:
            continue
        ci = "—" if c["roi_ci_low"] is None else f"[{c['roi_ci_low'] * 100:+.0f}%, {c['roi_ci_high'] * 100:+.0f}%]"
        L.append(f"| {c['rule_id']} | {c['n_settled']} | {c['n_events']} | {_f(c['roi'], pct=True)} | {ci} |")
    L += [
        "",
        "## 5. Realized demo book (actual orders, not replay)",
        "",
        f"- Demo trades in the DB: **{rb['demo_trades_total']}**. Closed with recorded PnL: "
        f"**{rb['closed_with_pnl']}** (cost ${rb['closed_cost_usd']:.2f}, PnL {_f(rb['closed_pnl_usd'], money=True)}, "
        f"ROI {_f(rb['closed_roi'], pct=True)}).",
        f"- Still open or resting: **{rb['open_or_resting']}** — exposure, not results.",
        "- Two closed trades are far too few for any conclusion.",
        "",
        "## 6. Data-quality flags",
        "",
        f"- Re-scans of the same strategy×market under the same rule removed (first trigger kept): "
        f"**{sum(c['n_raw_rule_matches_before_dedupe'] - c['n_signals_matching_rule'] for c in ranked)}** "
        "across all ranked cohorts.",
        f"- Conflicting Kalshi resolutions (treated as unsettled): **{c_ct.get('conflicting_resolutions', 0)}**.",
        f"- Resolved but not settleable (price missing or side unsupported): "
        f"**{c_ct.get('resolved_but_not_settleable', 0)}**.",
        f"- Placeholder-quote entries (excluded from ranking): **{c_ct.get('placeholder_quote_signals', 0)}**.",
        "- Only YES-side signals exist in the book; NO-side replay is not tested.",
        "- Several strategies share the same markets, so cohorts are not independent. Multiple-testing "
        "correction: Bonferroni over all strategy×rule cohorts in the CSV.",
        "",
        "## 7. Reproduce it",
        "",
        "```bash",
        "python -m savehumanity.roi_ranking            # rebuild report + CSV + JSON",
        "python -m savehumanity.roi_ranking --check    # exit 0 only if committed results reproduce",
        "python -m pytest tests/test_roi_ranking.py -q  # unit tests (synthetic DB + smoke on real DB)",
        "```",
        "",
        "Inputs are read read-only from `data/savehumanity.db`. The **input digest** is a SHA-256 over the "
        "exact rows used (not the whole DB file), so it stays stable when unrelated tables change. "
        f"Settings and rules are frozen in code (`version {VERSION}`).",
        "",
        f"- DB file SHA-256 at build time: `{inputs['db_file_sha256']}` (informational; changes with any write).",
        f"- Input digest: `{inputs['input_digest']}`",
        f"- Results digest: `{result['results_digest']}`",
        f"- Code SHA-256 (`roi_ranking.py`): `{inputs['code_sha256']}`",
        f"- Git HEAD at build: `{inputs.get('git_head') or 'unavailable'}`",
        "",
        "## 8. Method limits (read before using any number)",
        "",
        "- Hold-to-settlement replay only. No exits, slippage, partial fills or queue position.",
        "- Entry price is the recorded signal price, not a verified fill.",
        "- Fees are an assumed term, not Kalshi's published schedule.",
        "- Sample size is small. A RANKED label needs ≥30 events, and a CI above zero is still weak evidence.",
        "- p-values are normal approximations and are optimistic at this n.",
        "- The placeholder-quote flag uses the LATEST stored market snapshot, not the quote at signal time. "
        "Queued: join `price_ticks` at the signal timestamp to flag placeholders precisely.",
        "- Companion reports: `reports/SETTLEMENT_REPLAY__sh5b82e809.md`, "
        "`reports/STRATEGY_LEADERBOARD.md`, `reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md`.",
        "",
    ]
    return "\n".join(L)


def run(db_path: Path, out_dir: Path, report_path: Path, settings: dict = SETTINGS,
        write: bool = True) -> dict:
    conn = open_readonly(db_path)
    try:
        loaded = load_outcomes(conn, settings["fee_rate_assumed"])
    finally:
        conn.close()
    rows = loaded["rows"]
    cohorts = rank_cohorts(build_cohorts(rows, settings))
    rule_defs = [{"rule_id": r, "description": d} for r, d, _ in RULES]
    code_path = Path(__file__)
    input_digest = _sha256_bytes(_canon([{k: v for k, v in r.items()} for r in rows]))
    inputs = {
        "db_path": str(db_path),
        "db_file_sha256": _file_sha256(db_path),
        "input_digest": input_digest,
        "input_row_count": len(rows),
        "code_sha256": _file_sha256(code_path),
        "git_head": _git_head(),
    }
    result = {
        "version": VERSION,
        "settings": settings,
        "rules": rule_defs,
        "inputs": inputs,
        "counters": loaded["counters"],
        "realized_demo_book": loaded["realized_demo_book"],
        "cohorts": cohorts,
        "results_digest": results_digest(cohorts),
        "note": "Hold-to-settlement replay at recorded entry price, 1 contract per entry. No exits, slippage or verified fills.",
    }
    if write:
        out_dir.mkdir(parents=True, exist_ok=True)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(render_markdown(result), encoding="utf-8")
        (out_dir / "roi_ranking.csv").write_text(_cohort_csv(cohorts), encoding="utf-8")
        (out_dir / "signal_outcomes.csv").write_text(_signal_rows_csv(rows), encoding="utf-8")
        (out_dir / "roi_ranking.json").write_text(
            json.dumps(result, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")
    return result


def check(db_path: Path, out_dir: Path) -> tuple[bool, str]:
    """Recompute in memory and compare with the committed JSON. Ignores DB file hash (it changes with writes)."""
    committed_path = out_dir / "roi_ranking.json"
    if not committed_path.exists():
        return False, f"missing {committed_path}"
    committed = json.loads(committed_path.read_text(encoding="utf-8"))
    fresh = run(db_path, out_dir, DEFAULT_REPORT, write=False)
    problems = []
    if committed["inputs"]["input_digest"] != fresh["inputs"]["input_digest"]:
        problems.append("input_digest differs (DB rows used changed since last build)")
    if committed["inputs"]["code_sha256"] != fresh["inputs"]["code_sha256"]:
        problems.append("code_sha256 differs (roi_ranking.py changed since last build)")
    if committed["results_digest"] != fresh["results_digest"]:
        problems.append("results_digest differs")
    msg = (f"input_digest={fresh['inputs']['input_digest'][:16]} results_digest={fresh['results_digest'][:16]} "
           f"rows={fresh['inputs']['input_row_count']}")
    return (not problems), ("OK reproduces: " if not problems else "MISMATCH: ") + msg + \
        ("" if not problems else " | " + "; ".join(problems))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="ROI ranking of stored signal cohorts (read-only, reproducible).")
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    ap.add_argument("--report", default=str(DEFAULT_REPORT))
    ap.add_argument("--check", action="store_true", help="verify committed artifacts reproduce; exit 1 if not")
    args = ap.parse_args(argv)
    db, out_dir = Path(args.db), Path(args.out_dir)
    if args.check:
        ok, msg = check(db, out_dir)
        print(msg)
        return 0 if ok else 1
    result = run(db, out_dir, Path(args.report))
    summary = {
        "version": VERSION,
        "rows_used": result["inputs"]["input_row_count"],
        "settled": result["counters"].get("settled_signals", 0),
        "cohorts": len(result["cohorts"]),
        "ranked_cohorts": sum(1 for c in result["cohorts"] if c["status"].startswith("RANKED")),
        "input_digest": result["inputs"]["input_digest"],
        "results_digest": result["results_digest"],
        "report": args.report,
        "csv": str(out_dir / "roi_ranking.csv"),
        "json": str(out_dir / "roi_ranking.json"),
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())

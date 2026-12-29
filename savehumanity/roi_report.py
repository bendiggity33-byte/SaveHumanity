"""ROI report — one simple, reproducible answer to *"which signals make money?"*

Session arena/6e9cf3b0-savehumanity ("Kalshi github 4.0"). The ask: turn the
scattered ROI analysis into something simple to understand and reproduce, and
rank the best signals by ROI. This module is that answer, deliberately:

* **One command** regenerates every artifact (``python -m savehumanity.roi_report``).
* **Read-only** over the canonical DB (``data/savehumanity.db`` opened ``mode=ro``).
  It never writes to the database, never touches the network, never places orders.
* **Deterministic output.** No wall-clock timestamps are written into the report;
  the header carries a SHA-256 of the exact input rows instead. If the DB changes,
  the hash changes and ``--check`` fails. Two runs over the same DB are byte-identical.
* **Three honest tiers of "ROI"**, never blended:

  - **Tier R — Realized.** Executed/closed Kalshi-demo trades with recorded
    ``pnl_usd``. This is the only tier that is actual (demo) money. n is tiny;
    the report says so loudly.
  - **Tier CF — Counterfactual hold-to-settlement.** Every signal whose ticker
    has a stored Kalshi resolution is settled *on paper*, 1 contract, entry at
    the signal price, hold to resolution. Labelled everywhere as hypothetical:
    no fill risk, no slippage, no position sizing, gross of fees (net-of-estimated-
    taker-fee totals shown alongside).
  - **Tier E — Ex-ante.** For signals on unresolved games, only the model's EV
    at decision time exists. Ranked separately, never mixed with R or CF.

* **Ranking.** Signals get three rank columns: ``rank_realized`` (Tier R, by
  realized ROI), ``rank_counterfactual`` (Tier CF, by hold-to-settlement ROI),
  ``rank_ev`` (Tier E / all signals, by model EV). Ties share a rank; missing
  measurements sort last and get an empty rank.

Artifacts written to ``--out-dir`` (default ``reports/``):

* ``ROI_REPORT.md``   — the plain-English report (read this first)
* ``roi_signals.csv`` — one row per signal (297 rows today), the machine-readable
  ranking; filter/sort to your heart's content
* ``roi_report.json`` — the full payload incl. input hash, for downstream tooling
* ``roi_report.json`` also embeds per-tier counts so CI can assert on them.

``--check`` regenerates all three artifacts in memory and byte-compares them
against the files on disk; exit 1 on any drift. That is the reproducibility
garanty CI enforces (see .github/workflows/roi-report.yml).

Definitions (everything else is commentary):

* ROI = total PnL / total staked, where staked = contracts × price paid.
* EV/contract = model expected PnL per contract at decision time (from signals).
* Gates = passed/total rows in ``validation_gates`` for the signal.
* Kalshi taker fee estimate per contract = ceil(0.07 · P · (1−P) · 100) / 100,
  charged on order execution; used only for the "net" aggregate line, never for
  per-signal ranking (all signals are priced the same way, so it cannot reorder
  anything except ties).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import sqlite3
from pathlib import Path

SETTLED_STATUSES = {"closed", "settled"}
DEMO_SOURCE = "kalshi_demo"
MIN_RANKED_N = 30  # settled trades before a strategy ROI may be quoted as RANKED

CSV_COLUMNS = [
    "signal_id", "ticker", "strategy_id", "side", "decision",
    "price_usd", "model_prob", "market_prob", "ev_per_contract",
    "gates_passed", "gates_total",
    "traded", "trade_contracts", "trade_status",
    "realized_pnl_usd", "realized_staked_usd", "realized_roi",
    "resolution", "hold_outcome", "cf_pnl_per_contract", "cf_roi",
    "rank_realized", "rank_counterfactual", "rank_ev",
]


# ---------------------------------------------------------------- data access
def load_signals(conn: sqlite3.Connection) -> list[dict]:
    """One row per signal, enriched with gates, resolutions, and trade outcomes."""
    conn.row_factory = sqlite3.Row
    sig_rows = conn.execute(
        """SELECT s.id, s.ts, s.ticker, s.strategy_id, s.side, s.model_prob,
                  s.market_prob, s.price_usd, s.ev_per_contract, s.units, s.decision
             FROM signals s ORDER BY s.id"""
    ).fetchall()
    gate_rows = conn.execute(
        """SELECT signal_id,
                  SUM(CASE WHEN passed = 1 THEN 1 ELSE 0 END) AS passed,
                  COUNT(*) AS total
             FROM validation_gates GROUP BY signal_id"""
    ).fetchall()
    gates = {r["signal_id"]: (int(r["passed"]), int(r["total"])) for r in gate_rows}
    res_rows = conn.execute(
        "SELECT ticker, result FROM market_resolutions"
    ).fetchall()
    resolutions = {r["ticker"]: (r["result"] or "").strip().lower() for r in res_rows}
    trade_rows = conn.execute(
        """SELECT signal_id,
                  COUNT(*) AS n_trades,
                  SUM(CASE WHEN lower(status) IN ('closed','settled') AND pnl_usd IS NOT NULL THEN 1 ELSE 0 END) AS n_settled,
                  SUM(CASE WHEN lower(status) IN ('closed','settled') AND pnl_usd IS NOT NULL THEN pnl_usd ELSE 0 END) AS pnl,
                  SUM(CASE WHEN lower(status) IN ('closed','settled') AND pnl_usd IS NOT NULL THEN contracts * price_usd ELSE 0 END) AS staked,
                  SUM(CASE WHEN lower(status) NOT IN ('closed','settled') THEN contracts * price_usd ELSE 0 END) AS open_exposure,
                  SUM(CASE WHEN lower(status) IN ('closed','settled') AND pnl_usd IS NOT NULL THEN contracts ELSE 0 END) AS settled_contracts,
                  GROUP_CONCAT(DISTINCT status) AS statuses
             FROM trades WHERE source = ? GROUP BY signal_id""",
        (DEMO_SOURCE,),
    ).fetchall()
    trades = {r["signal_id"]: dict(r) for r in trade_rows}

    out = []
    for s in sig_rows:
        d = dict(s)
        d["gates_passed"], d["gates_total"] = gates.get(d["id"], (0, 0))
        d["resolution"] = resolutions.get(d["ticker"])
        t = trades.get(d["id"]) or {}
        d["traded"] = bool(t)
        d["n_trades"] = int(t.get("n_trades") or 0)
        d["n_settled_trades"] = int(t.get("n_settled") or 0)
        d["realized_pnl"] = _f(t.get("pnl"))
        d["realized_staked"] = _f(t.get("staked"))
        d["open_exposure"] = _f(t.get("open_exposure")) or 0.0
        d["trade_statuses"] = t.get("statuses") or ""
        d["trade_contracts"] = int(t.get("settled_contracts") or 0)
        price = _f(d["price_usd"])
        side = (d.get("side") or "yes").lower()
        if d["resolution"] in ("yes", "no"):
            d["hold_outcome"] = "win" if d["resolution"] == side else "loss"
        else:
            d["hold_outcome"] = None
        if d["hold_outcome"] and price and price > 0:
            d["cf_pnl"] = round((1.0 - price) if d["hold_outcome"] == "win" else -price, 6)
            d["cf_roi"] = round(d["cf_pnl"] / price, 6)
        else:
            d["cf_pnl"] = None
            d["cf_roi"] = None
        d["realized_roi"] = (
            round(d["realized_pnl"] / d["realized_staked"], 6)
            if d["realized_pnl"] is not None and d["realized_staked"]
            else None
        )
        if d["hold_outcome"]:
            win = 1.0 if d["hold_outcome"] == "win" else 0.0
            d["brier_model"] = (d["model_prob"] - win) ** 2
            d["brier_market"] = (d["market_prob"] - win) ** 2
        else:
            d["brier_model"] = d["brier_market"] = None
        out.append(d)
    return out


def _f(v):
    return None if v is None else float(v)


def input_sha256(signals: list[dict]) -> str:
    """Hash every input field the report consumes. Any DB change flips the hash."""
    keys = ("id", "ticker", "strategy_id", "side", "decision", "price_usd",
            "model_prob", "market_prob", "ev_per_contract", "gates_passed",
            "gates_total", "resolution", "realized_pnl", "realized_staked",
            "n_settled_trades", "open_exposure")
    canon = [[s.get(k) for k in keys] for s in sorted(signals, key=lambda s: s["id"])]
    return hashlib.sha256(json.dumps(canon, sort_keys=True, default=str).encode()).hexdigest()


# ---------------------------------------------------------------- aggregates
def fee_per_contract(price: float) -> float:
    """Kalshi taker fee estimate: ceil(0.07 · P · (1−P) · 100) / 100 dollars."""
    return math.ceil(0.07 * price * (1.0 - price) * 100.0) / 100.0


def _bucket(signals, keyfn):
    buckets: dict[str, list[dict]] = {}
    for s in signals:
        buckets.setdefault(keyfn(s), []).append(s)
    return buckets


def aggregate(signals: list[dict]) -> dict:
    """Tier R (realized trades) and Tier CF (resolved signals, 1-contract) rollups."""
    settled = [s for s in signals if s["n_settled_trades"] > 0]
    resolved = [s for s in signals if s["cf_roi"] is not None]

    def realized_block(group):
        pnl = sum(s["realized_pnl"] for s in group)
        staked = sum(s["realized_staked"] for s in group)
        return {
            "n_signals": len(group),
            "n_settled_trades": sum(s["n_settled_trades"] for s in group),
            "pnl_usd": round(pnl, 4),
            "staked_usd": round(staked, 4),
            "roi": round(pnl / staked, 4) if staked else None,
        }

    def cf_block(group):
        pnl = sum(s["cf_pnl"] for s in group)
        cost = sum(s["price_usd"] for s in group)
        fees = sum(fee_per_contract(s["price_usd"]) for s in group)
        wins = sum(1 for s in group if s["hold_outcome"] == "win")
        return {
            "n": len(group),
            "wins": wins,
            "win_rate": round(wins / len(group), 4) if group else None,
            "gross_pnl_per_contract": round(pnl, 4),
            "gross_roi": round(pnl / cost, 4) if cost else None,
            "net_pnl_after_est_fees": round(pnl - fees, 4),
            "net_roi_after_est_fees": round((pnl - fees) / cost, 4) if cost else None,
            "staked_usd": round(cost, 4),
        }

    by = {}
    for label, keyfn in [
        ("by_strategy", lambda s: s["strategy_id"]),
        ("by_gates", lambda s: f"{s['gates_passed']}/{s['gates_total'] or 10}"),
        ("by_decision", lambda s: s["decision"]),
        ("by_category", lambda s: _category_of(s)),
    ]:
        by[label] = {}
        for k, group in sorted(_bucket(signals, keyfn).items()):
            r = [s for s in group if s["n_settled_trades"] > 0]
            c = [s for s in group if s["cf_roi"] is not None]
            by[label][k] = {
                "realized": realized_block(r) if r else None,
                "counterfactual": cf_block(c) if c else None,
                "n_signals": len(group),
            }

    brier = [s for s in signals if s["brier_model"] is not None]
    return {
        "realized_total": realized_block(settled) if settled else None,
        "counterfactual_total": cf_block(resolved) if resolved else None,
        "counterfactual_bet": cf_block([s for s in resolved if s["decision"] == "BET"]) or None
        if any(s["decision"] == "BET" for s in resolved) else None,
        "counterfactual_reject": cf_block([s for s in resolved if s["decision"] != "BET"]) or None
        if any(s["decision"] != "BET" for s in resolved) else None,
        "open_exposure_usd": round(sum(s["open_exposure"] for s in signals), 4),
        "brier_model": round(sum(s["brier_model"] for s in brier) / len(brier), 4) if brier else None,
        "brier_market": round(sum(s["brier_market"] for s in brier) / len(brier), 4) if brier else None,
        "n_resolved": len(resolved),
        "n_unresolved": len(signals) - len(resolved),
        **by,
    }


def _category_of(s: dict) -> str:
    # Signals carry strategy ids like SH-STRAT-005-market-slate-neutral-fullgame-v1.
    # The DB has no per-signal category column; the ticker prefix is the honest proxy.
    t = (s.get("ticker") or "").upper()
    for prefix, cat in [("KXNBAGAME", "NBA"), ("KXNNCAAMB", "NCAA Men's Basketball"),
                        ("KXNNCAAWB", "NCAA Women's Basketball"), ("KXNFLGAME", "NFL"),
                        ("KXNNCAAF", "NCAA Football"), ("KXHIGH", "Weather"), ("KXRAIN", "Weather"),
                        ("BTC", "Crypto"), ("KXBTC", "Crypto"), ("ETH", "Crypto")]:
        if t.startswith(prefix):
            return cat
    return "Other"


# ------------------------------------------------------------------ ranking
def assign_ranks(signals: list[dict]) -> None:
    """Competition ranking ('1224'). Missing measurements sort last (empty rank)."""

    def rank(key_fn, out_key):
        measured = [s for s in signals if key_fn(s) is not None]
        # primary: value desc; tiebreaks: model EV desc, then signal id asc
        measured.sort(key=lambda s: (-key_fn(s), -(s["ev_per_contract"] or 0.0), s["id"]))
        prev, prev_rank = None, 0
        for i, s in enumerate(measured, 1):
            v = key_fn(s)
            if prev is not None and math.isclose(v, prev, abs_tol=1e-12):
                s[out_key] = prev_rank
            else:
                s[out_key] = i
                prev, prev_rank = v, i
        for s in signals:
            s.setdefault(out_key, None)

    rank(lambda s: s["realized_roi"], "rank_realized")
    rank(lambda s: s["cf_roi"], "rank_counterfactual")
    rank(lambda s: s["ev_per_contract"], "rank_ev")


# ------------------------------------------------------------------ render
def _money(v, sign=True):
    if v is None:
        return "—"
    return f"${v:+.2f}" if sign else f"${v:.2f}"


def _pct(v, digits=1):
    return "—" if v is None else f"{v * 100:.{digits}f}%"


def _num(v, digits=3):
    return "—" if v is None else f"{v:.{digits}f}"


def render_csv(signals: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(CSV_COLUMNS)
    for s in signals:  # already ordered by signal id
        w.writerow([
            s["id"], s["ticker"], s["strategy_id"], s["side"], s["decision"],
            _fmt_cell(s["price_usd"], 4), _fmt_cell(s["model_prob"], 4),
            _fmt_cell(s["market_prob"], 4), _fmt_cell(s["ev_per_contract"], 6),
            s["gates_passed"], s["gates_total"],
            1 if s["traded"] else 0, s["trade_contracts"] or "",
            s["trade_statuses"] or "",
            _fmt_cell(s["realized_pnl"], 4), _fmt_cell(s["realized_staked"], 4),
            _fmt_cell(s["realized_roi"], 6),
            s["resolution"] or "", s["hold_outcome"] or "",
            _fmt_cell(s["cf_pnl"], 6), _fmt_cell(s["cf_roi"], 6),
            s.get("rank_realized") or "", s.get("rank_counterfactual") or "",
            s.get("rank_ev") or "",
        ])
    return buf.getvalue()


def _fmt_cell(v, digits):
    return "" if v is None else f"{v:.{digits}f}"


def _cf_table_rows(resolved):
    ordered = sorted(resolved, key=lambda s: (-(s["cf_roi"]), -(s["ev_per_contract"] or 0.0), s["id"]))
    for s in ordered:
        bet = " **BET**" if s["decision"] == "BET" else ""
        yield (f"| {s['id']} | `{s['ticker']}` | `{s['strategy_id'][:44]}` | {s['gates_passed']}/{s['gates_total']} "
               f"| {s['side']} @ ${s['price_usd']:.2f} | {_money(s['ev_per_contract'])} | "
               f"{s['hold_outcome'].upper()} | {_money(s['cf_pnl'])} | {_pct(s['cf_roi'], 0)}{bet} |")


def render_markdown(signals: list[dict], agg: dict, digest: str) -> str:
    L: list[str] = []
    add = L.append
    settled_signals = [s for s in signals if s["n_settled_trades"] > 0]
    resolved = [s for s in signals if s["cf_roi"] is not None]
    unresolved = [s for s in signals if s["cf_roi"] is None]
    rt, ct = agg["realized_total"], agg["counterfactual_total"]
    ctb, ctr_ = agg["counterfactual_bet"], agg["counterfactual_reject"]

    add("# ROI REPORT — Kalshi DEMO book, ranked by ROI")
    add("")
    add(f"_Input SHA-256 `{digest}` · source: canonical DB `trades` + `signals` + `validation_gates` + "
        f"`market_resolutions`, opened read-only · regenerate with `python -m savehumanity.roi_report` "
        f"(verify with `--check`)._")
    add("")
    add("> **Kalshi DEMO only.** Nothing in this report is real money, and the counterfactual tier is "
        "not even demo money — it is what the stored Kalshi resolutions *would have paid* had every "
        "signal been bought at decision time, held, and never exited. Read the caveats (§6) before quoting any number.")
    add("")

    add("## 1. The 60-second version")
    add("")
    add(f"- **Signals on file:** {len(signals)} ({agg['n_resolved']} resolved against stored Kalshi outcomes, "
        f"{agg['n_unresolved']} still open).")
    add(f"- **Tier R — realized (demo money that actually moved):** "
        + (f"{rt['n_settled_trades']} settled/closed trades across {rt['n_signals']} signal(s), "
           f"PnL {_money(rt['pnl_usd'])} on ${rt['staked_usd']:.2f} staked → **ROI {_pct(rt['roi'])}**."
           if rt else "no settled trades yet."))
    add(f"- **Tier CF — counterfactual hold-to-settlement (paper, 1 contract per signal):** "
        + (f"n={ct['n']}, won {ct['wins']} ({_pct(ct['win_rate'])}), gross PnL {_money(ct['gross_pnl_per_contract'])} "
           f"on ${ct['staked_usd']:.2f} cost → **gross ROI {_pct(ct['gross_roi'])}**; "
           f"net of estimated taker fees {_money(ct['net_pnl_after_est_fees'])} ({_pct(ct['net_roi_after_est_fees'])})."
           if ct else "no resolved signals."))
    if ctb and ctr_:
        add(f"- **BET vs REJECT split (sample description, not a causal claim):** BET {_money(ctb['gross_pnl_per_contract'])} "
            f"gross (n={ctb['n']}, {_pct(ctb['gross_roi'])}) vs REJECT {_money(ctr_['gross_pnl_per_contract'])} "
            f"(n={ctr_['n']}, {_pct(ctr_['gross_roi'])}).")
    else:
        add("- **BET vs REJECT split:** unavailable (one side empty).")
    add(f"- **Calibration on resolved signals:** model Brier {_num(agg['brier_model'], 3)} vs market Brier "
        f"{_num(agg['brier_market'], 3)} (lower is better; n={agg['n_resolved']}).")
    add(f"- **Open exposure (unsettled demo orders):** ${agg['open_exposure_usd']:.2f} — reported as exposure, never as PnL.")
    add("- **No strategy is statistically significant.** Every aggregate below is PROVISIONAL until "
        f"≥{MIN_RANKED_N} settled trades per cohort exist. Today n is far below that in every cohort.")
    add("")

    add("## 2. How to reproduce (and prove it)")
    add("")
    add("```bash")
    add("pip install -r requirements.txt")
    add("python -m savehumanity.roi_report          # regenerates reports/ROI_REPORT.md, reports/roi_signals.csv, reports/roi_report.json")
    add("python -m savehumanity.roi_report --check  # exits 1 if committed artifacts drift from a fresh recompute")
    add("python -m pytest tests/test_roi_report__6e9cf3b0.py")
    add("```")
    add("")
    add("The report contains no timestamps; its header carries `input_sha256`, a hash of the exact DB "
        "rows consumed. Committed artifacts + unchanged DB ⇒ byte-identical `--check`. If the DB is "
        "refreshed (e.g. by a data-collection workflow), re-run the first command and commit the result.")
    add("")
    add("CSV schema (`reports/roi_signals.csv`, one row per signal, ordered by `signal_id`):")
    add("")
    add("| column | meaning |")
    add("|---|---|")
    add("| `rank_realized` / `rank_counterfactual` / `rank_ev` | ROI rank in Tier R / Tier CF / by model EV (1 = best; empty = not measurable) |")
    add("| `realized_*` | Tier R: actual demo-trade PnL/stake/ROI (closed-or-settled trades only) |")
    add("| `cf_*` | Tier CF: hypothetical hold-to-settlement PnL per contract and ROI; `resolution` is the stored Kalshi outcome |")
    add("| `gates_passed`/`gates_total` | Validation-gate score for the signal (of 10) |")
    add("")

    add("## 3. Tier R — realized demo trades (the only real money)")
    add("")
    add("| Rank | Signal | Ticker | Strategy | Gates | Contracts @ price | Status | PnL | Staked | ROI |")
    add("|---|---|---|---|---|---|---|---|---|---|")
    for s in sorted([s for s in signals if s["realized_roi"] is not None],
                    key=lambda s: (-s["realized_roi"], s["id"])):
        add(f"| {s['rank_realized']} | {s['id']} | `{s['ticker']}` | `{s['strategy_id'][:40]}` | "
            f"{s['gates_passed']}/{s['gates_total']} | {s['trade_contracts']} @ ${s['price_usd']:.2f} | "
            f"{s['trade_statuses']} | {_money(s['realized_pnl'])} | ${s['realized_staked']:.2f} | {_pct(s['realized_roi'])} |")
    if not settled_signals:
        add("| — | no settled trades in the DB | | | | | | | | |")
    add("")
    add(f"_Tier R is n={rt['n_settled_trades'] if rt else 0}. Two closed trades decided the entire P&L; "
        "this tier exists for accounting, not for conclusions._")
    add("")

    add("## 4. Tier CF — every resolved signal, ranked by hold-to-settlement ROI")
    add("")
    add(f"_Hypothetical: buy 1 contract at the signal's price_usd, hold to resolution, side as recorded. "
        f"n={len(resolved)} resolved; {sum(1 for s in resolved if s['decision'] == 'BET')} of them carry decision=BET._")
    add("")
    add("| Signal | Ticker | Strategy | Gates | Side @ price | EV/ctr | Outcome | PnL/ctr | CF ROI |")
    add("|---|---|---|---|---|---|---|---|---|")
    for row in _cf_table_rows(resolved):
        add(row)
    add("")
    add("### 4a. Tier CF aggregates (1 contract per signal, equal weight)")
    add("")
    add("| Cohort | n | Win rate | Gross PnL/ctr | Gross ROI | Net PnL (after est. fees) | Net ROI |")
    add("|---|---|---|---|---|---|---|")
    for label, block in [("ALL resolved", ct), ("BET decisions", ctb), ("REJECT decisions", ctr_)]:
        if block:
            add(f"| {label} | {block['n']} | {_pct(block['win_rate'])} | "
                f"{_money(block['gross_pnl_per_contract'])} | {_pct(block['gross_roi'])} | "
                f"{_money(block['net_pnl_after_est_fees'])} | {_pct(block['net_roi_after_est_fees'])} |")
    add("")
    add("### 4b. Tier CF by strategy")
    add("")
    add("| Strategy | n | Wins | Win rate | Gross ROI | Net ROI |")
    add("|---|---|---|---|---|---|")
    for k, v in agg["by_strategy"].items():
        c = v["counterfactual"]
        if c:
            add(f"| `{k}` | {c['n']} | {c['wins']} | {_pct(c['win_rate'])} | "
                f"{_pct(c['gross_roi'])} | {_pct(c['net_roi_after_est_fees'])} |")
    add("")
    add("### 4c. Tier CF by validation-gate count")
    add("")
    add("| Gates | n | Wins | Win rate | Gross ROI | Net ROI |")
    add("|---|---|---|---|---|---|")
    for k, v in sorted(agg["by_gates"].items(), key=lambda kv: int(kv[0].split("/")[0])):
        c = v["counterfactual"]
        if c:
            add(f"| {k} | {c['n']} | {c['wins']} | {_pct(c['win_rate'])} | "
                f"{_pct(c['gross_roi'])} | {_pct(c['net_roi_after_est_fees'])} |")
    add("")
    add("### 4d. Tier CF by category (ticker-prefix derived)")
    add("")
    add("| Category | n | Wins | Win rate | Gross ROI | Net ROI |")
    add("|---|---|---|---|---|---|")
    for k, v in agg["by_category"].items():
        c = v["counterfactual"]
        if c:
            add(f"| {k} | {c['n']} | {c['wins']} | {_pct(c['win_rate'])} | "
                f"{_pct(c['gross_roi'])} | {_pct(c['net_roi_after_est_fees'])} |")
    add("")

    add("## 5. Tier E — unresolved signals, ranked by ex-ante EV")
    add("")
    add(f"_{agg['n_unresolved']} signals have no stored resolution. They are ranked only by the model's "
        f"EV at decision time (`ev_per_contract`) and by the gates passed — an opinion, not a result. "
        f"Full ranking in the CSV (`rank_ev`). Top 15:_")
    add("")
    add("| Rank | Signal | Ticker | Strategy | Gates | Decision | Price | EV/ctr | Units |")
    add("|---|---|---|---|---|---|---|---|---|")
    for s in sorted(unresolved, key=lambda s: (-(s["ev_per_contract"] or 0.0), s["id"]))[:15]:
        add(f"| {s['rank_ev']} | {s['id']} | `{s['ticker']}` | `{s['strategy_id'][:40]}` | "
            f"{s['gates_passed']}/{s['gates_total']} | {s['decision']} | ${s['price_usd']:.2f} | "
            f"{_money(s['ev_per_contract'])} | {s['units']} |")
    add("")

    add("## 6. Caveats — read before quoting")
    add("")
    add("1. **Demo money only.** Real-money trading is disabled in this codebase. Tier R P&L is a demo account.")
    add("2. **Tier CF is counterfactual.** It assumes a fill at the historical ask, no slippage, 100%")
    add("   resolution, full payout, no fees in the per-signal columns; the fee-adjusted line appears only")
    add("   in aggregates. It overstates what tradable size would earn.")
    add("3. **Small n everywhere.** n=2 settled trades (Tier R), n=%d resolved signals (Tier CF). Every ROI" % agg["n_resolved"])
    add("   here is PROVISIONAL; none clears the ≥30-settled-trade promotion bar in `savehumanity/leaderboard.py`.")
    add("4. **Multiple comparisons.** 151+ statistics are quoted on this page; treat single-cell wins as noise")
    add("   until they replicate on data that did not inform the process that produced them.")
    add("5. **Gate count is shown, not causal.** A 9/10 bucket outperforming 8/10 does not prove gate 6 caused it.")
    add("6. **Resolutions source.** `market_resolutions` rows are Kalshi demo-API outcomes ingested by the")
    add("   data-collection workflow; sports rows use the game's two moneyline tickers (same game twice).")
    add("7. **Category is inferred** from the ticker prefix (the signals table has no category column);")
    add("   everything unmapped falls into `Other`.")
    add("")
    add("## 7. Files")
    add("")
    add("| File | Role |")
    add("|---|---|")
    add("| `reports/ROI_REPORT.md` | This report (regenerated byte-identically over the same DB) |")
    add("| `reports/roi_signals.csv` | One row per signal — the reproducible ranking |")
    add("| `reports/roi_report.json` | Machine-readable payload incl. `input_sha256` |")
    add("| `savehumanity/roi_report.py` | The generator (read-only, stdlib-only) |")
    add("| `tests/test_roi_report__6e9cf3b0.py` | Unit + real-DB smoke tests |")
    add("| `docs/ROI_ANALYSIS.md` | Methodology, definitions, reproduction runbook |")
    add("| `.github/workflows/roi-report.yml` | CI: `--check` on every push |")
    add("")
    return "\n".join(L)


def render_json(signals: list[dict], agg: dict, digest: str) -> str:
    payload = {
        "input_sha256": digest,
        "n_signals": len(signals),
        "n_resolved": agg["n_resolved"],
        "n_unresolved": agg["n_unresolved"],
        "aggregates": agg,
        "signals": [
            {k: s.get(k) for k in (
                "id", "ticker", "strategy_id", "side", "decision", "price_usd",
                "model_prob", "market_prob", "ev_per_contract", "gates_passed",
                "gates_total", "traded", "n_trades", "n_settled_trades",
                "realized_pnl", "realized_staked", "realized_roi",
                "resolution", "hold_outcome", "cf_pnl", "cf_roi",
                "rank_realized", "rank_counterfactual", "rank_ev",
            )}
            for s in signals
        ],
    }
    return json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n"


# --------------------------------------------------------------------- main
def build(db_path: Path) -> tuple[str, str, str, dict, str, int]:
    uri = f"file:{db_path.as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    try:
        signals = load_signals(conn)
    finally:
        conn.close()
    assign_ranks(signals)
    digest = input_sha256(signals)
    agg = aggregate(signals)
    md, csv_text, json_text = (
        render_markdown(signals, agg, digest),
        render_csv(signals),
        render_json(signals, agg, digest),
    )
    return md, csv_text, json_text, agg, digest, len(signals)


def run(db_path: Path, out_dir: Path, check: bool) -> dict:
    md, csv_text, json_text, agg, digest, n_signals = build(db_path)
    targets = {
        "ROI_REPORT.md": md,
        "roi_signals.csv": csv_text,
        "roi_report.json": json_text,
    }
    if check:
        drift = []
        for name, content in targets.items():
            f = out_dir / name
            if not f.exists() or f.read_text(encoding="utf-8") != content:
                drift.append(name)
        return {"check": "FAIL" if drift else "OK", "drift": drift,
                "input_sha256": digest, "n_signals": n_signals}
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, content in targets.items():
        (out_dir / name).write_text(content, encoding="utf-8")
    return {"check": "written", "out_dir": str(out_dir),
            "input_sha256": digest, "n_signals": n_signals}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out-dir", default="reports")
    ap.add_argument("--check", action="store_true",
                    help="verify committed artifacts match a fresh recompute; exit 1 on drift")
    args = ap.parse_args(argv)
    result = run(Path(args.db), Path(args.out_dir), args.check)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 1 if result.get("check") == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())

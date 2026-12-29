"""ROI — the simple version. One command reproduces every number in it.

Session arena/eab5d488-savehumanity ("Kalshi github 4.0"). The project already
produces deep ROI research (``savehumanity/leaderboard.py``,
``reports/STRATEGY_LEADERBOARD.md``) and a signal-EV ranking
(``reports/RANKINGS.md``). Both are hard to read and easy to distrust because
they mix several lenses in one place. This module is the opposite: a single,
plain-English report that answers three questions, in order:

  1. **What is ROI here?** — a 60-second explanation with a worked example
     taken from the real data in the database.
  2. **How do we reproduce the numbers?** — one command, a content hash of
     every input row, and a verification procedure. The database
     (``data/savehumanity.db``) is tracked in git on purpose, so a clean
     checkout reproduces the committed report exactly.
  3. **Which signals would have been best?** — every signal whose market has
     a verified YES/NO resolution, ranked by realized ROI.

Two lenses, always shown separately and never blended:

* **Lens A — actual demo trades.** The Kalshi DEMO book only
  (``trades.source='kalshi_demo'``), settled/closed trades only. Resting or
  open trades are exposure, not results. Small n by construction.
* **Lens B — signal replay (counterfactual).** Every signal in ``signals``
  whose ticker appears in ``market_resolutions`` is replayed as if one
  contract had been bought at the signal's recorded price and held to
  settlement. This is NOT the demo book — nothing here was necessarily
  traded. It answers "which signals were right, and by how much?" with a
  much larger sample than Lens A.

Method (identical maths in both lenses unless stated otherwise):

* Buy at price ``p`` (USD per contract). Cost per contract = ``p``.
* YES wins → payout $1; NO wins → $0. PnL = payout − cost − fee.
* Fee: Kalshi taker approximation ``0.07 · p · (1−p)`` per contract
  (``savehumanity.gates.fee_estimate``). APPROXIMATE — see
  ``reports/FEE_PNL_AUDIT__sh22b68fa5.md``. The rounded-up-to-cent
  variant shifts per-contract PnL by < $0.01 and never changes a ranking
  at this sample size.
* ROI per contract = PnL / cost. Stake-independent, so it is comparable
  across signals sized by different unit counts.

Provenance rules (never relaxed):

* Only ``market_resolutions.result`` ∈ {yes, no} counts. Anything else is
  excluded and reported as unresolved.
* Signals with no recorded price, or price outside (0, 1), are excluded and
  counted.
* Demo trades with ``source != 'kalshi_demo'`` never enter Lens A.
* REJECT signals appear in Lens B on purpose: an ROI ranking of *only*
  taken trades would be survivorship-biased. The report also breaks the
  replay down by decision so the model's BET/REJECT split can be audited.

Stdlib only. The database is opened read-only (``mode=ro``). Nothing is
written to it. Output files: ``reports/ROI_SIMPLE.md`` (human) and
``reports/roi_summary.json`` (machine).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sqlite3
import time
from collections import defaultdict
from pathlib import Path
from typing import Iterable

from .gates import fee_estimate

DEMO_SOURCE = "kalshi_demo"
SETTLED_STATUSES = {"closed", "settled"}
VALID_RESULTS = {"yes", "no"}
FEE_RATE = 0.07  # published Kalshi taker rate; approximation, see module docstring


# ---------------------------------------------------------------- load ----

def load_resolved_signals(conn: sqlite3.Connection) -> list[dict]:
    """Signals whose ticker has a verified YES/NO resolution."""
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT s.id, s.ts, s.ticker, s.strategy_id, s.side, s.model_prob,
               s.market_prob, s.price_usd, s.ev_per_contract, s.units,
               s.decision,
               r.result, r.category AS resolution_category,
               r.retrieved_at AS resolution_retrieved_at,
               m.category AS market_category,
               (SELECT COUNT(*) FROM validation_gates g
                 WHERE g.signal_id = s.id AND g.passed = 1) AS gates_passed,
               (SELECT COUNT(*) FROM validation_gates g
                 WHERE g.signal_id = s.id) AS gates_total
          FROM signals s
          JOIN market_resolutions r ON r.ticker = s.ticker
          LEFT JOIN markets m ON m.ticker = s.ticker
         ORDER BY s.id
        """
    ).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["result"] = str(d["result"]).lower()
        d["side"] = str(d["side"] or "yes").lower()
        d["category"] = d["market_category"] or d["resolution_category"] or "UNKNOWN"
        d["gates_passed"] = int(d["gates_passed"] or 0)
        d["gates_total"] = int(d["gates_total"] or 0)
        d["replayable"] = (
            d["result"] in VALID_RESULTS
            and d["price_usd"] is not None
            and 0.0 < float(d["price_usd"]) < 1.0
            and d["side"] in VALID_RESULTS
        )
        out.append(d)
    return out


def load_demo_trades(conn: sqlite3.Connection) -> list[dict]:
    """Lens A universe: Kalshi DEMO trades only."""
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT id, signal_id, ticker, side, contracts, price_usd, units,
               strategy_id, category, status, outcome, pnl_usd,
               placed_at, settled_at, source
          FROM trades
         WHERE source = ?
         ORDER BY id
        """,
        (DEMO_SOURCE,),
    ).fetchall()
    return [dict(r) for r in rows]


# --------------------------------------------------------------- maths ----

def contract_pnl(side: str, price: float, result: str) -> dict:
    """Buy-1-contract PnL at hold-to-settlement. All values per contract."""
    price = float(price)
    fee = fee_estimate(price, 1, FEE_RATE)
    win = str(side).lower() == str(result).lower()
    payout = 1.0 if win else 0.0
    gross = payout - price
    pnl = gross - fee
    return {
        "win": win,
        "fee_usd": round(fee, 6),
        "pnl_per_contract_usd": round(pnl, 6),
        "roi": round(pnl / price, 6) if price > 0 else None,
    }


def trade_roi(t: dict) -> dict:
    """Realized ROI for one demo trade (settled/closed with pnl_usd only)."""
    stake = float(t["contracts"] or 0) * float(t["price_usd"] or 0)
    pnl = t.get("pnl_usd")
    settled = (str(t.get("status") or "").lower() in SETTLED_STATUSES
               and pnl is not None)
    return {
        "settled": settled,
        "stake_usd": round(stake, 4),
        "pnl_usd": round(float(pnl), 4) if pnl is not None else None,
        "roi": round(float(pnl) / stake, 4) if settled and stake > 0 else None,
    }


def _group_stats(rows: list[dict]) -> dict:
    """Aggregate replay rows (each already carries `roi` and
    `pnl_per_contract_usd`) into one summary block."""
    n = len(rows)
    if n == 0:
        return {"n": 0, "wins": 0, "win_rate": None, "sum_pnl_per_contract_usd": 0.0,
                "mean_roi": None, "median_roi": None, "mean_ev_per_contract": None,
                "claimed_ev_sum": 0.0}
    wins = sum(1 for r in rows if r["replay"]["win"])
    pnls = [r["replay"]["pnl_per_contract_usd"] for r in rows]
    rois = [r["replay"]["roi"] for r in rows]
    evs = [float(r["ev_per_contract"]) for r in rows if r.get("ev_per_contract") is not None]
    med = sorted(rois)[n // 2] if n % 2 else (sorted(rois)[n // 2 - 1] + sorted(rois)[n // 2]) / 2
    return {
        "n": n,
        "wins": wins,
        "win_rate": round(wins / n, 4),
        "sum_pnl_per_contract_usd": round(sum(pnls), 4),
        "mean_roi": round(sum(rois) / n, 4),
        "median_roi": round(med, 4),
        "mean_ev_per_contract": round(sum(evs) / len(evs), 4) if evs else None,
        "claimed_ev_sum": round(sum(evs), 4) if evs else 0.0,
    }


def build_replay(signals: list[dict]) -> list[dict]:
    """Attach replay maths to every replayable signal."""
    out = []
    for s in signals:
        if not s["replayable"]:
            continue
        replay = contract_pnl(s["side"], float(s["price_usd"]), s["result"])
        row = dict(s)
        row["replay"] = replay
        out.append(row)
    out.sort(key=lambda r: (-(r["replay"]["roi"] if r["replay"]["roi"] is not None else -math.inf),
                            -float(r["ev_per_contract"] or -math.inf),
                            r["id"]))
    for i, r in enumerate(out, 1):
        r["roi_rank"] = i
    return out


def _rollup(rows: Iterable[dict], key, sort_key=None) -> dict:
    buckets: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        buckets[str(key(r))].append(r)
    ordered = sorted(buckets.items(), key=sort_key) if sort_key else sorted(buckets.items())
    return {k: _group_stats(v) for k, v in ordered}


def _gate_sort(item):
    label = item[0]
    try:
        passed = int(label.split("/", 1)[0])
    except ValueError:
        passed = 10**9
    return (passed, label)


def _gate_bucket(r: dict) -> str:
    total = r["gates_total"] or 10
    return f"{r['gates_passed']}/{total}"


def input_fingerprint(signals: list[dict], trades: list[dict]) -> str:
    """SHA-256 over every input field that determines the output."""
    sig_keys = ("id", "ticker", "strategy_id", "side", "price_usd", "ev_per_contract",
                "units", "decision", "result", "category", "gates_passed", "gates_total")
    tr_keys = ("id", "ticker", "strategy_id", "side", "contracts", "price_usd",
               "status", "pnl_usd", "category")
    canon = {
        "signals": [[s.get(k) for k in sig_keys] for s in sorted(signals, key=lambda x: x["id"])],
        "trades": [[t.get(k) for k in tr_keys] for t in sorted(trades, key=lambda x: x["id"])],
    }
    return hashlib.sha256(json.dumps(canon, sort_keys=True, default=str).encode()).hexdigest()


# ------------------------------------------------------------- report -----

def _pct(v, digits=1, sign=True):
    if v is None:
        return "—"
    return f"{v * 100:+.{digits}f}%" if sign else f"{v * 100:.{digits}f}%"


def _usd(v, digits=2, sign=True):
    if v is None:
        return "—"
    return f"${v:+.{digits}f}" if sign else f"${v:.{digits}f}"


def _fmt_price(p):
    return "—" if p is None else f"${float(p):.2f}"


def _example_row(rows: list[dict]) -> dict | None:
    """Worked example: first BET signal with both a price and a resolution."""
    for r in rows:
        if r["decision"] == "BET":
            return r
    return rows[0] if rows else None


def render_markdown(payload: dict) -> str:
    b = payload["replay"]
    a = payload["lens_a"]
    rows = b["rows"]
    top = b["top_rows"]
    worst = b["worst_rows"]
    bet_rows = [r for r in rows if r["decision"] == "BET"]
    ex = _example_row(rows)

    lines = [
        "# ROI — THE SIMPLE VERSION (Kalshi DEMO)",
        "",
        f"_Generated {payload['generated_at']} by `python -m savehumanity.roi` · "
        f"input SHA-256 `{payload['input_sha256'][:16]}…` · read-only over `data/savehumanity.db` "
        f"(tracked in git). Full machine-readable copy: `reports/roi_summary.json`._",
        "",
        "> **Demo money only. Nothing here is a trade recommendation.** Two lenses are shown "
        "separately and never blended. Signal replay (Lens B) is a counterfactual — it replays "
        "recorded signals against verified resolutions; it is NOT the demo book.",
        "",
        "## 0. How to read this in 60 seconds",
        "",
        "Buy a YES contract at **39¢**. If YES happens you are paid **$1**; if not you get **$0**.",
        "",
        "- Win: profit = $1.00 − $0.39 = **+$0.61** (before fees).",
        "- Lose: profit = $0.00 − $0.39 = **−$0.39**.",
        "- **ROI = profit ÷ what you paid.** Win → +$0.61/$0.39 = **+156.4%**. Lose → −100%.",
        "- Kalshi taker fee ≈ `0.07 × price × (1 − price)` per contract ≈ **1.7¢** here; it is "
        "subtracted everywhere in this report.",
        "- Ranking signals by ROI rewards cheap longshots (a 2¢ YES that wins returns ~+4800%). "
        "That is what ROI *is*; the EV column next to it shows what the model claimed at the time, "
        "so you can see whether ROI was luck or edge. Read §3b (BET-only) for the actionable cut.",
        "",
    ]
    if ex:
        e_roi = ex["replay"]["roi"]
        lines += [
            f"**Worked example from this database:** signal #{ex['id']} — "
            f"`{ex['ticker']}`, side `{ex['side']}` at {_fmt_price(ex['price_usd'])}, "
            f"decision **{ex['decision']}**, result **{ex['result'].upper()}** → "
            f"PnL {_usd(ex['replay']['pnl_per_contract_usd'], 3)} per contract, "
            f"ROI **{_pct(e_roi)}**. This is the exact row you can verify by hand from "
            f"`signals` + `market_resolutions` in the DB.",
            "",
        ]

    # ---- headline ----------------------------------------------------
    lines += [
        "## 1. Headline numbers",
        "",
        "| Lens | Universe | n | Wins | Win rate | Mean ROI | Σ PnL / contract |",
        "|---|---|---|---|---|---|---|",
        f"| A | Actual demo trades (settled) | {a['n_settled']} | {a['wins']} | "
        f"{_pct(a['win_rate'], sign=False)} | — | {_usd(a['total_pnl_usd'])} total |",
        f"| B | Signal replay — ALL resolved signals | {b['all']['n']} | {b['all']['wins']} | "
        f"{_pct(b['all']['win_rate'], sign=False)} | {_pct(b['all']['mean_roi'])} | {_usd(b['all']['sum_pnl_per_contract_usd'])} |",
        f"| B | Signal replay — BET signals only | {b['bet']['n']} | {b['bet']['wins']} | "
        f"{_pct(b['bet']['win_rate'], sign=False)} | {_pct(b['bet']['mean_roi'])} | {_usd(b['bet']['sum_pnl_per_contract_usd'])} |",
        f"| B | Signal replay — REJECT signals only | {b['reject']['n']} | {b['reject']['wins']} | "
        f"{_pct(b['reject']['win_rate'], sign=False)} | {_pct(b['reject']['mean_roi'])} | {_usd(b['reject']['sum_pnl_per_contract_usd'])} |",
        "",
        f"_Resolved-signal coverage: {b['n_resolved_total']} signal(s) join to `market_resolutions`; "
        f"{b['n_replayable']} replayable; {b['n_resolved_total'] - b['n_replayable']} excluded "
        f"(missing/out-of-range price or unusable result)._",
        "",
    ]

    # ---- Lens A -------------------------------------------------------
    lines += [
        "## 2. Lens A — actual Kalshi DEMO trades",
        "",
        f"Settled/closed trades only ({a['n_settled']} of {a['n_trades']}). "
        f"Resting/open = {a['n_open']} (exposure {_usd(a['resting_exposure_usd'])}, not results).",
        "",
        "| ID | Ticker | Side | Contracts | Entry | Status | PnL $ | ROI |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for t in a["trades"]:
        roi = t["roi"]
        lines.append(
            f"| {t['id']} | `{t['ticker']}` | {t['side']} | {t['contracts']} | "
            f"{_fmt_price(t['price_usd'])} | {t['status']} | "
            f"{_usd(t['pnl_usd']) if t['pnl_usd'] is not None else '— (resting)'} | "
            f"{_pct(roi) if roi is not None else '—'} |"
        )
    lines += [
        "",
        f"**Lens A verdict:** total PnL {_usd(a['total_pnl_usd'])} on "
        f"{_usd(a['staked_usd'], sign=False)} staked"
        + (f" → ROI **{_pct(a['roi'])}**." if a["roi"] is not None else ".")
        + " n is far below the 30-trade bar for RANKED status, so this is **PROVISIONAL and "
        "must not be used to promote or retire any strategy.**",
        "",
    ]

    # ---- Lens B ranking -----------------------------------------------
    def replay_table(title, subset, limit=None):
        if title:
            lines.append(title)
            lines.append("")
        lines.append("| Rank | Signal | Ticker | Strategy | Gates | Decision | Price | Result | ROI | EV claimed $/ctr |")
        lines.append("|---|---|---|---|---|---|---|---|---|---|")
        use = subset if limit is None else subset[:limit]
        for r in use:
            lines.append(
                f"| {r['roi_rank']} | {r['id']} | `{r['ticker']}` | `{r['strategy_id']}` | "
                f"{r['gates_passed']}/{r['gates_total'] or 10} | {r['decision']} | "
                f"{_fmt_price(r['price_usd'])} | {r['result'].upper()} | {_pct(r['replay']['roi'])} | "
                f"{_usd(r['ev_per_contract'], 3) if r['ev_per_contract'] is not None else '—'} |"
            )
        if not use:
            lines.append("| — | no rows | — | — | — | — | — | — | — | — |")
        lines.append("")

    lines += [
        "## 3. Lens B — best signals, ranked by realized ROI",
        "",
        "Every signal whose market later resolved YES/NO, replayed at its recorded price. "
        "ROI is per contract (stake-independent). Full list in `reports/roi_summary.json`.",
        "",
        "### 3a. All resolved signals — top 25 by ROI",
        "",
    ]
    replay_table("", top)  # renders header-less; we already printed our own
    lines += [
        "### 3b. BET-decision signals only (actionable cut)",
        "",
        f"{len(bet_rows)} BET signal(s) have resolutions. Sorted by ROI, best first.",
        "",
    ]
    replay_table("", bet_rows)
    lines += [
        "### 3c. Worst 10 by ROI (losers stay visible)",
        "",
    ]
    replay_table("", worst)

    # ---- rollups -------------------------------------------------------
    def rollup_table(title, groups):
        lines.append(title)
        lines.append("")
        lines.append("| Group | n | Wins | Win rate | Mean ROI | Median ROI | Σ PnL/ctr | Mean EV claimed |")
        lines.append("|---|---|---|---|---|---|---|---|")
        for k, m in groups.items():
            lines.append(
                f"| {k} | {m['n']} | {m['wins']} | {_pct(m['win_rate'], sign=False)} | {_pct(m['mean_roi'])} | "
                f"{_pct(m['median_roi'])} | {_usd(m['sum_pnl_per_contract_usd'])} | "
                f"{_usd(m['mean_ev_per_contract'], 3) if m['mean_ev_per_contract'] is not None else '—'} |"
            )
        lines.append("")

    lines += ["## 4. Rollups (Lens B)", ""]
    rollup_table("### 4a. By strategy", b["by_strategy"])
    rollup_table("### 4b. By gates passed", b["by_gates_passed"])
    rollup_table("### 4c. By category", b["by_category"])
    rollup_table("### 4d. By decision (BET vs REJECT)", b["by_decision"])

    # ---- reproduce ------------------------------------------------------
    lines += [
        "## 5. Reproduce these numbers",
        "",
        "```bash",
        "# from the repo root, clean checkout — no network, no keys, no writes to the DB",
        "python -m savehumanity.roi                       # writes reports/ROI_SIMPLE.md + reports/roi_summary.json",
        "python -m savehumanity.roi --generated-at 2026-12-29T00:00:00Z   # byte-identical markdown on repeat runs",
        "```",
        "",
        f"- Input fingerprint (SHA-256 over every signal/resolution/trade field used above): "
        f"`{payload['input_sha256']}`",
        "- The database `data/savehumanity.db` is tracked in git. If your fingerprint differs, your inputs differ — "
        "diff the DB before diffing the report.",
        "- Verify: run the command twice; both runs must print the same `input_sha256` and the same metrics. "
        "Only `generated_at` changes (override with `--generated-at` to eliminate even that).",
        "- Tests: `python -m pytest tests/test_roi__eab5d488.py -q`",
        "- Longer walkthrough: `docs/ROI_REPRODUCTION.md`",
        "",
        "## 6. Honest limitations",
        "",
        f"- {b['n_replayable']} of {b['n_resolved_total']} resolved signals are replayable; all current "
        "coverage is NBA full-game markets from one strategy. Do not generalize to weather/politics yet.",
        "- Lens B is hold-to-settlement and ignores exits, partial fills, queue position and the fact that "
        "BET-sized stakes (units) are not normalized to dollars here — ROI is per contract by design.",
        "- Fees use the unrounded 7% approximation; actual Kalshi fees round up to the cent.",
        "- ROI rankings are longshot-biased (cheap contracts have huge percentage returns). Use §3b and the "
        "EV-claimed column together; never promote a strategy on this table alone (n < 30 ⇒ PROVISIONAL).",
        "- `market_resolutions` proves the market's outcome, not that any order was filled. Lens A is the only "
        "actual-money lens and it is tiny.",
        "",
    ]
    return "\n".join(lines)


def _lens_a(trades: list[dict]) -> dict:
    detailed = []
    for t in trades:
        r = trade_roi(t)
        row = {k: t.get(k) for k in ("id", "ticker", "side", "contracts", "price_usd",
                                     "strategy_id", "category", "status", "outcome")}
        row.update(r)
        detailed.append(row)
    settled = [d for d in detailed if d["settled"]]
    wins = [d for d in settled if (d["pnl_usd"] or 0) > 0]
    stake = sum(d["stake_usd"] for d in settled)
    pnl = sum(d["pnl_usd"] for d in settled)
    resting = [d for d in detailed if not d["settled"]]
    return {
        "n_trades": len(detailed),
        "n_settled": len(settled),
        "n_open": len(resting),
        "wins": len(wins),
        "win_rate": round(len(wins) / len(settled), 4) if settled else None,
        "total_pnl_usd": round(pnl, 4) if settled else None,
        "staked_usd": round(stake, 4) if settled else None,
        "roi": round(pnl / stake, 4) if settled and stake > 0 else None,
        "resting_exposure_usd": round(sum(float(d["contracts"] or 0) * float(d["price_usd"] or 0)
                                          for d in resting), 4),
        "trades": detailed,
    }


def build_payload(db_path: Path, generated_at: str, top_n: int = 25) -> dict:
    uri = f"file:{db_path.as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    try:
        signals = load_resolved_signals(conn)
        trades = load_demo_trades(conn)
    finally:
        conn.close()

    replay_rows = build_replay(signals)
    by_decision = _rollup(replay_rows, lambda r: r["decision"])
    payload_replay = {
        "n_resolved_total": len(signals),
        "n_replayable": len(replay_rows),
        "all": _group_stats(replay_rows),
        "bet": _group_stats([r for r in replay_rows if r["decision"] == "BET"]),
        "reject": _group_stats([r for r in replay_rows if r["decision"] != "BET"]),
        "by_strategy": _rollup(replay_rows, lambda r: r["strategy_id"] or "UNKNOWN"),
        "by_category": _rollup(replay_rows, lambda r: r["category"]),
        "by_decision": by_decision,
        "by_gates_passed": _rollup(replay_rows, _gate_bucket, sort_key=_gate_sort),
        "rows": replay_rows,
        "top_rows": replay_rows[:top_n],
        "worst_rows": replay_rows[-10:][::-1],
    }
    return {
        "generated_at": generated_at,
        "source_db": str(db_path),
        "input_sha256": input_fingerprint(signals, trades),
        "method": {
            "bet_settlement": "buy 1 contract at signal price; payout $1 if side == resolution else $0",
            "fee": f"{FEE_RATE} * price * (1 - price) per contract (unrounded approximation)",
            "roi": "pnl_per_contract / price (stake-independent)",
            "demo_book": DEMO_SOURCE,
            "settled_statuses": sorted(SETTLED_STATUSES),
        },
        "lens_a": _lens_a(trades),
        "replay": payload_replay,
    }


def _jsonable(obj):
    return json.loads(json.dumps(obj, default=str))


def run(db_path: Path, out_dir: Path, *, generated_at: str | None = None, top_n: int = 25) -> dict:
    generated_at = generated_at or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    payload = build_payload(db_path, generated_at, top_n=top_n)
    out_dir.mkdir(parents=True, exist_ok=True)
    md = render_markdown(payload)
    (out_dir / "ROI_SIMPLE.md").write_text(md, encoding="utf-8")
    (out_dir / "roi_summary.json").write_text(
        json.dumps(_jsonable(payload), indent=2, sort_keys=True, default=str),
        encoding="utf-8")
    return {
        "generated_at": generated_at,
        "input_sha256": payload["input_sha256"],
        "lens_a_settled": payload["lens_a"]["n_settled"],
        "replay_signals": payload["replay"]["n_replayable"],
        "markdown": str(out_dir / "ROI_SIMPLE.md"),
        "json": str(out_dir / "roi_summary.json"),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out-dir", default="reports")
    ap.add_argument("--generated-at", default=None,
                    help="Override the timestamp (e.g. 2026-12-29T00:00:00Z) for byte-identical reruns.")
    ap.add_argument("--top", type=int, default=25, help="Rows in the 'top by ROI' tables (default 25).")
    args = ap.parse_args(argv)
    result = run(Path(args.db), Path(args.out_dir),
                 generated_at=args.generated_at, top_n=args.top)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

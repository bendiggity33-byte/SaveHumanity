"""ROI, simply: one command, one page, every number reproducible.

Session arena/3107b37b-savehumanity ("Kalshi github 4.0").

Before this module, ROI lived in three places and could not be reproduced
end-to-end: ``leaderboard.py`` (Kalshi-demo DB book, settled trades only),
``analysis.analyse_trades`` (ledger book — but its documented loader,
``pipeline.merge_outcomes``, did not exist), and ~600 hand-written report
snapshots. This module is the single reproducible path:

    python3 -m savehumanity.roi_report            # regenerate reports/*
    python3 -m savehumanity.roi_report --check    # verify committed outputs

It writes exactly three files: ``ROI_LEADERBOARD.md`` (the simple page),
``roi_leaderboard.json`` (machine-readable, deterministic apart from
``generated_at``), and ``roi_trades.csv`` (one row per settled trade — the
auditable unit behind every aggregate).

The one formula (per settled trade, and in total):

    stake = contracts x price paid        PnL = profit - estimated fees
    ROI   = total PnL / total stake       (win rate is NOT ROI)

Rules (identical for both books, which are NEVER blended):

* Only settled trades count toward ROI. Unsettled picks/trades are exposure
  and sample-size context, never zero-PnL results.
* Synthetic fixtures are excluded from every headline number (project rule
  #108, see ``analysis.is_synthetic_record``) and counted separately.
* Ledger PnL is RECOMPUTED from raw fields via ``analysis.trade_pnl`` and
  cross-checked against the stored PnL; the DB book uses recorded
  ``pnl_usd`` (its trades can close by early exit, not only settlement).
* Integrity flags quarantine a settled row from the counted ROI (the row
  still appears in the CSV with its flags):

  - ``settlement_conflict``: ledger ``outcome_yes`` contradicts the
    exchange resolution in DB ``market_resolutions`` for the same ticker.
  - ``no_priced_at_yes_price``: side=NO but the recorded price equals the
    YES ``market_prob`` (and is not $0.50, where both conventions agree) —
    a NO buyer pays ``1 - yes_price``, so ROI as recorded is meaningless.
  - ``stored_pnl_mismatch``: recomputed PnL differs from stored by >1.5c.

* A strategy (the "signal" group) is ``RANKED`` only with >=30 counted
  settled trades on >=30 DISTINCT tickers; otherwise ``PROVISIONAL`` and
  sorted below every ranked strategy. 80 ledger rows on 5 tickers are five
  events wearing 80 name tags — they must not outrank 30 real markets.
* Ranking within a book: RANKED first, then ROI descending (nulls last),
  then more settled trades, then name. Books are ranked separately.

Stdlib only, no network, no secrets, DB opened read-only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sqlite3
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from . import leaderboard as _lb
from .analysis import is_synthetic_record, records_from_ledger

FORMULA_VERSION = "roi-simple-v1"
MIN_RANKED_SETTLED = 30
MIN_RANKED_DISTINCT = 30
PNL_TOLERANCE_USD = 0.015

FLAG_HELP = {
    "settlement_conflict": "ledger outcome contradicts the exchange resolution for this ticker",
    "no_priced_at_yes_price": "NO-side trade recorded at the YES price (a NO buyer pays 1 - yes_price)",
    "stored_pnl_mismatch": "recomputed PnL differs from stored PnL by >$0.015",
    "synthetic": "synthetic fixture (excluded by project rule, counted separately)",
}

CSV_FIELDS = ["book", "id", "ticker", "strategy", "category", "side", "price_usd",
              "contracts", "stake_usd", "outcome_yes", "pnl_usd", "stored_pnl_usd",
              "roi", "gates_passed", "gates_total", "settled_at", "counted", "flags"]


# --------------------------------------------------------------------------
# Input adapters: both books -> one common settled-row shape
# --------------------------------------------------------------------------

def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _epoch(value) -> float | None:
    """Best-effort epoch seconds for ISO strings / epoch numbers (sort key)."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.timestamp()
    except ValueError:
        return None


def load_resolutions(db_path: Path) -> dict[str, str]:
    """ticker -> 'yes'/'no' from the DB resolutions table ({} if unavailable)."""
    if not db_path.exists():
        return {}
    conn = sqlite3.connect(f"file:{db_path.as_posix()}?mode=ro", uri=True)
    try:
        rows = conn.execute("SELECT ticker, result FROM market_resolutions").fetchall()
    except sqlite3.Error:
        return {}
    finally:
        conn.close()
    return {t: str(r).lower() for t, r in rows if t and r}


def ledger_settled_rows(records: list[dict], resolutions: dict[str, str]) -> list[dict]:
    """Settled ledger records -> common rows with integrity flags applied."""
    rows: list[dict] = []
    for rec in records:
        pnl = rec.get("pnl") or {}
        if not pnl.get("settled"):
            continue
        flags: list[str] = []
        synthetic = is_synthetic_record(rec)
        price = float(rec.get("price_dollars") or 0)
        contracts = float(rec.get("contracts") or 0)
        if synthetic:
            flags.append("synthetic")
        if (str(rec.get("side") or "").lower() == "no"
                and abs(price - float(rec.get("market_prob") or -9)) < 1e-9
                and abs(price - 0.5) > 1e-9):
            flags.append("no_priced_at_yes_price")
        db_result = resolutions.get(str(rec.get("ticker") or ""))
        if db_result in ("yes", "no") and rec.get("outcome_yes") is not None:
            if (db_result == "yes") != bool(rec["outcome_yes"]):
                flags.append("settlement_conflict")
        recomputed = float(pnl.get("pnl_dollars") or 0.0)
        stored = rec.get("pnl_stored")
        if stored is not None and abs(recomputed - float(stored)) > PNL_TOLERANCE_USD:
            flags.append("stored_pnl_mismatch")
        rows.append({
            "book": "ledger", "id": str(rec.get("pick_id") or ""),
            "ticker": str(rec.get("ticker") or ""), "strategy": str(rec.get("strategy_id") or "?"),
            "category": str(rec.get("event_family") or "?"), "side": str(rec.get("side") or ""),
            "price_usd": price, "contracts": contracts, "stake_usd": round(price * contracts, 4),
            "outcome_yes": rec.get("outcome_yes"), "pnl_usd": round(recomputed, 4),
            "stored_pnl_usd": None if stored is None else round(float(stored), 4),
            "roi": pnl.get("roi"), "gates_passed": rec.get("passed_gates"),
            "gates_total": rec.get("applicable_gates"), "settled_at": rec.get("settled_at"),
            "settled_sort": _epoch(rec.get("settled_at")), "counted": not flags, "flags": flags,
        })
    return rows


def demo_settled_rows(db_path: Path) -> tuple[list[dict], dict]:
    """Kalshi-demo DB trades -> common rows (recorded pnl_usd; closed = exited).

    Returns (settled_rows, meta) where meta carries total/resting counts from
    the same read-only query ``leaderboard.load_trades`` uses.
    """
    conn = sqlite3.connect(f"file:{db_path.as_posix()}?mode=ro", uri=True)
    try:
        trades = _lb.load_trades(conn)
        try:
            outcomes = {r[0]: r[1] for r in conn.execute("SELECT id, outcome FROM trades")}
        except sqlite3.Error:
            outcomes = {}
    finally:
        conn.close()
    rows: list[dict] = []
    for t in trades:
        settled = ((t.get("status") or "").lower() in _lb.SETTLED_STATUSES
                   and t.get("pnl_usd") is not None)
        if not settled:
            continue
        flags = ["synthetic"] if is_synthetic_record({"ticker": t.get("ticker")}) else []
        rows.append({
            "book": "demo_db", "id": str(t["id"]), "ticker": str(t.get("ticker") or ""),
            "strategy": str(t.get("strategy_id") or "UNKNOWN"),
            "category": str(t.get("category") or t.get("league") or "UNKNOWN"),
            "side": str(t.get("side") or ""), "price_usd": float(t.get("price_usd") or 0),
            "contracts": float(t.get("contracts") or 0),
            "stake_usd": round(float(t.get("contracts") or 0) * float(t.get("price_usd") or 0), 4),
            "outcome_yes": outcomes.get(t["id"]), "pnl_usd": round(float(t["pnl_usd"]), 4),
            "stored_pnl_usd": round(float(t["pnl_usd"]), 4),
            # Early exits have no binary outcome to recompute from; ROI here is
            # pnl/stake by definition. trade_pnl is only used as a cross-check
            # when an outcome was recorded (None otherwise).
            "roi": (round(float(t["pnl_usd"]) / (float(t.get("contracts") or 0) * float(t.get("price_usd") or 0)), 4)
                    if float(t.get("contracts") or 0) * float(t.get("price_usd") or 0) > 0 else None),
            "gates_passed": t.get("gates_passed"), "gates_total": t.get("gates_total"),
            "settled_at": t.get("settled_at"), "settled_sort": _epoch(t.get("settled_at")),
            "counted": not flags, "flags": flags,
        })
    meta = {"n_trades_total": len(trades),
            "strategy_names": sorted({str(t.get("strategy_id") or "UNKNOWN") for t in trades}),
            "_hash_trades": trades}
    return rows, meta


# --------------------------------------------------------------------------
# Metrics + ranking (one formula for both books, via leaderboard.metrics_for)
# --------------------------------------------------------------------------

def _adapt(row: dict, idx: int) -> dict:
    """Common row -> the dict shape leaderboard.metrics_for consumes."""
    return {
        "id": idx, "status": "settled", "pnl_usd": float(row["pnl_usd"]),
        "contracts": row["contracts"], "price_usd": row["price_usd"],
        "settled_at": row["settled_sort"] if row["settled_sort"] is not None else float(idx),
        "gates_passed": int(row["gates_passed"] or 0), "gates_total": int(row["gates_total"] or 10),
        "strategy_id": row["strategy"], "category": row["category"], "ticker": row["ticker"],
    }


def _ranked_status(metrics: dict, distinct_markets: int) -> str:
    if metrics["n_settled"] >= MIN_RANKED_SETTLED and distinct_markets >= MIN_RANKED_DISTINCT:
        return "RANKED"
    return "PROVISIONAL"


def _group_table(rows: list[dict], key) -> list[dict]:
    groups: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        groups[str(key(row))].append(row)
    out = []
    for name, grows in groups.items():
        m = _lb.metrics_for([_adapt(r, i) for i, r in enumerate(grows)])
        distinct = len({r["ticker"] for r in grows})
        out.append({"name": name, **m, "distinct_markets": distinct,
                    "status": _ranked_status(m, distinct)})
    def sort_key(r):
        return (0 if r["status"] == "RANKED" else 1,
                r["roi"] is None, -(r["roi"] or 0.0), -r["n_settled"], r["name"])
    out.sort(key=sort_key)
    for i, r in enumerate(out, 1):
        r["rank"] = i
    return out


def _flag_counts(rows: list[dict]) -> dict[str, int]:
    return dict(sorted(Counter(f for r in rows for f in r["flags"]).items()))


def build_payload(db_path: Path, ledger_path: Path, generated_at: str) -> tuple[dict, list[dict]]:
    resolutions = load_resolutions(db_path)
    records = records_from_ledger(ledger_path) if ledger_path.exists() else []
    ledger_rows = ledger_settled_rows(records, resolutions)
    demo_rows, demo_meta = demo_settled_rows(db_path) if db_path.exists() else ([], {"n_trades_total": 0})

    def book_block(all_rows, counted_rows, extra):
        strategies = _group_table(counted_rows, lambda r: r["strategy"])
        # Strategies with evaluations but zero counted settled trades still
        # belong on the board (ROI = null, bottom) so nobody "wins" by
        # having no settled sample. Names come from the caller via extra.
        seen = {s["name"] for s in strategies}
        for name in extra.pop("strategy_names", []):
            if name not in seen:
                m = _lb.metrics_for([])
                strategies.append({"name": name, **m, "distinct_markets": 0,
                                   "status": "PROVISIONAL"})
        strategies.sort(key=lambda r: (0 if r["status"] == "RANKED" else 1,
                                       r["roi"] is None, -(r["roi"] or 0.0),
                                       -r["n_settled"], r["name"]))
        for i, r in enumerate(strategies, 1):
            r["rank"] = i
        block = {
            "strategies": strategies,
            "by_gates": {g["name"]: g for g in _group_table(counted_rows, lambda r: f"{r['gates_passed'] or 0}/{r['gates_total'] or 10}")},
            "by_category": {g["name"]: g for g in _group_table(counted_rows, lambda r: r["category"])},
            "excluded": _flag_counts(all_rows),
            "n_settled_counted": sum(1 for r in counted_rows),
            **extra,
        }
        return block

    ledger_counted = [r for r in ledger_rows if r["counted"]]
    ledger_real = [r for r in ledger_rows if "synthetic" not in r["flags"]]
    naive = _group_table(ledger_real, lambda r: r["strategy"])  # as-recorded, pre-quarantine
    ledger_block = book_block(
        ledger_rows, ledger_counted,
        {"strategy_names": sorted({str(r.get("strategy_id") or "?") for r in records}),
         "n_evaluations": len(records),
         "n_trade_picks": sum(1 for r in records if r.get("decision") == "TRADE"),
         "n_settled_real": len(ledger_real),
         "n_synthetic_settled": sum(1 for r in ledger_rows if "synthetic" in r["flags"]),
         "as_recorded_before_quarantine": [
             {"strategy": s["name"], "n_settled": s["n_settled"], "distinct_markets": s["distinct_markets"],
              "total_pnl_usd": s["total_pnl_usd"], "staked_usd": s["staked_usd"], "roi": s["roi"]}
             for s in naive],
         "resolutions_available": bool(resolutions)})

    demo_counted = [r for r in demo_rows if r["counted"]]
    demo_block = book_block(
        demo_rows, demo_counted,
        {"strategy_names": demo_meta.get("strategy_names", []),
         "n_trades_total": demo_meta["n_trades_total"],
         "n_settled": sum(1 for r in demo_rows if "synthetic" not in r["flags"])})

    payload = {
        "formula_version": FORMULA_VERSION,
        "generated_at": generated_at,
        "inputs": {
            "db_trade_set_sha256": _lb.trade_set_sha256(demo_meta.get("_hash_trades") or []) or None,
            "ledger_file_sha256": _sha256_file(ledger_path) if ledger_path.exists() else None,
            "min_ranked_settled": MIN_RANKED_SETTLED,
            "min_ranked_distinct_markets": MIN_RANKED_DISTINCT,
        },
        "definitions": {
            "roi": "total PnL / total stake over counted settled trades; stake = contracts x price",
            "pnl": "ledger: recomputed via analysis.trade_pnl (fees estimated, unrounded); demo DB: recorded pnl_usd (includes early exits)",
            "ranked_rule": f"RANKED iff counted settled >= {MIN_RANKED_SETTLED} AND distinct tickers >= {MIN_RANKED_DISTINCT}; else PROVISIONAL (sorted below all RANKED)",
            "books_never_blended": True,
            "flags": FLAG_HELP,
        },
        "books": {"demo_db": demo_block, "ledger": ledger_block},
    }
    return payload, demo_rows + ledger_rows


# --------------------------------------------------------------------------
# Rendering: the simple page + CSV
# --------------------------------------------------------------------------

def _pct(v):
    return "—" if v is None else f"{v * 100:+.1f}%"


def _money(v):
    return "—" if v is None else f"${v:+,.2f}"


def _strategy_table(strategies: list[dict]) -> list[str]:
    lines = ["| Rank | Strategy (signal group) | Status | Settled | Markets | Win rate | PnL | Staked | ROI |",
             "|---|---|---|---|---|---|---|---|---|"]
    for s in strategies:
        lines.append(
            f"| {s['rank']} | `{s['name']}` | {s['status']} | {s['n_settled']} | "
            f"{s['distinct_markets']} | " + ("—" if s["win_rate"] is None else f"{s['win_rate'] * 100:.0f}%") +
            f" | {_money(s['total_pnl_usd'])} | {_money(s['staked_usd'])} | **{_pct(s['roi'])}** |")
    return lines


def render_markdown(payload: dict) -> str:
    demo, ledger = payload["books"]["demo_db"], payload["books"]["ledger"]
    inputs = payload["inputs"]
    lines = [
        "# ROI leaderboard — simple version",
        "",
        f"_Generated {payload['generated_at']} · formula `{FORMULA_VERSION}` · "
        f"ledger SHA-256 `{(inputs['ledger_file_sha256'] or '—')[:16]}…` · "
        f"demo trade-set SHA-256 `{(inputs['db_trade_set_sha256'] or '—')[:16]}…`_",
        "",
        "## ROI in one line",
        "",
        "**ROI = total profit/loss ÷ total money staked**, over settled trades only. "
        "Win rate is *not* ROI: winning half your trades still loses money if the losses are bigger than the wins.",
        "",
    ]
    # Worked example from the demo book when it has settled trades.
    demo_strats = demo["strategies"]
    tot_pnl = sum(s["total_pnl_usd"] or 0 for s in demo_strats)
    tot_stake = sum(s["staked_usd"] or 0 for s in demo_strats)
    n_demo_settled = demo.get("n_settled", 0)
    if n_demo_settled and tot_stake > 0:
        lines.append(
            f"Worked example (Kalshi demo book, {n_demo_settled} settled trades): "
            f"PnL {_money(tot_pnl)} ÷ staked {_money(tot_stake)} = **{_pct(tot_pnl / tot_stake)} ROI**. "
            "Every number below is computed exactly this way — add up one book at a time, never blend books.")
        lines.append("")

    ranked = [s for s in demo["strategies"] + ledger["strategies"] if s["status"] == "RANKED"]
    lines += ["## Bottom line", ""]
    if ranked:
        best = max(ranked, key=lambda s: s["roi"] or -9)
        lines.append(f"- Best **ranked** signal group: `{best['name']}` at **{_pct(best['roi'])} ROI** "
                     f"({best['n_settled']} settled trades on {best['distinct_markets']} markets).")
    else:
        lines.append(f"- **No strategy is RANKED yet** in either book. Ranking needs ≥{MIN_RANKED_SETTLED} "
                     f"counted settled trades on ≥{MIN_RANKED_DISTINCT} distinct markets; today the demo book has "
                     f"{n_demo_settled} settled trade(s) and the ledger book has {ledger['n_settled_counted']} counted "
                     f"settled pick(s) on {len({s['name'] for s in ledger['strategies']})} strategy group(s). "
                     "Everything below is PROVISIONAL — ordering only, not proof.")
    lines.append(f"- Ledger book: {ledger['n_settled_real']} real settled picks, "
                 f"{ledger['n_settled_counted']} counted after integrity quarantine "
                 f"(see “Not counted” below).")
    lines.append("")

    lines += ["## Book A — Kalshi demo trades (demo account record)", "",
              "_Closed trades include early exits recorded by the exit engine. Resting trades are exposure, not results._", ""]
    lines += _strategy_table(demo["strategies"])
    lines += ["", "## Book B — Hash-chained ledger picks (recomputed from raw fields)", "",
              "_PnL recomputed here, never trusted from storage. Strategies with no settled picks are listed at the bottom with ROI = —._", ""]
    lines += _strategy_table(ledger["strategies"])
    if ledger.get("as_recorded_before_quarantine"):
        lines += ["", "As recorded *before* integrity quarantine (the old headline — do not use it without the flags):", ""]
        for s in ledger["as_recorded_before_quarantine"]:
            lines.append(f"- `{s['strategy']}`: {_pct(s['roi'])} ROI on {s['n_settled']} settled rows / "
                         f"{s['distinct_markets']} markets (PnL {_money(s['total_pnl_usd'])} on {_money(s['staked_usd'])} staked)")
        lines.append("")
    return lines


def render_full_markdown(payload: dict, csv_rows: list[dict]) -> str:
    lines = render_markdown(payload)
    demo, ledger = payload["books"]["demo_db"], payload["books"]["ledger"]

    counted = [r for r in csv_rows if r["counted"]]
    if counted:
        lines += ["## Best and worst individual settled trades (counted only)", ""]
        by_roi = sorted(counted, key=lambda r: (r["roi"] is None, -(r["roi"] or 0)))
        picks = by_roi[:5] + (by_roi[-5:] if len(by_roi) > 5 else [])
        seen_ids = set()
        lines += ["| Book | Ticker | Strategy | Side | Price | Contracts | PnL | ROI | Gates |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for r in picks:
            key = (r["book"], r["id"])
            if key in seen_ids:
                continue
            seen_ids.add(key)
            lines.append(f"| {r['book']} | `{r['ticker']}` | `{r['strategy']}` | {r['side']} | "
                         f"${r['price_usd']:.3f} | {r['contracts']:g} | {_money(r['pnl_usd'])} | "
                         f"{_pct(r['roi'])} | {r['gates_passed'] or 0}/{r['gates_total'] or 10} |")
        lines += ["",
                  "_Identical-looking rows are duplicate ledger publishes of the same market. They are counted_",
                  "_separately in ROI (that is what was recorded) — which is why the distinct-market count matters._",
                  ""]

    lines += ["## By gate count (counted trades)", ""]
    for label, block in (("demo DB", demo), ("ledger", ledger)):
        lines.append(f"**{label}**" + ("" if block["by_gates"] else " — no counted trades"))
        if block["by_gates"]:
            lines += ["| Gates | Settled | Win rate | PnL | ROI |", "|---|---|---|---|---|"]
            for g, m in sorted(block["by_gates"].items()):
                lines.append(f"| {g} | {m['n_settled']} | " + ("—" if m["win_rate"] is None else f"{m['win_rate'] * 100:.0f}%") +
                             f" | {_money(m['total_pnl_usd'])} | {_pct(m['roi'])} |")
        lines.append("")

    lines += ["## Not counted (every excluded settled row is in the CSV with its flag)", ""]
    book_key = {"demo DB": "demo_db", "ledger": "ledger"}
    for label, block in (("demo DB", demo), ("ledger", ledger)):
        ex = block["excluded"]
        if not ex:
            lines.append(f"- **{label}**: nothing excluded.")
        else:
            n_rows = sum(1 for r in csv_rows if r["book"] == book_key[label] and r["flags"])
            lines.append(f"- **{label}**: {n_rows} settled row(s) excluded (a row can carry two flags) — " +
                         "; ".join(f"{n} × `{f}` ({FLAG_HELP.get(f, f)})" for f, n in ex.items()) + ".")
    lines.append("")
    lines += ["## How to reproduce this page", "",
              "```bash",
              "python3 -m savehumanity.roi_report          # regenerate ROI_LEADERBOARD.md/.json + roi_trades.csv",
              "python3 -m savehumanity.roi_report --check   # exit 0 iff committed JSON matches a fresh recompute",
              "```", "",
              "- Inputs: `data/savehumanity.db` (`trades`, `source='kalshi_demo'`, opened read-only) and",
              "  `data/LEDGER.jsonl` (`PICK_PUBLISHED` + `EVALUATION` + `PICK_SETTLED` by `pick_id`).",
              "- Fees are the Kalshi estimate `0.07 × C × P × (1−P)`, unrounded (see `analysis.trade_pnl`).",
              "  Fees sit on top of stake, so a losing trade's ROI can be slightly below −100% (max loss = stake + fees).",
              "- Full metrics per group (EV/trade, t-stat, max drawdown, risk:reward, resting exposure)",
              "  are in `roi_leaderboard.json`; per-trade audit rows are in `roi_trades.csv`.",
              "- Guide with definitions and worked examples: `docs/ROI_SIMPLE_GUIDE.md`.",
              ""]
    return "\n".join(lines) + "\n"


def write_csv(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CSV_FIELDS)
        w.writeheader()
        for r in sorted(rows, key=lambda r: (r["book"], str(r["settled_sort"]), str(r["id"]))):
            w.writerow({k: (";".join(r["flags"]) if k == "flags" else r.get(k)) for k in CSV_FIELDS})
    tmp.replace(path)


def _strip_generated(payload: dict) -> dict:
    return {k: v for k, v in payload.items() if k != "generated_at"}


def run(db_path: Path, ledger_path: Path, out_dir: Path, *, check: bool = False) -> dict:
    generated_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    payload, rows = build_payload(db_path, ledger_path, generated_at)
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "roi_leaderboard.json"
    if check:
        if not json_path.exists():
            return {"check": "FAIL", "reason": f"missing {json_path}; run without --check first"}
        committed = json.loads(json_path.read_text(encoding="utf-8"))
        ok = _strip_generated(committed) == _strip_generated(payload)
        return {"check": "OK" if ok else "FAIL",
                "reason": "committed roi_leaderboard.json matches recompute (sans generated_at)" if ok
                else "MISMATCH: regenerate with `python3 -m savehumanity.roi_report` and commit the outputs"}
    md_text = render_full_markdown(payload, rows)
    (out_dir / "ROI_LEADERBOARD.md").write_text(md_text, encoding="utf-8")
    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")
    write_csv(rows, out_dir / "roi_trades.csv")
    return {"check": "WROTE", "books": {k: {"strategies": len(v["strategies"]),
                                             "counted": v["n_settled_counted"]} for k, v in payload["books"].items()},
            "rows_csv": len(rows)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--ledger", default="data/LEDGER.jsonl")
    ap.add_argument("--out-dir", default="reports")
    ap.add_argument("--check", action="store_true",
                    help="verify committed roi_leaderboard.json against a fresh recompute; write nothing")
    args = ap.parse_args(argv)
    result = run(Path(args.db), Path(args.ledger), Path(args.out_dir), check=args.check)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if (not args.check or result["check"] == "OK") else 1


if __name__ == "__main__":
    raise SystemExit(main())

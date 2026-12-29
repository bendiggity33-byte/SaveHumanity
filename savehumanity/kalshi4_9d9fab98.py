"""Kalshi 4.0 session 9d9fab98 — read-only settlement-starvation & exposure audit.

Why this module exists
----------------------
The canonical demo book is starved of *settlements*, not of signals: at
base commit ``0138910`` the DB held 19 ``kalshi_demo`` trades of which only
2 were closed/settled (PnL -$0.59), while 15 sat ``executed`` and 2
``resting``. Without settlements there is no ROI, no gate-count verdict and
no strategy promotion — every leaderboard cell stays PROVISIONAL (the
project rule needs >= 30 settled trades). Three independent checks explain
the starvation, and this audit recomputes all of them from the committed DB
on every run so the explanation can never go stale silently:

1. ``market_resolutions`` contains rows (600 at base) but **none for any
   traded ticker** — the resolver collects mostly short-dated FX/other
   series, not the NBA game legs actually traded.
2. ``games`` holds ``final`` rows only for the two fictional SEED fixtures;
   every real (``MK-``) slate game is still ``scheduled`` because no
   verified-finals ingest has landed on ``main`` yet (the settlement
   bridge is PR #270 / issue #262, session a2c5714d — NOT duplicated here).
3. The ``settlements`` table is empty.

The audit also flags exposure hygiene on the open book: trades whose event
date (parsed from the Kalshi ticker, e.g. ``26DEC29`` -> 2026-12-29) is
already past, duplicate open exposure on the same ticker+side, and
same-event multi-leg exposure. It quantifies the Issue #277 remainder
(duplicate simulation payloads still in the table; games with no persisted
simulation) and the markets-category coverage of the 37k-row ``markets``
table.

Safety contract: the DB is opened ``mode=ro`` (URI). This module never
writes to the DB, never places orders, needs no credentials and no network.
It is an audit, not a settlement path — ``settleable_from_resolution``
means "a Kalshi resolution row exists for this ticker", the authoritative
input a settler (e.g. PR #270) can consume; a ``games.final`` row is
listed separately and is NOT treated as a Kalshi settlement.

CLI::

    python3 -m savehumanity.kalshi4_9d9fab98 \
        --db data/savehumanity.db --out-dir .
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from pathlib import Path

from .db import CLOSED_TRADE_STATUSES, OPEN_TRADE_STATUSES

__all__ = [
    "parse_ticker_event_date",
    "event_key_of_ticker",
    "audit_db",
    "render_markdown",
    "main",
]

_MONTHS = {m: i + 1 for i, m in enumerate(
    ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"])}

# Kalshi event tickers embed YYMMMDDMON-style dates as e.g. 26DEC29
# (series KXNBAGAME-26DEC29MIADAL-MIA). Two-digit year is 20YY.
_TICKER_DATE_RE = re.compile(r"-(\d{2})(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)(\d{2})")


def parse_ticker_event_date(ticker: str | None) -> date | None:
    """Event date embedded in a Kalshi ticker, or None if unparseable.

    ``KXNBAGAME-26DEC29MIADAL-MIA`` -> ``date(2026, 12, 29)``. Returns None
    (never raises, never guesses) for tickers without the date segment.
    """
    if not ticker:
        return None
    m = _TICKER_DATE_RE.search(ticker)
    if not m:
        return None
    yy, mon, dd = m.groups()
    try:
        return date(2000 + int(yy), _MONTHS[mon], int(dd))
    except ValueError:
        return None


def event_key_of_ticker(ticker: str | None) -> str | None:
    """Event ticker = market ticker minus its final ``-<LEG>`` segment."""
    if not ticker or "-" not in ticker:
        return None
    return ticker.rsplit("-", 1)[0]


def _iso(epoch: float | None) -> str | None:
    if epoch is None:
        return None
    return datetime.fromtimestamp(float(epoch), tz=timezone.utc).isoformat()


def _db_fingerprint(path: Path) -> dict:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return {"path": str(path), "bytes": path.stat().st_size, "sha256": h.hexdigest()}


def _table_exists(conn: sqlite3.Connection, name: str) -> bool:
    return conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)
    ).fetchone() is not None


def audit_db(db_path: str | Path, *, now: datetime | None = None) -> dict:
    """Read-only audit of the canonical DB. Returns a JSON-serialisable dict."""
    db_path = Path(db_path)
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    today = now.date()
    now_ts = now.timestamp()

    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        return _audit(conn, db_path, now, today, now_ts)
    finally:
        conn.close()


def _audit(conn, db_path: Path, now: datetime, today: date, now_ts: float) -> dict:
    has = {t: _table_exists(conn, t) for t in
           ("trades", "markets", "games", "simulations", "market_resolutions", "settlements")}
    missing = [t for t, ok in has.items() if not ok]

    # --- resolutions & finals lookups -------------------------------------
    resolved: dict[str, str] = {}
    if has["market_resolutions"]:
        for r in conn.execute("SELECT ticker, result FROM market_resolutions"):
            resolved[r["ticker"]] = r["result"]

    market_game: dict[str, str | None] = {}
    market_close: dict[str, str | None] = {}
    if has["markets"]:
        for r in conn.execute("SELECT ticker, game_id, close_time FROM markets"):
            market_game[r["ticker"]] = r["game_id"]
            market_close[r["ticker"]] = r["close_time"]

    game_status: dict[str, str] = {}
    if has["games"]:
        for r in conn.execute("SELECT game_id, status FROM games"):
            game_status[r["game_id"]] = r["status"]

    # --- trades -------------------------------------------------------------
    trades_out: list[dict] = []
    status_counts: Counter = Counter()
    open_exposure_usd = 0.0
    open_units = 0.0
    if has["trades"]:
        rows = [dict(r) for r in conn.execute("SELECT * FROM trades ORDER BY id")]
    else:
        rows = []

    # duplicate / opposing-leg detection over OPEN trades only
    open_rows = [r for r in rows if r.get("status") in OPEN_TRADE_STATUSES]
    ticker_side_open = Counter((r.get("ticker"), r.get("side")) for r in open_rows)
    event_tickers: dict[str, set] = defaultdict(set)
    for r in open_rows:
        ev = event_key_of_ticker(r.get("ticker"))
        if ev and r.get("ticker"):
            event_tickers[ev].add(r.get("ticker"))

    for r in rows:
        ticker = r.get("ticker")
        status = r.get("status")
        is_open = status in OPEN_TRADE_STATUSES
        status_counts[status] += 1
        event_date = parse_ticker_event_date(ticker)
        if event_date is None and market_close.get(ticker):
            try:
                event_date = datetime.fromisoformat(
                    market_close[ticker].replace("Z", "+00:00")).date()
            except ValueError:
                event_date = None
        gid = market_game.get(ticker)
        gstatus = game_status.get(gid) if gid else None
        placed_at = r.get("placed_at")
        contracts = r.get("contracts") or 0
        price = r.get("price_usd") or 0.0
        exposure = float(contracts) * float(price) if is_open else 0.0
        if is_open:
            open_exposure_usd += exposure
            open_units += float(r.get("units") or 0.0)
        flags = []
        if is_open and event_date is not None and event_date < today:
            flags.append("EVENT_DATE_PAST_STILL_OPEN")
        if is_open and ticker_side_open.get((ticker, r.get("side")), 0) > 1:
            flags.append("DUPLICATE_OPEN_TICKER_SIDE")
        ev = event_key_of_ticker(ticker)
        # >1 distinct leg ticker open in one event. Direction is NOT inferred
        # from the side string: MIA-yes and DAL-no are the SAME economic
        # direction (complementary legs) while MIA-yes + DAL-yes hedge.
        # Either way the event carries multi-leg exposure worth auditing.
        if is_open and ev and len(event_tickers.get(ev, set())) > 1:
            flags.append("SAME_EVENT_MULTI_LEG_OPEN")
        if status in ("executed", "filled", "matched") and ticker not in resolved:
            flags.append("EXECUTED_WITHOUT_RESOLUTION")
        trades_out.append({
            "id": r.get("id"),
            "ticker": ticker,
            "event_ticker": ev,
            "side": r.get("side"),
            "status": status,
            "is_open": is_open,
            "contracts": contracts,
            "price_usd": price,
            "units": r.get("units"),
            "strategy_id": r.get("strategy_id"),
            "league": r.get("league"),
            "category": r.get("category"),
            "placed_at": _iso(placed_at),
            "age_days": round((now_ts - float(placed_at)) / 86400.0, 3)
                        if placed_at is not None else None,
            "event_date": event_date.isoformat() if event_date else None,
            "event_age_days": (today - event_date).days if event_date else None,
            "game_id": gid,
            "game_status": gstatus,
            "resolution_result": resolved.get(ticker),
            "settleable_from_resolution": ticker in resolved,
            "final_in_games_table": gstatus == "final",
            "exposure_usd": round(exposure, 4),
            "pnl_usd": r.get("pnl_usd"),
            "kalshi_order_id": r.get("kalshi_order_id"),
            "client_order_id": r.get("client_order_id"),
            "flags": flags,
        })

    settled = [t for t in trades_out if t["status"] in CLOSED_TRADE_STATUSES
               and t["pnl_usd"] is not None]
    open_trades = [t for t in trades_out if t["is_open"]]

    # --- simulations coverage / duplicates (#277 remainder) -----------------
    sims: dict = {"rows": 0, "distinct_payloads": 0, "duplicate_rows": 0,
                  "games_total": 0, "games_with_simulations": 0,
                  "games_without_simulations": 0, "sim_rows_without_game": 0,
                  "per_game_top": []}
    if has["simulations"]:
        srows = conn.execute(
            "SELECT game_id, estimator_a_home_win, estimator_b_home_win, n_sims,"
            " disagreement, final_home_win FROM simulations").fetchall()
        sims["rows"] = len(srows)
        payloads = {(r[0], r[1], r[2], r[3], r[4], r[5]) for r in srows}
        sims["distinct_payloads"] = len(payloads)
        sims["duplicate_rows"] = sims["rows"] - sims["distinct_payloads"]
        per_game = Counter(r[0] for r in srows)
        sims["per_game_top"] = [{"game_id": g, "rows": n}
                                for g, n in per_game.most_common(10)]
        if has["games"]:
            gids = {r[0] for r in conn.execute("SELECT game_id FROM games")}
            sims["games_total"] = len(gids)
            sims["games_with_simulations"] = len(gids & set(per_game))
            sims["games_without_simulations"] = len(gids - set(per_game))
            sims["sim_rows_without_game"] = sum(
                n for g, n in per_game.items() if g not in gids)

    # --- markets category coverage ------------------------------------------
    coverage: dict = {"rows": 0, "by_category": {}, "other_or_null_share": None,
                      "top_series": []}
    if has["markets"]:
        coverage["rows"] = conn.execute("SELECT COUNT(*) FROM markets").fetchone()[0]
        by_cat = conn.execute(
            "SELECT COALESCE(category,'<null>') c, COUNT(*) n FROM markets"
            " GROUP BY c ORDER BY n DESC").fetchall()
        coverage["by_category"] = {c: n for c, n in by_cat}
        other_n = coverage["by_category"].get("Other", 0) + coverage["by_category"].get("<null>", 0)
        coverage["other_or_null_share"] = round(other_n / coverage["rows"], 4) if coverage["rows"] else None
        coverage["top_series"] = [
            {"series_ticker": s, "rows": n} for s, n in conn.execute(
                "SELECT series_ticker, COUNT(*) n FROM markets"
                " GROUP BY series_ticker ORDER BY n DESC LIMIT 10")]

    # --- resolutions ----------------------------------------------------------
    res_summary: dict = {"rows": len(resolved), "with_traded_ticker": 0,
                         "top_series": []}
    traded_tickers = {t["ticker"] for t in trades_out if t["ticker"]}
    res_summary["with_traded_ticker"] = len(traded_tickers & set(resolved))
    if has["market_resolutions"]:
        res_summary["top_series"] = [
            {"series_ticker": s, "rows": n} for s, n in conn.execute(
                "SELECT series_ticker, COUNT(*) n FROM market_resolutions"
                " GROUP BY series_ticker ORDER BY n DESC LIMIT 10")]

    settlements_rows = (conn.execute("SELECT COUNT(*) FROM settlements").fetchone()[0]
                        if has["settlements"] else 0)

    overdue_open = [t for t in open_trades if "EVENT_DATE_PAST_STILL_OPEN" in t["flags"]]
    verdicts = []
    if len(settled) < 30:
        verdicts.append(
            f"INSUFFICIENT SAMPLE: {len(settled)} settled trades (< 30 required) — "
            "no strategy ranking, promotion or retirement is statistically supported.")
    if open_trades and res_summary["with_traded_ticker"] == 0:
        verdicts.append(
            "SETTLEMENT STARVATION: no traded ticker has a market_resolutions row; "
            "the resolver universe does not cover the traded (NBA game) series.")
    if overdue_open:
        verdicts.append(
            f"OVERDUE OPEN EXPOSURE: {len(overdue_open)} open trade(s) whose event "
            "date has passed remain executed/resting with no resolution or final — "
            "exposure cannot be released until verified settlement lands.")
    if sims["duplicate_rows"]:
        verdicts.append(
            f"SIMULATION DUPLICATES (#277): {sims['duplicate_rows']} of {sims['rows']} "
            "simulation rows are exact payload repeats from before the #275 "
            "insert-dedupe; new inserts are deduped, historic rows remain.")
    if sims["games_without_simulations"]:
        verdicts.append(
            f"SIMULATION COVERAGE GAP (#277): {sims['games_without_simulations']} of "
            f"{sims['games_total']} games have no persisted simulation "
            "(slate-sim persistence landed in session 9d9fab98; historic slate "
            "games predate it and are not backfilled here).")

    return {
        "audit": "kalshi4_9d9fab98 settlement-starvation & exposure audit",
        "session": "arena/9d9fab98-savehumanity (issue #296)",
        "generated_at": now.isoformat(),
        "demo_only": True,
        "read_only": True,
        "db": _db_fingerprint(db_path),
        "missing_tables": missing,
        "headline": {
            "trades_total": len(trades_out),
            "by_status": dict(status_counts),
            "settled_with_pnl": len(settled),
            "settled_pnl_usd": round(sum(float(t["pnl_usd"]) for t in settled), 4),
            "open_trades": len(open_trades),
            "open_exposure_usd": round(open_exposure_usd, 4),
            "open_units": round(open_units, 4),
            "overdue_open_trades": len(overdue_open),
            "open_settleable_from_resolution": sum(
                1 for t in open_trades if t["settleable_from_resolution"]),
            "open_with_games_final": sum(
                1 for t in open_trades if t["final_in_games_table"]),
            "settlements_table_rows": settlements_rows,
            "resolutions_rows": res_summary["rows"],
            "resolutions_for_traded_tickers": res_summary["with_traded_ticker"],
        },
        "trades": trades_out,
        "simulations": sims,
        "markets_coverage": coverage,
        "resolutions": res_summary,
        "verdicts": verdicts,
    }


def render_markdown(payload: dict) -> str:
    h = payload["headline"]
    lines = [
        "# KALSHI 4.0 — Settlement-Starvation & Exposure Audit (session 9d9fab98)",
        "",
        f"_Generated {payload['generated_at']} by `savehumanity/kalshi4_9d9fab98.py` "
        f"(issue #296) · DB `{payload['db']['path']}` · SHA-256 "
        f"`{payload['db']['sha256'][:16]}…` · {payload['db']['bytes']:,} bytes · "
        "opened READ-ONLY · demo money only, no orders, no settlement writes._",
        "",
        "> A `games` final is **not** a Kalshi settlement. "
        "`settleable_from_resolution` means a `market_resolutions` row exists "
        "for the ticker — the authoritative input for a settler such as the "
        "#262/#270 settlement bridge (not duplicated here).",
        "",
        "## Headline",
        "",
        f"- Trades total: **{h['trades_total']}** (by status: "
        + ", ".join(f"`{k}`×{v}" for k, v in sorted(h["by_status"].items())) + ")",
        f"- Settled with PnL: **{h['settled_with_pnl']}** · PnL ${h['settled_pnl_usd']:+.2f}",
        f"- Open trades: **{h['open_trades']}** · exposure "
        f"${h['open_exposure_usd']:.2f} · {h['open_units']:.2f} units · "
        f"overdue (event date past): **{h['overdue_open_trades']}**",
        f"- Open & settleable from a Kalshi resolution: "
        f"**{h['open_settleable_from_resolution']}** · open with a `games` "
        f"final: **{h['open_with_games_final']}**",
        f"- `settlements` table rows: **{h['settlements_table_rows']}** · "
        f"`market_resolutions` rows: **{h['resolutions_rows']}** (for traded "
        f"tickers: **{h['resolutions_for_traded_tickers']}**)",
        "",
        "## Verdicts",
        "",
        *([f"- {v}" for v in payload["verdicts"]] or ["- (none)"]),
        "",
        "## Open trades",
        "",
        "| Ticker | Side | Status | Price | Contracts | Units | Placed (UTC) | Event date | Age (d) | Resolution | Games final | Flags |",
        "|---|---|---|---:|---:|---:|---|---|---:|---|---|---|",
    ]
    for t in payload["trades"]:
        if not t["is_open"]:
            continue
        lines.append(
            f"| `{t['ticker']}` | {t['side']} | {t['status']} | {t['price_usd']} | "
            f"{t['contracts']} | {t['units']} | {t['placed_at']} | {t['event_date']} | "
            f"{t['age_days']} | {t['resolution_result'] or '—'} | "
            f"{'yes' if t['final_in_games_table'] else 'no'} | "
            f"{', '.join(t['flags']) or '—'} |")
    s = payload["simulations"]
    lines += [
        "",
        "## Simulations (Issue #277)",
        "",
        f"- Rows: **{s['rows']}** · distinct payloads: **{s['distinct_payloads']}** · "
        f"duplicate rows: **{s['duplicate_rows']}**",
        f"- Games: {s['games_total']} total · with simulations: "
        f"**{s['games_with_simulations']}** · without: "
        f"**{s['games_without_simulations']}** · sim rows whose game is absent "
        f"from `games`: {s['sim_rows_without_game']}",
        "",
        "Top games by simulation rows:",
        "",
        "| Game | Rows |",
        "|---|---:|",
        *[f"| `{g['game_id']}` | {g['rows']} |" for g in s["per_game_top"]],
        "",
        "## Markets coverage",
        "",
        f"- `markets` rows: **{payload['markets_coverage']['rows']:,}** · "
        f"category `Other`/null share: **{payload['markets_coverage']['other_or_null_share']}**",
        "- By category: " + ", ".join(
            f"`{k}`×{v}" for k, v in payload["markets_coverage"]["by_category"].items()) + ".",
        "",
        "Top series: " + ", ".join(
            f"`{x['series_ticker']}`×{x['rows']}"
            for x in payload["markets_coverage"]["top_series"]) + ".",
        "",
        "## Recommended next actions (in order)",
        "",
        "1. Land verified finals/resolutions for the **traded** series "
        "(settlement bridge #262/PR #270; resolver coverage of KXNBAGAME) so "
        "executed trades can actually close — until then every ROI cell stays "
        "PROVISIONAL.",
        "2. Run this audit in Actions after each settlement ingest; treat any "
        "growth in `EVENT_DATE_PAST_STILL_OPEN` as a settlement-pipeline defect, "
        "not as trading performance.",
        "3. Do not promote/retire any strategy below 30 settled trades; the "
        "gate-count sweep (#292) already showed its only 'supported' cells are "
        "fragile on a two-day TEST window.",
        "",
        "_Method: event dates are parsed from Kalshi tickers (`26DEC29` → "
        "2026-12-29); game status is joined via `markets.game_id`; no value in "
        "this report is hand-entered._",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out-dir", default=".")
    ap.add_argument("--now", default=None,
                    help="ISO timestamp override (testing/reproducibility)")
    args = ap.parse_args(argv)
    now = (datetime.fromisoformat(args.now.replace("Z", "+00:00"))
           if args.now else None)
    payload = audit_db(args.db, now=now)
    out_dir = Path(args.out_dir)
    (out_dir / "data").mkdir(parents=True, exist_ok=True)
    (out_dir / "reports").mkdir(parents=True, exist_ok=True)
    (out_dir / "data" / "kalshi4_9d9fab98__settlement_audit.json").write_text(
        json.dumps(payload, indent=2, default=str) + "\n", encoding="utf-8")
    (out_dir / "reports" / "KALSHI4_9d9fab98__SETTLEMENT_EXPOSURE_AUDIT.md").write_text(
        render_markdown(payload), encoding="utf-8")
    print(json.dumps(payload["headline"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

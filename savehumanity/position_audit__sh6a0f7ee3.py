"""Trade<->position correlation audit + the two models the 8-sport wave lacks.

Session arena/6a0f7ee3, claim #388. This module is deliberately SMALL: the
single source of truth for the eight requested sports (NHL, soccer, tennis,
golf, MMA, cricket, boxing, rugby) is ``savehumanity.sports_coverage``
(session arena/145520e3, merged to main as a7c2e08f via #408). That module
already owns the registry, the cross-agent ``position_block_reason`` guard,
``audit_open_positions`` (duplicate/correlated/hedge clustering) and the
soccer/Elo/golf/tennis models. Duplicating any of that here would recreate the
drift this session was asked to prevent, so this module adds only:

1. ``audit_trade_position_integrity`` — the one integrity dimension
   ``audit_open_positions`` does not cover: whether each trade *correlates to
   a stored BET signal* (ticker + side + decision), plus orphan rows and
   stale-open rows. This is the owner directive "make sure any trades placed
   have a correlating position" checked at the source of the position.
2. ``coverage_counts`` — per-sport DB evidence counts derived from
   ``sports_coverage.SPORTS_COVERAGE`` (no second registry, just counting the
   rewound series list against the tracked DB).
3. ``rugby_margin_3way`` and ``cricket_margin_prob`` — the two structures the
   merged wave left without a model (rugby union draws; limited-overs
   cricket). Both are VERIFY priors, research-only.

Everything here is READ-ONLY and places nothing: the DB helpers open
``mode=ro`` connections and issue SELECTs only. No order, cancel, hedge or
settlement path exists in this file.

Reproduce with::

    python -m savehumanity.position_audit__sh6a0f7ee3 --db data/savehumanity.db
"""
from __future__ import annotations

import math
import sqlite3
import time

from .db import OPEN_TRADE_STATUSES, open_status_sql
from .sports_coverage import SPORTS_COVERAGE


# ---------------------------------------------------------------------------
# Models missing from the merged coverage wave (research-only, fail-closed).
# ---------------------------------------------------------------------------
def rugby_margin_3way(home_net: float | None, away_net: float | None,
                      hca_points: float = 0.0, sd_points: float = 14.0,
                      draw_band_points: float = 1.0) -> dict | None:
    """3-way Normal-margin probabilities for rugby (draws are possible).

    ``home_net``/``away_net`` are per-game point differentials, scaled by 2
    exactly like ``estimators.estimator_a`` so a rugby projection and a
    basketball projection cannot silently use different conventions. P(draw)
    is the mass within +/- ``draw_band_points`` of a zero margin. SD and band
    are VERIFY priors: rugby scoring is lumpy (tries), and no organised-rugby
    finals exist in the tracked DB to fit them against.

    Returns None on missing/invalid input rather than inventing a number.
    """
    if home_net is None or away_net is None:
        return None
    try:
        exp_margin = (float(home_net) - float(away_net)) / 2.0 + float(hca_points)
        sd = float(sd_points)
        band = float(draw_band_points)
    except (TypeError, ValueError):
        return None
    if sd <= 0 or band < 0 or not math.isfinite(exp_margin):
        return None

    def cdf(x: float) -> float:  # P(margin <= x)
        return 0.5 * (1.0 + math.erf(((x - exp_margin) / sd) / math.sqrt(2.0)))

    return {"p_home": 1.0 - cdf(band), "p_draw": cdf(band) - cdf(-band),
            "p_away": cdf(-band), "expected_home_margin": exp_margin,
            "model": "Normal margin with draw band (VERIFY priors)"}


def cricket_margin_prob(home_net_runs: float | None, away_net_runs: float | None,
                        sd_runs: float = 40.0) -> float | None:
    """Crude P(home wins) from run differentials (VERIFY prior, research-only).

    Limited-overs cricket outcomes depend on wickets and chase context as
    well as runs, so this Normal-margin shape is a deliberately crude prior;
    its calibration is future work and it must not reach a betting path
    before then. Returns None on missing/invalid input.
    """
    if home_net_runs is None or away_net_runs is None:
        return None
    try:
        exp_margin = (float(home_net_runs) - float(away_net_runs)) / 2.0
        sd = float(sd_runs)
    except (TypeError, ValueError):
        return None
    if sd <= 0 or not math.isfinite(exp_margin):
        return None
    return 0.5 * (1.0 + math.erf((exp_margin / sd) / math.sqrt(2.0)))


# ---------------------------------------------------------------------------
# Read-only DB helpers (SELECT only; mode=ro when opened by path).
# ---------------------------------------------------------------------------
def _rows(conn, sql, params=()):
    conn.row_factory = sqlite3.Row
    return [dict(r) for r in conn.execute(sql, params)]


def _series_of(sport: str) -> list[str]:
    spec = SPORTS_COVERAGE.get(sport, {})
    return list(spec.get("match_series", [])) + list(spec.get("prop_series", []))


def coverage_counts(conn) -> dict:
    """Per-sport evidence counts from the merged registry, read-only.

    Counts are derived from stored rows by series prefix, because rows
    ingested before a series was categorized still read ``category='Other'``
    (golf/boxing/rugby at audit time). A series that does not exist returns
    zero rows, never wrong rows.
    """
    out: dict[str, dict] = {}
    for sport, spec in SPORTS_COVERAGE.items():
        series = _series_of(sport)
        markets = two_sided = oi_positive = 0
        for prefix in series:
            for row in _rows(conn, "SELECT yes_bid, yes_ask, open_interest FROM "
                                   "markets WHERE series_ticker LIKE ?",
                             (prefix + "%",)):
                markets += 1
                bid, ask = row["yes_bid"], row["yes_ask"]
                if bid is not None and ask is not None and 0.0 < float(bid) <= float(ask) < 1.0:
                    two_sided += 1
                if (row["open_interest"] or 0) > 0:
                    oi_positive += 1
        tied = 0
        for prefix in series:
            tied += conn.execute(
                "SELECT count(*) FROM signals s JOIN markets m ON m.ticker = s.ticker "
                "WHERE m.series_ticker LIKE ?", (prefix + "%",)).fetchone()[0]
        trades = 0
        for prefix in series:
            trades += conn.execute(
                "SELECT count(*) FROM trades t JOIN markets m ON m.ticker = t.ticker "
                "WHERE m.series_ticker LIKE ?", (prefix + "%",)).fetchone()[0]
        out[sport] = {
            "tier": spec.get("tier"), "structure": spec.get("structure"),
            "markets": markets, "two_sided": two_sided,
            "two_sided_rate": round(two_sided / markets, 4) if markets else None,
            "open_interest_positive": oi_positive,
            "signals": tied, "trades": trades,
        }
    return out


def _finding(level: str, code: str, detail: str, **extra) -> dict:
    out = {"level": level, "code": code, "detail": detail}
    out.update(extra)
    return out


def _team_suffix(ticker: str) -> str:
    return str(ticker).rsplit("-", 1)[-1]


def _winning_team(ticker: str, side: str, pair_tickers: list[str]) -> str | None:
    """Team whose win pays this (ticker, side) holder, binary pairs only."""
    if len(pair_tickers) != 2:
        return None
    if (side or "yes").lower() == "yes":
        return _team_suffix(ticker)
    others = [t for t in pair_tickers if t != ticker]
    return _team_suffix(others[0]) if others else None


def audit_trade_position_integrity(conn, *, now_ts: float | None = None) -> dict:
    """Read-only trades<->signal/position correlation audit.

    Complements ``sports_coverage.audit_open_positions`` (which clusters open
    trades per event); this one asks a different question of every trade row:

      * ORPHAN_TRADE (ERROR)   no ``signals`` row, or no ``markets`` row;
      * SIGNAL_MISMATCH (ERROR) the signal is not ``BET``, or the trade's
                               ticker/side differs from the signal's — the
                               owner directive "trades must correlate to a
                               position" caught at its origin;
      * UNCONFIRMED_EXCHANGE_ORDER (WARN) open exchange-sourced trade with no
                               ``kalshi_order_id``;
      * STALE_OPEN_TRADE (WARN)  ``close_time`` passed, row still open (the
                               exit/settlement path owes it a verified final,
                               never a back-fill);
      * HEDGE_PAIR (ERROR)     open exposure on BOTH outcomes of an event
                               (YES on A + YES on B). YES-A + NO-B is the same
                               team, i.e. DUPLICATE_EXPOSURE (WARN), not a
                               hedge;
      * BET_WITHOUT_TRADE (INFO) a BET signal with no trade (expected on a
                               geo-blocked/window-refused order attempt).

    Never places, cancels or offsets anything: SELECTs only.
    """
    now_ts = time.time() if now_ts is None else float(now_ts)
    findings: list[dict] = []
    trade_rows = _rows(
        conn,
        "SELECT t.id, t.signal_id, t.ticker, t.side, t.units, t.status, "
        "t.kalshi_order_id, t.source, t.strategy_id, t.placed_at, "
        "s.decision AS sig_decision, s.side AS sig_side, s.ticker AS sig_ticker, "
        "m.ticker AS market_ticker, m.event_ticker AS event_ticker, "
        "m.close_time AS close_time "
        "FROM trades t "
        "LEFT JOIN signals s ON s.id = t.signal_id "
        "LEFT JOIN markets m ON m.ticker = t.ticker")
    open_statuses = set(OPEN_TRADE_STATUSES)

    for t in trade_rows:
        missing = []
        if t["signal_id"] is None or t["sig_decision"] is None:
            missing.append("signal")
        if t["market_ticker"] is None:
            missing.append("market")
        if missing:
            findings.append(_finding(
                "ERROR", "ORPHAN_TRADE",
                f"trade {t['id']} ({t['ticker']}) has no correlating "
                f"{'/'.join(missing)} row",
                trade_id=t["id"], ticker=t["ticker"]))
            continue
        if (t["sig_decision"] != "BET" or t["sig_side"] != t["side"]
                or t["sig_ticker"] != t["ticker"]):
            findings.append(_finding(
                "ERROR", "SIGNAL_MISMATCH",
                f"trade {t['id']} ({t['ticker']} {t['side']}) does not "
                f"correlate to a BET signal with matching ticker+side "
                f"(signal {t['signal_id']}: decision={t['sig_decision']}, "
                f"side={t['sig_side']}, ticker={t['sig_ticker']})",
                trade_id=t["id"], signal_id=t["signal_id"],
                ticker=t["ticker"]))
        if (t["status"] in open_statuses and t["source"] == "kalshi_demo"
                and not t["kalshi_order_id"]):
            findings.append(_finding(
                "WARN", "UNCONFIRMED_EXCHANGE_ORDER",
                f"open trade {t['id']} ({t['ticker']}) has no "
                "kalshi_order_id; exchange fill unconfirmed",
                trade_id=t["id"], ticker=t["ticker"]))
        if t["status"] in open_statuses and t["close_time"]:
            try:
                close_epoch = time.mktime(
                    time.strptime(str(t["close_time"])[:19], "%Y-%m-%dT%H:%M:%S"))
            except (ValueError, TypeError):
                close_epoch = None
            if close_epoch is not None and close_epoch < now_ts:
                findings.append(_finding(
                    "WARN", "STALE_OPEN_TRADE",
                    f"open trade {t['id']} ({t['ticker']}) closed "
                    f"{t['close_time']} but is still '{t['status']}'; "
                    "exit/settlement path must resolve it (never back-fill)",
                    trade_id=t["id"], ticker=t["ticker"],
                    close_time=t["close_time"]))

    by_event: dict[str, list[dict]] = {}
    for t in trade_rows:
        if t["status"] in open_statuses and t["event_ticker"]:
            by_event.setdefault(t["event_ticker"], []).append(t)
    for event_ticker, legs in sorted(by_event.items()):
        if len(legs) < 2:
            continue
        tickers = [r["ticker"] for r in _rows(
            conn, "SELECT ticker FROM markets WHERE event_ticker=?",
            (event_ticker,))]
        if len(tickers) == 2:
            by_team: dict[str, list[dict]] = {}
            for leg in legs:
                team = _winning_team(leg["ticker"], leg["side"], tickers)
                if team:
                    by_team.setdefault(team, []).append(leg)
            if len(by_team) > 1:
                ids = [leg["id"] for leg in legs]
                findings.append(_finding(
                    "ERROR", "HEDGE_PAIR",
                    f"event {event_ticker} has open exposure on BOTH "
                    f"outcomes {sorted(by_team)} via trades {ids}; hedging "
                    "is out of policy (never add an offsetting order)",
                    trade_ids=ids, event_ticker=event_ticker))
            for team, team_legs in sorted(by_team.items()):
                if len(team_legs) > 1:
                    units = sum(float(l["units"] or 0) for l in team_legs)
                    findings.append(_finding(
                        "WARN", "DUPLICATE_EXPOSURE",
                        f"event {event_ticker}: {len(team_legs)} open trades "
                        f"back {team} (trades {[l['id'] for l in team_legs]}, "
                        f"{units:.2f} units) — same outcome stacked",
                        trade_ids=[l["id"] for l in team_legs],
                        event_ticker=event_ticker, units_total=units))
        else:
            findings.append(_finding(
                "WARN", "NONBINARY_EVENT_STACK",
                f"event {event_ticker} has {len(legs)} open trades "
                f"{[l['id'] for l in legs]} on a non-binary event",
                trade_ids=[l["id"] for l in legs],
                event_ticker=event_ticker))

    bet_orphans = _rows(
        conn,
        "SELECT s.id, s.ticker FROM signals s LEFT JOIN trades t "
        "ON t.signal_id = s.id WHERE s.decision = 'BET' AND t.id IS NULL "
        "ORDER BY s.id")
    if bet_orphans:
        findings.append(_finding(
            "INFO", "BET_WITHOUT_TRADE",
            f"{len(bet_orphans)} BET signal(s) have no correlating trade "
            "(expected on failed/geo-blocked order attempts; verify each "
            f"has a limitations_log entry): "
            f"{[(b['id'], b['ticker']) for b in bet_orphans[:20]]}",
            signal_ids=[b["id"] for b in bet_orphans]))

    counts: dict[str, int] = {}
    for f in findings:
        counts[f["level"]] = counts.get(f["level"], 0) + 1
    return {
        "trades_total": len(trade_rows),
        "open_trades": sum(1 for t in trade_rows if t["status"] in open_statuses),
        "finding_counts_by_level": counts,
        "findings": findings,
    }


def main(argv: list[str] | None = None) -> int:
    """Read-only CLI: the 8-sport evidence table + both position audits."""
    import argparse
    import json as _json
    import sys
    from pathlib import Path

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    path = Path(args.db)
    if not path.exists():
        print(f"missing db: {path}", file=sys.stderr)
        return 2
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        counts = coverage_counts(conn)
        integrity = audit_trade_position_integrity(conn)
        try:
            from .sports_coverage import audit_open_positions
            clustering = audit_open_positions(conn)
        except Exception as exc:  # noqa: BLE001 - audit must never crash
            clustering = {"error": str(exc)}
    finally:
        conn.close()
    if args.json:
        print(_json.dumps({"coverage": counts, "integrity": integrity,
                           "clustering": clustering}, indent=2))
        return 0
    print(f"# 8-sport evidence + position audit — {path}\n")
    print("| sport | tier | structure | markets | two-sided | signals | trades |")
    print("|---|---|---|---|---|---|---|")
    for sport, row in counts.items():
        rate = "n/a" if row["two_sided_rate"] is None else f"{row['two_sided_rate']:.1%}"
        print(f"| {sport} | {row['tier']} | {row['structure']} | {row['markets']} | "
              f"{rate} | {row['signals']} | {row['trades']} |")
    print("\n## Trades <-> signals correlation\n")
    print(f"- trades: {integrity['trades_total']}, open: {integrity['open_trades']}")
    print(f"- findings by level: {integrity['finding_counts_by_level']}")
    for f in integrity["findings"]:
        print(f"- [{f['level']}] {f['code']}: {f['detail']}")
    print("\n## Open-book clustering (sports_coverage.audit_open_positions)\n")
    if "error" in clustering:
        print(f"- audit unavailable: {clustering['error']}")
    else:
        print(f"- open trades: {clustering.get('open_trades')}, "
              f"events: {clustering.get('events_total')}, "
              f"hedges_found: {clustering.get('hedges_found')}")
        for c in clustering.get("conflicts", []):
            print(f"- [{c['kind']}] {c['event_ticker']}: trades {c['trade_ids']}")
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI
    raise SystemExit(main())

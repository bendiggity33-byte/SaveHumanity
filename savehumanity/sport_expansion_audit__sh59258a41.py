"""8-sport expansion audit: coverage + rules-aware trades<->positions
correlation + resolved-market calibration baseline (session sh59258a41).

Owner ask (2026-12-30): expand coverage to NHL, soccer, tennis, golf, MMA,
cricket, boxing, rugby; another agent may have placed trades this session
does not know about; every trade must have a correlating position; do NOT
hedge positions to reduce risk.

This is the complementary audit lane to the parallel coverage claims
(#376/#386/#387/#388, PRs #390/#391/#392/#394) and the #377 position guard.
It deliberately adds NO fifth registry/model clone and wires into NO order
path. It answers three questions over the tracked DB (opened read-only):

1. COVERAGE — per target sport: evidenced Kalshi series (rows present in
   the DB, never pattern-guessed tickers), stored-category counts,
   resolutions, games/team_stats/signals, and "Other-bucket leakage":
   rows whose stored category disagrees with categorize_series(series)
   (stale labels, or series this audit's config wave reclassifies).
2. CORRELATION — every trade must correlate to a BET signal with matching
   ticker+side (orphan / SIGNAL_NOT_BET / SIDE_FLIPPED / TICKER_MISMATCH),
   and open trades sharing one event are classified by PAYOFF SETS:
   binary YES-A == NO-B equivalence is applied ONLY to verified 2-leg
   events with no draw leg; 3-way events (soccer TIE leg) use mutually
   exclusive outcome sets {A, B, TIE}; anything else is UNKNOWN_DIRECTION
   (fail-closed for human review). This is the #389 point-4 gap: inferring
   NO-A == YES-B from two tickers alone is unsafe once draw-capable
   sports enter the slate. Findings are REVIEW_ONLY: this module emits
   NO offsetting/hedge order, ever (hedge_orders_emitted is always 0).
3. CALIBRATION BASELINE — for resolved markets in target sports, Brier /
   log-loss of the stored yes_mid against the outcome, with the usable
   pair count stated honestly (a baseline future per-sport models must
   beat; None when no usable pairs exist, never a guessed 0.5).

Pure reads only: no network, no credentials, no writes. The CLI opens the
DB via db.connect_readonly (mode=ro) and exits 1 when ERROR findings exist.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .category_models import brier, logloss
from .config import Config, categorize_series
from .db import OPEN_TRADE_STATUSES, connect_readonly

# ---------------------------------------------------------------------------
# Registry (evidenced series as of the 2026-12-30 audit on base 568d324;
# series patterns with zero DB rows are listed as pattern-only, never
# counted as coverage). Model families are research recommendations only —
# priors are VERIFY until fitted on verified finals.
# ---------------------------------------------------------------------------

DRAW_SUFFIXES = {"TIE", "DRAW"}

TARGET_SPORTS: dict[str, dict] = {
    "NHL": {
        "category": "NHL",
        # KXNHLGAME rows verified in DB (44 markets, 2 legs/event).
        "evidenced_series": ("KXNHLGAME",),
        "structure": "binary",  # OT resolves; no draw leg ingested
        "legs_per_event": 2,
        "model_family": "Normal goal-margin / independent-Poisson goals (VERIFY priors)",
        "espn_segment": "hockey/nhl (VERIFY live payload shape)",
    },
    "Soccer": {
        "category": "Soccer",
        # KXSERIECGAME verified (45 markets, 3 legs/event incl. -TIE);
        # KXBUNDESLIGAGAME/KXSERIEAGAME/KXSCOTTISHPREMGAME/KXEFLL2GAME/
        # KXUAEPLGAME/KXLIGAMXGAME/KXLALIGA2GAME rows also present under
        # already-mapped prefixes (counted via category + GAME series).
        "evidenced_series": ("KXSERIECGAME",),
        "structure": "three_way_draw",
        "legs_per_event": 3,
        "model_family": "Bivariate Poisson 1X2 + Dixon-Coles (VERIFY priors)",
        "espn_segment": "soccer/* per-league slugs (VERIFY each live)",
    },
    "Tennis": {
        "category": "Tennis",
        # KXITF* series verified (MATCH/WMATCH/SETWINNER/DOUBLES, 218 rows).
        "evidenced_series": ("KXITF",),
        "structure": "binary",
        "legs_per_event": 2,
        "model_family": "Elo pair, point->game->set->match (needs sourced ratings + title linker)",
        "espn_segment": None,  # surname codes; segment unverified here
    },
    "Golf": {
        "category": "Golf",
        "evidenced_series": ("KXPGATOUR",),  # 1 outright market verified
        "structure": "multi_field_outright",
        "legs_per_event": None,  # field of competitors, not a pair
        "model_family": "Field softmax / Monte Carlo outright (lone-player outright -> None by design)",
        "espn_segment": None,
    },
    "MMA": {
        "category": "MMA",
        "evidenced_series": (),  # 0 rows; no series/title evidence in DB
        "structure": "binary",
        "legs_per_event": 2,
        "model_family": "Elo/logistic pair (needs a sourced fighter-ratings feed first)",
        "espn_segment": None,
    },
    "Cricket": {
        "category": "Cricket",
        # KXT20MATCH/KXODIMATCH/KXWT20* verified; KXWODIMATCH in Other.
        "evidenced_series": ("KXT20MATCH", "KXODIMATCH", "KXWT20", "KXWODIMATCH"),
        "structure": "binary",
        "legs_per_event": 2,
        "model_family": "Runs-margin Normal by format (T20/ODI sd VERIFY; tie/super-over rules VERIFY)",
        "espn_segment": None,  # event tickers embed start times; parser cannot split yet
    },
    "Boxing": {
        "category": "Boxing",
        "evidenced_series": ("KXBOXING",),  # 8 markets (4 bouts x 2 legs)
        "structure": "binary",  # draw outcome settles both YES legs NO (VERIFY rules text)
        "legs_per_event": 2,
        "model_family": "Elo/logistic pair (needs sourced boxer ratings)",
        "espn_segment": None,
    },
    "Rugby": {
        "category": "Rugby",
        "evidenced_series": ("KXPREMMATCH",),  # 4 markets, Premiership titles verified
        "structure": "binary",
        "legs_per_event": 2,
        "model_family": "Points-margin Normal (sd VERIFY; union draw rare but possible)",
        "espn_segment": None,  # ESPN rugby segment deliberately not guessed
    },
}

# Series prefixes whose events are draw-capable even when only two legs are
# ingested locally: binary complement equivalence must NOT be inferred.
DRAW_CAPABLE_SERIES = ("KXSERIECGAME",)


def sport_registry() -> dict[str, dict]:
    """Copy of the 8-sport evidenced registry (callers may not mutate)."""
    return {k: dict(v) for k, v in TARGET_SPORTS.items()}


def _count(conn, sql: str, params: tuple = ()) -> int:
    row = conn.execute(sql, params).fetchone()
    return int(row[0]) if row else 0


def _series_like(series: str) -> str:
    return series + "%"


def coverage_audit(conn, cfg: Config | None = None) -> dict:
    """Read-only per-sport coverage over markets/resolutions/games/
    team_stats/signals, plus stored-vs-categorized leakage rows.

    "Markets" for a sport = stored category match UNION evidenced-series
    pattern match (so Other-bucket rows of a target series are counted in
    the sport they belong to, and leakage is reported separately).
    """
    cfg = cfg or Config()
    out: dict[str, dict] = {"sports": {}, "leakage": [], "research_only": True,
                            "note": "Ingest labels are not model inputs; PROVENANCE gate unchanged."}
    for sport, spec in TARGET_SPORTS.items():
        cat = spec["category"]
        by_cat = _count(conn, "SELECT COUNT(*) FROM markets WHERE category=?", (cat,))
        series_rows: dict[str, int] = {}
        union_tickers: set[str] = set()
        for s in spec["evidenced_series"]:
            rows = conn.execute(
                "SELECT ticker, series_ticker FROM markets WHERE series_ticker LIKE ?",
                (_series_like(s),)).fetchall()
            for r in rows:
                series_rows[r["series_ticker"]] = series_rows.get(r["series_ticker"], 0) + 1
                union_tickers.add(r["ticker"])
        if by_cat:
            for r in conn.execute("SELECT ticker FROM markets WHERE category=?", (cat,)):
                union_tickers.add(r[0])
        resolutions = _count(
            conn, "SELECT COUNT(*) FROM market_resolutions WHERE category=?", (cat,))
        res_series = 0
        for s in spec["evidenced_series"]:
            res_series += _count(
                conn,
                "SELECT COUNT(*) FROM market_resolutions WHERE series_ticker LIKE ?",
                (_series_like(s),))
        games = _count(conn, "SELECT COUNT(*) FROM games WHERE league=?", (sport,))
        team_stats = _count(
            conn, "SELECT COUNT(*) FROM team_stats WHERE league=?", (sport,))
        signals = _count(
            conn,
            "SELECT COUNT(*) FROM signals s JOIN games g ON g.game_id=s.game_id "
            "WHERE g.league=?", (sport,))
        markets = len(union_tickers)
        if markets == 0 and res_series == 0:
            status = "NO_EVIDENCED_MARKETS"
        elif games == 0 and team_stats == 0:
            status = "MARKETS_ONLY_NO_MODEL_INPUTS"
        elif games == 0 or team_stats == 0:
            status = "PARTIAL_MODEL_INPUTS"
        else:
            status = "MODEL_INPUTS_PRESENT"
        out["sports"][sport] = {
            "category": cat, "structure": spec["structure"],
            "legs_per_event": spec["legs_per_event"],
            "model_family": spec["model_family"],
            "espn_segment": spec["espn_segment"],
            "markets": markets, "markets_by_stored_category": by_cat,
            "evidenced_series_rows": series_rows,
            "resolutions_by_category": resolutions,
            "resolutions_by_evidenced_series": res_series,
            "games": games, "team_stats": team_stats, "signals": signals,
            "status": status,
        }
    # Other-bucket leakage: stored category != categorize_series(series),
    # restricted to series that categorize into a target sport (rows this
    # wave of mappings reclassifies on next re-ingest) — reported, never
    # rewritten here (DB is read-only; rows self-heal on re-ingest).
    targets = {spec["category"]: sport for sport, spec in TARGET_SPORTS.items()}
    seen_series: set[str] = set()
    for r in conn.execute(
            "SELECT series_ticker, category, COUNT(*) n FROM markets "
            "WHERE series_ticker IS NOT NULL GROUP BY series_ticker, category"):
        series, stored = r["series_ticker"], r["category"]
        if series in seen_series:
            continue
        seen_series.add(series)
        categorized = categorize_series(series, cfg)
        if categorized in targets and categorized != stored:
            out["leakage"].append({
                "series": series, "stored_category": stored,
                "categorized_as": categorized, "sport": targets[categorized],
                "rows": int(r["n"]),
                "action": "reclassifies on next re-ingest; DB rows not rewritten by audit",
            })
    out["leakage"].sort(key=lambda d: (-d["rows"], d["series"]))
    return out


# ---------------------------------------------------------------------------
# Payoff-set classification (rules-aware)
# ---------------------------------------------------------------------------

def leg_suffix(ticker: str) -> str:
    return str(ticker).rsplit("-", 1)[-1].upper()


def payoff_set(ticker: str, side: str, event_tickers: list[str],
               *, draw_capable: bool = False) -> frozenset[str] | None:
    """Outcomes under which holding (ticker, side) pays, as outcome labels.

    Binary verified pair (exactly 2 legs, no TIE/DRAW leg, series not
    draw-capable): YES-A={A}, NO-A={B}.
    Three-way draw event (a TIE/DRAW leg present, exactly 3 legs):
    YES-A={A}, NO-A={B,TIE}, YES-TIE={TIE}, NO-TIE={A,B}.
    Anything else (1 leg ingested locally, >3 legs, props ladders, or a
    draw-capable series without its draw leg): None = UNKNOWN_DIRECTION.
    Never guesses an equivalence the event structure does not prove.
    """
    side = (side or "").lower()
    if side not in ("yes", "no"):
        return None
    legs = [leg_suffix(t) for t in event_tickers]
    distinct = set(legs)
    mine = leg_suffix(ticker)
    if mine not in distinct:
        return None
    has_draw = bool(distinct & DRAW_SUFFIXES)
    if has_draw:
        if len(distinct) != 3:
            return None
        others = [x for x in distinct if x != mine]
        if side == "yes":
            return frozenset({mine})
        return frozenset(others)
    if draw_capable:
        return None  # draw leg may exist but is not ingested: cannot prove equivalence
    if len(distinct) != 2:
        return None
    other = next(x for x in distinct if x != mine)
    return frozenset({mine}) if side == "yes" else frozenset({other})


def _finding(level: str, code: str, detail: str, **extra) -> dict:
    out = {"level": level, "code": code, "detail": detail}
    out.update(extra)
    return out


def _event_key(conn, ticker: str, market_row) -> str:
    if market_row is not None:
        try:
            et = market_row["event_ticker"]
        except Exception:  # tuple rows in some test doubles
            et = market_row[1]
        if et:
            return str(et)
    return str(ticker).rsplit("-", 1)[0]


def position_audit(conn) -> dict:
    """Read-only trades<->signals<->positions correlation audit.

    ERROR: orphan trade (missing signal/market), open trade not correlatable
    to a BET signal (decision != BET, ticker mismatch, or side flipped),
    verified opposing payoff exposure on one event (REVIEW_ONLY — flag for
    human disposition; never auto-hedged).
    WARN: closed REJECT-linked trades, missing exchange order id on open
    trades, same-direction duplicate exposure, partial payoff overlap,
    UNKNOWN_DIRECTION events (structure unproven locally).
    INFO: BET signals with no trade (safe direction: exchange rejected the
    order, cf. limitations_log).
    """
    findings: list[dict] = []
    markets = {r["ticker"]: r for r in conn.execute("SELECT * FROM markets")}
    signals = {r["id"]: r for r in conn.execute("SELECT * FROM signals")}
    trades = [dict(r) for r in conn.execute("SELECT * FROM trades ORDER BY id")]

    def is_open(t: dict) -> bool:
        return t.get("status") in OPEN_TRADE_STATUSES

    for t in trades:
        tid, sid = t.get("id"), t.get("signal_id")
        sig = signals.get(sid)
        if sig is None:
            findings.append(_finding(
                "ERROR", "ORPHAN_TRADE_NO_SIGNAL",
                f"trade {tid} has no signal row (signal_id={sid})", trade_id=tid))
            continue
        if t.get("ticker") not in markets:
            findings.append(_finding(
                "WARN", "TRADE_MARKET_NOT_INGESTED",
                f"trade {tid} ticker {t.get('ticker')} not in markets table",
                trade_id=tid))
        level = "ERROR" if is_open(t) else "WARN"
        if sig["decision"] != "BET":
            findings.append(_finding(
                level, "SIGNAL_NOT_BET",
                f"trade {tid} ({t.get('status')}) correlates to signal {sid} "
                f"with decision={sig['decision']!r}, not BET", trade_id=tid))
        if sig["ticker"] != t.get("ticker"):
            findings.append(_finding(
                level, "TICKER_MISMATCH",
                f"trade {tid} ticker {t.get('ticker')} != signal {sid} ticker {sig['ticker']}",
                trade_id=tid))
        if (sig["side"] or "").lower() != (t.get("side") or "").lower():
            findings.append(_finding(
                level, "SIDE_FLIPPED",
                f"trade {tid} side {t.get('side')!r} flips signal {sid} side {sig['side']!r}",
                trade_id=tid))
        if is_open(t) and not (t.get("kalshi_order_id") or ""):
            findings.append(_finding(
                "WARN", "MISSING_ORDER_ID",
                f"open trade {tid} has no kalshi_order_id; exchange correlation unprovable locally",
                trade_id=tid))

    # Event-level exposure over OPEN trades, classified by payoff sets.
    by_event: dict[str, list[dict]] = {}
    for t in trades:
        if not is_open(t):
            continue
        by_event.setdefault(_event_key(conn, t["ticker"], markets.get(t["ticker"])), []).append(t)
    for event_ticker, ev_trades in sorted(by_event.items()):
        if len(ev_trades) < 2:
            continue
        event_markets = [r["ticker"] for r in markets.values()
                         if _event_key(conn, r["ticker"], r) == event_ticker]
        series = ""
        for tk in event_markets:
            series = markets[tk]["series_ticker"] or ""
            break
        draw_capable = any(series.startswith(p) for p in DRAW_CAPABLE_SERIES)
        ids = [t["id"] for t in ev_trades]
        sets = {t["id"]: payoff_set(t["ticker"], t.get("side") or "",
                                    event_markets, draw_capable=draw_capable)
                for t in ev_trades}
        if any(v is None for v in sets.values()):
            findings.append(_finding(
                "WARN", "UNKNOWN_DIRECTION",
                f"event {event_ticker} trades {ids}: event structure unproven "
                f"({len(event_markets)} leg(s) ingested); direction NOT inferred — human review",
                trade_ids=ids, event_ticker=event_ticker))
            continue
        # Pairwise payoff relations.
        for i in range(len(ev_trades)):
            for j in range(i + 1, len(ev_trades)):
                a, b = sets[ev_trades[i]["id"]], sets[ev_trades[j]["id"]]
                pair_ids = [ev_trades[i]["id"], ev_trades[j]["id"]]
                if a == b:
                    findings.append(_finding(
                        "WARN", "DUPLICATE_EXPOSURE",
                        f"event {event_ticker}: trades {pair_ids} back the same "
                        f"outcome(s) {sorted(a)} (stacked exposure, e.g. YES-A + NO-B)",
                        trade_ids=pair_ids, event_ticker=event_ticker))
                elif a.isdisjoint(b):
                    findings.append(_finding(
                        "ERROR", "OPPOSING_EXPOSURE_REVIEW_ONLY",
                        f"event {event_ticker}: trades {pair_ids} back disjoint "
                        f"outcomes {sorted(a)} vs {sorted(b)} — opposing exposure. "
                        f"Flagged for human disposition ONLY; no hedge/offset order emitted.",
                        trade_ids=pair_ids, event_ticker=event_ticker))
                elif not (a <= b or b <= a):
                    findings.append(_finding(
                        "WARN", "PARTIAL_OVERLAP",
                        f"event {event_ticker}: trades {pair_ids} partially overlap "
                        f"{sorted(a)} vs {sorted(b)} — review",
                        trade_ids=pair_ids, event_ticker=event_ticker))
                # Strict subset (e.g. YES-TIE {TIE} inside NO-A {B,TIE}) is a
                # legitimate smaller bet on a subset outcome: no finding.

    traded_signal_ids = {t.get("signal_id") for t in trades}
    bet_no_trade = [s["id"] for s in signals.values()
                    if s["decision"] == "BET" and s["id"] not in traded_signal_ids]
    if bet_no_trade:
        findings.append(_finding(
            "INFO", "BET_SIGNAL_WITHOUT_TRADE",
            f"{len(bet_no_trade)} BET signal(s) have no trade (exchange failure "
            f"is the safe direction; see limitations_log): {bet_no_trade[:10]}",
            signal_ids=bet_no_trade[:10]))

    summary = {
        "trades_total": len(trades),
        "trades_open": sum(1 for t in trades if is_open(t)),
        "orphan_trades": sum(1 for f in findings if f["code"] == "ORPHAN_TRADE_NO_SIGNAL"),
        "signal_not_bet_open": sum(1 for f in findings
                                   if f["code"] == "SIGNAL_NOT_BET" and f["level"] == "ERROR"),
        "signal_not_bet_closed": sum(1 for f in findings
                                     if f["code"] == "SIGNAL_NOT_BET" and f["level"] == "WARN"),
        "side_flipped": sum(1 for f in findings if f["code"] == "SIDE_FLIPPED"),
        "opposing_exposure_events": len({f.get("event_ticker") for f in findings
                                         if f["code"] == "OPPOSING_EXPOSURE_REVIEW_ONLY"}),
        "duplicate_exposure_pairs": sum(1 for f in findings if f["code"] == "DUPLICATE_EXPOSURE"),
        "unknown_direction_events": sum(1 for f in findings if f["code"] == "UNKNOWN_DIRECTION"),
        "errors": sum(1 for f in findings if f["level"] == "ERROR"),
        "warnings": sum(1 for f in findings if f["level"] == "WARN"),
        # Hard policy counters: this audit can never hedge or place orders.
        "hedge_orders_emitted": 0,
        "orders_placed": 0,
        "orders_cancelled": 0,
    }
    return {"findings": findings, "summary": summary}


def calibration_audit(conn) -> dict:
    """Brier/log-loss of stored yes_mid vs outcome for resolved markets in
    target-sport categories. Reports usable-pair counts honestly; metrics
    are None (not 0.5-flavoured guesses) when no pair has a stored mid."""
    out: dict[str, dict] = {}
    cats = [spec["category"] for spec in TARGET_SPORTS.values()]
    for cat in cats:
        rows = conn.execute(
            "SELECT r.result, m.yes_mid FROM market_resolutions r "
            "LEFT JOIN markets m ON m.ticker=r.ticker WHERE r.category=?",
            (cat,)).fetchall()
        pairs: list[tuple[float, int]] = []
        usable = 0
        for result, mid in rows:
            res = (result or "").lower()
            if res not in ("yes", "no") or mid is None:
                continue
            usable += 1
            pairs.append((float(mid), 1 if res == "yes" else 0))
        out[cat] = {
            "resolutions": len(rows),
            "usable_pairs": usable,
            "brier": brier(pairs) if usable else None,
            "logloss": logloss(pairs) if usable else None,
            "note": ("stored snapshot mid vs outcome; baseline only — "
                     "snapshot timing vs close unverified" if usable else
                     "no resolved market carries a stored yes_mid; baseline unavailable"),
        }
    return out


def full_audit(db_path: str | Path) -> dict:
    conn = connect_readonly(db_path)
    try:
        return {
            "db": str(db_path),
            "coverage": coverage_audit(conn),
            "positions": position_audit(conn),
            "calibration": calibration_audit(conn),
        }
    finally:
        conn.close()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--json", action="store_true", help="print JSON only")
    args = ap.parse_args(argv)
    report = full_audit(args.db)
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True, default=str))
    else:
        cov = report["coverage"]
        print("== 8-sport coverage (research-only) ==")
        for sport, s in cov["sports"].items():
            print(f"{sport:8s} markets={s['markets']:6d} resolutions={s['resolutions_by_category']:4d} "
                  f"games={s['games']} team_stats={s['team_stats']} status={s['status']}")
        print(f"leakage rows (stored != categorized): {len(cov['leakage'])} series")
        for row in cov["leakage"]:
            print(f"  {row['series']}: stored={row['stored_category']} "
                  f"-> categorized={row['categorized_as']} ({row['rows']} rows)")
        pos = report["positions"]
        print("== trades<->positions ==")
        print(json.dumps(pos["summary"], indent=2, sort_keys=True))
        for f in pos["findings"]:
            if f["level"] in ("ERROR", "WARN"):
                print(f"[{f['level']}] {f['code']}: {f['detail']}")
        print("== calibration baseline (stored yes_mid) ==")
        for cat, c in report["calibration"].items():
            print(f"{cat:14s} resolutions={c['resolutions']:4d} usable={c['usable_pairs']:4d} "
                  f"brier={c['brier']} logloss={c['logloss']}")
    return 1 if report["positions"]["summary"]["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())

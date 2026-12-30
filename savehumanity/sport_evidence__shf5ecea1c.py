"""Current-DB evidence audit for the 8-sport expansion (session
shf5ecea1c, claim #403 — complements #376/#385/#386/#387, PRs #390-#394).

Purpose: state, from the tracked DB itself (read-only), what coverage
actually EXISTS today for NHL / soccer / tennis / golf / MMA / cricket /
boxing / rugby — per game/match series: stored markets, distinct events,
legs-per-event distribution, ``-TIE`` legs, resolutions, signals, trades,
stored category vs ``config.categorize_series``, and the derived outcome
structure. Counts are computed at audit time; nothing is hardcoded.

Evidence standard (unchanged from config.py waves): a series enters the
overlay below only when its tickers/titles were verified in the stored
demo DB (audit @ main 568d324, 2026-12-30) or its stored category already
asserts the sport. Props series (KXNHLGOAL, KXEPLTOTAL, …) are excluded —
they are categorized already and are not game/match markets. MMA is
registered with an EMPTY series tuple on purpose: KXUFC/KXMMA searches
return zero rows, so MMA coverage today is ``NO_EVIDENCED_MARKETS``, not
a guessed ticker. Golf is ``SINGLE_LEG_AS_STORED``: KXPGATOUR has one
stored leg of a field outright, which must never be treated as binary.

The overlay deliberately lives in this module, NOT in config.py: five
open PRs (#390-#394) already carry near-identical config/collectors/
estimators hunks and claim #376/#388 own those files, so editing them
here would only add a sixth merge conflict. The integrator folds the
``EVIDENCED_PREFIX_OVERLAY`` table (exact prefixes in the session report)
into config.py's next wave — ``categorize_series`` longest-prefix-first
matching already guards the known traps (KXGOLD stays Commodities,
KXQUICKSETTLE stays Other).

Read-only: SELECTs only, opened via ``db.connect_readonly`` by the CLI.
No network, no credentials, no writes, no orders.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
from collections import Counter

# sport -> (expected config category label, evidenced game/match series)
EVIDENCED_SERIES_OVERLAY: dict[str, tuple[str, tuple[str, ...]]] = {
    "NHL": ("NHL", ("KXNHLGAME",)),
    "Soccer": ("Soccer", (
        "KXBUNDESLIGAGAME", "KXSERIEAGAME", "KXSERIECGAME", "KXLALIGAGAME",
        "KXLALIGA2GAME", "KXSCOTTISHPREMGAME", "KXUAEPLGAME", "KXLIGAMXGAME",
        "KXEFLL1GAME", "KXEFLL2GAME", "KXISRPLGAME", "KXSAUDIPLGAME",
        "KXTHAIL1GAME", "KXALEAGUEGAME", "KXLIGAPORTUGALGAME",
        "KXBOTOLAGAME", "KXISRNLGAME",
    )),
    "Tennis": ("Tennis", ("KXITFMATCH", "KXITFWMATCH", "KXSIXKINGSMATCH")),
    "Golf": ("Golf", ("KXPGATOUR",)),
    # Searched 2026-12-30: zero KXUFC/KXMMA series rows, zero UFC-title rows
    # attributable to a game series. Empty on purpose (see docstring).
    "MMA": ("MMA", ()),
    "Cricket": ("Cricket", (
        "KXT20MATCH", "KXODIMATCH", "KXWT20MATCH", "KXWODIMATCH")),
    "Boxing": ("Boxing", ("KXBOXING",)),
    "Rugby": ("Rugby", ("KXPREMMATCH",)),
}

TARGET_SPORTS: tuple[str, ...] = (
    "NHL", "Soccer", "Tennis", "Golf", "MMA", "Cricket", "Boxing", "Rugby")

# games.league labels that would count as sourced results for a sport.
# (Today: only the legacy five leagues exist in games — zeros are honest.)
_GAMES_LEAGUE_ALIASES = {
    "NHL": ("NHL",),
    "Soccer": ("Soccer",),
    "Tennis": ("Tennis",),
    "Golf": ("Golf",),
    "MMA": ("MMA",),
    "Cricket": ("Cricket",),
    "Boxing": ("Boxing",),
    "Rugby": ("Rugby", "Premiership Rugby"),
}


def _series_stats(conn, series: str) -> dict:
    row = conn.execute(
        "SELECT COUNT(*) n, COUNT(DISTINCT event_ticker) events FROM markets "
        "WHERE series_ticker = ?", (series,)).fetchone()
    legs_dist = Counter(
        r[0] for r in conn.execute(
            "SELECT COUNT(*) FROM markets WHERE series_ticker = ? "
            "GROUP BY event_ticker", (series,)))
    tie_legs = conn.execute(
        "SELECT COUNT(*) FROM markets WHERE series_ticker = ? "
        "AND substr(ticker, -4) = '-TIE'", (series,)).fetchone()[0]
    stored = Counter(
        r[0] for r in conn.execute(
            "SELECT category FROM markets WHERE series_ticker = ?", (series,)))
    sample = conn.execute(
        "SELECT ticker FROM markets WHERE series_ticker = ? LIMIT 1",
        (series,)).fetchone()
    resolutions = conn.execute(
        "SELECT COUNT(*) FROM market_resolutions WHERE series_ticker = ?",
        (series,)).fetchone()[0]
    signals = conn.execute(
        "SELECT COUNT(*) FROM signals WHERE substr(ticker, 1, ?) = ?",
        (len(series), series)).fetchone()[0]
    trades = conn.execute(
        "SELECT COUNT(*) FROM trades WHERE substr(ticker, 1, ?) = ?",
        (len(series), series)).fetchone()[0]
    return {
        "series": series,
        "markets": row[0],
        "events": row[1],
        "legs_per_event": {str(k): legs_dist[k] for k in sorted(legs_dist)},
        "tie_legs": tie_legs,
        "stored_categories": dict(stored),
        "sample_ticker": sample[0] if sample else None,
        "resolutions": resolutions,
        "signals": signals,
        "trades": trades,
    }


def _derived_structure(stats: dict) -> str:
    dist = {int(k): v for k, v in stats["legs_per_event"].items()}
    if not dist:
        return "NO_STORED_MARKETS"
    modal = max(dist, key=lambda k: dist[k])
    if modal == 1 and stats["markets"] == stats["events"]:
        return "SINGLE_LEG_AS_STORED_UNKNOWN"
    if modal == 2:
        return "BINARY_PAIR_AS_STORED"
    if modal == 3 and stats["tie_legs"] > 0:
        return "THREE_WAY_WITH_TIE_LEG"
    if modal >= 4:
        return "FIELD_MULTI_AS_STORED"
    return f"OTHER_MODAL_LEGS_{modal}"


def audit_sport_evidence(conn: sqlite3.Connection) -> dict:
    """Per-sport coverage evidence from the stored DB (SELECT-only).

    ``miscategorized_series`` lists series whose stored ``markets.category``
    differs from the sport's expected label — rows self-heal on re-ingest
    once the prefix reaches config.py, but until then slate/report code
    reading stored categories miscounts them (e.g. KXPGATOUR as Other).
    """
    from .config import Config, categorize_series
    cfg = Config()
    sports = {}
    for sport in TARGET_SPORTS:
        label, series_list = EVIDENCED_SERIES_OVERLAY[sport]
        per_series = []
        for series in series_list:
            stats = _series_stats(conn, series)
            stats["structure"] = _derived_structure(stats)
            stats["config_category"] = (
                categorize_series(stats["sample_ticker"], cfg)
                if stats["sample_ticker"] else None)
            stats["miscategorized"] = bool(
                stats["markets"] and label not in stats["stored_categories"])
            per_series.append(stats)
        total_markets = sum(s["markets"] for s in per_series)
        total_events = sum(s["events"] for s in per_series)
        aliases = _GAMES_LEAGUE_ALIASES.get(sport, ())
        games = 0
        if aliases:
            marks = ",".join("?" * len(aliases))
            games = conn.execute(
                f"SELECT COUNT(*) FROM games WHERE league IN ({marks})",
                aliases).fetchone()[0]
        if total_markets == 0:
            status = "NO_EVIDENCED_MARKETS"
        elif all(s["structure"] == "SINGLE_LEG_AS_STORED_UNKNOWN"
                 for s in per_series if s["markets"]):
            status = "PARTIAL_SINGLE_LEG_AS_STORED"
        else:
            status = "EVIDENCED"
        sports[sport] = {
            "expected_category": label,
            "status": status,
            "series": per_series,
            "totals": {
                "markets": total_markets,
                "events": total_events,
                "resolutions": sum(s["resolutions"] for s in per_series),
                "signals": sum(s["signals"] for s in per_series),
                "trades": sum(s["trades"] for s in per_series),
                "games_rows": games,
                "miscategorized_series": [
                    s["series"] for s in per_series if s["miscategorized"]],
                "config_mapped_to_other_now": [
                    s["series"] for s in per_series
                    if s["markets"] and s["config_category"] == "Other"],
            },
        }
    return {
        "sports": sports,
        "summary": {
            sport: {"status": s["status"], **s["totals"]} for sport, s in sports.items()
        },
        "unevidenced_sports": [sp for sp, s in sports.items()
                               if s["status"] == "NO_EVIDENCED_MARKETS"],
        "orders_placed": 0,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--expect-all-evidenced", action="store_true",
                    help="exit 1 if any target sport has NO_EVIDENCED_MARKETS")
    ap.add_argument("--out", default=None, help="also write JSON report here")
    args = ap.parse_args(argv)
    from .db import connect_readonly
    conn = connect_readonly(args.db)
    try:
        report = audit_sport_evidence(conn)
    finally:
        conn.close()
    text = json.dumps(report, indent=2, sort_keys=True, default=str)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    print(json.dumps(report["summary"], indent=2, sort_keys=True))
    return 1 if (args.expect_all_evidenced and report["unevidenced_sports"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())

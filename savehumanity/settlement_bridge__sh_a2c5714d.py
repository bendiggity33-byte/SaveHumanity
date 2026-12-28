"""Finals-feed -> canonical-games settlement bridge (session sh_a2c5714d, #262).

ROOT CAUSE THIS MODULE FIXES
----------------------------
The canonical settler (``settlement.settle_ready_trades``) settles a trade
only when its linked canonical ``games`` row is ``status='final' AND
verified=1``. Canonical games are keyed by Kalshi-derived ids
(``MK-KXNBAGAME-26DEC26CHAATL``) sourced from ``kalshi_demo_event_ticker``,
and no canonical ingest ever marks them final/verified (stats.nba.com /
cdn.nba.com are unreachable from GitHub Actions egress; see prior probe
L18 in LIMITATIONS). Meanwhile ``data/finals/official_finals_feed.csv``
written by the parallel ``src/`` tree carries 74 ESPN finals with
``verified_official_final=true`` and quarter scores under disjoint ESPN
game ids (``401909097`` ...). The two id spaces never join, so the
canonical settler can NEVER fire for a real Kalshi-linked trade:
at audit time the canonical DB held 8 ``resting`` trades, 0 settlements,
0 verified finals.

BRIDGE RULES (conservative, fail-closed)
----------------------------------------
* A feed row is usable only if ``verified_official_final`` is true AND
  every period-score list sums exactly to the reported final (the same
  consistency ``settlement.verify_final_consistency`` demands, extended
  to any number of periods so overtime rows still verify).
* Matching is by (normalized team pair, date within +/-1 day). The +/-1
  day tolerance exists because the feed timestamps tips in UTC while
  canonical Kalshi dates are US game dates (a 19:30 ET tip is next-day
  UTC). A match must be UNIQUE: zero candidates -> ``awaiting_final``,
  more than one -> ``ambiguous`` (refused, never guessed).
* League must be compatible under LEAGUE_COMPAT (feed -> canonical).
* Default mode is DRY-RUN: it reports would-be outcomes/PnL computed with
  the canonical ``settlement._side_won`` logic and mutates nothing.
* ``apply_bridge`` (explicit opt-in, explicit target DB) upserts the
  verified final onto the canonical game row (canonical game_id kept;
  feed provenance recorded in ``source``), then delegates to the
  canonical ``settle_ready_trades`` so settlement rows, ledger entries
  and PnL follow the one governed code path. Idempotent: already-final
  verified games are skipped.

This module never writes the canonical DB unless ``apply_bridge`` is
called with that path by an operator/integration agent.
"""
from __future__ import annotations

import argparse
import csv
import datetime as _dt
import json
import re
import sqlite3
from pathlib import Path

# feed league -> acceptable canonical games.league values
LEAGUE_COMPAT: dict[str, set[str]] = {
    "NBA": {"NBA"},
    "NFL": {"NFL"},
    "NCAAF": {"NCAA Football", "NCAA-FB"},
    "NCAAM": {"NCAA Men's Basketball", "NCAA-MB", "NCAAM"},
    "NCAAW": {"NCAA Women's Basketball", "NCAA-WB", "NCAAW"},
}

_TRUE_VALUES = {"true", "1", "yes", "y", "t"}


def normalize_team(name: str) -> str:
    """Canonical team-name key: lowercase, punctuation-free, LA folded."""
    s = re.sub(r"[^a-z0-9 ]+", " ", str(name or "").lower())
    s = re.sub(r"\s+", " ", s).strip()
    if s.startswith("la "):
        s = "los angeles " + s[3:]
    return s


def _parse_periods(raw: str) -> list[int]:
    return [int(x) for x in str(raw or "").split("|") if str(x).strip() != ""]


def _feed_date(iso: str) -> _dt.date | None:
    try:
        return _dt.date.fromisoformat(str(iso)[:10])
    except ValueError:
        return None


def parse_finals_csv(path: str | Path) -> dict:
    """Parse + verify the ESPN finals feed. Returns valid rows + rejections."""
    path = Path(path)
    valid: list[dict] = []
    rejected: list[dict] = []
    with path.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            gid = (row.get("game_id") or "").strip()
            tag = gid or "<no-game_id>"
            if str(row.get("verified_official_final") or "").strip().lower() not in _TRUE_VALUES:
                rejected.append({"game_id": tag, "reason": "verified_official_final is not true"})
                continue
            try:
                home_score = int(row["home_score"])
                away_score = int(row["away_score"])
                home_q = _parse_periods(row.get("home_period_scores", ""))
                away_q = _parse_periods(row.get("away_period_scores", ""))
            except (KeyError, TypeError, ValueError):
                rejected.append({"game_id": tag, "reason": "unparseable scores/periods"})
                continue
            if not home_q or not away_q:
                rejected.append({"game_id": tag, "reason": "missing period scores"})
                continue
            if sum(home_q) != home_score or sum(away_q) != away_score:
                rejected.append({"game_id": tag,
                                 "reason": f"quarter sum mismatch home {sum(home_q)}!={home_score} "
                                           f"away {sum(away_q)}!={away_score}"})
                continue
            fdate = _feed_date(row.get("date", ""))
            if fdate is None:
                rejected.append({"game_id": tag, "reason": "unparseable feed date"})
                continue
            valid.append({
                "feed_game_id": gid,
                "league": (row.get("league") or "").strip(),
                "date_utc": fdate.isoformat(),
                "tip_iso": (row.get("date") or "").strip(),
                "home_team": (row.get("home_team") or "").strip(),
                "away_team": (row.get("away_team") or "").strip(),
                "home_abbr": (row.get("home_abbr") or "").strip(),
                "away_abbr": (row.get("away_abbr") or "").strip(),
                "home_score": home_score,
                "away_score": away_score,
                "home_periods": home_q,
                "away_periods": away_q,
                "venue": (row.get("venue") or "").strip(),
                "source": (row.get("source") or "").strip(),
            })
    return {"valid": valid, "rejected": rejected, "path": str(path)}


def _canon_date(game: dict) -> _dt.date | None:
    try:
        return _dt.date.fromisoformat(str(game["date"])[:10])
    except (KeyError, ValueError):
        return None


def match_final(game: dict, finals: list[dict]) -> dict:
    """Match one canonical game to feed finals. Fail-closed on ambiguity."""
    pair = frozenset({normalize_team(game["home_team"]), normalize_team(game["away_team"])})
    cdate = _canon_date(game)
    if cdate is None:
        return {"status": "unmatchable", "reason": "canonical game has no parseable date"}
    cands = []
    for f in finals:
        fpair = frozenset({normalize_team(f["home_team"]), normalize_team(f["away_team"])})
        if fpair != pair:
            continue
        compat = LEAGUE_COMPAT.get(f["league"].upper())
        if compat is not None and game.get("league") and game["league"] not in compat:
            continue
        fdate = _dt.date.fromisoformat(f["date_utc"])
        delta = (fdate - cdate).days
        if abs(delta) <= 1:
            cands.append({**f, "date_delta_days": delta})
    if len(cands) == 1:
        return {"status": "matched", "final": cands[0]}
    if len(cands) > 1:
        return {"status": "ambiguous",
                "reason": f"{len(cands)} feed finals match pair+date window; refusing to guess",
                "candidates": [c["feed_game_id"] for c in cands]}
    return {"status": "awaiting_final",
            "reason": "no verified feed final for this pair within +/-1 day"}


def _game_dict_for_side_won(game: dict, final: dict) -> dict:
    return {
        "game_id": game["game_id"],
        "home_team": game["home_team"],
        "away_team": game["away_team"],
        "home_score": final["home_score"],
        "away_score": final["away_score"],
    }


def audit_open_trades(conn: sqlite3.Connection, finals: list[dict]) -> list[dict]:
    """Dry-run verdict per open trade; computes PnL via canonical _side_won."""
    from .settlement import _side_won
    from .db import OPEN_TRADE_STATUSES, open_status_sql

    rows = conn.execute(
        "SELECT t.*, m.game_id AS m_game_id, m.market_kind, m.side_team, "
        "m.line AS market_line FROM trades t "
        "LEFT JOIN markets m ON m.ticker=t.ticker WHERE "
        + open_status_sql("t.status"), OPEN_TRADE_STATUSES).fetchall()
    verdicts: list[dict] = []
    for t in rows:
        td = dict(t)
        game_id = td.get("m_game_id")
        if not game_id and td.get("signal_id"):
            s = conn.execute("SELECT game_id FROM signals WHERE id=?",
                             (td["signal_id"],)).fetchone()
            game_id = s["game_id"] if s else None
        base = {"trade_id": td["id"], "ticker": td["ticker"], "status": td["status"],
                "contracts": td["contracts"], "price_usd": td["price_usd"],
                "cost_usd": round(float(td["contracts"] or 0) * float(td["price_usd"] or 0), 2)}
        if not game_id:
            verdicts.append({**base, "verdict": "no_linked_game"})
            continue
        g = conn.execute("SELECT * FROM games WHERE game_id=?", (game_id,)).fetchone()
        if g is None:
            verdicts.append({**base, "verdict": "game_missing", "game_id": game_id})
            continue
        gd = dict(g)
        m = match_final(gd, finals)
        base.update({"game_id": game_id, "game_date": gd["date"],
                     "away_team": gd["away_team"], "home_team": gd["home_team"]})
        if m["status"] != "matched":
            verdicts.append({**base, "verdict": m["status"], "reason": m.get("reason", "")})
            continue
        fin = m["final"]
        won = _side_won(td, _game_dict_for_side_won(gd, fin), conn=conn)
        contracts = int(td["contracts"] or 0)
        price = float(td["price_usd"] or 0)
        if won is None:
            verdicts.append({**base, "verdict": "matched_unsettleable",
                             "reason": "canonical _side_won returned None (push/missing prop box score)",
                             "feed_game_id": fin["feed_game_id"]})
            continue
        pnl = round(((1.0 - price) * contracts) if won else (-price * contracts), 2)
        verdicts.append({**base, "verdict": "settleable_now",
                         "outcome": "win" if won else "loss", "would_be_pnl_usd": pnl,
                         "feed_game_id": fin["feed_game_id"],
                         "feed_tip_iso": fin["tip_iso"],
                         "date_delta_days": fin["date_delta_days"],
                         "feed_score": f"{fin['away_team']} {fin['away_score']} @ "
                                       f"{fin['home_team']} {fin['home_score']}",
                         "feed_periods": {"away": fin["away_periods"], "home": fin["home_periods"]}})
    return verdicts


def crosscheck_closed_trades(conn: sqlite3.Connection, finals: list[dict]) -> list[dict]:
    """Informational: do exit-booked closed trades agree with verified finals?"""
    from .settlement import _side_won
    rows = conn.execute(
        "SELECT t.*, m.game_id AS m_game_id, m.market_kind, m.side_team, "
        "m.line AS market_line FROM trades t LEFT JOIN markets m ON m.ticker=t.ticker "
        "WHERE t.status='closed' ORDER BY t.id").fetchall()
    out = []
    for t in rows:
        td = dict(t)
        game_id = td.get("m_game_id")
        if not game_id and td.get("signal_id"):
            s = conn.execute("SELECT game_id FROM signals WHERE id=?",
                             (td["signal_id"],)).fetchone()
            game_id = s["game_id"] if s else None
        rec = {"trade_id": td["id"], "ticker": td["ticker"],
               "booked_pnl_usd": td["pnl_usd"], "exit_reason": td.get("exit_reason")}
        if not game_id:
            out.append({**rec, "final_check": "no_linked_game"})
            continue
        g = conn.execute("SELECT * FROM games WHERE game_id=?", (game_id,)).fetchone()
        if g is None:
            out.append({**rec, "final_check": "game_missing"})
            continue
        m = match_final(dict(g), finals)
        if m["status"] != "matched":
            out.append({**rec, "final_check": m["status"]})
            continue
        fin = m["final"]
        won = _side_won(td, _game_dict_for_side_won(dict(g), fin), conn=conn)
        contracts = int(td["contracts"] or 0)
        price = float(td["price_usd"] or 0)
        hold_pnl = None if won is None else round(
            ((1.0 - price) * contracts) if won else (-price * contracts), 2)
        out.append({**rec, "final_check": "matched", "feed_game_id": fin["feed_game_id"],
                    "feed_score": f"{fin['away_team']} {fin['away_score']} @ "
                                  f"{fin['home_team']} {fin['home_score']}",
                    "hold_to_final_pnl_usd": hold_pnl,
                    "note": "hold-to-final counterfactual vs exit-booked PnL"})
    return out


def apply_bridge(conn: sqlite3.Connection, finals: list[dict],
                 now_ts: float | None = None) -> dict:
    """Upsert verified finals onto canonical games, then settle canonically.

    Explicit opt-in only. Delegates settlement to
    ``settlement.settle_ready_trades`` (single governed path: settlements
    table + tamper-evident ledger + was_order_sent guard).
    """
    import time as _time
    from .settlement import settle_ready_trades
    now_ts = _time.time() if now_ts is None else now_ts
    games = [dict(r) for r in conn.execute("SELECT * FROM games").fetchall()]
    updated: list[dict] = []
    skipped: list[dict] = []
    for gd in games:
        if gd["status"] == "final" and gd["verified"] == 1:
            skipped.append({"game_id": gd["game_id"], "reason": "already final+verified"})
            continue
        m = match_final(gd, finals)
        if m["status"] != "matched":
            skipped.append({"game_id": gd["game_id"], "reason": m["status"]})
            continue
        fin = m["final"]
        def q(periods, i):
            return periods[i] if i < len(periods) else None
        conn.execute(
            "UPDATE games SET status='final', verified=1, away_score=?, home_score=?, "
            "q1_away=?, q2_away=?, q3_away=?, q4_away=?, "
            "q1_home=?, q2_home=?, q3_home=?, q4_home=?, source=?, retrieved_at=? "
            "WHERE game_id=?",
            (fin["away_score"], fin["home_score"],
             q(fin["away_periods"], 0), q(fin["away_periods"], 1),
             q(fin["away_periods"], 2), q(fin["away_periods"], 3),
             q(fin["home_periods"], 0), q(fin["home_periods"], 1),
             q(fin["home_periods"], 2), q(fin["home_periods"], 3),
             f"espn_finals_feed:{fin['feed_game_id']} via settlement_bridge__sh_a2c5714d "
             f"({fin['source']})",
             now_ts, gd["game_id"]))
        updated.append({"game_id": gd["game_id"], "feed_game_id": fin["feed_game_id"],
                        "periods_away": len(fin["away_periods"]),
                        "periods_home": len(fin["home_periods"])})
    conn.commit()
    settled = settle_ready_trades(conn, now_ts=now_ts)
    return {"games_updated": updated, "games_skipped": skipped, "settled": settled}


def run_audit(db_path: str | Path, finals_path: str | Path) -> dict:
    parsed = parse_finals_csv(finals_path)
    conn = sqlite3.connect(f"file:{Path(db_path).resolve()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        verdicts = audit_open_trades(conn, parsed["valid"])
        closed = crosscheck_closed_trades(conn, parsed["valid"])
        n_final_verified = conn.execute(
            "SELECT COUNT(*) FROM games WHERE status='final' AND verified=1").fetchone()[0]
        n_games = conn.execute("SELECT COUNT(*) FROM games").fetchone()[0]
    finally:
        conn.close()
    settleable = [v for v in verdicts if v["verdict"] == "settleable_now"]
    return {
        "finals_feed": {"path": parsed["path"], "valid": len(parsed["valid"]),
                        "rejected": parsed["rejected"]},
        "canonical_games": {"total": n_games, "final_verified": n_final_verified},
        "open_trade_verdicts": verdicts,
        "closed_trade_crosscheck": closed,
        "summary": {
            "open_trades": len(verdicts),
            "settleable_now": len(settleable),
            "would_be_pnl_usd": round(sum(v["would_be_pnl_usd"] for v in settleable), 2),
            "cost_at_risk_usd": round(sum(v["cost_usd"] for v in settleable), 2),
            "awaiting_final": sum(1 for v in verdicts if v["verdict"] == "awaiting_final"),
            "ambiguous": sum(1 for v in verdicts if v["verdict"] == "ambiguous"),
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Finals-feed settlement bridge audit (dry-run default)")
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--finals", default="data/finals/official_finals_feed.csv")
    ap.add_argument("--apply", action="store_true",
                    help="OPT-IN: upsert verified finals and settle (writes the named DB)")
    ap.add_argument("--json-out", default=None)
    args = ap.parse_args()
    if args.apply:
        from .db import connect
        parsed = parse_finals_csv(args.finals)
        conn = connect(args.db)
        try:
            result = apply_bridge(conn, parsed["valid"])
        finally:
            conn.close()
        result["finals_valid"] = len(parsed["valid"])
        result["finals_rejected"] = parsed["rejected"]
        print(json.dumps(result, indent=2))
        if args.json_out:
            Path(args.json_out).write_text(json.dumps(result, indent=2))
        return
    audit = run_audit(args.db, args.finals)
    print(json.dumps(audit["summary"], indent=2))
    for v in audit["open_trade_verdicts"]:
        print(f"trade {v['trade_id']} {v['ticker']}: {v['verdict']} "
              f"{v.get('outcome','')} pnl={v.get('would_be_pnl_usd','-')}")
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()

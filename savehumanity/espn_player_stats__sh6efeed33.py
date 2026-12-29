"""Tier-B ESPN player game logs -> player_game_stats (session sh6efeed33, 2026-12-29).

Closes the empty-player_game_stats gap: the official per-game player logs are
NBA-only (fetch_official_nba), and the Tier-B multi-league ingest stored
team_stats/games only.  This module reads final games already stored by the
Tier-B scoreboard ingest (games.source='espn_scoreboard_tierb'), fetches the
ESPN boxscore summary for each, and upserts per-player lines into
player_game_stats — verified=0 always, source='espn_game_summary_tierb'.

HONESTY RULES (unchanged):
  * Tier-B rows NEVER settle: settlement requires games.verified=1 AND
    player_game_stats.verified=1 (see settlement.py), which is impossible
    from Tier-B payloads.  They exist to drive projections, calibration
    research, prop-line research and the session's ROI ledger only.
  * Rows join to games by the stored game_id; games whose id does not carry
    an event id (date-fallback ids) are skipped, never guessed.
  * Idempotent: INSERT OR REPLACE on (game_id, player_id).
  * Never raises: every failure is captured in the returned errors list.

CLI (dry run, read-only, no orders):
    python -m savehumanity.espn_player_stats__sh6efeed33 --db data/savehumanity.db
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import time
from pathlib import Path

from .collectors import espn_game_summary, parse_summary_player_lines
from .db import connect
from .sports_data import (ESPN_TIERB_LEAGUES, ESPN_TIERB_SOURCE, record_ingestion)

SOURCE_STR = "espn_game_summary_tierb"


def extract_event_id(game_id: str, sport_key: str) -> str | None:
    """Events are stored as ``ESPN-<sport_key>-<event_id>``.

    The date-fallback ids (``ESPN-<sport_key>-<date_iso>``, no real event id,
    written when the scoreboard event is missing an id) are NOT eligible:
    the summary endpoint needs a real event id, and a guessed one would
    return the wrong boxscore.
    """
    prefix = f"ESPN-{sport_key}-"
    if not game_id or not game_id.startswith(prefix):
        return None
    suffix = game_id[len(prefix):]
    return suffix if suffix.isdigit() else None


def upsert_player_game_stats(conn, rows: list[dict], source: str, retrieved_at: float) -> int:
    """INSERT OR REPLACE per-player lines. verified is ALWAYS 0."""
    n = 0
    for p in rows:
        if not p.get("game_id") or not p.get("player_id"):
            continue
        conn.execute(
            "INSERT OR REPLACE INTO player_game_stats(game_id,player_id,team,points,source,verified,retrieved_at) "
            "VALUES(?,?,?,?,?,0,?)",
            (p["game_id"], str(p["player_id"]), p.get("team"),
             float(p["points"]) if p.get("points") is not None else None, source, retrieved_at))
        n += 1
    if n:
        conn.commit()
    return n


def fetch_espn_player_stats_tierb(conn, league_label: str, *,
                                 dates_iso: list[str] | None = None,
                                 summary_fetcher=None,
                                 event_limit: int = 60,
                                 retrieved_at: float | None = None) -> dict:
    """Final Tier-B games for one league -> per-player lines in player_game_stats.

    Never raises. The fetcher is injectable for offline tests.
    """
    sport_key = ESPN_TIERB_LEAGUES.get(league_label)
    out = {"league": league_label, "sport_key": sport_key, "games_processed": 0,
           "games_skipped": 0, "player_rows": 0, "errors": []}
    if not sport_key:
        out["errors"].append(f"no ESPN Tier-B mapping for league {league_label!r}")
        return out
    ts = time.time() if retrieved_at is None else float(retrieved_at)
    try:
        if dates_iso:
            ph = ",".join("?" * len(dates_iso))
            games = conn.execute(
                f"SELECT game_id, league, date, home_team, away_team, status, "
                f"home_score, away_score FROM games WHERE source='espn_scoreboard_tierb' "
                f"AND league=? AND status='final' AND date IN ({ph})",
                (league_label, *dates_iso)).fetchall()
        else:
            games = conn.execute(
                "SELECT game_id, league, date, home_team, away_team, status, "
                "home_score, away_score FROM games WHERE source='espn_scoreboard_tierb' "
                "AND league=? AND status='final'", (league_label,)).fetchall()
    except Exception as e:  # noqa: BLE001
        out["errors"].append(f"games query: {e}")
        return out

    games = list(games or [])[:max(0, int(event_limit or 0))]
    for g in games:
        event_id = extract_event_id(g["game_id"], sport_key)
        if event_id is None:
            out["games_skipped"] += 1
            out["errors"].append(f"game_id {g['game_id']!r}: no real event id — not processable")
            continue
        try:
            data, prov = (summary_fetcher or espn_game_summary)(sport_key, event_id)
        except Exception as e:  # noqa: BLE001 - one game must not kill the batch
            out["games_skipped"] += 1
            out["errors"].append(f"summary {event_id}: {e}")
            continue
        if not data:
            out["games_skipped"] += 1
            err = (prov or {}).get("error") or "no payload"
            out["errors"].append(f"summary {event_id}: {err}")
            continue
        try:
            canonical = json.dumps(data, sort_keys=True, default=str).encode()
            record_ingestion(
                conn, "site.api.espn.com",
                (prov or {}).get("source_url", ""), canonical,
                "espn_summary_tierb", 0,
                f"Tier-B ESPN boxscore '{g['game_id']}' ({league_label}); "
                "provenance gate remains official-only (research only)",
                retrieved_at=ts)
            lines = parse_summary_player_lines(data)
        except Exception as e:  # noqa: BLE001
            out["games_skipped"] += 1
            out["errors"].append(f"summary {event_id} parse: {e}")
            continue
        if not lines:
            out["games_skipped"] += 1
            out["errors"].append(f"summary {event_id}: no player lines parsed")
            continue
        rows = []
        for name, line in lines.items():
            athlete_id = (line.get("athlete_id") or "").strip()
            # Namespaced by source so Tier-B ids can never collide with
            # official player_ids ("NBA-<stats.nba id>"); an official row must
            # never be overwritten by a Tier-B row at the same key.
            player_id = f"espn-{sport_key}-{athlete_id}" if athlete_id else name
            rows.append({
                "game_id": g["game_id"],
                "player_id": player_id,
                "team": line.get("team"),
                "points": line.get("PTS"),
                "source": SOURCE_STR,
            })
        n = upsert_player_game_stats(conn, rows, SOURCE_STR, ts)
        out["games_processed"] += 1
        out["player_rows"] += n
    return out


def fetch_all_espn_player_stats_tierb(conn, *, dates_iso: list[str] | None = None,
                                     summary_fetcher=None,
                                     event_limit: int = 60,
                                     retrieved_at: float | None = None) -> dict:
    """All five project leagues — summary dict per league + totals. Never raises."""
    per_league, totals = {}, {"games_processed": 0, "games_skipped": 0, "player_rows": 0}
    for league_label in ESPN_TIERB_LEAGUES:
        try:
            res = fetch_espn_player_stats_tierb(
                conn, league_label, dates_iso=dates_iso,
                summary_fetcher=summary_fetcher, event_limit=event_limit,
                retrieved_at=retrieved_at)
        except Exception as e:  # noqa: BLE001 - one league must not kill the batch
            res = {"league": league_label, "games_processed": 0, "games_skipped": 0,
                   "player_rows": 0, "errors": [f"league failed: {e}"]}
        per_league[league_label] = res
        for k in totals:
            totals[k] += int(res.get(k, 0) or 0)
    return {"per_league": per_league, "totals": totals}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Tier-B ESPN player game logs (research only)")
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--leagues", default=",".join(ESPN_TIERB_LEAGUES),
                    help="comma-separated league labels")
    ap.add_argument("--dates", default=None,
                    help="comma-separated YYYY-MM-DD dates (default: all stored finals)")
    ap.add_argument("--event-limit", type=int, default=60)
    args = ap.parse_args(argv)
    conn = connect(args.db)
    dates_iso = [d.strip() for d in args.dates.split(",") if d.strip()] if args.dates else None
    out = {}
    for league_label in [x.strip() for x in args.leagues.split(",") if x.strip()]:
        out[league_label] = fetch_espn_player_stats_tierb(
            conn, league_label, dates_iso=dates_iso, event_limit=args.event_limit)
    conn.close()
    print(json.dumps(out, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Simulation-coverage + live-slate opportunity audit (session sh_c90b98dd).

Read-only BY CONSTRUCTION: every public function takes an open
``sqlite3.Connection`` (or a small injected object) and performs no write.
The module audits the shared production DB for the simulation-coverage gaps
documented in the session report, and re-derives the live slate's would-be
verdicts (estimator A vs estimator B, 0.6/0.6 blend fallback, 1-unit tiers,
EV) using the market-slate module's own primitives — without emitting
signals, placing orders, or mutating the DB.

Deliverables (produced by scripts/sim_coverage__shc90b98dd.py):
  coverage_audit(conn)           -> per-game sim counts/duplication/leagues
  market_linkage(conn)           -> market->game linkage census
  slate_opportunity_scan(conn)   -> per-leg would-be EV/tier/edge table for
                                   the live (MK-) slate, report-only
  ledger_integrity(conn)         -> ledger chain verify + census
  suggestions_census(conn)       -> suggestions table census (all proposed)
"""
from __future__ import annotations

import json
import math
import sqlite3
import time
from typing import Any, Iterable

from .config import Config
from .market_slate import (
    SLATE_SOURCE,
    simulate_margin_mc,
    estimator_b_winpct,
    _ratings,
    _spread_of,
    _iso_to_epoch,
    decided_reason,
    event_date_is_past,
)
from .staking import (
    ev_per_contract,
    confidence_tier_units,
    contracts_for_units,
    kelly_fraction,
)
from .simulation import blend_with_market
from .ledger import verify_chain

DEFAULT_N_SIMS = 20_000
PROP_LINES_NOTE = (
    "Market-slate sims are priced with 0.6/0.6 blend fallback — no out-of-sample "
    "calibration state is persisted for the slate path, so disagreement > tier "
    "thresholds must not be read as calibrated probabilities."
)


# ---------------------------------------------------------------------------
# 1) A
# ---------------------------------------------------------------------------
def coverage_audit(conn: sqlite3.Connection) -> dict[str, Any]:
    """Per-game duplication audit for the ``simulations`` table.

    Returns the row/unique-game census, the duplication factor per game
    (max vs min |delta| across duplicate rows — identical re-inserts),
    and the league coverage of the 4 seed games vs the live MK- slate.
    """
    sims = conn.execute(
        "SELECT game_id, ts, estimator_b_home_win, disagreement, blended_home_win, "
        "market_home_win, final_home_win, n_sims, inj_swing FROM simulations ORDER BY game_id, ts"
    ).fetchall()

    per_game: dict[str, list[dict]] = {}
    for r in sims:
        per_game.setdefault(r["game_id"], []).append(dict(r))

    games_meta: dict[str, dict] = {}
    for g in conn.execute("SELECT game_id, league, status, source FROM games").fetchall():
        games_meta[g["game_id"]] = dict(g)

    rows_per_game = {}
    distinct_values: dict[str, Any] = {}
    duplication_factor: dict[str, int] = {}
    identical_within_game = True
    for gid, rows_ in per_game.items():
        rows_per_game[gid] = len(rows_)
        dup_factor = len(rows_)
        duplication_factor[gid] = dup_factor
        # values compared across duplicate rows (excluding ts)
        vals = [(row["estimator_b_home_win"], row["disagreement"], row["blended_home_win"]) for row in rows_]
        for i in range(1, len(vals)):
            for j in range(3):
                a, b = vals[0][j], vals[i][j]
                if a is None and b is None:
                    continue
                try:
                    if abs(float(a) - float(b)) > 1e-9:
                        identical_within_game = False
                        break
                except (TypeError, ValueError):
                    if a != b:
                        identical_within_game = False
                        break
        distinct_values[gid] = len({json_of(v) for v in vals})

    leagues = {}
    for gid, rows_ in per_game.items():
        league = games_meta.get(gid, {}).get("league") or "unknown"
        leagues[league] = leagues.get(league, 0) + len(rows_)

    n_games_with_sims = len(per_game)
    total_sim_rows = sum(len(r) for r in per_game.values())
    duplicated_rows = total_sim_rows - n_games_with_sims

    return {
        "total_sim_rows": total_sim_rows,
        "unique_games_with_sims": n_games_with_sims,
        "duplicated_rows": duplicated_rows,
        "max_duplication_factor": max(duplication_factor.values()) if duplication_factor else 0,
        "rows_per_game": rows_per_game,
        "distinct_values_per_game": distinct_values,
        "identical_within_game": identical_within_game,
        "leagues": leagues,
        "seed_games": sorted(g for g in per_game if not g.startswith("MK-")),
        "slate_games_with_sims": sorted(g for g in per_game if g.startswith("MK-")),
        "sim_games_not_in_games_table": sorted(g for g in per_game if g not in games_meta),
    }


def json_of(vals: Iterable) -> str:
    return json.dumps(list(vals), sort_keys=True, default=str)


# ---------------------------------------------------------------------------
# 2) B
# ---------------------------------------------------------------------------
def market_linkage(conn: sqlite3.Connection) -> dict[str, Any]:
    """Census of market->game linkage and slate/seed classification."""
    total_markets = conn.execute("SELECT COUNT(*) n FROM markets").fetchone()["n"]
    linked = conn.execute(
        "SELECT COUNT(*) n FROM markets WHERE game_id IS NOT NULL AND game_id != ''"
    ).fetchone()["n"]
    by_league = conn.execute(
        "SELECT league, COUNT(*) n, SUM(CASE WHEN game_id IS NOT NULL AND game_id!='' THEN 1 ELSE 0 END) linked "
        "FROM markets GROUP BY league ORDER BY n DESC"
    ).fetchall()
    games = conn.execute("SELECT game_id, league, status, source FROM games").fetchall()
    games_out = []
    for g in games:
        n_markets = conn.execute(
            "SELECT COUNT(*) n FROM markets WHERE game_id=?", (g["game_id"],)
        ).fetchone()["n"]
        is_slate = str(g["game_id"]).startswith("MK-") or g["source"] == SLATE_SOURCE
        games_out.append({
            "game_id": g["game_id"], "league": g["league"], "status": g["status"],
            "source": g["source"], "is_slate": is_slate,
            "n_markets": n_markets,
        })
    seed_games = [g for g in games_out if not g["is_slate"]]
    slate_games = [g for g in games_out if g["is_slate"]]
    return {
        "total_markets": total_markets,
        "linked_markets": linked,
        "unlinked_markets": total_markets - linked,
        "linked_pct": round(100.0 * linked / total_markets, 2) if total_markets else 0.0,
        "by_league": {r["league"]: {"markets": r["n"], "linked": r["linked"]} for r in by_league},
        "games": games_out,
        "games_with_markets": sum(1 for g in games_out if g["n_markets"] > 0),
        "slate_games": slate_games,
        "seed_games": seed_games,
        "slate_games_with_sims": sum(
            1 for g in slate_games
            if conn.execute("SELECT COUNT(*) n FROM simulations WHERE game_id=?",
                            (g["game_id"],)).fetchone()["n"] > 0),
        "seed_games_with_sims": sum(
            1 for g in seed_games
            if conn.execute("SELECT COUNT(*) n FROM simulations WHERE game_id=?",
                            (g["game_id"],)).fetchone()["n"] > 0),
    }


# ---------------------------------------------------------------------------
# 3) C
# ---------------------------------------------------------------------------
def slate_opportunity_scan(conn: sqlite3.Connection, cfg: Config | None = None, *,
                          n_sims: int = DEFAULT_N_SIMS, seed: int = 20261225
                          ) -> dict[str, Any]:
    """Would-be verdicts for the live (MK-) slate, report-only.

    For every slate game, for every moneyline leg: re-derive estimator A
    (Monte-Carlo margin, shared seed) and estimator B (win-rate logistic),
    blend, and price EV on the executable ASK — exactly the math
    ``market_slate.emit_signal`` performs, minus every gate/order step.
    Games that cannot be honestly priced are reported as skipped with the
    reason (missing legs, unparseable quotes, past-dated event).
    """
    cfg = cfg or Config.from_env()
    games = conn.execute(
        "SELECT * FROM games WHERE source=? AND status='scheduled' ORDER BY date, tip_time",
        (SLATE_SOURCE,),
    ).fetchall()

    legs_out: list[dict] = []
    skipped: list[dict] = []
    seed_rng = seed
    for g in games:
        gid = g["game_id"]
        legs = conn.execute(
            "SELECT * FROM markets WHERE game_id=? AND market_kind='moneyline'",
            (gid,),
        ).fetchall()
        if len(legs) != 2:
            skipped.append({"game_id": gid, "reason": f"legs={len(legs)} (need exactly 2)"})
            continue
        legs = [dict(l) for l in legs]
        names = {g["away_team"], g["home_team"]}
        decision_block = decided_reason(legs, cfg) or (
            "event date already past" if event_date_is_past(g["date"], cfg) else None)
        if decision_block:
            skipped.append({"game_id": gid, "reason": decision_block,
                            "legs_refused": True})
            continue
        for leg in legs:
            team = leg.get("side_team") or _title_team_fallback(leg, names)
            other = next(l for l in legs if l["ticker"] != leg["ticker"])
            opp_team = other.get("side_team") or _title_team_fallback(other, names)
            if team not in names:
                skipped.append({"game_id": gid, "ticker": leg["ticker"],
                                "reason": "side_team unresolvable"})
                continue
            if team == opp_team:
                skipped.append({"game_id": gid, "ticker": leg["ticker"],
                                "reason": "side_team==opponent (ambiguous)"})
                continue
            home_r = _ratings(conn, team)
            away_r = _ratings(conn, opp_team)
            if not home_r or not away_r:
                skipped.append({"game_id": gid, "ticker": leg["ticker"],
                                "reason": "ratings missing"
                                + ("" if home_r and away_r else f" (home={bool(home_r)}, away={bool(away_r)})")})
                continue
            try:
                ask = float(leg["yes_ask"])
            except (TypeError, ValueError):
                skipped.append({"game_id": gid, "ticker": leg["ticker"],
                                "reason": "ask unparseable"})
                continue
            if not 0.0 < ask < 1.0:
                skipped.append({"game_id": gid, "ticker": leg["ticker"],
                                "reason": "ask out of (0,1)"})
                continue

            sim = simulate_margin_mc(home_r, away_r, g["league"],
                                     n_sims=n_sims, seed=seed_rng)
            est_b = estimator_b_winpct(home_r, away_r, sim["expected_home_margin"], g["league"])
            p_model = 0.5 * (sim["p_home_model"] + float(est_b["p_team"]))
            other_ask = other.get("yes_ask")
            p_market_opp = (1.0 - float(other_ask)) if other_ask is not None else None
            disagreement = abs(sim["p_home_model"] - float(est_b["p_team"]))
            # identical blending to market_slate.emit_signal (0.6/0.6 fallback
            # when no OOS log-loss calibration is available for the slate)
            if p_market_opp is None:
                p_final = p_model
                blend_weights = {"model": 1.0, "market": 0.0}
            else:
                blend = blend_with_market(p_model, p_market_opp, 0.60, 0.60)
                p_final = blend.get("final_prob", p_model) if isinstance(blend, dict) else p_model
                blend_weights = blend.get("weights", {}) if isinstance(blend, dict) else {}

            ev = ev_per_contract(p_final, ask, cfg.fee_rate)
            stake = confidence_tier_units(p_final=p_final, price_usd=ask,
                                          disagreement=disagreement, ev_usd=ev, cfg=cfg)
            units = float(stake["units"]) if ev >= cfg.min_ev_per_contract_usd else 0.0
            contracts = contracts_for_units(units, cfg.unit_usd, ask) if units else 0
            close = _iso_to_epoch(leg.get("close_time"))
            legs_out.append({
                "game_id": gid, "ticker": leg["ticker"], "league": g["league"],
                "team": team, "opp_team": opp_team,
                "ask": ask, "ask_other_leg": other_ask,
                "spread_usd": _spread_of(leg),
                "p_estimator_a": round(float(sim["p_home_model"]), 4),
                "p_estimator_b": round(float(est_b["p_team"]), 4),
                "estimator_b_method": est_b["method"],
                "p_model_raw": round(p_model, 4),
                "p_market_opp": round(p_market_opp, 4) if p_market_opp is not None else None,
                "p_final": round(p_final, 4),
                "edge_vs_ask": round(p_final - ask, 4),
                "disagreement": round(disagreement, 4),
                "blend_weights": blend_weights,
                "ev_per_contract": round(ev, 4),
                "tier": stake["tier"], "tier_reason": stake["reason"],
                "units": units, "contracts": contracts,
                "kelly_fraction": round(kelly_fraction(p_final, ask), 4),
                "expected_home_margin": round(sim["expected_home_margin"], 4),
                "mc_stderr": round(float(sim["mc_stderr"]), 5),
                "n_sims": int(sim["n_sims"]),
                "open_interest": leg.get("open_interest"),
                "seconds_to_close": round(close - time.time(), 1) if close else None,
                "ratings_age_hours": _ratings_age_hours(conn, team),
            })

    top = sorted(legs_out, key=lambda r: (r["ev_per_contract"], r["units"]), reverse=True)
    return {
        "n_games": len(games),
        "n_legs_scored": len(legs_out),
        "n_skipped": len(skipped),
        "skipped": skipped,
        "legs": legs_out,
        "top_by_ev": top[:10],
        "n_bet_sized": sum(1 for r in legs_out if r["units"] > 0),
        "n_bet_low": sum(1 for r in legs_out if r["units"] == 0),
        "n_with_positive_ev": sum(1 for r in legs_out if r["ev_per_contract"] > 0),
        "note": PROP_LINES_NOTE,
    }


def _title_team_fallback(leg: dict, names: set[str]) -> str | None:
    """Replicate market_slate._title_team's UNIQUE-match refusal logic."""
    title = (leg.get("title") or "").lower()
    hits = [n for n in names if n and n.lower() in title]
    if len(hits) == 1:
        return hits[0]
    if len(hits) > 1:
        return None
    toks_hits = []
    generic = {"los", "new", "city", "the", "and", "de", "la"}
    for n in names or ():
        toks = [w for w in str(n).split() if w.lower() not in generic]
        if any(w.lower() in title for w in toks):
            toks_hits.append(n)
    return toks_hits[0] if len(toks_hits) == 1 else None


def _ratings_age_hours(conn: sqlite3.Connection, team: str) -> float | None:
    row = conn.execute(
        "SELECT retrieved_at FROM team_stats WHERE team=? ORDER BY retrieved_at DESC LIMIT 1",
        (team,),
    ).fetchone()
    if not row or row["retrieved_at"] is None:
        return None
    return round((time.time() - float(row["retrieved_at"])) / 3600.0, 2)


# ---------------------------------------------------------------------------
# 4) D
# ---------------------------------------------------------------------------
def ledger_integrity(conn: sqlite3.Connection) -> dict[str, Any]:
    chain = verify_chain(conn)
    kinds = conn.execute("SELECT kind, COUNT(*) n FROM ledger GROUP BY kind ORDER BY n DESC").fetchall()
    return {
        "chain_ok": chain["ok"],
        "entries": chain["entries"],
        "first_bad_seq": chain.get("first_bad_seq"),
        "reason": chain.get("reason"),
        "kinds": {r["kind"]: r["n"] for r in kinds},
    }


# ---------------------------------------------------------------------------
# 5) E
# ---------------------------------------------------------------------------
def suggestions_census(conn: sqlite3.Connection) -> dict[str, Any]:
    rows = conn.execute(
        "SELECT id, ts, title, status FROM suggestions ORDER BY id"
    ).fetchall()
    statuses = {}
    for r in rows:
        statuses[r["status"]] = statuses.get(r["status"], 0) + 1
    titles = conn.execute(
        "SELECT title, COUNT(*) n FROM suggestions GROUP BY title ORDER BY n DESC"
    ).fetchall()
    distinct = len(list({r["title"] for r in rows}))
    return {
        "total": len(rows),
        "by_status": statuses,
        "by_title": [{"title": t, "n": n} for t, n in titles],
        "distinct_titles": distinct,
        "identical_single_theme": distinct == 1 if rows else False,
    }

"""The 10 validation gates. Every signal gets exactly 10 gate rows.

A BET requires: exactly ten distinct gates evaluated, >= min_gate_fraction
(default 75% -> at least 8 of 10) passed, every hard gate passed
(PROVENANCE, RISK_LIMITS), and an authenticated demo-execution-ready context.
NA/incomplete input is never dropped to improve the ratio. Anything else is
logged as a projection/rejection with its reasons — those rejections are
training data for strategy improvement, not waste.

Gate list:
 1 FRESHNESS    input ages within SLA
 2 PROVENANCE   official source + payload hash recorded (HARD, bets only;
                synthetic seed data fails by design)
 3 EDGE_EV      EV/contract after fees >= threshold
 4 AGREEMENT    |pA-pB| <= max disagreement
 5 LUCK_BAND    relied-on team(s) inside |z| <= band
 6 SAMPLE_MC    sims >= min and MC stderr <= max
 7 INJURY_RISK  injury swing <= max and no unpriced OUT relied player
 8 LIQUIDITY    spread / open interest sufficient
 9 CONCENTRATION portfolio exposure incl. new trade <= cap
10 RISK_LIMITS  demo-only, unit ladder, daily cap, no duplicate (HARD)
"""
from __future__ import annotations

import math
import re
import time

from .config import Config, KALSHI_DEMO_BASE_URLS


def evaluate_gates(*, cfg: Config, freshness_hours: dict, provenance_ok: bool,
                   ev_usd: float, disagreement: float, luck_z_abs: float,
                   n_sims: int, mc_stderr: float, injury_swing: float,
                   relied_player_out_unpriced: bool,
                   spread_usd: float | None, open_interest: int | None,
                   exposure_after_fraction: float, units_planned: int,
                   units_used_today: int, duplicate_open_order: bool,
                   demo_only: bool = True, execution_ready: bool = True) -> list[dict]:
    def g(name, passed, value, detail):
        return {"gate_name": name, "passed": bool(passed), "value": str(value), "detail": detail}

    required_freshness = ("schedule", "stats", "injuries", "market")
    freshness_problems = []
    for key in required_freshness:
        value = freshness_hours.get(key) if freshness_hours else None
        if value is None:
            freshness_problems.append(f"missing:{key}")
            continue
        try:
            numeric = float(value)
        except (TypeError, ValueError):
            freshness_problems.append(f"invalid:{key}")
            continue
        if not math.isfinite(numeric) or numeric < 0:
            freshness_problems.append(f"invalid:{key}")
            continue
        limit = (cfg.sla_schedule_h if key == "schedule" else
                 cfg.sla_injuries_h if key == "injuries" else
                 cfg.sla_stats_h if key == "stats" else cfg.sla_market_h)
        if numeric > limit:
            freshness_problems.append(f"stale:{key}")
    # A single fresh feed must never stand in for missing schedule, stats,
    # injury or market inputs. Every required class must be present and valid.
    fresh_ok = not freshness_problems
    gates = [
        g("FRESHNESS", fresh_ok, freshness_hours,
          f"SLAs schedule<={cfg.sla_schedule_h}h injuries<={cfg.sla_injuries_h}h "
          f"stats<={cfg.sla_stats_h}h market<={cfg.sla_market_h}h; "
          + ("all required inputs valid" if fresh_ok else "problems: " + ", ".join(freshness_problems))),
        g("PROVENANCE", provenance_ok, provenance_ok,
          "official source_url + payload sha256 on file; synthetic seed fails bets by design"),
        g("EDGE_EV", ev_usd >= cfg.min_ev_per_contract_usd, round(ev_usd, 4),
          f"EV/contract must be >= ${cfg.min_ev_per_contract_usd} after fees"),
        g("AGREEMENT", disagreement <= cfg.max_estimator_disagreement, round(disagreement, 4),
          f"|pA-pB| <= {cfg.max_estimator_disagreement}"),
        g("LUCK_BAND", luck_z_abs <= cfg.max_luck_z, round(luck_z_abs, 3),
          f"|luck z| <= {cfg.max_luck_z} for relied-on team(s)"),
        g("SAMPLE_MC", n_sims >= cfg.min_simulations and mc_stderr <= cfg.max_mc_stderr,
          f"n={n_sims} stderr={mc_stderr:.4f}",
          f"sims>={cfg.min_simulations} and stderr<={cfg.max_mc_stderr}"),
        g("INJURY_RISK", injury_swing <= cfg.max_injury_swing and not relied_player_out_unpriced,
          round(injury_swing, 4),
          f"swing<={cfg.max_injury_swing}; unpriced_OUT_relied={relied_player_out_unpriced}"),
    ]
    # Epsilon: spreads arrive as float(ask)-float(bid) over cent prices, so a
    # true $0.06 spread computes as 0.06000000000000005 and failed this gate on
    # a binary-rounding artifact (44 seed rows in the 2026-12-26 DB snapshot).
    liq_ok = (spread_usd is not None and spread_usd <= cfg.max_market_spread_usd + 1e-9
              and (open_interest or 0) >= cfg.min_market_open_interest)
    gates.append(g("LIQUIDITY", liq_ok, f"spread={spread_usd} OI={open_interest}",
                   f"spread<=${cfg.max_market_spread_usd} and OI>={cfg.min_market_open_interest}"))
    gates.append(g("CONCENTRATION", exposure_after_fraction <= cfg.max_event_exposure_fraction,
                   round(exposure_after_fraction, 4),
                   f"exposure<={cfg.max_event_exposure_fraction} of bankroll"))
    # standardized tiers stake fractional units (0.25/0.5/1.0): any positive
    # planned stake passes the unit check; the daily cap still binds in units.
    risk_ok = (demo_only and execution_ready and units_planned is not None and float(units_planned) > 0
               and units_used_today + units_planned <= cfg.max_daily_units
               and not duplicate_open_order)
    gates.append(g("RISK_LIMITS", risk_ok,
                   f"units={units_planned} used_today={units_used_today} dup={duplicate_open_order} "
                   f"execution_ready={execution_ready}",
                   "authenticated demo-only execution; 1-unit ladder; daily cap; idempotent client_order_id"))
    return gates


def decision_from_gates(gates: list[dict], cfg: Config, hard_gates=None) -> dict:
    by_name = {g["gate_name"]: g["passed"] for g in gates}
    n_pass = sum(1 for g in gates if g["passed"])
    frac = n_pass / len(gates) if gates else 0.0
    hard = tuple(cfg.hard_gates if hard_gates is None else hard_gates)
    # Ten distinct gate rows are required for an executable decision. A
    # partial list must not become a high percentage merely by omitting the
    # gates that would have failed.
    complete = len(gates) == 10 and len(by_name) == 10
    hard_ok = complete and all(by_name.get(h, False) for h in hard)
    if complete and frac >= cfg.min_gate_fraction and hard_ok:
        return {"decision": "BET", "n_pass": n_pass, "fraction": frac, "hard_ok": hard_ok,
                "reason": f"{n_pass}/10 gates passed ({frac:.0%}) incl. hard gates"}
    failed = ", ".join(g["gate_name"] for g in gates if not g["passed"]) or "none"
    completeness = "complete" if complete else "incomplete: exactly 10 distinct gates required"
    return {"decision": "REJECT", "n_pass": n_pass, "fraction": frac, "hard_ok": hard_ok,
            "reason": f"{n_pass}/10 gates ({frac:.0%}); {completeness}; hard_ok={hard_ok}; failed: {failed}"}


# ---------------------------------------------------------------------------
# Per-game / per-market provenance.  These helpers are deliberately separate
# from the global pipeline flag: one fresh feed must not validate unrelated
# games, players, injury rows, or market prices.
# ---------------------------------------------------------------------------
NBA_STATS_SOURCE = "stats.nba.com"
NBA_INJURY_URL_PREFIX = "https://official.nba.com/"
DEMO_MARKET_URL_PREFIXES = tuple(url.rstrip("/") + "/" for url in KALSHI_DEMO_BASE_URLS)


def _has_ingestion(conn, kind: str, *, sha256: str | None = None,
                   notes: str | None = None, notes_prefix: str | None = None,
                   retrieved_at: float | None = None,
                   source_url_prefix: str | None = None) -> bool:
    # Every provenance lookup requires a content hash, even when the caller
    # does not supply an expected digest.  A NULL/empty hash is not evidence.
    clauses = ["kind=?", "payload_sha256 IS NOT NULL", "payload_sha256 != ''"]
    params: list = [kind]
    if sha256 is not None:
        clauses.append("payload_sha256=?")
        params.append(sha256)
    if notes is not None:
        clauses.append("notes=?")
        params.append(notes)
    if notes_prefix is not None:
        clauses.append("notes LIKE ?")
        params.append(notes_prefix + "%")
    if retrieved_at is not None:
        clauses.append("retrieved_at=?")
        params.append(float(retrieved_at))
    if source_url_prefix is not None:
        clauses.append("source_url LIKE ?")
        params.append(source_url_prefix + "%")
    row = conn.execute(
        "SELECT 1 FROM ingestions WHERE " + " AND ".join(clauses) + " LIMIT 1",
        params).fetchone()
    return row is not None


def injury_rows_for_game(conn, game) -> list[dict]:
    return [dict(row) for row in conn.execute(
        "SELECT * FROM injuries WHERE league=? AND team IN (?,?) "
        "ORDER BY retrieved_at DESC, id DESC", (game["league"], game["home_team"], game["away_team"])
    ).fetchall()]


def _injury_sort_key(row) -> tuple[float, int]:
    try:
        retrieved = float(row.get("retrieved_at") or float("-inf"))
    except (TypeError, ValueError):
        retrieved = float("-inf")
    try:
        row_id = int(row.get("id") or 0)
    except (TypeError, ValueError):
        row_id = 0
    return retrieved, row_id


def current_injury_rows(rows) -> list[dict]:
    """Select the newest row per (team, player), independent of input order."""
    latest = {}
    for row in rows:
        key = (row.get("team"), row.get("player"))
        if key not in latest or _injury_sort_key(row) > _injury_sort_key(latest[key]):
            latest[key] = row
    return list(latest.values())


def _official_batch(conn, kind: str, row, *, notes_prefix: str | None = None,
                    source_prefix: str = "https://stats.nba.com/") -> bool:
    """Match a stored row to the exact hashed batch and retrieval time."""
    if row.get("retrieved_at") is None:
        return False
    return _has_ingestion(
        conn, kind, sha256=row.get("payload_sha256"),
        notes_prefix=notes_prefix, retrieved_at=row["retrieved_at"],
        source_url_prefix=source_prefix)


def game_provenance(conn, game, home_stats, away_stats,
                    home_players, away_players, injury_rows=None) -> tuple[bool, list[str]]:
    """Return ``(ok, reasons)`` for every model input of one game.

    Only the official NBA adapter currently has a complete provenance path.
    Other leagues remain visible as projections until equivalent official
    adapters and settlement verification exist.  A PDF blob alone is not
    treated as proof that a team has no injuries: parsed rows and their batch
    hash/timestamp are required as well.
    """
    reasons: list[str] = []
    if game["league"] != "NBA":
        reasons.append(f"no complete official provenance adapter for league {game['league']!r}")
    if game["source"] != NBA_STATS_SOURCE or game.get("retrieved_at") is None:
        reasons.append(f"game source is {game['source']!r}, not verified {NBA_STATS_SOURCE!r}")
    elif not _has_ingestion(
            conn, "nba_scoreboard", notes=f"GameDate={game['date']}",
            retrieved_at=game["retrieved_at"], source_url_prefix="https://stats.nba.com/"):
        reasons.append("matching hashed official scoreboard ingestion is missing")

    for label, stats in (("home", home_stats), ("away", away_stats)):
        if not stats:
            reasons.append(f"{label} team stats are missing")
            continue
        if stats.get("source") != NBA_STATS_SOURCE or not stats.get("payload_sha256"):
            reasons.append(f"{label} team stats lack official source/hash")
        elif not _official_batch(
                conn, "nba_stats_traditional", stats,
                source_prefix="https://stats.nba.com/"):
            reasons.append(f"{label} team stats hash/time has no matching official ingestion")
        # The simulator uses traditional scoring plus opponent/advanced pace
        # fields.  Require all three batches at the same retrieval time so a
        # partial traditional-page refresh cannot masquerade as a full feed.
        if stats.get("retrieved_at") is not None:
            for kind in ("nba_stats_opponent", "nba_stats_advanced"):
                if not _has_ingestion(
                        conn, kind, retrieved_at=stats["retrieved_at"],
                        source_url_prefix="https://stats.nba.com/"):
                    reasons.append(f"{label} team stats lack matching {kind} ingestion")

    players = list(home_players or []) + list(away_players or [])
    if not home_players or not away_players:
        reasons.append("both teams need official player-stat rows for estimator B")
    elif any(p.get("source") != NBA_STATS_SOURCE or p.get("retrieved_at") is None for p in players):
        reasons.append("one or more player rows lack official source/retrieval time")
    else:
        # Player rows do not have their own hash column in the existing schema;
        # the exact batch timestamp plus the raw payload hash is the linkage.
        batch_times = {float(p["retrieved_at"]) for p in players}
        if len(batch_times) != 1 or not _has_ingestion(
                conn, "nba_player_stats", retrieved_at=batch_times.pop(),
                source_url_prefix="https://stats.nba.com/"):
            reasons.append("official player-stat batch/hash is missing or inconsistent")

    rows = injury_rows_for_game(conn, game) if injury_rows is None else list(injury_rows)
    current_rows = current_injury_rows(rows)
    if not current_rows:
        reasons.append("no parsed official injury rows; injury status is unknown")
    else:
        # Require current official rows for each team.  Old rows alone must not
        # make an absent current report look healthy, and every current player
        # row must be tied to its own hashed official batch.
        if {row.get("team") for row in current_rows} != {game["home_team"], game["away_team"]}:
            reasons.append("current official injury rows are missing for one or both teams")
        for row in current_rows:
            if (not str(row.get("source_url") or "").startswith(NBA_INJURY_URL_PREFIX)
                    or not row.get("payload_sha256")
                    or not _official_batch(
                        conn, "injury_report_pdf", row,
                        notes_prefix=f"league={game['league']}",
                        source_prefix=NBA_INJURY_URL_PREFIX)):
                reasons.append(f"injury row for {row.get('player')!r} lacks verified official provenance")
                break
    reasons = list(dict.fromkeys(reasons))
    return not reasons, reasons


def market_provenance(conn, market) -> tuple[bool, list[str]]:
    """Verify that a market row came from the exact hashed demo batch."""
    reasons: list[str] = []
    if market.get("source") != "kalshi_demo":
        reasons.append(f"market source is {market.get('source')!r}, not kalshi_demo")
    retrieved_at = market.get("retrieved_at")
    if retrieved_at is None:
        reasons.append("market retrieval timestamp is missing")
    elif not any(
            _has_ingestion(
                conn, "kalshi_demo_markets", retrieved_at=retrieved_at,
                source_url_prefix=prefix) for prefix in DEMO_MARKET_URL_PREFIXES):
        reasons.append("market has no matching hashed Kalshi demo batch ingestion")
    return not reasons, reasons


def _age_hours(timestamp) -> float:
    if timestamp is None:
        return float("inf")
    try:
        age = (time.time() - float(timestamp)) / 3600.0
    except (TypeError, ValueError):
        return float("inf")
    return age if math.isfinite(age) and age >= 0 else float("inf")


def input_freshness(conn, game, home_stats, away_stats,
                    home_players, away_players, injury_rows=None) -> dict:
    """Compute ages from the actual rows used by this game, not global MAXes."""
    home_players = list(home_players or [])
    away_players = list(away_players or [])
    stat_rows = [home_stats, away_stats] + home_players + away_players
    stat_ages = [_age_hours(row.get("retrieved_at")) for row in stat_rows if row]
    stats_complete = bool(home_stats and away_stats and home_players and away_players)
    rows = injury_rows_for_game(conn, game) if injury_rows is None else list(injury_rows)
    current_rows = current_injury_rows(rows)
    expected_teams = {game["home_team"], game["away_team"]}
    injury_ages = [_age_hours(row.get("retrieved_at")) for row in current_rows]
    if {row.get("team") for row in current_rows} != expected_teams:
        injury_ages.append(float("inf"))
    return {
        "schedule": _age_hours(game.get("retrieved_at")),
        "stats": (max(stat_ages) if stats_complete and len(stat_ages) == len(stat_rows) and stat_ages
                  else float("inf")),
        "injuries": max(injury_ages) if injury_ages else float("inf"),
    }


def market_age_hours(market) -> float:
    return _age_hours(market.get("retrieved_at")) if market else float("inf")


def _team_mentioned(title: str, team: str) -> bool:
    return re.search(r"(?<![\w])" + re.escape(team) + r"(?![\w])", title, re.I) is not None


def align_moneyline(game, market) -> str | None:
    """Return the backed team only when YES-side semantics are unambiguous."""
    if not market or market.get("market_kind") != "moneyline":
        return None
    home, away = game["home_team"], game["away_team"]
    title = (market.get("title") or "").lower()
    mentioned = [team for team in (home, away) if _team_mentioned(title, team)]
    stored_side = market.get("side_team")
    stored_side = stored_side if stored_side in (home, away) else None

    def winner(team):
        return re.search(re.escape(team) + r"\s+(?:win|wins|winner|to win)\b", title, re.I)

    if len(mentioned) == 2:
        # Both names in a matchup title do not identify the YES side.  Require
        # an explicit winner phrase, and require it to agree with any old side.
        winners = [team for team in mentioned if winner(team)]
        if len(winners) != 1 or (stored_side is not None and stored_side != winners[0]):
            return None
        return winners[0]
    if len(mentioned) == 1:
        team = mentioned[0]
        if stored_side is not None:
            return stored_side if stored_side == team else None
        # Without a stored side, require an explicit winner phrase rather than
        # assuming that the sole mentioned team is the home/YES side.
        return team if winner(team) else None
    # With no team in the title, only an explicit stored side can identify YES.
    return stored_side


def prop_side(market) -> str | None:
    """Infer OVER/UNDER only from an explicit title; never guess a prop side."""
    title = ((market or {}).get("title") or "").lower()
    has_under = re.search(r"\bunder\b", title) is not None
    has_over = (re.search(r"\bover\b", title) is not None
                or re.search(r"\d+(?:\.\d+)?\s*\+", title) is not None)
    if has_under == has_over:
        return None
    return "under" if has_under else "over"


# ---------------------------------------------------------------------------
# Market-slate gate profile (session sh685652bf, 2026-12-25)
# ---------------------------------------------------------------------------
# The ten gates above are built for an official-schedule game: they need
# schedule + team stats + injury reports + a linked moneyline, and they score
# LUCK_BAND / INJURY_RISK / SAMPLE_MC from the game simulation.  Live cycles
# ingest thousands of *real* Kalshi DEMO markets that carry no such inputs, so
# those signals can never be judged by the sports profile.  Rather than relax
# the sports gates (which would silently un-hard-gate every seeded projection),
# SH-STRAT-005 gets its own ten gates, pre-registered in
# strategies.default_strategies, whose evidence requirements match what a
# market-derived signal actually has: an exchange quote, a team-ratings feed,
# a Monte Carlo of the margin, and a resolvable settlement.
#
# The two hard gate NAMES are deliberately identical (PROVENANCE, RISK_LIMITS)
# so decision_from_gates / cfg.hard_gates bind here too: a BET still requires
# exactly ten distinct gates, >= min_gate_fraction, and both hard gates.
def edge_vs_market_ok(edge_prob: float, entry_price_usd: float | None, cfg: Config) -> bool:
    """Edge must be real (>= min), believable (<= max gap) and not a sub-tick quote."""
    if edge_prob is None or not math.isfinite(edge_prob):
        return False
    if not (cfg.min_edge_prob <= edge_prob <= cfg.max_model_market_gap):
        return False
    if entry_price_usd is not None and entry_price_usd < cfg.min_entry_price_usd:
        return False
    return True


def evaluate_market_gates(*, cfg: Config, market_age_hours: float, ratings_age_hours: float,
                          provenance_ok: bool, provenance_reasons: list[str] | None,
                          edge_prob: float, ev_usd: float, disagreement: float,
                          n_sims: int, mc_stderr: float,
                          spreads_usd: list[float | None], open_interests: list[int | None],
                          event_integrity: tuple[bool, str],
                          exposure_after_fraction: float, units_planned: float,
                          units_used_today: int, duplicate_open_order: bool,
                          demo_only: bool = True, execution_ready: bool = True,
                          entry_price_usd: float | None = None) -> list[dict]:
    def g(name, passed, value, detail):
        return {"gate_name": name, "passed": bool(passed), "value": str(value), "detail": detail}

    fresh_problems = []
    if market_age_hours is None or not math.isfinite(market_age_hours) or market_age_hours > cfg.sla_market_h:
        fresh_problems.append(f"market age {market_age_hours}")
    if ratings_age_hours is None or not math.isfinite(ratings_age_hours) or ratings_age_hours > cfg.sla_stats_h:
        fresh_problems.append(f"ratings age {ratings_age_hours}")
    integrity_ok, integrity_detail = event_integrity

    gates = [
        g("FRESHNESS", not fresh_problems,
          f"market={market_age_hours:.3f}h ratings={ratings_age_hours:.3f}h"
          if market_age_hours is not None and ratings_age_hours is not None else "missing",
          f"quote <= {cfg.sla_market_h}h and ratings <= {cfg.sla_stats_h}h; "
          + ("both inputs inside SLA" if not fresh_problems else "problems: " + ", ".join(fresh_problems))),
        g("PROVENANCE", provenance_ok, provenance_ok,
          "kalshi_demo hashed batch + non-synthetic ratings rows with source_url/sha256/retrieved_at"
          + ("" if provenance_ok else "; refused: " + "; ".join(provenance_reasons or ["no evidence stored"]))),
        g("EDGE_VS_MARKET", edge_vs_market_ok(edge_prob, entry_price_usd, cfg), round(edge_prob, 4),
          f"{cfg.min_edge_prob} <= |p_model - p_ask| <= {cfg.max_model_market_gap} (edge must survive "
          f"the quote, not the mid; a larger gap is treated as model error); ask >= "
          f"${cfg.min_entry_price_usd} (tick-size noise guard)"
          + ("" if entry_price_usd is not None else "; ask not supplied")),
        g("EDGE_EV", ev_usd >= cfg.min_ev_per_contract_usd, round(ev_usd, 4),
          f"EV/contract must be >= ${cfg.min_ev_per_contract_usd} after fees"),
        g("AGREEMENT", disagreement <= cfg.max_estimator_disagreement, round(disagreement, 4),
          f"|p_MC - p_market_complement| <= {cfg.max_estimator_disagreement} (headline confidence)"),
        g("SAMPLE_MC", n_sims >= cfg.min_simulations and mc_stderr <= cfg.max_mc_stderr,
          f"n={n_sims} stderr={mc_stderr:.4f}",
          f"sims >= {cfg.min_simulations} and stderr <= {cfg.max_mc_stderr}"),
        g("LIQUIDITY",
          bool(spreads_usd) and all(s is not None and s <= cfg.max_market_spread_usd + 1e-9 for s in spreads_usd)
          and bool(open_interests) and all((oi or 0) >= cfg.min_market_open_interest for oi in open_interests),
          f"spreads={spreads_usd} oi={open_interests}",
          f"every leg spread <= ${cfg.max_market_spread_usd} and OI >= {cfg.min_market_open_interest}"),
        g("EVENT_INTEGRITY", integrity_ok, integrity_detail,
          "exactly two complementary legs from one event batch, both quoted, equal future close_time"),
        g("CONCENTRATION", exposure_after_fraction <= cfg.max_event_exposure_fraction,
          round(exposure_after_fraction, 4),
          f"event exposure incl. this order <= {cfg.max_event_exposure_fraction} of bankroll"),
    ]
    risk_ok = (demo_only and execution_ready and units_planned is not None and float(units_planned) > 0
               and float(units_used_today) + float(units_planned) <= cfg.max_daily_units
               and not duplicate_open_order)
    gates.append(g("RISK_LIMITS", risk_ok,
                   f"units={units_planned} used_today={units_used_today} dup={duplicate_open_order} "
                   f"execution_ready={execution_ready}",
                   "authenticated demo-only execution; 1-unit ladder; daily cap; idempotent client_order_id"))
    return gates


def gate_counterfactual(conn, cfg: Config) -> dict:
    """Which gate is the binding constraint, and what would repairing it buy?

    For every logged signal we replay its stored gate outcomes and ask: "if
    exactly this gate had passed (everything else unchanged), would the signal
    have cleared >=75% AND every hard gate?" This separates a data-pipeline gap
    (repairable by ingestion) from a genuinely thin edge, which must never be
    repaired by loosening a gate.

    Completeness mirrors decision_from_gates: exactly 10 distinct gates must be
    on file for a BET to be possible at all, so a partial gate list can never be
    "repaired" into a trade.

    Returns {"histogram": {n_pass: count}, "n_signals": int,
             "repairs": [{gate, unlockable, note}], "combos": [...],
             "already_bet": int, "incomplete_signals": int}
    """
    from collections import Counter

    signals = conn.execute("SELECT id, decision FROM signals ORDER BY id").fetchall()
    per_signal = []
    for s in signals:
        gates = {r["gate_name"]: bool(r["passed"]) for r in conn.execute(
            "SELECT gate_name, passed FROM validation_gates WHERE signal_id=?", (s["id"],))}
        per_signal.append((s["id"], s["decision"], gates))
    names = sorted({n for _, _, g in per_signal for n in g})
    hist = Counter(sum(1 for v in g.values() if v) for _, _, g in per_signal)
    incomplete = sum(1 for _, _, g in per_signal if len(g) != 10)

    def clears(gates: dict) -> bool:
        if len(gates) != 10:
            return False
        frac = sum(1 for v in gates.values() if v) / 10.0
        return frac >= cfg.min_gate_fraction and all(gates.get(h, False) for h in cfg.hard_gates)

    # Hard gates are NOT repair candidates. Listing "loosening RISK_LIMITS would
    # unlock 56 signals" is an invitation to disable the exact safety control the
    # gate exists for, so hard gates are reported separately as *blocks*, never
    # as repairs (PROVENANCE is excluded too: repairing it is an ingestion fix,
    # which the two-gate scenarios below model explicitly).
    hard_failures: dict = {h: 0 for h in cfg.hard_gates}
    for _sid, _decision, gates in per_signal:
        for h in hard_failures:
            if h in gates and not gates[h]:
                hard_failures[h] += 1

    repairs = []
    for name in names:
        if name in cfg.hard_gates:
            continue
        unlockable = 0
        for _sid, decision, gates in per_signal:
            if decision == "BET" or name not in gates or gates[name]:
                continue
            patched = dict(gates)
            patched[name] = True
            if clears(patched):
                unlockable += 1
        repairs.append({"gate": name, "unlockable": unlockable,
                        "note": ("data-pipeline repair (ingestion), never a threshold change"
                                 if name in ("PROVENANCE", "FRESHNESS", "LIQUIDITY", "EVENT_INTEGRITY")
                                 else "edge/geometry condition — do not loosen; improve the model")})
    for r in repairs:
        r["share_of_signals"] = (round(r["unlockable"] / len(per_signal), 3) if per_signal else 0.0)

    # Two-gate repairs: patch PROVENANCE (the only hard gate a data-pipeline fix
    # can legitimately repair) plus one other gate. Other hard gates are never
    # patched — forcing a safety gate is exactly the failure it exists to prevent.
    combos = []
    prov = "PROVENANCE" if "PROVENANCE" in names else None
    if prov:
        for name in names:
            if name in cfg.hard_gates:
                continue
            unlockable = 0
            for _sid, decision, gates in per_signal:
                if decision == "BET":
                    continue
                patched = dict(gates)
                patched[prov] = True
                patched[name] = True
                if clears(patched):
                    unlockable += 1
            combos.append({"repair": f"{prov} + {name}", "unlockable": unlockable})

    return {"n_signals": len(per_signal), "histogram": dict(sorted(hist.items())),
            "repairs": sorted(repairs, key=lambda r: -r["unlockable"]),
            "combos": sorted(combos, key=lambda c: -c["unlockable"]),
            "already_bet": sum(1 for _, d, _g in per_signal if d == "BET"),
            "incomplete_signals": incomplete,
            "hard_gate_failures": hard_failures,
            "gate_names": names, "hard_gates": list(cfg.hard_gates)}

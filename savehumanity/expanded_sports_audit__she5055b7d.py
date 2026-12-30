"""Expanded-sports (8-sport) coverage + trades<->positions audit — research-only.

Session arena/e5055b7d (claim #395), 2026-12-30. Complements, and deliberately
does NOT duplicate, the parallel lanes for the same owner ask:

* #376/#386/#387/#390/#391/#392/#393 — 8-sport registries/models + canonical
  categorization hunks (research-only PRs),
* #394 — registers NHL/soccer as a *betting* slate (SH-STRAT-007),
* #377 — ``position_guard_b682dfa8`` (binary-pair direction guard, pipeline),
* #388 — the ``cycle__sh9531e0ea`` BET-only/event-guard fix (in progress),
* #389 — defect: REJECT-linked resting orders + opposing LACIND exposure.

This module is the independent safety/evidence layer those lanes can share:

1. **Per-event outcome structure is derived, never assumed.** For any event the
   outcome set comes from *all* market rows carrying that ``event_ticker`` in
   the DB — not from the series name and not from the tickers that happen to
   have trades. Clean shapes only: ``BINARY_PAIR`` (exactly 2 non-tie legs) and
   ``THREE_WAY_DRAW`` (exactly 3 legs, exactly 1 tie/draw leg). Everything else
   (missing/duplicate legs, a tie leg in a 2-leg event, field/winner markets
   with >3 legs, single-leg props) is ``FIELD``/``SINGLE``/``UNKNOWN`` and is
   treated as *incomplete*: no complement equivalence is claimed. This is the
   #389 rule — "do not infer NO-A == YES-B from two tickers alone" — applied
   to soccer draws, golf fields and bout markets. (On the tracked DB this
   matters immediately: 76 of 79 soccer ``*GAME`` events are 3-leg, but the
   3 two-leg ones under the Soccer category are Argentine *basketball*
   ``KXARGLNBGAME`` rows; a series-name assumption would misprice both.)

2. **Payoff-set direction algebra.** On a *complete* outcome set, a trade's
   payoff set is ``YES-X -> {X}`` and ``NO-X -> outcomes - {X}``. Two trades:
   identical payoff sets = same direction (stacking), disjoint sets = mutually
   exclusive outcomes (opposing exposure), partial overlap = neither (the
   3-way case ``YES-home`` vs ``NO-away`` overlaps on the home outcome only).
   Binary ``YES-A == NO-B`` falls out of the same algebra; nothing is
   special-cased. On incomplete structures the payoff set is ``None``
   (UNRESOLVED) — fail closed.

3. **Strict trade<->signal correlation.** A trade *correlates* iff a signal
   row exists with ``decision == BET`` on the *same ticker* and *same side*.
   A resting order linked to a REJECT signal, or a side-flipped fill, is
   ``NON_CORRELATING`` even when it has a ``kalshi_order_id`` locally; remote
   fill/position correlation can only be proven by an authenticated read-only
   reconciliation (no credentials are read here).

4. **No-hedge predicate.** ``can_open_exposure`` allows a (hypothetical) new
   position only on a complete-structure event with *zero* open trades in the
   event. Any open trade — same direction or opposite — blocks. This module
   never places, cancels, offsets or hedges anything; it only classifies and
   blocks. Existing opposing/stacked exposure (however other agents' cycles
   created it) is flagged ``*_REVIEW_ONLY`` for human disposition (#389);
   emitting an offsetting order to "fix" it would itself be the hedge the
   owner forbids.

All DB access is through the caller's read-only connection (``db.connect_readonly``
in production; synthetic in-memory DBs in tests). No network, no Kalshi client
import, no writes of any kind.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

TIE_SUFFIXES = frozenset({"TIE", "DRAW"})

# ---------------------------------------------------------------------------
# 8-sport registry (evidence labels; counts are computed by coverage_audit)
# ---------------------------------------------------------------------------
# ``evidenced_series`` prefixes were verified against titles in the tracked DB
# (2026-12-30, base 568d324). ``game_series`` are the full-game/match-winner
# series whose resolutions would calibrate a slate. ``slate_candidate`` mirrors
# PR #394's own tiering (NHL + soccer GAME only); it is a *candidacy* label,
# not enablement — coverage_audit lists the blockers that keep every sport
# RESEARCH_ONLY on current evidence (no sourced ratings/codes, ~no liquid
# game quotes, no full-game resolutions).
SPORT_REGISTRY: tuple[dict, ...] = (
    {
        "key": "NHL", "label": "NHL (ice hockey)",
        "categories": ("NHL",), "league_labels": ("NHL",),
        "evidenced_series": ("KXNHL",),  # includes KXNHLGAME; prefixes must not overlap
        "game_series": ("KXNHLGAME",),
        "expected_structure": "BINARY_PAIR", "draw_possible": False,
        "model_family": "regulation goal-margin + OT/SO conversion (research ref)",
        "slate_candidate": True,
        "note": "Regulation draws resolve via OT/SO; Kalshi KXNHLGAME is a "
                "2-leg final-winner pair. Most KXNHL* rows are player/period props.",
    },
    {
        "key": "Soccer", "label": "Soccer (association football)",
        "categories": ("Soccer",),
        "league_labels": ("Soccer", "Premier League", "Bundesliga", "La Liga",
                          "Serie A", "Scottish Premiership"),
        "evidenced_series": ("KXEPL", "KXBUNDESLIGA", "KXLALIGA", "KXSERIEA",
                             "KXSCOTTISHPREM", "KXUAEPL", "KXSAUDIPL", "KXLIGAMX"),
        "game_series": (),  # derived at audit time: Soccer category, %GAME, non-esports
        "expected_structure": "THREE_WAY_DRAW", "draw_possible": True,
        "model_family": "bivariate Poisson 1X2 (research ref)",
        "slate_candidate": True,
        "note": "GAME events are 3-leg home/TIE/away (verified titles \"Tie is "
                "the result\"; 76/79 events on 2026-12-30). KXESOCCERGAME is "
                "esports and KXARGLNBGAME rows are basketball — structure is "
                "derived per event, never from the series name.",
    },
    {
        "key": "Tennis", "label": "Tennis",
        "categories": ("Tennis",), "league_labels": ("Tennis", "ATP", "WTA", "ITF"),
        "evidenced_series": ("KXITF", "KXSIXKINGSMATCH"),
        "game_series": ("KXITFMATCH", "KXITFWMATCH", "KXSIXKINGSMATCH"),
        "expected_structure": "BINARY_PAIR", "draw_possible": False,
        "model_family": "Elo + set/match logistic (research ref)",
        "slate_candidate": False,
        "note": "Competitors are athletes, not clubs: club-code/rating feeds "
                "for team sports do not apply. KXSIXKINGSMATCH sits in category "
                "\"Other\" on main (2 rows) until a categorization hunk lands.",
    },
    {
        "key": "Golf", "label": "Golf",
        "categories": ("Golf",), "league_labels": ("Golf", "PGA Tour"),
        "evidenced_series": ("KXPGATOUR",),
        "game_series": ("KXPGATOUR",),
        "expected_structure": "FIELD", "draw_possible": False,
        "model_family": "field softmax over entrant win rates (research ref)",
        "slate_candidate": False,
        "note": "Winner markets are multi-outcome fields; NO-X payoff is the "
                "whole rest of the field, so binary complement logic must "
                "never be applied. Only 1 evidenced row on 2026-12-30.",
    },
    {
        "key": "MMA", "label": "MMA / UFC",
        "categories": ("MMA", "UFC"), "league_labels": ("MMA", "UFC"),
        "evidenced_series": (),
        "game_series": (),
        "expected_structure": "BINARY_PAIR", "draw_possible": True,
        "model_family": "pair rating logistic (research ref)",
        "slate_candidate": False,
        "note": "NO_EVIDENCED_MARKETS: no UFC/MMA series or title exists in the "
                "tracked demo DB (2026-12-30). No ticker is invented here; "
                "revisit only when a series actually appears. Majority-draw "
                "settlement rules would need verification before any NO side.",
    },
    {
        "key": "Cricket", "label": "Cricket",
        "categories": ("Cricket",), "league_labels": ("Cricket",),
        "evidenced_series": ("KXT20MATCH", "KXODIMATCH", "KXWT20MATCH", "KXWODIMATCH"),
        "game_series": ("KXT20MATCH", "KXODIMATCH", "KXWT20MATCH", "KXWODIMATCH"),
        "expected_structure": "BINARY_PAIR", "draw_possible": False,
        "model_family": "limited-overs win prob from team totals (research ref)",
        "slate_candidate": False,
        "note": "Limited-overs match-winner pairs evidenced (T20/ODI/WT20). "
                "KXWODIMATCH (2 rows) is category \"Other\" on main. Test-match "
                "draws are out of scope for these series.",
    },
    {
        "key": "Boxing", "label": "Boxing",
        "categories": ("Boxing",), "league_labels": ("Boxing",),
        "evidenced_series": ("KXBOXING",),
        "game_series": ("KXBOXING",),
        "expected_structure": "BINARY_PAIR", "draw_possible": True,
        "model_family": "pair rating logistic, draw-aware (research ref)",
        "slate_candidate": False,
        "note": "8 evidenced bout-winner rows (" + '"X wins"' + ") in category "
                "\"Other\" on main. A majority draw would settle NO on both "
                "2-leg markets unless Kalshi rules say otherwise — VERIFY "
                "before pricing any NO side; sparse data + judging variance.",
    },
    {
        "key": "Rugby", "label": "Rugby (union)",
        "categories": ("Rugby",), "league_labels": ("Rugby", "Rugby Union", "Premiership Rugby"),
        "evidenced_series": ("KXPREMMATCH",),
        "game_series": ("KXPREMMATCH",),
        "expected_structure": "BINARY_PAIR", "draw_possible": True,
        "model_family": "margin Normal 3-way-aware (research ref)",
        "slate_candidate": False,
        "note": "4 evidenced Premiership Rugby rows in category \"Other\" on "
                "main (\"Northampton Saints wins\" etc.). Union draws are "
                "possible in the sport; market settlement rule is VERIFY.",
    },
)


def sport_by_key(key: str) -> dict | None:
    for spec in SPORT_REGISTRY:
        if spec["key"] == key:
            return spec
    return None


# ---------------------------------------------------------------------------
# Per-event outcome structure + payoff algebra (pure; no DB)
# ---------------------------------------------------------------------------
def _leg_suffix(ticker: str | None, event_ticker: str | None) -> str | None:
    """`KXNBAGAME-...-LAL` -> `LAL`, only as the trailing token of the leg.``"""
    if not ticker or not event_ticker or not ticker.startswith(event_ticker + "-"):
        return None
    suffix = ticker[len(event_ticker) + 1:]
    return suffix.upper() or None


def _is_tie_leg(row: dict, suffix: str) -> bool:
    if suffix in TIE_SUFFIXES:
        return True
    title = str(row.get("title") or "").strip().lower()
    return "tie is the result" in title


def derive_event_structure(event_markets) -> dict:
    """Outcome structure from ALL market rows of one event. Fail-closed.

    Returns {structure, outcomes (suffixes), tie_outcomes, complete, reason}.
    ``complete`` is True only for BINARY_PAIR / THREE_WAY_DRAW, the two shapes
    whose outcome set is provable from the rows themselves.
    """
    rows = [dict(r) for r in (event_markets or [])]
    if not rows:
        return {"structure": "UNKNOWN", "outcomes": [], "tie_outcomes": [],
                "complete": False, "reason": "no market rows for event"}
    event_ticker = rows[0].get("event_ticker")
    suffixes: list[str] = []
    tie_outcomes: list[str] = []
    for row in rows:
        suffix = _leg_suffix(row.get("ticker"), row.get("event_ticker") or event_ticker)
        if suffix is None:
            return {"structure": "UNKNOWN", "outcomes": [], "tie_outcomes": [],
                    "complete": False,
                    "reason": f"leg suffix unresolvable for {row.get('ticker')!r}"}
        if suffix in suffixes:
            return {"structure": "UNKNOWN", "outcomes": [], "tie_outcomes": [],
                    "complete": False, "reason": f"duplicate leg suffix {suffix}"}
        suffixes.append(suffix)
        if _is_tie_leg(row, suffix):
            tie_outcomes.append(suffix)
    n = len(suffixes)
    if n == 1:
        return {"structure": "SINGLE", "outcomes": suffixes, "tie_outcomes": tie_outcomes,
                "complete": False, "reason": "single-leg market; complement set unknown"}
    if n == 2 and not tie_outcomes:
        return {"structure": "BINARY_PAIR", "outcomes": suffixes, "tie_outcomes": [],
                "complete": True, "reason": "exactly two non-tie legs"}
    if n == 2 and tie_outcomes:
        return {"structure": "UNKNOWN", "outcomes": suffixes, "tie_outcomes": tie_outcomes,
                "complete": False,
                "reason": "tie leg present but a team leg is missing (incomplete 3-way)"}
    if n == 3 and len(tie_outcomes) == 1:
        return {"structure": "THREE_WAY_DRAW", "outcomes": suffixes,
                "tie_outcomes": tie_outcomes, "complete": True,
                "reason": "exactly three legs incl. exactly one tie/draw leg"}
    if n == 3:
        return {"structure": "FIELD", "outcomes": suffixes, "tie_outcomes": [],
                "complete": False,
                "reason": "three non-tie legs: field completeness unprovable from rows alone"}
    return {"structure": "FIELD", "outcomes": suffixes, "tie_outcomes": tie_outcomes,
            "complete": False,
            "reason": f"{n} legs (field/winner market): complement set unprovable from rows alone"}


def payoff_set(side: str | None, suffix: str | None, structure: dict) -> frozenset | None:
    """Payoff outcomes for one (leg, side), or None when unprovable.

    YES-X pays on {X}; NO-X pays on the complement *only* when the outcome
    set is provably complete. Unknown side/suffix/structure -> None.
    """
    if not structure or not structure.get("complete"):
        return None
    outcomes = frozenset(structure.get("outcomes") or ())
    s = str(side or "").strip().lower()
    if suffix not in outcomes or s not in ("yes", "no"):
        return None
    return frozenset([suffix]) if s == "yes" else (outcomes - {suffix})


def classify_payoff_pair(a: frozenset | None, b: frozenset | None) -> str:
    """Relation between two payoff sets: SAME / OPPOSING / PARTIAL_OVERLAP / UNRESOLVED."""
    if a is None or b is None:
        return "UNRESOLVED"
    if a == b:
        return "SAME"
    if a.isdisjoint(b):
        return "OPPOSING"
    return "PARTIAL_OVERLAP"


def classify_event_exposure(event_ticker: str, event_markets, open_trades) -> dict:
    """Classify all open trades of one event. REVIEW_ONLY flags never emit orders.

    Flags: SINGLE, SAME_DIRECTION_STACK, OPPOSING_EXPOSURE_REVIEW_ONLY,
    PARTIAL_OVERLAP_REVIEW_ONLY, UNRESOLVED_EXPOSURE_REVIEW_ONLY.
    """
    structure = derive_event_structure(event_markets)
    trades = [dict(t) for t in (open_trades or [])]
    enriched = []
    notations = []
    for t in trades:
        suffix = _leg_suffix(t.get("ticker"), event_ticker)
        pay = payoff_set(t.get("side"), suffix, structure) if suffix else None
        enriched.append({"trade_id": t.get("id"), "ticker": t.get("ticker"),
                         "side": t.get("side"), "suffix": suffix,
                         "payoff": sorted(pay) if pay is not None else None,
                         "units": t.get("units")})
        notations.append(pay)
    flags: list[str] = []
    relations: list[str] = []
    if len(trades) > 1:
        for i in range(len(notations)):
            for j in range(i + 1, len(notations)):
                relations.append(classify_payoff_pair(notations[i], notations[j]))
        if "OPPOSING" in relations:
            flags.append("OPPOSING_EXPOSURE_REVIEW_ONLY")
        if "PARTIAL_OVERLAP" in relations:
            flags.append("PARTIAL_OVERLAP_REVIEW_ONLY")
        if "UNRESOLVED" in relations:
            flags.append("UNRESOLVED_EXPOSURE_REVIEW_ONLY")
        if relations and all(r == "SAME" for r in relations):
            flags.append("SAME_DIRECTION_STACK")
    elif len(trades) == 1 and notations[0] is None and structure["structure"] not in ("SINGLE",):
        # A lone NO-side (or unknown-leg) trade whose complement is unprovable:
        # direction itself is unresolved, even with nothing to compare against.
        flags.append("UNRESOLVED_EXPOSURE_REVIEW_ONLY")
    if not flags:
        flags.append("SINGLE")
    return {"event_ticker": event_ticker, "structure": structure["structure"],
            "outcomes": structure["outcomes"], "complete": structure["complete"],
            "structure_reason": structure["reason"], "flags": flags,
            "relations": relations,
            "trades": enriched,
            "total_units": round(sum(float(t.get("units") or 0) for t in trades), 4),
            "hedge_orders_emitted": 0}


def can_open_exposure(event_markets, open_trades, candidate_ticker: str,
                      candidate_side: str, *, signal_decision: str | None = None) -> dict:
    """Predicate ONLY: may a hypothetical new position open in this event?

    Allowed iff the event structure is provably complete, the event carries
    zero open trades (any open trade blocks — no stacking, no hedging leg),
    the candidate leg is one of the event outcomes, and (when supplied) the
    correlating signal decision is BET. This function places nothing.
    """
    structure = derive_event_structure(event_markets)
    reasons: list[str] = []
    if not structure["complete"]:
        reasons.append(f"structure {structure['structure']} incomplete: {structure['reason']}")
    open_trades = list(open_trades or [])
    if open_trades:
        reasons.append(
            f"{len(open_trades)} open trade(s) in event — second position blocked "
            "(no stacking, no hedging leg)")
    event_ticker = None
    rows = list(event_markets or [])
    if rows:
        event_ticker = dict(rows[0]).get("event_ticker")
    suffix = _leg_suffix(candidate_ticker, event_ticker) if event_ticker else None
    if suffix is None or suffix not in structure["outcomes"]:
        reasons.append(f"candidate leg {candidate_ticker!r} is not an outcome of the event")
    if str(candidate_side or "").strip().lower() not in ("yes", "no"):
        reasons.append(f"candidate side {candidate_side!r} not in (yes, no)")
    if signal_decision is not None and signal_decision != "BET":
        reasons.append(f"correlating signal decision is {signal_decision}, not BET")
    return {"allowed": not reasons, "reasons": reasons,
            "structure": structure["structure"], "candidate_suffix": suffix,
            "orders_placed": 0}


# ---------------------------------------------------------------------------
# Trade <-> signal correlation (pure)
# ---------------------------------------------------------------------------
def classify_trade_correlation(trade: dict, signal: dict | None) -> dict:
    """CORRELATING iff signal exists, decision BET, same ticker, same side.

    ``has_kalshi_order_id`` is reported as local evidence only;
    ``remote_verified`` is always False here (offline audit): only an
    authenticated read-only fills/positions reconciliation can prove the
    exchange-side position (#389 step 2).
    """
    reasons: list[str] = []
    if signal is None:
        reasons.append("NO_SIGNAL_ROW")
    else:
        if signal.get("decision") != "BET":
            reasons.append(f"SIGNAL_NOT_BET:{signal.get('decision')}")
        if (signal.get("ticker") or "") != (trade.get("ticker") or ""):
            reasons.append("TICKER_MISMATCH")
        if str(signal.get("side") or "").lower() != str(trade.get("side") or "").lower():
            reasons.append("SIDE_MISMATCH")
    return {"trade_id": trade.get("id"), "ticker": trade.get("ticker"),
            "side": trade.get("side"), "status": trade.get("status"),
            "signal_id": trade.get("signal_id"),
            "classification": "CORRELATING" if not reasons else "NON_CORRELATING",
            "reasons": reasons,
            "has_kalshi_order_id": bool(trade.get("kalshi_order_id")),
            "remote_verified": False}


# ---------------------------------------------------------------------------
# Read-only DB audits
# ---------------------------------------------------------------------------
def _rows(conn, sql: str, params=()) -> list[dict]:
    try:
        return [dict(r) for r in conn.execute(sql, params).fetchall()]
    except Exception as exc:  # missing table/column in a synthetic DB: fail soft, labelled
        return [{"_error": f"{type(exc).__name__}: {exc}"}]


def _scalar(conn, sql: str, params=()):
    rows = _rows(conn, sql, params)
    if not rows or "_error" in rows[0]:
        return None
    return next(iter(rows[0].values()))


def _soccer_game_series(conn) -> list[str]:
    """Soccer-category %GAME series present in markets, minus esports (KXES*)."""
    rows = _rows(conn, "SELECT DISTINCT series_ticker FROM markets WHERE category='Soccer' "
                       "AND series_ticker LIKE '%GAME' AND series_ticker NOT LIKE 'KXES%'")
    return sorted(r["series_ticker"] for r in rows if r.get("series_ticker"))


def coverage_audit(conn) -> dict:
    """Per-sport coverage evidence + research-only readiness blockers (read-only)."""
    soccer_games = _soccer_game_series(conn)
    sports: dict[str, dict] = {}
    for spec in SPORT_REGISTRY:
        key = spec["key"]
        game_series = soccer_games if key == "Soccer" else list(spec["game_series"])
        prefixes = list(spec["evidenced_series"])
        markets_n = 0
        for prefix in prefixes:
            n = _scalar(conn, "SELECT COUNT(*) FROM markets WHERE series_ticker LIKE ?",
                        (prefix + "%",))
            markets_n += int(n or 0)
        if key == "Soccer":
            markets_n = int(_scalar(conn, "SELECT COUNT(*) FROM markets WHERE category='Soccer'") or 0)
        game_markets = 0
        game_events = 0
        two_sided = 0
        if game_series:
            ph = ",".join("?" * len(game_series))
            game_markets = int(_scalar(
                conn, f"SELECT COUNT(*) FROM markets WHERE series_ticker IN ({ph})", game_series) or 0)
            game_events = int(_scalar(
                conn, f"SELECT COUNT(DISTINCT event_ticker) FROM markets "
                      f"WHERE series_ticker IN ({ph})", game_series) or 0)
            two_sided = int(_scalar(
                conn, f"SELECT COUNT(*) FROM markets WHERE series_ticker IN ({ph}) "
                      f"AND yes_bid > 0 AND yes_ask > 0 AND yes_ask < 1", game_series) or 0)
        resolutions = 0
        if game_series:
            ph = ",".join("?" * len(game_series))
            resolutions = int(_scalar(
                conn, f"SELECT COUNT(*) FROM market_resolutions WHERE series_ticker IN ({ph})",
                game_series) or 0)
        ratings_rows = 0
        abbrev_rows = 0
        for label in spec["league_labels"]:
            ratings_rows += int(_scalar(
                conn, "SELECT COUNT(*) FROM team_stats WHERE league=?", (label,)) or 0)
            abbrev_rows += int(_scalar(
                conn, "SELECT COUNT(*) FROM team_abbreviations WHERE league=?", (label,)) or 0)
        trades_n = 0
        for label in spec["league_labels"]:
            trades_n += int(_scalar(
                conn, "SELECT COUNT(*) FROM trades WHERE category=? OR league=?",
                (label, label)) or 0)
        blockers: list[str] = []
        if markets_n == 0:
            blockers.append("NO_EVIDENCED_MARKETS")
        if game_markets and two_sided == 0:
            blockers.append("NO_LIQUID_GAME_MARKETS (no two-sided full-game quotes)")
        if not game_markets:
            blockers.append("NO_FULL_GAME_MARKETS_EVIDENCED")
        if game_markets and resolutions == 0:
            blockers.append("NO_FULL_GAME_RESOLUTIONS (uncalibrated)")
        if ratings_rows == 0:
            blockers.append("NO_SOURCED_TEAM_RATINGS")
        team_sport = key in ("NHL", "Soccer", "Cricket", "Rugby")
        if team_sport and abbrev_rows == 0:
            blockers.append("NO_SOURCED_CLUB_CODES")
        if not spec["slate_candidate"]:
            blockers.append("NOT_A_SLATE_CANDIDATE (research tier)")
        sports[key] = {
            "label": spec["label"], "expected_structure": spec["expected_structure"],
            "draw_possible": spec["draw_possible"], "model_family": spec["model_family"],
            "slate_candidate": spec["slate_candidate"],
            "evidenced_series_prefixes": prefixes,
            "game_series": game_series,
            "markets": markets_n, "game_markets": game_markets,
            "game_events": game_events, "two_sided_game_markets": two_sided,
            "game_resolutions": resolutions,
            "team_stats_rows": ratings_rows, "club_code_rows": abbrev_rows,
            "trades": trades_n,
            "verdict": "RESEARCH_ONLY",
            "blockers": blockers,
            "note": spec["note"],
        }
    return {"sports": sports, "orders_placed": 0, "hedge_orders_emitted": 0,
            "remote_positions_verified": False}


def audit_trades_positions(conn) -> dict:
    """Correlate every trade to its signal + classify per-event open exposure.

    Read-only. Flagged events are REVIEW_ONLY: this audit emits no cancelling
    or offsetting orders (that would be hedging other agents' positions).
    """
    from .db import OPEN_TRADE_STATUSES, open_status_sql

    trades = _rows(conn, "SELECT * FROM trades ORDER BY id")
    signals = {r["id"]: r for r in _rows(
        conn, "SELECT id,ticker,side,decision FROM signals")
        if "id" in r}
    per_trade = []
    for t in trades:
        if "_error" in t:
            return {"error": t["_error"], "orders_placed": 0, "hedge_orders_emitted": 0}
        per_trade.append(classify_trade_correlation(t, signals.get(t.get("signal_id"))))
    open_rows = _rows(conn, "SELECT * FROM trades WHERE " + open_status_sql(column="status"),
                      OPEN_TRADE_STATUSES)
    by_event: dict[str, list[dict]] = {}
    for t in open_rows:
        if "_error" in t:
            continue
        mkt = _rows(conn, "SELECT event_ticker FROM markets WHERE ticker=?", (t.get("ticker"),))
        event_ticker = (mkt[0].get("event_ticker") if mkt and "_error" not in mkt[0] else None)
        by_event.setdefault(event_ticker or f"<no-market:{t.get('ticker')}>", []).append(t)
    events: dict[str, dict] = {}
    flag_counts: dict[str, int] = {}
    for event_ticker, ets in sorted(by_event.items()):
        if event_ticker.startswith("<no-market:"):
            cls = {"event_ticker": event_ticker, "structure": "UNKNOWN",
                   "outcomes": [], "complete": False,
                   "structure_reason": "traded ticker has no market row",
                   "flags": ["UNRESOLVED_EXPOSURE_REVIEW_ONLY"], "relations": [],
                   "trades": [{"trade_id": t.get("id"), "ticker": t.get("ticker"),
                               "side": t.get("side"), "suffix": None, "payoff": None,
                               "units": t.get("units")} for t in ets],
                   "total_units": round(sum(float(t.get("units") or 0) for t in ets), 4),
                   "hedge_orders_emitted": 0}
        else:
            event_markets = _rows(conn, "SELECT * FROM markets WHERE event_ticker=?",
                                  (event_ticker,))
            cls = classify_event_exposure(event_ticker, event_markets, ets)
        events[event_ticker] = cls
        for f in cls["flags"]:
            flag_counts[f] = flag_counts.get(f, 0) + 1
    non_correlating = [p for p in per_trade if p["classification"] == "NON_CORRELATING"]
    open_ids = {t.get("id") for t in open_rows if "_error" not in t}
    return {
        "trades_total": len(per_trade),
        "open_trades": len(open_rows),
        "correlating": len(per_trade) - len(non_correlating),
        "non_correlating": len(non_correlating),
        "non_correlating_open_ids": sorted(p["trade_id"] for p in non_correlating
                                           if p["trade_id"] in open_ids),
        "non_correlating_ids": sorted(p["trade_id"] for p in non_correlating),
        "per_trade": per_trade,
        "events": events,
        "flag_counts": flag_counts,
        "orders_placed": 0,
        "hedge_orders_emitted": 0,
        "remote_positions_verified": False,
        "note": ("Local correlation only. Remote fills/positions need an "
                 "authenticated read-only reconciliation (#389); flagged "
                 "exposure is for human disposition — never auto-hedged."),
    }


# ---------------------------------------------------------------------------
# CLI (read-only)
# ---------------------------------------------------------------------------
def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="8-sport coverage + trades<->positions audit (read-only; "
                    "places/cancels/hedges nothing)")
    parser.add_argument("--db", default="data/savehumanity.db")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of a summary")
    args = parser.parse_args(argv)
    from .db import connect_readonly

    conn = connect_readonly(Path(args.db))
    try:
        report = {"coverage": coverage_audit(conn),
                  "trades_positions": audit_trades_positions(conn)}
    finally:
        conn.close()
    if args.json:
        print(json.dumps(report, indent=2, default=str))
        return 0
    cov = report["coverage"]["sports"]
    print("8-sport coverage audit (RESEARCH_ONLY everywhere on current evidence)")
    for key in cov:
        s = cov[key]
        print(f"- {key}: markets={s['markets']} game_markets={s['game_markets']} "
              f"events={s['game_events']} two_sided={s['two_sided_game_markets']} "
              f"resolutions={s['game_resolutions']} ratings={s['team_stats_rows']} "
              f"codes={s['club_code_rows']} trades={s['trades']} "
              f"blockers={'; '.join(s['blockers'])}")
    tp = report["trades_positions"]
    print(f"\ntrades: total={tp['trades_total']} open={tp['open_trades']} "
          f"correlating={tp['correlating']} non_correlating={tp['non_correlating']} "
          f"(open ids {tp['non_correlating_open_ids']})")
    print(f"event flags: {tp['flag_counts']}")
    for ev, cls in tp["events"].items():
        if cls["flags"] != ["SINGLE"]:
            print(f"- {ev}: {cls['structure']} {cls['flags']} units={cls['total_units']}")
    print("orders_placed=0 hedge_orders_emitted=0 remote_positions_verified=False")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Expanded sports coverage registry + cross-agent position guard + research models.

Session arena/145520e3 (2026-12-30). This module is the single source of
truth for the eight requested expansions (NHL, soccer, tennis, golf, MMA,
cricket, boxing, rugby) on top of the five leagues the system already
trades (NBA/NFL/NCAA x3). It exists because coverage facts were previously
scattered — and had drifted: ``config.series_categories`` knew NHL/soccer/
tennis/cricket prefixes, but ``kalshi_markets.LEAGUE_PREFIXES``,
``SPORTS_FULLGAME_SERIES``, ESPN ``SPORT_MAP``/``ESPN_TIERB_LEAGUES`` and
``market_slate.GAME_SERIES_LEAGUE`` only covered the original five leagues,
so the new sports were ingested (if at all) only via the crowded global
listing and could never be modelled or settled per-series.

Evidence standard (unchanged repo rule): every series below was verified
against titles already stored in ``data/savehumanity.db`` on 2026-12-30
(read-only audit; counts in the per-sport notes). NO ticker is fetched on
a guess — a wrong series name returns zero rows, never wrong rows, and
MMA (zero stored rows at audit time) is covered by Kalshi's own Sports
/event discovery instead of an invented ``KXUFC...`` fetch.

Tiers — what "coverage" means per sport:
  * ``slate``    : two-leg moneyline whose legs are complementary; eligible
                   for the market-slate path under the EXISTING hard gates
                   (PROVENANCE/RISK_LIMITS/AGREEMENT/EDGE...). Only NHL
                   qualifies today, and only through those gates — this
                   module relaxes nothing.
  * ``research`` : collected per-series (open + settled sweeps), categorized
                   and league-labelled, priced only by the pure research
                   models below. NO strategy emits orders for these sports
                   until a model + sourced ratings feed exist and a frozen
                   pre-registration promotes them (the category-expansion
                   precedent: collect first, promote on evidence).

Structures differ and that decides the tier — the slate path assumes
exactly two complementary legs and a continuous margin:
  * soccer ``*GAME`` events have THREE legs (home / TIE / away), so a
    binary win-probability model would silently misprice draws;
  * golf ``KXPGATOUR`` is an outright field (one leg per golfer), not a
    head-to-head;
  * tennis/cricket match winners are two-leg but have no team_stats
    ratings rows (players / variable-length codes), so the margin model
    has no sourced inputs;
  * MMA/boxing/rugby are two-leg head-to-heads with no sourced ratings or
    club-code feed yet.

Anti-hedge / cross-agent guard (user instruction, 2026-12-30: other
agents may have placed trades this session is unaware of; any trade
placed must correlate with the position already held — never hedge):
  * ``position_block_reason`` refuses a NEW order on any event that
    already has ANY open trade (either leg, either side, any strategy,
    any agent). One event = at most one open position, full stop: a
    second order on the same event is necessarily either a duplicate of
    the existing thesis or a hedge/offset against it, and both are
    blocked before gates or order entry see it.
  * ``audit_open_positions`` is a READ-ONLY report over the open book:
    it flags duplicate, correlated-duplicate and hedge/offset clusters
    so the owner/integration agent can review them. It never cancels,
    sells, hedges or places anything.
This module places no orders and writes nothing itself (the DB wrappers
only SELECT).
"""
from __future__ import annotations

import math
from typing import Iterable, Mapping

# ---------------------------------------------------------------------------
# Registry (verified against data/savehumanity.db titles, 2026-12-30)
# ---------------------------------------------------------------------------
# "match_series": per-series match-winner series fetched explicitly so the
# global newest-first listing cannot crowd them out (the KXNBAGAME lesson).
# "prop_series": headline player/team prop series, same treatment.
# Counts below are stored-row counts at audit time (lower bounds — the
# global listing is capped, which is exactly the crowding problem).
SPORTS_COVERAGE: dict[str, dict] = {
    "NHL": {
        "leagues": ("NHL",),
        "match_series": ("KXNHLGAME",),
        "prop_series": ("KXNHLGOAL", "KXNHLPTS", "KXNHLAST", "KXNHLSAVE",
                        "KXNHLFIRSTGOAL"),
        "structure": "two_leg_moneyline",
        "tier": "slate",
        "espn_sport_key": "NHL",  # collectors.SPORT_MAP: hockey/nhl
        "db_evidence": "KXNHLGAME 44 rows = 22 events x 2 complementary legs "
                       "('Anaheim wins'); all KXNHL* props 3,578 rows; "
                       "35 NHL prop resolutions already stored.",
        "notes": "Slate-shaped (2 legs, 3-letter codes in the event ticker). "
                 "Goal-margin SD must NOT fall back to the basketball "
                 "default 12.0 — see estimators.MARGIN_SD['NHL'] (flagged "
                 "VERIFY, to be measured from ESPN finals).",
    },
    "Soccer": {
        "leagues": ("EPL", "La Liga", "Serie A", "Bundesliga", "Liga MX",
                    "Saudi Pro League"),
        "match_series": ("KXBUNDESLIGAGAME", "KXLALIGAGAME", "KXLALIGA2GAME",
                         "KXSERIEAGAME", "KXSERIECGAME", "KXLIGAMXGAME",
                         "KXSAUDIPLGAME", "KXUAEPLGAME", "KXISRPLGAME",
                         "KXEFLL1GAME", "KXEFLL2GAME", "KXSCOTTISHPREMGAME",
                         "KXTHAIL1GAME", "KXBOTOLAGAME", "KXALEAGUEGAME",
                         "KXALEAGUEWGAME", "KXARGLNBGAME",
                         "KXLIGAPORTUGALGAME", "KXLIGAPORTUGAL2GAME"),
        "prop_series": ("KXEPLGOAL", "KXEPLAST", "KXEPLFIRSTGOAL",
                        "KXEPLTOTAL", "KXEPLBTTS"),
        "structure": "three_way_incl_tie",  # verified: home / TIE / away legs
        "tier": "research",
        "espn_sport_key": "EPL",  # soccer/eng.1 — Tier-B calibration only
        "db_evidence": "2,368 Soccer-category rows; e.g. KXBUNDESLIGAGAME "
                       "30 rows = 10 events x 3 legs incl. 'Tie is the "
                       "result'. No KXEPLGAME moneyline series exists in "
                       "the stored universe (EPL exposure is props/spreads/"
                       "exact-score), verified by title search.",
        "notes": "NOT slate-eligible: the 2-leg slate would misread the TIE "
                 "leg. Correct research model is a 3-way Poisson (below). "
                 "EPL Tier-B games feed calibration only; the binary "
                 "estimator_a ignores draw mass for soccer (flagged).",
    },
    "Tennis": {
        "leagues": ("Tennis",),
        "match_series": ("KXITFMATCH", "KXITFWMATCH"),
        "prop_series": (),
        "structure": "two_leg_match_winner",  # + set-winner side markets
        "tier": "research",
        "espn_sport_key": None,  # ESPN tennis scoreboard shape != standings model
        "db_evidence": "KXITFMATCH 80 + KXITFWMATCH 58 rows, 2 legs per "
                       "match ('<player> wins'); set-winner/doubles side "
                       "series also stored.",
        "notes": "Leg suffixes are player-name fragments, not club codes, "
                 "and there are no player ratings rows — research model "
                 "(point->game->set->match) below prices them, no orders.",
    },
    "Golf": {
        "leagues": ("PGA Tour",),
        "match_series": ("KXPGATOUR",),
        "prop_series": (),
        "structure": "outright_field",  # one leg per golfer per tournament
        "tier": "research",
        "espn_sport_key": None,  # leaderboard shape != head-to-head scoreboard
        "db_evidence": "KXPGATOUR stored row 'Masters Tournament: Brooks "
                       "Koepka wins' (global listing captured only 1 leg "
                       "of the field — per-series fetch fixes that).",
        "notes": "Outright winner pricing is a field model (softmax over "
                 "per-golfer strengths, below), never a 2-leg slate.",
    },
    "MMA": {
        "leagues": ("MMA",),
        "match_series": (),  # NOTHING verified — see discovery note
        "prop_series": (),
        "structure": "two_leg_head_to_head",  # expected when listed
        "tier": "research",
        "espn_sport_key": None,
        "db_evidence": "ZERO MMA/UFC series in the stored demo universe "
                       "at audit time (title + series search).",
        "notes": "No ticker is guessed. Coverage arrives via Kalshi /events "
                 "category='Sports' discovery in ingest_research_markets "
                 "the moment Kalshi lists a fight series; the UFC/MMA "
                 "token heuristic in config.categorize_series labels it "
                 "'MMA' until a title-verified prefix wave promotes exact "
                 "series into this registry.",
    },
    "Cricket": {
        "leagues": ("Cricket",),
        "match_series": ("KXT20MATCH", "KXODIMATCH", "KXWT20MATCH"),
        "prop_series": (),
        "structure": "two_leg_match_winner",
        "tier": "research",
        "espn_sport_key": None,
        "db_evidence": "KXT20MATCH 36 + KXODIMATCH 22 + KXWT20MATCH 12 "
                       "rows, 2 legs per match ('Hobart Hurricanes wins').",
        "notes": "Event-ticker codes are variable-length glued fragments "
                 "(HHUBH, BLUSTRSVRCMT) — split_codes cannot resolve them "
                 "unambiguously, titles carry the names. Research only "
                 "until a sourced team/code feed exists.",
    },
    "Boxing": {
        "leagues": ("Boxing",),
        "match_series": ("KXBOXING",),
        "prop_series": (),
        "structure": "two_leg_head_to_head",
        "tier": "research",
        "espn_sport_key": None,
        "db_evidence": "KXBOXING 8 rows = 4 fights x 2 legs "
                       "('Kazuto Ioka wins').",
        "notes": "Fighter head-to-head: Elo-logistic research pricing "
                 "(below). No sourced ratings feed yet — no orders.",
    },
    "Rugby": {
        "leagues": ("Premiership Rugby",),
        "match_series": ("KXPREMMATCH",),
        "prop_series": (),
        "structure": "two_leg_moneyline_observed",
        "tier": "research",
        "espn_sport_key": None,  # standings stat names unverified — see doc
        "db_evidence": "KXPREMMATCH 4 rows = 2 matches x 2 legs "
                       "('Bristol Bears wins', 'Northampton Saints wins') "
                       "— Premiership Rugby clubs (VERIFY competition "
                       "label against a live series payload).",
        "notes": "2-leg in the stored universe (no draw leg observed — do "
                 "not assume one exists or not; verify when the series "
                 "has more events). No sourced ratings/codes feed yet.",
    },
}

# Derived tuples — computed from the registry so the modules that ingest
# can never drift from it.
EXPANDED_MATCH_SERIES: tuple[str, ...] = tuple(
    dict.fromkeys(s for spec in SPORTS_COVERAGE.values() for s in spec["match_series"]))
EXPANDED_PROP_SERIES: tuple[str, ...] = tuple(
    dict.fromkeys(s for spec in SPORTS_COVERAGE.values() for s in spec["prop_series"]))
# The only new SLATE-shaped (exactly two complementary legs) series.
SLATE_EXPANSION_SERIES: tuple[str, ...] = tuple(
    s for spec in SPORTS_COVERAGE.values() if spec["tier"] == "slate"
    for s in spec["match_series"])
# Series whose events are known two-leg complementary moneylines: only for
# these may YES-on-A/NO-on-B be read as the same economic direction.
TWO_LEG_SERIES: frozenset[str] = frozenset(
    s for spec in SPORTS_COVERAGE.values()
    if spec["structure"].startswith("two_leg")
    for s in spec["match_series"]) | frozenset({
        # pre-existing slate leagues (market_slate.GAME_SERIES_LEAGUE)
        "KXNBAGAME", "KXNFLGAME", "KXNCAAFGAME",
        "KXNCAAMBGAME", "KXNCAAWBGAME", "KXNCAAGAME", "KXNCAAWGAME"})

REQUESTED_SPORTS: tuple[str, ...] = tuple(SPORTS_COVERAGE.keys())


def coverage_summary() -> dict:
    """Registry snapshot for pipeline summaries / reports (no I/O)."""
    return {sport: {"tier": spec["tier"], "structure": spec["structure"],
                    "match_series": list(spec["match_series"]),
                    "prop_series": list(spec["prop_series"]),
                    "espn_sport_key": spec["espn_sport_key"]}
            for sport, spec in SPORTS_COVERAGE.items()}


# ---------------------------------------------------------------------------
# Cross-agent position guard + read-only audit
# ---------------------------------------------------------------------------
# Open statuses are read from savehumanity.db when available (single source
# of truth); the literal fallback keeps this module importable standalone.
_FALLBACK_OPEN_STATUSES = ("pending", "accepted", "open", "resting", "matched",
                           "executed", "filled", "placed", "placed_local")


def _open_statuses() -> set[str]:
    try:
        from .db import OPEN_TRADE_STATUSES
        return set(OPEN_TRADE_STATUSES)
    except Exception:
        return set(_FALLBACK_OPEN_STATUSES)


def event_base_for_ticker(ticker: str | None) -> str | None:
    """Event key for a market ticker: strip the trailing leg ('-LAL').

    ``KXNBAGAME-26DEC29MIADAL-MIA`` -> ``KXNBAGAME-26DEC29MIADAL``. A ticker
    with no leg separator is its own key. Used only as a fallback when a
    trade's market row carries no event_ticker (e.g. placed by another
    agent through a path that did not link markets).
    """
    t = str(ticker or "").strip()
    if not t or "-" not in t:
        return t or None
    return t.rsplit("-", 1)[0]


def _leg_of(ticker: str | None, event_base: str | None) -> str | None:
    t = str(ticker or "")
    if event_base and t.startswith(event_base + "-"):
        return t[len(event_base) + 1:].upper() or None
    if "-" in t:
        return t.rsplit("-", 1)[1].upper() or None
    return None


def _economic_sign(side: str | None, leg: str | None) -> int | None:
    """+1 = long `leg`, -1 = short `leg` (long the complement in a 2-leg event).

    Only meaningful for two-leg complementary events: there, NO on leg B is
    the same economic bet as YES on leg A. Returns None (no inference) for
    unknown sides/legs — callers must not guess direction outside 2-leg
    structures (soccer NO-on-a-team includes the draw).
    """
    s = str(side or "").strip().lower()
    if not leg or s not in ("yes", "no"):
        return None
    return 1 if s == "yes" else -1


def _norm_trade(row: Mapping) -> dict:
    ticker = row.get("ticker")
    event = row.get("event_ticker") or event_base_for_ticker(ticker)
    return {"id": row.get("id"), "ticker": ticker,
            "side": str(row.get("side") or "").lower() or None,
            "status": row.get("status"), "contracts": row.get("contracts"),
            "event_ticker": event, "leg": _leg_of(ticker, event),
            "strategy_id": row.get("strategy_id")}


def _is_open(row: Mapping, open_statuses: set[str]) -> bool:
    st = row.get("status")
    return st is None or str(st).lower() in open_statuses


def audit_open_positions(trades_or_conn, legs_by_event: Mapping | None = None) -> dict:
    """Read-only audit of the open book. NEVER places/cancels/hedges anything.

    Accepts either a DB connection (SELECTs only: open trades joined to
    markets for event/leg resolution, plus per-event leg counts) or an
    iterable of trade dicts (keys: ticker, side, optional status/id/
    event_ticker/contracts/strategy_id).

    Returns {"open_trades", "events", "conflicts", "ok_events", ...} where
    each conflict is one of:
      * duplicate_same_position — same ticker+side open more than once
        (e.g. executed + resting duplicates from parallel agents);
      * correlated_duplicate — >1 open trade on one 2-leg event, all the
        SAME economic direction (YES on A plus NO on B): the thesis is
        already held; a second order doubles it;
      * hedge_or_offset — >1 open trade on one 2-leg event with MIXED
        economic directions (YES on A plus YES on B, or YES+NO on A):
        the book is hedging/offsetting itself. This is the pattern the
        owner instructed this system never to create;
      * multiple_open_unclassified — >1 open trade on one event whose
        structure is not a known 2-leg complement (e.g. 3-way soccer):
        direction cannot be inferred, so no hedge/correlation claim is
        made either way — flagged for human review.
    A single open trade on an event is "ok": it correlates with its own
    signal/position record and needs nothing.
    """
    open_statuses = _open_statuses()
    legs_source = dict(legs_by_event or {})
    if hasattr(trades_or_conn, "execute"):  # DB connection: SELECT-only
        conn = trades_or_conn
        from .db import OPEN_TRADE_STATUSES, open_status_sql
        sql = ("SELECT t.id, t.ticker, t.side, t.status, t.contracts, "
               "t.strategy_id, m.event_ticker, m.series_ticker "
               "FROM trades t LEFT JOIN markets m ON m.ticker = t.ticker "
               "WHERE " + open_status_sql(column="t.status"))
        raw = [dict(r) for r in conn.execute(sql, OPEN_TRADE_STATUSES).fetchall()]
        for r in raw:
            legs_source.setdefault(r.get("event_ticker") or
                                   event_base_for_ticker(r["ticker"]), set()).add(r["ticker"])
        # Complete the leg picture from markets so 2-leg inference does not
        # depend on which legs happen to have trades.
        try:
            for ev, _series, ticker in conn.execute(
                    "SELECT event_ticker, series_ticker, ticker FROM markets "
                    "WHERE event_ticker IS NOT NULL"):
                key = ev or event_base_for_ticker(ticker)
                legs_source.setdefault(key, set()).add(ticker)
        except Exception:
            pass  # markets shape drift: fall back to trade-derived legs
        for r in raw:
            if r.get("series_ticker") and r["series_ticker"] in TWO_LEG_SERIES:
                legs_source.setdefault(
                    r.get("event_ticker") or event_base_for_ticker(r["ticker"]),
                    set()).update({r["ticker"]})
    else:
        raw = [dict(r) for r in (trades_or_conn or [])]

    trades = [_norm_trade(r) for r in raw if _is_open(r, open_statuses)]
    by_event: dict[str, list[dict]] = {}
    for t in trades:
        if t["event_ticker"]:
            by_event.setdefault(t["event_ticker"], []).append(t)

    conflicts: list[dict] = []
    ok_events: list[str] = []
    events_out: dict[str, dict] = {}
    for event, ts in sorted(by_event.items()):
        leg_tickers = set(legs_source.get(event) or {t["ticker"] for t in ts})
        two_leg = len(leg_tickers) == 2
        # Economic direction per trade, relative to the event's first leg.
        legs_sorted = sorted({_leg_of(tk, event) for tk in leg_tickers} - {None})
        directions: list[int | None] = []
        for t in ts:
            if two_leg and len(legs_sorted) == 2 and t["leg"] in legs_sorted:
                sign = _economic_sign(t["side"], t["leg"])
                ref = legs_sorted[0]
                directions.append(sign if sign is None else
                                  sign * (1 if t["leg"] == ref else -1))
            else:
                directions.append(None)
        info = {"open_trades": len(ts), "legs": len(leg_tickers),
                "tickers": sorted({t["ticker"] for t in ts}),
                "trade_ids": [t["id"] for t in ts],
                "directions_inferred": two_leg and None not in directions}
        events_out[event] = info
        if len(ts) == 1:
            ok_events.append(event)
            continue
        seen: dict[tuple, list] = {}
        for t in ts:
            seen.setdefault((t["ticker"], t["side"]), []).append(t["id"])
        dups = {k: v for k, v in seen.items() if len(v) > 1}
        if dups:
            conflicts.append({**info, "event_ticker": event,
                              "kind": "duplicate_same_position",
                              "detail": {f"{k[0]}|{k[1]}": v for k, v in dups.items()}})
        if two_leg and None not in directions:
            kind = ("hedge_or_offset" if len(set(directions)) > 1
                    else "correlated_duplicate")
            conflicts.append({**info, "event_ticker": event, "kind": kind,
                              "detail": {"directions": directions}})
        elif not dups:
            conflicts.append({**info, "event_ticker": event,
                              "kind": "multiple_open_unclassified",
                              "detail": "event structure is not a known "
                                        "2-leg complement; direction not inferred"})
    return {"open_trades": len(trades), "events_total": len(by_event),
            "events": events_out, "conflicts": conflicts,
            "ok_events": ok_events,
            "hedges_found": any(c["kind"] == "hedge_or_offset" for c in conflicts),
            "coverage": coverage_summary()}


def block_reason_for_new_trade(open_trades: Iterable[Mapping], *, ticker: str,
                               side: str = "yes", event_ticker: str | None = None,
                               ) -> str | None:
    """Why a NEW order on this event is refused, or None if the event is flat.

    Pure-function core of the cross-agent guard: ANY open trade on the
    same event (either leg, either side) blocks — a follow-on order could
    only duplicate the held thesis or hedge it. The existing position is
    left exactly as found; refusing the new order is the whole remedy.
    """
    event = event_ticker or event_base_for_ticker(ticker)
    if not event:
        return "event unidentifiable from ticker; refusing new order"
    open_statuses = _open_statuses()
    for row in open_trades or []:
        if not _is_open(row, open_statuses):
            continue
        ev = row.get("event_ticker") or event_base_for_ticker(row.get("ticker"))
        if ev == event:
            return (f"event already has an open position "
                    f"(ticker={row.get('ticker')} side={row.get('side')} "
                    f"status={row.get('status')} id={row.get('id')}): new "
                    f"{side} order on {ticker} refused — one open position "
                    f"per event, no doubling and no hedging (cross-agent guard)")
    return None


def position_block_reason(conn, ticker: str, side: str = "yes") -> str | None:
    """DB wrapper for block_reason_for_new_trade (SELECT-only; no writes)."""
    from .db import OPEN_TRADE_STATUSES, open_status_sql
    event = event_base_for_ticker(ticker)
    # Resolve via markets first (canonical event_ticker), fall back to the
    # ticker-derived base so trades placed by other paths still correlate.
    mk = None
    try:
        mk = conn.execute("SELECT event_ticker FROM markets WHERE ticker=?",
                          (ticker,)).fetchone()
    except Exception as exc:
        # Fail closed (Priority 3): an unreadable markets table means event
        # correlation is unknown — block the new order instead of treating
        # the event as unheld.
        return (f"position-protection check FAILED CLOSED: markets lookup failed "
                f"({exc.__class__.__name__}) for {ticker}; new order blocked until "
                f"the DB is readable")
    event_ticker = (mk["event_ticker"] if mk else None) or event
    sql = ("SELECT t.id, t.ticker, t.side, t.status, t.strategy_id, "
           "m.event_ticker FROM trades t LEFT JOIN markets m "
           "ON m.ticker = t.ticker WHERE " + open_status_sql(column="t.status"))
    try:
        rows = [dict(r) for r in conn.execute(sql, OPEN_TRADE_STATUSES).fetchall()]
    except Exception as exc:
        # Fail closed (was: return None = "not blocked", letting orders
        # through exactly when exposure was unknown).
        return (f"position-protection check FAILED CLOSED: open-trades query "
                f"failed ({exc.__class__.__name__}); new order on {ticker} blocked "
                f"until exposure is readable")
    return block_reason_for_new_trade(rows, ticker=ticker, side=side,
                                      event_ticker=event_ticker)


# ---------------------------------------------------------------------------
# Research models (pure pricing helpers — NO strategy emits orders from these)
# ---------------------------------------------------------------------------
def _phi(x: float) -> float:
    return 0.5 * (1.0 + math.erf(float(x) / math.sqrt(2.0)))


def poisson_pmf(k: int, lam: float) -> float:
    if lam < 0:
        raise ValueError("lambda must be >= 0")
    if k < 0:
        return 0.0
    return math.exp(-lam + k * math.log(lam) - math.lgamma(k + 1)) if lam > 0 else (1.0 if k == 0 else 0.0)


def soccer_match_probs(lambda_home: float, lambda_away: float,
                       max_goals: int = 10) -> dict:
    """Independent-Poisson 3-way probabilities (home win / draw / away win).

    The correct research shape for soccer's three-leg events — a binary
    margin model has no draw mass and would misprice both win legs.
    Dixon-Coles correlation adjustment is deliberately NOT applied (it is
    a fitted correction; adding an unfitted rho would be decoration).
    Grid is renormalized so the three probabilities sum to exactly 1.
    """
    if lambda_home < 0 or lambda_away < 0:
        raise ValueError("goal lambdas must be >= 0")
    p_home = p_draw = p_away = 0.0
    for h in range(max_goals + 1):
        ph = poisson_pmf(h, lambda_home)
        for a in range(max_goals + 1):
            p = ph * poisson_pmf(a, lambda_away)
            if h > a:
                p_home += p
            elif h == a:
                p_draw += p
            else:
                p_away += p
    total = p_home + p_draw + p_away
    if total <= 0:
        raise ValueError("degenerate goal lambdas")
    return {"p_home_win": p_home / total, "p_draw": p_draw / total,
            "p_away_win": p_away / total,
            "lambda_home": float(lambda_home), "lambda_away": float(lambda_away),
            "model": "independent_poisson_scoreline_grid"}


def elo_win_prob(rating_a: float, rating_b: float, scale: float = 400.0) -> float:
    """Logistic Elo expectation for a two-competitor head-to-head (fight sports)."""
    return 1.0 / (1.0 + 10.0 ** (-(float(rating_a) - float(rating_b)) / float(scale)))


def golf_outright_probs(strengths: Mapping[str, float]) -> dict[str, float]:
    """Outright-winner probabilities over a field (Plackett-Luce first place).

    ``strengths`` maps golfer -> positive strength/rate. P(win tournament)
    = strength_i / sum(strengths). This is the field shape KXPGATOUR needs;
    a 2-leg head-to-head model would be structurally wrong here.
    """
    vals = {str(k): float(v) for k, v in (strengths or {}).items()}
    if not vals or any(v <= 0 for v in vals.values()):
        raise ValueError("golf strengths must be a non-empty mapping of positives")
    total = sum(vals.values())
    return {k: v / total for k, v in vals.items()}


def _tennis_game_win_prob(p: float) -> float:
    """P(win a service game) from point-win prob p (standard deuce recursion)."""
    if not 0.0 < p < 1.0:
        return 1.0 if p >= 1.0 else 0.0
    q = 1.0 - p
    # Win 4-0 / 4-1 / 4-2 (the 20*q**3 term would be reaching 3-3, i.e.
    # deuce — counted separately below, not as an outright win).
    win4 = p ** 4 * (1 + 4 * q + 10 * q ** 2)
    reach_deuce = 20 * p ** 3 * q ** 3
    deuce_win = p * p / (p * p + q * q)  # win 2 in a row before losing 2
    return win4 + reach_deuce * deuce_win


def _tennis_tiebreak_win_prob(p: float) -> float:
    """P(win a 7-point tiebreak, win by 2) from point-win prob p (recursion)."""
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def tb(a: int, b: int) -> float:
        if a >= 7 and a - b >= 2:
            return 1.0
        if b >= 7 and b - a >= 2:
            return 0.0
        if a == b and a >= 6:  # win-by-2 from deuce-equivalent states
            return p * p / (p * p + (1 - p) ** 2) if 0 < p < 1 else float(p >= 1)
        return p * tb(a + 1, b) + (1 - p) * tb(a, b + 1)

    return tb(0, 0)


def _tennis_set_win_prob(g: float, p_point: float) -> float:
    """P(win a set) from game-win prob g (6 games, win by 2; 6-6 -> tiebreak)."""
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def st(a: int, b: int) -> float:
        if a >= 6 and a - b >= 2:
            return 1.0
        if b >= 6 and b - a >= 2:
            return 0.0
        if a == 6 and b == 6:
            return _tennis_tiebreak_win_prob(p_point)
        return g * st(a + 1, b) + (1 - g) * st(a, b + 1)

    return st(0, 0)


def tennis_match_win_prob(p_point_a: float, p_point_b: float | None = None,
                          best_of: int = 3) -> float:
    """P(player A wins the match) from per-point win probabilities.

    Point -> game -> set -> match recursion, both players assumed equal on
    serve (a documented simplification: per-player serve/return splits need
    a sourced ratings feed that does not exist yet). ``p_point_b`` defaults
    to ``1 - p_point_a``.
    """
    p = float(p_point_a)
    if p_point_b is not None and float(p_point_a) + float(p_point_b) != 1.0:
        p = p / (p + float(p_point_b))  # normalize raw strengths to a share
    if not 0.0 <= p <= 1.0:
        raise ValueError("point probabilities must lie in [0, 1]")
    if best_of not in (3, 5):
        raise ValueError("best_of must be 3 or 5")
    g = _tennis_game_win_prob(p)
    s = _tennis_set_win_prob(g, p)
    need = best_of // 2 + 1
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def mt(a: int, b: int) -> float:
        if a >= need:
            return 1.0
        if b >= need:
            return 0.0
        return s * mt(a + 1, b) + (1 - s) * mt(a, b + 1)

    return mt(0, 0)

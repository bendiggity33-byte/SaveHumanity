"""8-sport coverage expansion (session e7850d07, Issue #397) — research only.

Scope: NHL, soccer, tennis, golf, MMA, cricket, boxing, rugby (plus the
evidenced NCAA Hockey adjacent finding). This module is READ-ONLY by
construction: it opens no network connections, reads no credentials, places
or cancels no orders, writes no database rows, and NEVER emits a hedge or
offsetting order. Its audits only *classify* stored state for owner review.

Why structure-awareness matters (defect #389): the tracked DB (base
568d324, audit 2026-12-30) contains explicit ``-TIE`` legs in soccer
series (KXSERIECGAME / KXMYSLGAME / KXINDSLGAME: "Tie is the result"), a
field-winner golf series (KXPGATOUR), and draw-possible sports (boxing,
MMA, cricket, rugby). For any such event, ``NO-A`` is a composite
(everything except A wins) and must NOT be inferred equal to ``YES-B``
from two tickers alone. Direction normalisation (NO-A == YES-B) is applied
ONLY to evidenced no-draw two-leg series (see BINARY_NO_DRAW_SERIES) with
exactly two observed legs and no TIE/DRAW leg. Everything else fails
closed: multiple open trades in one event are flagged for review, never
assumed safe and never hedged.

Every trade must correlate to a position identity: a BET signal whose
ticker+side match the trade, a market row, and a resolvable event ticker.
The trades<->positions audit flags orphans, REJECT-linked trades,
ticker/side mismatches, same-direction stacking and opposite-direction
exposure (REVIEW_ONLY — disposition is the owner's, never an auto-hedge).

Pure probability models return ``None`` on missing/invalid inputs
(fail-soft) and never invent defaults the caller did not supply.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Pure probability models (analytic, deterministic — no RNG, no I/O)
# ---------------------------------------------------------------------------


def _finite(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(float(x))


def _poisson_pmf(k: int, lam: float) -> float:
    return math.exp(-lam + k * math.log(lam) - math.lgamma(k + 1))


def _poisson_three_way(lam_h: float, lam_a: float, rho: float = 0.0):
    """Independent-Poisson scoreline grid -> (home, draw, away) regulation
    probabilities, with the Dixon-Coles low-score (tau) correction when
    rho != 0. Returns None on invalid inputs. Grid truncated where the
    pmf mass is negligible, then renormalised (documented approximation)."""
    if not (_finite(lam_h) and _finite(lam_a) and _finite(rho)):
        return None
    lam_h, lam_a, rho = float(lam_h), float(lam_a), float(rho)
    if lam_h <= 0 or lam_a <= 0 or not -0.5 < rho < 0.5:
        return None

    def tau(h: int, a: int) -> float:
        if (h, a) == (0, 0):
            return 1.0 - lam_h * lam_a * rho
        if (h, a) == (0, 1):
            return 1.0 + lam_h * rho
        if (h, a) == (1, 0):
            return 1.0 + lam_a * rho
        if (h, a) == (1, 1):
            return 1.0 - rho
        return 1.0

    kmax = 30  # goal counts beyond 30 carry no mass at sane lambdas (<=30)
    home = draw = away = 0.0
    for h in range(kmax + 1):
        ph = _poisson_pmf(h, lam_h)
        if ph < 1e-15:
            continue
        for a in range(kmax + 1):
            t = tau(h, a)
            if t <= 0:
                return None
            p = ph * _poisson_pmf(a, lam_a) * t
            if h > a:
                home += p
            elif h == a:
                draw += p
            else:
                away += p
    total = home + draw + away
    if total <= 0:
        return None
    return home / total, draw / total, away / total


def soccer_three_way(home_lambda, away_lambda, *, rho: float = 0.0):
    """Soccer 1X2 probabilities from expected goals (independent Poisson
    with optional Dixon-Coles rho, conventionally in (-0.15, 0))."""
    r = _poisson_three_way(home_lambda, away_lambda, rho)
    if r is None:
        return None
    return {"home_win": r[0], "draw": r[1], "away_win": r[2]}


def nhl_game_probs(home_lambda, away_lambda, *, ot_home_win_prob: float = 0.5):
    """NHL game probabilities: regulation Poisson 3-way, with regulation
    draws decided in OT/shootout (no drawn final exists in the NHL)."""
    if not _finite(ot_home_win_prob) or not 0.0 <= float(ot_home_win_prob) <= 1.0:
        return None
    r = _poisson_three_way(home_lambda, away_lambda, 0.0)
    if r is None:
        return None
    reg_h, reg_d, reg_a = r
    ot = float(ot_home_win_prob)
    return {
        "home_win": reg_h + reg_d * ot,
        "away_win": reg_a + reg_d * (1.0 - ot),
        "regulation_home_win": reg_h,
        "regulation_draw": reg_d,
        "regulation_away_win": reg_a,
    }


def tennis_game_prob(point_prob):
    """P(win a service/point game) from per-point win probability p,
    advantage scoring at deuce (standard closed form)."""
    if not _finite(point_prob):
        return None
    p = float(point_prob)
    if not 0.0 < p < 1.0:
        return None
    q = 1.0 - p
    # Win 4-x (x<=2) outright (binomial: C(3+x, x) p^4 q^x) + reach deuce
    # (3-3) then win by 2. The 4-3 path passes through deuce and is
    # counted only in the deuce branch.
    straight = p ** 4 * (1.0 + 4 * q + 10 * q ** 2)
    d = p * p / (p * p + q * q)  # win from deuce
    deuce = 20 * p ** 3 * q ** 3
    return straight + deuce * d


def tennis_set_prob(game_prob):
    """P(win a set) from per-game win probability, first to 6 by 2 with
    the 6-6 continuation treated as win-by-2 (tiebreak abstracted away;
    documented approximation — callers needing tiebreak exactness must
    supply a set probability directly)."""
    if not _finite(game_prob):
        return None
    g = float(game_prob)
    if not 0.0 < g < 1.0:
        return None
    lg = 1.0 - g
    # From 6-6 (win by 2, unbounded): geometric closed form.
    d66 = g * g / (g * g + lg * lg)
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def f(i: int, j: int) -> float:
        if i >= 6 and j >= 6:
            return d66
        if i >= 6 and i - j >= 2:
            return 1.0
        if j >= 6 and j - i >= 2:
            return 0.0
        return g * f(i + 1, j) + lg * f(i, j + 1)

    return f(0, 0)


def tennis_match_prob(point_prob, *, best_of: int = 3):
    """P(win match) from per-point probability via game/set/match analytic
    chain (games and sets independent — documented approximation)."""
    if best_of not in (1, 3, 5):
        return None
    g = tennis_game_prob(point_prob)
    if g is None:
        return None
    s = tennis_set_prob(g)
    if s is None:
        return None
    need = best_of // 2 + 1
    ls = 1.0 - s
    total = 0.0
    for losses in range(need):
        # Win the deciding set after exactly `losses` lost sets.
        total += math.comb(need - 1 + losses, losses) * s ** need * ls ** losses
    return total


def golf_field_probs(strengths, *, temperature: float = 1.0):
    """Winner probabilities over a many-competitor field via softmax over
    pre-event strength ratings (higher = stronger). ``temperature`` > 1
    flattens the field; < 1 sharpens it. Returns None on invalid input."""
    if not _finite(temperature) or float(temperature) <= 0:
        return None
    if not isinstance(strengths, dict) or not strengths:
        return None
    if not all(_finite(v) for v in strengths.values()):
        return None
    beta = 1.0 / float(temperature)
    peak = max(float(v) for v in strengths.values())
    weights = {k: math.exp(beta * (float(v) - peak)) for k, v in strengths.items()}
    total = sum(weights.values())
    if total <= 0 or not math.isfinite(total):
        return None
    return {k: w / total for k, w in weights.items()}


def logistic_duel(rating_a, rating_b, *, scale: float = 1.0, draw_prob: float = 0.0):
    """Two-competitor rating logistic with an explicit draw mass carved
    proportionally (MMA/boxing). ``draw_prob`` defaults to 0 for no-draw
    contracts; callers must supply the format's historical draw rate."""
    if not (_finite(rating_a) and _finite(rating_b) and _finite(scale) and _finite(draw_prob)):
        return None
    if float(scale) <= 0 or not 0.0 <= float(draw_prob) < 1.0:
        return None
    d = float(rating_a) - float(rating_b)
    z = d / float(scale)
    if z >= 0:
        p_a_raw = 1.0 / (1.0 + math.exp(-z))
    else:
        ez = math.exp(z)
        p_a_raw = ez / (1.0 + ez)
    keep = 1.0 - float(draw_prob)
    return {"a_win": p_a_raw * keep, "b_win": (1.0 - p_a_raw) * keep,
            "draw": float(draw_prob)}


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def margin_three_way(expected_margin, sd, *, draw_half_width: float = 0.5):
    """Normal margin model: margin ~ N(mu, sd); draw if |margin| <
    draw_half_width (continuity band in the caller's scoring units)."""
    if not (_finite(expected_margin) and _finite(sd) and _finite(draw_half_width)):
        return None
    mu, s, hw = float(expected_margin), float(sd), float(draw_half_width)
    if s <= 0 or hw < 0:
        return None
    home = _norm_cdf((mu - hw) / s)
    away = _norm_cdf((-hw - mu) / s)
    draw = max(0.0, 1.0 - home - away)
    return {"home_win": home, "draw": draw, "away_win": away}


def cricket_match_prob(expected_margin_runs, sd_runs, *, draw_half_width: float = 0.5):
    """Limited-overs cricket match probabilities from expected run margin.
    Tie/no-result handling is format-specific (super overs etc.); the
    draw band here is the plain tied-scores outcome only."""
    return margin_three_way(expected_margin_runs, sd_runs, draw_half_width=draw_half_width)


def rugby_three_way(expected_margin_points, sd_points, *, draw_half_width: float = 0.5):
    """Rugby union/league 1X2 from expected points margin (draws are rare
    but real in league play, hence the explicit draw band)."""
    return margin_three_way(expected_margin_points, sd_points, draw_half_width=draw_half_width)


# ---------------------------------------------------------------------------
# Registry — evidenced Kalshi series (tracked DB audit 2026-12-30, base
# 568d324, sha256 82bd6e70…) and Tier-B ESPN status. Counts below are the
# measured snapshot; coverage_audit() recomputes live from any DB passed in.
# ---------------------------------------------------------------------------

SPORT_REGISTRY: dict[str, dict] = {
    "NHL": {
        "category": "NHL",
        "market_structure": "binary_no_draw_ot_decides",
        "model_family": "nhl_game_probs (Poisson goals + OT split)",
        "series_prefixes": ["KXNHL"],
        "evidenced_series": ["KXNHLGAME"],
        "espn_tierb": {"segment": "hockey/nhl", "sport_key": "NHL",
                       "status": "SPORT_MAP_ONLY_PARSER_UNVERIFIED"},
        "evidence_2026_12_30": {"markets_by_category": 3578, "resolutions_by_category": 35,
                                "games_stored": 0},
        "notes": ["KXNHLGAME legs are exactly two club codes; regulation draws are "
                  "decided in OT, so no TIE leg exists or is needed."],
    },
    "Soccer": {
        "category": "Soccer",
        "market_structure": "three_way_draw_explicit_tie_leg",
        "model_family": "soccer_three_way (Poisson + Dixon-Coles tau)",
        "series_prefixes": ["KXEPL", "KXENGNL", "KXEFL", "KXBUNDESLIGA",
                            "KXLALIGA", "KXSERIEA", "KXSERIEB", "KXSERIECGAME",
                            "KXMYSLGAME", "KXINDSLGAME", "KXISRNLGAME"],
        "evidenced_series": ["KXBUNDESLIGAGAME", "KXEFLL2GAME", "KXUAEPLGAME",
                             "KXLIGAMXGAME", "KXLALIGA2GAME", "KXSERIEAGAME",
                             "KXBOTOLAGAME", "KXISRPLGAME", "KXSCOTTISHPREMGAME",
                             "KXSERIECGAME", "KXMYSLGAME", "KXINDSLGAME",
                             "KXISRNLGAME"],
        "espn_tierb": {"segment": "soccer/eng.1 (EPL), soccer/usa.1 (MLS)",
                       "sport_key": "EPL/MLS",
                       "status": "SPORT_MAP_ONLY_PARSER_UNVERIFIED_PER_LEAGUE"},
        "evidence_2026_12_30": {"markets_by_category": 2368, "resolutions_by_category": 0,
                                "games_stored": 0,
                                "other_game_series_rows": {"KXSERIECGAME": 45,
                                                           "KXMYSLGAME": 9,
                                                           "KXINDSLGAME": 6}},
        "notes": ["Stored *GAME events carry three legs (home code, away code, -TIE); "
                  "NO on a club is composite (draw or other club) — never YES-other.",
                  "Resolutions are 0 because no soccer series was in the default "
                  "resolution sweep; this session adds the evidenced series."],
    },
    "Tennis": {
        "category": "Tennis",
        "market_structure": "binary_no_draw_match_winner",
        "model_family": "tennis_match_prob (point->game->set->match)",
        "series_prefixes": ["KXITF"],
        "evidenced_series": ["KXITFMATCH", "KXITFWMATCH", "KXSIXKINGSMATCH"],
        "espn_tierb": {"segment": "tennis/atp, tennis/wta",
                       "sport_key": None,
                       "status": "INDIVIDUAL_SPORT_NOT_WIRED_TO_TEAM_PARSER"},
        "evidence_2026_12_30": {"markets_by_category": 218, "resolutions_by_category": 0,
                                "games_stored": 0, "other_series_rows": {"KXSIXKINGSMATCH": 2}},
        "notes": ["Match-winner contracts cannot tie. Set/double props are separate "
                  "series and are not match-winner exposure."],
    },
    "Golf": {
        "category": "Golf",
        "market_structure": "field_many_competitors",
        "model_family": "golf_field_probs (softmax over field strengths)",
        "series_prefixes": ["KXPGATOUR"],
        "evidenced_series": ["KXPGATOUR"],
        "espn_tierb": {"segment": "golf/pga (leaderboard shape)",
                       "sport_key": None,
                       "status": "LEADERBOARD_SHAPE_NOT_SCOREBOARD_PARSER"},
        "evidence_2026_12_30": {"markets_by_category": 0, "resolutions_by_category": 0,
                                "games_stored": 0, "other_series_rows": {"KXPGATOUR": 1}},
        "notes": ["Tournament-winner field: NO on one golfer means any other golfer "
                  "wins (or no winner), never a specific YES leg. Stored ingest "
                  "currently holds a single leg, so event structure from stored "
                  "rows alone is UNKNOWN and must fail closed."],
    },
    "MMA": {
        "category": "MMA",
        "market_structure": "binary_draw_possible_no_evidenced_series",
        "model_family": "logistic_duel (rating logistic + draw mass)",
        "series_prefixes": [],
        "evidenced_series": [],
        "espn_tierb": {"segment": "mma/ufc", "sport_key": None,
                       "status": "UNVERIFIED_NOT_WIRED"},
        "evidence_2026_12_30": {"markets_by_category": 0, "resolutions_by_category": 0,
                                "games_stored": 0},
        "notes": ["Zero evidenced MMA/UFC series in the tracked DB at 2026-12-30 "
                  "(substring hits are MVE combos and unrelated tickers). Taxonomy "
                  "and model are registered; no ticker is invented."],
    },
    "Cricket": {
        "category": "Cricket",
        "market_structure": "binary_draw_possible_tie_no_result",
        "model_family": "cricket_match_prob (Normal run margin + tie band)",
        "series_prefixes": ["KXT20MATCH", "KXODIMATCH", "KXWT20"],
        "evidenced_series": ["KXT20MATCH", "KXODIMATCH", "KXWT20MATCH", "KXWODIMATCH"],
        "espn_tierb": {"segment": None, "sport_key": None,
                       "status": "NO_VERIFIED_SEGMENT_DO_NOT_GUESS"},
        "evidence_2026_12_30": {"markets_by_category": 70, "resolutions_by_category": 0,
                                "games_stored": 0, "other_series_rows": {"KXWODIMATCH": 2}},
        "notes": ["Limited-overs ties and no-results exist; settlement of a two-leg "
                  "match-winner contract on a tie is rules-dependent, so NO-A is "
                  "not normalised to YES-B."],
    },
    "Boxing": {
        "category": "Boxing",
        "market_structure": "binary_draw_possible",
        "model_family": "logistic_duel (rating logistic + draw mass)",
        "series_prefixes": ["KXBOXING"],
        "evidenced_series": ["KXBOXING"],
        "espn_tierb": {"segment": "boxing", "sport_key": None,
                       "status": "UNVERIFIED_NOT_WIRED"},
        "evidence_2026_12_30": {"markets_by_category": 0, "resolutions_by_category": 0,
                                "games_stored": 0, "other_series_rows": {"KXBOXING": 8}},
        "notes": ["Stored events show exactly two 'X wins' legs, but a drawn bout "
                  "is a real outcome; without an evidenced draw/no-action rule, "
                  "NO-A is not normalised to YES-B."],
    },
    "Rugby": {
        "category": "Rugby",
        "market_structure": "binary_draw_possible_premiership",
        "model_family": "rugby_three_way (Normal points margin + draw band)",
        "series_prefixes": ["KXPREMMATCH"],
        "evidenced_series": ["KXPREMMATCH"],
        "espn_tierb": {"segment": "rugby", "sport_key": None,
                       "status": "UNVERIFIED_NOT_WIRED"},
        "evidence_2026_12_30": {"markets_by_category": 0, "resolutions_by_category": 0,
                                "games_stored": 0, "other_series_rows": {"KXPREMMATCH": 4}},
        "notes": ["Titles verified: Premiership Rugby match winners (e.g. "
                  "Northampton Saints / Harlequin FC). League draws are possible."],
    },
    "NCAA Hockey": {
        "category": "NCAA Hockey",
        "market_structure": "binary_no_draw_ot_decides",
        "model_family": "nhl_game_probs (Poisson goals + OT split)",
        "series_prefixes": ["KXNCAAHGAME"],
        "evidenced_series": ["KXNCAAHGAME"],
        "espn_tierb": {"segment": "hockey/college-hockey (unverified)", "sport_key": None,
                       "status": "UNVERIFIED_NOT_WIRED"},
        "evidence_2026_12_30": {"markets_by_category": 0, "resolutions_by_category": 0,
                                "games_stored": 0, "other_series_rows": {"KXNCAAHGAME": 16}},
        "notes": ["Adjacent evidenced finding (titles: Michigan State / Lindenwood / "
                  "Wisconsin wins) — college hockey, not NHL. Registered so the "
                  "series stops falling into Other; not part of the 8-sport ask."],
    },
}

#: Series whose contracts are evidenced two-leg, no-draw full-game markets:
#: exactly two club/competitor legs, no TIE/DRAW leg, and the rules cannot
#: produce a drawn final. Only these may use NO-A == YES-B normalisation.
BINARY_NO_DRAW_SERIES = frozenset({
    "KXNBAGAME", "KXNFLGAME", "KXNCAAFGAME", "KXNCAAMBGAME", "KXNCAAWBGAME",
    "KXNHLGAME", "KXNCAAHGAME",
    "KXITFMATCH", "KXITFWMATCH", "KXSIXKINGSMATCH",
})

_TIE_LEGS = {"TIE", "DRAW"}


# ---------------------------------------------------------------------------
# Event identity / structure (pure parsing; DB helpers are SELECT-only)
# ---------------------------------------------------------------------------


def parse_event_leg(ticker):
    """(event_ticker, leg_code) from a Kalshi ticker. The event is every
    segment except the last; the leg is the last segment. Returns
    (None, None) when the ticker has no '-' separator."""
    if not ticker or "-" not in str(ticker):
        return None, None
    event, leg = str(ticker).rsplit("-", 1)
    return (event or None), (leg or None)


def classify_event_structure(leg_codes, series_ticker=None) -> str:
    """Classify an event from its observed leg codes.

    Returns one of BINARY_NO_DRAW (normalisation permitted),
    BINARY_DRAW_POSSIBLE, THREE_WAY_DRAW, FIELD_OR_MULTI, UNKNOWN.
    Observations are stored-market rows: fewer than two legs is UNKNOWN
    (fail closed), never assumed binary."""
    legs = {str(c).upper() for c in (leg_codes or []) if c}
    if legs & _TIE_LEGS:
        return "THREE_WAY_DRAW"
    if len(legs) < 2:
        return "UNKNOWN"
    if len(legs) == 2:
        if series_ticker and str(series_ticker).upper() in BINARY_NO_DRAW_SERIES:
            return "BINARY_NO_DRAW"
        return "BINARY_DRAW_POSSIBLE"
    return "FIELD_OR_MULTI"


def normalized_direction(ticker, side, leg_codes, series_ticker=None):
    """Canonical direction key (event_ticker, winning_leg) for the
    BINARY_NO_DRAW structure only: YES-A -> A, NO-A -> the other leg.
    Returns None for every other structure (NO is composite there)."""
    if classify_event_structure(leg_codes, series_ticker) != "BINARY_NO_DRAW":
        return None
    event, leg = parse_event_leg(ticker)
    legs = {str(c).upper() for c in (leg_codes or []) if c}
    if not event or not leg or leg.upper() not in legs or len(legs) != 2:
        return None
    side = str(side or "").lower()
    if side == "yes":
        return (event, leg.upper())
    if side == "no":
        other = next(iter(legs - {leg.upper()}))
        return (event, other)
    return None


def _rows(conn, sql, params=()):
    cur = conn.execute(sql, params)
    return [dict(r) for r in cur.fetchall()]


def open_trades_in_event(conn, event_ticker) -> list[dict]:
    """Open trades (any strategy) whose market belongs to `event_ticker`.

    Correlates by the market row's event_ticker, with a ticker-prefix
    fallback (SUBSTR equality, not LIKE, so '_' cannot wildcard) for
    trades whose leg market row is missing. SELECT-only."""
    if not event_ticker:
        return []
    from .db import OPEN_TRADE_STATUSES, open_status_sql
    prefix_len = len(str(event_ticker)) + 1
    return _rows(
        conn,
        "SELECT t.id, t.ticker, t.side, t.status, t.strategy_id, t.signal_id "
        "FROM trades t LEFT JOIN markets m ON m.ticker = t.ticker "
        "WHERE (m.event_ticker = ? OR SUBSTR(t.ticker, 1, ?) = ?) AND "
        + open_status_sql(column="t.status") + " ORDER BY t.id",
        (event_ticker, prefix_len, str(event_ticker) + "-", *OPEN_TRADE_STATUSES))


def candidate_conflict(conn, ticker, side) -> dict:
    """Fail-closed placement guard data for a candidate order.

    blocked=True whenever ANY open trade already sits in the same event
    (any strategy, any direction — the market_slate precedent). The
    classification distinguishes same-direction duplicates, opposite
    exposure (REVIEW_ONLY, never auto-hedged) and unknown structure.
    This helper only reads; it emits no order of any kind."""
    out = {"blocked": False, "event_ticker": None, "structure": "UNKNOWN",
           "classification": "NO_EXISTING_OPEN_POSITION",
           "existing_trade_ids": [], "hedge_orders_emitted": 0}
    if not ticker:
        out["classification"] = "NO_TICKER"
        return out
    mkt = _rows(conn, "SELECT event_ticker, series_ticker FROM markets WHERE ticker = ?",
                (ticker,))
    event = (mkt[0]["event_ticker"] if mkt and mkt[0]["event_ticker"] else None)
    series = (mkt[0]["series_ticker"] if mkt else None)
    if not event:
        event, _leg = parse_event_leg(ticker)
    out["event_ticker"] = event
    if not event:
        out["classification"] = "EVENT_UNRESOLVABLE_NO_CORRELATION_POSSIBLE"
        return out
    existing = open_trades_in_event(conn, event)
    if not existing:
        return out
    out["blocked"] = True
    out["existing_trade_ids"] = [r["id"] for r in existing]
    legs_rows = _rows(conn, "SELECT ticker FROM markets WHERE event_ticker = ?", (event,))
    legs = [parse_event_leg(r["ticker"])[1] for r in legs_rows]
    out["structure"] = classify_event_structure(legs, series)
    cand_dir = normalized_direction(ticker, side, legs, series)
    if cand_dir is None:
        out["classification"] = "UNKNOWN_STRUCTURE_EXISTING_EXPOSURE_REVIEW"
        return out
    dirs = set()
    for r in existing:
        d = normalized_direction(r["ticker"], r["side"], legs, series)
        dirs.add(d)
    if None in dirs:
        out["classification"] = "UNKNOWN_STRUCTURE_EXISTING_EXPOSURE_REVIEW"
    elif dirs == {cand_dir}:
        out["classification"] = "DUPLICATE_SAME_DIRECTION"
    else:
        out["classification"] = "OPPOSITE_DIRECTION_EXPOSURE_REVIEW_ONLY"
    return out


# ---------------------------------------------------------------------------
# Read-only audits (caller supplies the connection; use db.connect_readonly)
# ---------------------------------------------------------------------------


def _count(conn, sql, params=()) -> int:
    row = conn.execute(sql, params).fetchone()
    return int(row[0]) if row and row[0] is not None else 0


def _prefix_conditions(column: str, prefixes):
    """(sql_fragment, params) matching column against literal series
    prefixes with '=' per exact series or substr prefix test. Prefixes are
    module constants (alphanumerics only) — still parameterised."""
    parts, params = [], []
    for p in prefixes:
        parts.append(f"substr({column}, 1, ?) = ?")
        params += [len(p), p]
    return (" OR ".join(parts) if parts else "1=0"), params


def coverage_audit(conn) -> dict:
    """Per-sport stored coverage from markets/resolutions/games/signals/
    trades. SELECT-only; safe on a mode=ro connection."""
    out: dict[str, dict] = {}
    for sport, reg in SPORT_REGISTRY.items():
        prefixes = reg["series_prefixes"]
        frag, params = _prefix_conditions("series_ticker", prefixes)
        markets_by_series = _count(
            conn, f"SELECT COUNT(*) FROM markets WHERE {frag}", params) if prefixes else 0
        markets_by_category = _count(
            conn, "SELECT COUNT(*) FROM markets WHERE category = ?", (reg["category"],))
        evidenced = reg["evidenced_series"]
        resolutions = 0
        if evidenced:
            ph = ",".join("?" * len(evidenced))
            resolutions = _count(
                conn, f"SELECT COUNT(*) FROM market_resolutions WHERE series_ticker IN ({ph})",
                evidenced)
        games = _count(conn, "SELECT COUNT(*) FROM games WHERE league = ?", (sport,))
        sig_frag, sig_params = _prefix_conditions("m.series_ticker", prefixes)
        signals = trades = 0
        if prefixes:
            signals = _count(
                conn, "SELECT COUNT(*) FROM signals s JOIN markets m ON m.ticker = s.ticker "
                      f"WHERE m.category = ? OR ({sig_frag})",
                (reg["category"], *sig_params))
            trades = _count(
                conn, "SELECT COUNT(*) FROM trades t JOIN markets m ON m.ticker = t.ticker "
                      f"WHERE m.category = ? OR ({sig_frag})",
                (reg["category"], *sig_params))
        markets = max(markets_by_series, markets_by_category)
        if markets == 0:
            readiness = "NO_EVIDENCED_MARKETS"
        elif games:
            readiness = "MARKETS_GAMES_INGESTED"
        elif resolutions:
            readiness = "MARKETS_RESOLUTIONS_TRACKED_GAMES_NOT_INGESTED"
        else:
            readiness = "MARKETS_ONLY_NO_RESOLUTIONS_NO_GAMES"
        out[sport] = {
            "category": reg["category"],
            "market_structure": reg["market_structure"],
            "model_family": reg["model_family"],
            "evidenced_series": list(evidenced),
            "markets_by_series_prefix": markets_by_series,
            "markets_by_category": markets_by_category,
            "markets_total": markets,
            "resolutions_by_evidenced_series": resolutions,
            "games_stored": games,
            "signals_linked": signals,
            "trades_linked": trades,
            "espn_tierb": dict(reg["espn_tierb"]),
            "readiness": readiness,
        }
    return out


def trades_positions_audit(conn) -> dict:
    """Correlate every stored trade to its signal + market/event position.

    Flags (severity critical unless noted): ORPHAN_NO_SIGNAL,
    SIGNAL_NOT_BET, SIGNAL_TICKER_MISMATCH, SIGNAL_SIDE_MISMATCH,
    NO_MARKET_ROW, NO_EVENT_TICKER, NO_EXCHANGE_ORDER_ID (executed/filled
    trades only), SIGNAL_STRATEGY_DIFFERS (review), plus per-event
    DUPLICATE_SAME_DIRECTION_EXPOSURE / OPPOSITE_DIRECTION_REVIEW_ONLY /
    UNKNOWN_STRUCTURE_MULTIPLE_OPEN_REVIEW for OPEN trades. SELECT-only.
    Opposing exposure is reported for owner disposition — this audit
    emits no hedge/offset order (hedge_orders_emitted is always 0)."""
    from .db import OPEN_TRADE_STATUSES
    trades = _rows(
        conn,
        "SELECT t.id, t.signal_id, t.client_order_id, t.ticker, t.side, "
        "t.contracts, t.price_usd, t.units, t.strategy_id, t.status, "
        "t.kalshi_order_id, m.event_ticker, m.series_ticker, m.category, "
        "s.decision AS signal_decision, s.ticker AS signal_ticker, "
        "s.side AS signal_side, s.strategy_id AS signal_strategy_id, "
        "(s.id IS NOT NULL) AS has_signal "
        "FROM trades t LEFT JOIN signals s ON s.id = t.signal_id "
        "LEFT JOIN markets m ON m.ticker = t.ticker ORDER BY t.id")
    markets = _rows(conn, "SELECT ticker, event_ticker, series_ticker FROM markets")
    legs_by_event: dict[str, set] = {}
    series_by_event: dict[str, str] = {}
    for m in markets:
        event = m["event_ticker"]
        if not event:
            event, _ = parse_event_leg(m["ticker"])
        if not event:
            continue
        _ev, leg = parse_event_leg(m["ticker"])
        if leg:
            legs_by_event.setdefault(event, set()).add(leg.upper())
        if m["series_ticker"]:
            series_by_event[event] = m["series_ticker"]

    def position_event(t):
        if t["event_ticker"]:
            return t["event_ticker"]
        event, _ = parse_event_leg(t["ticker"] or "")
        return event

    per_trade = []
    open_by_event: dict[str, list[dict]] = {}
    for t in trades:
        flags: list[str] = []
        if not t["has_signal"]:
            flags.append("ORPHAN_NO_SIGNAL")
        else:
            if (t["signal_decision"] or "").upper() != "BET":
                flags.append(f"SIGNAL_NOT_BET:{t['signal_decision']}")
            if t["signal_ticker"] != t["ticker"]:
                flags.append("SIGNAL_TICKER_MISMATCH")
            if (t["signal_side"] or "").lower() != (t["side"] or "").lower():
                flags.append("SIGNAL_SIDE_MISMATCH")
            if t["signal_strategy_id"] != t["strategy_id"]:
                flags.append("SIGNAL_STRATEGY_DIFFERS")
        if not t["event_ticker"] and not position_event(t):
            flags.append("NO_EVENT_TICKER")
        if t["series_ticker"] is None and t["event_ticker"] is None:
            flags.append("NO_MARKET_ROW")
        if (t["status"] or "").lower() in ("executed", "filled") and not t["kalshi_order_id"]:
            flags.append("NO_EXCHANGE_ORDER_ID")
        event = position_event(t)
        rec = {"trade_id": t["id"], "ticker": t["ticker"], "side": t["side"],
               "status": t["status"], "strategy_id": t["strategy_id"],
               "signal_id": t["signal_id"], "has_signal": bool(t["has_signal"]),
               "signal_decision": t["signal_decision"], "event_ticker": event,
               "flags": flags}
        per_trade.append(rec)
        if (t["status"] or "").lower() in OPEN_TRADE_STATUSES and event:
            open_by_event.setdefault(event, []).append({**t, "_event": event})

    event_findings = []
    for event, group in sorted(open_by_event.items()):
        if len(group) < 2:
            continue
        series = series_by_event.get(event) or group[0]["series_ticker"]
        legs = legs_by_event.get(event, set())
        structure = classify_event_structure(legs, series)
        dirs = [normalized_direction(g["ticker"], g["side"], legs, series) for g in group]
        if structure == "BINARY_NO_DRAW" and all(d is not None for d in dirs):
            distinct = set(dirs)
            kind = ("OPPOSITE_DIRECTION_REVIEW_ONLY" if len(distinct) > 1
                    else "DUPLICATE_SAME_DIRECTION_EXPOSURE")
        else:
            kind = "UNKNOWN_STRUCTURE_MULTIPLE_OPEN_REVIEW"
        event_findings.append({
            "event_ticker": event, "series_ticker": series,
            "structure": structure, "classification": kind,
            "trade_ids": [g["id"] for g in group],
            "directions": [list(d) if d else None for d in dirs],
            "action_taken": "NONE_REVIEW_ONLY_NO_HEDGE_EMITTED",
        })

    def n_flag(prefix):
        return sum(1 for r in per_trade if any(f.startswith(prefix) for f in r["flags"]))

    return {
        "trades_total": len(per_trade),
        "trades_open": sum(1 for r in per_trade
                            if (r["status"] or "").lower() in OPEN_TRADE_STATUSES),
        "orphan_no_signal": n_flag("ORPHAN_NO_SIGNAL"),
        "signal_not_bet": n_flag("SIGNAL_NOT_BET"),
        "signal_side_mismatch": n_flag("SIGNAL_SIDE_MISMATCH"),
        "signal_ticker_mismatch": n_flag("SIGNAL_TICKER_MISMATCH"),
        "no_market_row": n_flag("NO_MARKET_ROW"),
        "no_event_ticker": n_flag("NO_EVENT_TICKER"),
        "events_multiple_open": len(event_findings),
        "events_opposite_direction_review": sum(
            1 for e in event_findings if e["classification"] == "OPPOSITE_DIRECTION_REVIEW_ONLY"),
        "per_trade": per_trade,
        "event_findings": event_findings,
        "hedge_orders_emitted": 0,
        "orders_placed": 0,
        "orders_cancelled": 0,
    }


def audit_all(conn) -> dict:
    return {
        "sports": coverage_audit(conn),
        "trades_positions": trades_positions_audit(conn),
        "hedge_orders_emitted": 0,
        "orders_placed": 0,
        "credentials_read": False,
        "writes_performed": False,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=(
        "Read-only 8-sport coverage + trades<->positions correlation audit "
        "(session e7850d07). Opens the DB mode=ro; never writes, never trades."))
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out-json", default=None,
                    help="optional: also write the full audit JSON to this path")
    args = ap.parse_args(argv)
    from .db import connect_readonly
    conn = connect_readonly(args.db)
    try:
        report = audit_all(conn)
    finally:
        conn.close()
    print(f"{'sport':16s} {'markets':>8s} {'resol':>6s} {'games':>6s} readiness")
    for sport, s in report["sports"].items():
        print(f"{sport:16s} {s['markets_total']:>8d} "
              f"{s['resolutions_by_evidenced_series']:>6d} {s['games_stored']:>6d} "
              f"{s['readiness']}")
    tp = report["trades_positions"]
    print(f"trades total={tp['trades_total']} open={tp['trades_open']} "
          f"orphan={tp['orphan_no_signal']} signal_not_bet={tp['signal_not_bet']} "
          f"side_mismatch={tp['signal_side_mismatch']} "
          f"ticker_mismatch={tp['signal_ticker_mismatch']}")
    for ev in tp["event_findings"]:
        print(f"event {ev['event_ticker']} structure={ev['structure']} "
              f"classification={ev['classification']} trades={ev['trade_ids']}")
    print("hedge_orders_emitted=0 orders_placed=0 writes_performed=False")
    if args.out_json:
        Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out_json).write_text(json.dumps(report, indent=2, default=str),
                                       encoding="utf-8")
        print(f"wrote {args.out_json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""8-sport coverage expansion (session __sh8cb7fc82, issue #411) —
RESEARCH-ONLY registry + probability models + trades<->positions guard.

Scope discipline (why this module exists alongside PRs #390-#410):
  * No new emitting strategy. Every sport below is ``emitting=False``:
    coverage/model/audit only, until evidenced calibration exists and the
    owner freezes a pre-registration (the PR #394 SH-STRAT-007 NHL/soccer
    emitting-slate proposal is an owner decision, deliberately NOT
    duplicated here).
  * No series ticker is invented. ``series_evidenced`` lists only series
    present in the tracked DB at base commit 2586e3f (read-only audit,
    2026-12-30; counts in reports/SPORT_EXPANSION__sh8cb7fc82.md).
    MMA has NO evidenced series -> the registry says so and adds none.
  * Models are pure and FAIL CLOSED: missing/non-finite/out-of-range
    inputs return ``None`` (never a guessed probability, never a raise
    on bad caller input).

Trades <-> positions rule (owner instruction, defect #389):
  "Another agent may have placed trades you are not aware of. Make sure
   any trades placed have a correlating position, do not hedge positions
   to reduce risk."
  ``audit_trades_positions`` therefore (a) correlates every DB trade to
  its signal AND to a market row AND, when an exchange snapshot is
  supplied, to a filled position / resting order of the same ticker+side;
  (b) flags opposing-direction / stacked exposure on the same event for
  OWNER REVIEW ONLY; (c) NEVER emits, cancels, offsets or hedges an
  order (``orders_emitted`` / ``hedge_orders_emitted`` are constant 0).
  ``pre_trade_check`` is the pre-order twin: it REFUSES a candidate trade
  on an event that already has an open position, whatever the
  classification — the existing one-open-position-per-event doctrine
  (market_slate) generalised to every caller, with NO offsetting order
  ever suggested as the remedy.

Payoff-set semantics (the #389 point-4 lesson): equivalence between
legs is only asserted where the payoff structure is actually known.
  * Same ticker, opposite side      -> exact complements, ALWAYS.
  * YES-X vs YES-Y / NO-Y complement -> exact complements ONLY when the
    event has exactly two legs AND ``binary_payoff_known`` (registry).
    Boxing/rugby draws (possible under 2-leg "wins" listings, no TIE leg
    in the stored events) make YES-X + YES-Y merely *stacked*: both lose
    on a draw. 3-leg soccer (verified ``-TIE`` legs) is never binary.
  * Unknown event legs (ticker not in the markets table) -> UNKNOWN_RULES
    and pre-trade check fails closed.

CLI (read-only DB; optional exchange snapshot JSON produced by an
authenticated GET-only run in Actions — this sandbox holds no keys):
  python -m savehumanity.sport_expansion__sh8cb7fc82 --db data/savehumanity.db
  python -m savehumanity.sport_expansion__sh8cb7fc82 --db data/savehumanity.db \
      --positions-json /tmp/positions.json --open-orders-json /tmp/orders.json
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Registry. `series_evidenced` = present in tracked DB @2586e3f (counts in
# the report). `binary_payoff_known` means: a 2-leg "X wins" event pays
# exactly one YES (no draw outcome exists under the market rules as far as
# stored titles/events evidence). Where a draw is possible it is False.
# ---------------------------------------------------------------------------
SPORT_REGISTRY: dict[str, dict] = {
    "NHL": {
        "category": "NHL",
        "series_evidenced": ["KXNHLGAME"],
        "espn_tierb": ("hockey", "nhl"),
        "model": "poisson_goals_regulation + OT split (nhl_probs)",
        "payoff": "binary final (OT/shootout decides; no final draw)",
        "binary_payoff_known": True,
        "emitting": False,
        "notes": "44 KXNHLGAME markets stored; 3,581 NHL-category rows are mostly props (KXNHLGOAL/PTS/AST...). No NHL games/team_stats rows exist yet.",
    },
    "Soccer": {
        "category": "Soccer",
        "series_evidenced": ["KXSERIECGAME", "KXMYSLGAME", "KXINDSLGAME",
                             "KXHKPLGAME", "KXEFLL2GAME", "KXBUNDESLIGAGAME"],
        "espn_tierb": ("soccer", "eng.1"),
        "model": "independent Poisson goals, 3-way (soccer_probs)",
        "payoff": "three-way incl. draw where a -TIE leg exists (verified KXSERIECGAME/KXESOCCERGAME); other evidenced series unknown",
        "binary_payoff_known": False,
        "emitting": False,
        "notes": "2,368 Soccer-category markets stored, mostly totals/props. NEVER assume YES-A == NO-B on a 3-leg event (#389).",
    },
    "Tennis": {
        "category": "Tennis",
        "series_evidenced": ["KXITFMATCH", "KXITFWMATCH", "KXITFSETWINNER",
                             "KXITFWSETWINNER", "KXITFDOUBLES", "KXITFWDOUBLES"],
        "espn_tierb": ("tennis", "atp"),
        "model": "point -> game -> tiebreak -> set -> match hierarchy (tennis_match_prob)",
        "payoff": "binary match winner (walkover/retirement rules VERIFY before emitting)",
        "binary_payoff_known": True,
        "emitting": False,
        "notes": "218 Tennis markets stored (ITF only in this DB snapshot; no ATP/WTA series evidenced — none invented).",
    },
    "Golf": {
        "category": "Golf",
        "series_evidenced": ["KXPGATOUR"],
        "espn_tierb": ("golf", "pga"),
        "model": "field softmax over all competitors (golf_field_probs) — NOT a head-to-head",
        "payoff": "field winner (multi-competitor; each YES leg is one player)",
        "binary_payoff_known": False,
        "emitting": False,
        "notes": "Exactly 1 stored row (KXPGATOUR-MAST27-BKOE). A binary complementary-leg assumption is structurally wrong for golf; the guard treats multi-leg events as stacks.",
    },
    "MMA": {
        "category": "MMA",
        "series_evidenced": [],
        "espn_tierb": ("mma", "ufc"),
        "model": "rating logistic with explicit draw mass (fight_probs)",
        "payoff": "winner leg; draws possible (binary_payoff_known=False)",
        "binary_payoff_known": False,
        "emitting": False,
        "notes": "NO MMA series exists in the tracked DB (KXPREMMATCH is rugby — 'PREM' substring false positive). Registry records the gap; inventing a ticker would be fabrication.",
    },
    "Cricket": {
        "category": "Cricket",
        "series_evidenced": ["KXT20MATCH", "KXODIMATCH", "KXWT20MATCH"],
        "espn_tierb": None,
        "model": "Normal run-margin (cricket_win_prob); ties decided by super-over in limited-overs rules (VERIFY)",
        "payoff": "binary 'X wins' legs stored; tied-match rule not evidenced in titles",
        "binary_payoff_known": True,
        "emitting": False,
        "notes": "70 Cricket markets stored; no ESPN Tier-B segment added (no verified segment — absent by design, not oversights).",
    },
    "Boxing": {
        "category": "Boxing",
        "series_evidenced": ["KXBOXING"],
        "espn_tierb": None,
        "model": "rating logistic with explicit draw mass (fight_probs)",
        "payoff": "'X wins' legs; a technical draw pays neither YES leg",
        "binary_payoff_known": False,
        "emitting": False,
        "notes": "8 KXBOXING markets stored (4 events, 2 legs each, no DRAW leg). YES-A + YES-B is a stack that can both lose — never an exact hedge pair.",
    },
    "Rugby": {
        "category": "Rugby",
        "series_evidenced": ["KXPREMMATCH"],
        "espn_tierb": None,
        "model": "Normal margin with draw band (rugby_probs)",
        "payoff": "'X wins' legs (Premiership Rugby); league draws possible, no DRAW leg stored",
        "binary_payoff_known": False,
        "emitting": False,
        "notes": "4 KXPREMMATCH markets stored, currently categorised 'Other' in the DB (config fix in this change self-heals on re-ingest).",
    },
}

#: Series whose 2-leg payoff is evidenced/declared binary in the registry
#: above (plus the pre-existing US-league full-game series the slate
#: already treats as complementary). Used by the guard default.
_BINARY_SERIES = {"KXNBAGAME", "KXNFLGAME", "KXNCAAMBGAME", "KXNCAAWBGAME",
                  "KXNCAAFGAME"}
for _sport, _meta in SPORT_REGISTRY.items():
    if _meta["binary_payoff_known"]:
        _BINARY_SERIES.update(_meta["series_evidenced"])


def _finite(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) \
        and math.isfinite(float(v))


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


# ---------------------------------------------------------------------------
# Pure probability models (fail-closed: None on unusable input)
# ---------------------------------------------------------------------------
def _poisson_grid_probs(home_xg, away_xg, max_goals: int = 15):
    """{(h,a): p} independent-Poisson grid, normalised; None if unusable."""
    if not (_finite(home_xg) and _finite(away_xg)):
        return None
    hx, ax = float(home_xg), float(away_xg)
    if hx < 0 or ax < 0 or hx > max_goals or ax > max_goals:
        return None
    def pmf(k, lam):
        return math.exp(-lam) * lam ** k / math.factorial(k)
    grid = {(h, a): pmf(h, hx) * pmf(a, ax)
            for h in range(max_goals + 1) for a in range(max_goals + 1)}
    total = sum(grid.values())
    if not _finite(total) or total <= 0:
        return None
    return {k: v / total for k, v in grid.items()}


def soccer_probs(home_xg, away_xg, max_goals: int = 15):
    """Independent-Poisson 3-way {home, draw, away}; None if unusable."""
    grid = _poisson_grid_probs(home_xg, away_xg, max_goals)
    if grid is None:
        return None
    return {
        "home": sum(p for (h, a), p in grid.items() if h > a),
        "draw": sum(p for (h, a), p in grid.items() if h == a),
        "away": sum(p for (h, a), p in grid.items() if h < a),
    }


def nhl_probs(home_xg, away_xg, home_ot_win_prob_if_tied: float = 0.5,
              max_goals: int = 15):
    """NHL moneyline {home_win, away_win}: regulation Poisson 3-way, tied
    games resolved in OT/shootout by ``home_ot_win_prob_if_tied``
    (default 0.5 symmetric; a strength-based OT edge must be supplied by
    the caller, never assumed from the draw mass itself)."""
    if not _finite(home_ot_win_prob_if_tied) \
            or not (0.0 <= float(home_ot_win_prob_if_tied) <= 1.0):
        return None
    reg = soccer_probs(home_xg, away_xg, max_goals)
    if reg is None:
        return None
    ot = float(home_ot_win_prob_if_tied)
    return {
        "home_win": reg["home"] + reg["draw"] * ot,
        "away_win": reg["away"] + reg["draw"] * (1.0 - ot),
        "regulation": reg,
    }


def _tennis_game_prob(p_point: float) -> float:
    """Prob the point-winner wins a game (deuce scoring), p in [0,1]."""
    p = float(p_point)
    if p <= 0.0:
        return 0.0
    if p >= 1.0:
        return 1.0
    q = 1.0 - p
    return p ** 4 * (1.0 + 4 * q + 10 * q * q) \
        + 20 * p ** 3 * q ** 3 * (p * p / (p * p + q * q))


def _tennis_tiebreak_prob(p_point: float) -> float:
    """Prob the point-winner wins a 7-point tiebreak (win by 2)."""
    p = float(p_point)
    if p <= 0.0:
        return 0.0
    if p >= 1.0:
        return 1.0
    q = 1.0 - p
    # 7-0..7-5 wins + reach 6-6 then win by 2 from deuce-equivalent.
    straight = sum(math.comb(6 + k, k) * p ** 7 * q ** k for k in range(6))
    to_six_all = math.comb(12, 6) * p ** 6 * q ** 6
    from_six_all = p * p / (p * p + q * q) if (p * p + q * q) > 0 else 0.5
    return straight + to_six_all * from_six_all


def tennis_match_prob(p_a_serve: float, p_b_serve: float, best_of: int = 3):
    """Match-win prob for player A from point-win probs on each serve.

    ``p_a_serve`` = P(A wins a point on A's serve); ``p_b_serve`` =
    P(B wins a point on B's serve). Games alternate serve (A serves
    first); 6-6 goes to a tiebreak at the blended point prob. Sets are
    i.i.d. from the set prob. Returns None on unusable input.
    Documented simplification: no surface/return-position split beyond
    the two serve inputs, no fatigue — calibration priors, VERIFY.
    """
    if not (_finite(p_a_serve) and _finite(p_b_serve)):
        return None
    pa, pb = float(p_a_serve), float(p_b_serve)
    if not (0.0 <= pa <= 1.0 and 0.0 <= pb <= 1.0) or best_of not in (3, 5):
        return None
    g_a_hold = _tennis_game_prob(pa)                    # A serving
    g_a_return = 1.0 - _tennis_game_prob(pb)            # A returning
    tb_a = _tennis_tiebreak_prob((pa + (1.0 - pb)) / 2.0)

    # DP over set games (a_games, b_games); serve alternates, A first.
    # The tiebreak at 6-6 replaces the 13th game.
    from collections import defaultdict
    dist = defaultdict(float)
    dist[(0, 0)] = 1.0
    p_set_a = 0.0
    for _ in range(30):
        nxt = defaultdict(float)
        for (ga, gb), mass in dist.items():
            if mass == 0.0:
                continue
            played = ga + gb
            if ga == 6 and gb == 6:
                p_set_a += mass * tb_a
                continue
            g = g_a_hold if played % 2 == 0 else g_a_return
            for na, nb, w in ((ga + 1, gb, g), (ga, gb + 1, 1.0 - g)):
                won = (na >= 6 and na - nb >= 2) or (na == 7 and nb == 6)
                lost = (nb >= 6 and nb - na >= 2) or (nb == 7 and na == 6)
                if won:
                    p_set_a += mass * w
                elif lost:
                    pass  # set lost
                elif na == 6 and nb == 6:
                    nxt[(na, nb)] += mass * w
                else:
                    nxt[(na, nb)] += mass * w
        dist = nxt
        if not dist:
            break
    if dist:  # unreachable in valid play; fail closed rather than guess
        return None
    need = best_of // 2 + 1
    p_match = 0.0
    for a_sets in range(need):
        b_sets_needed = need
        # P(A wins match with exactly a_sets lost sets): negative binomial
        losses = a_sets
        prob = math.comb(need - 1 + losses, losses) \
            * p_set_a ** need * (1.0 - p_set_a) ** losses
        p_match += prob
    return {"p_a_match": p_match, "p_b_match": 1.0 - p_match,
            "p_a_set": p_set_a, "best_of": best_of}


def golf_field_probs(strengths: dict, temperature: float = 1.0):
    """Winner probs over a FIELD (softmax). ``strengths`` maps competitor
    -> rating (higher = stronger). Multi-competitor by construction:
    with 2 entries it reduces to a logistic pair, but golf markets list
    the whole field — never model a golf leg as a binary complement."""
    if not isinstance(strengths, dict) or len(strengths) < 2:
        return None
    if not _finite(temperature) or float(temperature) <= 0:
        return None
    if not all(_finite(v) for v in strengths.values()):
        return None
    t = float(temperature)
    scaled = {k: float(v) / t for k, v in strengths.items()}
    m = max(scaled.values())
    exps = {k: math.exp(v - m) for k, v in scaled.items()}
    total = sum(exps.values())
    if total <= 0 or not _finite(total):
        return None
    return {k: v / total for k, v in exps.items()}


def fight_probs(rating_a, rating_b, scale: float = 400.0,
                draw_prob: float = 0.0):
    """MMA/boxing: Elo-logistic decider split with explicit draw mass.
    ``scale`` is the Elo scale (400 default, VERIFY per rating system);
    draw mass is carved out BEFORE the decider split, so a draw can
    never be silently assigned to either fighter."""
    if not (_finite(rating_a) and _finite(rating_b) and _finite(scale)):
        return None
    if float(scale) <= 0 or not _finite(draw_prob) \
            or not (0.0 <= float(draw_prob) <= 0.5):
        return None
    diff = (float(rating_a) - float(rating_b)) / float(scale)
    p_a = 1.0 / (1.0 + 10.0 ** (-diff))
    d = float(draw_prob)
    return {"a_win": (1.0 - d) * p_a, "draw": d, "b_win": (1.0 - d) * (1.0 - p_a)}


def normal_margin_probs(expected_margin: float, sd: float,
                        draw_half_width: float = 0.0):
    """Normal margin -> {positive, draw, negative}; draw band is
    |margin| <= draw_half_width (0 = binary, no draw mass)."""
    if not (_finite(expected_margin) and _finite(sd)):
        return None
    if float(sd) <= 0 or not _finite(draw_half_width) \
            or float(draw_half_width) < 0:
        return None
    m, s, w = float(expected_margin), float(sd), float(draw_half_width)
    p_pos = 1.0 - _norm_cdf((w - m) / s)
    p_neg = _norm_cdf((-w - m) / s)
    return {"positive": p_pos, "draw": max(0.0, 1.0 - p_pos - p_neg),
            "negative": p_neg}


def cricket_win_prob(expected_run_margin: float, sd_runs: float):
    """Limited-overs win prob from a Normal run-margin model (ties go to
    a super-over under standard limited-overs rules; the match-winner
    market is therefore modelled binary — VERIFY market rules before
    emitting anything)."""
    out = normal_margin_probs(expected_run_margin, sd_runs, 0.0)
    return None if out is None else out["positive"]


def rugby_probs(expected_margin: float, sd: float,
                draw_half_width: float = 0.5):
    """Rugby-union 3-way {home, draw, away}: integer scores, so a draw is
    the |margin| < 0.5 continuity band by default."""
    out = normal_margin_probs(expected_margin, sd, draw_half_width)
    if out is None:
        return None
    return {"home": out["positive"], "draw": out["draw"],
            "away": out["negative"]}


# ---------------------------------------------------------------------------
# Payoff-set event-direction guard (no-hedge)
# ---------------------------------------------------------------------------
DRAW_LEGS = {"TIE", "DRAW", "TIED", "D"}


def event_key(ticker) -> str | None:
    """Event ticker = market ticker minus its final '-LEG' segment."""
    t = str(ticker or "").strip().upper()
    if not t or "-" not in t:
        return None
    head = t.rsplit("-", 1)[0]
    return head or None


def leg_code(ticker) -> str | None:
    t = str(ticker or "").strip().upper()
    if not t or "-" not in t:
        return None
    leg = t.rsplit("-", 1)[1]
    return leg or None


def _norm_side(side):
    s = str(side or "").strip().lower()
    return s if s in ("yes", "no") else None


def series_of(ticker) -> str | None:
    """Series prefix = event ticker's first '-'-separated token."""
    ev = event_key(ticker)
    if ev is None:
        t = str(ticker or "").strip().upper()
        return t.split("-")[0] or None if t else None
    return ev.split("-")[0] or None


def is_binary_payoff(ticker, event_legs=None, *, binary_series=None) -> bool:
    """True only when a 2-leg event is KNOWN to pay exactly one YES."""
    if event_legs is None or len(set(event_legs)) != 2:
        return False
    series = set(binary_series) if binary_series is not None else _BINARY_SERIES
    return series_of(ticker) in series


def classify_pair(a, b, event_legs_by_event: dict | None = None, *,
                  binary_series=None) -> str:
    """Classify two (ticker, side) positions on payoff sets.

    a/b: dicts (or tuples) with ticker+side. Returns one of
    DIFFERENT_EVENT / DUPLICATE_EXACT / SAME_DIRECTION /
    OPPOSING_EXACT / EVENT_STACK / EVENT_STACK_PARTIAL / UNKNOWN_RULES.
    """
    def ts(x):
        if isinstance(x, dict):
            return str(x.get("ticker") or ""), _norm_side(x.get("side"))
        return str(x[0] or ""), _norm_side(x[1])
    ta, sa = ts(a)
    tb, sb = ts(b)
    ea, eb = event_key(ta), event_key(tb)
    if ea is None or eb is None or ea != eb:
        return "DIFFERENT_EVENT"
    la, lb = leg_code(ta), leg_code(tb)
    if sa is None or sb is None or la is None or lb is None:
        return "UNKNOWN_RULES"
    if ta.upper() == tb.upper():
        return "DUPLICATE_EXACT" if sa == sb else "OPPOSING_EXACT"
    legs = None
    if event_legs_by_event is not None:
        legs = event_legs_by_event.get(ea) or event_legs_by_event.get(ea.upper())
    if not legs or la not in legs or lb not in legs:
        return "UNKNOWN_RULES"
    legs = {str(x).upper() for x in legs}
    binary = is_binary_payoff(ta, legs, binary_series=binary_series)
    # Direction tokens under the KNOWN payoff structure only.
    def direction(leg, side):
        if side == "yes":
            return ("LEG", leg)
        if binary and len(legs) == 2:
            other = next(iter(legs - {leg}))
            return ("LEG", other)
        return ("NOT_LEG", leg)
    da, db = direction(la, sa), direction(lb, sb)
    if da == db:
        return "SAME_DIRECTION"
    if da[0] == "LEG" and db[0] == "LEG":
        # Two different single-leg YESes.
        if binary and len(legs) == 2:
            return "OPPOSING_EXACT"
        return "EVENT_STACK"  # disjoint; both can lose (draw/other leg)
    # One side is a NOT_LEG composite (e.g. YES-A vs NO-B in a 3-leg or
    # draw-possible event): partial overlap, neither same nor complement.
    return "EVENT_STACK_PARTIAL"


def _trade_id(t):
    return t.get("id") if isinstance(t, dict) else None


def pre_trade_check(candidate_ticker, candidate_side, open_trades,
                    event_legs_by_event: dict | None = None, *,
                    binary_series=None) -> dict:
    """Pre-order guard. REFUSES (allowed=False) any candidate on an event
    with an existing open position — duplicate, same-direction stack,
    opposing, partial-overlap, or unknown rules alike (fail closed).
    The remedy is never an offsetting/hedge order: the existing position
    stands and the conflict is flagged for owner review."""
    cand = {"ticker": candidate_ticker, "side": candidate_side}
    conflicts = []
    for t in open_trades or []:
        cls = classify_pair(cand, t, event_legs_by_event,
                            binary_series=binary_series)
        if cls != "DIFFERENT_EVENT":
            conflicts.append({"trade_id": _trade_id(t),
                              "ticker": t.get("ticker") if isinstance(t, dict) else None,
                              "classification": cls})
    if conflicts:
        classes = sorted({c["classification"] for c in conflicts})
        return {"allowed": False, "classification": classes[0],
                "conflicts": conflicts,
                "reason": ("refused: open position already exists on this "
                           f"event ({', '.join(classes)}); do not add, offset "
                           "or hedge — existing position stands, owner review")}
    return {"allowed": True, "classification": "CLEAR", "conflicts": [],
            "reason": "no open position on this event"}


# ---------------------------------------------------------------------------
# Read-only DB audits
# ---------------------------------------------------------------------------
def _rows(conn, sql, args=()):
    return [dict(r) for r in conn.execute(sql, args).fetchall()]


def event_legs_from_markets(conn) -> dict[str, set[str]]:
    """{EVENT_TICKER: {LEG,...}} from stored markets (sourced, not guessed)."""
    out: dict[str, set[str]] = {}
    for r in _rows(conn, "SELECT ticker, event_ticker FROM markets"):
        ev = (r.get("event_ticker") or event_key(r["ticker"]) or "").upper()
        leg = leg_code(r["ticker"])
        if ev and leg:
            out.setdefault(ev, set()).add(leg)
    return out


def coverage_audit(conn) -> dict:
    """Per-sport stored coverage. Read-only (caller supplies the conn;
    CLI opens mode=ro). Counts are measured, never projected."""
    from .config import Config, categorize_series
    cfg = Config()
    out: dict[str, dict] = {}
    # Pre-load joined counts in bulk so 8 sports stay 8 cheap queries.
    markets = _rows(conn, "SELECT ticker, series_ticker, category, league, "
                          "event_ticker FROM markets")
    resolutions = _rows(conn, "SELECT ticker, series_ticker, category, "
                              "result FROM market_resolutions")
    signals = _rows(conn, "SELECT s.ticker, s.decision, m.series_ticker, "
                          "m.category FROM signals s LEFT JOIN markets m "
                          "ON m.ticker=s.ticker")
    trades = _rows(conn, "SELECT t.ticker, t.status, m.series_ticker, "
                         "m.category FROM trades t LEFT JOIN markets m "
                         "ON m.ticker=t.ticker")
    ticks = _rows(conn, "SELECT m.series_ticker, m.category, COUNT(*) n, "
                        "COUNT(DISTINCT pt.ticker) tk FROM price_ticks pt "
                        "JOIN markets m ON m.ticker=pt.ticker "
                        "GROUP BY m.series_ticker, m.category")
    games_by_league = {r["league"]: r["n"] for r in _rows(
        conn, "SELECT league, COUNT(*) n FROM games GROUP BY league")}
    stats_by_league = {r["league"]: r["n"] for r in _rows(
        conn, "SELECT league, COUNT(*) n FROM team_stats GROUP BY league")}
    res_by_series: dict[str, int] = {}
    for r in resolutions:
        res_by_series[r["series_ticker"]] = res_by_series.get(r["series_ticker"], 0) + 1

    tick_by_series = {}
    for r in ticks:
        tick_by_series[(r["series_ticker"], r["category"])] = r

    for sport, meta in SPORT_REGISTRY.items():
        prefixes = meta["series_evidenced"]
        cat = meta["category"]

        def in_sport(r):
            series = r.get("series_ticker") or ""
            return any(series.startswith(p) for p in prefixes) or \
                categorize_series(series or r.get("ticker") or "", cfg) == cat

        mrows = [r for r in markets if in_sport(r)]
        srows = [r for r in signals if in_sport(r)]
        trows = [r for r in trades if in_sport(r)]
        tick_rows = sum((tick_by_series.get((r["series_ticker"], r["category"]), {}) or {}).get("n", 0)
                        for r in {r["series_ticker"]: r for r in mrows}.values())
        out[sport] = {
            "category": cat,
            "series_evidenced": prefixes,
            "markets": len(mrows),
            "fullgame_markets": sum(
                1 for r in mrows
                if (r.get("series_ticker") or "") in prefixes),
            "resolutions": sum(1 for r in resolutions if in_sport(r)),
            "games": games_by_league.get(sport, 0),
            "team_stats": stats_by_league.get(sport, 0),
            "signals": len(srows),
            "bet_signals": sum(1 for r in srows if r.get("decision") == "BET"),
            "trades": len(trows),
            "price_tick_rows": tick_rows,
            "emitting": False,
            "binary_payoff_known": meta["binary_payoff_known"],
        }
    return out


def audit_trades_positions(conn, *, positions=None, open_orders=None) -> dict:
    """Correlate every DB trade with (1) its signal, (2) a stored market
    row, (3) optionally an exchange snapshot, and (4) other open trades
    on the same event. Read-only; emits NO orders of any kind.

    ``positions``: optional list of {ticker, side, quantity} filled
    exchange positions (GET-only snapshot from Actions). ``open_orders``:
    optional list of {ticker, side, quantity|count}. When a snapshot is
    absent the corresponding correlation is reported UNVERIFIED — this
    session holds no credentials by design (keys live in Actions
    secrets), so absence of evidence is never dressed up as a pass.
    """
    from .db import OPEN_TRADE_STATUSES
    from .settlement import was_order_sent

    trades = _rows(conn, "SELECT * FROM trades ORDER BY id")
    signals = {r["id"]: r for r in _rows(conn, "SELECT * FROM signals")}
    market_tickers = {r["ticker"] for r in _rows(conn, "SELECT ticker FROM markets")}
    legs_by_event = event_legs_from_markets(conn)
    open_set = set(OPEN_TRADE_STATUSES)

    def norm_pos(items, qty_keys=("quantity", "count", "qty")):
        agg: dict[tuple[str, str], float] = {}
        for it in items or []:
            if isinstance(it, dict):
                tk = str(it.get("ticker") or "").upper()
                sd = _norm_side(it.get("side")) or ""
                qty = next((it.get(k) for k in qty_keys if it.get(k) is not None), None)
            else:
                continue
            if tk and sd:
                try:
                    agg[(tk, sd)] = agg.get((tk, sd), 0.0) + float(qty or 0)
                except (TypeError, ValueError):
                    continue
        return agg

    pos_agg = norm_pos(positions) if positions is not None else None
    ord_agg = norm_pos(open_orders) if open_orders is not None else None

    per_trade = []
    for t in trades:
        findings: list[str] = []
        sig = signals.get(t.get("signal_id")) if t.get("signal_id") else None
        if sig is None:
            findings.append("ORPHAN_NO_SIGNAL")
        else:
            if str(sig.get("decision") or "").upper() != "BET":
                findings.append("REJECT_LINKED")
            cls = classify_pair(
                {"ticker": sig.get("ticker") or "", "side": sig.get("side") or ""},
                {"ticker": t.get("ticker") or "", "side": t.get("side") or ""},
                legs_by_event)
            if cls == "OPPOSING_EXACT":
                findings.append("SIDE_FLIP_VS_SIGNAL")
            elif cls in ("EVENT_STACK", "EVENT_STACK_PARTIAL"):
                findings.append("SIGNAL_DIRECTION_MISMATCH_STACK")
            elif cls == "UNKNOWN_RULES":
                findings.append("SIGNAL_DIRECTION_UNVERIFIABLE")
            elif cls == "DIFFERENT_EVENT":
                findings.append("SIGNAL_EVENT_MISMATCH")
        if t.get("ticker") not in market_tickers:
            findings.append("NO_MARKET_ROW")
        is_open = str(t.get("status") or "") in open_set
        if is_open and not was_order_sent(t):
            findings.append("UNCONFIRMED_EXCHANGE_ORDER")
        # Exchange-snapshot correlation (filled positions vs resting orders
        # are different objects; a resting trade must not be expected in
        # positions, and an executed trade must not be expected in orders).
        if pos_agg is not None and str(t.get("status") or "") in (
                "executed", "filled", "matched"):
            key = (str(t.get("ticker") or "").upper(), _norm_side(t.get("side")) or "")
            if key not in pos_agg:
                findings.append("NO_CORRELATING_POSITION")
        if ord_agg is not None and str(t.get("status") or "") in (
                "resting", "open", "pending", "accepted", "placed", "placed_local"):
            key = (str(t.get("ticker") or "").upper(), _norm_side(t.get("side")) or "")
            if key not in ord_agg:
                findings.append("NO_CORRELATING_OPEN_ORDER")
        per_trade.append({
            "id": t.get("id"), "ticker": t.get("ticker"), "side": t.get("side"),
            "status": t.get("status"), "strategy_id": t.get("strategy_id"),
            "signal_id": t.get("signal_id"), "open": is_open,
            "findings": findings,
        })

    # Pairwise same-event conflicts among OPEN trades (owner review only).
    open_trades = [t for t in trades if str(t.get("status") or "") in open_set]
    event_conflicts = []
    for i in range(len(open_trades)):
        for j in range(i + 1, len(open_trades)):
            cls = classify_pair(open_trades[i], open_trades[j], legs_by_event)
            if cls != "DIFFERENT_EVENT":
                event_conflicts.append({
                    "trade_ids": [open_trades[i].get("id"), open_trades[j].get("id")],
                    "tickers": [open_trades[i].get("ticker"), open_trades[j].get("ticker")],
                    "event": event_key(open_trades[i].get("ticker") or ""),
                    "classification": cls,
                    "action": "REVIEW_ONLY — no hedge/offset order; owner decides",
                })

    snapshot_findings = []
    if pos_agg is not None:
        filled_keys = {(str(t.get("ticker") or "").upper(),
                        _norm_side(t.get("side")) or "")
                       for t in trades
                       if str(t.get("status") or "") in ("executed", "filled", "matched")}
        for (tk, sd), qty in sorted(pos_agg.items()):
            if (tk, sd) not in filled_keys:
                snapshot_findings.append({
                    "code": "POSITION_WITHOUT_TRADE", "ticker": tk, "side": sd,
                    "quantity": qty,
                    "note": "exchange position with no executed DB trade — placed by another agent/session; do not hedge it away, reconcile ownership first",
                })

    counts: dict[str, int] = {}
    for pt in per_trade:
        for f in pt["findings"]:
            counts[f] = counts.get(f, 0) + 1
    for c in event_conflicts:
        counts[c["classification"]] = counts.get(c["classification"], 0) + 1

    return {
        "trades": per_trade,
        "event_conflicts": event_conflicts,
        "snapshot_findings": snapshot_findings,
        "summary": {
            "n_trades": len(trades),
            "n_open": len(open_trades),
            "finding_counts": counts,
            "exchange_correlation": (
                "SNAPSHOT_CHECKED" if (pos_agg is not None or ord_agg is not None)
                else "UNVERIFIED_NO_EXCHANGE_SNAPSHOT (run the GET-only snapshot in Actions; sandbox holds no keys by design)"),
        },
        "orders_emitted": 0,
        "hedge_orders_emitted": 0,
        "cancels_emitted": 0,
    }


# ---------------------------------------------------------------------------
# CLI / report rendering
# ---------------------------------------------------------------------------
def render_report(coverage: dict, audit: dict, *, db_path: str,
                  db_sha256_before: str, db_sha256_after: str) -> str:
    lines = [
        "# 8-sport expansion — coverage + trades<->positions audit (__sh8cb7fc82)",
        "",
        f"- DB: `{db_path}` opened **mode=ro**; sha256 before "
        f"`{db_sha256_before}` after `{db_sha256_after}` "
        f"({'UNCHANGED' if db_sha256_before == db_sha256_after and db_sha256_before else 'CHECK FAILED'}).",
        "- No orders placed/cancelled/hedged by this audit (`orders_emitted=0`, "
        "`hedge_orders_emitted=0`). Research-only: no sport below is emitting.",
        "",
        "## Measured coverage (tracked DB, this audit)",
        "",
        "| Sport | Markets | Full-game | Resolutions | Games | Team stats | Signals (BET) | Trades | Price ticks |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for sport, c in coverage.items():
        lines.append(
            f"| {sport} | {c['markets']:,} | {c['fullgame_markets']:,} | "
            f"{c['resolutions']:,} | {c['games']} | {c['team_stats']} | "
            f"{c['signals']} ({c['bet_signals']}) | {c['trades']} | "
            f"{c['price_tick_rows']:,} |")
    lines += ["", "## Trades <-> positions correlation audit", "",
              f"- trades={audit['summary']['n_trades']} open={audit['summary']['n_open']} "
              f"exchange_correlation={audit['summary']['exchange_correlation']}",
              f"- finding counts: {audit['summary']['finding_counts'] or '{}'}", ""]
    flagged = [t for t in audit["trades"] if t["findings"]]
    if flagged:
        lines += ["| Trade | Ticker | Side | Status | Signal | Findings |",
                  "|---:|---|---|---|---:|---|"]
        for t in flagged:
            lines.append(f"| {t['id']} | {t['ticker']} | {t['side']} | {t['status']} | "
                         f"{t['signal_id']} | {', '.join(t['findings'])} |")
        lines.append("")
    if audit["event_conflicts"]:
        lines += ["### Same-event open-trade conflicts (REVIEW ONLY — never auto-hedged)", "",
                  "| Trades | Event | Classification |", "|---|---|---|"]
        for c in audit["event_conflicts"]:
            lines.append(f"| {c['trade_ids']} | {c['event']} | {c['classification']} |")
        lines.append("")
    if audit["snapshot_findings"]:
        lines += ["### Exchange snapshot findings", ""]
        for s in audit["snapshot_findings"]:
            lines.append(f"- {s['code']} {s['ticker']} {s['side']} qty={s['quantity']}")
        lines.append("")
    lines += [
        "## Interpretation",
        "",
        "- `REJECT_LINKED` / `SIDE_FLIP_VS_SIGNAL` trades must never be treated as "
        "model positions: the linked signal did not authorise that ticker+side. "
        "They are flagged for owner reconciliation (issue #389) — this audit "
        "cancels and hedges nothing.",
        "- A resting order is not a filled position. Exchange correlation needs "
        "BOTH a positions snapshot (filled) and an open-orders snapshot "
        "(resting), matched on ticker+side+quantity — ticker presence alone "
        "proves nothing.",
        "- New-sport markets existing in the DB is NOT coverage: with zero "
        "games/team_stats/signals, no model probability exists for these "
        "sports yet. Registry + fail-closed models are the honest first step; "
        "Tier-B ingest in Actions and calibration sample sizes come next.",
        "",
    ]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--positions-json", default=None,
                    help="JSON list [{ticker,side,quantity}] from a GET-only exchange snapshot")
    ap.add_argument("--open-orders-json", default=None)
    ap.add_argument("--out-md", default=None)
    ap.add_argument("--out-json", default=None)
    args = ap.parse_args(argv)

    from .db import connect_readonly, sha256_file
    path = Path(args.db)
    before = sha256_file(path) if path.exists() else ""
    conn = connect_readonly(path)
    try:
        coverage = coverage_audit(conn)
        def _load(p):
            if not p:
                return None
            data = json.loads(Path(p).read_text(encoding="utf-8"))
            return data.get("positions", data) if isinstance(data, dict) else data
        audit = audit_trades_positions(
            conn, positions=_load(args.positions_json),
            open_orders=_load(args.open_orders_json))
    finally:
        conn.close()
    after = sha256_file(path) if path.exists() else ""
    md = render_report(coverage, audit, db_path=str(path),
                       db_sha256_before=before, db_sha256_after=after)
    if args.out_md:
        Path(args.out_md).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out_md).write_text(md, encoding="utf-8")
    if args.out_json:
        Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out_json).write_text(json.dumps(
            {"coverage": coverage, "audit": audit,
             "db_sha256_before": before, "db_sha256_after": after},
            indent=2, default=str), encoding="utf-8")
    print(md)
    for sport, c in coverage.items():
        print(f"{sport:8s} markets={c['markets']:>6,} games={c['games']} "
              f"team_stats={c['team_stats']} signals={c['signals']} "
              f"trades={c['trades']}")
    print(f"trades={audit['summary']['n_trades']} open={audit['summary']['n_open']} "
          f"findings={audit['summary']['finding_counts']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

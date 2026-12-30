"""Eight-sport coverage expansion — research only (session sh0a099c18, #387).

Complements #376 (arena/688f5eaf, whose branch never reached origin — this
file is deliberately suffix-isolated so a later 688f5eaf push cannot collide
with it) and #377 (arena/b682dfa8, which owns the pipeline.py event-direction
wiring; this module does NOT touch pipeline.py and implements only the
coverage-registry / model / audit lane plus a standalone read-only candidate
classifier for integration review).

Hard policy boundaries (owner directive, 2026-12-30):

* RESEARCH-ONLY. This module imports no Kalshi client, contains no order
  placement/cancellation function, and opens every database read-only
  (``mode=ro`` via :func:`savehumanity.db.connect_readonly`).
* NO HEDGING. When open trades on one event back opposing outcomes the audit
  reports ``HEDGE_REVIEW`` / ``REVIEW_ONLY_NO_AUTOMATIC_HEDGE`` for a human
  owner. It never emits, places, or recommends an offsetting order to
  "reduce risk" — ``hedge_orders_emitted`` is structurally 0.
* TRADE<->POSITION CORRELATION. Every trade row is checked for a correlating
  signal row (ticker+side match, BET decision), a market row, and an exchange
  order id. A trade without that correlation is an ERROR finding, never
  silently accepted. Exchange-side positions (authenticated GET) are *not*
  fetched here: no API key is read in this session (keys live in Actions
  secrets); the DB ``kalshi_order_id`` is the correlation key available
  offline, and the report says so plainly.

Model discipline mirrors :mod:`savehumanity.category_models`: pure functions,
stdlib only, deterministic, and every model returns ``None`` (never a guessed
0.5) when its required inputs are missing or invalid. Documented priors
(margin SDs, cricket format SDs, Elo scale) are marked VERIFY — they are
starting points to be re-estimated from verified finals, not fitted values.
"""
from __future__ import annotations

import argparse
import json
import math
import sqlite3
from pathlib import Path

EPS = 1e-9

# ---------------------------------------------------------------------------
# Registry — evidenced series prefixes only.
#
# Evidence standard (same as config.py waves): a prefix is listed here only
# when market titles/series rows for it exist in the tracked demo DB
# (data/savehumanity.db, read-only audit 2026-12-30, sha256 5cb195be…).
# Prefixes with NO DB evidence (all of MMA) are listed empty on purpose —
# inventing a ticker guess would fabricate coverage coverage.
# ---------------------------------------------------------------------------

#: sport slug -> registry entry. ``espn_segment`` is the collectors.SPORT_MAP
#: (espn_sport, espn_league) pair, or None when no segment was added because
#: the slug could not be verified from this sandbox (egress to ESPN is
#: blocked here; the collectors fail soft with provenance either way).
SPORT_REGISTRY: dict[str, dict] = {
    "nhl": {
        "sport": "NHL", "category": "NHL",
        "series_prefixes_evidenced": ("KXNHL",),
        "league_labels": ("NHL",),
        "espn_key": "NHL", "espn_segment": ("hockey", "nhl"),
        "model_family": "independent_poisson_regulation_plus_ot",
        "structure": "binary_pair_no_draw_ot_decides",
        "margin_sd_prior": 2.8,  # goals; VERIFY — re-estimate from verified finals
    },
    "soccer": {
        "sport": "Soccer", "category": "Soccer",
        "series_prefixes_evidenced": (
            "KXEPL", "KXENGNL", "KXEFL", "KXBUNDESLIGA", "KXLALIGA",
            "KXSERIEA", "KXLIGAMX", "KXLIGAPORTUGAL", "KXALEAGUE",
            "KXISRPL", "KXSAUDIPL", "KXBELGIANPL", "KXVLEAGUE1",
        ),
        "league_labels": ("Soccer", "EPL", "MLS"),
        "espn_key": "EPL", "espn_segment": ("soccer", "eng.1"),
        "model_family": "independent_poisson_three_way",
        "structure": "three_way_home_draw_away",
        "margin_sd_prior": 1.7,  # goals; VERIFY
    },
    "tennis": {
        "sport": "Tennis", "category": "Tennis",
        # KXITF* titles verified in DB; KXSIXKINGSMATCH ("Alexander Zverev
        # wins") was category=Other until the config wave in this change.
        "series_prefixes_evidenced": ("KXITF", "KXSIXKINGSMATCH"),
        "league_labels": ("Tennis", "ATP", "WTA"),
        "espn_key": None, "espn_segment": None,  # slug unverified here; not invented
        "model_family": "point_game_set_match_hierarchy",
        "structure": "binary_pair_best_of_sets",
        "margin_sd_prior": None,
    },
    "golf": {
        "sport": "Golf", "category": "Golf",
        # Single evidenced row at audit time: KXPGATOUR-MAST27-BKOE
        # "Masters Tournament: Brooks Koepka wins" (was category=Other).
        "series_prefixes_evidenced": ("KXPGATOUR",),
        "league_labels": ("Golf", "PGA"),
        "espn_key": "PGA", "espn_segment": ("golf", "pga"),
        "model_family": "field_rating_softmax",
        "structure": "multi_competitor_field_winner",
        "margin_sd_prior": None,
    },
    "mma": {
        "sport": "MMA", "category": "MMA",
        # NO evidenced series in the tracked DB (searched KXUFC/KXMMA/KX*…):
        # taxonomy + models only. Token fallbacks in config.py classify a
        # future UFC/MMA series if/when one is actually ingested.
        "series_prefixes_evidenced": (),
        "league_labels": ("MMA", "UFC"),
        "espn_key": None, "espn_segment": None,
        "model_family": "rating_logistic_with_method_shares",
        "structure": "binary_pair",
        "margin_sd_prior": None,
    },
    "cricket": {
        "sport": "Cricket", "category": "Cricket",
        # KXT20MATCH/KXODIMATCH/KXWT20MATCH already mapped; KXWODIMATCH
        # ("Uttarakhand Women wins") was Other until this change.
        "series_prefixes_evidenced": (
            "KXT20MATCH", "KXODIMATCH", "KXWT20MATCH", "KXWODIMATCH"),
        "league_labels": ("Cricket",),
        "espn_key": None, "espn_segment": None,
        "model_family": "normal_margin_and_totals_by_format",
        "structure": "binary_pair_tie_abandon_per_venue_rules",
        "margin_sd_prior": None,  # format-dependent; see CRICKET_MARGIN_SD
    },
    "boxing": {
        "sport": "Boxing", "category": "Boxing",
        # KXBOXING: 8 markets / 4 bouts at audit time ("Kazuto Ioka wins"…),
        # category=Other until this change. (Corrects #376's earlier
        # "boxing 0" note, which pre-dated later ingest cycles on main.)
        "series_prefixes_evidenced": ("KXBOXING",),
        "league_labels": ("Boxing",),
        "espn_key": None, "espn_segment": None,
        "model_family": "rating_logistic_with_method_shares",
        "structure": "binary_pair",
        "margin_sd_prior": None,
    },
    "rugby": {
        "sport": "Rugby", "category": "Rugby",
        # KXPREMMATCH (Premiership Rugby): 4 markets at audit time
        # ("Northampton Saints wins"…), category=Other until this change.
        # Listed events carry 2 tickers (binary), but union rugby can draw —
        # the model keeps a draw band; position equivalence requires a
        # stored 2-ticker event (see winning_team_for).
        "series_prefixes_evidenced": ("KXPREMMATCH",),
        "league_labels": ("Rugby",),
        "espn_key": None, "espn_segment": None,
        "model_family": "normal_margin_three_way",
        "structure": "draw_possible_in_rules_binary_as_listed",
        "margin_sd_prior": 13.5,  # points, union; VERIFY
    },
}

try:  # geo-block honesty is owned by category_gates; reuse, never restate loosely
    from .category_gates import GEO_BLOCKED_CATEGORIES
except Exception:  # pragma: no cover - import cycle guard
    GEO_BLOCKED_CATEGORIES = frozenset({
        "NHL", "Soccer", "Tennis", "Cricket", "Golf", "Rugby", "MMA", "Boxing"})


def registry_entry(sport: str) -> dict | None:
    """Registry entry by slug ('nhl') or category label ('NHL'), else None."""
    if not sport:
        return None
    key = str(sport).strip().lower()
    if key in SPORT_REGISTRY:
        return dict(SPORT_REGISTRY[key])
    for entry in SPORT_REGISTRY.values():
        if entry["category"].lower() == key:
            return dict(entry)
    return None


# ---------------------------------------------------------------------------
# Small numeric helpers (math.erf based; no import cycle with estimators)
# ---------------------------------------------------------------------------

def _clip01(p: float) -> float:
    return min(1.0, max(0.0, float(p)))


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _valid_rate(v, lo=0.0, hi=None) -> bool:
    return (v is not None and isinstance(v, (int, float))
            and math.isfinite(float(v)) and float(v) >= lo
            and (hi is None or float(v) <= hi)
            and not isinstance(v, bool))


def _valid_number(v) -> bool:
    """Any finite real (negative margins/ratings are legitimate inputs)."""
    return (v is not None and isinstance(v, (int, float))
            and not isinstance(v, bool) and math.isfinite(float(v)))


# ---------------------------------------------------------------------------
# Poisson family — soccer (3-way) and NHL (regulation + OT)
# ---------------------------------------------------------------------------

def poisson_pmf(k: int, lam: float) -> float:
    """P(X = k) for Poisson(lam); 0.0 outside the support."""
    if not _valid_rate(lam) or k < 0:
        return 0.0
    lam = float(lam)
    if lam == 0:
        return 1.0 if k == 0 else 0.0
    return math.exp(-lam + k * math.log(lam) - math.lgamma(k + 1))


def _poisson_probs(home_mean, away_mean, *, max_goals: int | None = None):
    """(p_home, p_draw, p_away, joint) from independent Poisson scorelines.

    The grid limit adapts to the larger mean (mean + 12 SD + 12) so the
    truncated tail mass is < 1e-12 for any sane scoring mean — a fixed
    12-goal cap silently lost ~2e-5 of probability mass at mean 3.0
    (caught by test_nhl_poisson_plus_ot). ``joint`` is the full grid row
    list used for totals/BTTS.
    """
    if not _valid_rate(home_mean) or not _valid_rate(away_mean):
        return None
    hm, am = float(home_mean), float(away_mean)
    if max_goals is None:
        peak = max(hm, am)
        max_goals = int(peak + 12.0 * math.sqrt(peak + 1.0) + 12)
    ph = [poisson_pmf(i, hm) for i in range(max_goals + 1)]
    pa = [poisson_pmf(i, am) for i in range(max_goals + 1)]
    home = draw = away = 0.0
    joint = []
    for i, phi in enumerate(ph):
        row = []
        for j, paj in enumerate(pa):
            p = phi * paj
            row.append(p)
            if i > j:
                home += p
            elif i == j:
                draw += p
            else:
                away += p
        joint.append(row)
    return home, draw, away, joint


def soccer_probs(home_xg, away_xg, *, total_line: float = 2.5) -> dict | None:
    """3-way match probabilities from independent-Poisson expected goals.

    Draws are real outcomes in soccer, so — unlike the binary pipeline sports
    — this returns home/draw/away plus the two derived markets Kalshi lists
    heavily (totals line, both-teams-to-score). Returns None on missing or
    negative xG: a made-up lambda would fabricate an edge.
    """
    res = _poisson_probs(home_xg, away_xg)
    if res is None:
        return None
    home, draw, away, joint = res
    over = sum(p for i, row in enumerate(joint) for j, p in enumerate(row)
               if i + j > total_line)
    btts = sum(p for i, row in enumerate(joint) for j, p in enumerate(row)
               if i >= 1 and j >= 1)
    return {
        "home_win": _clip01(home), "draw": _clip01(draw),
        "away_win": _clip01(away),
        "total_over": _clip01(over), "total_line": float(total_line),
        "btts": _clip01(btts),
        "home_xg": float(home_xg), "away_xg": float(away_xg),
    }


def nhl_probs(home_mean, away_mean, *, ot_home_win_prob: float = 0.5) -> dict | None:
    """NHL probabilities: regulation Poisson, tied game decided in OT/shootout.

    Kalshi NHL game markets are binary (the shootout always produces a
    winner), so the regulation-draw mass is split by ``ot_home_win_prob``
    (documented 0.5 prior — a team-strength OT edge must be supplied by the
    caller, never invented here). Returns None on missing/invalid inputs.
    """
    if not _valid_rate(ot_home_win_prob, 0.0, 1.0):
        return None
    res = _poisson_probs(home_mean, away_mean)
    if res is None:
        return None
    reg_home, reg_draw, reg_away, _ = res
    ot = float(ot_home_win_prob)
    return {
        "home_win": _clip01(reg_home + reg_draw * ot),
        "away_win": _clip01(reg_away + reg_draw * (1.0 - ot)),
        "regulation_home": _clip01(reg_home),
        "regulation_draw": _clip01(reg_draw),
        "regulation_away": _clip01(reg_away),
        "ot_home_win_prob": ot,
    }


# ---------------------------------------------------------------------------
# Tennis — point -> game -> set -> match hierarchy (exact DP, no simulation)
# ---------------------------------------------------------------------------

def _win_by_two_from_tie(p: float) -> float:
    q = 1.0 - p
    denom = p * p + q * q
    return (p * p / denom) if denom > 0 else 0.5


def _game_prob_from_point(p: float) -> float:
    q = 1.0 - p
    win_4_0 = p ** 4
    win_4_1 = 4 * p ** 4 * q
    win_4_2 = 10 * p ** 4 * q * q
    reach_deuce = 20 * p ** 3 * q ** 3
    return win_4_0 + win_4_1 + win_4_2 + reach_deuce * _win_by_two_from_tie(p)


def _tiebreak_prob_from_point(p: float) -> float:
    q = 1.0 - p
    win = sum(math.comb(6 + k, k) * p ** 7 * q ** k for k in range(6))
    reach_6_6 = math.comb(12, 6) * p ** 6 * q ** 6
    return win + reach_6_6 * _win_by_two_from_tie(p)


def _set_prob_from_game(pg: float, p_tb: float) -> float:
    qg = 1.0 - pg
    win = sum(math.comb(5 + k, k) * pg ** 6 * qg ** k for k in range(5))  # 6-0..6-4
    win += math.comb(10, 5) * pg ** 5 * qg ** 5 * pg * pg                  # 7-5
    # 6-6 is only reachable via 5-5 then a split pair (2*p*q); C(12,6) would
    # overcount paths that had already ended 6-4 — symmetry at pg=0.5 (set
    # prob must be exactly 0.5) pins this term.
    win += math.comb(10, 5) * pg ** 5 * qg ** 5 * 2 * pg * qg * p_tb       # 7-6 via tiebreak
    return _clip01(win)


def tennis_probs(point_prob, *, best_of: int = 3) -> dict | None:
    """Match probabilities from a single point-win probability (side A).

    ``best_of`` is 3 or 5 sets. The hierarchy is computed exactly (closed
    forms for game/tiebreak, binomial sums for set/match); no Monte Carlo, so
    results are byte-reproducible. Returns None when ``point_prob`` is not a
    probability in (0, 1) — a 0/1 point probability is a data error here.
    """
    if not _valid_rate(point_prob, 0.0, 1.0) or float(point_prob) in (0.0, 1.0):
        return None
    if best_of not in (3, 5):
        return None
    p = float(point_prob)
    game = _clip01(_game_prob_from_point(p))
    tb = _clip01(_tiebreak_prob_from_point(p))
    set_p = _set_prob_from_game(game, tb)
    sets_needed = best_of // 2 + 1
    # P(win match) = sum over the loser's set count k < sets_needed.
    match = 0.0
    qs = 1.0 - set_p
    for k in range(sets_needed):
        match += math.comb(sets_needed - 1 + k, k) * set_p ** sets_needed * qs ** k
    return {
        "point": p, "game": game, "tiebreak": tb, "set": set_p,
        "match": _clip01(match), "best_of": int(best_of),
    }


# ---------------------------------------------------------------------------
# Golf — multi-competitor field (softmax over ratings)
# ---------------------------------------------------------------------------

def golf_field_probs(ratings: dict | None, *, temperature: float = 1.0) -> dict | None:
    """Winner probabilities for a golf field via softmax(rating / temperature).

    Ratings are caller-supplied strengths (e.g. strokes-gained based); this
    function only normalises them. Temperature 1.0 is the plain softmax; a
    temperature below 1 sharpens, above 1 flattens — it is a calibration
    knob to be fitted out-of-sample, defaulting to the neutral value.
    Returns None with fewer than 2 entrants or any missing/non-finite rating.
    """
    if not ratings or len(ratings) < 2 or not _valid_rate(temperature) \
            or float(temperature) <= 0:
        return None
    vals = {}
    for name, r in ratings.items():
        if not _valid_rate(r):
            return None
        vals[str(name)] = float(r)
    m = max(vals.values())
    exps = {k: math.exp((v - m) / float(temperature)) for k, v in vals.items()}
    total = sum(exps.values())
    if total <= 0:
        return None
    return {k: _clip01(v / total) for k, v in exps.items()}


# ---------------------------------------------------------------------------
# MMA / boxing — rating logistic (Elo) + method-of-victory shares
# ---------------------------------------------------------------------------

def rating_win_prob(rating_a, rating_b, *, scale: float = 400.0,
                    edge_a: float = 0.0) -> float | None:
    """P(A beats B) = 1 / (1 + 10^(-(ra - rb + edge)/scale)).

    ``scale`` 400 is the classic Elo divisor (documented prior, VERIFY per
    sport — fight sports are typically flatter). ``edge_a`` is an explicit
    caller-supplied adjustment (e.g. reach/striking differential in rating
    points); it defaults to 0 and is never fitted inside this function.
    """
    if not _valid_number(rating_a) or not _valid_number(rating_b) \
            or not _valid_rate(scale) or float(scale) <= 0 \
            or not _valid_number(edge_a or 0.0):
        return None
    diff = float(rating_a) - float(rating_b) + float(edge_a or 0.0)
    z = -(diff / float(scale)) * math.log(10.0)
    z = max(min(z, 35.0), -35.0)
    return _clip01(1.0 / (1.0 + math.exp(z)))


def method_probs(win_prob, method_shares: dict | None, *, side: str = "a") -> dict | None:
    """Joint P(side wins BY method) from a win prob and historical shares.

    ``method_shares`` maps method -> share of that side's wins (must sum to
    ~1 within 1e-6, e.g. {"ko": .55, "submission": .25, "decision": .20}).
    Returns None on missing/invalid shares — method markets without a
    verified share history must not be priced from a guess.
    """
    if not _valid_rate(win_prob, 0.0, 1.0) or not method_shares:
        return None
    total = 0.0
    clean = {}
    for method, share in method_shares.items():
        if not _valid_rate(share, 0.0, 1.0):
            return None
        clean[str(method)] = float(share)
        total += float(share)
    if abs(total - 1.0) > 1e-6:
        return None
    p = float(win_prob)
    return {m: _clip01(p * s) for m, s in clean.items()}


# ---------------------------------------------------------------------------
# Normal-margin family — rugby (3-way) and cricket (by format)
# ---------------------------------------------------------------------------

def normal_margin_probs(expected_margin, sd, *, draw_band: float = 0.5) -> dict | None:
    """{home, draw, away} for an integer-valued margin ~ Normal(mu, sd).

    ``draw_band`` 0.5 means margins of exactly 0 (within half a point/run)
    count as a draw/tie — correct for integer-scored sports.
    """
    if not _valid_number(expected_margin) \
            or not _valid_rate(sd) or float(sd) <= 0 or draw_band < 0:
        return None
    mu, sd = float(expected_margin), float(sd)
    home = 1.0 - _norm_cdf((float(draw_band) - mu) / sd)
    draw = _norm_cdf((float(draw_band) - mu) / sd) - _norm_cdf(
        (-float(draw_band) - mu) / sd)
    return {"home_win": _clip01(home), "draw": _clip01(draw),
            "away_win": _clip01(1.0 - home - draw)}


RUGBY_MARGIN_SD_PRIOR = 13.5  # union points; VERIFY from verified finals

#: Documented VERIFY priors for cricket margin SD (runs) by format. Test
#: cricket is a different variance regime from T20 — a single SD would be
#: false precision, hence the format key (also why estimators.py deliberately
#: carries no single "Cricket" MARGIN_SD entry).
CRICKET_MARGIN_SD: dict[str, float] = {"t20": 45.0, "odi": 60.0, "test": 90.0}
CRICKET_TOTAL_SD: dict[str, float] = {"t20": 35.0, "odi": 45.0, "test": 120.0}


def rugby_probs(expected_margin, sd: float = RUGBY_MARGIN_SD_PRIOR) -> dict | None:
    """3-way union-rugby probabilities (draws exist in the rules)."""
    return normal_margin_probs(expected_margin, sd)


def cricket_probs(expected_margin_runs, *, format: str = "odi",
                  sd: float | None = None) -> dict | None:
    """{home_win, tie, away_win} for a cricket match winner market.

    ``format`` selects the documented VERIFY prior SD when ``sd`` is not
    supplied. Note Kalshi cricket contracts resolve per venue rules
    (abandoned/no-result handling) — this model prices the played-match
    margin only and says so in the report; it does not guess venue rules.
    """
    use_sd = float(sd) if sd is not None else CRICKET_MARGIN_SD.get(
        str(format).lower())
    if use_sd is None:
        return None
    res = normal_margin_probs(expected_margin_runs, use_sd)
    if res is None:
        return None
    return {"home_win": res["home_win"], "tie": res["draw"],
            "away_win": res["away_win"], "sd_runs": use_sd,
            "format": str(format).lower()}


def cricket_total_prob(expected_total, threshold, *, format: str = "odi",
                       sd: float | None = None) -> float | None:
    """P(team total >= threshold) under a Normal totals model."""
    if not _valid_rate(expected_total) or not _valid_rate(threshold):
        return None
    use_sd = float(sd) if sd is not None else CRICKET_TOTAL_SD.get(str(format).lower())
    if use_sd is None or use_sd <= 0:
        return None
    return _clip01(1.0 - _norm_cdf((float(threshold) - float(expected_total)) / use_sd))


# ---------------------------------------------------------------------------
# Read-only DB audits
# ---------------------------------------------------------------------------

def _open_readonly(db) -> tuple[sqlite3.Connection, bool]:
    """(connection, owned) — path inputs open strictly read-only."""
    if isinstance(db, sqlite3.Connection):
        return db, False
    path = Path(db)
    try:
        from .db import connect_readonly
        return connect_readonly(path), True
    except Exception:
        uri = f"{path.expanduser().resolve().as_uri()}?mode=ro"
        conn = sqlite3.connect(uri, uri=True)
        conn.row_factory = sqlite3.Row
        return conn, True


def _rows(conn, sql: str, params=()) -> list[dict]:
    cur = conn.execute(sql, params)
    cols = [d[0] for d in cur.description] if cur.description else []
    out = []
    for r in cur.fetchall():
        if hasattr(r, "keys"):
            out.append({k: r[k] for k in r.keys()})
        else:
            out.append(dict(zip(cols, r)))
    return out


def _prefix_clause(prefixes: tuple[str, ...], column: str) -> tuple[str, tuple]:
    if not prefixes:
        return "1=0", ()
    clause = " OR ".join(f"{column} LIKE ?" for _ in prefixes)
    return clause, tuple(f"{p}%" for p in prefixes)


def coverage_audit(db) -> dict:
    """Per-sport coverage measured read-only from the tracked DB.

    ``db`` is a sqlite3 connection or a filesystem path (opened ``mode=ro``;
    a path that does not exist raises rather than creating an empty DB).
    Readiness is reported, never promoted: markets without any games /
    team_stats inputs are ``MARKETS_ONLY_NO_MODEL_INPUTS`` — the model
    families above still return None until real inputs exist.
    """
    conn, owned = _open_readonly(db)
    try:
        sports = {}
        for slug, entry in SPORT_REGISTRY.items():
            prefixes = entry["series_prefixes_evidenced"]
            cat = entry["category"]
            pfx_sql, pfx_params = _prefix_clause(prefixes, "series_ticker")
            by_cat = _rows(conn, "SELECT COUNT(*) n FROM markets WHERE category=?", (cat,))[0]["n"]
            by_pfx = _rows(conn, f"SELECT COUNT(*) n FROM markets WHERE {pfx_sql}",
                           pfx_params)[0]["n"] if prefixes else 0
            union_rows = _rows(
                conn,
                f"SELECT ticker, series_ticker, title FROM markets "
                f"WHERE category=? OR {pfx_sql}", (cat, *pfx_params)) if prefixes else \
                _rows(conn, "SELECT ticker, series_ticker, title FROM markets WHERE category=?", (cat,))
            union_tickers = {r["ticker"] for r in union_rows}
            series_breakdown = []
            if prefixes:
                for r in _rows(conn,
                               f"SELECT series_ticker, COUNT(*) n, MIN(title) example_title "
                               f"FROM markets WHERE {pfx_sql} GROUP BY series_ticker "
                               f"ORDER BY n DESC", pfx_params):
                    series_breakdown.append(
                        {"series_ticker": r["series_ticker"], "markets": int(r["n"]),
                         "example_title": r["example_title"]})
            res_sql, res_params = _prefix_clause(prefixes, "series_ticker")
            resolutions = _rows(
                conn,
                f"SELECT COUNT(*) n FROM market_resolutions "
                f"WHERE category=? OR {res_sql}", (cat, *res_params))[0]["n"] \
                if prefixes else _rows(
                    conn, "SELECT COUNT(*) n FROM market_resolutions WHERE category=?",
                    (cat,))[0]["n"]
            labels = entry["league_labels"]
            ph = ",".join("?" * len(labels))
            games = _rows(conn, f"SELECT COUNT(*) n FROM games WHERE league IN ({ph})",
                          labels)[0]["n"]
            team_stats = _rows(
                conn, f"SELECT COUNT(*) n FROM team_stats WHERE league IN ({ph})",
                labels)[0]["n"]
            signals = trades = 0
            if union_tickers:
                # Chunked IN() to stay well under SQLite's variable limit.
                tickers = sorted(union_tickers)
                for i in range(0, len(tickers), 500):
                    chunk = tickers[i:i + 500]
                    ph2 = ",".join("?" * len(chunk))
                    signals += _rows(conn, f"SELECT COUNT(*) n FROM signals WHERE ticker IN ({ph2})",
                                     chunk)[0]["n"]
                    trades += _rows(conn, f"SELECT COUNT(*) n FROM trades WHERE ticker IN ({ph2})",
                                    chunk)[0]["n"]
            if not union_tickers:
                status = "NO_EVIDENCED_MARKETS"
            elif games == 0 and team_stats == 0:
                status = "MARKETS_ONLY_NO_MODEL_INPUTS"
            else:
                status = "MODEL_INPUTS_PRESENT"
            sports[slug] = {
                "sport": entry["sport"], "category": cat,
                "status": status,
                "markets_by_category": int(by_cat),
                "markets_by_evidenced_prefix": int(by_pfx),
                "markets_union": len(union_tickers),
                "series_breakdown": series_breakdown,
                "resolutions": int(resolutions),
                "resolutions_present": int(resolutions) > 0,
                "games": int(games), "team_stats": int(team_stats),
                "signals_on_these_markets": int(signals),
                "trades_on_these_markets": int(trades),
                "model_family": entry["model_family"],
                "structure": entry["structure"],
                "espn_key": entry["espn_key"],
                "espn_segment": list(entry["espn_segment"]) if entry["espn_segment"] else None,
                "geo_blocked_research_only": cat in GEO_BLOCKED_CATEGORIES,
            }
        return {
            "sports": sports,
            "research_only": True,
            "orders_placed": 0, "orders_cancelled": 0, "hedge_orders_emitted": 0,
            "policy": "RESEARCH_ONLY_NO_AUTOMATIC_HEDGE",
        }
    finally:
        if owned:
            conn.close()


def team_suffix(ticker: str) -> str:
    """Outcome suffix of a Kalshi ticker: 'KXNBAGAME-…-MIA' -> 'MIA'."""
    return str(ticker).rsplit("-", 1)[-1]


def winning_team_for(ticker: str, side: str, event_tickers: list[str]) -> str | None:
    """Team whose win pays this (ticker, side) holder — binary pair events only.

    YES on A pays iff A wins; NO on A pays iff A loses, i.e. iff the *other*
    leg's team wins. That equivalence (YES-A ≡ NO-B) is valid only when the
    event has exactly two tickers; for 3-way/other events it returns None
    and callers must not claim a direction.
    """
    if len(event_tickers) != 2 or ticker not in event_tickers:
        return None
    if str(side).lower() == "yes":
        return team_suffix(ticker)
    others = [t for t in event_tickers if t != ticker]
    return team_suffix(others[0]) if others else None


def _event_for(ticker: str, market_event: dict) -> str:
    return market_event.get(ticker) or str(ticker).rsplit("-", 1)[0]


def position_integrity_audit(db) -> dict:
    """Read-only trades<->signals/markets correlation audit (report only).

    Checks every trade row for a correlating BET signal (same ticker+side),
    a market row, and an exchange order id; then groups OPEN trades by event
    and normalises direction (YES-A ≡ NO-B for binary pair events):

    * opposing normalised teams on one event -> ``HEDGE_REVIEW`` finding —
      reported for human disposition, NEVER offset by an order here;
    * multiple open legs backing the same team -> ``DUPLICATE_STACKING``;
    * multiple open legs on a non-binary event -> conservative
      ``NONBINARY_EVENT_STACKING`` (no safe direction equivalence exists).

    Resting legs are not filled positions: executed-like and resting units
    are tallied separately so a resting stack can never masquerade as a
    filled hedge (or vice versa).
    """
    conn, owned = _open_readonly(db)
    try:
        try:
            from .db import OPEN_TRADE_STATUSES
            open_statuses = tuple(OPEN_TRADE_STATUSES)
        except Exception:  # pragma: no cover
            open_statuses = ("pending", "accepted", "open", "resting",
                             "matched", "executed", "filled", "placed", "placed_local")
        filled_like = {"executed", "filled", "matched"}
        findings: list[dict] = []

        def finding(level, code, detail, **extra):
            out = {"level": level, "code": code, "detail": detail}
            out.update(extra)
            findings.append(out)

        trade_rows = _rows(conn,
                           "SELECT t.id, t.signal_id, t.ticker, t.side, t.units, "
                           "t.status, t.kalshi_order_id, t.strategy_id, "
                           "t.client_order_id, s.decision AS sig_decision, "
                           "s.side AS sig_side, s.ticker AS sig_ticker, "
                           "m.event_ticker AS market_event "
                           "FROM trades t "
                           "LEFT JOIN signals s ON s.id = t.signal_id "
                           "LEFT JOIN markets m ON m.ticker = t.ticker "
                           "ORDER BY t.id")
        market_event = {}
        tickers_by_event: dict[str, set] = {}
        for r in _rows(conn, "SELECT ticker, event_ticker FROM markets"):
            ev = r["event_ticker"] or str(r["ticker"]).rsplit("-", 1)[0]
            market_event[r["ticker"]] = ev
            tickers_by_event.setdefault(ev, set()).add(r["ticker"])

        open_trades = []
        for t in trade_rows:
            tid = t["id"]
            is_open = str(t["status"]).lower() in open_statuses
            if is_open:
                open_trades.append(t)
            if t["sig_ticker"] is None:
                finding("ERROR", "ORPHAN_SIGNAL",
                        f"trade {tid} has no correlating signal row "
                        f"(signal_id={t['signal_id']})", trade_id=tid)
            else:
                if t["sig_ticker"] != t["ticker"] or str(t["sig_side"]).lower() != str(t["side"]).lower():
                    finding("ERROR", "SIGNAL_MISMATCH",
                            f"trade {tid} ({t['ticker']}/{t['side']}) does not match "
                            f"its signal {t['signal_id']} ({t['sig_ticker']}/{t['sig_side']})",
                            trade_id=tid)
                if str(t["sig_decision"]).upper() != "BET":
                    finding("ERROR" if is_open else "WARN", "NON_BET_SIGNAL_TRADE",
                            f"trade {tid} hangs off signal {t['signal_id']} with "
                            f"decision={t['sig_decision']} (status={t['status']})",
                            trade_id=tid)
            if t["ticker"] not in market_event:
                finding("ERROR", "ORPHAN_MARKET",
                        f"trade {tid} ticker {t['ticker']} has no market row",
                        trade_id=tid)
            if not t["kalshi_order_id"]:
                lvl = "ERROR" if str(t["status"]).lower() in filled_like else "WARN"
                finding(lvl, "MISSING_ORDER_ID",
                        f"trade {tid} (status={t['status']}) has no kalshi_order_id; "
                        "exchange correlation cannot be proven from the DB",
                        trade_id=tid)

        # Event-direction grouping over open trades.
        by_event: dict[str, list[dict]] = {}
        for t in open_trades:
            ev = _event_for(t["ticker"], market_event)
            by_event.setdefault(ev, []).append(t)

        event_summaries = []
        for ev in sorted(by_event):
            legs = by_event[ev]
            ev_tickers = sorted(tickers_by_event.get(ev, {l["ticker"] for l in legs}))
            normalised = []
            for leg in legs:
                team = winning_team_for(leg["ticker"], leg["side"], ev_tickers)
                normalised.append({**leg, "backed_team": team})
            teams = {n["backed_team"] for n in normalised if n["backed_team"]}
            exec_units = sum(float(n["units"] or 0) for n in normalised
                             if str(n["status"]).lower() in filled_like)
            rest_units = sum(float(n["units"] or 0) for n in normalised
                             if str(n["status"]).lower() not in filled_like)
            entry = {
                "event_ticker": ev,
                "n_open_legs": len(legs),
                "n_tickers_in_event": len(ev_tickers),
                "backed_teams": sorted(teams),
                "executed_units": round(exec_units, 4),
                "resting_units": round(rest_units, 4),
                "legs": [{"trade_id": n["id"], "ticker": n["ticker"], "side": n["side"],
                          "status": n["status"], "units": n["units"],
                          "backed_team": n["backed_team"],
                          "strategy_id": n["strategy_id"]} for n in normalised],
                "classification": "SINGLE",
            }
            if len(legs) > 1 and len(teams) > 1:
                entry["classification"] = "HEDGE_REVIEW"
                finding("ERROR", "HEDGE_OPPOSING_EXPOSURE_PRESENT",
                        f"event {ev} has open exposure backing opposing outcomes "
                        f"{sorted(teams)} — review by a human owner; this audit "
                        "emits no hedge/offset order",
                        event_ticker=ev,
                        trade_ids=[n["id"] for n in normalised])
            elif len(legs) > 1 and len(teams) == 1 and len(ev_tickers) == 2:
                entry["classification"] = "DUPLICATE_STACKING"
                finding("WARN", "DUPLICATE_STACKING",
                        f"event {ev} stacks {len(legs)} open legs on the same "
                        f"outcome {sorted(teams)} (YES-A ≡ NO-B) — one correlating "
                        "position per direction is the policy",
                        event_ticker=ev,
                        trade_ids=[n["id"] for n in normalised])
            elif len(legs) > 1 and len(ev_tickers) != 2:
                entry["classification"] = "NONBINARY_EVENT_STACKING"
                finding("WARN", "NONBINARY_EVENT_STACKING",
                        f"event {ev} has {len(legs)} open legs across "
                        f"{len(ev_tickers)} tickers; no binary direction "
                        "equivalence exists, so coexistence is flagged conservatively",
                        event_ticker=ev,
                        trade_ids=[n["id"] for n in normalised])
            event_summaries.append(entry)

        bet_without_trade = _rows(
            conn,
            "SELECT s.id FROM signals s LEFT JOIN trades t ON t.signal_id = s.id "
            "WHERE s.decision='BET' AND t.id IS NULL")
        for r in bet_without_trade:
            finding("INFO", "BET_SIGNAL_NO_TRADE",
                    f"BET signal {r['id']} has no trade row (expected when an "
                    "order attempt failed at the exchange; the dangerous "
                    "direction is a trade without a BET signal, flagged ERROR above)",
                    signal_id=r["id"])

        counts: dict[str, int] = {}
        for f in findings:
            counts[f["level"]] = counts.get(f["level"], 0) + 1
        return {
            "trades_total": len(trade_rows),
            "trades_open": len(open_trades),
            "open_events": len(by_event),
            "findings": findings,
            "finding_counts": counts,
            "events": event_summaries,
            "hedge_review_events": [e["event_ticker"] for e in event_summaries
                                    if e["classification"] == "HEDGE_REVIEW"],
            "action": "REVIEW_ONLY_NO_AUTOMATIC_HEDGE",
            "hedge_orders_emitted": 0,
            "orders_placed": 0, "orders_cancelled": 0,
            "exchange_position_check": (
                "NOT_PERFORMED_OFFLINE: DB kalshi_order_id correlation only; "
                "an authenticated demo GET positions pass in Actions (secrets "
                "present) is the remaining proof step — see report #387"),
        }
    finally:
        if owned:
            conn.close()


def classify_candidate(conn, ticker: str, side: str) -> dict:
    """Read-only candidate-vs-open-position classification (no order path).

    A candidate is ``blocked`` when an open trade already covers the same
    underlying outcome (``DUPLICATE_SAME_DIRECTION``), the opposite outcome
    of the same binary event (``HEDGE_OPPOSITE`` — offsetting exposure is out
    of policy), or any position exists in a non-binary event
    (``EVENT_OCCUPIED_NONBINARY``). Unknown tickers block fail-closed
    (``UNKNOWN_EVENT``) — stricter than #377's seed-flow allowance, because
    this helper is not wired into any live path; the integration owner picks
    one guard deliberately. This function never places an order.
    """
    market_event = {}
    tickers_by_event: dict[str, set] = {}
    for r in _rows(conn, "SELECT ticker, event_ticker FROM markets"):
        ev = r["event_ticker"] or str(r["ticker"]).rsplit("-", 1)[0]
        market_event[r["ticker"]] = ev
        tickers_by_event.setdefault(ev, set()).add(r["ticker"])
    if ticker not in market_event:
        return {"blocked": True, "verdict": "UNKNOWN_EVENT", "ticker": ticker,
                "side": side, "reasons": ["ticker has no market row; "
                                          "correlation cannot be established"],
                "open_trade_ids": [], "event_ticker": None}
    ev = market_event[ticker]
    ev_tickers = sorted(tickers_by_event.get(ev, set()))
    try:
        from .db import OPEN_TRADE_STATUSES, open_status_sql
        sql = ("SELECT t.id, t.ticker, t.side FROM trades t "
               "JOIN markets m ON m.ticker = t.ticker "
               f"WHERE m.event_ticker = ? AND {open_status_sql(column='t.status')}")
        opens = _rows(conn, sql, (ev, *OPEN_TRADE_STATUSES))
    except Exception:
        opens = _rows(conn,
                      "SELECT t.id, t.ticker, t.side FROM trades t "
                      "JOIN markets m ON m.ticker = t.ticker "
                      "WHERE m.event_ticker = ? AND t.status IN "
                      "('pending','accepted','open','resting','matched',"
                      "'executed','filled','placed','placed_local')", (ev,))
    ids = [o["id"] for o in opens]
    if not opens:
        return {"blocked": False, "verdict": "CLEAR", "ticker": ticker,
                "side": side, "reasons": [], "open_trade_ids": [],
                "event_ticker": ev}
    cand_team = winning_team_for(ticker, side, ev_tickers)
    if cand_team is None:
        return {"blocked": True, "verdict": "EVENT_OCCUPIED_NONBINARY",
                "ticker": ticker, "side": side, "event_ticker": ev,
                "open_trade_ids": ids,
                "reasons": [f"event {ev} already has open trade(s) {ids}; "
                            "non-binary events accept one correlating position only"]}
    teams = {winning_team_for(o["ticker"], o["side"], ev_tickers) for o in opens}
    teams.discard(None)
    reasons = []
    if cand_team in teams:
        reasons.append(f"open position(s) {ids} already back {cand_team} "
                       "(same underlying outcome; YES-A ≡ NO-B)")
    if teams - {cand_team}:
        reasons.append(f"open position(s) {ids} back {sorted(teams - {cand_team})}; "
                       "adding opposite exposure would hedge the event")
    verdict = "HEDGE_OPPOSITE" if (teams - {cand_team}) else "DUPLICATE_SAME_DIRECTION"
    return {"blocked": True, "verdict": verdict, "ticker": ticker, "side": side,
            "event_ticker": ev, "open_trade_ids": ids, "reasons": reasons}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Read-only 8-sport coverage + trade/position correlation "
                    "audit (no orders, no hedging).")
    ap.add_argument("--db", default="data/savehumanity.db",
                    help="path to tracked DB (opened mode=ro)")
    ap.add_argument("--indent", type=int, default=2)
    args = ap.parse_args(argv)
    coverage = coverage_audit(args.db)
    positions = position_integrity_audit(args.db)
    print(json.dumps({"coverage": coverage, "positions": positions},
                     indent=args.indent, sort_keys=True, default=str))
    return 1 if positions["finding_counts"].get("ERROR") else 0


if __name__ == "__main__":
    raise SystemExit(main())

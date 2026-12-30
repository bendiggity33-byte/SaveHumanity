"""Expanded-sports coverage: NHL, soccer, tennis, golf, MMA, cricket,
boxing, rugby (session arena/71904ce6, claim #386).

RESEARCH-ONLY. This module never places, cancels, or hedges an order; it
imports no Kalshi client and executes no writes. It complements:

* #376 (arena/688f5eaf, ``sport_coverage.py`` registry lane — claimed but
  its branch was never pushed as of 2026-12-30, verified via the branches
  API), and
* #377 (arena/b682dfa8, ``position_guard_b682dfa8.py`` event-direction
  guard — pushed but unmerged; the trades<->positions audit here reports
  the same exposure picture read-only and reuses the canonical
  ``market_slate._open_position_in_event`` stance, it does not duplicate
  their module).

What it provides:

1. ``SPORT_REGISTRY`` — per-sport category label, evidenced Kalshi series
   prefixes (from a read-only audit of the tracked demo DB, 2026-12-30),
   ESPN Tier-B segment (when one is verified), model family, and the
   sport's outcome structure (draws / overtime / sets / multi-competitor
   field). Series with NO demo-DB evidence are marked ``NO_EVIDENCE``
   instead of having tickers invented (MMA as of the audit date).
2. Pure probability models per sport that return ``None`` on missing or
   invalid inputs — never a fabricated number. These are research models
   for calibration against future resolutions; no strategy is promoted
   by this module, and the PROVENANCE hard gate is unchanged (Tier-B /
   market-derived inputs still cannot order).
3. ``coverage_audit(conn)`` — read-only per-sport counts (markets,
   resolutions, games, team_stats, signals) classifying stored series
   through ``config.categorize_series`` so the post-remap picture is
   measured, plus the count still awaiting re-ingest under a stale
   stored category.
4. ``position_audit(conn)`` — read-only trades<->positions correlation
   audit answering the owner directive: *every trade must correlate to a
   position-bearing signal, and no position may be hedged to reduce
   risk.* Flags per trade (NO_SIGNAL / SIGNAL_REJECT / SIDE_MISMATCH /
   TICKER_MISMATCH) and per event (DUPLICATE_EXPOSURE for stacked
   same-direction tickets, HEDGE_OPPOSITE for opposing open exposure).
   HEDGE_OPPOSITE is a REVIEW_ONLY flag for a human: this code emits no
   offsetting order, ever (``hedge_orders_emitted`` is always 0).

Geo note: ``category_gates.GEO_BLOCKED_CATEGORIES`` already lists NHL,
Soccer, Tennis and Cricket (runner-region dependent 403s in the demo
environment). Expansion here therefore stays research/calibration-only
until resolutions + verified model inputs exist per sport.

CLI: ``python -m savehumanity.sport_expansion [--db PATH] [--json]``
opens the DB strictly read-only (``db.connect_readonly``) and prints the
coverage + position audits.
"""
from __future__ import annotations

import argparse
import json
import math

from .config import Config, categorize_series
from .db import OPEN_TRADE_STATUSES, open_status_sql

# ---------------------------------------------------------------------------
# Registry (evidenced series from the tracked-DB audit, 2026-12-30;
# see reports/SPORT_EXPANSION__sh71904ce6.md for the measured counts)
# ---------------------------------------------------------------------------
SPORT_REGISTRY: dict[str, dict] = {
    "NHL": {
        "category": "NHL",
        "evidenced_series": ("KXNHLGAME", "KXNHLGOAL", "KXNHLPTS", "KXNHLAST",
                             "KXNHLTEAMTOTAL", "KXNHLTOTAL", "KXNHLSPREAD"),
        "espn_segment": ("hockey", "nhl"),
        "model": "poisson_goals + overtime resolution",
        "structure": "regulation draw possible; overtime/shootout decides (no final draw)",
        "games_leagues": ("NHL",),
    },
    "Soccer": {
        "category": "Soccer",
        "evidenced_series": ("KXBUNDESLIGAGAME", "KXSERIECGAME",
                             "KXEFLL2GAME", "KXUAEPLGAME", "KXLIGAMXGAME",
                             "KXLALIGAGAME", "KXSERIEAGAME", "KXLALIGA2GAME",
                             "KXSCOTTISHPREMGAME", "KXISRPLGAME", "KXBOTOLAGAME"),
        "espn_segment": ("soccer", "eng.1"),
        "model": "poisson_goals (independent-Poisson 3-way)",
        "structure": "three-way: home / draw / away (cup ties may go to extra time)",
        "games_leagues": ("Soccer", "EPL", "MLS"),
    },
    "Tennis": {
        "category": "Tennis",
        "evidenced_series": ("KXITFMATCH", "KXITFWMATCH", "KXITFSETWINNER",
                             "KXITFWSETWINNER", "KXSIXKINGSMATCH"),
        "espn_segment": ("tennis", "atp"),
        "model": "point -> game -> set -> match analytic ladder",
        "structure": "best-of sets; no draws; ATP/WTA prefixes are token fallbacks (not yet evidenced)",
        "games_leagues": ("Tennis", "ATP", "WTA"),
    },
    "Golf": {
        "category": "Golf",
        "evidenced_series": ("KXPGATOUR",),
        "espn_segment": ("golf", "pga"),
        "model": "field softmax over entrant ratings",
        "structure": "multi-competitor field event (one winner out of many, not a pair market)",
        "games_leagues": ("Golf", "PGA"),
    },
    "MMA": {
        "category": "MMA",
        # NO_EVIDENCE as of 2026-12-30: the demo DB contains zero
        # KXUFC/KXMMA/KXFIGHT series. Registry + model only; the config
        # token fallback classifies a future series without inventing one.
        "evidenced_series": (),
        "espn_segment": ("mma", "ufc"),
        "model": "rating-logistic (Elo-scale)",
        "structure": "binary pair; decision/KO/submission method markets are separate series",
        "games_leagues": ("MMA", "UFC"),
    },
    "Cricket": {
        "category": "Cricket",
        "evidenced_series": ("KXT20MATCH", "KXODIMATCH", "KXWODIMATCH", "KXWT20"),
        "espn_segment": None,  # no verified ESPN segment wired; deliberately absent
        "model": "normal totals (format-dependent mean/sd, VERIFY per format)",
        "structure": "limited-overs winner (T20/ODI) or totals; draws only in first-class formats",
        "games_leagues": ("Cricket",),
    },
    "Boxing": {
        "category": "Boxing",
        "evidenced_series": ("KXBOXING",),
        "espn_segment": None,  # no verified ESPN segment wired; deliberately absent
        "model": "rating-logistic (Elo-scale)",
        "structure": "binary pair; method/round markets are separate series",
        "games_leagues": ("Boxing",),
    },
    "Rugby": {
        "category": "Rugby",
        "evidenced_series": ("KXPREMMATCH",),
        "espn_segment": None,  # no verified ESPN segment wired; deliberately absent
        "model": "normal margin, 3-way with draw band",
        "structure": "union league risk: draw possible; points margin is the natural scale",
        "games_leagues": ("Rugby",),
    },
}


def _finite_positive(x) -> bool:
    return x is not None and isinstance(x, (int, float)) and math.isfinite(float(x)) and float(x) > 0


def _valid_prob(x) -> bool:
    return x is not None and isinstance(x, (int, float)) and math.isfinite(float(x)) and 0.0 < float(x) < 1.0


# ---------------------------------------------------------------------------
# Pure models (None on missing/invalid inputs — never invent a probability)
# ---------------------------------------------------------------------------
def _poisson_pmf(k: int, lam: float) -> float:
    return math.exp(-lam) * lam ** k / math.factorial(k)


def _score_matrix(lam_home: float, lam_away: float, max_goals: int = 12):
    grid = [[(_poisson_pmf(h, lam_home) * _poisson_pmf(a, lam_away), h, a)
             for a in range(max_goals + 1)] for h in range(max_goals + 1)]
    total = sum(p for row in grid for p, _, _ in row)
    return grid, total


def _total_over(lam_total: float, line: float, max_goals: int = 30) -> float | None:
    if not _finite_positive(lam_total) or line is None or not math.isfinite(float(line)):
        return None
    return sum(_poisson_pmf(k, lam_total) for k in range(int(float(line)) + 1, max_goals + 1))


def soccer_probs(lam_home, lam_away, max_goals: int = 12) -> dict | None:
    """Independent-Poisson 3-way soccer probabilities + totals/BTTS.

    Returns None when either scoring rate is missing/non-positive.
    Probabilities are normalised over the truncated grid (documented;
    truncation mass beyond ``max_goals`` is negligible at soccer rates).
    """
    if not _finite_positive(lam_home) or not _finite_positive(lam_away):
        return None
    grid, total = _score_matrix(float(lam_home), float(lam_away), max_goals)
    if total <= 0:
        return None
    p_home = sum(p for row in grid for p, h, a in row if h > a) / total
    p_draw = sum(p for row in grid for p, h, a in row if h == a) / total
    p_away = sum(p for row in grid for p, h, a in row if h < a) / total
    btts = sum(p for row in grid for p, h, a in row if h > 0 and a > 0) / total
    lam_total = float(lam_home) + float(lam_away)
    return {"p_home": p_home, "p_draw": p_draw, "p_away": p_away,
            "p_btts": btts,
            "p_over_2_5": _total_over(lam_total, 2.5),
            "p_over_3_5": _total_over(lam_total, 3.5),
            "lambda_home": float(lam_home), "lambda_away": float(lam_away)}


def nhl_probs(lam_home, lam_away, ot_home_share=0.5, max_goals: int = 12) -> dict | None:
    """NHL regulation Poisson 3-way with overtime resolving the draw.

    ``ot_home_share`` is the share of regulation draws the home team
    converts in OT/shootout (they must be estimated from verified finals;
    the 0.5 default is a neutral prior, flagged VERIFY). Returns None on
    missing rates or an out-of-range share.
    """
    if not _finite_positive(lam_home) or not _finite_positive(lam_away):
        return None
    if ot_home_share is None or not math.isfinite(float(ot_home_share)) \
            or not 0.0 <= float(ot_home_share) <= 1.0:
        return None
    reg = soccer_probs(lam_home, lam_away, max_goals=max_goals)
    if reg is None:
        return None
    share = float(ot_home_share)
    return {"p_home_regulation": reg["p_home"], "p_draw_regulation": reg["p_draw"],
            "p_away_regulation": reg["p_away"],
            "p_home_final": reg["p_home"] + reg["p_draw"] * share,
            "p_away_final": reg["p_away"] + reg["p_draw"] * (1.0 - share),
            "p_overtime": reg["p_draw"],
            "p_over_5_5": _total_over(float(lam_home) + float(lam_away), 5.5),
            "ot_home_share_used": share}


def tennis_game_prob(p_point) -> float | None:
    """Analytic game-win probability from point-win probability (deuce exact)."""
    if not _valid_prob(p_point):
        return None
    p, q = float(p_point), 1.0 - float(p_point)
    straight = p ** 4 * (1 + 4 * q + 10 * q ** 2)
    deuce = 20 * p ** 3 * q ** 3
    p_deuce = p * p / (p * p + q * q)
    return straight + deuce * p_deuce


def tennis_match_prob(p_point, best_of: int = 3) -> dict | None:
    """Point -> game -> set -> match ladder (best-of-3/5 sets).

    The 6-6 tiebreak is approximated by the game-win probability
    (documented simplification; VERIFY against served-based tiebreak
    models before any calibration claim). Sets within a match are
    treated as independent at constant p_point (no momentum term).
    """
    if best_of not in (3, 5):
        return None
    p_game = tennis_game_prob(p_point)
    if p_game is None:
        return None
    g, q = p_game, 1.0 - p_game
    # Win a set 6-x (x<=4): 6 games with the last being the clincher.
    p_set = sum(math.comb(5 + x, x) * g ** 6 * q ** x for x in range(0, 5))
    # Reach 5-5, then either 7-5, or 6-6 -> tiebreak (approx p_game).
    p_55 = math.comb(10, 5) * g ** 5 * q ** 5
    p_set += p_55 * (g * g + 2 * g * q * g)  # 7-5, or split then tiebreak win
    s, t = p_set, 1.0 - p_set
    need = best_of // 2 + 1
    p_match = 0.0
    for lost in range(need):
        p_match += math.comb(need - 1 + lost, lost) * s ** need * t ** lost
    if not 0.0 < p_match < 1.0 and p_match not in (0.0, 1.0):
        return None
    return {"p_game": p_game, "p_set": p_set, "p_match": min(max(p_match, 0.0), 1.0),
            "best_of": best_of}


def golf_field_probs(ratings: dict) -> dict | None:
    """Softmax win probabilities over a multi-competitor field.

    ``ratings`` maps entrant -> positive strength rating. Returns None
    for <2 entrants or any missing/non-positive rating (a one-horse
    "field" is not a market).
    """
    if not isinstance(ratings, dict) or len(ratings) < 2:
        return None
    if any(not _finite_positive(v) for v in ratings.values()):
        return None
    scale = max(float(v) for v in ratings.values())
    weights = {k: math.exp(float(v) - scale) for k, v in ratings.items()}
    total = sum(weights.values())
    if total <= 0:
        return None
    return {k: w / total for k, w in weights.items()}


def fight_win_prob(rating_a, rating_b, scale: float = 400.0) -> float | None:
    """Elo-logistic win probability for a pair fight (MMA / boxing).

    ``scale`` is the rating-points divisor (400 = classic Elo). Returns
    None when either rating is missing/non-finite or scale <= 0.
    """
    for v in (rating_a, rating_b):
        if v is None or not isinstance(v, (int, float)) or not math.isfinite(float(v)):
            return None
    if not _finite_positive(scale):
        return None
    diff = (float(rating_a) - float(rating_b)) / float(scale)
    return 1.0 / (1.0 + 10.0 ** (-diff))


def cricket_total_over_prob(expected_runs, sd, line) -> float | None:
    """Normal-approximation P(total > line) for a limited-overs innings/match total."""
    if not _finite_positive(sd) or expected_runs is None or line is None:
        return None
    if not (math.isfinite(float(expected_runs)) and math.isfinite(float(line))):
        return None
    z = (float(line) - float(expected_runs)) / float(sd)
    return 0.5 * (1.0 - math.erf(z / math.sqrt(2.0)))


def rugby_probs(expected_margin, sd, draw_band: float = 0.5) -> dict | None:
    """Normal-margin 3-way rugby probabilities (home margin perspective).

    A draw is P(|margin| < draw_band) with the conventional 0.5-point
    continuity band around an integer margin of zero.
    """
    if not _finite_positive(sd) or expected_margin is None \
            or not math.isfinite(float(expected_margin)):
        return None
    if draw_band is None or not math.isfinite(float(draw_band)) or float(draw_band) < 0:
        return None
    mu, s, b = float(expected_margin), float(sd), float(draw_band)

    def cdf(x):
        return 0.5 * (1.0 + math.erf((x - mu) / (s * math.sqrt(2.0))))

    p_draw = cdf(b) - cdf(-b)
    # margin = home - away: home wins iff margin > band, away iff margin < -band
    return {"p_home": 1.0 - cdf(b), "p_draw": p_draw, "p_away": cdf(-b)}


# ---------------------------------------------------------------------------
# Read-only coverage audit
# ---------------------------------------------------------------------------
def _count_by(conn, sql, params=(), default=0):
    try:
        return int(conn.execute(sql, params).fetchone()[0])
    except Exception:
        return default


def coverage_audit(conn, cfg: Config | None = None) -> dict:
    """Per-sport coverage counts from the stored DB (SELECTs only).

    Markets/resolutions/signals are classified through
    ``categorize_series`` (the current mapping), so series stored under a
    stale ``Other`` label are counted under their evidenced sport and
    also reported in ``stored_other_awaiting_remap``. Games/team_stats
    join on the registry league labels (currently zero for all eight
    sports — markets alone buy no model inputs).
    """
    cfg = cfg or Config()
    # series -> market rows, and series -> resolution rows
    by_series_markets: dict[str, int] = {}
    stored_other: dict[str, int] = {}
    try:
        for series, category, n in conn.execute(
                "SELECT series_ticker, category, COUNT(*) FROM markets "
                "GROUP BY series_ticker, category"):
            if not series:
                continue
            by_series_markets[series] = by_series_markets.get(series, 0) + int(n)
            if int(n) and (category or "") == "Other" \
                    and categorize_series(series, cfg) != "Other":
                stored_other[series] = stored_other.get(series, 0) + int(n)
    except Exception:
        pass
    by_series_res: dict[str, int] = {}
    try:
        for series, n in conn.execute(
                "SELECT series_ticker, COUNT(*) FROM market_resolutions "
                "GROUP BY series_ticker"):
            if series:
                by_series_res[series] = by_series_res.get(series, 0) + int(n)
    except Exception:
        pass
    by_ticker_signals: dict[str, int] = {}
    try:
        for ticker, n in conn.execute(
                "SELECT ticker, COUNT(*) FROM signals GROUP BY ticker"):
            if ticker:
                by_ticker_signals[ticker] = by_ticker_signals.get(ticker, 0) + int(n)
    except Exception:
        pass
    games_by_league: dict[str, int] = {}
    try:
        for league, n in conn.execute("SELECT league, COUNT(*) FROM games GROUP BY league"):
            games_by_league[league] = int(n)
    except Exception:
        pass
    stats_by_league: dict[str, int] = {}
    try:
        for league, n in conn.execute("SELECT league, COUNT(*) FROM team_stats GROUP BY league"):
            stats_by_league[league] = int(n)
    except Exception:
        pass

    out: dict[str, dict] = {}
    for sport, reg in SPORT_REGISTRY.items():
        label = reg["category"]
        series_hit = sorted(s for s in by_series_markets
                            if categorize_series(s, cfg) == label)
        markets = sum(by_series_markets[s] for s in series_hit)
        resolutions = sum(n for s, n in by_series_res.items()
                          if categorize_series(s, cfg) == label)
        signals = sum(n for t, n in by_ticker_signals.items()
                      if categorize_series(t, cfg) == label)
        games = sum(games_by_league.get(lg, 0) for lg in reg["games_leagues"])
        team_stats = sum(stats_by_league.get(lg, 0) for lg in reg["games_leagues"])
        remap = sum(stored_other.get(s, 0) for s in series_hit)
        if markets == 0:
            readiness = "NO_EVIDENCED_MARKETS"
        elif games == 0 and team_stats == 0:
            readiness = "MARKETS_ONLY_NO_MODEL_INPUTS"
        else:
            readiness = "PARTIAL_MODEL_INPUTS"
        out[sport] = {
            "category": label, "markets": markets, "resolutions": resolutions,
            "games": games, "team_stats": team_stats, "signals": signals,
            "evidenced_series_present": series_hit,
            "stored_other_awaiting_remap": remap,
            "readiness": readiness, "model": reg["model"],
            "espn_segment": list(reg["espn_segment"]) if reg["espn_segment"] else None,
        }
    return {"sports": out, "orders_placed": 0, "hedge_orders_emitted": 0,
            "note": "read-only audit; markets alone never enable orders (PROVENANCE gate unchanged)"}


# ---------------------------------------------------------------------------
# Read-only trades <-> positions correlation audit
# ---------------------------------------------------------------------------
def _suffix(ticker: str) -> str:
    return str(ticker or "").rsplit("-", 1)[-1]


def _winning_participant(ticker: str, side: str, pair_tickers: list[str]) -> str | None:
    """Participant whose win pays this holder, for binary pair events only.

    YES-A pays iff A wins; NO-A pays iff A loses, i.e. iff the other leg's
    participant wins (binary events with no draw). Returns None for
    non-pair events (props, 3-way, ladders) where no equivalence is safe.
    """
    if len(pair_tickers) != 2 or ticker not in pair_tickers:
        return None
    if str(side or "").lower() == "yes":
        return _suffix(ticker)
    if str(side or "").lower() == "no":
        other = [t for t in pair_tickers if t != ticker][0]
        return _suffix(other)
    return None


def position_audit(conn) -> dict:
    """Correlate every stored trade to its signal + event position (SELECTs).

    Never places, cancels, offsets, or hedges anything. An event carrying
    open exposure in BOTH directions is flagged ``HEDGE_OPPOSITE`` with
    action ``REVIEW_ONLY_NO_AUTOMATIC_HEDGE`` — disposition is a human
    owner's decision, and offsetting it with a new order would itself be
    the hedge this system forbids.
    """
    trades: list[dict] = []
    try:
        rows = conn.execute(
            "SELECT t.id, t.signal_id, t.ticker, t.side, t.units, t.status, "
            "t.strategy_id, s.decision AS sig_decision, s.side AS sig_side, "
            "s.ticker AS sig_ticker FROM trades t "
            "LEFT JOIN signals s ON s.id = t.signal_id ORDER BY t.id").fetchall()
        trades = [dict(r) for r in rows]
    except Exception:
        trades = []

    event_of: dict[str, str | None] = {}
    pair_tickers: dict[str, list[str]] = {}

    def event_for(ticker: str) -> str | None:
        if ticker in event_of:
            return event_of[ticker]
        ev = None
        try:
            row = conn.execute("SELECT event_ticker FROM markets WHERE ticker=?",
                               (ticker,)).fetchone()
            ev = row[0] if row else None
        except Exception:
            ev = None
        if not ev and "-" in (ticker or ""):
            ev = ticker.rsplit("-", 1)[0]
        event_of[ticker] = ev
        return ev

    def pairs_for(ev: str | None) -> list[str]:
        if not ev:
            return []
        if ev not in pair_tickers:
            try:
                pair_tickers[ev] = [r[0] for r in conn.execute(
                    "SELECT ticker FROM markets WHERE event_ticker=?", (ev,))]
            except Exception:
                pair_tickers[ev] = []
        return pair_tickers[ev]

    flagged: list[dict] = []
    for t in trades:
        reasons = []
        if t.get("sig_decision") is None:
            reasons.append("NO_SIGNAL")
        else:
            if t["sig_decision"] != "BET":
                reasons.append("SIGNAL_REJECT")
            if t.get("sig_side") is not None and t.get("side") != t["sig_side"]:
                reasons.append("SIDE_MISMATCH")
            if t.get("sig_ticker") is not None and t.get("ticker") != t["sig_ticker"]:
                reasons.append("TICKER_MISMATCH")
        if reasons:
            flagged.append({"trade_id": t["id"], "ticker": t["ticker"],
                            "side": t.get("side"), "status": t.get("status"),
                            "units": t.get("units"), "flags": reasons})

    open_statuses = set(OPEN_TRADE_STATUSES)
    by_event: dict[str, list[dict]] = {}
    for t in trades:
        if (t.get("status") or "") not in open_statuses:
            continue
        ev = event_for(t["ticker"])
        if not ev:
            continue
        direction = _winning_participant(t["ticker"], t.get("side") or "", pairs_for(ev))
        by_event.setdefault(ev, []).append({**t, "_direction": direction})

    event_flags: list[dict] = []
    for ev, legs in sorted(by_event.items()):
        if len(legs) < 2:
            continue
        directions = {leg["_direction"] for leg in legs if leg["_direction"]}
        unknown = len(legs) - sum(1 for leg in legs if leg["_direction"])
        entry = {"event_ticker": ev, "open_trade_ids": [leg["id"] for leg in legs],
                 "units_total": round(sum(float(leg.get("units") or 0) for leg in legs), 4),
                 "directions": sorted(directions)}
        if len(directions) > 1:
            entry["flag"] = "HEDGE_OPPOSITE"
            entry["action"] = "REVIEW_ONLY_NO_AUTOMATIC_HEDGE"
        elif len(directions) == 1 and unknown == 0:
            entry["flag"] = "DUPLICATE_EXPOSURE"
            entry["action"] = "REVIEW_ONLY_NO_AUTOMATIC_HEDGE"
        elif unknown:
            entry["flag"] = "EVENT_OCCUPIED_REVIEW"
            entry["action"] = "REVIEW_ONLY_NO_AUTOMATIC_HEDGE"
        else:
            continue
        event_flags.append(entry)

    open_trades = [t for t in trades if (t.get("status") or "") in open_statuses]
    return {
        "trades_total": len(trades),
        "open_trades": len(open_trades),
        "trades_with_correlating_bet_signal": sum(
            1 for t in trades if t.get("sig_decision") == "BET"),
        "flagged_trades": flagged,
        "flagged_trade_count": len(flagged),
        "event_flags": event_flags,
        "hedge_opposite_events": sum(1 for e in event_flags if e["flag"] == "HEDGE_OPPOSITE"),
        "duplicate_exposure_events": sum(
            1 for e in event_flags if e["flag"] == "DUPLICATE_EXPOSURE"),
        # The audit is a reporter, not a trader:
        "orders_placed": 0,
        "orders_cancelled": 0,
        "hedge_orders_emitted": 0,
        "action": "REVIEW_ONLY_NO_AUTOMATIC_HEDGE",
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", default="data/savehumanity.db")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    from .db import connect_readonly
    try:
        conn = connect_readonly(args.db)
    except Exception as e:
        print(f"sport_expansion: cannot open read-only DB {args.db}: {e}")
        return 2
    try:
        report = {"coverage": coverage_audit(conn), "positions": position_audit(conn)}
    finally:
        conn.close()
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        for sport, row in report["coverage"]["sports"].items():
            print(f"{sport:8s} markets={row['markets']:6d} resolutions={row['resolutions']:5d} "
                  f"games={row['games']:4d} team_stats={row['team_stats']:4d} "
                  f"signals={row['signals']:4d} remap_pending={row['stored_other_awaiting_remap']:4d} "
                  f"{row['readiness']}")
        p = report["positions"]
        print(f"trades={p['trades_total']} open={p['open_trades']} "
              f"correlated_bet={p['trades_with_correlating_bet_signal']} "
              f"flagged={p['flagged_trade_count']} "
              f"hedge_opposite_events={p['hedge_opposite_events']} "
              f"duplicate_events={p['duplicate_exposure_events']} "
              f"hedge_orders_emitted={p['hedge_orders_emitted']}")
        for f in p["event_flags"]:
            print(f"  {f['flag']}: {f['event_ticker']} trades={f['open_trade_ids']} "
                  f"units={f['units_total']} directions={f['directions']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

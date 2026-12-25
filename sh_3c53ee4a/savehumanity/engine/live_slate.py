"""Live-slate builder: official NBA data + Kalshi demo markets -> Candidates.

This is the bridge the scheduled workflows use (in GitHub Actions, where
egress to official feeds works). Everything is defensive: missing cuts,
unmatched markets, or unmeasured league parameters degrade into explicit
gate failures downstream (G1/G5), never into invented inputs.

Market->game matching heuristic (FLAGGED, see LIMITATIONS F5): a Kalshi
market is matched to a fixture when its ticker/title contains BOTH teams'
tricode or city/name tokens. Side semantics for game markets here:
'yes' = home team wins. That mapping MUST be verified against the specific
series rules before any execute-enabled run; pipeline gate G10 requires
the caller to assert settlement_rule_clear per candidate, and live-slate
sets it False unless the caller passes verify_settlement_rules=True.
"""
from __future__ import annotations

from ..collectors.arena_coords import schedule_features
from ..models import Candidate, GameInfo, MarketQuote, TeamRatings
from ..stats_math import pstdev


def _get(row: dict, *keys):
    for k in keys:
        if k in row and row[k] is not None:
            return row[k]
    return None


def _f(row: dict, *keys) -> float | None:
    v = _get(row, *keys)
    try:
        return float(v) if v is not None else None
    except (TypeError, ValueError):
        return None


def recut_team_ratings(traditional: list[dict], advanced: list[dict], opponent: list[dict],
                       *, league: str = "NBA", provenance: dict | None = None) -> dict[str, TeamRatings]:
    """Recut the three official stat pages into TeamRatings keyed by tricode/name.

    Row-key variants differ across stats backends (TEAM_ABBREVIATION vs
    TEAM_NAME vs abbrev...); we try the known variants and leave fields None
    when absent so gates fail visibly instead of guessing.
    """
    def key_of(row: dict) -> str | None:
        v = _get(row, "TEAM_ABBREVIATION", "abbreviation", "team_abbreviation", "TEAM", "team", "TEAM_NAME")
        return str(v) if v else None

    def index(rows: list[dict]) -> dict[str, dict]:
        out = {}
        for r in rows or []:
            k = key_of(r)
            if k:
                out[k] = r
        return out

    trad, adv, opp = index(traditional), index(advanced), index(opponent)
    teams = set(trad) | set(adv) | set(opp)
    out: dict[str, TeamRatings] = {}
    for t in sorted(teams):
        tr, ad, op = trad.get(t, {}), adv.get(t, {}), opp.get(t, {})
        gp = _f(tr, "GP", "games_played") or _f(ad, "GP") or 0
        out[t] = TeamRatings(
            team=t, league=league, games_played=int(gp),
            pace=_f(tr, "PACE", "pace"),
            off_rating=_f(tr, "OFF_RATING", "off_rating", "ORtg"),
            def_rating=_f(tr, "DEF_RATING", "def_rating", "DRtg"),
            net_rating=_f(ad, "NET_RATING", "net_rating") or _f(tr, "NET_RATING"),
            opp_fg_pct=_f(op, "OPP_FG_PCT", "opp_fg_pct", "FG_PCT"),
            opp_pts_per_game=_f(op, "OPP_PTS", "PTS", "opp_pts_per_game") if op else None,
            win_pct=_f(tr, "W_PCT", "win_pct") or _f(ad, "W_PCT"),
            point_diff_per_game=_f(tr, "PLUS_MINUS", "point_diff_per_game", "DIFF") or _f(ad, "PLUS_MINUS"),
            provenance=provenance or {},
        )
    return out


def measured_league_params(finals: list[dict], *, min_games: int = 20) -> dict:
    """Measure home-win rate + margin SD from VERIFIED finals only.

    Returns {'home_win_rate': float|None, 'margin_sd': float|None, 'n': int}.
    None means 'not measured yet' -> Estimator A refuses to run (by design).
    """
    rows = [r for r in finals if r.get("verified")]
    n = len(rows)
    if n < min_games:
        return {"home_win_rate": None, "margin_sd": None, "n": n,
                "note": f"only {n} verified finals (<{min_games}); parameters unmeasured"}
    home_wins = sum(1 for r in rows if r["home_score"] > r["away_score"])
    margins = [r["home_score"] - r["away_score"] for r in rows]
    sd = pstdev(margins)
    return {"home_win_rate": home_wins / n, "margin_sd": sd if sd > 0 else None, "n": n,
            "note": "measured from verified official finals"}


def collect_nba_finals(games: list[dict], feed_rows: list[dict], *, limit: int = 60) -> tuple[list[dict], int]:
    """Fetch verified finals for status==3 games into the results feed.

    Returns (updated_feed_rows, newly_written_count). Per-game failures are
    skipped (caller logs); only parsed period scores + final text verify.
    """
    from ..collectors import nba_official as nba
    from ..collectors.http_client import CollectorError
    from .results_feed import upsert

    rows = list(feed_rows)
    written = 0
    for g in games:
        if written >= limit:
            break
        if g.get("game_status") != 3 or not g.get("game_id"):
            continue
        if any(r.get("game_id") == g["game_id"] and r.get("verified") for r in rows):
            continue
        try:
            box, bprov = nba.fetch_boxscore_periods(g["game_id"])
            home_p, away_p, is_final = nba.parse_period_scores(box)
        except CollectorError:
            continue
        if is_final and home_p and away_p:
            rows = upsert(rows, {
                "game_id": g["game_id"], "league": g.get("league", "NBA"),
                "date_iso": g.get("tip_iso", ""),
                "home_team": g.get("home_team"), "away_team": g.get("away_team"),
                "home_score": sum(home_p), "away_score": sum(away_p),
                "home_periods": home_p, "away_periods": away_p,
                "verified": True, "provenance": bprov.to_dict(),
            })
            written += 1
    return rows, written


def _tokens(*values: str) -> set[str]:
    toks = set()
    for v in values:
        if v:
            toks.add(v.upper())
    return toks


def match_market_to_game(q: MarketQuote, game: dict) -> bool:
    """Heuristic match: both teams' tokens appear in ticker+title."""
    hay = f"{q.ticker} {q.title}".upper()
    home_toks = _tokens(game.get("home_team"), game.get("home_city"))
    away_toks = _tokens(game.get("away_team"), game.get("away_city"))
    home_hit = any(t and t in hay for t in home_toks)
    away_hit = any(t and t in hay for t in away_toks)
    return home_hit and away_hit


def build_game_candidates(games: list[dict], ratings: dict[str, TeamRatings],
                          markets: list[MarketQuote], *, schedule: list[dict] | None = None,
                          arena_table: dict | None = None,
                          injuries_by_team: dict | None = None,
                          injuries_meta: dict | None = None,
                          strategy_id: str = "STRAT-NBA-GAME-SIM@v1",
                          verify_settlement_rules: bool = False) -> tuple[list[Candidate], dict]:
    """Join fixtures x ratings x markets into game Candidates + a build log."""
    schedule = schedule or games
    arena_table = arena_table or {}
    injuries_by_team = injuries_by_team or {}
    cands: list[Candidate] = []
    log = {"games": len(games), "markets": len(markets), "matched": 0,
           "skipped_no_ratings": [], "skipped_no_market": []}
    for g in games:
        home_name, away_name = g.get("home_team"), g.get("away_team")
        home = ratings.get(home_name or "")
        away = ratings.get(away_name or "")
        if home is None or away is None:
            log["skipped_no_ratings"].append(g.get("game_id"))
            continue
        # schedule-derived context
        for team_obj, team_name in ((home, home_name), (away, away_name)):
            feats = schedule_features(schedule, team_name, arena_table,
                                      as_of_date=g.get("tip_iso", "2999-01-01T00:00:00Z"))
            team_obj.rest_days = feats["rest_days"]
            team_obj.back_to_back = feats["back_to_back"]
            team_obj.games_last_4_days = feats["games_last_4_days"]
            team_obj.travel_km_last_7d = feats["travel_km_last_7d"]
        q = next((m for m in markets if match_market_to_game(m, g)), None)
        if q is None:
            log["skipped_no_market"].append(g.get("game_id"))
            continue
        log["matched"] += 1
        # no-side ask implied by the book: buy NO at (1 - yes_bid)
        no_ask = (1.0 - q.yes_bid) if q.yes_bid is not None else None
        cands.append(Candidate(
            candidate_id=f"LIVE-{g.get('game_id')}",
            strategy_id=strategy_id, league=g.get("league", "NBA"), event_kind="game",
            description=f"{away_name} @ {home_name} (live slate)",
            ticker=q.ticker, side="yes",
            game=GameInfo(game_id=str(g.get("game_id")), league=g.get("league", "NBA"),
                          home_team=home_name, away_team=away_name,
                          tip_iso=g.get("tip_iso", ""), provenance=g.get("provenance", {})),
            home=home, away=away,
            market_yes_price=q.yes_ask, market_no_price=no_ask,
            injuries={"home": injuries_by_team.get(home_name, []),
                      "away": injuries_by_team.get(away_name, [])},
            injuries_meta=injuries_meta or {},
            context={"settlement_rule_clear": verify_settlement_rules,
                     "mapping": "yes=home-win (FLAGGED F5: verify per-series rules before execute)"},
        ))
    return cands, log

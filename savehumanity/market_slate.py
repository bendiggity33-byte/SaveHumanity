"""Market-derived slate: turn REAL Kalshi DEMO markets into evaluable signals.

Why this module exists (session sh685652bf, 2026-12-25)
-------------------------------------------------------
Live canonical cycles were verified end to end in GitHub Actions: 10,259 demo
markets with hashed batch ingestions and 60,370 real ``kalshi_demo`` price
ticks (``data/savehumanity.db`` @ ``origin/main`` 23:44 commit). Yet every
signal the system emitted was still built from the six ``SEED_SYNTHETIC``
games, so ``trades`` stayed at 0 forever: the pipeline only generates signals
by walking ``games``, and ``games`` only ever receives seed rows because
stats.nba.com / the official schedule feeds are unreachable or unverified.
That is a coverage gap in the signal path, not a gate that is being too
strict — the system could not *see* the liquid markets it had already stored
(BUF/DEN moneyline: 64,501 OI, 2c spread).

What this does
--------------
1. ``espn_abbrev_map``   — capture the club codes the ESPN fallback already
   fetches, so ``KXNBAGAME-26DEC25PHILAL`` resolves to real team names from
   the same hashed payload (never a hand-written lookup table).
2. ``build_market_slate`` — derive one ``games`` row per *verified demo event*
   whose two legs are both quoted, labelled
   ``source='kalshi_demo_event_ticker'``. Those rows are explicitly NOT
   official-schedule rows: the home side is unresolved from market data, so
   the slate is priced as neutral-venue (HCA = 0) and the unverified label
   keeps them out of every sports strategy.
3. ``evaluate_market_slate`` — Monte-Carlo the full-game margin from stored
   team ratings (estimator A) and compute an independent estimator B from the
   win/loss record (win-rate logistic; SH-STRAT-005-v2). The opposite-leg
   quote is a market PRIOR for blending/edge only — never an estimator (v1
   used it as estimator B, so v1 "disagreement" measured the edge itself and
   AGREEMENT failed on 11 of 12 v1 BETs precisely because their edge was
   large; audit 2026-12-26, session sh20e0bddf). Price the signal on the
   executable ASK (not the mid), and run the ten market-profile gates from
   ``validation.evaluate_market_gates``. Bets require >= 75% of ten gates AND
   both hard gates, exactly as everywhere else.

The sports profile is untouched: a synthetic seed game still fails PROVENANCE
by design and can never order through this path either, because a
``SEED_SYNTHETIC`` market row has no hashed demo batch.
"""
from __future__ import annotations

import json
import math
import random
import time
from dataclasses import replace

from .config import Config
from .db import log_limitation, rows
from .estimators import MARGIN_SD, norm_cdf
from .sports_data import parse_event_ticker, split_codes
from .ledger import append_entry, publish_pick_hash
from .simulation import blend_with_market
from .staking import (client_order_id, confidence_tier_units, order_plan,
                      ev_per_contract, kelly_fraction)
from .validation import decision_from_gates, evaluate_market_gates, market_provenance

# Series that represent a single game between exactly two clubs, with one
# complementary YES market per club (plus a draw leg in 3-way soccer
# competitions, session ffb9decc). Values are the leagues the slate may
# use. Derived from the league registry — the legacy five-league mapping
# is preserved verbatim, expansion series join it there, not here.
from .sport_leagues import (  # noqa: E402
    CODE_FEED_SPORT as _CODE_FEED_SPORT_DERIVED,
    GAME_SERIES_LEAGUE as _GAME_SERIES_LEAGUE_DERIVED,
    DRAW_SIDE_TEAM,
    DRAW_SUFFIXES,
    spec_for_league,
)
GAME_SERIES_LEAGUE = dict(_GAME_SERIES_LEAGUE_DERIVED)
SLATE_SOURCE = "kalshi_demo_event_ticker"
from .strategies import STRATEGY_ID_MARKET_SLATE_V2 as STRATEGY_ID  # noqa: F401  legacy alias kept for frozen-pack importers; emitting id routes per-league via slate_strategy_id_for_league
from .strategies import slate_strategy_id_for_league  # noqa: E402


# ---------------------------------------------------------------------------
# 1) sourced club codes
# ---------------------------------------------------------------------------
def espn_abbrev_map(standings: dict) -> dict[str, str]:
    """{ABBREV: team display name} from an ESPN standings payload.

    Reads only fields the payload actually carries (``abbrev``,
    ``abbreviation``, ``shortDisplayName``). Anything without a usable code
    yields no entry — the slate then stays empty instead of guessing a code,
    which is the failure mode that made the v1 title linker useless.
    """
    out: dict[str, str] = {}
    entries: list[dict] = []
    for child in (standings or {}).get("children") or []:
        entries += ((child.get("standings") or {}).get("entries") or [])
    if not entries:
        entries = (standings or {}).get("entries") or \
            (((standings or {}).get("standings") or {}).get("entries") or [])
    for e in entries:
        team = e.get("team") or {}
        name = team.get("displayName") or team.get("shortDisplayName")
        code = team.get("abbrev") or team.get("abbreviation") or team.get("code")
        if name and code and len(str(code)) >= 2:
            out[str(code).upper()] = name
    return out


def stored_abbrevs(conn, league: str) -> dict[str, str]:
    try:
        return {r["abbrev"].upper(): r["team_name"] for r in conn.execute(
            "SELECT abbrev, team_name FROM team_abbreviations WHERE league=?", (league,))}
    except Exception:  # table created lazily by sports_data.upsert_team_abbreviations
        return {}


def espn_teams_map(payload) -> dict[str, str]:
    """{CODE: display name} from an ESPN *teams* payload.

    Handles both nestings ESPN has used ({"teams":[{"team":{...}}]} and a bare
    list). A club with no code field contributes nothing, so the slate stays
    empty instead of inventing a mapping.
    """
    rows_ = (payload or {}).get("teams") if isinstance(payload, dict) else payload
    rows_ = rows_ or []
    out: dict[str, str] = {}
    for item in rows_:
        team = (item or {}).get("team") or item or {}
        name = team.get("displayName") or team.get("shortDisplayName")
        code = team.get("abbreviation") or team.get("abbrev") or team.get("code")
        if name and code and len(str(code)) >= 2:
            out[str(code).upper()] = name
    return out


#: league on the slate -> sport segment for the code feed
# Values MUST be keys of collectors.SPORT_MAP (session sh_4b843912): the
# previous "NCAAB"/"NCAAW" values matched no SPORT_MAP entry, so NCAA club
# codes could never be fetched ("No ESPN mapping") and the NCAA slates
# stayed empty by construction.
CODE_FEED_SPORT = dict(_CODE_FEED_SPORT_DERIVED)
#: a half-populated map makes ticker-code splits ambiguous (see split_codes)
MIN_CODES_FOR_SLATE = 8


def ensure_club_codes(conn, league: str, *, fetcher=None) -> dict:
    """Make sure `team_abbreviations` carries a *sourced* code map for `league`.

    Club codes are what turn ``KXNBAGAME-26DEC25PHILAL`` into two real teams.
    They come from a fetched payload recorded in `ingestions` with its URL and
    content hash — never from a hand-written table in this repo, because one
    mistyped code silently bets the wrong club. With no egress (the seed/CI
    path) this returns 0 stored and the slate honestly reports
    "no sourced club-code map for league".
    """
    have = stored_abbrevs(conn, league)
    if len(have) >= MIN_CODES_FOR_SLATE:
        return {"stored": len(have), "fetched": 0, "reason": "already sourced"}
    sport = CODE_FEED_SPORT.get(league)
    if not sport:
        return {"stored": len(have), "fetched": 0, "reason": "no code feed for league"}
    try:
        if fetcher is None:
            from .collectors import espn_teams as fetcher  # network only in Actions
        payload, prov = fetcher(sport)
        if not payload:
            err = (prov or {}).get("error") if isinstance(prov, dict) else "no payload"
            log_limitation(conn, "market_slate",
                           f"club-code feed failed for {league}: {err}",
                           "market slate stays empty for this league",
                           "retry next cycle; codes must be sourced, not guessed", status="open")
            return {"stored": len(have), "fetched": 0, "reason": "feed unavailable"}
        mapping = espn_teams_map(payload)
        if not mapping:
            log_limitation(conn, "market_slate",
                           f"club-code feed for {league} carried no code field",
                           "market slate stays empty for this league",
                           "switch to a league-official abbreviation feed", status="open")
            return {"stored": len(have), "fetched": 0, "reason": "payload had no codes"}
        from .sports_data import record_ingestion, upsert_team_abbreviations
        provider = (prov or {}).get("provider") or "site.api.espn.com"
        src_url = (prov or {}).get("source_url") or \
            "https://site.api.espn.com/apis/site/v2/sports"
        raw = json.dumps(payload, sort_keys=True, default=str).encode()
        rec = record_ingestion(conn, provider, src_url, raw, "club_codes", len(mapping),
                               "Tier-B sourced club codes for the market slate")
        upsert_team_abbreviations(conn, mapping, league, provider, rec["retrieved_at"])
        return {"stored": len(mapping), "fetched": len(mapping), "reason": "",
                "sha256": rec["sha256"]}
    except Exception as exc:  # noqa: BLE001 - no egress must not break the cycle
        log_limitation(conn, "market_slate", f"club-code capture failed for {league}: {exc}",
                       "market slate stays empty for this league",
                       "verify egress to the code feed from Actions", status="open")
        return {"stored": len(have), "fetched": 0, "reason": "capture raised"}


# ---------------------------------------------------------------------------
# 2) the slate itself
# ---------------------------------------------------------------------------
def _leg_code(ticker: str, event_ticker: str) -> str | None:
    """`KXNBAGAME-26DEC25PHILAL-LAL` -> `LAL` (the YES-side club code).

    The suffix is the club the market pays out on; it is only trusted when it
    is a trailing hyphen-delimited token of the market ticker that is NOT
    already the whole event ticker.
    """
    if not ticker or not event_ticker or not ticker.startswith(event_ticker + "-"):
        return None
    suffix = ticker[len(event_ticker) + 1:]
    return suffix.upper() or None


def build_market_slate(conn, cfg: Config | None = None, *, fetch_codes: bool = False) -> dict:
    """Create ``games`` rows from verified two-leg demo game events.

    Returns {"created", "skipped", "reasons": {reason: count}}. Idempotent:
    an event already represented by any game row (by event_ticker) is skipped,
    so repeated cycles never duplicate a slate entry.
    """
    cfg = cfg or Config()
    created = skipped = 0
    reasons: dict[str, int] = {}

    def skip(why):
        nonlocal skipped
        skipped += 1
        reasons[why] = reasons.get(why, 0) + 1

    known_events = {r[0] for r in conn.execute(
        "SELECT game_id FROM games WHERE game_id LIKE 'MK-%'")}
    code_feed: dict[str, dict] = {}
    by_event: dict[str, list[dict]] = {}
    for r in conn.execute(
            "SELECT * FROM markets WHERE source='kalshi_demo' AND series_ticker IN ({})"
            .format(",".join("?" * len(GAME_SERIES_LEAGUE))),
            tuple(GAME_SERIES_LEAGUE)).fetchall():
        row = dict(r)
        if not row.get("event_ticker") or row.get("game_id"):
            # a market already linked to any game (seed or slate) is not
            # re-slotted here; slate ids are keyed 'MK-<event_ticker>'
            continue
        by_event.setdefault(row["event_ticker"], []).append(row)

    for event_ticker, legs in by_event.items():
        parsed = parse_event_ticker(event_ticker)
        if not parsed:
            skip("event ticker not parseable")
            continue
        league = GAME_SERIES_LEAGUE.get(legs[0]["series_ticker"])
        if league not in code_feed:
            code_feed[league] = (ensure_club_codes(conn, league) if fetch_codes
                                 else {"stored": len(stored_abbrevs(conn, league)), "fetched": 0})
        abbrevs = stored_abbrevs(conn, league)
        if len(abbrevs) < MIN_CODES_FOR_SLATE:
            skip("no sourced club-code map for league")
            continue
        codes = split_codes(parsed["codes_raw"], set(abbrevs))
        if not codes or len(codes) != 2:
            skip("club codes ambiguous or unknown")
            continue
        names = {c: abbrevs[c] for c in codes}
        # Every leg must resolve by its own suffix: team legs to one of the
        # two clubs; in 3-way competitions (soccer, outcomes=3) a draw leg
        # ('-TIE', evidenced titles "Tie is the result") is also required
        # and stored with side_team='Draw'. A duplicate suffix, a draw leg
        # in a 2-way league, or a missing draw leg in a 3-way league all
        # refuse the event rather than guessing its outcome set.
        _spec = spec_for_league(league)
        _outcomes = _spec.outcomes if _spec else 2
        sides = {}
        draw_leg = None
        bad = False
        for leg in legs:
            code = _leg_code(leg["ticker"], event_ticker)
            if code in DRAW_SUFFIXES and _outcomes == 3:
                if draw_leg is not None:
                    bad = True
                    break
                draw_leg = leg
                continue
            if code not in codes or code in sides:
                bad = True
                break
            sides[code] = leg
        if bad or len(sides) != 2 or (_outcomes == 3 and draw_leg is None):
            skip("leg ticker suffix does not identify the event outcomes")
            continue
        all_legs = [sides[c] for c in codes] + ([draw_leg] if draw_leg else [])
        if len(all_legs) != len(legs):
            skip("leg ticker suffix does not identify the event outcomes")
            continue
        if any(leg.get("yes_ask") is None or leg.get("yes_bid") is None
               for leg in all_legs):
            skip("a leg has no two-sided quote")
            continue
        closes = {leg.get("close_time") for leg in all_legs}
        if len(closes) != 1 or not next(iter(closes)):
            skip("legs do not share one close_time")
            continue
        close_ts = _iso_to_epoch(next(iter(closes)))
        if close_ts is None:
            skip("close_time unparseable")
            continue
        if close_ts <= time.time():
            skip("event already closed")
            continue
        if event_date_is_past(parsed["date"], cfg):
            skip("event date already past")
            continue
        why = decided_reason(all_legs, cfg)
        if why:
            skip("event already decided on the book")
            continue

        game_id = f"MK-{event_ticker}"
        # The market data cannot tell us which club is home, so the slate is
        # stored neutral-venue and priced with HCA = 0. Column semantics:
        # away_team = first code, home_team = second code, i.e. ticker order,
        # NOT a venue claim (documented in reports/LIMITATIONS.md).
        conn.execute(
            "INSERT OR IGNORE INTO games(game_id,league,date,tip_time,away_team,home_team,"
            "status,source,verified,retrieved_at) VALUES(?,?,?,?,?,?,'scheduled',?,?,?)",
            (game_id, league, parsed["date"], None, names[codes[0]], names[codes[1]],
             SLATE_SOURCE, 0, min(leg["retrieved_at"] for leg in all_legs)))
        if not conn.execute("SELECT 1 FROM games WHERE game_id=?", (game_id,)).fetchone():
            skip("insert did not land")
            continue
        # side_team carries the club NAME for slate moneylines, so the signal
        # path never has to guess a YES side from a title. (The sports linker's
        # own convention is untouched; slate rows are keyed by game_id 'MK-'.)
        for code in codes:
            conn.execute("UPDATE markets SET game_id=?, market_kind='moneyline', side_team=? "
                         "WHERE ticker=?", (game_id, names[code], sides[code]["ticker"]))
        if draw_leg is not None:
            conn.execute("UPDATE markets SET game_id=?, market_kind='moneyline', side_team=? "
                         "WHERE ticker=?", (game_id, DRAW_SIDE_TEAM, draw_leg["ticker"]))
        conn.commit()
        created += 1
    return {"created": created, "skipped": skipped, "reasons": reasons}


def slate_hard_gates(cfg: Config) -> tuple:
    """Every gate that is hard on the slate path: the edge-sanity hard gates
    (``market_hard_gates``, a0e84508) UNION the SH-STRAT-006 additions
    (``slate_hard_gates``: AGREEMENT). Union, never either alone, so neither
    tightening is lost in a merge. Order preserved, duplicates removed."""
    return tuple(dict.fromkeys(tuple(cfg.market_hard_gates) + tuple(cfg.slate_hard_gates)))


def decided_reason(legs, cfg: Config) -> str | None:
    """Why this event's quotes say it is already decided, or None.

    A two-leg moneyline whose book prices one club at >= ``slate_decided_price_usd``
    (or whose other club's ask is <= 1 - that) has been decided on the exchange,
    whatever its ``close_time`` says. Refusing it is a precondition, not a gate
    that can be out-voted by the other nine.
    """
    thr = float(cfg.slate_decided_price_usd)
    for leg in legs:
        bid, ask = leg.get("yes_bid"), leg.get("yes_ask")
        if bid is not None and float(bid) >= thr:
            return f"{leg['ticker']} yes_bid {float(bid):.2f} >= {thr:.2f} (decided on the book)"
        if ask is not None and float(ask) <= 1.0 - thr:
            return f"{leg['ticker']} yes_ask {float(ask):.2f} <= {1.0 - thr:.2f} (decided on the book)"
    return None


def event_date_is_past(iso_date: str | None, cfg: Config) -> bool:
    """True when the event-ticker date is before today (UTC). Lexical ISO compare."""
    if cfg.slate_allow_past_event_dates or not iso_date:
        return False
    return str(iso_date)[:10] < time.strftime("%Y-%m-%d", time.gmtime())


def _open_position_in_event(conn, event_ticker: str) -> bool:
    """Any open trade on either leg of this event, whatever strategy id placed it.

    The client_order_id dedup is keyed by strategy id, so a strategy-id change
    would otherwise let a second order onto a market already held under the
    previous id. Event-level, so the two legs cannot both be bought either.
    """
    from .db import OPEN_TRADE_STATUSES, open_status_sql
    return conn.execute(
        "SELECT 1 FROM trades t JOIN markets m ON m.ticker = t.ticker "
        "WHERE m.event_ticker = ? AND " + open_status_sql(column="t.status") + " LIMIT 1",
        (event_ticker, *OPEN_TRADE_STATUSES)).fetchone() is not None


def _iso_to_epoch(value) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        import calendar
        return float(calendar.timegm(time.strptime(str(value)[:19], "%Y-%m-%dT%H:%M:%S")))
    except Exception:
        return None


# ---------------------------------------------------------------------------
# 3) simulation + gates
# ---------------------------------------------------------------------------
def simulate_margin_mc(home_ratings: dict, away_ratings: dict, league: str,
                       *, n_sims: int, seed: int, hca_points: float = 0.0) -> dict:
    """Full-game Monte Carlo of the margin (estimator A).

    Margin ~ Normal(expected_margin, MARGIN_SD[league]); the win probability is
    the share of sims above zero, so the gate sees a real sampled count and a
    real standard error instead of a closed-form assertion. MARGIN_SD is
    already the standard deviation OF THE MARGIN (estimators.estimator_a and
    simulation.simulate_game both divide by it directly); v1 multiplied it by
    sqrt(2) here only, squashing slate probabilities toward 0.5 — fixed in v2.
    No free HCA fit: ``hca_points`` defaults to 0 (neutral venue) and callers
    must pass a *measured* rate when a schedule proves the venue.
    """
    def per_game(t, k):
        gp = t.get("games_played") or 0
        return float(t.get(k) or 0) / float(gp) if gp else float(t.get(k) or 0)

    home_net = per_game(home_ratings, "points_for") - per_game(home_ratings, "points_against")
    away_net = per_game(away_ratings, "points_for") - per_game(away_ratings, "points_against")
    exp_margin = (home_net - away_net) / 2.0 + hca_points
    sd = MARGIN_SD.get(league, 12.0)
    rng = random.Random(seed)
    mu = sd  # margin s.d. directly (see docstring; v1's sd*sqrt(2) was inconsistent)
    wins = 0
    sq = 0.0
    for _ in range(n_sims):
        m = rng.gauss(exp_margin, mu)
        hit = 1 if m > 0 else 0
        wins += hit
        sq += hit
    p = wins / n_sims if n_sims else 0.0
    stderr = math.sqrt(max(p * (1 - p) / n_sims, 0.0)) if n_sims else float("inf")
    return {"expected_home_margin": round(exp_margin, 4), "sd": sd, "sigma_margin": round(mu, 4),
            "p_home_model": p, "p_home_closed_form": norm_cdf(exp_margin / mu),
            "n_sims": n_sims, "mc_stderr": stderr, "hca_points_used": hca_points}


def estimator_b_winpct(team_ratings: dict, opp_ratings: dict, exp_margin: float,
                       league: str) -> dict:
    """Estimator B (SH-STRAT-005-v2): win/loss-record logistic, market-free.

    Uses WINS/GAMES — a different input than estimator A's point differential —
    shrunk toward 0.500 with a 2-2 prior ((wins+2)/(games+4)), then
    pB = 0.5 + 0.5*(wp_team - wp_opp), clipped to [0.01, 0.99]. When either
    club lacks a usable record, falls back to a fat-tail margin form
    Phi(margin / (1.25*sd)) (different tail assumption from A's Normal MC)
    and says so in ``method`` — the fallback is labelled, never silent.
    Audit evidence (2026-12-26): on the 10 traded matchups |pA_new - pB| was
    0.004–0.052, a sane confidence spread, vs v1's 0.167–0.52.
    """
    def wp(t):
        gp = t.get("games_played") or 0
        w = t.get("wins")
        if not gp or w is None:
            return None
        return (float(w) + 2.0) / (float(gp) + 4.0)

    wt, wo = wp(team_ratings or {}), wp(opp_ratings or {})
    if wt is not None and wo is not None:
        p = min(0.99, max(0.01, 0.5 + 0.5 * (wt - wo)))
        return {"p_team": p, "method": "winpct_logistic_shrunk", "wp_team": round(wt, 4),
                "wp_opp": round(wo, 4)}
    sd = MARGIN_SD.get(league, 12.0)
    p = min(0.99, max(0.01, norm_cdf(exp_margin / (1.25 * sd))))
    return {"p_team": p, "method": "fat_tail_margin_fallback", "wp_team": wt, "wp_opp": wo}


def _ratings_provenance(conn, names: list[str]) -> tuple[bool, list[str], float | None]:
    """Real, hashed, fresh team-ratings rows for BOTH clubs, or refusal."""
    reasons: list[str] = []
    ages: list[float] = []
    for name in names:
        row = conn.execute(
            "SELECT * FROM team_stats WHERE team=? ORDER BY retrieved_at DESC LIMIT 1",
            (name,)).fetchone()
        if row is None:
            reasons.append(f"no team-ratings row for {name!r}")
            continue
        row = dict(row)
        src = str(row.get("source") or "")
        if "SEED" in src.upper():
            reasons.append(f"{name!r} ratings are synthetic ({src})")
            continue
        if not row.get("payload_sha256") or row.get("retrieved_at") is None:
            reasons.append(f"{name!r} ratings lack payload hash or retrieval time")
            continue
        ing = conn.execute(
            "SELECT 1 FROM ingestions WHERE payload_sha256=? AND retrieved_at=? LIMIT 1",
            (row["payload_sha256"], row["retrieved_at"])).fetchone()
        if ing is None:
            reasons.append(f"{name!r} ratings hash has no matching ingestion batch")
            continue
        ages.append((time.time() - float(row["retrieved_at"])) / 3600.0)
    if reasons or len(ages) != len(names):
        return False, reasons, (max(ages) if ages else None)
    return True, [], max(ages)


def _units_used_today(conn) -> float:
    cutoff = time.time() - 86400.0
    row = conn.execute("SELECT COALESCE(SUM(units),0) u FROM trades WHERE placed_at>=?",
                       (cutoff,)).fetchone()
    return float(row["u"] or 0.0)


def _open_exposure_fraction(conn, cfg: Config) -> float:
    from .db import OPEN_TRADE_STATUSES, open_status_sql
    row = conn.execute("SELECT COALESCE(SUM(contracts*price_usd),0) e FROM trades "
                       "WHERE " + open_status_sql(), OPEN_TRADE_STATUSES).fetchone()
    return float(row["e"] or 0.0) / cfg.bankroll_usd if cfg.bankroll_usd else 0.0


def evaluate_market_slate(conn, cfg: Config | None = None, *, kalshi_client=None,
                          mode: str = "live", summary: dict | None = None,
                          model_ll: float | None = None, market_ll: float | None = None) -> dict:
    """Emit + gate signals for the market-derived slate; order only what passes.

    Prices are read from the stored ASK, because a buy fills at the ask: using
    the mid would book an edge that cannot be executed. ``mode`` other than
    ``live`` never reaches the exchange (``execution_ready`` stays False and
    RISK_LIMITS fails closed), mirroring the sports path.
    """
    cfg = cfg or Config()
    summary = summary if summary is not None else {"signals": 0, "bets": 0, "rejections": 0,
                                                  "errors": [], "slate": {}}
    summary.setdefault("slate", {})
    summary["slate"].update(build_market_slate(conn, cfg, fetch_codes=(mode == "live")))

    games = rows(conn, "SELECT * FROM games WHERE source=? AND status='scheduled' ORDER BY date",
                 (SLATE_SOURCE,))
    if not games:
        return summary

    for game in games:
        legs = rows(conn, "SELECT * FROM markets WHERE game_id=? AND market_kind='moneyline'",
                    (game["game_id"],))
        # Expected leg count comes from the league registry: 2 for binary
        # leagues, 3 (incl. the draw leg) for soccer competitions. Any
        # other count means a leg was lost/relinked — refuse the event.
        _spec = spec_for_league(game["league"])
        _expected_legs = _spec.outcomes if _spec else 2
        if len(legs) != _expected_legs:
            summary["errors"].append(
                f"{game['game_id']}: slate event leg count {len(legs)} "
                f"!= expected {_expected_legs} (lost a leg?)")
            continue
        # Re-check the CURRENT quotes: a game row created before a guard
        # existed (or before the event decided) must not be ordered now.
        live_refusal = decided_reason(legs, cfg) or (
            "event date already past" if event_date_is_past(game["date"], cfg) else None)
        if live_refusal:
            live = summary["slate"].setdefault("refused_live", {})
            live[game["game_id"]] = live_refusal
            continue
        names = {game["away_team"], game["home_team"]}
        ratings_ok, ratings_reasons, ratings_age = _ratings_provenance(conn, sorted(names))
        team_legs = {l.get("side_team"): l for l in legs
                     if l.get("side_team") != DRAW_SIDE_TEAM}
        draw_row = next((l for l in legs if l.get("side_team") == DRAW_SIDE_TEAM), None)
        team_leg_asks = None
        if draw_row is not None:
            def _ask_for(team_name):
                row = team_legs.get(team_name)
                return row.get("yes_ask") if row else None
            team_leg_asks = {"home": _ask_for(game["home_team"]),
                             "away": _ask_for(game["away_team"]),
                             "draw": draw_row.get("yes_ask")}
        for leg in legs:
            if leg.get("side_team") == DRAW_SIDE_TEAM:
                # Draw leg: no club to resolve; `other` is the home leg for
                # the shared event-integrity checks, opp_team the away club.
                team = DRAW_SIDE_TEAM
                other = team_legs.get(game["home_team"]) or next(iter(team_legs.values()))
                opp_team = game["away_team"]
            else:
                team = leg.get("side_team") or _title_team(leg.get("title"), names)
                if team not in names:
                    summary["rejections"] += 1
                    log_limitation(
                        conn, "market_slate", f"{leg['ticker']}: YES side unresolvable",
                        "no signal emitted", "capture club codes from the sourced payload",
                        status="open")
                    continue
                other = next(l for l in legs
                             if l["ticker"] != leg["ticker"]
                             and l.get("side_team") != DRAW_SIDE_TEAM)
                opp_team = (other.get("side_team") or _title_team(other.get("title"), names)
                            or (names - {team}).pop())
            emit_signal(conn, cfg, game=game, leg=leg, other=leg_to_quote(other), team=team,
                        opp_team=opp_team,
                        ratings_ok=ratings_ok, ratings_reasons=ratings_reasons,
                        ratings_age=ratings_age, kalshi_client=kalshi_client,
                        mode=mode, summary=summary, model_ll=model_ll, market_ll=market_ll,
                        draw_leg=leg_to_quote(draw_row) if draw_row else None,
                        team_leg_asks=team_leg_asks)
    return summary


def leg_to_quote(leg: dict) -> dict:
    return {"ticker": leg["ticker"], "yes_bid": leg.get("yes_bid"), "yes_ask": leg.get("yes_ask"),
            "yes_mid": leg.get("yes_mid"), "last_price": leg.get("last_price"),
            "open_interest": leg.get("open_interest"), "retrieved_at": leg.get("retrieved_at"),
            "close_time": leg.get("close_time"), "source": leg.get("source")}


_GENERIC_TITLE_TOKENS = {"los", "new", "city", "the", "and", "de", "la"}


def _title_team(title, names) -> str | None:
    """Last-resort YES resolution from a Kalshi title ("Buffalo wins").

    Only a UNIQUE match is accepted. Kalshi titles frequently truncate a
    shared city to one letter ("Los Angeles L wins"), which cannot identify a
    club, so that case is refused rather than guessed — the caller then logs a
    rejection instead of betting on a coin flip.
    """
    t = (title or "").lower()
    hits = [n for n in names if n and n.lower() in t]
    if len(hits) == 1:
        return hits[0]
    if len(hits) > 1:
        return None
    hits = []
    for n in names or ():
        toks = [w for w in str(n).split() if w.lower() not in _GENERIC_TITLE_TOKENS]
        if any(w.lower() in t for w in toks):
            hits.append(n)
    return hits[0] if len(hits) == 1 else None


def emit_signal(conn, cfg: Config, *, game, leg, other, team, opp_team, ratings_ok,
                ratings_reasons, ratings_age, kalshi_client, mode, summary,
                model_ll=None, market_ll=None, draw_leg=None,
                team_leg_asks=None) -> None:
    """One market-slate signal: simulate, blend, gate, (maybe) order.

    Binary leagues price exactly as 005-v2. When ``draw_leg`` is supplied
    (3-way soccer competitions, session ffb9decc) pricing switches to the
    Poisson 1X2 family: estimator A = analytic bivariate-Poisson (with
    seeded MC twin for SAMPLE_MC), estimator B = shrunk W/D/L record
    rates, headline disagreement = max across outcomes, market prior =
    vig-normalized implied 1X2 from the three asks. The leg's outcome is
    its team (or the draw); strategy id routes via
    strategies.slate_strategy_id_for_league (007 for expansion leagues).
    """
    # slate-only hard gates (AGREEMENT added); the sports profile is untouched
    cfg = replace(cfg, hard_gates=slate_hard_gates(cfg))
    strategy_id = slate_strategy_id_for_league(game["league"])
    ask = leg.get("yes_ask")
    bid = leg.get("yes_bid")
    if ask is None or not 0.0 < float(ask) < 1.0:
        summary["rejections"] += 1
        return
    ask = float(ask)
    spread = (ask - float(bid)) if bid is not None else None

    if draw_leg is not None:
        # 3-way orientation is anchored on the game's home slot (ticker
        # order), not on this leg — the draw leg itself has no ratings row.
        home_ratings = _ratings(conn, game["home_team"])
        away_ratings = _ratings(conn, game["away_team"])
    else:
        home_ratings = _ratings(conn, team)
        away_ratings = _ratings(conn, opp_team)
    if not home_ratings or not away_ratings:
        summary["rejections"] += 1
        log_limitation(conn, "market_slate", f"{leg['ticker']}: ratings missing for {team!r}/{opp_team!r}",
                       "no signal emitted", "refresh the team-ratings feed", status="open")
        return

    struct_note = ""
    if draw_leg is not None:
        from .sport_models import (market_implied_3way, match_lambdas,
                                   poisson_1x2, record_three_way,
                                   simulate_poisson_1x2, three_way_disagreement)
        lam = match_lambdas(home_ratings, away_ratings, home_goal_factor=1.0)
        analytic = (poisson_1x2(lam["home_lambda"], lam["away_lambda"])
                    if lam else None)
        mc = (simulate_poisson_1x2(lam["home_lambda"], lam["away_lambda"],
                                   n_sims=cfg.n_simulations, seed=cfg.rng_seed)
              if lam else None)
        est_b = record_three_way(home_ratings, away_ratings) if lam else None
        if analytic is None or mc is None or est_b is None:
            summary["rejections"] += 1
            log_limitation(conn, "market_slate",
                           f"{leg['ticker']}: soccer model inputs unusable "
                           f"(lambdas/record missing for {game['home_team']!r}/"
                           f"{game['away_team']!r})",
                           "no signal emitted", "refresh goals/record ratings feed",
                           status="open")
            return
        if team == DRAW_SIDE_TEAM:
            okey, se_key = "p_draw", "mc_stderr_draw"
        elif team == game["home_team"]:
            okey, se_key = "p_home", "mc_stderr_home"
        else:
            okey, se_key = "p_away", "mc_stderr_away"
        p_a = float(analytic[okey])
        p_b = float(est_b[okey])
        p_model = 0.5 * (p_a + p_b)
        disagreement = three_way_disagreement(analytic, est_b)["max"]
        sim = {"n_sims": mc["n_sims"], "mc_stderr": mc[se_key]}
        asks = team_leg_asks or {}
        implied = market_implied_3way(asks.get("home"), asks.get("away"),
                                      asks.get("draw"))
        p_market_opp = float(implied[okey]) if implied else None
        struct_note = (f"; 3-way Poisson A={analytic[okey]:.3f} "
                       f"(lam {lam['home_lambda']:.2f}/{lam['away_lambda']:.2f}, "
                       f"draw={analytic['p_draw']:.3f}) "
                       f"market_prior={implied['method'] if implied else 'none'}")
    else:
        sim = simulate_margin_mc(home_ratings, away_ratings, game["league"],
                                 n_sims=cfg.n_simulations, seed=cfg.rng_seed)
        p_a = sim["p_home_model"]  # Estimator A: P(team wins); team is the "home" slot here
        # Estimator B (v2): win/loss record only — independent of the market AND
        # of estimator A's point-differential input. Headline disagreement is
        # |pA - pB| (model-form uncertainty). The opposite-leg quote below is
        # demoted to what it is: the market prior for blending and the reference
        # for EDGE_VS_MARKET. (v1 used that quote AS estimator B, so v1
        # disagreement == edge magnitude and AGREEMENT failed on 11/12 BETs.)
        est_b = estimator_b_winpct(home_ratings, away_ratings,
                                   sim["expected_home_margin"], game["league"])
        p_b = float(est_b["p_team"])
        p_model = 0.5 * (p_a + p_b)
        other_ask = other.get("yes_ask")
        p_market_opp = (1.0 - float(other_ask)) if other_ask is not None else None
        disagreement = abs(p_a - p_b)
    # blend_with_market needs finite log-loss weights. When the cycle has no
    # out-of-sample evaluation yet (first run, or a slate with no history),
    # fall back to equal weights rather than skipping the blend silently.
    ll_model = float(model_ll) if model_ll else 0.60
    ll_market = float(market_ll) if market_ll else 0.60
    if p_market_opp is None:
        p_final = p_model
    else:
        blend = blend_with_market(p_model, p_market_opp, ll_model, ll_market)
        p_final = blend.get("final_prob", p_model) if isinstance(blend, dict) else p_model

    ev = ev_per_contract(p_final, ask, cfg.fee_rate)
    stake = confidence_tier_units(p_final=p_final, price_usd=ask, disagreement=disagreement,
                                  ev_usd=ev, cfg=cfg)
    units = float(stake["units"]) if ev >= cfg.min_ev_per_contract_usd else 0.0
    coid = client_order_id(strategy_id, f"{leg['ticker']}|{game['game_id']}|yes")
    dup = conn.execute("SELECT 1 FROM trades WHERE client_order_id=?", (coid,)).fetchone() is not None
    dup = dup or _open_position_in_event(conn, leg.get("event_ticker") or game["game_id"])
    exposure_after = _open_exposure_fraction(conn, cfg) + (
        units * cfg.unit_usd * ask / cfg.bankroll_usd if units else 0.0)
    market_ok, market_reasons = market_provenance(conn, {**leg, "source": leg.get("source") or "kalshi_demo"})
    provenance_ok = bool(market_ok and ratings_ok)
    provenance_reasons = list(market_reasons) + list(ratings_reasons)
    closes = _iso_to_epoch(leg.get("close_time"))
    integrity = _event_integrity(game, leg, other)
    market_age = ((time.time() - float(leg["retrieved_at"])) / 3600.0
                  if leg.get("retrieved_at") else float("inf"))
    execution_ready = mode == "live" and kalshi_client is not None and bool(
        summary.get("kalshi_authenticated", True))
    if kalshi_client is not None:
        try:
            from .kalshi_client import _assert_demo_base_url
            _assert_demo_base_url(getattr(kalshi_client, "base_url", None))
        except Exception:
            execution_ready = False

    gates = evaluate_market_gates(
        cfg=cfg, market_age_hours=market_age,
        ratings_age_hours=(ratings_age if ratings_age is not None else float("inf")),
        provenance_ok=provenance_ok, provenance_reasons=provenance_reasons,
        edge_prob=abs(p_final - ask), entry_price_usd=ask, ev_usd=ev, disagreement=disagreement,
        n_sims=sim["n_sims"], mc_stderr=sim["mc_stderr"],
        spreads_usd=[spread, _spread_of(other)],
        open_interests=[leg.get("open_interest"), other.get("open_interest")],
        event_integrity=integrity, exposure_after_fraction=exposure_after,
        units_planned=units, units_used_today=_units_used_today(conn),
        duplicate_open_order=dup, execution_ready=execution_ready)
    dec = decision_from_gates(gates, cfg, hard_gates=cfg.hard_gates)
    reason = (dec["reason"] + f"; EV=${ev:.3f}/contract at ask ${ask:.2f}; tier={stake['tier']} "
              f"{stake['reason']}; kelly={kelly_fraction(p_final, ask):.3f}; MC n={sim['n_sims']} "
              f"stderr={sim['mc_stderr']:.4f}; estA={p_a:.3f} estB={p_b:.3f} ({est_b['method']}) "
              f"disagreement={disagreement:.3f} edge_vs_mkt={(p_final - ask) if p_market_opp is not None else float('nan'):+.3f}; "
              f"neutral-venue slate (HCA=0){struct_note}; "
              + ("ratings verified" if ratings_ok else "ratings unverified")
              + ("" if closes is None else f"; closes in {max(0, int(closes - time.time()))}s"))
    cur = conn.execute(
        "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,market_prob,price_usd,"
        "ev_per_contract,units,decision,decision_reason,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (time.time(), game["game_id"], leg["ticker"], strategy_id, "yes", p_final, p_market_opp,
         ask, ev, units, dec["decision"], reason, time.time()))
    sid = cur.lastrowid
    for g in gates:
        conn.execute("INSERT OR REPLACE INTO validation_gates(signal_id,gate_name,passed,value,detail) "
                     "VALUES(?,?,?,?,?)", (sid, g["gate_name"], 1 if g["passed"] else 0,
                                           g["value"], g["detail"]))
    conn.commit()
    summary["signals"] += 1
    publish_pick_hash(conn, {"signal_id": sid, "ticker": leg["ticker"], "game_id": game["game_id"],
                             "strategy_id": strategy_id, "side": "yes", "price_usd": ask,
                             "model_prob": round(p_final, 4), "decision": dec["decision"],
                             "gates_passed": dec["n_pass"],
                             "estimator_a": round(p_a, 4), "estimator_b": round(p_b, 4),
                             "estimator_b_method": est_b["method"],
                             "disagreement": round(disagreement, 4)})
    if dec["decision"] != "BET":
        summary["rejections"] += 1
        return

    # Issues #109 / #111: same single order plan as pipeline._emit_signal.
    plan = order_plan(units, cfg.unit_usd, ask, max_units=cfg.max_units_per_trade,
                      max_contracts=getattr(cfg, "max_contracts_per_trade", None))
    contracts = plan["contracts"]
    if contracts <= 0:
        summary["rejections"] += 1
        return
    ask = plan["limit_price_usd"]  # the whole-cent price actually sent / recorded
    placed_at = time.time()
    order_resp, status, kalshi_oid = {}, "placed_local", None
    if mode == "live" and kalshi_client is not None:
        try:
            order_resp = kalshi_client.place_order(
                ticker=leg["ticker"], action="buy", side="yes", count=contracts,
                yes_price_cents=plan["limit_cents"], client_order_id=coid)
            order = (order_resp or {}).get("order") or {}
            kalshi_oid = order.get("order_id")
            if not kalshi_oid:
                raise ValueError("demo order response did not include an order_id")
            status = order.get("status") or "resting"
            if status in {"rejected", "cancelled", "expired"}:
                raise ValueError(f"demo order was not accepted: {status}")
        except Exception as exc:  # noqa: BLE001 - a failed order must never crash the cycle
            log_limitation(conn, "kalshi", f"market-slate order failed for {leg['ticker']}: {exc}",
                           "signal logged; no position taken", "retry next cycle", status="open")
            summary["errors"].append(f"market_slate order {leg['ticker']}: {exc}")
            return
    conn.execute(
        "INSERT INTO trades(signal_id,client_order_id,ticker,side,contracts,price_usd,units,"
        "strategy_id,category,league,status,entry_reason,placed_at,kalshi_order_id,source) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (sid, coid, leg["ticker"], "yes", contracts, ask, units, strategy_id,
         game["league"], game["league"], status,
         f"gates {dec['n_pass']}/10; {reason}", placed_at, kalshi_oid,
         "kalshi_demo" if mode == "live" else "mock_kalshi_demo"))
    conn.commit()
    append_entry(conn, "demo_order", {"ticker": leg["ticker"], "contracts": contracts,
                                      "price_usd": ask, "client_order_id": coid,
                                      "kalshi_order_id": kalshi_oid, "strategy_id": strategy_id})
    summary["bets"] += 1


def _ratings(conn, team: str) -> dict | None:
    row = conn.execute("SELECT * FROM team_stats WHERE team=? ORDER BY retrieved_at DESC LIMIT 1",
                       (team,)).fetchone()
    return dict(row) if row else None


def _spread_of(leg: dict):
    if leg.get("yes_ask") is None or leg.get("yes_bid") is None:
        return None
    return float(leg["yes_ask"]) - float(leg["yes_bid"])


def _event_integrity(game, leg, other) -> tuple[bool, str]:
    problems = []
    if {leg["ticker"], other["ticker"]} == set():
        problems.append("duplicate leg object")
    if leg["ticker"] == other["ticker"]:
        problems.append("same ticker quoted twice")
    if float(leg.get("yes_ask") or 0) + float(other.get("yes_ask") or 0) > 1.25:
        problems.append("complementary asks sum > 1.25 (quote stale or not complementary)")
    if (leg.get("close_time") or "") != (other.get("close_time") or ""):
        problems.append("legs have different close_time")
    close = _iso_to_epoch(leg.get("close_time"))
    if close is None or close <= time.time():
        problems.append("close_time missing, unparseable or already passed")
    if (leg.get("retrieved_at") or 0) != (other.get("retrieved_at") or 0):
        problems.append("legs came from different ingestion batches")
    return (not problems), ("two complementary legs, one batch, future close" if not problems
                            else "; ".join(problems))

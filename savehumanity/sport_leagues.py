"""Single source of truth for league/sport coverage (session ffb9decc).

Before this module the league wiring was scattered across five dicts that
had to be edited in lock-step — ``collectors.SPORT_MAP``,
``sports_data.ESPN_TIERB_LEAGUES``, ``market_slate.GAME_SERIES_LEAGUE`` /
``CODE_FEED_SPORT``, ``kalshi_markets.LEAGUE_PREFIXES`` /
``SPORTS_FULLGAME_SERIES`` and ``estimators.MARGIN_SD`` /
``PYTH_EXPONENT``.  The NCAA slate bug (code-feed values matching no
SPORT_MAP key, documented in market_slate) is what that scatter costs.
Every one of those dicts is now DERIVED from the specs below; adding a
league is one entry here plus tests, not five edits.

Evidence standard (unchanged from kalshi_markets/config): a Kalshi series
is listed only when its tickers/titles were verified in the stored demo
DB (audit 2026-12-30, ``data/savehumanity.db`` @ 162f06e) or — the one
flagged exception, ``KXEPLGAME`` — when it follows the uniform
``KX<league>GAME`` naming evidenced by 40+ sibling series in that DB.
A wrong series name returns zero rows from Kalshi, never wrong rows, and
the per-series fetch logs the miss; ``KXEPLGAME`` is marked VERIFY and
must be confirmed against the live series list on the next Actions cycle.

Support levels are honest about what "coverage" means per sport:

* ``slate_tierb`` — Tier-B ESPN standings/scoreboards feed hashed
  ``team_stats`` rows and sourced club codes, so the market-derived slate
  (``market_slate``) can emit gated signals exactly like the legacy five
  leagues.  Tier-B NEVER passes the sports-profile PROVENANCE hard gate
  (official league source required) and rows stay ``verified=0``.
* ``research`` — markets are fetched per-series and their resolutions
  tracked (coverage for calibration), and a pure model exists in
  ``sport_models``, but no order path is wired: the participant/code
  structure does not fit the team-code slate (surnames, franchise codes
  with start times, outright fields), or no sourced ratings feed exists
  yet.  Promotion to slate requires a sourced ratings/abbrev feed and a
  separately frozen strategy spec — never a silent dict edit.

Frozen session packs (``sh_*/``, ``savehumanity/arena_d6aa/`` …) keep
their own historical copies; this registry drives only the canonical
package.
"""
from __future__ import annotations

from dataclasses import dataclass

# Support levels.
SLATE_TIERB = "slate_tierb"
RESEARCH = "research"

# Model kinds (dispatch keys; see sport_models / market_slate).
MARGIN_NORMAL = "margin_normal"      # estimators A (Normal margin) + winpct B
POISSON_3WAY = "poisson_3way"        # soccer: bivariate Poisson 1X2 + record B
ELO_PAIR = "elo_pair"                # tennis / MMA / boxing head-to-head
ELO_RECORD_MARGIN = "elo_record_margin"  # cricket: runs-margin Normal + record
FIELD_OUTRIGHT = "field_outright"    # golf tournament winner (multi-outcome)


@dataclass(frozen=True)
class LeagueSpec:
    league: str                 # games/team_stats league label
    sport_key: str              # collectors.SPORT_MAP key (upper-case lookup)
    espn_segment: tuple[str, str] | None  # (sport, league) ESPN path segments
    espn_tierb: bool            # wire into sports_data ESPN_TIERB_LEAGUES ingest
    category: str               # config.series_categories label
    model_kind: str
    participant: str            # team | player | athlete | field
    outcomes: int               # slate legs expected: 2, 3 (incl. draw), 0 = multi
    draw_capable: bool          # a draw/tie is a real final outcome
    kalshi_game_series: tuple[str, ...]     # evidenced slate-eligible series
    kalshi_research_series: tuple[str, ...]  # evidenced fetch/resolution-only series
    kalshi_prefixes: tuple[str, ...]        # series prefixes -> markets.league label
    margin_sd: float | None     # margin s.d. in scoring units; None = not a margin sport
    pyth_exponent: float | None
    support: str
    notes: str = ""


# Order matters: SPORTS_FULLGAME_SERIES derivation preserves the legacy
# five-league order first (fetch logging / tests rely on it), then the
# expansion leagues in the order listed here.
ALL_SPECS: tuple[LeagueSpec, ...] = (
    # --- legacy five (unchanged labels, segments, series) -------------------
    LeagueSpec("NBA", "NBA", ("basketball", "nba"), True, "NBA",
               MARGIN_NORMAL, "team", 2, False,
               ("KXNBAGAME",), (), ("KXNBA",), 12.0, 13.91, SLATE_TIERB),
    LeagueSpec("NFL", "NFL", ("football", "nfl"), True, "NFL",
               MARGIN_NORMAL, "team", 2, False,
               ("KXNFLGAME",), (), ("KXNFL",), 13.5, 2.37, SLATE_TIERB),
    LeagueSpec("NCAA Football", "NCAAF", ("football", "college-football"), True,
               "NCAA Football", MARGIN_NORMAL, "team", 2, False,
               ("KXNCAAFGAME",), (), ("KXNCAAF",), 17.0, 2.36, SLATE_TIERB,
               notes="kalshi_markets markets.league label for this prefix is the "
                     "legacy 'NCAA-FB' (see LEAGUE_PREFIX_LABELS); games label "
                     "here is unchanged."),
    LeagueSpec("NCAA Men's Basketball", "NCAAMB", ("basketball", "mens-college-basketball"),
               True, "NCAA Men's Basketball", MARGIN_NORMAL, "team", 2, False,
               ("KXNCAAMBGAME",), (), ("KXNCAAMB",), 11.0, 10.0, SLATE_TIERB),
    LeagueSpec("NCAA Women's Basketball", "NCAWB", ("basketball", "womens-college-basketball"),
               True, "NCAA Women's Basketball", MARGIN_NORMAL, "team", 2, False,
               ("KXNCAAWBGAME",), (), ("KXNCAAWB",), 13.0, 10.0, SLATE_TIERB),
    # --- expansion: slate-eligible Tier-B leagues ---------------------------
    # NHL: KXNHLGAME verified in demo DB (30 rows/15 events, 2 legs, titles
    # "<Team> wins", 3-letter codes FLA/NSH/BOS/CHI/NJ/ANA). ESPN segment
    # hockey/nhl. Margin in goals; Kalshi moneyline includes OT/shootout
    # (no draw outcome exists in the series), so binary pricing applies.
    LeagueSpec("NHL", "NHL", ("hockey", "nhl"), True, "NHL",
               MARGIN_NORMAL, "team", 2, False,
               ("KXNHLGAME",), (), ("KXNHL",), 1.75, 2.0, SLATE_TIERB,
               notes="MARGIN_SD 1.75 goals and Pythagorean exponent 2.0 are "
                     "literature priors flagged VERIFY (re-estimate from "
                     "verified finals); slate pricing is neutral-venue."),
    # Soccer: Kalshi GAME series are THREE-leg events (home wins / Tie /
    # away wins — verified: KXUAEPLGAME, KXSCOTTISHPREMGAME,
    # KXBUNDESLIGAGAME, KXSERIEAGAME, KXLALIGAGAME all carry a '-TIE' leg
    # titled "Tie is the result"). Pricing must therefore be a 3-way
    # Poisson model (sport_models), never the binary Normal margin.
    # There is NO KXEPLGAME row in the demo DB (global listing crowding);
    # it is listed VERIFY on the uniform KX<league>GAME pattern — a wrong
    # name fetches zero rows and is logged, never mis-traded.
    LeagueSpec("Premier League", "EPL", ("soccer", "eng.1"), True, "Soccer",
               POISSON_3WAY, "team", 3, True,
               ("KXEPLGAME",), (), ("KXEPL",), 1.35, 1.72, SLATE_TIERB,
               notes="VERIFY KXEPLGAME against the live Kalshi series list "
                     "(pattern-evidenced, not DB-evidenced)."),
    LeagueSpec("Bundesliga", "BUNDESLIGA", ("soccer", "ger.1"), True, "Soccer",
               POISSON_3WAY, "team", 3, True,
               ("KXBUNDESLIGAGAME",), (), ("KXBUNDESLIGA",), 1.35, 1.72, SLATE_TIERB),
    LeagueSpec("Serie A", "SERIEA", ("soccer", "ita.1"), True, "Soccer",
               POISSON_3WAY, "team", 3, True,
               ("KXSERIEAGAME",), (), ("KXSERIEA",), 1.35, 1.72, SLATE_TIERB),
    LeagueSpec("La Liga", "LALIGA", ("soccer", "esp.1"), True, "Soccer",
               POISSON_3WAY, "team", 3, True,
               ("KXLALIGAGAME",), (), ("KXLALIGA",), 1.35, 1.72, SLATE_TIERB),
    LeagueSpec("Scottish Premiership", "SCOTPREM", ("soccer", "sco.1"), True,
               "Soccer", POISSON_3WAY, "team", 3, True,
               ("KXSCOTTISHPREMGAME",), (), ("KXSCOTTISHPREM",), 1.35, 1.72,
               SLATE_TIERB),
    # --- expansion: research-tier leagues (fetch + resolutions + model) -----
    # Cricket: KXT20MATCH/KXODIMATCH/KXWT20MATCH/KXWODIMATCH verified in DB
    # (2 legs, "<Team> wins"), but event tickers embed a start time and long
    # franchise codes (e.g. KXT20MATCH-26DEC251830AMLBUTDMELPIR) that
    # parse_event_ticker/split_codes cannot resolve, and the competitions
    # share one label across franchises/leagues. No slate wiring until a
    # title-based linker + per-competition ratings feed exist. Ties in
    # limited-overs cricket are decided by super over or no-result rules
    # per competition — settlement runs through Kalshi resolutions here.
    LeagueSpec("Cricket", "CRICKET", None, False, "Cricket",
               ELO_RECORD_MARGIN, "team", 2, True,
               (), ("KXT20MATCH", "KXODIMATCH", "KXWT20MATCH", "KXWODIMATCH"),
               ("KXT20MATCH", "KXODIMATCH", "KXWT20MATCH", "KXWODIMATCH",
                "KXT20", "KXODI", "KXWT20", "KXWODI"),
               None, None, RESEARCH,
               notes="Format-dependent margin s.d. lives in sport_models "
                     "(T20 ~25 runs, ODI ~45 runs, VERIFY)."),
    # Tennis: KXITFMATCH/KXITFWMATCH verified (ATP/WTA main tours had no
    # rows in the demo DB — do not guess KXATP/KXWTA tickers). Participants
    # are players; leg codes are surname prefixes (ELA/NES), not sourced
    # club codes, so the slate abbrev path cannot apply. Titles carry full
    # player names — the future title-based linker path. Elo-pair model.
    LeagueSpec("ITF Tennis", "TENNIS", None, False, "Tennis",
               ELO_PAIR, "player", 2, False,
               (), ("KXITFMATCH", "KXITFWMATCH"),
               ("KXITFW", "KXITF"), None, None, RESEARCH,
               notes="No margin_sd: tennis is not a points-margin team sport "
                     "in team_stats schema terms; Elo inputs are player ratings."),
    # MMA: NO series evidenced in the demo DB (searched KXUFC/KXMMA/title
    # 'UFC' — zero rows). Registered so categorization, the Elo model and
    # the research sweep are ready the moment Kalshi lists a verifiable
    # series; inventing a ticker now would fetch nothing and imply coverage
    # that does not exist.
    LeagueSpec("MMA", "MMA", None, False, "MMA",
               ELO_PAIR, "athlete", 2, False,
               (), (), ("KXUFC", "KXMMA"), None, None, RESEARCH,
               notes="No Kalshi series evidenced 2026-12-30; UFC/MMA tokens "
                     "categorize via config token heuristics until a series "
                     "is title-verified."),
    # Boxing: KXBOXING verified (8 rows/4 events, 2 legs "<Fighter> wins",
    # surname codes KIRA/VARGAS). Same surname-code limitation as tennis.
    LeagueSpec("Boxing", "BOXING", None, False, "Boxing",
               ELO_PAIR, "athlete", 2, True,
               (), ("KXBOXING",), ("KXBOXING",), None, None, RESEARCH,
               notes="draw_capable: a ruled draw is a real boxing outcome; "
                     "Kalshi 'wins' binaries settle NO on a draw — handled "
                     "generically by settlement draw logic if ever slated."),
    # Golf: KXPGATOUR verified (Masters outright: KXPGATOUR-MAST27-BKOE,
    # "Masters Tournament: Brooks Koepka wins"). An outright field is
    # multi-outcome and can NEVER enter the two/three-leg slate; the
    # field-softmax model in sport_models is research-only.
    LeagueSpec("Golf", "GOLF", None, False, "Golf",
               FIELD_OUTRIGHT, "field", 0, False,
               (), ("KXPGATOUR",), ("KXPGATOUR",), None, None, RESEARCH,
               notes="Outcomes=0 (full field). Head-to-head golf matchups, "
                     "if Kalshi lists them under a verified series, would "
                     "need their own spec."),
    # Rugby union: KXPREMMATCH verified (Gall Premiership: Northampton/
    # Harlequins, Gloucester/Bristol — 2 legs, event tickers embed a start
    # time like cricket). ESPN rugby standings segment is NOT verified
    # (candidate segments exist but were not confirmable offline), so no
    # Tier-B ingest is wired on a guess. Margin Normal parameters are
    # recorded for the future slate spec.
    LeagueSpec("Premiership Rugby", "RUGBY", None, False, "Rugby",
               MARGIN_NORMAL, "team", 2, True,
               (), ("KXPREMMATCH",), ("KXPREMMATCH",), 14.0, 1.72, RESEARCH,
               notes="VERIFY an ESPN rugby standings segment and Kalshi "
                     "club-code map before any slate promotion."),
)

BY_LEAGUE: dict[str, LeagueSpec] = {s.league: s for s in ALL_SPECS}
BY_SERIES: dict[str, LeagueSpec] = {}
for _s in ALL_SPECS:
    for _series in _s.kalshi_game_series + _s.kalshi_research_series:
        BY_SERIES[_series] = _s

# markets.league labels that intentionally differ from games.league labels
# (legacy kalshi_markets.LEAGUE_PREFIXES values, preserved verbatim).
LEAGUE_PREFIX_LABELS: dict[str, str] = {
    "NCAA Football": "NCAA-FB",
    "NCAA Men's Basketball": "NCAA-MB",
    "NCAA Women's Basketball": "NCAA-WB",
}


def spec_for_league(league: str | None) -> LeagueSpec | None:
    return BY_LEAGUE.get(league or "")


def spec_for_series(series_ticker: str | None) -> LeagueSpec | None:
    return BY_SERIES.get((series_ticker or "").upper())


# --- derived wiring dicts (consumed by collectors/sports_data/market_slate/
# --- kalshi_markets/estimators; do not hand-edit the consumers) ------------
SPORT_MAP: dict[str, tuple[str, str]] = {
    s.sport_key: s.espn_segment for s in ALL_SPECS if s.espn_segment
}
ESPN_TIERB_LEAGUES: dict[str, str] = {
    s.league: s.sport_key for s in ALL_SPECS if s.espn_tierb and s.espn_segment
}
GAME_SERIES_LEAGUE: dict[str, str] = {
    series: s.league for s in ALL_SPECS for series in s.kalshi_game_series
}
CODE_FEED_SPORT: dict[str, str] = {
    s.league: s.sport_key for s in ALL_SPECS
    if s.support == SLATE_TIERB and s.espn_segment
}
SPORTS_FULLGAME_SERIES: tuple[str, ...] = tuple(
    series for s in ALL_SPECS for series in s.kalshi_game_series)
RESEARCH_SERIES: tuple[str, ...] = tuple(
    series for s in ALL_SPECS for series in s.kalshi_research_series)
LEAGUE_PREFIXES: dict[str, str] = {}
for _s in ALL_SPECS:
    for _prefix in _s.kalshi_prefixes:
        LEAGUE_PREFIXES[_prefix] = LEAGUE_PREFIX_LABELS.get(_s.league, _s.league)

SLATE_LEAGUES: tuple[str, ...] = tuple(
    s.league for s in ALL_SPECS if s.support == SLATE_TIERB)
RESEARCH_LEAGUES: tuple[str, ...] = tuple(
    s.league for s in ALL_SPECS if s.support == RESEARCH)
DRAW_CAPABLE_LEAGUES: frozenset[str] = frozenset(
    s.league for s in ALL_SPECS if s.draw_capable)

# Kalshi draw-leg ticker suffixes (evidenced: '-TIE', title "Tie is the
# result"). A draw leg's stored side_team is the literal "Draw".
DRAW_SUFFIXES = frozenset({"TIE", "DRAW"})
DRAW_SIDE_TEAM = "Draw"

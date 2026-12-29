"""League coverage registry for the 2026-12-29 sports expansion.

Session arena/04912d8c. One entry per newly covered league/sport tying
together, in one place:

* the project league label used in `games`/`team_stats` rows,
* the stored category label (`config.Config.series_categories`),
* the ESPN Tier-B collector key/segment (`collectors.SPORT_MAP`),
* the Kalshi series prefixes *verified in the demo DB* (titles read,
  2026-12-29 — the repo's evidence standard; nothing here is guessed),
* the probability model (`sport_models.py`, or the canonical margin
  pipeline where the outcome shape fits it),
* whether the league may enter the two-leg market slate
  (`market_slate.GAME_SERIES_LEAGUE`), and why not when it may not.

This module is the map, not an engine: it imports nothing from the
pipeline, so it stays merge-safe while parallel sessions work. The
wiring edits that consume it are deliberately small and additive
(collectors SPORT_MAP, sports_data Tier-B leagues, estimators tables,
market_slate series/code-feed maps, config categories, category_gates
geo-block set) and `tests/test_league_expansion.py` cross-checks that
this registry and those wirings agree — drift fails CI.

Research-only posture: every league here is Tier-B (ESPN, never
league-official) or model-only, so the PROVENANCE hard gate still
fails for orders exactly as it does for the pre-existing Tier-B
leagues. Nothing in this expansion places or enables an order.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LeagueSpec:
    """One covered league. `label` is the project league string."""

    label: str
    sport: str                 # family: NHL / Soccer / Tennis / ...
    category: str              # stored category label (config)
    espn_key: str | None       # collectors.SPORT_MAP key, if any
    espn_segment: str | None   # "sport/league" ESPN segment, if verified
    segment_verified: bool     # segment fetched live 2026-12-29
    kalshi_series: tuple[str, ...]  # prefixes verified in demo DB titles
    model_kind: str            # key into sport_models / pipeline path
    slate_eligible: bool       # two-leg market slate may use it
    margin_sd: float | None    # for margin-model leagues (documented priors)
    pyth_exponent: float | None
    notes: str = ""


LEAGUES: tuple[LeagueSpec, ...] = (
    LeagueSpec(
        label="NHL", sport="NHL", category="NHL",
        espn_key="NHL", espn_segment="hockey/nhl", segment_verified=True,
        kalshi_series=("KXNHLGAME", "KXNHL"), model_kind="margin_normal_slate",
        slate_eligible=True, margin_sd=2.1, pyth_exponent=2.0,
        notes="KXNHLGAME events are exactly 2-legged (15/15 events in demo DB) "
              "with club codes (BOS/NSH/...) matching ESPN abbreviations; the "
              "only new league wired into Tier-B ingest + two-leg slate. "
              "margin_sd/pyth are documented priors flagged VERIFY.",
    ),
    LeagueSpec(
        label="Premier League", sport="Soccer", category="Soccer",
        espn_key="EPL", espn_segment="soccer/eng.1", segment_verified=True,
        kalshi_series=("KXEPL",), model_kind="soccer_poisson_3way",
        slate_eligible=False, margin_sd=None, pyth_exponent=None,
        notes="Segment + team abbreviations verified live 2026-12-29. Soccer "
              "GAME markets are 3-legged (home/away/TIE — verified on "
              "KXEFLL2GAME/KXBUNDESLIGAGAME), so the two-leg slate must "
              "never ingest them; needs a future 3-way slate path.",
    ),
    LeagueSpec(
        label="La Liga", sport="Soccer", category="Soccer",
        espn_key="LALIGA", espn_segment="soccer/esp.1", segment_verified=False,
        kalshi_series=("KXLALIGA", "KXLALIGAGAME"), model_kind="soccer_poisson_3way",
        slate_eligible=False, margin_sd=None, pyth_exponent=None,
        notes="KXLALIGAGAME present in demo DB (3-legged). ESPN segment "
              "follows the verified eng.1 pattern but was not fetched "
              "individually; verify on first live fetch (fail-soft).",
    ),
    LeagueSpec(
        label="Bundesliga", sport="Soccer", category="Soccer",
        espn_key="BUNDESLIGA", espn_segment="soccer/ger.1", segment_verified=False,
        kalshi_series=("KXBUNDESLIGA", "KXBUNDESLIGAGAME"),
        model_kind="soccer_poisson_3way", slate_eligible=False,
        margin_sd=None, pyth_exponent=None,
        notes="KXBUNDESLIGAGAME events verified 3-legged incl. TIE leg. "
              "Segment pattern-verified only (see La Liga note).",
    ),
    LeagueSpec(
        label="Serie A", sport="Soccer", category="Soccer",
        espn_key="SERIEA", espn_segment="soccer/ita.1", segment_verified=False,
        kalshi_series=("KXSERIEA", "KXSERIEAGAME"), model_kind="soccer_poisson_3way",
        slate_eligible=False, margin_sd=None, pyth_exponent=None,
        notes="KXSERIEAGAME present in demo DB. Segment pattern-verified only.",
    ),
    LeagueSpec(
        label="ATP Tennis", sport="Tennis", category="Tennis",
        espn_key="ATP", espn_segment="tennis/atp", segment_verified=True,
        kalshi_series=(), model_kind="tennis_points",
        slate_eligible=False, margin_sd=None, pyth_exponent=None,
        notes="ESPN scoreboard verified live. No ATP Kalshi series in the "
              "demo DB at audit time (only ITF, below); individuals, so "
              "no club-code slate path applies.",
    ),
    LeagueSpec(
        label="WTA Tennis", sport="Tennis", category="Tennis",
        espn_key="WTA", espn_segment="tennis/wta", segment_verified=False,
        kalshi_series=(), model_kind="tennis_points",
        slate_eligible=False, margin_sd=None, pyth_exponent=None,
        notes="Segment follows the verified tennis/atp pattern; verify on "
              "first fetch. No WTA Kalshi series observed in demo DB.",
    ),
    LeagueSpec(
        label="ITF Tennis", sport="Tennis", category="Tennis",
        espn_key=None, espn_segment=None, segment_verified=False,
        kalshi_series=("KXITF",), model_kind="tennis_points",
        slate_eligible=False, margin_sd=None, pyth_exponent=None,
        notes="The tennis actually stored in the demo DB (KXITFMATCH etc., "
              "120 rows). 2-legged player-vs-player markets, but ticker "
              "codes are player short-codes, not sourced club codes — "
              "the two-leg slate's code-feed precondition cannot be met, "
              "so research-model only.",
    ),
    LeagueSpec(
        label="PGA Golf", sport="Golf", category="Golf",
        espn_key="PGA", espn_segment="golf/pga", segment_verified=True,
        kalshi_series=("KXPGATOUR",), model_kind="golf_field",
        slate_eligible=False, margin_sd=None, pyth_exponent=None,
        notes="ESPN PGA scoreboard verified live (tournament/field shape, "
              "not home/away games). KXPGATOUR verified by title "
              "('Masters Tournament: Brooks Koepka wins', previously "
              "mis-categorised Other). Field model, never a duel.",
    ),
    LeagueSpec(
        label="UFC", sport="MMA", category="MMA",
        espn_key="UFC", espn_segment="mma/ufc", segment_verified=True,
        kalshi_series=(), model_kind="fight_duel",
        slate_eligible=False, margin_sd=None, pyth_exponent=None,
        notes="ESPN UFC scoreboard verified live (athlete-vs-athlete "
              "competitions with W-L records). No UFC/MMA Kalshi series "
              "in the demo DB at audit time; duel model ready for when "
              "one appears. Category/token mapping added so a future "
              "series lands categorized, not Other.",
    ),
    LeagueSpec(
        label="Boxing", sport="Boxing", category="Boxing",
        espn_key=None, espn_segment=None, segment_verified=False,
        kalshi_series=(), model_kind="fight_duel",
        slate_eligible=False, margin_sd=None, pyth_exponent=None,
        notes="No Kalshi boxing series in demo DB and no ESPN segment "
              "verified (guessed segments 404'd) — model + category "
              "mapping only. Register a segment only after fetching a "
              "live payload (repo no-invented-URLs rule).",
    ),
    LeagueSpec(
        label="Cricket T20", sport="Cricket", category="Cricket",
        espn_key=None, espn_segment=None, segment_verified=False,
        kalshi_series=("KXT20MATCH", "KXWT20"), model_kind="cricket_chase",
        slate_eligible=False, margin_sd=None, pyth_exponent=None,
        notes="KXT20MATCH events are 2-legged in the demo DB, but no "
              "sourced code feed is verified, so the slate precondition "
              "fails by design today. Chase model prices in-game states.",
    ),
    LeagueSpec(
        label="Cricket ODI", sport="Cricket", category="Cricket",
        espn_key=None, espn_segment=None, segment_verified=False,
        kalshi_series=("KXODIMATCH", "KXWODIMATCH"), model_kind="cricket_chase",
        slate_eligible=False, margin_sd=None, pyth_exponent=None,
        notes="KXWODIMATCH (women's ODI) titles verified in DB but were "
              "categorised Other — prefix added. Same slate note as T20.",
    ),
    LeagueSpec(
        label="Premiership Rugby", sport="Rugby", category="Rugby",
        espn_key=None, espn_segment=None, segment_verified=False,
        kalshi_series=("KXPREMMATCH",), model_kind="rugby_margin",
        slate_eligible=False, margin_sd=14.0, pyth_exponent=None,
        notes="KXPREMMATCH titles verified ('Harlequin FC wins', "
              "'Northampton Saints wins', previously Other). 2-legged, "
              "but no ESPN segment verified yet — register only from a "
              "live payload, then slate eligibility can be revisited.",
    ),
)

BY_LABEL = {spec.label: spec for spec in LEAGUES}
BY_CATEGORY = {}
for _spec in LEAGUES:
    BY_CATEGORY.setdefault(_spec.category, []).append(_spec.label)

# Families the user asked to expand to, for coverage assertions in tests.
EXPANSION_SPORTS = ("NHL", "Soccer", "Tennis", "Golf", "MMA", "Cricket",
                    "Boxing", "Rugby")

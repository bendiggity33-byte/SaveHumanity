# League expansion — NHL, soccer, tennis, golf, MMA, cricket, boxing, rugby

Added 2026-12-29 (session arena/04912d8c, PR #372 expansion commit).
Evidence standard is this repo's own: every Kalshi series prefix below was
verified against market titles in the committed demo DB, and every ESPN
segment marked *verified* was fetched live the same day. Anything not
verified is labelled as such — no invented URLs, no guessed tickers.

Registry of record: `savehumanity/league_registry.py` (cross-checked
against the wirings by `tests/test_league_expansion.py`).
Models: `savehumanity/sport_models.py` (pure, `None` on missing inputs).

## Coverage matrix

| Sport | League(s) | Kalshi series (DB-verified) | ESPN Tier-B segment | Model | Two-leg slate? |
|---|---|---|---|---|---|
| NHL | NHL | `KXNHLGAME` (+`KXNHL*` props) | `hockey/nhl` ✓ verified | margin-normal (existing pipeline/slate) + `hockey_probs` | **Yes** — events exactly 2-legged (15/15), codes match ESPN abbrevs |
| Soccer | Premier League, La Liga, Bundesliga, Serie A | `KXEPL*`, `KXLALIGA*`, `KXBUNDESLIGA*`, `KXSERIEA*` + `*GAME` | `soccer/eng.1` ✓; esp.1/ger.1/ita.1 pattern | `soccer_probs` (Poisson 1X2) | **No** — GAME events are 3-legged (home/away/TIE, verified) |
| Tennis | ATP, WTA, ITF | `KXITF*` only (120 rows) | `tennis/atp` ✓; wta pattern | `tennis_probs` (point→game→set→match) | No — individuals; ticker codes are player short-codes, not sourced club codes |
| Golf | PGA Tour | `KXPGATOUR` (was mis-categorised Other) | `golf/pga` ✓ (field shape) | `golf_winner_probs` (Plackett-Luce) | No — field/winner market, many legs |
| MMA | UFC | none in DB yet | `mma/ufc` ✓ (athlete duels + records) | `fight_probs` (Elo + draw mass) | No — no series to slate yet |
| Cricket | T20, ODI | `KXT20MATCH`, `KXWT20`, `KXODIMATCH`, `KXWODIMATCH` (last was Other) | **unverified** — no segment registered | `cricket_chase_probs` | No — 2-legged, but no sourced code feed verified |
| Boxing | Boxing | none in DB yet | **unverified** — no segment registered | `fight_probs` | No |
| Rugby | Premiership Rugby | `KXPREMMATCH` (was Other) | **unverified** — no segment registered | `rugby_probs` (margin + draw band) | No — 2-legged, segment/code feed unverified |

## What actually changed in behaviour

* **NHL is live in the research pipeline:** Tier-B standings/scoreboard
  ingest (`sports_data.ESPN_TIERB_LEAGUES`), club-code capture from the
  same hashed standings payload, goal-stat parsing (`goalsFor`/
  `goalsAgainst` aliases in `collectors.parse_espn_team_lines`), goal-
  margin sd / Pythagorean exponent (`estimators`), and the two-leg
  market slate (`market_slate.GAME_SERIES_LEAGUE`/`CODE_FEED_SPORT`).
  Tier-B provenance still fails the sports PROVENANCE hard gate, so no
  order path opens — same posture as the pre-existing Tier-B leagues.
* **Bug fix benefiting all leagues:** `market_slate.espn_teams_map` now
  unwraps the real ESPN teams payload nesting
  (`sports[].leagues[].teams[]`, verified live) instead of only the flat
  fixture shape — previously the teams-endpoint code path silently
  returned no codes for every league.
* **Categorisation:** `KXPGATOUR→Golf`, `KXPREMMATCH→Rugby`,
  `KXWODIMATCH→Cricket` in `series_categories`, plus exact-token
  heuristics (NHL/TENNIS/ATP/WTA/GOLF/PGA/UFC/MMA/BOXING/RUGBY/CRICKET)
  so future series in these families land categorised instead of Other.
  `Golf/MMA/Boxing/Rugby` join the geo-blocked (research-only) set in
  `category_gates`.
* **Collectors:** `SPORT_MAP` gains NHL, four soccer leagues, ATP, WTA,
  PGA, UFC keys (segments above). Scoring models for the individual /
  field / duel sports are research-grade pure functions with stated
  simplifications; they are **not** wired into order paths.

## Deliberately not wired (next steps, in order)

1. **3-way soccer slate** — needs a three-leg variant of
   `market_slate` (home/draw/away pricing + gates) fed by
   `soccer_probs` lambdas from Tier-B goals data. Until then soccer
   stays out of `ESPN_TIERB_LEAGUES` so the binary pipeline estimators
   cannot misprice draw mass.
2. **Sourced code feeds** for cricket T20/ODI and rugby (verify an ESPN
   or official feed shape from a live payload first — guessed segments
   404'd), then slate eligibility can be revisited for their 2-legged
   series.
3. **Boxing/MMA Kalshi series** — none exist in the demo DB yet; the
   category/token mapping and fight model are ready so a new series is
   categorised and priceable immediately, with ESPN UFC scoreboard
   records as the Tier-B ratings source.
4. **Calibration** — every new sd/exponent/draw prior here is a
   documented literature-style assumption flagged VERIFY; recalibrate
   from graded demo settlements before any research claim is promoted.

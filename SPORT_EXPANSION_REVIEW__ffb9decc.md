# Sport expansion review — NHL, soccer, tennis, golf, MMA, cricket, boxing, rugby
**Session:** `ffb9decc` · branch `arena/ffb9decc-savehumanity` (base `162f06e`)
**Scope honored:** canonical package only (`savehumanity/`, `tests/`, new docs).
No DB rows, reports, dashboard, or frozen session packs were touched; no
credentials were read or used (Kalshi key/key stay in repo secrets; this
sandbox has no egress to Kalshi/ESPN, so every live-feed claim below is
evidenced from the stored demo DB and marked VERIFY where it must be
confirmed by the next Actions cycle).

---

## 1. What the audit found (data/savehumanity.db @ 162f06e)

Coverage existed on paper but not in the signal path:

| Universe | Markets in DB | games rows | team_stats | Model/slate wiring before |
|---|---|---|---|---|
| NHL | 3,465 (KXNHLGAME: 30 rows / 15 events) | 0 | 0 | category only |
| Soccer | 2,357 (GAME series: UAEPL, ScottishPrem, Bundesliga, Serie A, La Liga — all 3-leg with `-TIE`) | 0 | 0 | category only |
| Tennis (ITF) | 218 (KXITFMATCH/W) | 0 | 0 | category only |
| Cricket | 70 (T20/ODI/W) | 0 | 0 | category only |
| Boxing | 8 (KXBOXING, categorized "Other") | 0 | 0 | none |
| Golf | 1 (KXPGATOUR outright) | 0 | 0 | none |
| MMA / Rugby | 0 series rows (Rugby: KXPREMMATCH 4 rows as "Other") | 0 | 0 | none |

Root causes: (a) the five league dicts (`SPORT_MAP`, `ESPN_TIERB_LEAGUES`,
`GAME_SERIES_LEAGUE`/`CODE_FEED_SPORT`, `LEAGUE_PREFIXES`/
`SPORTS_FULLGAME_SERIES`) had to be edited in lock-step and never were for
new leagues; (b) the global newest-first listing crowds out low-count
series (KXNHLGAME only 30 rows); (c) soccer's 3-way outcome set and
cricket/tennis/boxing's surname/time-embedded event tickers do not fit
the binary team-code slate without sport-specific handling; (d) settlement
treated a draw as an away win — a latent mis-settlement for any future
soccer/rugby trade.

## 2. Trade audit — correlating positions & no hedging (owner rule)

`python -m savehumanity.position_audit` (new, read-only) over the canonical
DB: **27 open trades · 3 hedged events · 2 duplicate positions · 0 unsent
orphans · 0 dangling markets · 0 missing signals.**

- **Every open trade does correlate locally** (signal + market + sent
  `kalshi_order_id`). No exchange-snapshot check was possible here (no
  credentials in sandbox); the live pipeline now merges
  `exits.reconcile_demo_orders` (read-only) into the audit each live cycle.
- **Hedged events found** — all created by the frozen
  `SH-9531E0EA-integrated-cycle-v1` pack placing both complementary legs,
  stacking on top of canonical SH-STRAT-005 positions:
  `KXNBAGAME-26DEC29CHIATL` (trades 31/32), frequently cited pair
  YES-ATL + NO-CHI; `…LACIND` (14 canonical YES-LAC + 29 YES-IND + 30 NO-LAC);
  `…MIADAL` (12 canonical YES-MIA + 18 NO-DAL + 19 YES-MIA).
- **Duplicates:** MIA YES ×2 (12/19), ORL YES ×2 (16/22).

**Remediation guidance (no new trades placed by this session):** do *not*
add offsetting legs to "fix" these — that is precisely the prohibited
hedge. Let the v3 exit ladder / verified settlement / Kalshi-resolution
planner resolve them, and retire the frozen `cycle__sh9531e0ea` pack from
any scheduled workflow (canonical paths cannot guard a pack that bypasses
them). Going forward the canonical order paths refuse a second leg:
`market_slate` already checked event-level; `pipeline._emit_signal` now
also consults `position_audit.ticker_has_open_event_position`, and every
cycle logs audit findings to the summary + limitations log (live mode).

## 3. Design: one registry, honest support levels

New `savehumanity/sport_leagues.py` is the single source of truth; all five
legacy dicts are now derived from it (legacy values byte-identical).
`savehumanity/sport_models.py` holds the pure per-sport models (returns
`None` on missing inputs, frozen VERIFY priors). Per requested sport:

| Sport | Kalshi series (evidence) | Support | Model | ESPN Tier-B |
|---|---|---|---|---|
| **NHL** | `KXNHLGAME` (DB-verified, 2-leg) | **slate** (007) | Normal goal-margin MC (sd 1.75 VERIFY) + winpct B | `hockey/nhl` wired |
| **Soccer** | `KXBUNDESLIGAGAME`, `KXSERIEAGAME`, `KXLALIGAGAME`, `KXSCOTTISHPREMGAME` (DB-verified 3-leg incl `-TIE`); `KXEPLGAME` pattern-evidenced **VERIFY** | **slate** (007) | Bivariate Poisson 1X2 + Dixon-Coles (rho −0.03) + shrunk W/D/L record B; max-outcome disagreement; ask-normalized market prior | `soccer eng.1/ger.1/ita.1/esp.1/sco.1` wired |
| **Tennis** | `KXITFMATCH/W` (verified) | research | Elo pair | none (surname codes; title-linker is the follow-up) |
| **Golf** | `KXPGATOUR` (verified outright) | research | field softmax | n/a — outrights never enter the 2/3-leg slate |
| **MMA** | *none evidenced* (searched series+title) | research (ready) | Elo pair | none — no ticker invented |
| **Cricket** | `KXT20MATCH/KXODIMATCH/KXWT20MATCH/KXWODIMATCH` (verified) | research | runs-margin Normal (T20 sd 25 / ODI 45 VERIFY) | none (event tickers embed start times + franchise codes the parser cannot split) |
| **Boxing** | `KXBOXING` (verified; was "Other") | research | Elo pair (draw-aware settlement math ready) | none (surname codes) |
| **Rugby** | `KXPREMMATCH` Premiership (verified; was "Other") | research | Normal margin (sd 14 VERIFY) recorded | none — ESPN rugby segment **not guessed** |

All research series are now fetched per-series and swept for resolutions
(`kalshi_markets.EXPANSION_RESEARCH_SERIES`), and categories exist for
Boxing/Golf/MMA/Rugby (`config` + token heuristics for unlisted future
series; geo-block list updated in `category_gates`).

Key correctness fixes bundled with the expansion:

1. **Draw-aware settlement** (`settlement._side_won`): in draw-capable
   leagues a draw settles NO on both `<Team> wins` legs and YES only on a
   dedicated `Draw` leg; ambiguous `side_team=None` returns *wait*. Legacy
   2-way behavior is unchanged (pinned by tests).
2. **Slate 3-leg support**: build/evaluate accept the registry's expected
   leg count (2 or 3), store the draw leg as `side_team='Draw'`, refuse
   wrong shapes (spurious/missing TIE) instead of guessing.
3. **Strategy routing**: legacy leagues keep frozen SH-STRAT-005-v2;
   expansion slate leagues emit under new **SH-STRAT-007** (spec in
   `strategies.default_strategies` + `strategies_prereg/…__ffb9decc_v1.json`),
   frozen before its first bet per repo rules.
4. **Collector hardening**: soccer/hockey standings stat candidates
   (goals for/against, matches/draws), totals-vs-per-game plausibility
   guard, and basketball shooting defaults no longer stamped on
   hockey/soccer lines.
5. **No-hedge guard on the sports path** + per-cycle position audit
   (section 2).

## 4. Files changed

New: `savehumanity/sport_leagues.py`, `savehumanity/sport_models.py`,
`savehumanity/position_audit.py`, `tests/test_sport_expansion__ffb9decc.py`
(22 tests), this review, `strategies_prereg/SH-STRAT-007-…__ffb9decc_v1.json`
(+ `.sha256`), regenerated `file_registry.json`.
Edited (canonical only): `collectors.py`, `sports_data.py`,
`market_slate.py`, `kalshi_markets.py`, `estimators.py`, `config.py`,
`category_gates.py`, `settlement.py`, `strategies.py`, `pipeline.py`.
Untouched: DB, `reports/`, `docs/`, workflows, all frozen packs, README
(shared-output rule — integration agent folds this doc in at merge).

## 5. Verification

- New tests: 22 passed (registry consistency, Poisson/Elo/cricket/golf
  math, draw settlement, ESPN soccer/NHL parsers + injected Tier-B fetch,
  NHL 2-leg & Bundesliga 3-leg slate emission under 007, wrong-shape
  refusals, position-audit hedge/duplicate/orphan/exchange cases).
- Affected-area subset (147 tests) green before and after.
- Full suite: see PR description (registry regenerated for new files).
- Live DB audit run read-only (section 2 numbers are its output).
- Not verifiable in this sandbox (no egress/credentials): `KXEPLGAME`
  existence, ESPN soccer/NHL standings stat-name shapes, live
  per-series fetch yields. Each is fail-soft by construction (zero rows /
  no lines / logged limitation), never a guessed trade.

## 6. Recommended next steps (in order)

1. **Actions verification cycle:** confirm `KXEPLGAME` in the live series
   list (zero-row fetch = delete the entry); confirm ESPN
   `soccer/*` + `hockey/nhl` standings payloads against the parser
   candidates; watch `espn_tierb` summary counts for the six new leagues.
2. **Retire the frozen integrated-cycle pack** from scheduling (source of
   the hedged pairs above); keep canonical paths as the only order paths.
3. **Research→slate promotions, one at a time**, each with a sourced
   ratings feed + title-based linker (titles carry full names for
   tennis/boxing) + a new frozen spec: boxing/MMA Elo (needs a sourced
   fighter-ratings feed), tennis (ATP/WTA rankings + surface Elo),
   cricket (per-competition ratings; extend `parse_event_ticker` for
   time-embedded formats), rugby (verify ESPN segment first).
4. **Re-fit priors from verified finals** as they accumulate (NHL sd/pyth,
   soccer lambdas/DC rho/base rates, cricket sd) via the existing
   calibration harness — priors here are flagged VERIFY, not fitted.
5. **Workflow consolidation** remains the pre-existing top follow-up
   (REPO_MAP): this session deliberately did not add a 89th workflow;
   new leagues ride the canonical live cycle's registry-derived lists.

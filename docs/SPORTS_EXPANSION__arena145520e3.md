# Sports expansion review — NHL, soccer, tennis, golf, MMA, cricket, boxing, rugby

Session `arena/145520e3-savehumanity`, 2026-12-30. Branch
`arena/145520e3-savehumanity` off `main@568d324`.

**Safety posture of this change:** code + tests only. No Kalshi orders were
placed, no positions were cancelled/sold/hedged, no credentials were read
or needed (demo keys live in GitHub Actions secrets by design), and the
committed databases were not written — the book audit below ran on a
`mode=ro` connection. Shared outputs (`data/*.db`, `reports/`, README) are
untouched for the integration agent, per `AGENT_COORDINATION.md`.
`file_registry.json` was regenerated (see Review notes).

## What the review found (before)

Coverage existed on paper but not in the signal path. The five original
leagues (NBA/NFL/NCAA-FB/MB/WB) were wired end-to-end; the expansion
sports were scattered across disconnected partial maps:

| Layer | Before |
|---|---|
| `config.series_categories` | Knew prefixes for NHL, soccer, ITF tennis, cricket — but nothing for golf, boxing, rugby; MMA/Serie-C fell to "Other" |
| `kalshi_markets.LEAGUE_PREFIXES` | 5 leagues only → new sports stored with `league=NULL` |
| `SPORTS_FULLGAME_SERIES` / resolution sweeps | 5 US series only → new sports depended on the crowded global listing (the exact crowding failure documented for KXNBAGAME) |
| ESPN `SPORT_MAP` / `ESPN_TIERB_LEAGUES` | 5 leagues only → no NHL/soccer ratings, finals, or club codes |
| `market_slate.GAME_SERIES_LEAGUE` | 5 leagues only; `estimators.MARGIN_SD` had no goal-scale entries (a naive NHL plug-in would have inherited the 12.0 basketball SD and squashed every probability to ~0.50) |

Stored-universe evidence (read-only audit of `data/savehumanity.db`,
2026-12-30): NHL 3,578 rows incl. `KXNHLGAME` 44 = 22 events × **2 legs**;
Soccer 2,368 rows, `*GAME` events verified **3 legs incl. TIE** (e.g.
`KXBUNDESLIGAGAME-27JAN13UNIPAD-{UNI,TIE,PAD}`), and **no `KXEPLGAME`
moneyline series exists** (EPL exposure is props/spreads/exact-score);
tennis `KXITFMATCH`+`KXITFWMATCH` 138 rows, 2 legs, player-fragment codes;
cricket T20/ODI/WT20 70 rows, 2 legs, variable-length glued codes;
boxing `KXBOXING` 8 rows = 4 fights × 2 legs; rugby `KXPREMMATCH` 4 rows =
2 matches × 2 legs (Premiership clubs; competition label flagged VERIFY);
golf `KXPGATOUR` 1 stored leg of an outright field; **MMA: zero rows**.

## What changed (canonical package only)

Single source of truth: **`savehumanity/sports_coverage.py`** — per-sport
registry (verified series, market structure, tier, ESPN key, evidence,
notes), the cross-agent position guard/audit, and pure research pricing
models. Everything else derives from it or was aligned to it:

- `kalshi_markets.py` — `LEAGUE_PREFIXES` extended (longest-prefix);
  `KXNHLGAME` joins `SPORTS_FULLGAME_SERIES`; all 28 verified expanded
  match series join the research ingest (`extra_series`) and the
  per-series **resolution** sweeps (`RESEARCH_RESOLUTION_SERIES`);
  NHL+EPL headline props join `SPORTS_PROP_SERIES`; a separate capped
  **Sports discovery** pass over Kalshi's own `/events` category finds
  live series (this is how MMA enters when Kalshi lists it — zero
  guessed tickers, its own cap so it cannot crowd out other research).
- `config.py` — categories for Golf/Boxing/Rugby/Serie-C soccer (titles
  verified); UFC/MMA + BOXING/GOLF/RUGBY token heuristics (MMA labelled
  "MMA" until a title-verified prefix wave exists).
- `collectors.py` — `SPORT_MAP` += NHL (`hockey/nhl`), EPL (`soccer/eng.1`);
  `parse_espn_team_lines` reads goal stat names (`goalsFor` etc.) and no
  longer attaches fabricated basketball shooting defaults to goal sports.
- `sports_data.py` — `ESPN_TIERB_LEAGUES` += NHL, EPL (Tier-B:
  `verified=0`, projections/calibration only, PROVENANCE still blocks
  orders/settlement — unchanged honesty rule).
- `estimators.py` — `MARGIN_SD`/`PYTH_EXPONENT` += NHL (2.9/2.37),
  EPL (1.9/1.9), **flagged VERIFY** — measure from stored finals next.
- `market_slate.py` — `KXNHLGAME → NHL` in `GAME_SERIES_LEAGUE` and
  `CODE_FEED_SPORT`, i.e. NHL becomes slate-eligible **under the existing
  hard gates only** (PROVENANCE incl. hashed sourced ratings, AGREEMENT,
  EDGE/EV, RISK_LIMITS). Soccer (3-way), tennis/cricket (no sourced
  ratings; fragment codes), golf (outright field), MMA/boxing/rugby
  (no sourced ratings/codes feed) stay **research-collect only** — the
  registry test asserts no research-tier series can leak into the slate.
- Research models in `sports_coverage` (no strategy emits from them):
  `soccer_match_probs` (independent-Poisson 3-way incl. draw mass),
  `tennis_match_win_prob` (point→game→set→match), `golf_outright_probs`
  (field softmax), `elo_win_prob` (fight head-to-head), `poisson_pmf`.

### Cross-agent position guard (the "do not hedge" instruction)

Other agents placing trades this session cannot see is now handled in
code, in **both** emit paths (`pipeline._emit_signal` previously deduped
only by its own `client_order_id`; `market_slate` had an event check):

- `sports_coverage.position_block_reason(conn, ticker, side)` refuses any
  NEW order on an event that already has **any** open trade — either leg,
  either side, any strategy/agent. One event = at most one open position.
  A follow-on order could only duplicate the held thesis (incl. its
  economic twin, e.g. YES-A + NO-B) or hedge/offset it; both are refused
  before order entry, via the existing RISK_LIMITS duplicate gate. The
  ticker-derived event fallback correlates trades whose market row was
  never event-linked by the placing path.
- `audit_open_positions(conn)` (read-only, wired into `_live_ingest`
  summary as `open_position_audit`) flags `duplicate_same_position`,
  `correlated_duplicate`, `hedge_or_offset`, and
  `multiple_open_unclassified` (non-2-leg events: direction never
  inferred). It **never** cancels, sells or hedges anything.

## Existing book audit at base commit (untouched — owner decision needed)

27 open trades / 21 events; 17 events clean. Four conflict clusters,
all pre-existing NBA trades placed by earlier cycles/agents — **none
modified by this session**; unwinding is a trading decision for the
owner/integration agent, not an automated hedge:

| Event | Trades | Finding |
|---|---|---|
| `KXNBAGAME-26DEC29LACIND` | 14 YES-LAC executed; 29 YES-IND resting; 30 NO-LAC resting | `hedge_or_offset` — 29+30 bet IND, opposite the executed LAC position |
| `KXNBAGAME-26DEC29MIADAL` | 12 YES-MIA executed; 19 YES-MIA resting; 18 NO-DAL resting | `duplicate_same_position` + `correlated_duplicate` (same MIA thesis ×3) |
| `KXNBAGAME-26DEC29CHIATL` | 31 YES-ATL resting; 32 NO-CHI resting | `correlated_duplicate` (ATL thesis ×2) |
| `KXNBAGAME-26DEC31ORLIND` | 16 + 22 both YES-ORL executed | `duplicate_same_position` ×2 |

Resting legs can fill at any time; review promptly. Note the guard above
prevents *new* orders from adding to any of these events.

## Verification

- New tests: `tests/test_sports_expansion__arena145520e3.py` (registry
  tiers/leak-proofing, league/category mapping, ESPN goal-stat parsing,
  per-series + Sports-discovery ingest with fakes, resolution sweeps,
  pure audit/block logic incl. 3-way non-inference, DB cross-agent guard,
  research-model invariants).
- Full suite + `ruff check savehumanity/` green (registry regenerated for
  the two file-currency tests).
- Live verification pending by sandbox design (no egress): next Actions
  cycle should confirm `espn_tierb` NHL/EPL `team_rows > 0` (goal stat
  names), `discovered_sports_series` contents, and NHL club-code capture.

## Recommended follow-ups (in order)

1. **Live-verify ESPN NHL/EPL payloads** from Actions egress; extend stat
   name lists only from real payloads. Measure NHL/EPL goal-margin SD,
   Pythagorean exponents and measured home advantage from stored finals;
   replace the flagged VERIFY parameters. (NHL slate currently uses the
   slate-wide neutral-venue HCA=0 assumption.)
2. **Owner review of the four audit clusters above**; decide unwind
   policy explicitly (auto-cancel is intentionally NOT implemented).
3. **Soccer 3-way strategy**: freeze a pre-registration for the Poisson
   model with 3-leg integrity gates (draw leg, complementary-link checks)
   before promoting any soccer series to the slate. Until then soccer
   binary projections carry the draw-mass caveat.
4. **Tennis/cricket ratings**: sourced player/team strength feed + a
   title-based linker for cricket's variable-length codes (split_codes
   cannot parse them unambiguously).
5. **MMA**: on first Sports-discovery hit, run a title-verification wave,
   promote exact series into the registry, and source fight ratings.
6. **Golf**: per-series outright ingest now collects the full field;
   needs a golfer-strength source + field-model pre-registration.
7. **Rugby**: verify competition label + whether a draw leg exists once
   more than 2 events are stored; verify standings stat names before any
   Tier-B mapping.
8. Pre-existing, untouched here: `market_slate.GAME_SERIES_LEAGUE` uses
   `KXNCAAGAME/KXNCAAWGAME` while ingest uses `KXNCAAMBGAME/KXNCAAWBGAME`
   — reconcile deliberately in its own change.
9. Watch hourly Actions duration after the expanded per-series sweeps
   land; tune `series_max_pages` if the cycle overruns.

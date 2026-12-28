# Session 2026-12-28 — arena/4b843912 (sh_4b843912) — Kalshi GitHub 4.0 max-execution

Branch `arena/4b843912-savehumanity` (from `ad88931`). DEMO ONLY throughout;
no real-money path touched, no credentials read or printed (sandbox has no
Kalshi env vars; `gh secret list` returns 403 for this token — known
limitation, unchanged). Sandbox egress reaches only github.com/pypi/npm
(verified: Kalshi/NBA/NWS/ESPN all fail TLS here), so live verification is
structural (mock-transport + fixture tests) plus the read-only auth-check
dispatch path documented below; claims are labeled accordingly.

## Headline results (all measured, none assumed)

| # | Finding | Evidence |
|---|---|---|
| 1 | **P0 dead-book mid bug in the money path.** `kalshi_markets` stored `yes_mid` as the mean of EMPTY books on 30,684/33,472 markets (bid0/ask0→$0.00 ×24,593; bid0/ask100→$0.50 ×6,091). Tick ingest was fixed 2026-12-25; market ingest + exits were not. Two resting trades (#7 CHA last $0.99, #8 MIL last $0.01) were evaluated at a fictitious $0.50. | DB audit + `category_audit` repair: 32,001 market mids + 31,053 tick mids recomputed; post-repair dead-book non-null mids = 0; all 1,471 live-book markets carry correct mids. |
| 2 | **Category store was 34% "Other"** (11,500/33,472) — mostly rows stamped before their prefix mappings existed. Title-evidenced additions: `KXUSD*` FX→Economics (520), `KXTEMP*`→Weather, Billboard song→Culture, `KXTRUEV`→Commodities. `KXQUICKSETTLE`→Culture was **considered and reverted** (prior session froze it as the "mystery series stays Other" case; frozen decisions win). | Backfill: 11,401 rows recategorized, **Other 11,500 → 171 (0.5%)**; Weather 120→687, Crypto→3,822. |
| 3 | **Gate tournament built and run** (432 configs × 193 stored signals, real 1-unit staking replay). Under today's emitting guards only **1/193** historical signals would bet — the guards (px≥$0.10, gap cap, decided refusal) correctly exclude 11 of 12 incident-era v1 bets. Drop-one ablation at emitting thresholds unlocks **0** extra bets for every gate: the binding constraint is joint, not any single gate. | `reports/STRATEGY_LEADERBOARD__sh4b843912.md`; emitting counterfactual n=1, stake $2.46. |
| 4 | **NCAA club codes could never fetch**: `CODE_FEED_SPORT` values `NCAAB`/`NCAAW` match no `SPORT_MAP` key (fixed to `NCAAMB`/`NCAWB`). NFL/NCAA team_stats held only seed rows (2/league). | Fixed + multi-league Tier-B ingest wired (below). |
| 5 | **Weather had zero live data**: only seed fakes (6 dup events). Live universe is international temps (Tokyo…São Paulo) + US hourly — NWS cannot cover it. | Title parser + Open-Meteo revisions wired; `_TEMP`/`BETWEEN`/hourly/rain shapes verified against stored titles. |
| 6 | **Nothing consumed Kalshi's own settlement results**: `market_resolutions` populated by ingest sweep, read by nobody; slate trades had no settlement path at all. | `resolution_settlement.py`: dry-run planner always on; apply behind `Config.settle_from_kalshi_resolutions=False` (owner policy, Issue #97 family). |

## Resting demo trades at corrected (usable) prices

| # | Ticker | Entry | Usable now | Source | MTM PnL $ |
|---|---|---:|---:|---|---:|
| 3 | PHXDAL-PHX | 0.36 | 0.420 | live_book_mid | +0.36 |
| 4 | MEMLAC-LAC | 0.25 | 0.235 | live_book_mid | −0.15 |
| 5 | CHAATL-CHA | 0.37 | 0.335 | live_book_mid | −0.21 |
| 6 | PHILAC-LAC | 0.29 | 0.185 | live_book_mid | −0.84 |
| 7 | CHAMIA-CHA | 0.35 | 0.99 | last_price_dead_book | **+4.48** |
| 8 | MILORL-MIL | 0.27 | 0.01 | last_price_dead_book | **−2.34** |
| 9 | OKCHOU-OKC | 0.29 | 0.305 | live_book_mid | +0.12 |
| 10 | CLEBOS-CLE | 0.21 | 0.225 | live_book_mid | +0.17 |

Resting MTM total **+$1.59** on $20.55 staked. Next live cycle (with this
branch's exits fix): #7 hits TAKE_PROFIT (0.99 ≥ $0.90), #8 hits HARD_STOP
(0.01 ≤ 50% of 0.27, adverse $0.26 ≥ $0.05 guard) — subject to the existing
resting-unfilled sell deferral. Realized ledger unchanged: settled 0, closed
2 (−$1.25, +$0.66 = −$0.59).

## Gate funnel (stored pass rates, n=193)

risk_limits 21.8% · edge_ev 30.6% · provenance 46.1% · liquidity 47.2% ·
agreement 67.4% · freshness 88.1% · sample_mc/concentration/luck_band/
injury_risk 100% (market-slate roster). Histogram: 5p×8, 6p×62, 7p×74,
8p×41, 9p×7, 10p×1. Top ELIGIBLE tournament configs (STABLE + n≥10) all
require px≥0.0 + no disagreement cap — i.e. they readmit incident-era
signals; their model-implied ROI is circular by construction and MUST NOT
be read as edge (settled_n=0). MTM ROI on the top config is +24.0% (n=10) —
a hypothesis for the settlement bridge to judge, not a result.

## What was implemented

1. **Dead-book fix (P0)**: `price_tracker.usable_yes_price` single rule;
   `kalshi_markets` live-only mids; exits/pipeline×2/weather.price_at/
   dashboard sparkline all consume it; exit ledger records `price_source`.
2. **`category_audit.py`**: idempotent category backfill + mid repair (ran
   on the durable DB; counts above). Wired into canonical v4 workflow.
3. **`gate_tournament.py`**: 432-config sweep (k=5..10 × hard variants ×
   EV floors × disagreement caps × price floors) + drop-one ablation
   (hard gates never droppable) + walk-forward STABLE flag + eligible tier
   (n≥10) + realized ledger section. Permanent artifacts:
   `reports/STRATEGY_LEADERBOARD__sh4b843912.md`,
   `data/strategy_leaderboard__sh4b843912.json`.
4. **Estimator C** (`estimator_c_winpct_logit`): Pythagorean win%-logit,
   HCA pinned to measured home-win rate (equal teams ⇒ exactly 0.59 at the
   prior). Logged per simulation (`simulations.estimator_c_home_win`, DB
   migration included) with three-way disagreement in notes. Emitting
   A/B logic **unchanged**. `simulation.calibration_report` added
   (reliability bins/Brier/log-loss/ECE; n=0 returns nulls honestly).
5. **Multi-league Tier-B ingest**: `fetch_espn_league_tierb` (standings
   team_stats + scoreboard games, verified=0 always) for NBA/NFL/NCAAF/
   NCAAMB/NCAWB wired into `_live_ingest`, plus
   `link_espn_finals_to_slate_games` (exact date + both names; slate rows
   get Tier-B finals, verified stays 0). In-progress ESPN events skipped.
6. **Resolution settlement**: planner/applier with `was_order_sent` guard,
   NO-side flip, labeled `kalshi_demo_resolution` source; pipeline reports
   dry-run plan every cycle; apply requires the owner flag.
7. **Live weather**: `parse_weather_title` (4 observed shapes),
   `CITY_COORDS` (10 intl + 5 US), Open-Meteo forecast revisions with
   provenance envelope, `refresh_live_weather` wired into live ingest.
   Between-range contracts: threshold=lo stored; range settlement NOT
   implemented (documented, deliberate).
8. **Canonical v4 workflow** `.github/workflows/savehumanity-v4-cycle__sh4b843912.yml`:
   auth-check first (read-only), */15 collect, daily live + repairs +
   tournament + full tests + commit-back w/ rebase-retry; secrets via
   `KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY` env. Does not delete the other 78
   workflows (consolidation is an owner action; flagged since Issue #71).
9. **Reports/dashboard regenerated** from the repaired DB; snapshot
   rotation pruned files restored to keep this branch append-only.

## Tests

Baseline 1,331 passed → **20 new tests** (`test_gate_tournament_deadbook__sh4b843912.py` ×10,
`test_multileague_resolution_weather__sh4b843912.py` ×10) covering every
fix above incl. exits-at-true-price (#7 TAKE_PROFIT / #8 HARD_STOP
reproduction) and resolution dry-run/apply/idempotency. Two harness
self-inflicted wounds found+fixed during development (placeholder-count
regex hitting the signals insert; `rowid` alias on IPK tables) — both
caught by the suite, both now covered by passing tests. One frozen-behavior
conflict resolved in favor of the prior session (KXQUICKSETTLE stays Other).

## Directive compliance map

- Data collection (5 sports + all Kalshi categories): wired Tier-B for all
  5 leagues; categories 99.5% classified. **Blocked here**: sandbox egress
  (Actions-only live proof; auth-check dispatch path in v4 workflow).
- Player/team stats, injuries, prices, settlement results: injuries =
  official PDF path (unchanged); player stats official-NBA only (Tier-B
  player logs are the next build — ESPN summary parser exists, unwired).
- Multiple independent models: A/B + new C (logged) + market blend;
  disagreement triad published in sim notes.
- ≤10 gates, gate-count tournament, ROI ranking, permanent leaderboard:
  done (this report + leaderboard artifacts; realized ROI honestly n=0 settled).
- 1-unit confidence staking: unchanged governing rule; tournament replays
  the REAL ladder for every config.
- Demo-only Kalshi REST/WS, auth-first, idempotent orders, full trade log:
  unchanged core + resolution planner; exits now price correctly.
- Freeze/audit/Suggestions/Limitations/Project board/Supreme links:
  updated this session (see root SESSION_LOG__sh4b843912.md).
- GitHub Projects API: `gh` in sandbox has no `project` command — board
  remains PROJECT_BOARD.md (documented limitation, pre-existing).

## Flagged for review (owner decisions, none blocking research)

1. **Tier-B settlement policy** (Issue #97 family): enable
   `settle_from_kalshi_resolutions`? Slate trades cannot settle any other
   way; the planner is ready and dry-run-logged every live cycle.
2. **Workflow consolidation**: 79 files; v4 is the proposed single
   canonical. Deleting the rest is an owner action (parallel sessions
   still reference theirs).
3. **Estimator C slope** (3.0) + fatigue/MOV constants + city coords:
   VERIFY flags in code/LIMITATIONS; calibration harness will judge.
4. **WA geo-block**: limitations_log shows Kalshi demo 403
   `Trading_is_not_currently_allowed_in_Washington` on sports orders from
   the demo account's region — live cycles must run from a non-WA egress
   (Actions runners are unaffected; local WA runs will 403 by design).
5. **stats.nba.com unreachable from Actions** (timeouts logged): official
   NBA provenance still red; Tier-B ESPN now carries projections for all
   five leagues meanwhile.

## Next highest-value actions (ordered)

1. Dispatch v4 `auth-check` from Actions (secrets live) → then one daily
   `live` cycle to land Tier-B rows + weather revisions + slate-final links.
2. Owner decision on resolution settlement flag (item 1 above).
3. Tier-B player logs (ESPN summary → player_game_stats, verified=0) to
   light up props/parlays research in all leagues.
4. As settled_n grows: re-rank tournament on REALIZED ROI; fit estimator-C
   slope + fatigue coefficients on verified finals only.

# SESSION_2026-12-28__shc90b98dd__SIM_COVERAGE — Simulation-coverage + live-slate opportunity audit

**Session:** sh_c90b98dd (branch `arena/c90b98dd-savehumanity`, session arena/c90b98dd-savehumanity)
**Date/UTC:** 2026-12-28T06:59:54Z  ·  **Scope:** read-only DB, session-scoped files, no orders placed

## Baseline
- Full suite on this commit: **1331 passed, 1 skipped, 3 xfailed, 4 xpassed** (37.4 s, pytest 9.2.0).
- DB census: games 30, simulations 52 (4 games × 13 identical rows), signals 193 (12 BET / 181 REJECT),
  trades 10 (2 closed, 8 resting, 0 settled), ledger 704 entries, markets 33,472, price_ticks 36,181.
- Kalshi secrets: **ABSENT** in this sandbox (`KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY` unset; prior sessions confirm
  `gh secret list` is 403). Egress to `external-api.demo.kalshi.co` / `cdn.nba.com`: **blocked** (TLS EOF).
  Every number below comes from the persisted DB + the isolated in-process estimator; no live fetch.

## Finding 1 — simulations table is NOT idempotent (gap, not error)
- 52 sim rows = **4 unique games × 13 identical inserts** (max duplication factor 13x).
- Distinct values per game: {"SEED-NBA-20261226-AUR-EMP": 1, "SEED-NBA-20261227-HAR-LAK": 1, "SEED-NCAA-20261228-GLK-PAC": 1, "SEED-NFL-20261227-MTN-SUM": 1} — every row in a game is identical (same MC seed), confirming accumulation is pure re-insert.
- Root cause: `savehumanity/pipeline.py::_process_game` runs `INSERT INTO simulations ...` on every run; no dedupe/idempotency.
- Fresh isolated seed run **verified bitwise-identical** (max |Δ| vs live rows: 0.00e+00).
- Impact: raw COUNT(*) over `simulations` overstates game coverage ~13x; any power stat computed off it is wrong.
- Same defect as #188's DB-side mechanism (dashboard already display-deduped in #188; the DB row remains).

### Finding 1b — seed-market duplication detail
| Game | rows | distinct values | league |
|---|---|---|---|
| SEED-NBA-20261226-AUR-EMP | 13 | 1 | NBA |
| SEED-NBA-20261227-HAR-LAK | 13 | 1 | NBA |
| SEED-NCAA-20261228-GLK-PAC | 13 | 1 | NCAA Men's Basketball |
| SEED-NFL-20261227-MTN-SUM | 13 | 1 | NFL |

## Finding 2 — live slate games have ZERO persisted simulations
- 24 slate games (`MK-*`) carry markets: **0 rows in `simulations`**.
- 4 seed games with markets: 13 identical rows each (52 total); 2 seed fixture games carry 0 markets.
- The slate path (`market_slate.emit_signal`) computes the full-game margin in-memory on every cycle
  (10–25 of 30 games are live) and never persists these rows, so the 'simulations' surface is
  dashboard/feed-visible only for the synthetic fixture set. This is why the full-game
  hypothesis ('full-game simulations identify live opportunities') remains only-seed evidence.

## Finding 3 — market→game linkage is sparse (10.05%)
- 33,472 markets; 3,364 (10.05%) linked to a game; 30 NBA games linked, **0 NFL / 0 NCAA-MB / 0 NCAA-FB / 0 NCAA-WB** games have linked markets.
- The 12,908 markets with no league tag (category='Other') are never slate-eligible.
- Only 30 games exist at all; 2 of them carry no markets (both are unlinked seed fixtures).

## Finding 4 — live-slate opportunity scan (report-only, no orders placed)
- Scanned 24 slate games; **20 legs scored**, 14 skipped
  (12 past-date, 2 decided-on-book).
- **7 legs** with positive EV, of which **4** pass the 1-unit tier gate (units>0),
  before any gate evaluation — the would-be verdicts below (estimator A vs B, blend, EV, tier) are NOT order-ready.

### Top slate legs by EV (would-be sizing, no gates)
| Ticker | Team | Ask | p_A | p_B | p_final | EV/contract | Tier | Units |
|---|---|---|---|---|---|---|---|---|
| KXNBAGAME-26DEC29LACIND-LAC | LA Clippers | 0.27 | 0.647 | 0.634 | 0.440 | +0.157 | High | 1.00 |
| KXNBAGAME-26DEC28CLEBOS-CLE | Cleveland Cavaliers | 0.23 | 0.441 | 0.477 | 0.340 | +0.097 | Medium | 0.50 |
| KXNBAGAME-26DEC29MIADAL-MIA | Miami Heat | 0.47 | 0.628 | 0.599 | 0.532 | +0.044 | Medium | 0.50 |
| KXNBAGAME-26DEC29PHISAC-SAC | Sacramento Kings | 0.24 | 0.340 | 0.366 | 0.292 | +0.039 | Medium | 0.50 |
| KXNBAGAME-26DEC28MINDEN-MIN | Minnesota Timberwolves | 0.37 | 0.469 | 0.471 | 0.410 | +0.024 | Medium | 0.00 |
| KXNBAGAME-26DEC29CHIATL-CHI | Chicago Bulls | 0.34 | 0.375 | 0.413 | 0.357 | +0.001 | Low | 0.00 |
| KXNBAGAME-26DEC29MILOKC-MIL | Milwaukee Bucks | 0.23 | 0.237 | 0.314 | 0.243 | +0.000 | Low | 0.00 |
| KXNBAGAME-26DEC29BKNPOR-BKN | Brooklyn Nets | 0.32 | 0.342 | 0.372 | 0.334 | -0.002 | None | 0.00 |
| KXNBAGAME-26DEC29ORLCHA-ORL | Orlando Magic | 0.43 | 0.431 | 0.506 | 0.434 | -0.013 | None | 0.00 |
| KXNBAGAME-26DEC29HOULAL-HOU | Houston Rockets | 0.53 | 0.557 | 0.494 | 0.518 | -0.030 | None | 0.00 |

### All scored slate legs
| Game | Ticker | Team | Ask | p_A | p_B | Disag | Edge | EV | Tier | Units |
|---|---|---|---|---|---|---|---|---|---|---|
| MK-KXNBAGAME-26DEC28CLEBOS | KXNBAGAME-26DEC28CLEBOS-BOS | Boston Celtics | 0.78 | 0.559 | 0.523 | 0.035 | -0.124 | -0.137 | None | 0.00 |
| MK-KXNBAGAME-26DEC28CLEBOS | KXNBAGAME-26DEC28CLEBOS-CLE | Cleveland Cavaliers | 0.23 | 0.441 | 0.477 | 0.035 | +0.110 | +0.097 | Medium | 0.50 |
| MK-KXNBAGAME-26DEC28MINDEN | KXNBAGAME-26DEC28MINDEN-DEN | Denver Nuggets | 0.65 | 0.529 | 0.529 | 0.000 | -0.071 | -0.086 | None | 0.00 |
| MK-KXNBAGAME-26DEC28MINDEN | KXNBAGAME-26DEC28MINDEN-MIN | Minnesota Timberwolves | 0.37 | 0.469 | 0.471 | 0.002 | +0.040 | +0.024 | Medium | 0.00 |
| MK-KXNBAGAME-26DEC29BKNPOR | KXNBAGAME-26DEC29BKNPOR-BKN | Brooklyn Nets | 0.32 | 0.342 | 0.372 | 0.030 | +0.014 | -0.002 | None | 0.00 |
| MK-KXNBAGAME-26DEC29BKNPOR | KXNBAGAME-26DEC29BKNPOR-POR | Portland Trail Blazers | 0.69 | 0.656 | 0.628 | 0.028 | -0.029 | -0.044 | None | 0.00 |
| MK-KXNBAGAME-26DEC29CHIATL | KXNBAGAME-26DEC29CHIATL-ATL | Atlanta Hawks | 0.68 | 0.624 | 0.587 | 0.037 | -0.047 | -0.062 | None | 0.00 |
| MK-KXNBAGAME-26DEC29CHIATL | KXNBAGAME-26DEC29CHIATL-CHI | Chicago Bulls | 0.34 | 0.375 | 0.413 | 0.038 | +0.017 | +0.001 | Low | 0.00 |
| MK-KXNBAGAME-26DEC29HOULAL | KXNBAGAME-26DEC29HOULAL-HOU | Houston Rockets | 0.53 | 0.557 | 0.494 | 0.063 | -0.012 | -0.030 | None | 0.00 |
| MK-KXNBAGAME-26DEC29HOULAL | KXNBAGAME-26DEC29HOULAL-LAL | Los Angeles Lakers | 0.49 | 0.443 | 0.506 | 0.063 | -0.018 | -0.035 | None | 0.00 |
| MK-KXNBAGAME-26DEC29LACIND | KXNBAGAME-26DEC29LACIND-IND | Indiana Pacers | 0.76 | 0.352 | 0.366 | 0.014 | -0.215 | -0.228 | None | 0.00 |
| MK-KXNBAGAME-26DEC29LACIND | KXNBAGAME-26DEC29LACIND-LAC | LA Clippers | 0.27 | 0.647 | 0.634 | 0.014 | +0.170 | +0.157 | High | 1.00 |
| MK-KXNBAGAME-26DEC29MIADAL | KXNBAGAME-26DEC29MIADAL-DAL | Dallas Mavericks | 0.55 | 0.372 | 0.401 | 0.029 | -0.092 | -0.109 | None | 0.00 |
| MK-KXNBAGAME-26DEC29MIADAL | KXNBAGAME-26DEC29MIADAL-MIA | Miami Heat | 0.47 | 0.628 | 0.599 | 0.029 | +0.062 | +0.044 | Medium | 0.50 |
| MK-KXNBAGAME-26DEC29MILOKC | KXNBAGAME-26DEC29MILOKC-MIL | Milwaukee Bucks | 0.23 | 0.237 | 0.314 | 0.077 | +0.013 | +0.000 | Low | 0.00 |
| MK-KXNBAGAME-26DEC29MILOKC | KXNBAGAME-26DEC29MILOKC-OKC | Oklahoma City Thunder | 0.79 | 0.763 | 0.686 | 0.077 | -0.043 | -0.054 | None | 0.00 |
| MK-KXNBAGAME-26DEC29ORLCHA | KXNBAGAME-26DEC29ORLCHA-CHA | Charlotte Hornets | 0.60 | 0.568 | 0.494 | 0.074 | -0.049 | -0.066 | None | 0.00 |
| MK-KXNBAGAME-26DEC29ORLCHA | KXNBAGAME-26DEC29ORLCHA-ORL | Orlando Magic | 0.43 | 0.431 | 0.506 | 0.075 | +0.004 | -0.013 | None | 0.00 |
| MK-KXNBAGAME-26DEC29PHISAC | KXNBAGAME-26DEC29PHISAC-PHI | Philadelphia 76ers | 0.77 | 0.658 | 0.634 | 0.024 | -0.067 | -0.080 | None | 0.00 |
| MK-KXNBAGAME-26DEC29PHISAC | KXNBAGAME-26DEC29PHISAC-SAC | Sacramento Kings | 0.24 | 0.340 | 0.366 | 0.026 | +0.052 | +0.039 | Medium | 0.50 |

### Skipped slate legs (report-only)
| Game | Ticker | Reason |
|---|---|---|
| MK-KXNBAGAME-26DEC25PHILAL | — | event date already past |
| MK-KXNBAGAME-26DEC25OKCMIN | — | KXNBAGAME-26DEC25OKCMIN-MIN yes_bid 0.99 >= 0.95 (decided on the book) |
| MK-KXNBAGAME-26DEC26PHXDAL | — | event date already past |
| MK-KXNBAGAME-26DEC26MEMLAC | — | event date already past |
| MK-KXNBAGAME-26DEC26CHAATL | — | event date already past |
| MK-KXNBAGAME-26DEC26TORORL | — | event date already past |
| MK-KXNBAGAME-26DEC26DETCHI | — | event date already past |
| MK-KXNBAGAME-26DEC27INDDEN | — | event date already past |
| MK-KXNBAGAME-26DEC27PORDET | — | KXNBAGAME-26DEC27PORDET-POR yes_ask 0.03 <= 0.05 (decided on the book) |
| MK-KXNBAGAME-26DEC27MEMLAL | — | event date already past |
| MK-KXNBAGAME-26DEC27PHILAC | — | event date already past |
| MK-KXNBAGAME-26DEC27CHAMIA | — | event date already past |
| MK-KXNBAGAME-26DEC27MILORL | — | event date already past |
| MK-KXNBAGAME-26DEC27OKCHOU | — | event date already past |

## Finding 5 — ledger integrity
- Hash chain: **intact** (704 entries, reason: —).
- Kinds: {"preregistration": 350, "pick": 193, "parlay_candidate": 39, "collect_run": 35, "cycle_evaluation": 32, "auth_check": 23, "pipeline_run": 13, "demo_order": 10, "exit_evaluation": 7, "exit": 2}. 704 entries, 350 preregistrations, 193 picks, 10 demo orders, 2 exits.

## Finding 6 — suggestions table is stale (13 identical items, all proposed)
- 13/13 identical titles (1 distinct): "Collect more out-of-sample games before tuning thresholds"
  status=proposed; no experiment_result recorded. This is the one permanent out-of-sample
  reminder, but it is not actioned; see SUGGESTIONS & IMPROVEMENTS below.

## Finding 7 — full-game hypothesis: evidence status
- Supported (seed): fresh isolated seed run reproduces live sims bitwise; slate sims use the same seeded path.
- NOT supported (live): zero persisted live sims; 12 BETs are slate-path bets whose simulated values
  are never stored. Before claiming 'full-game simulations identify opportunities' for any live event,
  slate sims must be persisted, settled, and compared to realized outcomes.

## SUGGESTIONS & IMPROVEMENTS
1. **Idempotent simulations insert** (pipeline.py): INSERT OR REPLACE per unique game_id + a config flag for
   'persist slate sims' — this is the single highest-value DB-side fix; it is a canonical-code change, so it is
   logged on issue #277 and NOT applied here.
2. **Persist slate sims**: replicate the sports-profile INSERT for slate legs (or store into a linked table) so
   that (a) sim-vs-outcome comparison becomes measurable, (b) the dashboard can show live coverage, (c) the
   25 live games get scored by the same machinery.
3. **Link more markets**: 30,108 unlinked markets are mostly 'Other' (category across NBA-NFL-NCAA); the 10%
   linkage rate hides real live volume. Re-run slate/linker pass against live batch ingestions.
4. **Clear the 13 identical suggestions** (quarantine or close as superseded) and add a single, evidenced
   suggestion backed by this audit.
5. **Ledger verify in scheduled Cycle**: keep the check running — chain intact. No change.
6. **Re-run this audit weekly** once live games settle; the 12 resting BETs must be tracked to resolution.

## Flagged for review
- #277 — simulations-not-idempotent + slate sims not persisted (canonical fix).
- #188 — dashboard dedup done; DB-side fix remains (dashboard-side dedup is correct, cosmetic-only).
- #273 — weekly research review suggestion: tighten 'estimator_agreement' fails 11x — correlation with
  slate disagreement > 0.03 tier gate unverified; do not tighten without out-of-sample evidence.
- Kalshi secrets absent in this sandbox; live demo trading remains Actions-only (owner #20/#168).

## Verification performed this session
- Isolated seed run in temp dir (mode=seed, fresh DB, artifact_root=temp) — seed_repro per-game deltas in payload.
- `coverage_audit`, `market_linkage`, `slate_opportunity_scan`, `ledger_integrity`, `suggestions_census`
  executed against the LIVE DB read-only.
- `gh issue list`/`view` for coordination check (#276 claim, #277 defect).
- Commands: `python3 -m pytest -q` (baseline), `scripts/sim_coverage__shc90b98dd.py` (this report).

## Method notes / limitations
- EV sign: `ev_per_contract(p, ask, fee_rate)` is p*(1-ask) - (1-p)*ask... no:
  `ev = p * (1/ask - 1) - fee` computed by `savehumanity.staking.ev_per_contract`.
- Slate EV numbers are would-be *pre-gate* sizing; no signal was emitted or ordered.
- The 2 decided-on-book legs were skipped by the gate, mirroring evaluate_market_slate.
- MC seed fixed across legs (20261225) — correlations across slate legs possible, by code design; no new draws.

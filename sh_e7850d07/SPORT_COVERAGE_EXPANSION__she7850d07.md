# 8-sport coverage expansion + trades↔positions audit — session e7850d07 (Issue #397)

Base: `main` @ `568d324` (newer than the `162f06e` bases of parallel claims
#376/#386/#387/#388). Evidence date: 2026-12-30. Tracked DB opened
`mode=ro` only; sha256 `82bd6e7099ef21e066d29b6de9823f66f6869a71b9b0afe1944b433c16818275`
identical before and after every audit run. **No order was placed, cancelled,
or hedged by this session; no credential was read or used; no DB row was
written.** Full machine audit: `sport_coverage_audit__she7850d07.json`
(same directory), reproducible via
`python3 -m savehumanity.sport_coverage_e7850d07 --db data/savehumanity.db`.

## What the tracked DB actually evidences (fresh count, @568d324)

| Sport | Stored markets | Evidenced Kalshi series | Resolutions (`market_resolutions`) | Stored games |
|---|---|---|---|---|
| NHL | 3,578 (category) | `KXNHLGAME` 44 rows + `KXNHL*` props family | 35 by category, **0 by `KXNHLGAME`** (never swept) | 0 |
| Soccer | 2,368 (category) + 60 still-`Other` `*GAME` rows | 13 `*GAME` series (see registry) | 0 (never swept) | 0 |
| Tennis | 218 | `KXITFMATCH`, `KXITFWMATCH`, `KXSIXKINGSMATCH` (2, still `Other`) | 0 | 0 |
| Golf | 0 by category; 1 `Other` row | `KXPGATOUR` ("Masters Tournament: Brooks Koepka wins") | 0 | 0 |
| MMA | 0 | **none evidenced** (substring hits are MVE combos / "Ammar"-type false positives) | 0 | 0 |
| Cricket | 70 | `KXT20MATCH`, `KXODIMATCH`, `KXWT20MATCH`, `KXWODIMATCH` (2, still `Other`) | 0 | 0 |
| Boxing | 0 by category; 8 `Other` rows | `KXBOXING` (4 two-leg events, titles verified) | 0 | 0 |
| Rugby | 0 by category; 4 `Other` rows | `KXPREMMATCH` (Premiership Rugby winners, titles verified) | 0 | 0 |
| NCAA Hockey *(adjacent finding)* | 16 `Other` rows | `KXNCAAHGAME` (Michigan State / Lindenwood / Wisconsin titles) | 0 | 0 |

Structure is title/leg-evidenced, not assumed: soccer `*GAME` events carry
**three legs including `-TIE`** ("Tie is the result", e.g.
`KXSERIECGAME-27JAN03ACCUNI-{ACC,UNI,TIE}`); NHL `KXNHLGAME` events carry
exactly two club legs and cannot draw (OT decides); golf is a field-winner
contract; boxing/cricket/rugby match-winner contracts can draw/tie, so
`NO-A` is **not** treated as `YES-B` anywhere in this work (defect #389).

## Trades ↔ positions correlation (other agents' trades included)

32 trades stored (27 open). Every trade has a signal row (0 orphans) and a
market row, **but 12 trades hang off REJECT signals and 7 flip the signal's
side** — all from the legacy integrated cycle `SH-9531E0EA-integrated-cycle-v1`,
which re-gated stored signals with hardcoded `duplicate_open_order=False`,
`event_integrity=(True, …)`, `exposure=0.0`, and derived its own side from
`model_prob`, flipping stored YES signals with prob < 0.5 into NO buys.
Multi-open events found (open trades only):

| Event | Structure | Classification | Trades |
|---|---|---|---|
| `KXNBAGAME-26DEC29LACIND` | binary no-draw | **OPPOSITE_DIRECTION_REVIEW_ONLY** | 14 (YES-LAC executed) vs 29 (YES-IND resting) + 30 (NO-LAC resting ≡ YES-IND) |
| `KXNBAGAME-26DEC29MIADAL` | binary no-draw | DUPLICATE_SAME_DIRECTION | 12 executed + 18 + 19 resting (all MIA direction) |
| `KXNBAGAME-26DEC31ORLIND` | binary no-draw | DUPLICATE_SAME_DIRECTION | 16 + 22 executed (both YES-ORL) |
| `KXNBAGAME-26DEC29CHIATL` | binary no-draw | DUPLICATE_SAME_DIRECTION | 31 (YES-ATL) + 32 (NO-CHI ≡ YES-ATL), both REJECT-linked |

Disposition: **flagged for the owner only.** This session emitted no hedge,
offset, or cancel for any of them (hedge_orders_emitted = 0 by construction).
Recommended owner action remains #389's: authenticated read-only
fills/positions/orders reconciliation, then a human decision on the resting
legacy orders — agents must not "fix" exposure by adding opposite orders.

## Changes made (this branch)

New, isolated (no collision with parallel lanes #376/#377/#386/#387/#388):
- `savehumanity/sport_coverage_e7850d07.py` — 8-sport (+NCAA Hockey) registry,
  pure analytic models returning `None` on missing/invalid inputs (soccer
  Poisson 3-way + Dixon–Coles tau, NHL Poisson + OT split, tennis
  point→game→set→match, golf field softmax, MMA/boxing rating-logistic with
  draw mass, cricket/rugby Normal-margin 3-way), structure-aware event
  classification/direction normalisation, fail-closed `candidate_conflict`,
  read-only coverage + trades↔positions audits, CLI.
- `tests/test_sport_coverage_e7850d07.py` (15 tests, incl. legacy-cycle
  regression: REJECT signal ⇒ 0 orders; BET signal ⇒ exactly 1 order,
  idempotent across re-runs).
- This evidence pack + `SESSION_LOG__she7850d07.md`.

Minimal safety/registry hunks on canonical files (integrator: keep ONE copy
where #377/#388 overlap):
- `pipeline.py` — `_emit_signal` duplicate check now also fires on any open
  position in the same event (mirrors `market_slate` precedent + #377).
- `cycle__sh9531e0ea.py` — BET-only candidates, stored-side enforced (never
  flip; mismatch fails EVENT_INTEGRITY), honest duplicate (client_order_id
  **or** same-event open position), computed binary-no-draw event integrity,
  real open-exposure fraction. Direct fix for open defect #389.
- `config.py` — sixth-wave series categories (titles verified above) + exact
  sports token heuristics (guards pinned: `KXGOLD`→Commodities,
  `KXQUICKSETTLE`→Other frozen, `KXLOWE`→Companies).
- `collectors.py` — `SPORT_MAP` += NHL/EPL/MLS (Tier-B fetchers callable;
  **not** wired into the `ESPN_TIERB_LEAGUES` live loop until parsers are
  verified on captured payloads — sandbox egress cannot reach ESPN);
  goals stat names accepted; basketball shooting defaults no longer stamped
  on non-basketball sports.
- `estimators.py` — VERIFY-flagged `MARGIN_SD`/`PYTH_EXPONENT` priors for
  NHL/Soccer/Rugby/Cricket.
- `kalshi_markets.py` — `LEAGUE_PREFIXES` += evidenced sports;
  `EXPANDED_SPORTS_RESOLUTION_SERIES` (24 evidenced series) added to the
  default resolution sweep. Frozen `SPORTS_FULLGAME_SERIES` /
  `GAME_SERIES_LEAGUE` untouched — the binary slate must never ingest
  three-way soccer events.
- `category_gates.py` — `GEO_BLOCKED_CATEGORIES` += Golf/Boxing/MMA/Rugby/
  NCAA Hockey (fail-closed research-only, consistent with NHL/Soccer/
  Tennis/Cricket already blocked).
- `config/hf44041e6763__universes.json` — universe declarations += 8 sports
  (+ NCAA Hockey), each pointing at the registry.

## Verification performed

- New tests: 15/15 pass. Adjacent suites (cycle, gates, staking, kalshi
  markets, pipeline, estimators/simulation, multileague resolution,
  league coverage, category probe/strategy/expansion, scoreboard/official
  ingest, no-secrets/scope/security hygiene, demo-safety, order-safety,
  resolution ingest, open-position statuses, league identity): pass.
- Full suite: **pass except 2 registry-currency tests**
  (`test_file_registry_parses_is_relative_and_current`,
  `test_registry_current_except_volatile_run_outputs`) whose diffs are
  exactly this session's edited files. `file_registry.json` is a shared
  integration-owned output (AGENT_COORDINATION rule 3) — regeneration is
  left to the integrator to avoid colliding with the parallel lanes.
- `ruff check savehumanity/` (CI scope): clean. `py_compile`: clean.
- Audit CLI run twice against the tracked DB: identical output, DB sha256
  unchanged (`82bd6e70…`), `hedge_orders_emitted=0 orders_placed=0`.

## Recommended next steps (owner/integrator)

1. Reconcile the 11 open legacy-cycle trades against the exchange read-only
   (fills/positions/orders), then decide disposition of the resting
   REJECT-linked orders — do not auto-cancel or hedge from agents (#389).
2. Merge ONE each of the overlapping guard hunks (#377 pipeline guard,
   #388 cycle fix, this PR's equivalents) and regenerate `file_registry.json`.
3. Verify ESPN NHL/soccer parsers against captured Actions payloads before
   adding any league to `ESPN_TIERB_LEAGUES`; tennis/golf/MMA/boxing/
   cricket/rugby need purpose-built parsers (individual/field shapes).
4. Pre-register emitting strategies per sport (e.g. SH-STRAT-007+) *before*
   any new-sport order path is enabled; until then the registry/models/audit
   here are research-only and the frozen slate universe is unchanged.
5. Watch the first default resolution sweeps for the 24 expanded series —
   soccer/tennis/cricket resolutions should move off zero, confirming the
   anti-crowding fix live.

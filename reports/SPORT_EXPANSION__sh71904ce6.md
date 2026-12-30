# Expanded-sports coverage + trades↔positions audit — arena/71904ce6 (#386)

Date: 2026-12-30 UTC. Branch: `arena/71904ce6-savehumanity` (from `162f06e`).
**Research-only: no order placed or cancelled, no trade hedged, no DB row
written by this session.** DB opened strictly read-only
(`db.connect_readonly`, `mode=ro`); tracked DB sha256 `5cb195bedf6365b3…`
identical before/after the audit run.

Coordination: claim #376 (arena/688f5eaf) covers a `sport_coverage.py`
registry lane but its branch was never pushed (verified via branches API
2026-12-30), so the canonical hunks below landed here in a distinct module
(`sport_expansion.py`) that can coexist with theirs. Claim #377
(arena/b682dfa8) owns `position_guard_b682dfa8.py` + its pipeline hunk
(pushed `626438f`, unmerged): **integrator should prefer #377's guard over
the one-line pipeline hunk in this change when both land.** This session
did not edit `cycle__sh9531e0ea.py`, DB rows, README, workflows, or the
file registry.

## Measured coverage (tracked DB, read-only, 2026-12-30)

Classification via `config.categorize_series` (post-remap view); full output:
`python -m savehumanity.sport_expansion [--json]`.

| Sport | Markets | Resolutions | Games | Team-stats | Signals | Stored "Other" awaiting re-ingest | Readiness |
|---|---:|---:|---:|---:|---:|---:|---|
| NHL | 3,465 | 35 | 0 | 0 | 0 | 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Soccer | 2,417 | 0 | 0 | 0 | 0 | 60 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Tennis | 220 | 0 | 0 | 0 | 0 | 2 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Cricket | 72 | 0 | 0 | 0 | 0 | 2 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Boxing | 8 | 0 | 0 | 0 | 0 | 8 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Rugby | 4 | 0 | 0 | 0 | 0 | 4 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Golf | 1 | 0 | 0 | 0 | 0 | 1 | MARKETS_ONLY_NO_MODEL_INPUTS |
| MMA | 0 | 0 | 0 | 0 | 0 | 0 | NO_EVIDENCED_MARKETS |

Key facts: the pre-existing universes were *ingest-labels only* — zero
games/team_stats/signals rows for any of the eight sports. Soccer/Tennis/
Cricket/Golf/Rugby/Boxing resolutions were zero partly because the default
resolution sweep never queried those series (fixed below). Boxing
(`KXBOXING`, 8 rows, e.g. "Kazuto Ioka wins") is evidenced in the current
DB although the earlier #376 audit (same day, smaller DB) found none; MMA
has **zero** evidenced series (no `KXUFC`/`KXMMA`/`KXFIGHT` rows) and is
marked NO_EVIDENCE — no ticker invented.

## Changes

- **`savehumanity/sport_expansion.py` (new)** — 8-sport registry (evidenced
  series, model family, draw/OT/set/field structure); pure fail-soft models
  returning `None` on missing inputs (soccer/NHL Poisson incl. draw+OT,
  tennis point→game→set→match, golf field softmax, MMA/boxing Elo-logistic,
  cricket Normal totals, rugby Normal-margin 3-way); `coverage_audit()`;
  `position_audit()`; read-only CLI.
- **`savehumanity/config.py`** — sixth-wave mappings evidenced by stored
  titles: `KXPGATOUR→Golf`, `KXPREMMATCH→Rugby` (no `KXPREM*` soccer series
  exists, so no collision), `KXBOXING→Boxing`, `KXSIXKINGSMATCH→Tennis`,
  `KXWODIMATCH→Cricket`, `KXSERIECGAME→Soccer`; token fallbacks
  UFC/MMA/BOXING/RUGBY/GOLF/PGA/ATP/WTA/CRICKET/NHL/SOCCER. Frozen guards
  pinned in tests: `KXGOLD→Commodities`, `KXQUICKSETTLE→Other`, `KXWT20→Cricket`.
- **`savehumanity/collectors.py`** — `SPORT_MAP` += NHL/EPL/MLS/ATP/WTA/PGA/UFC
  (Tier-B fetchers fail soft; boxing/rugby/cricket deliberately absent — no
  verified segment). `parse_espn_team_lines` no longer stamps basketball
  shooting defaults onto non-basketball sports. **Not** added to
  `ESPN_TIERB_LEAGUES` (live loop) pending per-sport parser verification.
- **`savehumanity/estimators.py`** — VERIFY-flagged priors: `MARGIN_SD` /
  `PYTH_EXPONENT` for NHL (2.7 goals / 2.0), Soccer (1.6 / 1.4), Rugby
  (13 pts / 1.8), Cricket (70 runs / 1.5).
- **`savehumanity/kalshi_markets.py`** — `LEAGUE_PREFIXES` += evidenced
  expanded sports; `EXPANDED_SPORTS_RESOLUTION_SERIES` (NHL game, 10 soccer
  full-game, ITF/Six Kings tennis, T20/ODI/WODI cricket, PGA golf, Premiership
  rugby, boxing) added to the default `RESEARCH_RESOLUTION_SERIES` sweep
  (bounded by `series_max_pages`; a wrong name returns 0 rows, never wrong rows).
- **`savehumanity/pipeline.py`** — one hunk in `_emit_signal`: event-level
  duplicate guard (canonical `market_slate._open_position_in_event`) OR'd into
  `duplicate_open_order`, fail-closed. The old check was keyed on
  strategy-scoped `client_order_id` only, which is how other agents' cycles
  stacked second correlating positions (and one opposing position, below).

## Trades↔positions audit (other agents' trades included)

32 trades total, 27 open (17 executed + 10 resting), **all NBA** (no trade
exists yet in any expanded sport). 20 correlate to BET signals; **12 do not**:

- **12 × SIGNAL_REJECT** — trades 18, 20, 21, 22, 23, 24, 27, 28, 29, 30, 31, 32
  all hang off REJECT signals (10 still open), all placed by
  `SH-9531E0EA-integrated-cycle-v1`, whose module hard-codes
  `duplicate_open_order=False` and sizes against other strategies' signal
  rows. **7 of them are also side-flipped** vs their signal (18, 20, 21, 23,
  27, 30, 32). Owner action (not taken here, per #377 lane ownership): that
  module must adopt a BET-only + event-occupied check before its next live run.
- **0 orphan trades** (every trade_id joins a signal row).
- Open-event exposure flags: **3 × DUPLICATE_EXPOSURE** (same-direction
  stacking: MIADAL 1.00u incl. YES-MIA + NO-DAL ≡ YES-MIA; ORLIND 0.75u;
  CHIATL 0.50u) and **1 × HEDGE_OPPOSITE**:
  `KXNBAGAME-26DEC29LACIND` — YES-LAC 1.0u executed (trade 14, main v2 path)
  vs YES-IND 0.25u (29) + NO-LAC 0.25u (30), i.e. 0.5u backing IND via the
  other agent's cycle. This is opposing exposure on the same event.
  **Action taken by this session: none.** Per the owner directive, positions
  are not hedged to reduce risk — no offsetting or cancelling order was
  placed by this code; the event is flagged `REVIEW_ONLY_NO_AUTOMATIC_HEDGE`
  for human disposition. The new pipeline guard blocks any *future* second
  position in an occupied event on the main path.

Reproduce: `python -m savehumanity.sport_expansion --db data/savehumanity.db`

## Verification

- New suite `tests/test_sport_expansion__sh71904ce6.py`: 36 tests pass
  (categorization incl. frozen guards, collector/estimator wiring, Kalshi
  series sweep membership, all eight models incl. None-on-missing-input,
  coverage audit, position audit incl. synthetic hedge/duplicate/orphan/
  reject cases, pipeline guard: second emit into an occupied event sends
  zero orders and fails RISK_LIMITS).
- Adjacent suites pass (gates/staking, kalshi markets, multi-league Tier-B,
  pipeline + seed, order-safety, defects 108–111, estimators/simulation,
  category expansion/taxonomy, market linking/slate, resolution ingest,
  collect-scoreboard, demo-only guard, no-secrets, live sources, system-534a81c9).
- `py_compile` clean on all touched files; audit CLI exit 0; DB hash unchanged.
- Full suite: all tests pass except the 2 pre-existing file-registry
  currency tests (`test_file_registry_parses_is_relative_and_current`,
  `test_registry_current_except_volatile_run_outputs`). Verified at base:
  51 of the 59 registry-drift paths pre-date this change (scheduled-bot
  outputs); only 8 are this session's files. Per `AGENT_COORDINATION.md`
  the registry is a shared output regenerated by the integration agent —
  deliberately not regenerated here (a full rebuild was tried and reverted:
  it re-registers unrelated bot drift).

## Recommended next steps (separate claims, in order)

1. **Owner disposition of trades 18–32's resting legs** and the LACIND
   opposing exposure (human decision; nothing auto-hedged). Adopt BET-only +
   event guard in `cycle__sh9531e0ea.py` (its owner) — this is the live
   source of non-correlating trades.
2. Merge #377's `position_guard_b682dfa8` over this change's pipeline hunk.
3. Tier-B model inputs per sport, NHL + soccer first (most markets):
   verified standings/scoreboard parsers (ESPN stat names differ per sport),
   then strategies only after resolution samples exist to calibrate
   (item 4 seeds those samples) — PROVENANCE gate stays official-only.
4. Let the expanded resolution sweep accumulate soccer/tennis/cricket
   resolutions, then walk-forward-calibrate the `sport_expansion` models;
   only then consider pre-registered strategy specs per sport.
5. Per-category Actions-egress geo probe before any order-path enablement:
   NHL/Soccer/Tennis/Cricket are in `GEO_BLOCKED_CATEGORIES` (region-dependent).
6. MMA: revisit only when a UFC/MMA series actually appears in the demo
   universe; until then NO_EVIDENCE stands.

# Expanded sports coverage — NHL, soccer, tennis, golf, MMA, cricket, boxing, rugby

Session `arena/3ab8efc1-savehumanity` (2026-12-30), branched from
`162f06e` on `main`. **Research-only: no order was placed, cancelled, or
hedged by this session; the tracked DB was opened read-only (`mode=ro`)
throughout; no credentials were read or used.**

Repo review context: `savehumanity/` is the canonical package (see
`REPO_MAP.md`). Before this change the executable sports path supported
exactly five leagues (NBA, NFL, NCAA Football/Men's/Women's Basketball):
five `collectors.SPORT_MAP` entries, five `estimators.MARGIN_SD` /
`PYTH_EXPONENT` keys, basketball/football simulators in `models.py`, and a
market slate (`market_slate.GAME_SERIES_LEAGUE`) with the same five
two-leg `*_GAME` series. Everything else was ingest labels only.

## Coordination map (read before integrating — dedupe, don't triple-merge)

Three earlier sessions claimed this exact scope and this same owner ask:

| Issue | Session | State found by this session |
|---|---|---|
| #376 | `arena/688f5eaf` | Claim + workspace implementation (`sport_coverage.py`), **no pushed branch**. Status `needs-review`. |
| #377 | `arena/b682dfa8` | Trades↔positions guard **pushed** (`626438f`), unmerged. |
| #386 | `arena/71904ce6` | Parallel claim (`sport_expansion.py`), workspace-only per its own check. |

This branch therefore: (1) **cherry-picks #377 cleanly** (commit `3035d04` —
guard module, auditor script, tests, pipeline hunk; attribution preserved in
the commit message) instead of writing a fourth guard; (2) puts expansion
code in distinctly-named files (`sport_expansion__3ab8efc1.py`,
`tests/test_sport_expansion__3ab8efc1.py`, this doc) so a late #376/#386
landing cannot collide; (3) keeps edits to shared canonical files tiny,
additive, and evidence-commented so the integrator can keep-or-drop them
against #376/#386 during dedupe. **Do not merge #376, #386, and this branch
wholesale** — pick one registry/models lane, keep the #377 guard either way.

## Measured coverage (tracked `data/savehumanity.db`, read-only audit 2026-12-30)

Reproduce: `python -m savehumanity.sport_expansion__3ab8efc1 --db data/savehumanity.db`

| Sport | Stored markets | Two-sided live | GAME-series markets | Resolutions | Games / team_stats | Status |
|---|---:|---:|---:|---:|---:|---|
| NHL | 3,465 | 3 | 30 (`KXNHLGAME`) | 35 | 0 / 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Soccer | 2,357 | 67 | 273 across 18 `*GAME` series | 0 | 0 / 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Tennis | 218 | 4 | 140 (`KXITF*`, `KXSIXKINGSMATCH`) | 0 | 0 / 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Golf | 0 by category (1 stored as Other) | 0 | 1 (`KXPGATOUR`) | 0 | 0 / 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| MMA | 0 | 0 | 0 | 0 | 0 / 0 | **NO_EVIDENCED_MARKETS** |
| Cricket | 70 | 0 | 72 (`KXT20MATCH`, `KXODIMATCH`, `KXWT20MATCH`, `KXWODIMATCH`) | 0 | 0 / 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Boxing | 0 by category (8 stored as Other) | 0 | 8 (`KXBOXING`) | 0 | 0 / 0 | MARKETS_ONLY_NO_MODEL_INPUTS |
| Rugby | 0 by category (4 stored as Other) | 0 | 4 (`KXPREMMATCH`) | 0 | 0 / 0 | MARKETS_ONLY_NO_MODEL_INPUTS |

Soccer `*GAME` events are **3-way** (home / `TIE` / away binary legs) — the
current slate assumes exactly two complementary legs, so soccer must not be
added to `GAME_SERIES_LEAGUE` until the slate is generalized to 3 legs.
Golf/boxing/rugby rows still carry stored category `Other`; the new
`Config.series_categories` mappings (below) fix them on next re-ingest, or
immediately via `python -m savehumanity.category_audit --apply` — an
integration-agent action, deliberately not run here (shared DB).

## What changed on this branch

1. **NEW `savehumanity/sport_expansion__3ab8efc1.py`** — 8-sport registry
   (structure, evidenced series, draw/OT semantics, priors, ESPN segment or
   explicit `None`), pure fail-soft models returning `None` on missing
   inputs, read-only `coverage_audit`, and a payoff-vector position
   classifier (the 3-way-aware complement to the #377 binary guard):
   - NHL/soccer: Poisson goals (`goal_lambdas`, Dixon–Coles tau,
     `poisson_match_probs`) + NHL regulation→OT conversion; MC estimator B.
   - Tennis: serve-parameterized point→game→tiebreak→set→match DP (A) and
     point-level MC (B).
   - MMA/boxing: Elo-logistic (A) + round-by-round MC with finish hazards
     and a decision draw band (B).
   - Cricket (T20/ODI): Normal run-margin (A) + innings-total MC (B).
   - Rugby (union/league variants): Normal margin (A) + tries/conversions/
     penalties scoring MC (B).
   - Golf: field MC for win/top-k/make-cut. A lone player's outright prob
     returns `None` by design — without the field distribution it is not a
     estimable quantity.
   - `estimate(sport, **inputs)` dispatcher returns
     `{estimator_a, estimator_b, disagreement}` with `None`s, never 0.5 guesses.

2. **`savehumanity/config.py`** — six DB-title-evidenced category mappings
   out of `Other`: `KXBOXING→Boxing`, `KXPGATOUR→Golf`,
   `KXPREMMATCH→Rugby`, `KXSIXKINGSMATCH→Tennis`, `KXWODIMATCH→Cricket`,
   `KXSERIEC→Soccer`. No MMA prefix invented (zero evidenced rows).

3. **`savehumanity/estimators.py`** — `MARGIN_SD`/`PYTH_EXPONENT` priors for
   NHL, Soccer, Rugby Union/League, Cricket T20/ODI (all flagged VERIFY;
   soccer margin-sd is a luck-diagnostic input only — win probs are Poisson).

4. **`savehumanity/collectors.py`** — `SPORT_MAP` gains fail-soft Tier-B
   segments `NHL (hockey/nhl)`, `EPL (soccer/eng.1)`, `ATP (tennis/atp)`,
   `PGA (golf/pga)`, `UFC (mma/ufc)`. **Not** wired into Tier-B standings
   ingest (`sports_data.ESPN_TIERB_LEAGUES` untouched): ESPN stat names per
   sport are unverified offline, and e.g. NHL standings "points" must never
   be ingested as goals. Cricket/boxing/rugby segments unconfirmed → no entry.

5. **#377 guard cherry-picked** (see above): `position_guard_b682dfa8.py`,
   `scripts/audit_trades_positions_b682dfa8.py`, tests, and the fail-closed
   `pipeline._emit_signal` hunk (event-direction duplicate check, mirroring
   `market_slate._open_position_in_event`).

6. **NEW `tests/test_sport_expansion__3ab8efc1.py`** (42 tests) + regenerated
   `file_registry.json` (hash currency gate).

## Trades ↔ positions: current findings (other agents' trades included)

Every open trade was correlated to its signal/market rows read-only. No
orphans (all 32 trades carry `signal_id` + `kalshi_order_id`), **but**:

- **12 of 32 trades hang off REJECT signals** (10 still open; 7 side-flipped
  vs their signal). Mechanism, verified in code: `cycle__sh9531e0ea.py`
  re-evaluates the newest 200 signals with its own gate call that hardcodes
  `duplicate_open_order=False`, `exposure_after_fraction=0.0`, a fixed
  `mc_stderr=0.0035`, never requires `signals.decision='BET'`, and dedupes
  only on its own `client_order_id`. Its owner must adopt the #377
  event-direction guard + BET-only placement (flagged on #377; **not edited
  here** — file owned by another active session).
- **1 HEDGE_PAIR (new since #377's audit):** event
  `KXNBAGAME-26DEC29LACIND` — trade 14 `YES LAC ×40` (executed, slate v2)
  vs trades 29 `YES IND ×9` + 30 `NO LAC ×9` (resting, integrated cycle).
  Both outcomes of the same game are held. Per owner policy this is flagged
  REVIEW_ONLY — **this session placed no offsetting/hedge order and cancelled
  nothing**; disposition (let the resting legs lapse vs cancel) is an
  owner/integration decision.
- **3 DUPLICATE_EXPOSURE events** (same bet stacked via paired tickers):
  `...26DEC29CHIATL` (trades 31+32, 0.50u), `...26DEC29MIADAL` (12+18+19,
  1.00u), `...26DEC31ORLIND` (16+22, 0.75u). `YES-A ≡ NO-B` equivalence.
- 4 BET signals without trades (expected on failed/geo-blocked attempts).

Reproduce: `python scripts/audit_trades_positions_b682dfa8.py --db data/savehumanity.db`
(exit 1 while ERRORs remain) or the JSON snapshot in this session's CLI.

## Recommended enablement path per sport (in order)

All sports stay `research_only` (provenance gate fails closed: no
games/team_stats exist) until their collector + calibration steps land:

1. **NHL first** — 2-leg events fit the existing slate machinery. Verify ESPN
   NHL standings stat names live (goals for/against, not league points),
   then enable Tier-B ingest → `team_stats("NHL")` in goals → slate wiring
   with `MARGIN_SD["NHL"]=2.3` replaced by the Poisson estimator for
   regulation+OT. Calibrate on verified finals before any BET path.
2. **Soccer** — needs a 3-leg slate generalization (draw leg, `TIE` payoff)
   plus per-competition club codes; model is Poisson goals (A) / MC (B).
   Do not reuse the binary margin estimator for win probs.
3. **Tennis (ITF/Six Kings)** — needs per-player hold percentages by surface
   and format (best-of input exists); ITF/Challenger data is thin — start
   with Grand Slam / ATP once series evidence appears.
4. **Cricket** — format-specific (T20 vs ODI priors differ); needs verified
   scorecards; chase-aware model is a later refinement.
5. **Rugby (union)** — Premiership evidence only (4 markets); needs a
   confirmed ESPN/league feed and variant separation (union vs league).
6. **Boxing / MMA** — ratings + finish-rate priors are uncalibrated and data
   is sparse; MMA additionally needs an evidenced Kalshi series to appear in
   ingest before any market work. Research models only until then.
7. **Golf** — needs full-field expected-score distributions (strokes-gained
   inputs) per event; outright markets on 1 stored row are not actionable.

Cross-cutting: run `category_audit --apply` at integration to relabel the
stored `Other` rows; re-run both auditors after the next live cycle; merge
#377's guard adoption into `cycle__sh9531e0ea.py` (its owner) so REJECT-off
trades stop being mintable.

## Limitations

- This sandbox can reach only github/npm/pypi egress — ESPN and Kalshi demo
  were **not probed live**; ESPN segments above are from API convention, and
  every new-sport prior (`MARGIN_SD`, PYTH, home factors, cricket/rugby
  scales, combat finish hazards) is a documented VERIFY prior, not fitted.
- Goals MC (B) shares lambdas with the Poisson grid (A) — disagreement there
  measures machinery noise, weaker evidence than the player-based B in the
  NBA path. Tennis tiebreak serving and cricket chase dynamics are simplified
  (documented in code). Golf assumes independent player totals.
- Stored `markets.category` for golf/boxing/rugby/soccer-Serie-C rows is
  stale until re-ingest/backfill; counts above use series evidence where needed.

## Verification

- `pytest tests/test_sport_expansion__3ab8efc1.py` — 42 passed.
- `pytest tests/test_position_guard_b682dfa8.py` — 12 passed (cherry-picked #377).
- Adjacent suites (pipeline, gates, estimators, categories, league
  coverage/identity, market slate, collectors, order/demo safety): passed.
- Full suite: green after `file_registry.json` regeneration
  (`savehumanity.ids.write_registry`); `ruff check savehumanity/` clean.
- CLI audit above runs fully offline/read-only and prints `hedge_orders_emitted: 0`.

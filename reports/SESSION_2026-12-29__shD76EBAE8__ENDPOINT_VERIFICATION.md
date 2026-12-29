# Kalshi endpoint verification and offline research replay

_Session: `arena/d76ebae8-savehumanity` · Date: 2026-12-29 UTC · Kalshi DEMO only_

## Verified live result

GitHub Actions run **[52437374405](https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52437374405)** completed successfully at **02:59:53Z** on commit `13f98e4a2ba6390a69754a8163ee3d260bdda844`.

Both separately reported steps passed:

1. Canonical client read-only DEMO authentication.
2. Alternate client read-only DEMO authentication.

Each client performed signed GETs for `exchange/status` and `portfolio/balance` through its dedicated demo read host. The workflow has `contents: read` permission and contains no order-placement step. **No order endpoint, real-money endpoint, or live order was used.** This verifies authentication and read routing only; it does not verify fills, settlements, or strategy profitability.

Earlier commits on this branch:

- `94e718215711803aa71c0c42bd2b13e0b4f1a4d1`: canonical read/write routing migration.
- `4af07825c704eb86e92b3bb6f0b50ae403fff7b5`: alternate-client routing, V2 order mapping, and compatibility auth wrapper.
- `13f98e4a2ba6390a69754a8163ee3d260bdda844`: dual-client read-only Actions verification.

## Offline validation

The full offline suite at code commit `4af0782` exited 0 with **1,538 passed, 1 skipped, 4 xfailed, and 5 xpassed** (1,548 collected), and the same counts were reproduced after adding these audit artifacts and after the final hermetic-test fix. The XPASS results are non-strict existing limitation markers, not hidden failures. The two routing test modules reported **12 passed** after the workflow change. Compilation and `git diff --check` were clean. The source database SHA-256 remained `50cfeb7240e2d6e426c60284a8df283b91c6115cf6823e96e61389331fcc51fa` after the replay; test-generated database changes were restored. The final registry contains **2,397 files and zero collisions**.

## Offline research replay — not realized ROI

A copy of the stored database was analyzed without changing the source database. The detailed, labelled payloads are:

- `data/kalshi4_offline_replay__shD76EBAE8__payload.json`
- `data/gate_tournament__shD76EBAE8__payload.json`

The replay covered 243 stored signals and 19 stored trades. Counterfactual results below use stored signals and assumed execution; they are **not live or realized account performance**.

| Minimum gates passed | Counterfactual n | Net PnL | Net ROI | Promotion assessment |
|---|---:|---:|---:|---|
| 0–6 | 51 | -$8.34 | -7.19% | Fails positive-ROI requirement |
| 7 | 41 | -$10.34 | -11.04% | Fails positive-ROI requirement |
| 8 | 19 | +$6.14 | +13.72% | Too few for the preregistered n≥30 rule |
| 9 | 7 | +$1.34 | +7.98% | Too few; no significance claim |
| 10 | 1 | -$2.57 | -104.47% | One observation; no inference |

The hard-gate variant had only 10 eligible observations (+$2.08, +8.78% counterfactual net ROI). No variant met the preregistered promotion rule requiring at least 30 observations, positive net ROI, and a Wilson lower bound above breakeven. **The frozen gate threshold and strategy configuration were not changed.**

The independent tournament retained model-implied and mark-to-market configurations for comparison, including unsuccessful and deliberately relaxed configurations. Its high ROI figures are model-implied expectations, not realized profits, and do not authorize promotion.

Synthetic gate operating characteristics used invented parameters and 20,000 trials per regime. Seeded injury scenarios used fixed synthetic rosters. Neither is evidence about current Kalshi markets or real injuries.

## Material limitations

- Stored `executed`/`resting` order states do not independently prove fills. The generator's as-if-held settlement estimates were deliberately excluded from the curated payload and are not reported here as realized ROI.
- Price-jump alignment is exploratory: samples are small, outcomes are concentrated in NBA/NFL, and multiple slices were inspected. No causal or trading claim is made.
- Stored weather data had zero canonical actuals and zero usable last ticks; no current weather-validation claim is made.
- Estimator comparison used a flagged 0.585 home-win fallback because canonical games lacked verified finals.
- This run did not collect fresh market prices, official statistics, injuries, or settlements. Historical provenance and freshness limitations remain in the source artifacts.
- No strategy signal, threshold, gate, universe, settlement rule, or staking rule was frozen or changed by this verification session.

## Safety and audit status

- Demo account only; no new demo order and no real-money trade was placed in this session.
- The verified Actions workflow performs reads only and does not commit credentials, balances, or account payloads.
- Historical failures and exploratory configurations remain preserved rather than rewritten as successes.
- The next valid performance decision requires newly verified demo fills and settlements, followed by out-of-sample evaluation under the frozen preregistration rules.

## Remote automation follow-up

The earlier queued canonical dispatch `52434909422` eventually started and failed its offline unit-test step. Because its artifact-commit step used `if: always()`, it nevertheless pushed commit `a6c709a` with a stale overlay that removed this report and left a stale registry. That run has finished. The follow-up change makes the canonical artifact commit conditional on `success()` while retaining `always()` only for failure-artifact upload. This report is restored and the registry is regenerated from the actual final tree.

The separate full CI failure was diagnosed through explicit failed-test annotations because Actions log downloads are blocked in this sandbox. It was an environment-dependent test-isolation defect: live ESPN calls succeeded on Actions and changed the expected team rows. The test now stubs ESPN, weather, and injury feeds. Full CI then passed on both the push run `52439116465` and dispatch run `52439129354` at commit `ba049d4776f0e96299d09bd48b9442934b10785e`, including the offline seed smoke run.

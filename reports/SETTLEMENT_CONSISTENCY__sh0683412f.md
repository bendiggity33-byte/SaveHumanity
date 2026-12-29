# Settlement-consistency audit of verified resolutions (sh0683412f)

- Session: `arena/0683412f-savehumanity` · Claim: [#299](https://github.com/bendiggity33-byte/SaveHumanity/issues/299)
- Code: [`savehumanity/settlement_audit__sh0683412f.py`](../savehumanity/settlement_audit__sh0683412f.py) · Tests: [`tests/test_settlement_audit__sh0683412f.py`](../tests/test_settlement_audit__sh0683412f.py) (23 offline tests, all passing)
- Output: [`data/settlement_audit/settlement_consistency__sh0683412f.json`](../data/settlement_audit/settlement_consistency__sh0683412f.json)
- Input: `data/savehumanity.db`, opened with `mode=ro`. The file's mtime was checked before and after, and it did not change. No network, no credentials, no orders, no workflow edits.
- Run date: 2026-12-29 (UTC). The data snapshot is the commit `0138910` collection (latest `market_resolutions.retrieved_at` 2026-12-28).

## Bottom line

1. **Verified outcomes are internally consistent.** All 600 resolutions are `yes` or `no`. Across 21 strike ladders (2,387 strike pairs), there are **0 monotonicity violations**. No settlement occurred before its close time.
2. **Most of the "verified" set is not economic data.** 85 of 600 (14.2%) resolutions are demo or placeholder markets, such as `1+1 = 2`, `KXQUICKSETTLE`, `KXDEMOFUTHOURLY`, and matches with placeholder names like "Baltimore (Pablo) wins". The remaining **515 are the only candidate research universe**.
3. **The research universe has no pre-settlement prices.** Of the 515 non-demo settled markets, **0** have a priced observation before close. The only two tickers with any tick are demo fixtures. Calibration, time-price, and ROI tests on these outcomes are therefore **not possible** from this database, whatever the strategy. This is the binding constraint, not the model.
4. Settled outcomes are not the same as tradable history. The ~$0.10 jump, time-price, and ROI questions require the pre-close tick archive, which this DB does not contain. A `gz` tick archive is claimed in #298; it was **not verified** here.

## Method (frozen before the run)

The rules were written into the module docstring before the first run:

- **Families.** Series tickers are mapped by ordered prefix rules, first match wins. Families flagged `demo_or_test` are demo fixtures, demo placeholder games, and placeholder soccer. The flag is a heuristic from ticker and title text. It is not proven.
- **Ladder invariant.** Within one series, close time, and title template, only the strike differs. For "above K" the YES set must be downward-closed in K. For "below K" it must be upward-closed. Any violating pair is reported.
- **Timing invariant.** `settlement_ts` must not precede `close_time`.
- **Coverage.** A ticker counts as covered only if it has a non-seed `price_ticks` row with a live two-sided or positive last price and `seconds_to_close > 0`.
- **Base rates.** Wilson 95% intervals. `independent_groups` (distinct series × close time) is reported beside `n`, because ladder rungs share one underlying event.

Changes made after the first run, both disclosed:
- Added a `weather` family for `KXTEMP*` markets, which had been left in "unclassified".
- Added `demo_placeholder_game` for `KXE*GAME` markets with placeholder names, which moved 12 markets out of "unclassified".

Neither change touched the ladder or coverage numbers. Both changed only family labels.

## Family table (verified resolutions in the DB)

| Family | Demo/test | n | YES | YES rate | Wilson 95% | Independent groups | Pre-close priced |
|---|:-:|---:|---:|---:|---|---:|---:|
| fx_opening_rate (`KXUSD*AH`, `KXUSD*15M`) | no | 398 | 185 | 0.465 | [0.416, 0.514] | 191 | 0 |
| demo_soccer_placeholder (`KXESOCCERGAME`) | **yes** | 54 | 18 | 0.333 | [0.222, 0.466] | 1 | 0 |
| crypto (`KXBTC/ETH/SOL…MAXH/MINH`) | no | 46 | 0 | 0.000 | [0.000, 0.077] | 6 | 0 |
| weather (`KXTEMP*`) | no | 40 | 19 | 0.475 | [0.329, 0.625] | 4 | 0 |
| sports (NBA/NFL props) | no | 31 | 2 | 0.065 | [0.018, 0.207] | 15 | 0 |
| demo_fixture (`KXQUICKSETTLE`, `KXDEMOFUTHOURLY`) | **yes** | 19 | 9 | 0.474 | [0.273, 0.683] | 11 | 2 |
| demo_placeholder_game (`KXEFOOTBALLGAME`, `KXEBASKETBALLGAME`) | **yes** | 12 | 6 | 0.500 | [0.254, 0.746] | 3 | 0 |

Reading the table:
- **Crypto 0/46** is not, by itself, evidence of a settlement defect. The ladder check passes. For BTC, the "above" rungs run from $48,600 to $49,300 and the "below" rungs from $47,800 to $48,400. If the trimmed mean stayed inside that band, every rung resolves `no`, so the pattern is internally possible. This audit cannot confirm the actual price path, because no external price source is reachable here. With 6 independent groups, no rate can be estimated from it.
- **Sports 2/31** is small, and the sports markets are the documented geo-blocked category (#110). Little sports data reaches the DB.
- **FX opening-rate (398 rows, 191 independent groups)** is the largest real-world-looking family and has the most usable structure. It has no pre-close prices, though, so it cannot be tested yet.

## Ladder check

- Ladders checked: **21** (series × close time × template, at least two strikes). Pairs checked: **2,387**. Violations: **0**.
- Coverage of this check is limited to ladders the title regex can parse. Titles like `Game ends in a tie` or `X wins` are not ladders and are excluded.

## Limitations (flagged for review)

- **F1 · Coverage gap.** 0 of 515 non-demo settled markets have a pre-close price in `price_ticks`. The DB is missing the pre-settlement tape. Fixing this is a collector change, not an analysis change. See recommendations.
- **F2 · Demo contamination of "verified" data.** 85 of 600 resolutions (14.2%) are demo or placeholder markets, and any consumer of `market_resolutions` should filter them. The family rules are heuristic. In particular, the FX family could contain demo-only products and was kept in the universe on the basis of its real-currency titles.
- **F3 · Effective sample size.** Ladder rungs are correlated. Use `independent_groups`, not `n`, for significance statements.
- **F4 · No external price check.** Settlement outcomes were checked for internal consistency only. They were not checked against external official prices (none reachable from this sandbox).
- **F5 · Overlap.** #296 (settlement/exposure audit) and #298 (price-time backtest) cover adjacent scope. This session did not modify their files. Its tables are a standalone input that they could cite.

## Recommendations (not implemented here)

1. **Archive pre-close prices for every market the pipeline later resolves**, not only the slate. This is the fix that unblocks calibration and ROI tests. It belongs to #141 (lossless tick archive) and to #298's `gz` archive; the coordinating session should decide which owns it.
2. **Filter `demo_or_test` families out of any research universe** before computing strategy ROI. The current pipeline does not do this.
3. **Add this audit to the Actions cycle** as a read-only step, so ladder violations are caught when they appear rather than by hand.
4. Re-run once #141 or #298 lands a pre-close archive. Record the new coverage number here.

## Reproduce

```bash
python3 -m savehumanity.settlement_audit__sh0683412f            # writes the JSON artifact
python3 -m pytest tests/test_settlement_audit__sh0683412f.py -q  # 23 tests
```

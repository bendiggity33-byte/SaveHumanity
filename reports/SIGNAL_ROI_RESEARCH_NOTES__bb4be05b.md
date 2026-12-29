# TRADE ANALYSIS & STRATEGY RESEARCH — Signal ROI round (arena/bb4be05b, 2026-12-29)

_Companion to the generated ranking `reports/SIGNAL_ROI_RANKING.md` (regenerate with `python -m savehumanity.signal_roi`).
Method, frozen rules and limits: `docs/SIGNAL_ROI_REPRODUCE.md`. Session log: `SUPREME_MASTER_RESEARCH_LINKS.md`._

> **Demo money and research only.** No order was placed in this session. The sandbox cannot reach the Kalshi API (HTTP 000; allowlist is GitHub/PyPI/npm), so every number below comes from the committed DB and tick archive.

## 0. Bottom line

- **No signal is profitable at the bar we set.** No cell is RANKED and PROFITABLE with Holm p < 0.05. The strongest candidate is the favourite-side baseline at 1 day (ROI +17.4%, 31 events, CI [−4.2%, +39.8%]). It is INCONCLUSIVE.
- **The clearest result is about costs, not edge.** Buying either side of every game at 1h, 6h or 1d loses about 3–6% of stake, with CIs below zero. That fits the overround plus the taker fee. Longshots also lose heavily (−42% to −46%), but their Holm p-values are 0.34 and 0.60, so that is not yet a finding.
- **The model's BET-vs-REJECT split is directionally right but statistically unresolved.** It rests on 9 BET events and 13 REJECT events.
- **The binding constraint is data, not the gates.** Only 154 of 4,160 verified resolutions have any Kalshi tick. The gate tuning question cannot be answered until more settled, priced events exist.

## 1. Hypotheses (frozen before the run, with the rules in `docs/SIGNAL_ROI_REPRODUCE.md`)

| ID | Hypothesis | Test | Result | Status |
|---|---|---|---|---|
| H1 | Model BET signals earn positive net ROI on verified settlements | `MODEL_SIGNAL · … · BET`, event-clustered CI | ROI +47.4% on 9 events, CI [−55%, +142%], p(Holm)=1.0 | **Inconclusive** (n too small) |
| H2 | Validation gates add value: BET beats the REJECT counterfactual | BET vs REJECT on the same frozen signal set | BET +47.4% (9 ev) vs REJECT −18.3% (13 ev); CIs overlap | **Inconclusive**, directionally supported |
| H3 | Favourite-longshot bias: favourites beat their price, longshots lose | `MKT_FAVORITE` vs `MKT_LONGSHOT` at each horizon | Favourite 1d: 80.7% wins at avg 0.67, ROI +17.4% (CI spans 0). Longshot 1d: 19.7% wins at avg 0.35, ROI −45.6%, CI < 0, but Holm p = 0.34 | **Directionally supported, not significant** after correction |
| H4 | Buying either side of a game loses only the overround and fee | `MKT_BUY_YES` and `MKT_BUY_NO` at each horizon | 1h: −2.9% / −3.2%; 6h: −4.0% / −4.0%; 1d: −4.2% / −6.4%; CIs below zero; Holm p ≤ 0.001 at 1h, 6h, 1d. The 30m rows (8–9 events) are not usable and show mixed signs | **Supported** at 1h, 6h, 1d |
| H5 | Entry earlier before close changes ROI | ROI by horizon 5m → 1d | No monotone pattern. Events per horizon (YES/NO): 13 (5m), 8–9 (30m), 21 (1h), 36 (6h), 34 (1d) | **Inconclusive** (coverage) |
| H6 | Early exit rules protect PnL versus holding to settlement | Demo trades 1 and 2 vs hold-to-settlement | HARD_STOP saved $1.25 vs holding. THESIS_INVALIDATED cost $3.00 vs holding | **Inconclusive** (n = 2, one each way) |
| H7 | Demo book as a whole is profitable | Verified + realized demo trades | ROI +13.2% on 9 events, CI [−63%, +108%] | **Inconclusive** |

## 2. Strategy comparison on identical events

Identical frozen events were scored by every rule: the same resolved markets, the same entry-tick rule, the same fee and settlement math. Model and baseline families are not directly comparable, because model signals only exist for markets the model scored.

| Family · rule | Events | Bets | Win rate | ROI | CI (events) | Verdict |
|---|---|---|---|---|---|---|
| MARKET_BASELINE · all rules, all horizons | 43 | 826 | 46.5% | −4.2% | [−5.5%, −2.7%] | UNPROFITABLE (CI only) |
| MODEL_SIGNAL · BET and REJECT pooled | 14 | 27 | 48.1% | −5.3% | [−6.0%, −4.7%] | PROVISIONAL |
| MODEL_SIGNAL · BET | 9 | 9 | 44.4% | +47.4% | [−55%, +142%] | PROVISIONAL |
| MODEL_SIGNAL · REJECT (counterfactual) | 13 | 18 | 50.0% | −18.3% | [−43%, +4%] | PROVISIONAL |
| DEMO_TRADE · verified and realized | 9 | 9 | 44.4% | +13.2% | [−63%, +108%] | PROVISIONAL |

## 3. Validation-gate performance (model signals)

| Decision · gates passed | Events | Bets | Win rate | ROI |
|---|---|---|---|---|
| BET · 8/10 | 3 | 3 | 33.3% | +3.7% |
| BET · 9/10 | 6 | 6 | 50.0% | +71.6% |
| REJECT · 6/10 | 5 | 6 | 66.7% | +4.6% |
| REJECT · 7/10 | 8 | 10 | 40.0% | −34.5% |
| REJECT · 8/10 | 1 | 2 | 50.0% | −7.7% |

Reading: 7/10 is the worst rejected band (−34.5% on 8 events), which fits the gates doing their job. The 8/10 rejected band has only one event, so it cannot be read. Eight or nine events cannot distinguish a gate effect from noise. Do not change the 8-of-10 threshold on this evidence. The existing gate-count ablation (`savehumanity/gate_tournament.py`) remains the right tool once more events settle.

## 4. Rejected opportunities

- The REJECT counterfactual scores only the resolved REJECT rows: 41 raw, 18 after deduplication, 13 events. Of those 18 bets, 9 would have won and 9 lost. That is a 50% win rate, which is not better than the BET side.
- **The best-looking market rule did not pass the significance test.** `MKT_FAVORITE@1d` (+17.4%) has Holm p = 1.0 and a CI that spans zero. It is kept on watch, not promoted.
- **Longshot at 1d was rejected on its CI but not on Holm.** ROI −45.6% has a CI below zero, but Holm p = 0.34, so the verdict is INCONCLUSIVE. Treating it as a confirmed loser would be the same error as treating an early +47% as a win.

## 5. Failed experiments (preserved, with why they failed)

1. **Raw-row counting.** Counting every logged signal row gave 51 resolved model bets. The true number of independent bets is 27. Repeated cycles re-log the same (strategy, ticker, side). Lesson: deduplicate on the independent key and report both numbers.
2. **Bet-level resampling.** Bets on the same event are correlated, so resampling bets alone overstates precision. The engine resamples events, not bets. Lesson: cluster by event whenever bets on one event are correlated.
3. **Trusting `price_ticks.seconds_to_close`.** The column does not agree with `close_time`, so using it would put entries at the wrong time. Lesson: recompute time-to-close from the verified close.
4. **DB-only tick source.** The DB ingested 857 tick rows for resolved markets. The committed CSV archive holds 4,006. Measured events per horizon with DB ticks only: 2 (5m), 2 (30m), 3 (1h), 0 (6h), 14 (1d). With the archive: 13, 9, 21, 36 and 34. The DB-only horizon sweep was not usable.
5. **Symmetric verdicts.** A CI-only verdict called longshot@1d "UNPROFITABLE" while its Holm p was 0.34. Verdicts now require both tests to agree, in either direction.
6. **Hand-edit detection.** The first verify step missed an edited committed report, because it compared only the stored hash. Verify now also re-hashes the committed contents. A tamper test covers it.

## 6. Correlations and dependence

- **MKT_BUY_YES ↔ MKT_BUY_NO on the same market are complements by construction** (exactly one pays). Their ROIs differ only by fee and spread.
- **Two markets on one game are not independent.** Buying YES on both teams costs more than $1 and pays exactly $1 per game. Favourite bets on both markets of one game point at the same team. Both facts argue for event-level statistics.
- **Model BET and DEMO_TRADE are the same bets.** Each demo order was placed from a BET signal, so the families are not additive. The report says so in its headline table.
- **Recorded exit PnL is internally consistent.** For the two realized exits, the recorded PnL equals (exit price − entry price) × contracts: (0.01 − 0.02) × 125 = −1.25 and (0.50 − 0.39) × 6 = +0.66. This was checked by hand against the trades table in this session. It is not an automated test.

## 7. Demo-trade reconciliation

- 24 demo trades: 2 realized exits, 7 with a verified settlement, 15 open with no verified result yet.
- The 7 verified-but-unupdated trades (ids 3–9) sum to **+$4.60** at hold-to-settlement. Two early exits realized −$1.25 and +$0.66.
- The `trades.status` field was never updated for those 7. This is a reconciliation defect in the trade ledger, not a settlement error. Open as FLAGGED L-bb1.

## 8. Lessons learned

1. The answer to "which signal has the best ROI" is currently "none is distinguishable from zero". Ranking by ROI is still useful, but the verdict column must carry the weight.
2. Costs are the strongest effect in the data. Any strategy that pays the spread on both sides of a game will lose about 4%. Fee-aware pricing is worth more than a new model.
3. Exit rules cannot be judged from two trades. The rule for exits needs a hold-to-settlement counterfactual on every exit, which the report now produces.
4. Coverage, not model sophistication, sets the pace. Keep the collector running and rerun the ranking after each data update.

## 9. Next actions (prioritised, all verifiable)

1. Keep `collect-prices` and `collect_price_time` running. Both succeeded on `main` on schedule, every 5 and 15 minutes respectively, when checked with `gh run list`. This branch's archive runs from 2026-12-25 23:16 UTC to 2026-12-29 02:48 UTC. Regenerate the report after rebasing onto the latest `main` to pick up newer snapshots.
2. Reconcile the 7 unupdated demo trades in the trades table, and record exit fees, so net demo PnL is exact.
3. Make the live cycle reject entries at or after `close_time`. The engine already enforces this for baseline entries. Whether the live cycle does is not verified in this session.
4. Extend baseline coverage only where the archive has ticks for settled markets. The category mix is in the generated report, not in this note.
5. Pre-register H1–H7 before the next data pull, so the next result is a real test and not a fit.

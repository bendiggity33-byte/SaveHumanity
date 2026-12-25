# TRADE ANALYSIS & STRATEGY RESEARCH

_Generated 2026-12-25T21:55:41+00:00 · slate 2026-12-25 · mode: **live** · demo account only_

> **Scope.** This is the primary dashboard surface. It documents every trade (placed or paper), the reasoning for entry and exit, why opportunities were rejected, market conditions, P&L, ROI, correlations, and lessons learned.

## 0. How to read this report
| Row class | Meaning | Evidence value |
|---|---|---|
| `demo_verified` | order accepted by the Kalshi **demo** exchange | real demo execution |
| `paper_unverified` | demo API unreachable; pick hashed and logged, no order sent | none — flagged |
| `backtest_synthetic` | walk-forward over the **synthetic fixture** slate | mechanism test only, **not edge** |

## 1. Headline
| Metric | Value |
|---|---|
| Trades logged | 17 |
| — live-surface trades (demo/paper) | 5 |
| — synthetic backtest trades | 12 |
| Settled (all) | 12 |
| Settled (live surface only) | 0 |
| Live-surface P&L (units) | +0.000 |
| Synthetic backtest P&L (units) — NOT evidence | +1.419 |
| All-trades P&L (units) | +1.419 |
| Staked (units) | 11.27 |
| ROI (all, incl. synthetic) | 12.6% |
| Executions verified on demo exchange | 0 |
| Execution-path validation (write path, no position) | accepted_and_cancelled |
| Demo markets discovered / tradeable / mapped | 4795 / 0 / 0 |
| Paper-unverified trades (flagged) | 5 |
| 1 unit = | $100.00 |
| Events evaluated | 5 |
| Events passing ≥75% of gates (this run) | 4 |

## 1.1 Venue & execution evidence (what the demo exchange actually did)
| Item | Value |
|---|---|
| Demo read-only auth check | ok |
| Open demo markets discovered | 4795 |
| Markets with a live quote (bid/ask) | 0 |
| Slate games mapped to live tickers | 0 |
| Signed write-path validation | accepted_and_cancelled |
| Validation order | KXNBAGAME-26DEC27MINGSW-GSW · YES @ 10c · qty 1 |
| Order id (demo) | 01a2af33-db48-70d0-af97-4560d8b85e3c |
| Cancel result | ok |
| Funding | already_funded |

Strategy positions require a market price to beat. On the demo venue every probed series returned markets with **no bid, no ask and no last price**, so the price-based gates (G05 edge, G06 spread, G07 volume) cannot be satisfied and the system correctly refuses to trade rather than inventing a price. The write path itself is verified end-to-end on a real NBA market (create → 201 + order_id → cancel).

## 2. Strategy performance (ROI-ranked)
### 2.1 Live surface (demo executions + paper fallbacks)
| Strategy | n | W | Hit | PnL (u) | ROI | Brier | Status |
|---|---|---|---|---|---|---|---|
| SIM-FULLGAME-ML | 0 | 0 | n/a | +0.000 | 0.0% | n/a | insufficient_sample |
### 2.2 Synthetic fixture backtest — mechanism only, not evidence of edge
| Strategy | n | W | Hit | PnL (u) | ROI | Brier | Status |
|---|---|---|---|---|---|---|---|
| SIM-FULLGAME-ML | 12 | 6 | 50.0% | +1.419 | 12.6% | 0.271 | insufficient_sample |

## 3. Every trade — entry, exit, reasoning, outcome
| # | Ticker | Event | Side | Px | Units | Gates | Edge | Result | PnL | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | KXNBAGAME-26DEC25LALPHI-LAL | PHI @ LAL | NO | 31c | 1.04 | 8/10 | 32.9% | open | +0.000 | paper_unverified |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | MIN @ OKC | YES | 53c | 3.00 | 8/10 | 21.8% | open | +0.000 | paper_unverified |
| 3 | KXNBAGAME-26DEC25BOSMIA-BOS | MIA @ BOS | YES | 59c | 2.65 | 8/10 | 15.9% | open | +0.000 | demo_failed |
| 4 | KXNBAGAME-26DEC25NYKSAS-NYK | SAS @ NYK | NO | 43c | 0.78 | 9/10 | 9.9% | open | +0.000 | demo_failed |
| 5 | KXNBAGAME-26DEC25GSWDEN-GSW | DEN @ GSW | NO | 61c | 0.66 | 9/10 | -26.7% | open | +0.000 | demo_failed |
| 6 | BT-2026-12-11-SASNYK | SAS @ NYK | NO | 39.1c | 0.98 | 10/10 | 5.1% | win | +0.596 | backtest_synthetic |
| 7 | BT-2026-12-13-SASNYK | SAS @ NYK | NO | 37.2c | 1.34 | 10/10 | 7.0% | win | +0.842 | backtest_synthetic |
| 8 | BT-2026-12-14-PHILAL | PHI @ LAL | NO | 30.3c | 1.19 | 10/10 | 5.8% | win | +0.828 | backtest_synthetic |
| 9 | BT-2026-12-15-MIABOS | MIA @ BOS | YES | 73.2c | 0.28 | 9/10 | 1.7% | win | +0.076 | backtest_synthetic |
| 10 | BT-2026-12-17-DENGSW | DEN @ GSW | NO | 54.2c | 1.22 | 8/10 | 8.6% | loss | -0.661 | backtest_synthetic |
| 11 | BT-2026-12-18-MINOKC | MIN @ OKC | NO | 22.7c | 0.42 | 9/10 | 2.5% | loss | -0.095 | backtest_synthetic |
| 12 | BT-2026-12-19-MINOKC | MIN @ OKC | NO | 20.2c | 0.83 | 10/10 | 5.0% | loss | -0.168 | backtest_synthetic |
| 13 | BT-2026-12-20-MIABOS | MIA @ BOS | NO | 17.7c | 1.23 | 10/10 | 7.4% | win | +1.013 | backtest_synthetic |
| 14 | BT-2026-12-21-SASNYK | SAS @ NYK | YES | 51.3c | 0.85 | 10/10 | 4.5% | win | +0.413 | backtest_synthetic |
| 15 | BT-2026-12-22-PHILAL | PHI @ LAL | YES | 59.1c | 0.97 | 10/10 | 4.8% | loss | -0.575 | backtest_synthetic |
| 16 | BT-2026-12-23-MINOKC | MIN @ OKC | NO | 20.6c | 0.76 | 10/10 | 4.6% | loss | -0.157 | backtest_synthetic |
| 17 | BT-2026-12-24-PHILAL | PHI @ LAL | YES | 58.0c | 1.20 | 10/10 | 5.9% | loss | -0.694 | backtest_synthetic |

### 3.1 Reasoning per trade

**Trade 1 — KXNBAGAME-26DEC25LALPHI-LAL (NO @ 31c, 1.04u) — paper_unverified**
- *Entry reason:* SIM-FULLGAME-ML: model 0.361 vs market 0.31 → edge +0.329; 8/10 gates
- *Model vs market:* model 36.1% vs market 31.0% → edge 32.9%
- *Gates:* 8/10 (threshold 75%) → **TRADE**
- *Market conditions:* spread 2c, volume 0, demo book
- *Exit rule:* Hold to settlement; optional early exit only if price >= 0.92 (>=92c) or disagreement > 10 pts after a mid-game injury report.
- *Execution note:* demo API unavailable: no KALSHI_KEY_ID/KALSHI_PRIVATE_KEY
- *Outcome:* open — awaiting a verified official final score
- *Lesson:* 

**Trade 2 — KXNBAGAME-26DEC25OKCMIN-OKC (YES @ 53c, 3.00u) — paper_unverified**
- *Entry reason:* SIM-FULLGAME-ML: model 0.748 vs market 0.53 → edge +0.218; 8/10 gates
- *Model vs market:* model 74.8% vs market 53.0% → edge 21.8%
- *Gates:* 8/10 (threshold 75%) → **TRADE**
- *Market conditions:* spread 3c, volume 0, demo book
- *Exit rule:* Hold to settlement; optional early exit only if price >= 0.92 (>=92c) or disagreement > 10 pts after a mid-game injury report.
- *Execution note:* demo API unavailable: no KALSHI_KEY_ID/KALSHI_PRIVATE_KEY
- *Outcome:* open — awaiting a verified official final score
- *Lesson:* 

**Trade 3 — KXNBAGAME-26DEC25BOSMIA-BOS (YES @ 59c, 2.65u) — demo_failed**
- *Entry reason:* SIM-FULLGAME-ML: model 0.749 vs market 0.59 → edge +0.159; 8/10 gates
- *Model vs market:* model 74.9% vs market 59.0% → edge 15.9%
- *Gates:* 8/10 (threshold 75%) → **TRADE**
- *Market conditions:* spread 12c, volume 0, demo book
- *Exit rule:* Hold to settlement; optional early exit only if price >= 0.92 (>=92c) or disagreement > 10 pts after a mid-game injury report.
- *Note:* this attempt hit the retired legacy order endpoint (410). The V2 path has since been implemented and verified live — see §1.1 Venue & execution evidence.
- *Outcome:* open — awaiting a verified official final score
- *Lesson:* 

**Trade 4 — KXNBAGAME-26DEC25NYKSAS-NYK (NO @ 43c, 0.78u) — demo_failed**
- *Entry reason:* SIM-FULLGAME-ML: model 0.471 vs market 0.43 → edge +0.099; 9/10 gates
- *Model vs market:* model 47.1% vs market 43.0% → edge 9.9%
- *Gates:* 9/10 (threshold 75%) → **TRADE**
- *Market conditions:* spread 4c, volume 0, demo book
- *Exit rule:* Hold to settlement; optional early exit only if price >= 0.92 (>=92c) or disagreement > 10 pts after a mid-game injury report.
- *Note:* this attempt hit the retired legacy order endpoint (410). The V2 path has since been implemented and verified live — see §1.1 Venue & execution evidence.
- *Outcome:* open — awaiting a verified official final score
- *Lesson:* 

**Trade 5 — KXNBAGAME-26DEC25GSWDEN-GSW (NO @ 61c, 0.66u) — demo_failed**
- *Entry reason:* SIM-FULLGAME-ML: model 0.657 vs market 0.61 → edge -0.267; 9/10 gates
- *Model vs market:* model 65.7% vs market 61.0% → edge -26.7%
- *Gates:* 9/10 (threshold 75%) → **TRADE**
- *Market conditions:* spread 4c, volume 120, demo book
- *Exit rule:* Hold to settlement; optional early exit only if price >= 0.92 (>=92c) or disagreement > 10 pts after a mid-game injury report.
- *Note:* this attempt hit the retired legacy order endpoint (410). The V2 path has since been implemented and verified live — see §1.1 Venue & execution evidence.
- *Outcome:* open — awaiting a verified official final score
- *Lesson:* 

**Trade 6 — BT-2026-12-11-SASNYK (NO @ 39.1c, 0.98u) — backtest_synthetic**
- *Entry reason:* backtest 2026-12-11: NO model 0.442 vs synthetic price 0.391; disagreement 2.01 pts; 10/10 historical gates
- *Model vs market:* model 44.2% vs market 39.1% → edge 5.1%
- *Gates:* 10/10 (threshold 75%) → **TRADE**
- *Market conditions:* synthetic market price (fixture); live book unavailable historically
- *Exit rule:* hold to settlement (fixture final)
- *Outcome:* win · PnL +0.596u · settlement FIXTURE-052c2516efb2
- *Lesson:* edge materialised

**Trade 7 — BT-2026-12-13-SASNYK (NO @ 37.2c, 1.34u) — backtest_synthetic**
- *Entry reason:* backtest 2026-12-13: NO model 0.442 vs synthetic price 0.372; disagreement 2.01 pts; 10/10 historical gates
- *Model vs market:* model 44.2% vs market 37.2% → edge 7.0%
- *Gates:* 10/10 (threshold 75%) → **TRADE**
- *Market conditions:* synthetic market price (fixture); live book unavailable historically
- *Exit rule:* hold to settlement (fixture final)
- *Outcome:* win · PnL +0.842u · settlement FIXTURE-64e53f3fcdad
- *Lesson:* edge materialised

**Trade 8 — BT-2026-12-14-PHILAL (NO @ 30.3c, 1.19u) — backtest_synthetic**
- *Entry reason:* backtest 2026-12-14: NO model 0.361 vs synthetic price 0.303; disagreement 0.49 pts; 10/10 historical gates
- *Model vs market:* model 36.1% vs market 30.3% → edge 5.8%
- *Gates:* 10/10 (threshold 75%) → **TRADE**
- *Market conditions:* synthetic market price (fixture); live book unavailable historically
- *Exit rule:* hold to settlement (fixture final)
- *Outcome:* win · PnL +0.828u · settlement FIXTURE-0366122f5961
- *Lesson:* edge materialised

**Trade 9 — BT-2026-12-15-MIABOS (YES @ 73.2c, 0.28u) — backtest_synthetic**
- *Entry reason:* backtest 2026-12-15: YES model 0.749 vs synthetic price 0.732; disagreement 3.26 pts; 9/10 historical gates
- *Model vs market:* model 74.9% vs market 73.2% → edge 1.7%
- *Gates:* 9/10 (threshold 75%) → **TRADE**
- *Failed gates:* B04
- *Market conditions:* synthetic market price (fixture); live book unavailable historically
- *Exit rule:* hold to settlement (fixture final)
- *Outcome:* win · PnL +0.076u · settlement FIXTURE-5f34fc7f7ad2
- *Lesson:* edge materialised

**Trade 10 — BT-2026-12-17-DENGSW (NO @ 54.2c, 1.22u) — backtest_synthetic**
- *Entry reason:* backtest 2026-12-17: NO model 0.629 vs synthetic price 0.542; disagreement 7.12 pts; 8/10 historical gates
- *Model vs market:* model 62.8% vs market 54.2% → edge 8.6%
- *Gates:* 8/10 (threshold 75%) → **TRADE**
- *Failed gates:* B03, B06
- *Market conditions:* synthetic market price (fixture); live book unavailable historically
- *Exit rule:* hold to settlement (fixture final)
- *Outcome:* loss · PnL -0.661u · settlement FIXTURE-c307dfb27819
- *Lesson:* blend lost; inspect disagreement, rest/travel and injury inputs

**Trade 11 — BT-2026-12-18-MINOKC (NO @ 22.7c, 0.42u) — backtest_synthetic**
- *Entry reason:* backtest 2026-12-18: NO model 0.252 vs synthetic price 0.227; disagreement 3.28 pts; 9/10 historical gates
- *Model vs market:* model 25.2% vs market 22.7% → edge 2.5%
- *Gates:* 9/10 (threshold 75%) → **TRADE**
- *Failed gates:* B04
- *Market conditions:* synthetic market price (fixture); live book unavailable historically
- *Exit rule:* hold to settlement (fixture final)
- *Outcome:* loss · PnL -0.095u · settlement FIXTURE-d012c9a41177
- *Lesson:* blend lost; inspect disagreement, rest/travel and injury inputs

**Trade 12 — BT-2026-12-19-MINOKC (NO @ 20.2c, 0.83u) — backtest_synthetic**
- *Entry reason:* backtest 2026-12-19: NO model 0.252 vs synthetic price 0.202; disagreement 3.28 pts; 10/10 historical gates
- *Model vs market:* model 25.2% vs market 20.2% → edge 5.0%
- *Gates:* 10/10 (threshold 75%) → **TRADE**
- *Market conditions:* synthetic market price (fixture); live book unavailable historically
- *Exit rule:* hold to settlement (fixture final)
- *Outcome:* loss · PnL -0.168u · settlement FIXTURE-1b0089505ae9
- *Lesson:* blend lost; inspect disagreement, rest/travel and injury inputs

**Trade 13 — BT-2026-12-20-MIABOS (NO @ 17.7c, 1.23u) — backtest_synthetic**
- *Entry reason:* backtest 2026-12-20: NO model 0.251 vs synthetic price 0.177; disagreement 3.26 pts; 10/10 historical gates
- *Model vs market:* model 25.1% vs market 17.7% → edge 7.4%
- *Gates:* 10/10 (threshold 75%) → **TRADE**
- *Market conditions:* synthetic market price (fixture); live book unavailable historically
- *Exit rule:* hold to settlement (fixture final)
- *Outcome:* win · PnL +1.013u · settlement FIXTURE-1e80b66d0f88
- *Lesson:* edge materialised

**Trade 14 — BT-2026-12-21-SASNYK (YES @ 51.3c, 0.85u) — backtest_synthetic**
- *Entry reason:* backtest 2026-12-21: YES model 0.558 vs synthetic price 0.513; disagreement 2.01 pts; 10/10 historical gates
- *Model vs market:* model 55.8% vs market 51.3% → edge 4.5%
- *Gates:* 10/10 (threshold 75%) → **TRADE**
- *Market conditions:* synthetic market price (fixture); live book unavailable historically
- *Exit rule:* hold to settlement (fixture final)
- *Outcome:* win · PnL +0.413u · settlement FIXTURE-adf9f11d3ced
- *Lesson:* edge materialised

**Trade 15 — BT-2026-12-22-PHILAL (YES @ 59.1c, 0.97u) — backtest_synthetic**
- *Entry reason:* backtest 2026-12-22: YES model 0.639 vs synthetic price 0.591; disagreement 0.49 pts; 10/10 historical gates
- *Model vs market:* model 63.9% vs market 59.1% → edge 4.8%
- *Gates:* 10/10 (threshold 75%) → **TRADE**
- *Market conditions:* synthetic market price (fixture); live book unavailable historically
- *Exit rule:* hold to settlement (fixture final)
- *Outcome:* loss · PnL -0.575u · settlement FIXTURE-6f3314e9bd9f
- *Lesson:* blend lost; inspect disagreement, rest/travel and injury inputs

**Trade 16 — BT-2026-12-23-MINOKC (NO @ 20.6c, 0.76u) — backtest_synthetic**
- *Entry reason:* backtest 2026-12-23: NO model 0.252 vs synthetic price 0.206; disagreement 3.28 pts; 10/10 historical gates
- *Model vs market:* model 25.2% vs market 20.6% → edge 4.6%
- *Gates:* 10/10 (threshold 75%) → **TRADE**
- *Market conditions:* synthetic market price (fixture); live book unavailable historically
- *Exit rule:* hold to settlement (fixture final)
- *Outcome:* loss · PnL -0.157u · settlement FIXTURE-dcfca01cc39a
- *Lesson:* blend lost; inspect disagreement, rest/travel and injury inputs

**Trade 17 — BT-2026-12-24-PHILAL (YES @ 58.0c, 1.20u) — backtest_synthetic**
- *Entry reason:* backtest 2026-12-24: YES model 0.639 vs synthetic price 0.580; disagreement 0.49 pts; 10/10 historical gates
- *Model vs market:* model 63.9% vs market 58.0% → edge 5.9%
- *Gates:* 10/10 (threshold 75%) → **TRADE**
- *Market conditions:* synthetic market price (fixture); live book unavailable historically
- *Exit rule:* hold to settlement (fixture final)
- *Outcome:* loss · PnL -0.694u · settlement FIXTURE-d4f7635d1f54
- *Lesson:* blend lost; inspect disagreement, rest/travel and injury inputs


## 4. Opportunities considered and rejected
| Ticker | Event | Why rejected | Concerns |
|---|---|---|---|
| KXNBAGAME-26DEC25BOSMIA-BOS | MIA @ BOS | duplicate — identical pick already published in the ledger (7/10 gates would have blocked it); a repeat order is blocked | no double exposure; wait for settlement or a new slate |
| KXNBAGAME-26DEC25LALPHI-LAL | PHI @ LAL | duplicate — identical pick already published in the ledger (8/10 gates would have allowed it); a repeat order is blocked | no double exposure; wait for settlement or a new slate |
| KXNBAGAME-26DEC25OKCMIN-OKC | MIN @ OKC | duplicate — identical pick already published in the ledger (8/10 gates would have allowed it); a repeat order is blocked | no double exposure; wait for settlement or a new slate |
| KXNBAGAME-26DEC25GSWDEN-GSW | DEN @ GSW | duplicate — identical pick already published in the ledger (8/10 gates would have allowed it); a repeat order is blocked | no double exposure; wait for settlement or a new slate |
| KXNBAGAME-26DEC25NYKSAS-NYK | SAS @ NYK | duplicate — identical pick already published in the ledger (8/10 gates would have allowed it); a repeat order is blocked | no double exposure; wait for settlement or a new slate |

## 5. Ranking tables

### 5.1 Best performing trades (by realised PnL; class shown per row)
| Ticker | Strategy | Class | Side | Result | PnL (u) | Edge at entry |
|---|---|---|---|---|---|---|
| BT-2026-12-20-MIABOS | SIM-FULLGAME-ML | backtest_synthetic | NO | win | +1.013 | 7.4% |
| BT-2026-12-13-SASNYK | SIM-FULLGAME-ML | backtest_synthetic | NO | win | +0.842 | 7.0% |
| BT-2026-12-14-PHILAL | SIM-FULLGAME-ML | backtest_synthetic | NO | win | +0.828 | 5.8% |
| BT-2026-12-11-SASNYK | SIM-FULLGAME-ML | backtest_synthetic | NO | win | +0.596 | 5.1% |
| BT-2026-12-21-SASNYK | SIM-FULLGAME-ML | backtest_synthetic | YES | win | +0.413 | 4.5% |
| BT-2026-12-15-MIABOS | SIM-FULLGAME-ML | backtest_synthetic | YES | win | +0.076 | 1.7% |
| BT-2026-12-18-MINOKC | SIM-FULLGAME-ML | backtest_synthetic | NO | loss | -0.095 | 2.5% |
| BT-2026-12-23-MINOKC | SIM-FULLGAME-ML | backtest_synthetic | NO | loss | -0.157 | 4.6% |
| BT-2026-12-19-MINOKC | SIM-FULLGAME-ML | backtest_synthetic | NO | loss | -0.168 | 5.0% |
| BT-2026-12-22-PHILAL | SIM-FULLGAME-ML | backtest_synthetic | YES | loss | -0.575 | 4.8% |

### 5.2 By trade type
| Strategy | Market type | n | Hit | PnL (u) | ROI |
|---|---|---|---|---|---|
| SIM-FULLGAME-ML | moneyline | 12 | 50.0% | +1.419 | 12.6% |
| SIM-FULLGAME-ML | unknown | 0 | n/a | +0.000 | 0.0% |

### 5.3 By event type (all evaluated events)
| Category | Events | Traded | Settled | Hit | Net (u) | Brier |
|---|---|---|---|---|---|---|
| NBA | 5 | 0 | 0 | n/a | +0.000 | n/a |

## 6. Correlation & calibration analysis
| Relationship | Pearson r | Interpretation |
|---|---|---|
| edge at entry vs PnL | 0.1135 | positive ⇒ edge sizing is informative |
| model probability vs outcome | 0.067 | proxy for discrimination (small samples are noisy) |
| parlay leg rho (table) | n/a | measured/placeholder — see docs/METHODOLOGY.md §7 |

Calibration: mean model probability 45.6% vs realised hit rate 50.0% (gap 4.4%).

## 7. Weather markets deep-dive
_How forecasts, actual conditions, forecast revisions, and unexpected events move contract prices._
| Market | Forecast | Revision (F) | Ensemble spread | Price | Model | Edge | Gates | Decision |
|---|---|---|---|---|---|---|---|---|
| KXHIGHNY-26DEC25-T40 | 41F | 2.5 | 2.1 | 58c | 64.0% | 6.0% | 10/10 | TRADE |
| KXHIGHCHI-26DEC25-T32 | 30F | -1.5 | 3.6 | 44c | 51.0% | 7.0% | 8/10 | TRADE |

Observed mechanics to test next: (a) revisions within 3h of issuance move prices before the ensemble updates; (b) unexpected warnings (wind, storm) produce the largest jumps; (c) settlement-station mismatch is the dominant tail risk.

## 8. Questions to answer to significantly increase performance
1. 1 connection failures this run — should we add a retry/backoff or an alternate demo host?
2. 2 trades are paper-unverified — what exchange-side evidence (fills endpoint) is needed to confirm them?
3. Gate G06 failed 1× — which threshold sub-condition is binding, and can it be re-specified without weakening the hypothesis?
4. Gate G07 failed 4× — which threshold sub-condition is binding, and can it be re-specified without weakening the hypothesis?
5. Gate G10 failed 5× — which threshold sub-condition is binding, and can it be re-specified without weakening the hypothesis?
6. Does estimator disagreement predict realised error? Fit error ~ disagreement and report R² on out-of-sample slates.
7. Is the 4-cent edge threshold optimal, or does ROI peak at 6–8c with fewer trades? Sweep and report the curve.
8. How much does the closing line beat the model (log-loss), and does a 0.7 market weight improve the blend?
9. What is the realised rho between legs of the 9-of-10 prop parlay versus the table value?
10. Do back-to-back fades hold after controlling for opponent strength? (interaction term test)
11. How large is the injury-report revision surprise effect on price within 15 minutes of release?
12. For weather: what is the hit-rate of contract price vs the NWS revision 3h before settlement?
13. Which market types have the worst fill quality (slippage model vs quoted price)?
14. Does luck z-score reversion survive a 10-game look-ahead bias check?
15. What share of ROI comes from the top 5% of trades (concentration / tail risk)?
16. Are the two estimators independent, or do they share inputs that inflate apparent agreement?
17. What is the minimum sample to distinguish ROI=0 from ROI=+5% at 80% power?

## 9. Suggestions — proposed, tested, implemented
| ID | Action | Target | Why | Test | Status |
|---|---|---|---|---|---|
| S-02 | loosen_or_fix | G10 | fails most often (5 events) | A/B the gate at 0.5x threshold on out-of-sample slates | proposed |
| S-04 | add | closing-line weight | market prior is the strongest single predictor in sports | log-loss comparison of blend weights 0.3/0.5/0.7 OOS | proposed |
| S-05 | add | injury in-game minutes redistribution | requires per-player minutes model, currently aggregate only | simulate win-prob swings with/without redistribution | proposed |

## 10. Limitations (manual review)
- Kalshi demo REST/WebSocket are unreachable from this sandbox (egress allowlist); GitHub Actions runs the same code with KALSHI_KEY_ID / KALSHI_PRIVATE_KEY.
- Official sports data endpoints (nba.com, official.nba.com) are unreachable here; fixtures are used so the pipeline remains provable end-to-end, and are labelled.
- No WebSocket streaming client in stdlib: tracking uses polling/fixtures; a WS reader is specified in docs/METHODOLOGY.md §9 for a runner with egress.
- Injury PDFs cannot be downloaded here; ingestion/diff/archive logic is exercised on text extracts committed to data/injuries.
- GitHub Projects (classic) API is deprecated for this account; coordination uses Issues with a structured board table in SUPREME_MASTER_RESEARCH_LINKS.md.
- gh project CLI unavailable (gh 2.23.0) — issue-based claims are the fallback.

## 11. Flagged for Review
- **Official-source refresh (schedule/stats/standings/injuries)** — 1/6 official endpoints unreachable from this runner; synthetic fixtures used and every dependent number is labelled SYNTHETIC · [source](data/connection-log.jsonl) · `data/sample/`
- **Fixture finals are not verified official scores** — settlement stamps on backtest trades are FIXTURE-* and must not be read as verified settlements · [source](https://official.nba.com/nba-injury-report-2025-26-season/)
- **Execution-path validation order (not a strategy trade)** — demo write-path check on KXNBAGAME-26DEC27MINGSW-GSW at 10c x1 -> accepted_and_cancelled, cancel=ok. Deliberately priced 5c below the bid so it rests unfilled; excluded from every P&L figure. · [source](data/connection-log.jsonl)
- **Parlay rho values are placeholder** — RHO_TABLE entries are documented defaults, not yet measured on out-of-sample legs; both naive and rho prices are printed · [source](savehumanity/simulation.py#RHO_TABLE)

---
_Demo account only. No real-money order was or will be placed. Every number here is reproducible from the committed artefacts; see `SUPREME_MASTER_RESEARCH_LINKS.md` for the full resource map._
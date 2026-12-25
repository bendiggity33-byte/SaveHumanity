# TRADE ANALYSIS & STRATEGY RESEARCH REPORT

_Generated 2026-12-25T21:13:41Z UTC · Session arena-3c53ee4a · Label: SYNTHETIC FIXTURE + DEMO/evaluate-only_

> Every decision below — accepted or rejected — carries its reasoning, the 10 validation-gate verdicts, model vs market probabilities, estimator disagreement (headline confidence), and 1-unit sizing. Projection numbers are never blended into bet records.

## 1. Every trade / candidate decision (reasoning for entry AND exit)
| Candidate | Strategy | Type | Ticker | Side | p_model | p_market* | Disagree | Gates | GateOK | Execution |
|---|---|---|---|---|---|---|---|---|---|---|
| SYN-GAME-001 | STRAT-NBA-GAME-SIM@v1 | game | SYN-GAME-01 | yes | 0.717 | 0.563 | 0.094 | 10/10 | YES | not placed |
| SYN-PROP-001 | STRAT-NBA-PROP-9OF10@v1 | player_prop | SYN-PROP-01 | yes | 0.922 | 0.539 | 0.174 | 9/10 | YES | not placed |
| SYN-PROP-002-REJECT | STRAT-NBA-PROP-9OF10@v1 | player_prop | SYN-PROP-02 | yes | 0.000 | 0.510 | 0.000 | 8/10 | no | not placed |

* p_market = de-vigged market probability. Disagreement = |pA−pB| is the primary confidence signal; blends appear in per-trade detail below.

### Per-trade reasoning (why entered, why exited/not entered)
- **SYN-GAME-001** — ACCEPT: 10/10 gates passed (pass_fraction=1.00, threshold=0.75); failed gates: none. Model prob=0.7165, market de-vigged=0.5631067961165048, disagreement=0.09358136905984715. 1 unit = $100.00 (1% of $10,000 demo bankroll). Confidence score 4/6 -> 1.5x ladder, Kelly cap 8.125 units -> final 1.500 units = $150.00 -> 258 contracts @ $0.5800 (modelled fee $4.3994). EV/$1 net of modelled fee+slippage = 0.1801.
  - `G1` PASS — Data freshness & provenance: Official-source inputs must exist, carry provenance (URL+time+sha256), and be fresh. Satisfied. (value: age_h=1.0; threshold: provenance present and age_h<=36.0)
  - `G2` PASS — Estimator agreement (disagreement): The two independent estimators must roughly agree; their disagreement is the headline confidence signal. Large disagreement = model uncertainty too high to bet. (value: disagreement=0.09358136905984715; threshold: |pA-pB|<=0.12)
  - `G3` PASS — Edge after costs: Expected value per $1 staked, net of modelled Kalshi fees and a slippage buffer, must clear the minimum. Gross edge without costs does not count. (value: EV/$1=0.18008275862068973; threshold: >=0.03)
  - `G4` PASS — Simulation stability: Monte Carlo standard error must be small enough that the estimated probability is decision-grade, with a minimum simulation count. (value: se=0.007126144644897408 n_sims=4000; threshold: n_sims>=2000 and SE<=0.02)
  - `G5` PASS — Out-of-sample track record: Walk-forward out-of-sample log-loss must exist and be at least as good as the market/opening prior. No OOS sample = no trade (prevents fitting noise). (value: oos_n=32 logloss=0.5717862271265419 market_logloss=0.69; threshold: n>=20 and model log-loss <= market prior log-loss)
  - `G6` PASS — Market liquidity & quote sanity: Executable price must be sane (not pinned at 0/1), spread tight enough, quote fresh. (value: spread=0.030000000000000027 quote_age_s=30; threshold: spread<=0.10 and age<=120s)
  - `G7` PASS — Injury report current & accounted: Latest official injury report (with revision + retrieval times) must be loaded and material absences must be reflected in the simulation inputs. (value: fresh=True accounted=True; threshold: both true)
  - `G8` PASS — Luck noise band: A team winning far more (or less) than its point differential implies is probably lucky; strategies leaning on it are refused (regression risk). (value: max|luck_z|=0.3124566900901725 leans_flagged=False; threshold: |z|<=2.0 and strategy does not lean on an out-of-band team)
  - `G9` PASS — Risk & exposure limits: Portfolio-level caps (daily exposure, per-event cap, bankroll sufficiency) must hold after this trade. MANDATORY: cannot be outvoted. (value: exposure_after=1.0 units; threshold: <=10.0 units/day cap)
  - `G10` PASS — Preregistration & settlement clarity: Strategy must be frozen in a preregistration file before its first bet, the market settlement rule must be unambiguous, the market open, and execution demo-only. MANDATORY: cannot be outvoted. (value: prereg=True rule=True open=True demo=True; threshold: all true)
- **SYN-PROP-001** — ACCEPT: 9/10 gates passed (pass_fraction=0.90, threshold=0.75); failed gates: ['G2']. Model prob=0.922, market de-vigged=0.5392156862745099, disagreement=0.17375000000000007. 1 unit = $100.00 (1% of $10,000 demo bankroll). Confidence score 4/6 -> 1.5x ladder, Kelly cap 20.667 units -> final 1.500 units = $150.00 -> 272 contracts @ $0.5500 (modelled fee $4.7124). EV/$1 net of modelled fee+slippage = 0.6267.
  - `G1` PASS — Data freshness & provenance: Official-source inputs must exist, carry provenance (URL+time+sha256), and be fresh. Satisfied. (value: age_h=1.0; threshold: provenance present and age_h<=36.0)
  - `G2` FAIL — Estimator agreement (disagreement): The two independent estimators must roughly agree; their disagreement is the headline confidence signal. Large disagreement = model uncertainty too high to bet. (value: disagreement=0.17375000000000007; threshold: |pA-pB|<=0.12)
  - `G3` PASS — Edge after costs: Expected value per $1 staked, net of modelled Kalshi fees and a slippage buffer, must clear the minimum. Gross edge without costs does not count. (value: EV/$1=0.6266818181818181; threshold: >=0.03)
  - `G4` PASS — Simulation stability: Monte Carlo standard error must be small enough that the estimated probability is decision-grade, with a minimum simulation count. (value: se=0.004240165091125579 n_sims=4000; threshold: n_sims>=2000 and SE<=0.02)
  - `G5` PASS — Out-of-sample track record: Walk-forward out-of-sample log-loss must exist and be at least as good as the market/opening prior. No OOS sample = no trade (prevents fitting noise). (value: oos_n=32 logloss=0.5717862271265419 market_logloss=0.69; threshold: n>=20 and model log-loss <= market prior log-loss)
  - `G6` PASS — Market liquidity & quote sanity: Executable price must be sane (not pinned at 0/1), spread tight enough, quote fresh. (value: spread=0.020000000000000018 quote_age_s=30; threshold: spread<=0.10 and age<=120s)
  - `G7` PASS — Injury report current & accounted: Latest official injury report (with revision + retrieval times) must be loaded and material absences must be reflected in the simulation inputs. (value: fresh=True accounted=True; threshold: both true)
  - `G8` PASS — Luck noise band: A team winning far more (or less) than its point differential implies is probably lucky; strategies leaning on it are refused (regression risk). (value: max|luck_z|=None leans_flagged=None; threshold: |z|<=2.0 and strategy does not lean on an out-of-band team)
  - `G9` PASS — Risk & exposure limits: Portfolio-level caps (daily exposure, per-event cap, bankroll sufficiency) must hold after this trade. MANDATORY: cannot be outvoted. (value: exposure_after=1.0 units; threshold: <=10.0 units/day cap)
  - `G10` PASS — Preregistration & settlement clarity: Strategy must be frozen in a preregistration file before its first bet, the market settlement rule must be unambiguous, the market open, and execution demo-only. MANDATORY: cannot be outvoted. (value: prereg=True rule=True open=True demo=True; threshold: all true)
- **SYN-PROP-002-REJECT** — REJECT: 8/10 gates passed (pass_fraction=0.80, threshold=0.75); failed gates: ['G3', 'G7']. Model prob=0.0, market de-vigged=0.5098039215686274, disagreement=0.0. 1 unit = $100.00 (1% of $10,000 demo bankroll). Confidence score 1/6 -> 0.5x ladder, Kelly cap 0.000 units -> final 0.500 units = $50.00 -> 96 contracts @ $0.5200 (modelled fee $1.6773). EV/$1 net of modelled fee+slippage = -1.0528.
  - `G1` PASS — Data freshness & provenance: Official-source inputs must exist, carry provenance (URL+time+sha256), and be fresh. Satisfied. (value: age_h=1.0; threshold: provenance present and age_h<=36.0)
  - `G2` PASS — Estimator agreement (disagreement): The two independent estimators must roughly agree; their disagreement is the headline confidence signal. Large disagreement = model uncertainty too high to bet. (value: disagreement=0.0; threshold: |pA-pB|<=0.12)
  - `G3` FAIL — Edge after costs: Expected value per $1 staked, net of modelled Kalshi fees and a slippage buffer, must clear the minimum. Gross edge without costs does not count. (value: EV/$1=-1.0528307692307692; threshold: >=0.03)
  - `G4` PASS — Simulation stability: Monte Carlo standard error must be small enough that the estimated probability is decision-grade, with a minimum simulation count. (value: se=0.0 n_sims=4000; threshold: n_sims>=2000 and SE<=0.02)
  - `G5` PASS — Out-of-sample track record: Walk-forward out-of-sample log-loss must exist and be at least as good as the market/opening prior. No OOS sample = no trade (prevents fitting noise). (value: oos_n=32 logloss=0.5717862271265419 market_logloss=0.69; threshold: n>=20 and model log-loss <= market prior log-loss)
  - `G6` PASS — Market liquidity & quote sanity: Executable price must be sane (not pinned at 0/1), spread tight enough, quote fresh. (value: spread=0.020000000000000018 quote_age_s=30; threshold: spread<=0.10 and age<=120s)
  - `G7` FAIL — Injury report current & accounted: Latest official injury report (with revision + retrieval times) must be loaded and material absences must be reflected in the simulation inputs. (value: fresh=True accounted=False; threshold: both true)
  - `G8` PASS — Luck noise band: A team winning far more (or less) than its point differential implies is probably lucky; strategies leaning on it are refused (regression risk). (value: max|luck_z|=None leans_flagged=None; threshold: |z|<=2.0 and strategy does not lean on an out-of-band team)
  - `G9` PASS — Risk & exposure limits: Portfolio-level caps (daily exposure, per-event cap, bankroll sufficiency) must hold after this trade. MANDATORY: cannot be outvoted. (value: exposure_after=1.0 units; threshold: <=10.0 units/day cap)
  - `G10` PASS — Preregistration & settlement clarity: Strategy must be frozen in a preregistration file before its first bet, the market settlement rule must be unambiguous, the market open, and execution demo-only. MANDATORY: cannot be outvoted. (value: prereg=True rule=True open=True demo=True; threshold: all true)

## 2. Ranking — best performing event types
| Event type | Candidates | Demo-placed | Gate-passed | Performance |
|---|---|---|---|---|
| game | 1 | 0 | 1 | no settlements yet |
| player_prop | 2 | 0 | 1 | no settlements yet |

## 3. Ranking — trades & strategies (settled only)
| Strategy | n settled | OOS log-loss model | OOS log-loss market | ROI | corr(p,outcome) | Beats mkt OOS? |
|---|---|---|---|---|---|---|
| STRAT-NBA-GAME-SIM@v1 | 24 | 0.9163 | 0.844 | 0.02 | 1.0 | False |

## 4. Weather markets — forecast vs price investigation
- [fixture] No weather candidates in synthetic slate.
- [live design] NWS hourly revisions are diffed per point; join with weather-market ticks to measure lag (IMP-03).

## 5. Sharp moves (≥ $0.10) — cause hunting
- None detected in stored ticks yet.

## 6. Questions whose answers would most increase performance
- Does the 8/10-gate band (75–89% pass) actually make money OOS, or should the threshold rise to 90%? (IMP-02)
- Which gates discriminate winners from losers in ablation — and which two gates are pure noise right now?
- How large is estimation error in the Kalshi fee model vs realised demo fills? (IMP-01)
- Do NWS forecast revisions move Kalshi weather prices, with what lag, and is the lag tradeable? (IMP-03)
- How much do Out-star injuries move teammates' prop means in sims vs reality? (IMP-04)
- Is closing-line value positive per strategy? (IMP-05) — the cleanest promotion criterion.
- What is measured rho for same-game player-leg pairs, and how badly does the naive product overprice parlays?
- Does Estimator B's market anchor beat pure model OOS once n≥100 — if not, is the 'model' adding anything?
- For NFL/NCAA: can official feeds be parsed reliably enough to pass provenance gates, or do those leagues stay projection-only?
- What spread/quote-age limits maximise fill quality on the demo book without missing moves?

## 7. Limitations (manual review)
- FIXTURE RUN: all inputs are the labelled synthetic slate, not official data.
- Sandbox cannot reach Kalshi/NBA/NWS; live runs execute in GitHub Actions.

## 8. Flagged for review
- See docs/FLAGGED_FOR_REVIEW.md (unverified endpoints, fee-model assumption, home-team=yes mapping assumption, sandbox network limits).

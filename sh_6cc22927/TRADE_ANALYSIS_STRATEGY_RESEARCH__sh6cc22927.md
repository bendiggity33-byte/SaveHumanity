# TRADE ANALYSIS & STRATEGY RESEARCH — session sh6cc22927

_Generated 2026-12-28T00:35:41Z from read-only DB `data/savehumanity.db`. Kalshi DEMO only; no orders placed by this analysis. Seed/synthetic rows are labeled and never authorize bets._

## 1. Gate taxonomy audit (which ten gates?)

Three rosters coexist; all require >=75% (8/10) + hard PROVENANCE and RISK_LIMITS. Full crosswalk (also `savehumanity/gate_taxonomy.py`):

| ID | Legacy (gates.py) name | Canonical gate_key | sports | market_slate | legacy_context | Hard/Advisory | Threshold difference vs execution |
|---|---|---|---|---|---|---|---|
| G01 | DATA_FRESHNESS | `freshness` | yes | yes | yes | — | legacy: single 48h age limit; execution: per-feed SLAs (schedule 24h, injuries 12h, stats 168h, market 1h) |
| G02 | PROVENANCE_VERIFIED | `provenance` | yes | yes | yes | HARD | identical hard gate everywhere: official source + payload hash |
| G03 | EDGE_VS_MARKET | `edge_vs_market` | — | yes | yes | — | market-slate only; max-gap sanity (<=0.20) and ask>=0.10 apply there, legacy API checks only edge>=0.03 |
| G04 | EXPECTED_VALUE_AFTER_FEES | `edge_ev` | yes | yes | yes | — | legacy: EV>0.00; execution: EV>=min_ev_per_contract_usd (0.03) |
| G05 | ESTIMATOR_AGREEMENT | `agreement` | yes | yes | yes | — | same 0.15 cap; market-slate measures MC-vs-market-complement disagreement |
| G06 | LUCK_WITHIN_NOISE_BAND | `luck_band` | yes | — | yes | — | sports only (relied-on team inside |z|<=2); market slate has no team form |
| G07 | INJURY_STATUS_KNOWN | `injury_risk` | yes | — | yes | — | sports only (swing<=0.10 and no unpriced OUT); market slate has no injury feed |
| G08 | REST_AND_TRAVEL_COMPUTED | `rest_travel` | — | — | yes | ADVISORY in execution | weighted ONLY in legacy_context; advisory (non-voting) in both execution profiles |
| G09 | LIQUIDITY | `liquidity` | yes | yes | yes | — | legacy: spread<=0.10 and OI>0; execution: spread<=0.06 and OI>=50 (market slate requires EVERY leg to pass) |
| G10 | RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES | `risk_limits` | yes | yes | yes | HARD | identical hard gate everywhere: demo-only, 1-unit ladder, daily cap, no duplicate |
| — | (execution only) | `sample_mc` | yes | yes | — | — | simulation count >= min_simulations and MC stderr <= max; legacy API has no MC gate |
| — | (execution only) | `concentration` | yes | yes | — | — | per-event exposure incl. new trade <= 20% bankroll; legacy API folds this into G10 daily cap |
| — | (execution only) | `event_integrity` | — | yes | — | — | exactly two complementary legs, one batch, equal future close; no legacy counterpart |

Persisted pass rates by canonical gate key (bottlenecks first):

| gate_key | n | passed | pass_rate | denominator note |
|---|---|---|---|---|
| risk_limits | 193 | 42 | 0.2176 | both profiles |
| edge_ev | 193 | 59 | 0.3057 | both profiles |
| provenance | 193 | 89 | 0.4611 | both profiles |
| liquidity | 193 | 91 | 0.4715 | both profiles |
| agreement | 193 | 130 | 0.6736 | both profiles |
| edge_vs_market | 89 | 67 | 0.7528 | market profile only |
| freshness | 193 | 170 | 0.8808 | both profiles |
| concentration | 193 | 193 | 1.0 | both profiles |
| event_integrity | 89 | 89 | 1.0 | market profile only |
| injury_risk | 104 | 104 | 1.0 | sports profile only |
| luck_band | 104 | 104 | 1.0 | sports profile only |
| sample_mc | 193 | 193 | 1.0 | both profiles |

Gates per signal: [{'cnt': 10, 'n': 193}] — every signal carries exactly its profile's ten weighted rows.

RISK_LIMITS failures decompose mostly into `units=0` (staking ladder sized no bet): share of top-8 failure values = 0.8963. That is an upstream EV/disagreement outcome surfacing in the hard gate, not a risk-control defect.

| value | n | cause |
|---|---|---|
| units=0.0 used_today=2.5 dup=False execution_ready=True | 54 | units=0 (staking ladder sized no bet) |
| units=0 used_today=0 dup=False | 30 | units=0 (staking ladder sized no bet) |
| units=0.0 used_today=1.25 dup=False execution_ready=True | 12 | units=0 (staking ladder sized no bet) |
| units=0.0 used_today=2.5 dup=False execution_ready=False | 10 | units=0 (staking ladder sized no bet) |
| units=0.0 used_today=0.0 dup=False execution_ready=True | 10 | units=0 (staking ladder sized no bet) |
| units=0.25 used_today=2.5 dup=True execution_ready=True | 8 | other (see value) |
| units=0.25 used_today=2.5 dup=False execution_ready=False | 6 | other (see value) |
| units=0.0 used_today=0.0 dup=False execution_ready=False | 5 | units=0 (staking ladder sized no bet) |

## 2. Every demo trade — reasoning, exit, ROI

Totals: 10 trades, 2 closed, realised PnL $-0.59 on $4.84 closed stake (ROI -0.1219), resting stake $18.71. ROI on n_closed<30 is noise; threshold tuning prohibited until settled n>=30

ROI by event type (closed trades only; resting stake shown separately):

| category | trades | closed | pnl_usd | closed_stake | ROI |
|---|---|---|---|---|---|
| NBA | 10 | 2 | -0.59 | 4.84 | -0.1219 |

### Trade #1 — `KXNBAGAME-26DEC25PHILAL-LAL` yes x125 @ $0.02 (0.25 units, stake $2.5)
- Status `closed`, strategy `SH-STRAT-005-market-slate-neutral-fullgame-v1`, source `kalshi_demo`; PnL -1.25, ROI -0.5, outcome None.
- Entry reasoning: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.239/contract at ask $0.02; tier=Low Low tier: disagreement=0.5215 EV=$0.2394/contract edge_pct=12.037 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.246; kelly=0.246; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 162878s
- Exit reasoning: HARD_STOP: held-side price <= 50% of entry (entry=$0.02 now=$0.01 adverse=$0.01 gain=$-0.01 EV_now=$0.250) [exit_coid=sh-8c1364ac6a9f33001ae618e5]
- **FLAG:** entry $0.02 < min_entry $0.10 (pre-edge-sanity incident trade; now hard-blocked by EDGE_VS_MARKET)
- **FLAG:** entry disagreement 0.5215 > max sane gap 0.2 (model-vs-market gap now treated as model error)

### Trade #2 — `KXNBAGAME-26DEC25OKCMIN-OKC` yes x6 @ $0.39 (0.25 units, stake $2.34)
- Status `closed`, strategy `SH-STRAT-005-market-slate-neutral-fullgame-v1`, source `kalshi_demo`; PnL 0.66, ROI 0.2821, outcome None.
- Entry reasoning: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.39; tier=Low Low tier: disagreement=0.2101 EV=$0.0784/contract edge_pct=0.244 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.156; kelly=0.156; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 173678s
- Exit reasoning: THESIS_INVALIDATED: model EV at current price is negative; simulation no longer supports the position (entry=$0.39 now=$0.50 adverse=$-0.11 gain=$0.11 EV_now=$-0.032) [exit_coid=sh-fc11038f9d4eb4f23c7768b1]
- **FLAG:** entry disagreement 0.2101 > max sane gap 0.2 (model-vs-market gap now treated as model error)

### Trade #3 — `KXNBAGAME-26DEC26PHXDAL-PHX` yes x6 @ $0.36 (0.25 units, stake $2.16)
- Status `resting`, strategy `SH-STRAT-005-market-slate-neutral-fullgame-v1`, source `kalshi_demo`; PnL None, ROI None, outcome None.
- Entry reasoning: gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.089/contract at ask $0.36; tier=Low Low tier: disagreement=0.2308 EV=$0.0893/contract edge_pct=0.293 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.165; kelly=0.165; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 260078s
- Exit reasoning: (still open / resting)
- **FLAG:** entry disagreement 0.2308 > max sane gap 0.2 (model-vs-market gap now treated as model error)

### Trade #4 — `KXNBAGAME-26DEC26MEMLAC-LAC` yes x10 @ $0.25 (0.25 units, stake $2.5)
- Status `resting`, strategy `SH-STRAT-005-market-slate-neutral-fullgame-v1`, source `kalshi_demo`; PnL None, ROI None, outcome None.
- Entry reasoning: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.138/contract at ask $0.25; tier=Low Low tier: disagreement=0.3626 EV=$0.1382/contract edge_pct=0.605 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.202; kelly=0.202; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 269078s
- Exit reasoning: (still open / resting)
- **FLAG:** entry disagreement 0.3626 > max sane gap 0.2 (model-vs-market gap now treated as model error)

### Trade #5 — `KXNBAGAME-26DEC26CHAATL-CHA` yes x6 @ $0.37 (0.25 units, stake $2.22)
- Status `resting`, strategy `SH-STRAT-005-market-slate-neutral-fullgame-v1`, source `kalshi_demo`; PnL None, ROI None, outcome None.
- Entry reasoning: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.057/contract at ask $0.37; tier=Low Low tier: disagreement=0.1671 EV=$0.0572/contract edge_pct=0.199 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.117; kelly=0.117; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 243878s
- Exit reasoning: (still open / resting)

### Trade #6 — `KXNBAGAME-26DEC27PHILAC-LAC` yes x8 @ $0.29 (0.25 units, stake $2.32)
- Status `resting`, strategy `SH-STRAT-005-market-slate-neutral-fullgame-v1`, source `kalshi_demo`; PnL None, ROI None, outcome None.
- Entry reasoning: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.29; tier=Low Low tier: disagreement=0.2641 EV=$0.0776/contract edge_pct=0.317 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.130; kelly=0.130; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 350078s
- Exit reasoning: (still open / resting)
- **FLAG:** entry disagreement 0.2641 > max sane gap 0.2 (model-vs-market gap now treated as model error)

### Trade #7 — `KXNBAGAME-26DEC27CHAMIA-CHA` yes x7 @ $0.35 (0.25 units, stake $2.45)
- Status `resting`, strategy `SH-STRAT-005-market-slate-neutral-fullgame-v1`, source `kalshi_demo`; PnL None, ROI None, outcome None.
- Entry reasoning: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.063/contract at ask $0.35; tier=Low Low tier: disagreement=0.1981 EV=$0.0631/contract edge_pct=0.226 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.122; kelly=0.122; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 339278s
- Exit reasoning: (still open / resting)

### Trade #8 — `KXNBAGAME-26DEC27MILORL-MIL` yes x9 @ $0.27 (0.25 units, stake $2.43)
- Status `resting`, strategy `SH-STRAT-005-market-slate-neutral-fullgame-v1`, source `kalshi_demo`; PnL None, ROI None, outcome None.
- Entry reasoning: gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.046/contract at ask $0.27; tier=Low Low tier: disagreement=0.1805 EV=$0.0465/contract edge_pct=0.223 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.083; kelly=0.083; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 339278s
- Exit reasoning: (still open / resting)

### Trade #9 — `KXNBAGAME-26DEC27OKCHOU-OKC` yes x8 @ $0.29 (0.25 units, stake $2.32)
- Status `resting`, strategy `SH-STRAT-005-market-slate-neutral-fullgame-v1`, source `kalshi_demo`; PnL None, ROI None, outcome None.
- Entry reasoning: gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.120/contract at ask $0.29; tier=Low Low tier: disagreement=0.2883 EV=$0.1197/contract edge_pct=0.463 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.189; kelly=0.189; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 330278s
- Exit reasoning: (still open / resting)
- **FLAG:** entry disagreement 0.2883 > max sane gap 0.2 (model-vs-market gap now treated as model error)

### Trade #10 — `KXNBAGAME-26DEC28CLEBOS-CLE` yes x11 @ $0.21 (0.25 units, stake $2.31)
- Status `resting`, strategy `SH-STRAT-005-market-slate-neutral-fullgame-v1`, source `kalshi_demo`; PnL None, ROI None, outcome None.
- Entry reasoning: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.102/contract at ask $0.21; tier=Low Low tier: disagreement=0.2672 EV=$0.1020/contract edge_pct=0.541 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.144; kelly=0.144; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 432878s
- Exit reasoning: (still open / resting)
- **FLAG:** entry disagreement 0.2672 > max sane gap 0.2 (model-vs-market gap now treated as model error)

Best closed trades ranked by PnL:

| rank | ticker | pnl_usd | stake | ROI | exit |
|---|---|---|---|---|---|
| 1 | KXNBAGAME-26DEC25OKCMIN-OKC | 0.66 | 2.34 | 0.2821 | THESIS_INVALIDATED: model EV at current price is negative; s |
| 2 | KXNBAGAME-26DEC25PHILAL-LAL | -1.25 | 2.5 | -0.5 | HARD_STOP: held-side price <= 50% of entry (entry=$0.02 now= |

## 3. Signals: bets, rejections, counterfactuals

| strategy | decision | n | avg_ev | avg_model | avg_market |
|---|---|---|---|---|---|
| SH-STRAT-001-fullgame-dual-estimator | REJECT | 24 | -0.0109 | 0.5858 | 0.58 |
| SH-STRAT-001-fullgame-dual-estimator-v2 | REJECT | 28 | -0.0109 | 0.5858 | 0.58 |
| SH-STRAT-002-player-prop-edge-z | REJECT | 24 | -0.1265 | 0.401 | 0.51 |
| SH-STRAT-002-player-prop-edge-z-v2 | REJECT | 28 | -0.1265 | 0.401 | 0.51 |
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | BET | 12 | 0.0966 | 0.4046 | 0.2742 |
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | REJECT | 77 | -0.0571 | 0.5024 | 0.5106 |

BET units distribution: {'0.25': 12}; settlements recorded: 0 (0 = no strategy ROI claim is possible yet).

Top REJECTED signals by EV/contract (counterfactual candidates — ranked for review, never auto-promoted; promotion requires the binding gate to be repaired by better data/pricing, pre-registered as a new strategy version):

| id | strategy | ticker | price | EV/contract | model | market |
|---|---|---|---|---|---|---|
| 5 | SH-STRAT-002-player-prop-edge-z | KXNRA-SEEDP026-PROP | 0.51 | 0.24725700000000003 | 0.7748 | 0.51 |
| 13 | SH-STRAT-002-player-prop-edge-z | KXNRA-SEEDP026-PROP | 0.51 | 0.24725700000000003 | 0.7748 | 0.51 |
| 21 | SH-STRAT-002-player-prop-edge-z | KXNRA-SEEDP026-PROP | 0.51 | 0.24725700000000003 | 0.7748 | 0.51 |
| 29 | SH-STRAT-002-player-prop-edge-z | KXNRA-SEEDP026-PROP | 0.51 | 0.24725700000000003 | 0.7748 | 0.51 |
| 37 | SH-STRAT-002-player-prop-edge-z | KXNRA-SEEDP026-PROP | 0.51 | 0.24725700000000003 | 0.7748 | 0.51 |
| 45 | SH-STRAT-002-player-prop-edge-z | KXNRA-SEEDP026-PROP | 0.51 | 0.24725700000000003 | 0.7748 | 0.51 |
| 53 | SH-STRAT-002-player-prop-edge-z-v2 | KXNRA-SEEDP026-PROP | 0.51 | 0.24725700000000003 | 0.7748 | 0.51 |
| 61 | SH-STRAT-002-player-prop-edge-z-v2 | KXNRA-SEEDP026-PROP | 0.51 | 0.24725700000000003 | 0.7748 | 0.51 |
| 69 | SH-STRAT-002-player-prop-edge-z-v2 | KXNRA-SEEDP026-PROP | 0.51 | 0.24725700000000003 | 0.7748 | 0.51 |
| 77 | SH-STRAT-002-player-prop-edge-z-v2 | KXNRA-SEEDP026-PROP | 0.51 | 0.24725700000000003 | 0.7748 | 0.51 |
| 130 | SH-STRAT-002-player-prop-edge-z-v2 | KXNRA-SEEDP026-PROP | 0.51 | 0.24725700000000003 | 0.7748 | 0.51 |
| 182 | SH-STRAT-002-player-prop-edge-z-v2 | KXNRA-SEEDP026-PROP | 0.51 | 0.24725700000000003 | 0.7748 | 0.51 |

Correlations (Pearson, logged signals): EV vs |model-market| (all signals) = -0.5563; disagreement vs |model-market| (sim-joined) = -0.2604; disagreement by decision = {'REJECT': {'n': 104, 'mean': 0.146, 'max': 0.3857}}.

## 4. Price × time microstructure

Ticks: 35217 over 26228 tickers (2026-12-26T01:15:13Z .. 2026-12-26T21:20:02Z); median ticks/ticker = 1.0, tickers with >=5 ticks = 754. Median corr(seconds_to_close, mid) on >=5-tick tickers = -0.497 (n=750). most tickers carry a single tick; per-ticker time-price slopes are identified only on the >=5-tick subset.

| seconds_to_close bucket | ticks | avg spread $ |
|---|---|---|
| 0-1h | 75 | 0.4008 |
| 1h-1d | 1710 | 0.0466 |
| 1d-7d | 28894 | 0.2454 |
| >7d | 4510 | 0.5328 |

>=$0.10 moves: 4231; with news URLs 21 (coverage 0.005); settlement-like (ends >=0.99/<=0.01) 0.0128. settlement-like prints (ending >=0.99/<=0.01) are a small minority; the overwhelming majority of >=$0.10 moves end mid-range and carry no news URL, so news attribution for jumps is currently an ingestion gap, not evidence that jumps are unexplained (see Flagged for Review).

| ticker | from | to | move | news_status |
|---|---|---|---|---|
| KXNFLRRYDS-26DEC25BUFDEN-DENJCOLEMAN20-45 | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| KXNBATOTAL-26DEC25PHILAL-208 | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| KXNFLREC-26DEC25BUFDEN-BUFKCOLEMAN0-1 | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| KXNFLRRYDS-26DEC25BUFDEN-BUFJCOOK4-75 | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-1 | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-2 | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-3 | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| KXNFLRRYDS-26DEC25LARSEA-SEAEWILSON23-56 | 0.0 | 0.995 | 0.995 | NEWS_FETCH_FAILED: HTTP Error 503: Service Unavailable |
| KXNFLRECYDS-26DEC25LARSEA-LARKWILLIAMS23-5 | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| KXNBATOTAL-26DEC25PHILAL-208 | 0.0 | 0.99 | 0.99 | NO_NEWS_FOUND |

## 5. Weather markets

Revision event study status: **insufficient_data**. all stored revisions are SEED_SYNTHETIC (one demo ticker); the forecast-revision event study (dPrice per unit forecast revision, lead/lag) cannot start until live NWS revisions for real KXHIGH/KXLOW tickers are ingested
Stored revision groups: [{'ticker': 'KXHIGH-SEED-DEMO', 'source': 'SEED_SYNTHETIC', 'n': 18}]; weather_events by source: [{'source': 'SEED_SYNTHETIC', 'n': 6}].

## 6. Category universe: stored vs evidence-based reclassification

Stored labels carry 10686 'Other' markets; re-running the current `categorize_series` rules read-only leaves 137. The stored column self-heals on the next live ingest (upserts refresh category); until then every per-category count in older reports understates Crypto/Weather/Sports/etc.

| stored | current rule | n |
|---|---|---|
| NBA | NBA | 9796 |
| NFL | NFL | 4569 |
| Other | Crypto | 3467 |
| Other | Multivariate (MVE) | 1959 |
| Other | Soccer | 1288 |
| Other | Esports | 1254 |
| Other | Intl Basketball | 700 |
| Other | Weather | 487 |
| NCAA Football | NCAA Football | 368 |
| Other | NHL | 353 |
| NCAA Men's Basketball | NCAA Men's Basketball | 333 |
| Other | Commodities | 315 |

Largest prefixes still 'Other' after current rules (evidence for the next mapping pass):

| prefix | example title |
|---|---|
| KXQUICKSETTLE | 1+1 = 3 |
| KXBIHD1GAME | HKK Siroki wins |
| KXKLSGAME | KK Tamis wins |
| KXPREMMATCH | Northampton Saints wins |
| KXTRUMPVH | Will Donald Trump's VoteHub approval polling average be above 37.0% at 10:00 AM ET on Jan 1, 2027? |
| KXTRUMPENDORSEMENTS | Will Trump endorse at least 3 people on Truth Social this week? |
| KXMAMDANIEO | Will Mamdani sign above 0 executive orders between Dec 27, 2026 and Jan 2, 2027? |
| KXWCBAGAME | Shanxi Zhuyeqing wins |
| KXDBBFGAME | Svendborg Rabbits wins |
| KXLATESTGAME | BC Parnu wins |
| KXPBAGAME | Tropang 5G wins |
| KXBNXTGAME | Leuven Bears wins |

This session adds one evidence-verified rule: series ending in `SNOWM` -> Weather (all 232 demo titles verified 'Snow in <city> ... inches'). `KXQUICKSETTLE` ('1+1 = 3' style) correctly remains Other.

## 7. Questions that most increase performance

1. **Is estimator disagreement predictive of calibration error?**
   - Test: Regress |model_p - outcome| on disagreement over settled games once settlements n>=30; this session adds corr(disagreement, |model-market|) on logged signals as the leading indicator.
2. **Which gate binds most, and is a failure data or edge?**
   - Test: Gate pass-rate table + RISK_LIMITS decomposition below. Fails with units=0 are staking-ladder consequences, not gate defects; repair edge/liquidity by ingestion/pricing, never by loosening.
3. **Does the market-anchored blend beat model-only and market-only log-loss OOS?**
   - Test: evaluate_predictions() weekly on held-out games only; promote blend weights out-of-sample.
4. **How much EV does neutral-venue (HCA=0) slate pricing cost?**
   - Test: Re-simulate identical slate margins with the cfg-pinned measured HCA once an official schedule pins venue.
5. **Tier-B (ESPN fallback) provenance for gated DEMO bets, at what stake cap?**
   - Test: Policy decision + pre-registered strategy version; cap stake on Tier-B regardless of the decision.
6. **Weather: what is dPrice per unit NWS forecast revision, and does price lag forecast?**
   - Test: blocked on real revisions: stored weather_revisions are 100% SEED_SYNTHETIC today (see weather section).
7. **Do prices converge to model prob as seconds_to_close -> 0?**
   - Test: Bin (mid - model) by seconds_to_close decile from price_ticks joined to signals at close; needs denser ticks.
8. **Are >=$0.10 jumps news or settlement prints?**
   - Test: This session: settlement-like share + news coverage measured directly; mid-range jumps without news URLs are the gap.
9. **Is 9-of-10 last-10 hit-rate persistence real or multiple-testing noise?**
   - Test: Permutation test across all players with BH correction before any parlay promotion.
10. **Fee assumption 7% on p(1-p): accurate vs actual demo fills?**
   - Test: Compare predicted vs realized fees on demo fills; refit fee_rate from fills only.

## Flagged for Review (limitations — do not block research)

- Sandbox egress blocks Kalshi/NWS/NBA hosts (TLS reset / DNS failure observed 2026-12-28): live behaviour is proven by unit tests here and by the Actions auth-check/live-cycle runs with repo secrets. This session places no orders.
- `settlements` table is empty and `market_resolutions` is empty: no trade has a verified outcome yet, so strategy ROI claims are impossible until official finals settle the 8 resting demo positions (or they are closed by the exit discipline).
- Weather revision study is seed-only; price-tick density is 1 tick for most tickers; news URLs cover <1% of >=$0.10 moves. Each is an ingestion gap, tracked above with its test.
- Stored market `category` labels lag the code's evidence-based mapping until the next live ingest.

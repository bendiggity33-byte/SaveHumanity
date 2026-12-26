# TRADE ANALYSIS & STRATEGY RESEARCH — session sh8b476043

_Generated 2026-12-26T21:24:00Z UTC from the committed canonical DB (read-only). Kalshi DEMO only; this pack places no orders._

> **PROVENANCE:** signals/trades mix SEED_SYNTHETIC seed rows (never bettable, PROVENANCE hard gate fails by design) with kalshi_demo market-slate rows. Settled trades in DB: **0**. ESPN finals below are Tier-B single-source cross-checks fetched 2026-12-26, not Tier-A verification.

## Portfolio summary (Kalshi DEMO, canonical DB snapshot)
| Metric | Value |
|---|---|
| Trades in DB | 10 |
| Closed (exit) trades | 2 |
| Settled trades | 0 |
| Realized PnL on closed trades ($) | -0.59 |
| Open (resting) cost basis ($) | 18.71 |
| Signals logged | 193 |
| BET signals | 12 |
| 1 unit ($) | 10.0 |

## Every trade placed — reasoning, flags, resolution
| # | Ticker | Side | Ctr | Price $ | Units | Cost $ | Status | Outcome | PnL $ | Flags | Resolution (ESPN Tier-B) | Entry reasoning | Exit reasoning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | yes | 125 | $0.02 | 0.25 | $2.50 | closed | — | $-1.25 | penny-price (<= $0.02): cost-efficient coverage, lottery-like payoff | PHI 126 @ LAL 104 -> YES resolves NO | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.239/contract at ask $0.02; tier=Low Low tier: disagreement=0.5215 EV=$0.2394/contract edge_pct=12.037 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.246; kelly=0.246; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings ver | HARD_STOP: held-side price <= 50% of entry (entry=$0.02 now=$0.01 adverse=$0.01 gain=$-0.01 EV_now=$0.250) [exit_coid=sh-8c1364ac6a9f33001ae618e5] |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | yes | 6 | $0.39 | 0.25 | $2.34 | closed | — | $0.66 | — | OKC 114 @ MIN 107 -> YES resolves YES | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.39; tier=Low Low tier: disagreement=0.2101 EV=$0.0784/contract edge_pct=0.244 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.156; kelly=0.156; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings veri | THESIS_INVALIDATED: model EV at current price is negative; simulation no longer supports the position (entry=$0.39 now=$0.50 adverse=$-0.11 gain=$0.11 EV_now=$-0.032) [exit_coid=sh-fc11038f9d4eb4f23c7768b1] |
| 3 | KXNBAGAME-26DEC26PHXDAL-PHX | yes | 6 | $0.36 | 0.25 | $2.16 | resting | — | — | — |  -> YES resolves pending (game not final at fetch) | gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.089/contract at ask $0.36; tier=Low Low tier: disagreement=0.2308 EV=$0.0893/contract edge_pct=0.293 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.165; kelly=0.165; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings veri | — |
| 4 | KXNBAGAME-26DEC26MEMLAC-LAC | yes | 10 | $0.25 | 0.25 | $2.50 | resting | — | — | — |  | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.138/contract at ask $0.25; tier=Low Low tier: disagreement=0.3626 EV=$0.1382/contract edge_pct=0.605 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.202; kelly=0.202; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings veri | — |
| 5 | KXNBAGAME-26DEC26CHAATL-CHA | yes | 6 | $0.37 | 0.25 | $2.22 | resting | — | — | — |  | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.057/contract at ask $0.37; tier=Low Low tier: disagreement=0.1671 EV=$0.0572/contract edge_pct=0.199 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.117; kelly=0.117; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings veri | — |
| 6 | KXNBAGAME-26DEC27PHILAC-LAC | yes | 8 | $0.29 | 0.25 | $2.32 | resting | — | — | — |  | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.29; tier=Low Low tier: disagreement=0.2641 EV=$0.0776/contract edge_pct=0.317 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.130; kelly=0.130; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings veri | — |
| 7 | KXNBAGAME-26DEC27CHAMIA-CHA | yes | 7 | $0.35 | 0.25 | $2.45 | resting | — | — | — |  | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.063/contract at ask $0.35; tier=Low Low tier: disagreement=0.1981 EV=$0.0631/contract edge_pct=0.226 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.122; kelly=0.122; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings veri | — |
| 8 | KXNBAGAME-26DEC27MILORL-MIL | yes | 9 | $0.27 | 0.25 | $2.43 | resting | — | — | — |  | gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.046/contract at ask $0.27; tier=Low Low tier: disagreement=0.1805 EV=$0.0465/contract edge_pct=0.223 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.083; kelly=0.083; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings veri | — |
| 9 | KXNBAGAME-26DEC27OKCHOU-OKC | yes | 8 | $0.29 | 0.25 | $2.32 | resting | — | — | — |  | gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.120/contract at ask $0.29; tier=Low Low tier: disagreement=0.2883 EV=$0.1197/contract edge_pct=0.463 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.189; kelly=0.189; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings veri | — |
| 10 | KXNBAGAME-26DEC28CLEBOS-CLE | yes | 11 | $0.21 | 0.25 | $2.31 | resting | — | — | — |  | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.102/contract at ask $0.21; tier=Low Low tier: disagreement=0.2672 EV=$0.1020/contract edge_pct=0.541 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.144; kelly=0.144; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings veri | — |

### Exit lessons (verified against ESPN Dec-25 finals)
- **Trade 1** (LAL YES @ $0.02, 125 ctr): PHI won 126-104, so YES resolves NO. HARD_STOP exit at $0.01 recovered $1.25 of the $2.50 cost — holding would have returned $0. Exit correct; entry was a penny-price lottery the 1-unit ladder priced at only 0.25u.
- **Trade 2** (OKC YES @ $0.39, 6 ctr): OKC won 114-107, YES resolves YES. THESIS_INVALIDATED exit at $0.50 (+$0.11 favourable!) crystallised +$0.66 but forfeited $3.00 vs hold-to-settlement (+$3.66). Model p was 0.485 vs price 0.50 — inside MC noise (stderr 0.0035 is small, but estimator disagreement was 0.21). Candidate fix: require EV < -$0.03 for thesis exits (see Open Questions).

## Validation gates — 10 per event, >=75% rule, recomputed
- Rule: BET iff 10 gates evaluated AND pass_fraction >= 0.75 AND hard gates PROVENANCE+RISK_LIMITS pass (... AND units>0 in v2 ladder semantics)
- Signals with exactly 10 gate rows: **193/193**; gate rows total 1930; distinct gate names 12 (two taxonomies: dual-estimator set vs market-slate set — see taxonomy table).
- Decision mismatches (stored vs recomputed from stored gate rows): **0**.
- Pass-count distribution: {'5': 8, '6': 62, '7': 74, '8': 41, '9': 7, '10': 1}
- Near-miss cohort (>=7/10, EV>0, REJECT): **54** signals (distinct ticker/strategy/prob/price keys in DB: 103 of 193 rows — seed signals recur ~13x across cycles, so read cohort sizes deduplicated).
- RISK_LIMITS failure reasons (parsed from stored values): {'units_planned_zero': 151, 'duplicate_order': 0, 'other': 0} — the dominant mode is 'units planned = 0' on negative/sub-tier EV, i.e. the hard gate double-counts the EDGE_EV rejection; dropping RISK_LIMITS in ablation therefore mostly promotes already-rejected negative-EV signals and must NOT be read as '56 missed bets'.
- Threshold sweep (BETs if bar were changed): {'0.6': 12, '0.7': 12, '0.75': 12, '0.8': 12, '0.9': 8, '1.0': 1}
- Corr(gate passes, EV): Pearson 0.5795, Spearman 0.6247.

### Per-gate profile (worst first)
| Gate | Evaluated | Pass rate | Failed on +EV signals |
|---|---|---|---|
| RISK_LIMITS | 193 | 0.2176 | 36 |
| EDGE_EV | 193 | 0.3057 | 19 |
| PROVENANCE | 193 | 0.4611 | 52 |
| LIQUIDITY | 193 | 0.4715 | 38 |
| AGREEMENT | 193 | 0.6736 | 32 |
| EDGE_VS_MARKET | 89 | 0.7528 | 4 |
| FRESHNESS | 193 | 0.8808 | 14 |
| LUCK_BAND | 104 | 1.0 | 0 |
| SAMPLE_MC | 193 | 1.0 | 0 |
| INJURY_RISK | 104 | 1.0 | 0 |
| CONCENTRATION | 193 | 1.0 | 0 |
| EVENT_INTEGRITY | 89 | 1.0 | 0 |

### Drop-one-gate ablation (new BETs if that gate were removed, 9-gate 75% rule)
| Dropped gate | New BETs |
|---|---|
| RISK_LIMITS | 56 |
| PROVENANCE | 30 |
| AGREEMENT | 0 |
| CONCENTRATION | 0 |
| EDGE_EV | 0 |
| EDGE_VS_MARKET | 0 |
| EVENT_INTEGRITY | 0 |
| FRESHNESS | 0 |
| INJURY_RISK | 0 |
| LIQUIDITY | 0 |
| LUCK_BAND | 0 |
| SAMPLE_MC | 0 |

### Gate taxonomy by strategy
| Strategy | Gate set |
|---|---|
| SH-STRAT-001-fullgame-dual-estimator | AGREEMENT, CONCENTRATION, EDGE_EV, FRESHNESS, INJURY_RISK, LIQUIDITY, LUCK_BAND, PROVENANCE, RISK_LIMITS, SAMPLE_MC |
| SH-STRAT-001-fullgame-dual-estimator-v2 | AGREEMENT, CONCENTRATION, EDGE_EV, FRESHNESS, INJURY_RISK, LIQUIDITY, LUCK_BAND, PROVENANCE, RISK_LIMITS, SAMPLE_MC |
| SH-STRAT-002-player-prop-edge-z | AGREEMENT, CONCENTRATION, EDGE_EV, FRESHNESS, INJURY_RISK, LIQUIDITY, LUCK_BAND, PROVENANCE, RISK_LIMITS, SAMPLE_MC |
| SH-STRAT-002-player-prop-edge-z-v2 | AGREEMENT, CONCENTRATION, EDGE_EV, FRESHNESS, INJURY_RISK, LIQUIDITY, LUCK_BAND, PROVENANCE, RISK_LIMITS, SAMPLE_MC |
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | AGREEMENT, CONCENTRATION, EDGE_EV, EDGE_VS_MARKET, EVENT_INTEGRITY, FRESHNESS, LIQUIDITY, PROVENANCE, RISK_LIMITS, SAMPLE_MC |

### Near-miss cohort (top 15)
| Signal | Ticker | Strategy | Passes | Failed gates | EV $/ctr |
|---|---|---|---|---|---|
| 5 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | 8 | LIQUIDITY, PROVENANCE | 0.24725700000000003 |
| 13 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | 8 | LIQUIDITY, PROVENANCE | 0.24725700000000003 |
| 21 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | 8 | LIQUIDITY, PROVENANCE | 0.24725700000000003 |
| 29 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | 8 | LIQUIDITY, PROVENANCE | 0.24725700000000003 |
| 37 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | 8 | LIQUIDITY, PROVENANCE | 0.24725700000000003 |
| 45 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | 8 | LIQUIDITY, PROVENANCE | 0.24725700000000003 |
| 53 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 8 | LIQUIDITY, PROVENANCE | 0.24725700000000003 |
| 61 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 8 | LIQUIDITY, PROVENANCE | 0.24725700000000003 |
| 77 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 8 | LIQUIDITY, PROVENANCE | 0.24725700000000003 |
| 137 | KXNBAGAME-26DEC26MEMLAC-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 8 | AGREEMENT, RISK_LIMITS | 0.148175 |
| 3 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | 8 | LIQUIDITY, PROVENANCE | 0.10355699999999998 |
| 11 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | 8 | LIQUIDITY, PROVENANCE | 0.10355699999999998 |
| 19 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | 8 | LIQUIDITY, PROVENANCE | 0.10355699999999998 |
| 27 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | 8 | LIQUIDITY, PROVENANCE | 0.10355699999999998 |
| 35 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | 8 | LIQUIDITY, PROVENANCE | 0.10355699999999998 |


## 1-unit confidence staking — standardization audit
- Standard: High 1.00u (disagreement<=0.03 & EV>=$0.05); Medium 0.50u (<=0.08 & EV>=$0.02); Low 0.25u (EV>0); None 0u. 1 unit = 1% bankroll = $10 on the $1000 demo baseline. Fractional Kelly is a cross-check only, never a sizer.
- Stored signal units distribution: {'0': 134, '0.25': 41, '2': 6, '4': 6, '5': 6}
- BET signals: 12, total planned units 3.0, max 0.25.
- Legacy v1 signals over the 1-unit cap: **18** (v1 ladder allowed 0-5u; all 10 real demo trades are v2/005 at 0.25u — no v1 order appears to have been sent).
- EV recomputation mismatches (>|$0.0001|/ctr): 0.
| Kind | Signal | Strategy | Units | Note |
|---|---|---|---|---|
| units_over_1 | 3 | SH-STRAT-002-player-prop-edge-z | 4 | legacy v1 ladder (0-5u); breaches standardized 1-unit cap |
| units_over_1 | 5 | SH-STRAT-002-player-prop-edge-z | 5 | legacy v1 ladder (0-5u); breaches standardized 1-unit cap |
| units_over_1 | 7 | SH-STRAT-001-fullgame-dual-estimator | 2 | legacy v1 ladder (0-5u); breaches standardized 1-unit cap |
| units_over_1 | 11 | SH-STRAT-002-player-prop-edge-z | 4 | legacy v1 ladder (0-5u); breaches standardized 1-unit cap |
| units_over_1 | 13 | SH-STRAT-002-player-prop-edge-z | 5 | legacy v1 ladder (0-5u); breaches standardized 1-unit cap |
| units_over_1 | 15 | SH-STRAT-001-fullgame-dual-estimator | 2 | legacy v1 ladder (0-5u); breaches standardized 1-unit cap |
| units_over_1 | 19 | SH-STRAT-002-player-prop-edge-z | 4 | legacy v1 ladder (0-5u); breaches standardized 1-unit cap |
| units_over_1 | 21 | SH-STRAT-002-player-prop-edge-z | 5 | legacy v1 ladder (0-5u); breaches standardized 1-unit cap |
| units_over_1 | 23 | SH-STRAT-001-fullgame-dual-estimator | 2 | legacy v1 ladder (0-5u); breaches standardized 1-unit cap |
| units_over_1 | 27 | SH-STRAT-002-player-prop-edge-z | 4 | legacy v1 ladder (0-5u); breaches standardized 1-unit cap |
| units_over_1 | 29 | SH-STRAT-002-player-prop-edge-z | 5 | legacy v1 ladder (0-5u); breaches standardized 1-unit cap |
| units_over_1 | 31 | SH-STRAT-001-fullgame-dual-estimator | 2 | legacy v1 ladder (0-5u); breaches standardized 1-unit cap |
| units_over_1 | 35 | SH-STRAT-002-player-prop-edge-z | 4 | legacy v1 ladder (0-5u); breaches standardized 1-unit cap |
| units_over_1 | 37 | SH-STRAT-002-player-prop-edge-z | 5 | legacy v1 ladder (0-5u); breaches standardized 1-unit cap |
| units_over_1 | 39 | SH-STRAT-001-fullgame-dual-estimator | 2 | legacy v1 ladder (0-5u); breaches standardized 1-unit cap |
| units_over_1 | 43 | SH-STRAT-002-player-prop-edge-z | 4 | legacy v1 ladder (0-5u); breaches standardized 1-unit cap |
| units_over_1 | 45 | SH-STRAT-002-player-prop-edge-z | 5 | legacy v1 ladder (0-5u); breaches standardized 1-unit cap |
| units_over_1 | 47 | SH-STRAT-001-fullgame-dual-estimator | 2 | legacy v1 ladder (0-5u); breaches standardized 1-unit cap |


## Rankings — best trades & best event types
### Trades by realized PnL (closed only; settled = 0, so this is exit PnL, not settlement ROI)
| Rank | Trade | Ticker | PnL $ | Status |
|---|---|---|---|---|
| 1 | 2 | KXNBAGAME-26DEC25OKCMIN-OKC | 0.66 | closed |
| 2 | 1 | KXNBAGAME-26DEC25PHILAL-LAL | -1.25 | closed |

### Strategies / event families (signals; small-n flagged, never trusted silently)
| Strategy | Signals | BETs | BET rate | Wilson95 | Mean EV $/ctr | Mean passes | Small-n? |
|---|---|---|---|---|---|---|---|
| SH-STRAT-001-fullgame-dual-estimator | 24 | 0 | 0.0 | 0.0-0.138 | -0.0109 | 7.0 | YES |
| SH-STRAT-001-fullgame-dual-estimator-v2 | 28 | 0 | 0.0 | 0.0-0.1206 | -0.0109 | 6.21 | YES |
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 89 | 12 | 0.1348 | 0.0788-0.221 | -0.0364 | 7.13 | no |
| SH-STRAT-002-player-prop-edge-z | 24 | 0 | 0.0 | 0.0-0.138 | -0.1265 | 7.0 | YES |
| SH-STRAT-002-player-prop-edge-z-v2 | 28 | 0 | 0.0 | 0.0-0.1206 | -0.1265 | 6.64 | YES |

### Event types by demo trades (series prefix)
| Series prefix | Trades | Closed | Realized $ | Open cost $ |
|---|---|---|---|---|
| KXNBAGAME | 10 | 2 | -0.59 | 18.71 |

- Correlations: {'model_prob_vs_price_pearson': 0.4356, 'model_prob_vs_price_spearman': 0.5856, 'ev_vs_price_pearson': -0.2464, 'note': 'Positive model-vs-price correlation is expected (signals are chosen near market); it is NOT evidence of edge. Edge evidence requires settled outcomes vs price paid.'}
- Latest simulation row: n=52, disagreement summary {'mean': 0.1838, 'max': 0.3856602686355931}, latest {'disagreement': 0.07788720709297015, 'blended_home_win': 0.6988753740873851, 'market_home_win': 0.66, 'estimator_a_home_win': 0.7378189776338702, 'estimator_b_home_win': 0.6599317705409}

## Time x price (valid books only) + jump audit
- Valid quotable ticks: **4.07%** (23,327/573,413); tight (spread <= $0.10) valid ticks: 3.33% (19,112); tickers with any valid book: 1,290/26,228. Most valid ticks repeat an unchanged quote (mean |delta mid| ~ $0.00 in near buckets) — the collector polls far more often than the demo book updates.
| Seconds-to-close bucket | Pairs | Mean |Δmid| $ | Jump rate >=10c | Jumps | Mean spread $ |
|---|---|---|---|---|---|
| <0 (past close) | 1412 | 0.0 | 0.0 | 0 | 0.3492 |
| <1h | 20 | 0.0 | 0.0 | 0 | 0.056 |
| 1h-6h | 54 | 0.0 | 0.0 | 0 | 0.0178 |
| 6h-24h | 66 | 0.0002 | 0.0 | 0 | 0.5267 |
| 1d-7d | 18823 | 0.0032 | 0.0077 | 145 | 0.1002 |
| >7d | 1662 | 0.0013 | 0.0024 | 4 | 0.1431 |

- Valid-only jumps >=$0.10 within 1h: **143**. Stored price_moves: 4231, touching 0/1 extremes: 3212 (75.9%) — mostly book-appearance artifacts, not information.
- News linkage on stored moves: {'NO_NEWS_FOUND': 3793, 'LINKED': 21, 'NEWS_FETCH_FAILED: HTTP Error 429: Too M': 27, 'PENDING_NEWS_LOOKUP': 3, 'NEWS_FETCH_FAILED: HTTP Error 503: Servi': 387}; with URLs: 21.
- Convergence proxy |mid-0.5| by bucket: {'1d-7d': 0.2334, '1h-6h': 0.3789, '6h-24h': 0.1731, '<0 (past close)': 0.0511, '<1h': 0.1135, '>7d': 0.1594}
- Per-ticker corr(|mid-0.5|, seconds_to_close): {'n_tickers_ge50_valid': 0, 'mean_corr': None, 'median_corr': None, 'note': 'Negative corr = |mid-0.5| rises as seconds_to_close falls (prices resolving away from 0.5 toward 0/1).'}

## Weather markets
- Real Kalshi weather brackets (KXHIGH*) ingested today carry 0/0 books in markets and in ticks — no quotable price series exists to event-study. The only revision series in the DB is the SEED_SYNTHETIC ticker (18 ticks), so any forecast->price beta computed today would be a synthetic-method demo, labelled as such in tests. NWS forecast/actuals pipeline is unwired (weather_actuals = 0 rows).
| Metric | Value |
|---|---|
| Weather markets in DB | 456 |
| Closing 2026-12-26 | 108 |
| …with valid book now | 0 |
| …with positive last price | 0 |
| Weather-prefix ticks (valid) | 228/12,223 |
| Forecast revisions by ticker | {"KXHIGH-SEED-DEMO": 18} |
| Weather actuals rows | 0 |


## 9-of-10 parlay legs (players table)
- ALL players rows in the committed DB are SEED_SYNTHETIC; player_game_stats has 0 verified rows. Real 9-of-10 legs require official per-game logs (Tier-A) — absent today.
- Legs >=9/10: 16; top-3 naive product 1.0 (independence assumption; honest pricing is in-simulation).

## Open questions (data-driven; answering these most increases performance)
1. **RSK: RISK_LIMITS is the top blocker AND a hard gate — how many of its failures are 'units planned = 0 on negative-EV signals' (ladder semantics) rather than true risk breaches?**
   - Test: Join validation_gates.value for RISK_LIMITS=0 rows; re-score decisions under '0-unit plan passes RISK_LIMITS, EDGE_EV still rejects'. Accept only if BET/REJECT set is unchanged (attribution-only fix). Requires new pre-registration; never edit a frozen spec.
   - Informs: v3 gate semantics; pass-fraction honesty
2. **Near-miss cohort: 54 REJECTs passed >=7/10 with EV>0. Do they win at their model rate counterfactually?**
   - Test: Settle the cohort from verified finals (Kalshi resolutions / Tier-A scores), compare win rate + mean EV vs the BET cohort. If near-misses win at model rate, the blocking gate — not the model — is the problem. n needed: >=30 per cohort before any threshold move.
   - Informs: whether 75% is the right bar, or a specific gate is mis-calibrated
3. **Settlements are 0 and market_resolutions is empty: resting trades have no settlement path in the committed DB (games.verified=0 for all 30 games). Which link breaks first — finals ingest, games linkage, or resolution polling?**
   - Test: Trace one resting ticker end-to-end (trade 3, KXNBAGAME-26DEC26PHXDAL-PHX): markets.game_id -> games row -> settlement inputs. Log the exact missing link per ticker.
   - Informs: unblocks ALL calibration/ROI claims; currently every 'performance' number is signal-level, not trade-level
4. **Thesis-exit lesson (trade 2): exit fired at $0.50 vs entry $0.39 (+$0.11 favourable) because model EV at the new price went negative; the YES still resolved YES (OKC won 114-107). Should THESIS_INVALIDATED require EV < -$0.03 (a margin beyond MC noise) instead of EV < 0?**
   - Test: Replay exit engine on stored ticks for all 10 trades under EV<0 vs EV<-$0.03 vs EV<-0.05; compare exit PnL vs hold-to-resolution PnL (using ESPN finals for Dec-25 games, Kalshi resolutions when they land).
   - Informs: exit-rule v2 pre-registration
5. **Valid-book scarcity: only 4.07% of ticks (and a small minority of markets) carry a quotable two-sided book. Is the demo feed's 0/0 + 0/1 pattern a collector bug (wrong fields) or real demo illiquidity?**
   - Test: Compare raw Kalshi demo orderbook payloads for 20 tickers against stored ticks in Actions (secrets present there); check whether yes_bid_cents=0 truly means no bid.
   - Informs: whether LIQUIDITY gate inputs and all time-price stats are computable at all
6. **Jumps: 143 valid-book jumps >=$0.10 within 1h exist in ticks, vs 4231 stored price_moves of which 75.9% touch 0/1 extremes (book-appearance artifacts). After an injury-news timestamp, do valid jumps persist 30m (drift) or revert?**
   - Test: Event-study valid jumps around injury_diffs timestamps (currently 0 diffs stored — blocker) and around ESPN injury-report revision times; persistence = tradable drift candidate.
   - Informs: SH-STRAT-004-style drift strategy; news-link requirement
7. **Kalshi close_time lags tip by 1-3 days for game markets, so seconds_to_close does NOT measure time-to-resolution for sports. How much of the canonical 'time-price convergence' is an artifact of that lag?**
   - Test: Rebuild seconds_to_resolution from tip_time (ESPN/official schedule) instead of close_time; recompute bucketed jump rates and |mid-0.5| convergence. Compare shapes.
   - Informs: correct theta/convergence feature for every strategy
8. **Weather: 108 brackets close today but 0 carry a valid book and forecast revisions exist only for the synthetic seed ticker. What is dPrice/dForecast on REAL weather series?**
   - Test: Wire NWS forecast revisions (api.weather.gov, no key) keyed by Kalshi station/city mapping + valid-book ticks only; run revision_event_study per ticker once n>=10 real revisions exist. Until then SH-STRAT-004 stays paper-only.
   - Informs: weather strategy promotion decision
9. **Legacy v1 signals planned up to 5 units; standardized v2 caps at 1. What would v1-era exposure have been in dollars, and did any v1 plan ever reach an order?**
   - Test: Staking audit: 18 signals over cap, units distribution {'0': 134, '0.25': 41, '2': 6, '4': 6, '5': 6}. Cross-check client_order_ids: all 10 real trades are 0.25u v2/005 — confirm no v1 order was ever sent.
   - Informs: retrospective risk report; proves cap is enforced at order time, not just in prose
10. **MBB/WBB have no games on 2026-12-26 (verified negative on ESPN) yet the mandate spans them: is the Dec-27+ slate reachable by the same collectors, or does the marketplace-close lag hide them?**
   - Test: Re-run daily_slate for 2026-12-27/28 ticker game-dates for KXNCAAMB/KXNCAAWB series in the next Actions cycle; count full_game + prop series present.
   - Informs: NCAA coverage claim in reports
11. **9-of-10 parlay legs: every players row is synthetic and player_game_stats is empty. What is the REAL last-10 hit-rate distribution, and does 9/10 survive multiple-testing correction across all players?**
   - Test: Ingest official per-game player logs (Tier-A), compute over-rates for every player/stat/line, apply BH correction; only then price parlays with measured rho (copula), printing naive product beside it.
   - Informs: STRAT-003 promotion; currently blocked on data, correctly
12. **Calibration n=0 settled. Which estimator (A, B, blend, market) deserves weight once n>=30 settles — and does disagreement predict error (the headline-confidence hypothesis)?**
   - Test: Log-loss/Brier per estimator on settled games only; regress |model_p - outcome| on simulations.disagreement. Promote blend weights only on held-out games.
   - Informs: market-anchored prior weights; staking ladder tiers

## Suggestions & changes (this session)

- **Filter every price statistic to valid books (0<bid<=ask<1) and label the discarded share** — status: TESTED this session (isolated module): valid share and artifact inflation measured. Evidence: valid ticks = 4.07% of stored ticks; stored price_moves touching extremes = 75.9%. Next: Integrate valid-only filter into canonical price_tracker.detect_moves + deep_analysis.time_price (owner: integration agent; conflicts with in-flight #96 — coordinate there)
- **Track seconds-to-TIP separately from seconds-to-close for sports markets** — status: PROPOSED with measured lag (game-date vs close_time in daily slate). Evidence: Dec-26 NBA game markets close Dec 28-29 in DB snapshot. Next: Add tip_time-sourced seconds_to_resolution at ingest; keep close_time for settlement scheduling
- **THESIS_INVALIDATED exit needs an EV margin (e.g. EV < -$0.03), not EV < 0** — status: TESTABLE NOW on Dec-25 games (trade 2 counterfactual in trade report). Evidence: Trade 2 exit at +$0.11 favourable move forfeited $3.00 vs hold-to-resolution. Next: Replay exits on stored ticks under margin variants; pre-register winner as exit v2
- **Settle via Kalshi resolution poll as a redundant path when games linkage is missing** — status: PROPOSED (blocker documented: market_resolutions empty, all games verified=0). Evidence: ESPN Dec-25 finals exist while DB games rows still say scheduled/unverified. Next: Poll settled markets daily; map ticker -> YES/NO outcome into market_resolutions; settle resting trades from it
- **Weather: wire NWS revisions keyed to real KXHIGH stations before any weather bet** — status: BLOCKED on data wiring (0 actuals, synthetic-only revisions). Evidence: weather brackets closing today: 108, valid books now: 0. Next: Station/city map from market titles; record_revision on each NWS cycle; valid-book-only event study
- **Drop-one-gate ablation as a standing weekly report** — status: IMPLEMENTED in isolated module (gates_staking.gate_audit). Evidence: ablation table in trade report. Next: Promote to canonical weekly research cycle after integration review

## Limitations for manual review (session-scoped; canonical LIMITATIONS.md governs)
- Sandbox egress to Kalshi/NBA/NWS is blocked (SSL syscall failure); live verification routes through GitHub Actions secrets or the fetch tool (ESPN only, Tier-B).
- No KALSHI_* keys exist in this sandbox environment (names checked, values never read); zero orders placed by this pack. Auth-check attempts are logged in the session log.
- ESPN was fetched once per league/date in this session; in-progress scores are point-in-time, spreads/totals are DraftKings-via-ESPN display odds.
- Canonical gate taxonomy duplication (12 names, 2 sets) is documented here, not fixed — claimed by issue #95. Workflow consolidation is #71. Defects #108-#111 are #123/#122. This pack deliberately overlaps none of them.


# TRADE ANALYSIS & STRATEGY RESEARCH — SaveHumanity

Generated 2026-12-26T21:20:40.420088+00:00 UTC · Run `run-f3aed29f85` · **DEMO/PAPER ONLY — no real-money trades are ever placed by this system.**

Ledger verification: `ok=True count=4 head=8e431e1468793e11… broken=[]`

## Portfolio (Kalshi demo / paper-labelled)

- Trades recorded: 0 (paper/demo breakdown: {}) · Settled: 0
- Realized P&L: $0.00 on $0.00 staked · ROI 0.0% · Win rate 0.0%
- Kalshi auth check: `{'ok': False, 'error': 'credentials not present in this environment (expected in sandbox; set GH Actions secrets KALSHI_KEY_ID/KALSHI_PRIVATE_KEY)'}`
- Backtest OOS log-loss: `{'n': 19, 'll_a': 0.566833757525116, 'll_b': 0.6307181091780905, 'll_blend': 0.5948310732486749, 'll_market': 0.5948310732486749, 'll_anchor': 0.5948310732486749, 'source': 'walkforward-prior-games-only', 't_blend_minus_a': 1.4648051312527963, 't_blend_minus_b': -1.783290405882156}` (A vs B vs blend vs market vs anchored)
- Walk-forward (leakage-free, prior-games-only): n=19 llA=0.5668 llB=0.6307 llBlend=0.5948 t(blend-A)=1.4648051312527963 t(blend-B)=-1.783290405882156 — full table: reports/BACKTEST_OOS.md, method: docs/SCIENTIFIC_METHOD.md
- Pinned home win rate: {'NBA': 0.6, 'NFL': 0.58, 'NCAAF': 0.58, 'NCAA_WBB': 0.58, 'NCAA_MBB': 0.58}

## Ranked tables — best-performing trades & event types

| Rank | Ticker/Event | Settled trades | P&L $|
|---|---|---|---|
| — | (no settled trades yet — see Limitations) | 0 | 0 |

| Rank | Strategy | Settled | P&L $|
|---|---|---|---|
| — | (none settled yet) | 0 | 0 |

## Every trade — reasoning (entry/exit), price & time

| Time (UTC) | Mode | Ticker/Event | Side | Contracts | Price (¢) | Units | Status | Entry reasoning | Exit/settlement |
|---|---|---|---|---|---|---|---|---|---|
| — | — | No trades placed this cycle (gates rejected all candidates — see next table) | | | | | | | |

## Every candidate pick — accepted or rejected, and why

Sealed in hash-chain ledger **before** tip; gates evaluated after sealing with hard gates non-waivable. ≥75% (≥8/10) + hard gates required.

| Pick (sealed UTC) | Event | Strat | Model p | Market p | Disagree | EV | Units | Secs sealed→tip | Surface |
|---|---|---|---|---|---|---|---|---|---|
| pick-7d34118de0c2 2026-12-26T21:20:34.102766+00:00 | NBA|Boston Celtics@Dallas Mavericks|synth-2026-12-26-3 | SH-FULLGAME-EDGE | 0.7302608387954598 | 0.7229969186552381 | 0.02608041393001681 | 0.010260838795459803 | 0.0 | 9565s | bet |
| pick-b87d4bc9f6e1 2026-12-26T21:20:34.100665+00:00 | NBA|Los Angeles Lakers@Golden State Warriors|synth-2026-12-26-2 | SH-FULLGAME-EDGE | 0.840084479705135 | 0.8346650602803392 | 0.20305182767655397 | 0.010084479705135041 | 0.0 | 9565s | bet |
| pick-347063ea981d 2026-12-26T21:20:34.098264+00:00 | NBA|New York Knicks@Atlanta Hawks|synth-2026-12-26-1 | SH-FULLGAME-EDGE | 0.8717819454308864 | 0.8854216537651299 | 0.08898451428383403 | -0.01821805456911363 | 0.0 | 9565s | bet |
| pick-c3f9508b59d3 2026-12-26T21:20:34.095849+00:00 | NBA|Boston Celtics@Milwaukee Bucks|synth-2026-12-26-0 | SH-FULLGAME-EDGE | 0.7392696580472989 | 0.7469938348125124 | 0.05226822213145366 | -0.010730341952701061 | 0.0 | 9565s | bet |

### Gate detail (latest)

| Pick | Gate | Pass | Detail |
|---|---|---|---|
| pick-7d34118de0c2 | G10 | ✓ | sealed=True prereg_ok=True |
| pick-7d34118de0c2 | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-7d34118de0c2 | G08 | ✓ | liq=True secs_to_tip=9565 |
| pick-7d34118de0c2 | G07 | ✗ | injury_fresh=False known=False |
| pick-7d34118de0c2 | G06 | ✗ | luck_z_backed=-2.6673248954384183 |
| pick-7d34118de0c2 | G05 | ✓ | model_ll=0.5948310732486749 market_ll=0.5948310732486749 |
| pick-7d34118de0c2 | G04 | ✓ | disagreement=0.02608041393001681 |
| pick-7d34118de0c2 | G03 | ✗ | ev=0.010260838795459803 |
| pick-7d34118de0c2 | G02 | ✗ | edge=0.0103 |
| pick-7d34118de0c2 | G01 | ✓ | stats_age_h=1.14387936062283e-06 stats_ok=True sched_ok=True |
| pick-b87d4bc9f6e1 | G10 | ✓ | sealed=True prereg_ok=True |
| pick-b87d4bc9f6e1 | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-b87d4bc9f6e1 | G08 | ✓ | liq=True secs_to_tip=9565 |
| pick-b87d4bc9f6e1 | G07 | ✗ | injury_fresh=False known=False |
| pick-b87d4bc9f6e1 | G06 | ✓ | luck_z_backed=-1.3420780904045884 |
| pick-b87d4bc9f6e1 | G05 | ✓ | model_ll=0.5948310732486749 market_ll=0.5948310732486749 |
| pick-b87d4bc9f6e1 | G04 | ✗ | disagreement=0.20305182767655397 |
| pick-b87d4bc9f6e1 | G03 | ✗ | ev=0.010084479705135041 |
| pick-b87d4bc9f6e1 | G02 | ✗ | edge=0.0101 |
| pick-b87d4bc9f6e1 | G01 | ✓ | stats_age_h=1.14387936062283e-06 stats_ok=True sched_ok=True |
| pick-347063ea981d | G10 | ✓ | sealed=True prereg_ok=True |
| pick-347063ea981d | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-347063ea981d | G08 | ✓ | liq=True secs_to_tip=9565 |
| pick-347063ea981d | G07 | ✗ | injury_fresh=False known=False |
| pick-347063ea981d | G06 | ✗ | luck_z_backed=-3.5010037422131344 |
| pick-347063ea981d | G05 | ✓ | model_ll=0.5948310732486749 market_ll=0.5948310732486749 |
| pick-347063ea981d | G04 | ✓ | disagreement=0.08898451428383403 |
| pick-347063ea981d | G03 | ✗ | ev=-0.01821805456911363 |
| pick-347063ea981d | G02 | ✗ | edge=-0.0182 |
| pick-347063ea981d | G01 | ✓ | stats_age_h=1.14387936062283e-06 stats_ok=True sched_ok=True |

## Daily slate — player props (9-of-10) & parlay pricing

- **Bucks Star1 (synthetic)**: cleared median line in 8/10 · mean 30.4 · MC over-prob 0.764
- **Bucks Star2 (synthetic)**: cleared median line in 9/10 · mean 27.2 · MC over-prob 0.81
- **Bulls Star1 (synthetic)**: cleared median line in 7/10 · mean 18.7 · MC over-prob 0.645
- **Bulls Star2 (synthetic)**: cleared median line in 8/10 · mean 23.5 · MC over-prob 0.749
- **Celtics Star1 (synthetic)**: cleared median line in 7/10 · mean 23.5 · MC over-prob 0.753
- **Celtics Star2 (synthetic)**: cleared median line in 7/10 · mean 17.4 · MC over-prob 0.677
- **Hawks Star1 (synthetic)**: cleared median line in 9/10 · mean 21.7 · MC over-prob 0.778
- **Hawks Star2 (synthetic)**: cleared median line in 8/10 · mean 19.5 · MC over-prob 0.7
- **Heat Star1 (synthetic)**: cleared median line in 6/10 · mean 17.6 · MC over-prob 0.636
- **Heat Star2 (synthetic)**: cleared median line in 8/10 · mean 26.8 · MC over-prob 0.745
- **Knicks Star1 (synthetic)**: cleared median line in 8/10 · mean 28.9 · MC over-prob 0.737
- **Knicks Star2 (synthetic)**: cleared median line in 8/10 · mean 29.6 · MC over-prob 0.731
- **Lakers Star1 (synthetic)**: cleared median line in 7/10 · mean 15.5 · MC over-prob 0.632
- **Lakers Star2 (synthetic)**: cleared median line in 5/10 · mean 20.3 · MC over-prob 0.646
- **Mavericks Star1 (synthetic)**: cleared median line in 6/10 · mean 22.1 · MC over-prob 0.67
- **Mavericks Star2 (synthetic)**: cleared median line in 6/10 · mean 24.2 · MC over-prob 0.716
- **Nuggets Star1 (synthetic)**: cleared median line in 8/10 · mean 20.1 · MC over-prob 0.699
- **Nuggets Star2 (synthetic)**: cleared median line in 8/10 · mean 18.4 · MC over-prob 0.768
- **Rockets Star1 (synthetic)**: cleared median line in 7/10 · mean 27.7 · MC over-prob 0.668
- **Rockets Star2 (synthetic)**: cleared median line in 8/10 · mean 21.8 · MC over-prob 0.727

**Daily parlay (copula-priced):** fair P=0.409 vs naive product P=0.4043 · rho used=0.028 measured={'rho': 0.028, 'pairs': 3312}
- Bucks Star2 (synthetic) over 23.0 (p=0.81, 9/10 last)
- Warriors Star2 (synthetic) over 27.5 (p=0.81, 10/10 last)
- Suns Star1 (synthetic) over 24.0 (p=0.791, 9/10 last)
- Hawks Star1 (synthetic) over 18.5 (p=0.778, 9/10 last)

## Price × time (cents→USD, epoch seconds)

| Ticker | Ticks | First epoch s | Last epoch s | Corr(time,price) |
|---|---|---|---|---|
| — | 0 | Kalshi public reads unreachable in this environment (logged) — GitHub Actions populates | | |

### ≥$0.10 jumps (news investigation links)

- None flagged yet.

## Weather markets — forecast vs price

Latest NYC forecast record: `{'ok': False, 'city': 'New York', 'forecast_high_f': None}`. Method: NWS official forecast (api.weather.gov) stored with timestamp; revisions correlated with Kalshi bucket midnight changes in analysis.py (`bucket_probs_normal`, sd flagged). Settlement always from Kalshi's named station/rules, never from forecast.

## Correlations & lessons

- Time-price correlation per ticker is tabulated above; with <3 ticks no claim is made (n/a, not zero).
- Estimator disagreement is the headline confidence signal; blends are printed underneath, never as a single headline rating.
- Rejected candidates are retained above specifically for false-reject (gate ablation) analysis.

## Questions to answer to significantly increase performance

1. Which gate(s) most often fail on eventual winners (false rejects)? Re-tune thresholds OOS, never in-sample.
2. Does estimator disagreement predict loss better than edge size? If so, tighten G04 cap below 0.12.
3. Is the market-anchored weight stable by league? Report model vs market log-loss per league weekly.
4. Do B2B/3-in-4 and travel adjustments improve log-loss OOS, or are the priors harmful? Ablate them.
5. Do injury-minute redistributions improve prop calibration, especially for starter OUT vs GTD?
6. What rho should price parlays by league pair (same-game props correlate via pace)? Measure co-hit rates.
7. Are weather-bucket edges real or forecast-sd misspecification? Compare NWS sd=3F vs observed forecast error.
8. Do >=$0.10 price jumps precede settlement direction (news) or mean-revert? Event-study the jump flags.
9. Is 1-unit confidence staking calibrated (units vs realized ROI by tier)?
10. Which teams sit outside the luck noise band, and does refusing to lean on them improve OOS ROI?

## Suggestions & changes log

- Seeded suggestions are in `docs/SUGGESTIONS.md`; implemented changes are git-committed with this report.

## Limitations (manual review)

- `2026-12-26T21:20:40.415210+00:00` **weather-nws**: NWS fetch failed: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)> Workaround: Actions egress; api.weather.gov requires UA header (set).
- `2026-12-26T21:19:45.211429+00:00` **nba-stat-pages**: Official stat page fetch incomplete: {'traditional': {'ok': False, 'bytes': 0}, 'opponent': {'ok': False, 'bytes': 0}, 'advanced': {'ok': False, 'bytes': 0}} Workaround: stats.nba.com often blocks bots; G01 freshness gate fails closed on stale inputs (see issue #38 Tier-A ingestion).
- `2026-12-26T21:19:45.084234+00:00` **injury-pdf**: No injury PDFs saved (URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>) Workaround: Actions egress + official page parse; freshness gate will fail closed for prop/full-game bets until fresh.
- `2026-12-26T21:19:38.950714+00:00` **kalshi-public-read**: No market ticks ingested. Errors sample: ['Sports: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>', 'Weather: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>'] Workaround: In GitHub Actions (open egress) this populates; sandbox egress is allow-listed to github/pypi only.
- `2026-12-26T21:19:38.471259+00:00` **kalshi-auth**: No demo credentials in environment. Workaround: Set GitHub Actions secrets; workflow performs read-only check first.
- See `docs/LIMITATIONS.md` for the standing list (sandbox egress, ESPN unofficial API, arena coords, order-path verification).
# TRADE ANALYSIS & STRATEGY RESEARCH — SaveHumanity

Generated 2026-12-25T22:55:54.056293+00:00 UTC · Run `run-bc27185baf` · **DEMO/PAPER ONLY — no real-money trades are ever placed by this system.**

Ledger verification: `ok=True count=8 head=96749af215fcbd59… broken=[]`

## Portfolio (Kalshi demo / paper-labelled)

- Trades recorded: 0 (paper/demo breakdown: {}) · Settled: 0
- Realized P&L: $0.00 on $0.00 staked · ROI 0.0% · Win rate 0.0%
- Kalshi auth check: `{'ok': False, 'error': 'credentials not present in this environment (expected in sandbox; set GH Actions secrets KALSHI_KEY_ID/KALSHI_PRIVATE_KEY)'}`
- Backtest OOS log-loss: `{'n': 19, 'll_a': 0.566833757525116, 'll_b': 0.6307181091780905, 'll_blend': 0.5948310732486749, 'll_market': 0.5948310732486749, 'll_anchor': 0.5948310732486749, 'source': 'walkforward-prior-games-only', 't_blend_minus_a': 1.4648051312527963, 't_blend_minus_b': -1.783290405882156}` (A vs B vs blend vs market vs anchored)
- Walk-forward (leakage-free, prior-games-only): n=19 llA=0.5668 llB=0.6307 llBlend=0.5948 t(blend-A)=1.4648051312527963 t(blend-B)=-1.783290405882156 — full table: reports/BACKTEST_OOS.md, method: docs/SCIENTIFIC_METHOD.md
- Pinned home win rate: 0.6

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
| pick-ff9fb1acfed4 2026-12-25T22:55:47.768873+00:00 | NBA|Boston Celtics@Dallas Mavericks|synth-2026-12-25-3 | SH-FULLGAME-EDGE | 0.7350770126906558 | 0.7326292664456303 | 0.02608041393001681 | 0.005077012690655858 | 0.0 | 3852s | bet |
| pick-a80565a8211a 2026-12-25T22:55:47.766422+00:00 | NBA|Los Angeles Lakers@Golden State Warriors|synth-2026-12-25-2 | SH-FULLGAME-EDGE | 0.8371766652380596 | 0.8288494313461882 | 0.20305182767655397 | 0.0071766652380595986 | 0.0 | 3852s | bet |
| pick-5f6dce5b8275 2026-12-25T22:55:47.764071+00:00 | NBA|New York Knicks@Atlanta Hawks|synth-2026-12-25-1 | SH-FULLGAME-EDGE | 0.8782797502172981 | 0.8984172633379535 | 0.08898451428383403 | -0.021720249782701928 | 0.0 | 3852s | bet |
| pick-edb1e498322f 2026-12-25T22:55:47.760463+00:00 | NBA|Boston Celtics@Milwaukee Bucks|synth-2026-12-25-0 | SH-FULLGAME-EDGE | 0.7339160739916766 | 0.7362866667012676 | 0.05226822213145366 | -0.006083926008323415 | 0.0 | 3852s | bet |
| pick-9353101ddafc 2026-12-25T22:55:07.519320+00:00 | NBA|Boston Celtics@Dallas Mavericks|synth-2026-12-25-3 | SH-FULLGAME-EDGE | 0.7504066064672361 | 0.7632884539987908 | 0.02608041393001681 | -0.009593393532763894 | 0.0 | 3892s | bet |
| pick-dd39d0fc7f0c 2026-12-25T22:55:07.516848+00:00 | NBA|Los Angeles Lakers@Golden State Warriors|synth-2026-12-25-2 | SH-FULLGAME-EDGE | 0.8305375725014649 | 0.8155712458729989 | 0.20305182767655397 | 0.01053757250146492 | 0.0 | 3892s | bet |
| pick-b42667e50315 2026-12-25T22:55:07.514571+00:00 | NBA|New York Knicks@Atlanta Hawks|synth-2026-12-25-1 | SH-FULLGAME-EDGE | 0.8544201217766665 | 0.8506980064566901 | 0.08898451428383403 | 0.004420121776666508 | 0.0 | 3892s | bet |
| pick-9a676215d71c 2026-12-25T22:55:07.512211+00:00 | NBA|Boston Celtics@Milwaukee Bucks|synth-2026-12-25-0 | SH-FULLGAME-EDGE | 0.7348945121536925 | 0.7382435430252995 | 0.05226822213145366 | -0.005105487846307488 | 0.0 | 3892s | bet |

### Gate detail (latest)

| Pick | Gate | Pass | Detail |
|---|---|---|---|
| pick-ff9fb1acfed4 | G10 | ✓ | sealed=True prereg_ok=True |
| pick-ff9fb1acfed4 | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-ff9fb1acfed4 | G08 | ✓ | liq=True secs_to_tip=3852 |
| pick-ff9fb1acfed4 | G07 | ✗ | injury_fresh=False known=False |
| pick-ff9fb1acfed4 | G06 | ✗ | luck_z_backed=-2.6673248954384183 |
| pick-ff9fb1acfed4 | G05 | ✓ | model_ll=0.5948310732486749 market_ll=0.5948310732486749 |
| pick-ff9fb1acfed4 | G04 | ✓ | disagreement=0.02608041393001681 |
| pick-ff9fb1acfed4 | G03 | ✗ | ev=0.005077012690655858 |
| pick-ff9fb1acfed4 | G02 | ✗ | edge=0.0051 |
| pick-ff9fb1acfed4 | G01 | ✓ | stats_age_h=0.011181788510746426 stats_ok=True sched_ok=True |
| pick-a80565a8211a | G10 | ✓ | sealed=True prereg_ok=True |
| pick-a80565a8211a | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-a80565a8211a | G08 | ✓ | liq=True secs_to_tip=3852 |
| pick-a80565a8211a | G07 | ✗ | injury_fresh=False known=False |
| pick-a80565a8211a | G06 | ✓ | luck_z_backed=-1.3420780904045884 |
| pick-a80565a8211a | G05 | ✓ | model_ll=0.5948310732486749 market_ll=0.5948310732486749 |
| pick-a80565a8211a | G04 | ✗ | disagreement=0.20305182767655397 |
| pick-a80565a8211a | G03 | ✗ | ev=0.0071766652380595986 |
| pick-a80565a8211a | G02 | ✗ | edge=0.0072 |
| pick-a80565a8211a | G01 | ✓ | stats_age_h=0.011181788510746426 stats_ok=True sched_ok=True |
| pick-5f6dce5b8275 | G10 | ✓ | sealed=True prereg_ok=True |
| pick-5f6dce5b8275 | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-5f6dce5b8275 | G08 | ✓ | liq=True secs_to_tip=3852 |
| pick-5f6dce5b8275 | G07 | ✗ | injury_fresh=False known=False |
| pick-5f6dce5b8275 | G06 | ✗ | luck_z_backed=-3.5010037422131344 |
| pick-5f6dce5b8275 | G05 | ✓ | model_ll=0.5948310732486749 market_ll=0.5948310732486749 |
| pick-5f6dce5b8275 | G04 | ✓ | disagreement=0.08898451428383403 |
| pick-5f6dce5b8275 | G03 | ✗ | ev=-0.021720249782701928 |
| pick-5f6dce5b8275 | G02 | ✗ | edge=-0.0217 |
| pick-5f6dce5b8275 | G01 | ✓ | stats_age_h=0.011181788510746426 stats_ok=True sched_ok=True |

## Daily slate — player props (9-of-10) & parlay pricing

- **Bucks Star1 (synthetic)**: cleared median line in 8/10 · mean 30.4 · MC over-prob 0.75
- **Bucks Star2 (synthetic)**: cleared median line in 9/10 · mean 27.2 · MC over-prob 0.798
- **Bulls Star1 (synthetic)**: cleared median line in 7/10 · mean 18.7 · MC over-prob 0.645
- **Bulls Star2 (synthetic)**: cleared median line in 8/10 · mean 23.5 · MC over-prob 0.74
- **Celtics Star1 (synthetic)**: cleared median line in 7/10 · mean 23.5 · MC over-prob 0.729
- **Celtics Star2 (synthetic)**: cleared median line in 7/10 · mean 17.4 · MC over-prob 0.674
- **Hawks Star1 (synthetic)**: cleared median line in 9/10 · mean 21.7 · MC over-prob 0.758
- **Hawks Star2 (synthetic)**: cleared median line in 8/10 · mean 19.5 · MC over-prob 0.711
- **Heat Star1 (synthetic)**: cleared median line in 6/10 · mean 17.6 · MC over-prob 0.651
- **Heat Star2 (synthetic)**: cleared median line in 8/10 · mean 26.8 · MC over-prob 0.741
- **Knicks Star1 (synthetic)**: cleared median line in 8/10 · mean 28.9 · MC over-prob 0.709
- **Knicks Star2 (synthetic)**: cleared median line in 8/10 · mean 29.6 · MC over-prob 0.748
- **Lakers Star1 (synthetic)**: cleared median line in 7/10 · mean 15.5 · MC over-prob 0.658
- **Lakers Star2 (synthetic)**: cleared median line in 5/10 · mean 20.3 · MC over-prob 0.664
- **Mavericks Star1 (synthetic)**: cleared median line in 6/10 · mean 22.1 · MC over-prob 0.685
- **Mavericks Star2 (synthetic)**: cleared median line in 6/10 · mean 24.2 · MC over-prob 0.704
- **Nuggets Star1 (synthetic)**: cleared median line in 8/10 · mean 20.1 · MC over-prob 0.692
- **Nuggets Star2 (synthetic)**: cleared median line in 8/10 · mean 18.4 · MC over-prob 0.78
- **Rockets Star1 (synthetic)**: cleared median line in 7/10 · mean 27.7 · MC over-prob 0.665
- **Rockets Star2 (synthetic)**: cleared median line in 8/10 · mean 21.8 · MC over-prob 0.719

**Daily parlay (copula-priced):** fair P=0.3735 vs naive product P=0.3701 · rho used=0.028 measured={'rho': 0.028, 'pairs': 3312}
- Bucks Star2 (synthetic) over 23.0 (p=0.798, 9/10 last)
- Suns Star1 (synthetic) over 24.0 (p=0.788, 9/10 last)
- Warriors Star2 (synthetic) over 27.5 (p=0.775, 10/10 last)
- Hawks Star1 (synthetic) over 18.5 (p=0.758, 9/10 last)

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

- `2026-12-25T22:55:54.051404+00:00` **weather-nws**: NWS fetch failed: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)> Workaround: Actions egress; api.weather.gov requires UA header (set).
- `2026-12-25T22:55:23.186404+00:00` **nba-stat-pages**: Official stat page fetch incomplete: {'traditional': {'ok': False, 'bytes': 0}, 'opponent': {'ok': False, 'bytes': 0}, 'advanced': {'ok': False, 'bytes': 0}} Workaround: stats.nba.com often blocks bots; G01 freshness gate fails closed on stale inputs (see issue #38 Tier-A ingestion).
- `2026-12-25T22:55:23.037278+00:00` **injury-pdf**: No injury PDFs saved (URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>) Workaround: Actions egress + official page parse; freshness gate will fail closed for prop/full-game bets until fresh.
- `2026-12-25T22:55:16.887838+00:00` **kalshi-public-read**: No market ticks ingested. Errors sample: ['Sports: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>', 'Weather: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>'] Workaround: In GitHub Actions (open egress) this populates; sandbox egress is allow-listed to github/pypi only.
- `2026-12-25T22:55:16.358544+00:00` **kalshi-auth**: No demo credentials in environment. Workaround: Set GitHub Actions secrets; workflow performs read-only check first.
- `2026-12-25T22:55:13.800156+00:00` **weather-nws**: NWS fetch failed: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)> Workaround: Actions egress; api.weather.gov requires UA header (set).
- `2026-12-25T22:54:43.038173+00:00` **nba-stat-pages**: Official stat page fetch incomplete: {'traditional': {'ok': False, 'bytes': 0}, 'opponent': {'ok': False, 'bytes': 0}, 'advanced': {'ok': False, 'bytes': 0}} Workaround: stats.nba.com often blocks bots; G01 freshness gate fails closed on stale inputs (see issue #38 Tier-A ingestion).
- `2026-12-25T22:54:42.904005+00:00` **injury-pdf**: No injury PDFs saved (URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>) Workaround: Actions egress + official page parse; freshness gate will fail closed for prop/full-game bets until fresh.
- `2026-12-25T22:54:36.741697+00:00` **kalshi-public-read**: No market ticks ingested. Errors sample: ['Sports: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>', 'Weather: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>'] Workaround: In GitHub Actions (open egress) this populates; sandbox egress is allow-listed to github/pypi only.
- `2026-12-25T22:54:36.309477+00:00` **kalshi-auth**: No demo credentials in environment. Workaround: Set GitHub Actions secrets; workflow performs read-only check first.
- See `docs/LIMITATIONS.md` for the standing list (sandbox egress, ESPN unofficial API, arena coords, order-path verification).
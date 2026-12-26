# TRADE ANALYSIS & STRATEGY RESEARCH — SaveHumanity

Generated 2026-12-26T21:28:26.590590+00:00 UTC · Run `run-0c2f213961` · **DEMO/PAPER ONLY — no real-money trades are ever placed by this system.**

Ledger verification: `ok=True count=4 head=e65f3adbd709595e… broken=[]`

## Portfolio (Kalshi demo / paper-labelled)

- Trades recorded: 0 (paper/demo breakdown: {}) · Settled: 0
- Realized P&L: $0.00 on $0.00 staked · ROI 0.0% · Win rate 0.0%
- Kalshi auth check: `{'ok': False, 'error': 'credentials not present in this environment (expected in sandbox; set GH Actions secrets KALSHI_KEY_ID/KALSHI_PRIVATE_KEY)'}`
- Backtest OOS log-loss: `{'n': 19, 'll_a': 0.566833757525116, 'll_b': 0.6307181091780905, 'll_blend': 0.5948310732486749, 'll_market': 0.5948310732486749, 'll_anchor': 0.5948310732486749, 'source': 'walkforward-prior-games-only', 't_blend_minus_a': 1.4648051312527963, 't_blend_minus_b': -1.783290405882156}` (A vs B vs blend vs market vs anchored)
- Walk-forward (leakage-free, prior-games-only): n=19 llA=0.5668 llB=0.6307 llBlend=0.5948 t(blend-A)=1.4648051312527963 t(blend-B)=-1.783290405882156 — full table: reports/BACKTEST_OOS.md, method: docs/SCIENTIFIC_METHOD.md
- Pinned home win rate: {'NBA': 0.6, 'NFL': 0.58, 'NCAAF': 0.58, 'NCAA_WBB': 0.58, 'NCAA_MBB': 0.58}
- Fees: EV/edge/settlement are net of the Kalshi taker fee 0.07·P·(1−P) per contract (official schedule eff. 2026-07-07, https://kalshi.com/docs/kalshi-fee-schedule.pdf); resting-order maker treatment varies by series multiplier — see LIMITATIONS.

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
| pick-ccdd4ec7adb0 2026-12-26T21:28:20.276428+00:00 | NBA|Boston Celtics@Dallas Mavericks|synth-2026-12-26-3 | SH-FULLGAME-EDGE | 0.7417449501522857 | 0.7459651413688899 | 0.02608041393001681 | -0.021455049847714302 | 0.0 | 9099s | bet |
| pick-83862d781acd 2026-12-26T21:28:20.273733+00:00 | NBA|Los Angeles Lakers@Golden State Warriors|synth-2026-12-26-2 | SH-FULLGAME-EDGE | 0.8333090997687285 | 0.8211143004075261 | 0.20305182767655397 | 0.0029090997687285167 | 0.0 | 9099s | bet |
| pick-613761f41edb 2026-12-26T21:28:20.270792+00:00 | NBA|New York Knicks@Atlanta Hawks|synth-2026-12-26-1 | SH-FULLGAME-EDGE | 0.8674273403068371 | 0.8767124435170314 | 0.08898451428383403 | -0.019972659693162902 | 0.0 | 9099s | bet |
| pick-013da86e570a 2026-12-26T21:28:20.267661+00:00 | NBA|Boston Celtics@Milwaukee Bucks|synth-2026-12-26-0 | SH-FULLGAME-EDGE | 0.748752489875145 | 0.7659594984682043 | 0.05226822213145366 | -0.03364751012485504 | 0.0 | 9099s | bet |

### Gate detail (latest)

| Pick | Gate | Pass | Detail |
|---|---|---|---|
| pick-ccdd4ec7adb0 | G10 | ✓ | sealed=True prereg_ok=True |
| pick-ccdd4ec7adb0 | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-ccdd4ec7adb0 | G08 | ✓ | liq=True secs_to_tip=9099 |
| pick-ccdd4ec7adb0 | G07 | ✗ | injury_fresh=False known=False |
| pick-ccdd4ec7adb0 | G06 | ✗ | luck_z_backed=-2.6673248954384183 |
| pick-ccdd4ec7adb0 | G05 | ✓ | model_ll=0.5948310732486749 market_ll=0.5948310732486749 |
| pick-ccdd4ec7adb0 | G04 | ✓ | disagreement=0.02608041393001681 |
| pick-ccdd4ec7adb0 | G03 | ✗ | ev=-0.021455049847714302 |
| pick-ccdd4ec7adb0 | G02 | ✗ | edge=-0.0215 |
| pick-ccdd4ec7adb0 | G01 | ✓ | stats_age_h=1.5885300106472438e-06 stats_ok=True sched_ok=True |
| pick-83862d781acd | G10 | ✓ | sealed=True prereg_ok=True |
| pick-83862d781acd | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-83862d781acd | G08 | ✓ | liq=True secs_to_tip=9099 |
| pick-83862d781acd | G07 | ✗ | injury_fresh=False known=False |
| pick-83862d781acd | G06 | ✓ | luck_z_backed=-1.3420780904045884 |
| pick-83862d781acd | G05 | ✓ | model_ll=0.5948310732486749 market_ll=0.5948310732486749 |
| pick-83862d781acd | G04 | ✗ | disagreement=0.20305182767655397 |
| pick-83862d781acd | G03 | ✗ | ev=0.0029090997687285167 |
| pick-83862d781acd | G02 | ✗ | edge=0.0029 |
| pick-83862d781acd | G01 | ✓ | stats_age_h=1.5885300106472438e-06 stats_ok=True sched_ok=True |
| pick-613761f41edb | G10 | ✓ | sealed=True prereg_ok=True |
| pick-613761f41edb | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-613761f41edb | G08 | ✓ | liq=True secs_to_tip=9099 |
| pick-613761f41edb | G07 | ✗ | injury_fresh=False known=False |
| pick-613761f41edb | G06 | ✗ | luck_z_backed=-3.5010037422131344 |
| pick-613761f41edb | G05 | ✓ | model_ll=0.5948310732486749 market_ll=0.5948310732486749 |
| pick-613761f41edb | G04 | ✓ | disagreement=0.08898451428383403 |
| pick-613761f41edb | G03 | ✗ | ev=-0.019972659693162902 |
| pick-613761f41edb | G02 | ✗ | edge=-0.0200 |
| pick-613761f41edb | G01 | ✓ | stats_age_h=1.5885300106472438e-06 stats_ok=True sched_ok=True |

## Daily slate — player props (9-of-10) & parlay pricing

- **Bucks Star1 (synthetic)**: cleared median line in 8/10 · mean 30.4 · MC over-prob 0.753
- **Bucks Star2 (synthetic)**: cleared median line in 9/10 · mean 27.2 · MC over-prob 0.775
- **Bulls Star1 (synthetic)**: cleared median line in 7/10 · mean 18.7 · MC over-prob 0.645
- **Bulls Star2 (synthetic)**: cleared median line in 8/10 · mean 23.5 · MC over-prob 0.728
- **Celtics Star1 (synthetic)**: cleared median line in 7/10 · mean 23.5 · MC over-prob 0.73
- **Celtics Star2 (synthetic)**: cleared median line in 7/10 · mean 17.4 · MC over-prob 0.689
- **Hawks Star1 (synthetic)**: cleared median line in 9/10 · mean 21.7 · MC over-prob 0.774
- **Hawks Star2 (synthetic)**: cleared median line in 8/10 · mean 19.5 · MC over-prob 0.716
- **Heat Star1 (synthetic)**: cleared median line in 6/10 · mean 17.6 · MC over-prob 0.65
- **Heat Star2 (synthetic)**: cleared median line in 8/10 · mean 26.8 · MC over-prob 0.749
- **Knicks Star1 (synthetic)**: cleared median line in 8/10 · mean 28.9 · MC over-prob 0.701
- **Knicks Star2 (synthetic)**: cleared median line in 8/10 · mean 29.6 · MC over-prob 0.731
- **Lakers Star1 (synthetic)**: cleared median line in 7/10 · mean 15.5 · MC over-prob 0.66
- **Lakers Star2 (synthetic)**: cleared median line in 5/10 · mean 20.3 · MC over-prob 0.658
- **Mavericks Star1 (synthetic)**: cleared median line in 6/10 · mean 22.1 · MC over-prob 0.678
- **Mavericks Star2 (synthetic)**: cleared median line in 6/10 · mean 24.2 · MC over-prob 0.713
- **Nuggets Star1 (synthetic)**: cleared median line in 8/10 · mean 20.1 · MC over-prob 0.69
- **Nuggets Star2 (synthetic)**: cleared median line in 8/10 · mean 18.4 · MC over-prob 0.773
- **Rockets Star1 (synthetic)**: cleared median line in 7/10 · mean 27.7 · MC over-prob 0.689
- **Rockets Star2 (synthetic)**: cleared median line in 8/10 · mean 21.8 · MC over-prob 0.704

**Daily parlay (copula-priced):** fair P=0.3794 vs naive product P=0.3748 · rho used=0.028 measured={'rho': 0.028, 'pairs': 3312}
- Suns Star1 (synthetic) over 24.0 (p=0.792, 9/10 last)
- Warriors Star2 (synthetic) over 27.5 (p=0.788, 10/10 last)
- Bucks Star2 (synthetic) over 23.0 (p=0.775, 9/10 last)
- Hawks Star1 (synthetic) over 18.5 (p=0.774, 9/10 last)

## Price × time (cents→USD, epoch seconds)

| Ticker | Ticks | First epoch s | Last epoch s | Corr(time,price) |
|---|---|---|---|---|
| — | 0 | Kalshi public reads unreachable in this environment (logged) — GitHub Actions populates | | |

### ≥$0.10 jumps (news investigation links)

- None flagged yet.

## Live events tracked until resolution

- Verified finals stored: 60 · still-open games: 4 · settlements: 0 (latest stamp —)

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

- `2026-12-26T21:28:26.584178+00:00` **weather-nws**: NWS fetch failed: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)> Workaround: Actions egress; api.weather.gov requires UA header (set).
- `2026-12-26T21:27:31.201102+00:00` **nba-stat-pages**: Official stat page fetch incomplete: {'traditional': {'ok': False, 'bytes': 0}, 'opponent': {'ok': False, 'bytes': 0}, 'advanced': {'ok': False, 'bytes': 0}} Workaround: stats.nba.com often blocks bots; G01 freshness gate fails closed on stale inputs (see issue #38 Tier-A ingestion).
- `2026-12-26T21:27:31.086617+00:00` **injury-pdf**: No injury PDFs saved (URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>) Workaround: Actions egress + official page parse; freshness gate will fail closed for prop/full-game bets until fresh.
- `2026-12-26T21:27:24.879591+00:00` **kalshi-public-read**: No market ticks ingested. Errors sample: ['Sports: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>', 'Weather: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>'] Workaround: In GitHub Actions (open egress) this populates; sandbox egress is allow-listed to github/pypi only.
- `2026-12-26T21:27:24.302348+00:00` **kalshi-auth**: No demo credentials in environment. Workaround: Set GitHub Actions secrets; workflow performs read-only check first.
- See `docs/LIMITATIONS.md` for the standing list (sandbox egress, ESPN unofficial API, arena coords, order-path verification).
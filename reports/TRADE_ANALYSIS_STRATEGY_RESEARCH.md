# TRADE ANALYSIS & STRATEGY RESEARCH — SaveHumanity

Generated 2026-12-28T00:32:24.818974+00:00 UTC · Run `run-2d5e8563fc` · **DEMO/PAPER ONLY — no real-money trades are ever placed by this system.**

Ledger verification: `ok=True count=4 head=bf57a3db54cf1bf2… broken=[]`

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
| pick-d379080e797d 2026-12-28T00:32:18.541991+00:00 | NBA|Boston Celtics@Dallas Mavericks|synth-2026-12-28-3 | SH-FULLGAME-EDGE | 0.7305057849563945 | 0.7234868109771074 | 0.02608041393001681 | -0.0036942150436054637 | 0.0 | 84461s | bet |
| pick-cac896ea322d 2026-12-28T00:32:18.538968+00:00 | NBA|Los Angeles Lakers@Golden State Warriors|synth-2026-12-28-2 | SH-FULLGAME-EDGE | 0.8647359548496854 | 0.8839680105694397 | 0.20305182767655397 | -0.022664045150314654 | 0.0 | 84461s | bet |
| pick-bd5cca8c09ba 2026-12-28T00:32:18.536219+00:00 | NBA|New York Knicks@Atlanta Hawks|synth-2026-12-28-1 | SH-FULLGAME-EDGE | 0.8671416647331615 | 0.8761410923696802 | 0.08898451428383403 | -0.02025833526683855 | 0.0 | 84461s | bet |
| pick-932d85044a17 2026-12-28T00:32:18.533289+00:00 | NBA|Boston Celtics@Milwaukee Bucks|synth-2026-12-28-0 | SH-FULLGAME-EDGE | 0.7333097725137097 | 0.7350740637453337 | 0.05226822213145366 | -0.020190227486290332 | 0.0 | 84461s | bet |

### Gate detail (latest)

| Pick | Gate | Pass | Detail |
|---|---|---|---|
| pick-d379080e797d | G10 | ✓ | sealed=True prereg_ok=True |
| pick-d379080e797d | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-d379080e797d | G08 | ✓ | liq=True secs_to_tip=84461 |
| pick-d379080e797d | G07 | ✗ | injury_fresh=False known=False |
| pick-d379080e797d | G06 | ✗ | luck_z_backed=-2.6673248954384183 |
| pick-d379080e797d | G05 | ✓ | model_ll=0.5948310732486749 market_ll=0.5948310732486749 |
| pick-d379080e797d | G04 | ✓ | disagreement=0.02608041393001681 |
| pick-d379080e797d | G03 | ✗ | ev=-0.0036942150436054637 |
| pick-d379080e797d | G02 | ✗ | edge=-0.0037 |
| pick-d379080e797d | G01 | ✓ | stats_age_h=1.0706318749321832e-06 stats_ok=True sched_ok=True |
| pick-cac896ea322d | G10 | ✓ | sealed=True prereg_ok=True |
| pick-cac896ea322d | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-cac896ea322d | G08 | ✓ | liq=True secs_to_tip=84461 |
| pick-cac896ea322d | G07 | ✗ | injury_fresh=False known=False |
| pick-cac896ea322d | G06 | ✓ | luck_z_backed=-1.3420780904045884 |
| pick-cac896ea322d | G05 | ✓ | model_ll=0.5948310732486749 market_ll=0.5948310732486749 |
| pick-cac896ea322d | G04 | ✗ | disagreement=0.20305182767655397 |
| pick-cac896ea322d | G03 | ✗ | ev=-0.022664045150314654 |
| pick-cac896ea322d | G02 | ✗ | edge=-0.0227 |
| pick-cac896ea322d | G01 | ✓ | stats_age_h=1.0706318749321832e-06 stats_ok=True sched_ok=True |
| pick-bd5cca8c09ba | G10 | ✓ | sealed=True prereg_ok=True |
| pick-bd5cca8c09ba | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-bd5cca8c09ba | G08 | ✓ | liq=True secs_to_tip=84461 |
| pick-bd5cca8c09ba | G07 | ✗ | injury_fresh=False known=False |
| pick-bd5cca8c09ba | G06 | ✗ | luck_z_backed=-3.5010037422131344 |
| pick-bd5cca8c09ba | G05 | ✓ | model_ll=0.5948310732486749 market_ll=0.5948310732486749 |
| pick-bd5cca8c09ba | G04 | ✓ | disagreement=0.08898451428383403 |
| pick-bd5cca8c09ba | G03 | ✗ | ev=-0.02025833526683855 |
| pick-bd5cca8c09ba | G02 | ✗ | edge=-0.0203 |
| pick-bd5cca8c09ba | G01 | ✓ | stats_age_h=1.0706318749321832e-06 stats_ok=True sched_ok=True |

## Daily slate — player props (9-of-10) & parlay pricing

- **Bucks Star1 (synthetic)**: cleared median line in 8/10 · mean 30.4 · MC over-prob 0.763
- **Bucks Star2 (synthetic)**: cleared median line in 9/10 · mean 27.2 · MC over-prob 0.799
- **Bulls Star1 (synthetic)**: cleared median line in 7/10 · mean 18.7 · MC over-prob 0.628
- **Bulls Star2 (synthetic)**: cleared median line in 8/10 · mean 23.5 · MC over-prob 0.736
- **Celtics Star1 (synthetic)**: cleared median line in 7/10 · mean 23.5 · MC over-prob 0.724
- **Celtics Star2 (synthetic)**: cleared median line in 7/10 · mean 17.4 · MC over-prob 0.679
- **Hawks Star1 (synthetic)**: cleared median line in 9/10 · mean 21.7 · MC over-prob 0.772
- **Hawks Star2 (synthetic)**: cleared median line in 8/10 · mean 19.5 · MC over-prob 0.693
- **Heat Star1 (synthetic)**: cleared median line in 6/10 · mean 17.6 · MC over-prob 0.654
- **Heat Star2 (synthetic)**: cleared median line in 8/10 · mean 26.8 · MC over-prob 0.766
- **Knicks Star1 (synthetic)**: cleared median line in 8/10 · mean 28.9 · MC over-prob 0.723
- **Knicks Star2 (synthetic)**: cleared median line in 8/10 · mean 29.6 · MC over-prob 0.728
- **Lakers Star1 (synthetic)**: cleared median line in 7/10 · mean 15.5 · MC over-prob 0.644
- **Lakers Star2 (synthetic)**: cleared median line in 5/10 · mean 20.3 · MC over-prob 0.657
- **Mavericks Star1 (synthetic)**: cleared median line in 6/10 · mean 22.1 · MC over-prob 0.669
- **Mavericks Star2 (synthetic)**: cleared median line in 6/10 · mean 24.2 · MC over-prob 0.717
- **Nuggets Star1 (synthetic)**: cleared median line in 8/10 · mean 20.1 · MC over-prob 0.7
- **Nuggets Star2 (synthetic)**: cleared median line in 8/10 · mean 18.4 · MC over-prob 0.774
- **Rockets Star1 (synthetic)**: cleared median line in 7/10 · mean 27.7 · MC over-prob 0.66
- **Rockets Star2 (synthetic)**: cleared median line in 8/10 · mean 21.8 · MC over-prob 0.732

**Daily parlay (copula-priced):** fair P=0.3982 vs naive product P=0.3953 · rho used=0.028 measured={'rho': 0.028, 'pairs': 3312}
- Suns Star1 (synthetic) over 24.0 (p=0.8, 9/10 last)
- Warriors Star2 (synthetic) over 27.5 (p=0.8, 10/10 last)
- Bucks Star2 (synthetic) over 23.0 (p=0.799, 9/10 last)
- Hawks Star1 (synthetic) over 18.5 (p=0.772, 9/10 last)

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

- `2026-12-28T00:32:24.813832+00:00` **weather-nws**: NWS fetch failed: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)> Workaround: Actions egress; api.weather.gov requires UA header (set).
- `2026-12-28T00:31:29.618522+00:00` **nba-stat-pages**: Official stat page fetch incomplete: {'traditional': {'ok': False, 'bytes': 0}, 'opponent': {'ok': False, 'bytes': 0}, 'advanced': {'ok': False, 'bytes': 0}} Workaround: stats.nba.com often blocks bots; G01 freshness gate fails closed on stale inputs (see issue #38 Tier-A ingestion).
- `2026-12-28T00:31:29.479027+00:00` **injury-pdf**: No injury PDFs saved (URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>) Workaround: Actions egress + official page parse; freshness gate will fail closed for prop/full-game bets until fresh.
- `2026-12-28T00:31:23.181378+00:00` **kalshi-public-read**: No market ticks ingested. Errors sample: ['Sports: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>', 'Weather: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>'] Workaround: In GitHub Actions (open egress) this populates; sandbox egress is allow-listed to github/pypi only.
- `2026-12-28T00:31:22.683720+00:00` **kalshi-auth**: No demo credentials in environment. Workaround: Set GitHub Actions secrets; workflow performs read-only check first.
- See `docs/LIMITATIONS.md` for the standing list (sandbox egress, ESPN unofficial API, arena coords, order-path verification).
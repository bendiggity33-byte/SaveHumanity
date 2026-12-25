# TRADE ANALYSIS & STRATEGY RESEARCH — SaveHumanity

Generated 2026-12-25T21:22:42.627595+00:00 UTC · Run `run-c9289c80a6` · **DEMO/PAPER ONLY — no real-money trades are ever placed by this system.**

Ledger verification: `ok=True count=4 head=139c0f505227727f… broken=[]`

## Portfolio (Kalshi demo / paper-labelled)

- Trades recorded: 0 (paper/demo breakdown: {}) · Settled: 0
- Realized P&L: $0.00 on $0.00 staked · ROI 0.0% · Win rate 0.0%
- Kalshi auth check: `{'ok': False, 'error': 'credentials not present in this environment (expected in sandbox; set GH Actions secrets KALSHI_KEY_ID/KALSHI_PRIVATE_KEY)'}`
- Backtest OOS log-loss: `{'n': 60, 'll_a': 0.6890172787270706, 'll_b': 0.8097071484226172, 'll_blend': 0.7253450398736068, 'll_market': 0.7253450398736068, 'll_anchor': 0.7253450398736068, 'source': 'verified-finals'}` (A vs B vs blend vs market vs anchored)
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
| pick-3d49caf31200 2026-12-25T21:22:36.325859+00:00 | NBA|Boston Celtics@Dallas Mavericks|synth-2026-12-25-3 | SH-FULLGAME-EDGE | 0.733663127503761 | 0.7298014960718404 | 0.02608041393001681 | 0.0036631275037609656 | 0.0 | 9443s | bet |
| pick-778028e57582 2026-12-25T21:22:36.323418+00:00 | NBA|Los Angeles Lakers@Golden State Warriors|synth-2026-12-25-2 | SH-FULLGAME-EDGE | 0.8575833914163717 | 0.8696628837028125 | 0.20305182767655397 | -0.012416608583628252 | 0.0 | 9443s | bet |
| pick-a269cb1ea047 2026-12-25T21:22:36.320884+00:00 | NBA|New York Knicks@Atlanta Hawks|synth-2026-12-25-1 | SH-FULLGAME-EDGE | 0.8540263393876737 | 0.8499104416787048 | 0.08898451428383403 | 0.004026339387673716 | 0.0 | 9443s | bet |
| pick-0bd78f4762af 2026-12-25T21:22:36.318467+00:00 | NBA|Boston Celtics@Milwaukee Bucks|synth-2026-12-25-0 | SH-FULLGAME-EDGE | 0.7358705735637521 | 0.7401956658454186 | 0.05226822213145366 | -0.004129426436247918 | 0.0 | 9443s | bet |

### Gate detail (latest)

| Pick | Gate | Pass | Detail |
|---|---|---|---|
| pick-3d49caf31200 | G10 | ✓ | sealed=True prereg_ok=True |
| pick-3d49caf31200 | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-3d49caf31200 | G08 | ✓ | liq=True secs_to_tip=9443 |
| pick-3d49caf31200 | G07 | ✗ | injury_fresh=False known=False |
| pick-3d49caf31200 | G06 | ✗ | luck_z_backed=-2.6673248954384183 |
| pick-3d49caf31200 | G05 | ✓ | model_ll=0.7253450398736068 market_ll=0.7253450398736068 |
| pick-3d49caf31200 | G04 | ✓ | disagreement=0.02608041393001681 |
| pick-3d49caf31200 | G03 | ✗ | ev=0.0036631275037609656 |
| pick-3d49caf31200 | G02 | ✗ | edge=0.0037 |
| pick-3d49caf31200 | G01 | ✓ | stats_age_h=1.1495749155680338e-06 stats_ok=True sched_ok=True |
| pick-778028e57582 | G10 | ✓ | sealed=True prereg_ok=True |
| pick-778028e57582 | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-778028e57582 | G08 | ✓ | liq=True secs_to_tip=9443 |
| pick-778028e57582 | G07 | ✗ | injury_fresh=False known=False |
| pick-778028e57582 | G06 | ✓ | luck_z_backed=-1.3420780904045884 |
| pick-778028e57582 | G05 | ✓ | model_ll=0.7253450398736068 market_ll=0.7253450398736068 |
| pick-778028e57582 | G04 | ✗ | disagreement=0.20305182767655397 |
| pick-778028e57582 | G03 | ✗ | ev=-0.012416608583628252 |
| pick-778028e57582 | G02 | ✗ | edge=-0.0124 |
| pick-778028e57582 | G01 | ✓ | stats_age_h=1.1495749155680338e-06 stats_ok=True sched_ok=True |
| pick-a269cb1ea047 | G10 | ✓ | sealed=True prereg_ok=True |
| pick-a269cb1ea047 | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-a269cb1ea047 | G08 | ✓ | liq=True secs_to_tip=9443 |
| pick-a269cb1ea047 | G07 | ✗ | injury_fresh=False known=False |
| pick-a269cb1ea047 | G06 | ✗ | luck_z_backed=-3.5010037422131344 |
| pick-a269cb1ea047 | G05 | ✓ | model_ll=0.7253450398736068 market_ll=0.7253450398736068 |
| pick-a269cb1ea047 | G04 | ✓ | disagreement=0.08898451428383403 |
| pick-a269cb1ea047 | G03 | ✗ | ev=0.004026339387673716 |
| pick-a269cb1ea047 | G02 | ✗ | edge=0.0040 |
| pick-a269cb1ea047 | G01 | ✓ | stats_age_h=1.1495749155680338e-06 stats_ok=True sched_ok=True |

## Daily slate — player props (9-of-10) & parlay pricing

- **Bucks Star1 (synthetic)**: cleared median line in 8/10 · mean 30.4 · MC over-prob 0.764
- **Bucks Star2 (synthetic)**: cleared median line in 9/10 · mean 27.2 · MC over-prob 0.787
- **Bulls Star1 (synthetic)**: cleared median line in 7/10 · mean 18.7 · MC over-prob 0.635
- **Bulls Star2 (synthetic)**: cleared median line in 8/10 · mean 23.5 · MC over-prob 0.759
- **Celtics Star1 (synthetic)**: cleared median line in 7/10 · mean 23.5 · MC over-prob 0.707
- **Celtics Star2 (synthetic)**: cleared median line in 7/10 · mean 17.4 · MC over-prob 0.665
- **Hawks Star1 (synthetic)**: cleared median line in 9/10 · mean 21.7 · MC over-prob 0.766
- **Hawks Star2 (synthetic)**: cleared median line in 8/10 · mean 19.5 · MC over-prob 0.696
- **Heat Star1 (synthetic)**: cleared median line in 6/10 · mean 17.6 · MC over-prob 0.628
- **Heat Star2 (synthetic)**: cleared median line in 8/10 · mean 26.8 · MC over-prob 0.778
- **Knicks Star1 (synthetic)**: cleared median line in 8/10 · mean 28.9 · MC over-prob 0.723
- **Knicks Star2 (synthetic)**: cleared median line in 8/10 · mean 29.6 · MC over-prob 0.737
- **Lakers Star1 (synthetic)**: cleared median line in 7/10 · mean 15.5 · MC over-prob 0.644
- **Lakers Star2 (synthetic)**: cleared median line in 5/10 · mean 20.3 · MC over-prob 0.665
- **Mavericks Star1 (synthetic)**: cleared median line in 6/10 · mean 22.1 · MC over-prob 0.693
- **Mavericks Star2 (synthetic)**: cleared median line in 6/10 · mean 24.2 · MC over-prob 0.714
- **Nuggets Star1 (synthetic)**: cleared median line in 8/10 · mean 20.1 · MC over-prob 0.699
- **Nuggets Star2 (synthetic)**: cleared median line in 8/10 · mean 18.4 · MC over-prob 0.772
- **Rockets Star1 (synthetic)**: cleared median line in 7/10 · mean 27.7 · MC over-prob 0.679
- **Rockets Star2 (synthetic)**: cleared median line in 8/10 · mean 21.8 · MC over-prob 0.721

**Daily parlay (copula-priced):** fair P=0.3827 vs naive product P=0.3781 · rho used=0.028 measured={'rho': 0.028, 'pairs': 3312}
- Warriors Star2 (synthetic) over 27.5 (p=0.803, 10/10 last)
- Bucks Star2 (synthetic) over 23.0 (p=0.787, 9/10 last)
- Suns Star1 (synthetic) over 24.0 (p=0.78, 9/10 last)
- Hawks Star1 (synthetic) over 18.5 (p=0.766, 9/10 last)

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

- `2026-12-25T21:22:42.622463+00:00` **weather-nws**: NWS fetch failed: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)> Workaround: Actions egress; api.weather.gov requires UA header (set).
- `2026-12-25T21:22:11.837473+00:00` **nba-stat-pages**: Official stat page fetch incomplete: {'traditional': {'ok': False, 'bytes': 0}, 'opponent': {'ok': False, 'bytes': 0}, 'advanced': {'ok': False, 'bytes': 0}} Workaround: stats.nba.com often blocks bots; G01 freshness gate fails closed on stale inputs (see issue #38 Tier-A ingestion).
- `2026-12-25T21:22:11.707289+00:00` **injury-pdf**: No injury PDFs saved (URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>) Workaround: Actions egress + official page parse; freshness gate will fail closed for prop/full-game bets until fresh.
- `2026-12-25T21:22:05.528957+00:00` **kalshi-public-read**: No market ticks ingested. Errors sample: ['Sports: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>', 'Weather: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>'] Workaround: In GitHub Actions (open egress) this populates; sandbox egress is allow-listed to github/pypi only.
- `2026-12-25T21:22:05.085218+00:00` **kalshi-auth**: No demo credentials in environment. Workaround: Set GitHub Actions secrets; workflow performs read-only check first.
- See `docs/LIMITATIONS.md` for the standing list (sandbox egress, ESPN unofficial API, arena coords, order-path verification).
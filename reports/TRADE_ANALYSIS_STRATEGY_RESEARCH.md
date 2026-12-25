# TRADE ANALYSIS & STRATEGY RESEARCH — SaveHumanity

Generated 2026-12-25T21:11:36.485557+00:00 UTC · Run `run-a50cc52f6a` · **DEMO/PAPER ONLY — no real-money trades are ever placed by this system.**

Ledger verification: `ok=True count=4 head=a09b4be223e6322c… broken=[]`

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
| pick-091897ebd1e8 2026-12-25T21:11:30.211519+00:00 | NBA|Boston Celtics@Dallas Mavericks|synth-2026-12-25-3 | SH-FULLGAME-EDGE | 0.7497360295945128 | 0.7619473002533442 | 0.02608041393001681 | -0.01026397040548721 | 0.0 | 10109s | bet |
| pick-d26b1f0e880c 2026-12-25T21:11:30.208948+00:00 | NBA|Los Angeles Lakers@Golden State Warriors|synth-2026-12-25-2 | SH-FULLGAME-EDGE | 0.8452736072142034 | 0.8450433152984759 | 0.20305182767655397 | -0.004726392785796563 | 0.0 | 10109s | bet |
| pick-a6148d74daa1 2026-12-25T21:11:30.206419+00:00 | NBA|New York Knicks@Atlanta Hawks|synth-2026-12-25-1 | SH-FULLGAME-EDGE | 0.8484155999219782 | 0.8386889627473136 | 0.08898451428383403 | 0.008415599921978267 | 0.0 | 10109s | bet |
| pick-467bb65e9290 2026-12-25T21:11:30.203591+00:00 | NBA|Boston Celtics@Milwaukee Bucks|synth-2026-12-25-0 | SH-FULLGAME-EDGE | 0.7348945121536925 | 0.7382435430252995 | 0.05226822213145366 | -0.005105487846307488 | 0.0 | 10109s | bet |

### Gate detail (latest)

| Pick | Gate | Pass | Detail |
|---|---|---|---|
| pick-091897ebd1e8 | G10 | ✓ | sealed=True prereg_ok=True |
| pick-091897ebd1e8 | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-091897ebd1e8 | G08 | ✓ | liq=True secs_to_tip=10109 |
| pick-091897ebd1e8 | G07 | ✗ | injury_fresh=False known=False |
| pick-091897ebd1e8 | G06 | ✗ | luck_z_backed=-2.6673248954384183 |
| pick-091897ebd1e8 | G05 | ✓ | model_ll=0.7253450398736068 market_ll=0.7253450398736068 |
| pick-091897ebd1e8 | G04 | ✓ | disagreement=0.02608041393001681 |
| pick-091897ebd1e8 | G03 | ✗ | ev=-0.01026397040548721 |
| pick-091897ebd1e8 | G02 | ✗ | edge=-0.0103 |
| pick-091897ebd1e8 | G01 | ✓ | stats_age_h=1.1824236975775824e-06 stats_ok=True sched_ok=True |
| pick-d26b1f0e880c | G10 | ✓ | sealed=True prereg_ok=True |
| pick-d26b1f0e880c | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-d26b1f0e880c | G08 | ✓ | liq=True secs_to_tip=10109 |
| pick-d26b1f0e880c | G07 | ✗ | injury_fresh=False known=False |
| pick-d26b1f0e880c | G06 | ✓ | luck_z_backed=-1.3420780904045884 |
| pick-d26b1f0e880c | G05 | ✓ | model_ll=0.7253450398736068 market_ll=0.7253450398736068 |
| pick-d26b1f0e880c | G04 | ✗ | disagreement=0.20305182767655397 |
| pick-d26b1f0e880c | G03 | ✗ | ev=-0.004726392785796563 |
| pick-d26b1f0e880c | G02 | ✗ | edge=-0.0047 |
| pick-d26b1f0e880c | G01 | ✓ | stats_age_h=1.1824236975775824e-06 stats_ok=True sched_ok=True |
| pick-a6148d74daa1 | G10 | ✓ | sealed=True prereg_ok=True |
| pick-a6148d74daa1 | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-a6148d74daa1 | G08 | ✓ | liq=True secs_to_tip=10109 |
| pick-a6148d74daa1 | G07 | ✗ | injury_fresh=False known=False |
| pick-a6148d74daa1 | G06 | ✗ | luck_z_backed=-3.5010037422131344 |
| pick-a6148d74daa1 | G05 | ✓ | model_ll=0.7253450398736068 market_ll=0.7253450398736068 |
| pick-a6148d74daa1 | G04 | ✓ | disagreement=0.08898451428383403 |
| pick-a6148d74daa1 | G03 | ✗ | ev=0.008415599921978267 |
| pick-a6148d74daa1 | G02 | ✗ | edge=0.0084 |
| pick-a6148d74daa1 | G01 | ✓ | stats_age_h=1.1824236975775824e-06 stats_ok=True sched_ok=True |

## Daily slate — player props (9-of-10) & parlay pricing

- **Bucks Star1 (synthetic)**: cleared median line in 8/10 · mean 30.4 · MC over-prob 0.762
- **Bucks Star2 (synthetic)**: cleared median line in 9/10 · mean 27.2 · MC over-prob 0.791
- **Bulls Star1 (synthetic)**: cleared median line in 7/10 · mean 18.7 · MC over-prob 0.661
- **Bulls Star2 (synthetic)**: cleared median line in 8/10 · mean 23.5 · MC over-prob 0.748
- **Celtics Star1 (synthetic)**: cleared median line in 7/10 · mean 23.5 · MC over-prob 0.738
- **Celtics Star2 (synthetic)**: cleared median line in 7/10 · mean 17.4 · MC over-prob 0.69
- **Hawks Star1 (synthetic)**: cleared median line in 9/10 · mean 21.7 · MC over-prob 0.756
- **Hawks Star2 (synthetic)**: cleared median line in 8/10 · mean 19.5 · MC over-prob 0.709
- **Heat Star1 (synthetic)**: cleared median line in 6/10 · mean 17.6 · MC over-prob 0.646
- **Heat Star2 (synthetic)**: cleared median line in 8/10 · mean 26.8 · MC over-prob 0.759
- **Knicks Star1 (synthetic)**: cleared median line in 8/10 · mean 28.9 · MC over-prob 0.73
- **Knicks Star2 (synthetic)**: cleared median line in 8/10 · mean 29.6 · MC over-prob 0.739
- **Lakers Star1 (synthetic)**: cleared median line in 7/10 · mean 15.5 · MC over-prob 0.638
- **Lakers Star2 (synthetic)**: cleared median line in 5/10 · mean 20.3 · MC over-prob 0.654
- **Mavericks Star1 (synthetic)**: cleared median line in 6/10 · mean 22.1 · MC over-prob 0.676
- **Mavericks Star2 (synthetic)**: cleared median line in 6/10 · mean 24.2 · MC over-prob 0.715
- **Nuggets Star1 (synthetic)**: cleared median line in 8/10 · mean 20.1 · MC over-prob 0.69
- **Nuggets Star2 (synthetic)**: cleared median line in 8/10 · mean 18.4 · MC over-prob 0.762
- **Rockets Star1 (synthetic)**: cleared median line in 7/10 · mean 27.7 · MC over-prob 0.681
- **Rockets Star2 (synthetic)**: cleared median line in 8/10 · mean 21.8 · MC over-prob 0.733

**Daily parlay (copula-priced):** fair P=0.3849 vs naive product P=0.383 · rho used=0.028 measured={'rho': 0.028, 'pairs': 3312}
- Suns Star1 (synthetic) over 24.0 (p=0.8, 9/10 last)
- Warriors Star2 (synthetic) over 27.5 (p=0.799, 10/10 last)
- Bucks Star2 (synthetic) over 23.0 (p=0.791, 9/10 last)
- Hawks Star1 (synthetic) over 18.5 (p=0.756, 9/10 last)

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

- `2026-12-25T21:11:36.480865+00:00` **weather-nws**: NWS fetch failed: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)> Workaround: Actions egress; api.weather.gov requires UA header (set).
- `2026-12-25T21:11:30.192922+00:00` **injury-pdf**: No injury PDFs saved (URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>) Workaround: Actions egress + official page parse; freshness gate will fail closed for prop/full-game bets until fresh.
- `2026-12-25T21:11:24.022450+00:00` **kalshi-public-read**: No market ticks ingested. Errors sample: ['Sports: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>', 'Weather: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>'] Workaround: In GitHub Actions (open egress) this populates; sandbox egress is allow-listed to github/pypi only.
- `2026-12-25T21:11:23.590430+00:00` **kalshi-auth**: No demo credentials in environment. Workaround: Set GitHub Actions secrets; workflow performs read-only check first.
- See `docs/LIMITATIONS.md` for the standing list (sandbox egress, ESPN unofficial API, arena coords, order-path verification).
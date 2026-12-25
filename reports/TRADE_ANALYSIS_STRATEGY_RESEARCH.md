# TRADE ANALYSIS & STRATEGY RESEARCH — SaveHumanity

Generated 2026-12-25T22:58:15.575388+00:00 UTC · Run `run-66eb11d1f8` · **DEMO/PAPER ONLY — no real-money trades are ever placed by this system.**

Ledger verification: `ok=True count=4 head=1821a9f1f4d5c55f… broken=[]`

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
| pick-5e3e79937fa9 2026-12-25T22:58:09.272417+00:00 | NBA|Boston Celtics@Dallas Mavericks|synth-2026-12-25-3 | SH-FULLGAME-EDGE | 0.7591172937450335 | 0.7807098285543854 | 0.02608041393001681 | -0.020882706254966577 | 0.0 | 3710s | bet |
| pick-4e82bc96076e 2026-12-25T22:58:09.269732+00:00 | NBA|Los Angeles Lakers@Golden State Warriors|synth-2026-12-25-2 | SH-FULLGAME-EDGE | 0.8624745205782796 | 0.8794451420266283 | 0.20305182767655397 | -0.017525479421720447 | 0.0 | 3710s | bet |
| pick-a3ef471d8fd5 2026-12-25T22:58:09.267656+00:00 | NBA|New York Knicks@Atlanta Hawks|synth-2026-12-25-1 | SH-FULLGAME-EDGE | 0.8769137458588376 | 0.8956852546210324 | 0.08898451428383403 | -0.023086254141162388 | 0.0 | 3710s | bet |
| pick-5c4980a7a250 2026-12-25T22:58:09.265216+00:00 | NBA|Boston Celtics@Milwaukee Bucks|synth-2026-12-25-0 | SH-FULLGAME-EDGE | 0.7197570637697788 | 0.7079686462574721 | 0.05226822213145366 | 0.009757063769778807 | 0.0 | 3710s | bet |

### Gate detail (latest)

| Pick | Gate | Pass | Detail |
|---|---|---|---|
| pick-5e3e79937fa9 | G10 | ✓ | sealed=True prereg_ok=True |
| pick-5e3e79937fa9 | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-5e3e79937fa9 | G08 | ✓ | liq=True secs_to_tip=3710 |
| pick-5e3e79937fa9 | G07 | ✗ | injury_fresh=False known=False |
| pick-5e3e79937fa9 | G06 | ✗ | luck_z_backed=-2.6673248954384183 |
| pick-5e3e79937fa9 | G05 | ✓ | model_ll=0.5948310732486749 market_ll=0.5948310732486749 |
| pick-5e3e79937fa9 | G04 | ✓ | disagreement=0.02608041393001681 |
| pick-5e3e79937fa9 | G03 | ✗ | ev=-0.020882706254966577 |
| pick-5e3e79937fa9 | G02 | ✗ | edge=-0.0209 |
| pick-5e3e79937fa9 | G01 | ✓ | stats_age_h=1.385013262430827e-06 stats_ok=True sched_ok=True |
| pick-4e82bc96076e | G10 | ✓ | sealed=True prereg_ok=True |
| pick-4e82bc96076e | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-4e82bc96076e | G08 | ✓ | liq=True secs_to_tip=3710 |
| pick-4e82bc96076e | G07 | ✗ | injury_fresh=False known=False |
| pick-4e82bc96076e | G06 | ✓ | luck_z_backed=-1.3420780904045884 |
| pick-4e82bc96076e | G05 | ✓ | model_ll=0.5948310732486749 market_ll=0.5948310732486749 |
| pick-4e82bc96076e | G04 | ✗ | disagreement=0.20305182767655397 |
| pick-4e82bc96076e | G03 | ✗ | ev=-0.017525479421720447 |
| pick-4e82bc96076e | G02 | ✗ | edge=-0.0175 |
| pick-4e82bc96076e | G01 | ✓ | stats_age_h=1.385013262430827e-06 stats_ok=True sched_ok=True |
| pick-a3ef471d8fd5 | G10 | ✓ | sealed=True prereg_ok=True |
| pick-a3ef471d8fd5 | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-a3ef471d8fd5 | G08 | ✓ | liq=True secs_to_tip=3710 |
| pick-a3ef471d8fd5 | G07 | ✗ | injury_fresh=False known=False |
| pick-a3ef471d8fd5 | G06 | ✗ | luck_z_backed=-3.5010037422131344 |
| pick-a3ef471d8fd5 | G05 | ✓ | model_ll=0.5948310732486749 market_ll=0.5948310732486749 |
| pick-a3ef471d8fd5 | G04 | ✓ | disagreement=0.08898451428383403 |
| pick-a3ef471d8fd5 | G03 | ✗ | ev=-0.023086254141162388 |
| pick-a3ef471d8fd5 | G02 | ✗ | edge=-0.0231 |
| pick-a3ef471d8fd5 | G01 | ✓ | stats_age_h=1.385013262430827e-06 stats_ok=True sched_ok=True |

## Daily slate — player props (9-of-10) & parlay pricing

- **Bucks Star1 (synthetic)**: cleared median line in 8/10 · mean 30.4 · MC over-prob 0.755
- **Bucks Star2 (synthetic)**: cleared median line in 9/10 · mean 27.2 · MC over-prob 0.799
- **Bulls Star1 (synthetic)**: cleared median line in 7/10 · mean 18.7 · MC over-prob 0.637
- **Bulls Star2 (synthetic)**: cleared median line in 8/10 · mean 23.5 · MC over-prob 0.751
- **Celtics Star1 (synthetic)**: cleared median line in 7/10 · mean 23.5 · MC over-prob 0.729
- **Celtics Star2 (synthetic)**: cleared median line in 7/10 · mean 17.4 · MC over-prob 0.681
- **Hawks Star1 (synthetic)**: cleared median line in 9/10 · mean 21.7 · MC over-prob 0.763
- **Hawks Star2 (synthetic)**: cleared median line in 8/10 · mean 19.5 · MC over-prob 0.691
- **Heat Star1 (synthetic)**: cleared median line in 6/10 · mean 17.6 · MC over-prob 0.644
- **Heat Star2 (synthetic)**: cleared median line in 8/10 · mean 26.8 · MC over-prob 0.76
- **Knicks Star1 (synthetic)**: cleared median line in 8/10 · mean 28.9 · MC over-prob 0.699
- **Knicks Star2 (synthetic)**: cleared median line in 8/10 · mean 29.6 · MC over-prob 0.729
- **Lakers Star1 (synthetic)**: cleared median line in 7/10 · mean 15.5 · MC over-prob 0.665
- **Lakers Star2 (synthetic)**: cleared median line in 5/10 · mean 20.3 · MC over-prob 0.678
- **Mavericks Star1 (synthetic)**: cleared median line in 6/10 · mean 22.1 · MC over-prob 0.669
- **Mavericks Star2 (synthetic)**: cleared median line in 6/10 · mean 24.2 · MC over-prob 0.712
- **Nuggets Star1 (synthetic)**: cleared median line in 8/10 · mean 20.1 · MC over-prob 0.709
- **Nuggets Star2 (synthetic)**: cleared median line in 8/10 · mean 18.4 · MC over-prob 0.768
- **Rockets Star1 (synthetic)**: cleared median line in 7/10 · mean 27.7 · MC over-prob 0.675
- **Rockets Star2 (synthetic)**: cleared median line in 8/10 · mean 21.8 · MC over-prob 0.727

**Daily parlay (copula-priced):** fair P=0.3987 vs naive product P=0.3958 · rho used=0.028 measured={'rho': 0.028, 'pairs': 3312}
- Warriors Star2 (synthetic) over 27.5 (p=0.806, 10/10 last)
- Suns Star1 (synthetic) over 24.0 (p=0.805, 9/10 last)
- Bucks Star2 (synthetic) over 23.0 (p=0.799, 9/10 last)
- Hawks Star1 (synthetic) over 18.5 (p=0.763, 9/10 last)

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

- `2026-12-25T22:58:15.570823+00:00` **weather-nws**: NWS fetch failed: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)> Workaround: Actions egress; api.weather.gov requires UA header (set).
- `2026-12-25T22:57:44.775894+00:00` **nba-stat-pages**: Official stat page fetch incomplete: {'traditional': {'ok': False, 'bytes': 0}, 'opponent': {'ok': False, 'bytes': 0}, 'advanced': {'ok': False, 'bytes': 0}} Workaround: stats.nba.com often blocks bots; G01 freshness gate fails closed on stale inputs (see issue #38 Tier-A ingestion).
- `2026-12-25T22:57:44.629931+00:00` **injury-pdf**: No injury PDFs saved (URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>) Workaround: Actions egress + official page parse; freshness gate will fail closed for prop/full-game bets until fresh.
- `2026-12-25T22:57:38.424791+00:00` **kalshi-public-read**: No market ticks ingested. Errors sample: ['Sports: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>', 'Weather: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>'] Workaround: In GitHub Actions (open egress) this populates; sandbox egress is allow-listed to github/pypi only.
- `2026-12-25T22:57:37.959064+00:00` **kalshi-auth**: No demo credentials in environment. Workaround: Set GitHub Actions secrets; workflow performs read-only check first.
- See `docs/LIMITATIONS.md` for the standing list (sandbox egress, ESPN unofficial API, arena coords, order-path verification).
# TRADE ANALYSIS & STRATEGY RESEARCH — SaveHumanity

Generated 2026-12-25T22:51:44.371857+00:00 UTC · Run `run-2cb8a33cf4` · **DEMO/PAPER ONLY — no real-money trades are ever placed by this system.**

Ledger verification: `ok=True count=4 head=47c12c1dae219ca4… broken=[]`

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
| pick-b7e4624016be 2026-12-25T22:51:38.089998+00:00 | NBA|Boston Celtics@Dallas Mavericks|synth-2026-12-25-3 | SH-FULLGAME-EDGE | 0.7414909146247373 | 0.745457070313793 | 0.02608041393001681 | -0.008509085375262737 | 0.0 | 4101s | bet |
| pick-401d5605cfee 2026-12-25T22:51:38.087286+00:00 | NBA|Los Angeles Lakers@Golden State Warriors|synth-2026-12-25-2 | SH-FULLGAME-EDGE | 0.8367449815395933 | 0.8279860639492559 | 0.20305182767655397 | 0.006744981539593353 | 0.0 | 4101s | bet |
| pick-8afb601afc5a 2026-12-25T22:51:38.084518+00:00 | NBA|New York Knicks@Atlanta Hawks|synth-2026-12-25-1 | SH-FULLGAME-EDGE | 0.884486529632553 | 0.9108308221684633 | 0.08898451428383403 | -0.025513470367447 | 0.0 | 4101s | bet |
| pick-67bf00f37acc 2026-12-25T22:51:38.081617+00:00 | NBA|Boston Celtics@Milwaukee Bucks|synth-2026-12-25-0 | SH-FULLGAME-EDGE | 0.7329059523657712 | 0.7342664234494568 | 0.05226822213145366 | 0.0029059523657711805 | 0.0 | 4101s | bet |

### Gate detail (latest)

| Pick | Gate | Pass | Detail |
|---|---|---|---|
| pick-b7e4624016be | G10 | ✓ | sealed=True prereg_ok=True |
| pick-b7e4624016be | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-b7e4624016be | G08 | ✓ | liq=True secs_to_tip=4101 |
| pick-b7e4624016be | G07 | ✗ | injury_fresh=False known=False |
| pick-b7e4624016be | G06 | ✗ | luck_z_backed=-2.6673248954384183 |
| pick-b7e4624016be | G05 | ✓ | model_ll=0.7253450398736068 market_ll=0.7253450398736068 |
| pick-b7e4624016be | G04 | ✓ | disagreement=0.02608041393001681 |
| pick-b7e4624016be | G03 | ✗ | ev=-0.008509085375262737 |
| pick-b7e4624016be | G02 | ✗ | edge=-0.0085 |
| pick-b7e4624016be | G01 | ✓ | stats_age_h=1.1095735761854384e-06 stats_ok=True sched_ok=True |
| pick-401d5605cfee | G10 | ✓ | sealed=True prereg_ok=True |
| pick-401d5605cfee | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-401d5605cfee | G08 | ✓ | liq=True secs_to_tip=4101 |
| pick-401d5605cfee | G07 | ✗ | injury_fresh=False known=False |
| pick-401d5605cfee | G06 | ✓ | luck_z_backed=-1.3420780904045884 |
| pick-401d5605cfee | G05 | ✓ | model_ll=0.7253450398736068 market_ll=0.7253450398736068 |
| pick-401d5605cfee | G04 | ✗ | disagreement=0.20305182767655397 |
| pick-401d5605cfee | G03 | ✗ | ev=0.006744981539593353 |
| pick-401d5605cfee | G02 | ✗ | edge=0.0067 |
| pick-401d5605cfee | G01 | ✓ | stats_age_h=1.1095735761854384e-06 stats_ok=True sched_ok=True |
| pick-8afb601afc5a | G10 | ✓ | sealed=True prereg_ok=True |
| pick-8afb601afc5a | G09 | ✓ | demo=True dup=False open_units=0.0/10.0 |
| pick-8afb601afc5a | G08 | ✓ | liq=True secs_to_tip=4101 |
| pick-8afb601afc5a | G07 | ✗ | injury_fresh=False known=False |
| pick-8afb601afc5a | G06 | ✗ | luck_z_backed=-3.5010037422131344 |
| pick-8afb601afc5a | G05 | ✓ | model_ll=0.7253450398736068 market_ll=0.7253450398736068 |
| pick-8afb601afc5a | G04 | ✓ | disagreement=0.08898451428383403 |
| pick-8afb601afc5a | G03 | ✗ | ev=-0.025513470367447 |
| pick-8afb601afc5a | G02 | ✗ | edge=-0.0255 |
| pick-8afb601afc5a | G01 | ✓ | stats_age_h=1.1095735761854384e-06 stats_ok=True sched_ok=True |

## Daily slate — player props (9-of-10) & parlay pricing

- **Bucks Star1 (synthetic)**: cleared median line in 8/10 · mean 30.4 · MC over-prob 0.763
- **Bucks Star2 (synthetic)**: cleared median line in 9/10 · mean 27.2 · MC over-prob 0.792
- **Bulls Star1 (synthetic)**: cleared median line in 7/10 · mean 18.7 · MC over-prob 0.636
- **Bulls Star2 (synthetic)**: cleared median line in 8/10 · mean 23.5 · MC over-prob 0.759
- **Celtics Star1 (synthetic)**: cleared median line in 7/10 · mean 23.5 · MC over-prob 0.725
- **Celtics Star2 (synthetic)**: cleared median line in 7/10 · mean 17.4 · MC over-prob 0.694
- **Hawks Star1 (synthetic)**: cleared median line in 9/10 · mean 21.7 · MC over-prob 0.788
- **Hawks Star2 (synthetic)**: cleared median line in 8/10 · mean 19.5 · MC over-prob 0.694
- **Heat Star1 (synthetic)**: cleared median line in 6/10 · mean 17.6 · MC over-prob 0.668
- **Heat Star2 (synthetic)**: cleared median line in 8/10 · mean 26.8 · MC over-prob 0.744
- **Knicks Star1 (synthetic)**: cleared median line in 8/10 · mean 28.9 · MC over-prob 0.72
- **Knicks Star2 (synthetic)**: cleared median line in 8/10 · mean 29.6 · MC over-prob 0.728
- **Lakers Star1 (synthetic)**: cleared median line in 7/10 · mean 15.5 · MC over-prob 0.649
- **Lakers Star2 (synthetic)**: cleared median line in 5/10 · mean 20.3 · MC over-prob 0.646
- **Mavericks Star1 (synthetic)**: cleared median line in 6/10 · mean 22.1 · MC over-prob 0.659
- **Mavericks Star2 (synthetic)**: cleared median line in 6/10 · mean 24.2 · MC over-prob 0.711
- **Nuggets Star1 (synthetic)**: cleared median line in 8/10 · mean 20.1 · MC over-prob 0.719
- **Nuggets Star2 (synthetic)**: cleared median line in 8/10 · mean 18.4 · MC over-prob 0.751
- **Rockets Star1 (synthetic)**: cleared median line in 7/10 · mean 27.7 · MC over-prob 0.665
- **Rockets Star2 (synthetic)**: cleared median line in 8/10 · mean 21.8 · MC over-prob 0.716

**Daily parlay (copula-priced):** fair P=0.3988 vs naive product P=0.3939 · rho used=0.028 measured={'rho': 0.028, 'pairs': 3312}
- Suns Star1 (synthetic) over 24.0 (p=0.802, 9/10 last)
- Bucks Star2 (synthetic) over 23.0 (p=0.792, 9/10 last)
- Hawks Star1 (synthetic) over 18.5 (p=0.788, 9/10 last)
- Warriors Star2 (synthetic) over 27.5 (p=0.786, 10/10 last)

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

- `2026-12-25T22:51:44.367679+00:00` **weather-nws**: NWS fetch failed: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)> Workaround: Actions egress; api.weather.gov requires UA header (set).
- `2026-12-25T22:51:13.644467+00:00` **nba-stat-pages**: Official stat page fetch incomplete: {'traditional': {'ok': False, 'bytes': 0}, 'opponent': {'ok': False, 'bytes': 0}, 'advanced': {'ok': False, 'bytes': 0}} Workaround: stats.nba.com often blocks bots; G01 freshness gate fails closed on stale inputs (see issue #38 Tier-A ingestion).
- `2026-12-25T22:51:13.510744+00:00` **injury-pdf**: No injury PDFs saved (URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>) Workaround: Actions egress + official page parse; freshness gate will fail closed for prop/full-game bets until fresh.
- `2026-12-25T22:51:07.358390+00:00` **kalshi-public-read**: No market ticks ingested. Errors sample: ['Sports: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>', 'Weather: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>'] Workaround: In GitHub Actions (open egress) this populates; sandbox egress is allow-listed to github/pypi only.
- `2026-12-25T22:51:06.891275+00:00` **kalshi-auth**: No demo credentials in environment. Workaround: Set GitHub Actions secrets; workflow performs read-only check first.
- See `docs/LIMITATIONS.md` for the standing list (sandbox egress, ESPN unofficial API, arena coords, order-path verification).
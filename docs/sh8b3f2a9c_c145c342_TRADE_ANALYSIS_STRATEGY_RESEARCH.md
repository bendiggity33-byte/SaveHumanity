# TRADE ANALYSIS & STRATEGY RESEARCH REPORT

_Generated 2026-12-25T22:50:56.951940+00:00. Demo/paper only — no real-money trades. Ledger chain: OK (n=14, head=2c3727748cafde6c…). Settlement stamp: no settlements this run (awaiting verified finals)_

## Injury report banner

- Revision/retrieval: retrieval=2026-12-25T22:50:55.882387+00:00 ok=False; pdfs_stored=0; diff_vs_previous=None

## Portfolio performance (Kalshi demo account tracking)

- Placed (demo/paper): 1 · Settled: 0 · Rejected candidates: 0
- Settled PnL: $0 on $0 staked · ROI: None
- Correlation(model p, outcome) on settled: None

### Performance by strategy

| Strategy | n | win% | PnL $ | ROI |
|---|---|---|---|---|
| — | no settled trades yet |  |  |  |

### Performance by league / event type

| Event type | n | win% | PnL $ | ROI |
|---|---|---|---|---|
| — | no settled trades yet |  |  |  |

## Calibration & disagreement performance (settled trades only — Q1)

_No settled trades yet (n=0) — calibration tables activate automatically as settlements accrue. Disagreement is now stored on every placed trade record for this analysis._

## Estimator disagreement = headline confidence (blend underneath)

| Event | Elo p(home) | Stats p(home) | DISAGREEMENT (headline) | Blend p(home) | Market $ | Confidence |
|---|---|---|---|---|---|---|
| SA @ NY | 0.5657 | 0.4607 | 0.105 | 0.4319 | 0.4 | MEDIUM |
| GB @ CHI | 0.6021 | 0.4882 | 0.1139 | 0.5626 | 0.58 | MEDIUM |

## Every candidate: reasoning for entry, exit, and rejection

### SA @ NY — KXNBAGAME-SYNTH-NYSA (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G03:data_freshness', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0319 evidence=EV/contract $0.0319 vs model p=0.4319 price=0.4 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.105 evidence=disagreement=0.105 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: FAIL value=1.7157993219444443 evidence=stats age=1.7157993219444443h source=bundled snapshot (fixture) fixture_only=True threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.03 evidence=spread=0.03 volume24h=5000 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 6, 'recent_games': 6} evidence=games=6 recent=6 threshold=>= 5
  - G06 luck_band: PASS value=0.485 evidence=max |luck z| among involved teams = 0.485 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: PASS value=30.0 evidence=injury report age=30.0h unresolved_high=False revision=2026-12-25T22:50:55.882387+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.25, 'kelly': 0.0532, 'agreement_scaler': 0.7, 'ev_per_contract': 0.0319, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G03:data_freshness', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0319; disagreement=0.105; fixture_only=True
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 0, 'back_to_back': True, 'three_in_four': True, 'games_in_prior_4_days': 3, 'travel_miles': 0.0, 'n_prior': 5} · away: {'rest_days': 0, 'back_to_back': True, 'three_in_four': True, 'games_in_prior_4_days': 3, 'travel_miles': 0.0, 'n_prior': 4}
- Injury adjustment: {'p_home_adjusted': 0.43189521892205324, 'delta_pts': -0.75, 'flags': ['Synthetic Wing D (NY) Questionable — partial adjustment, minutes risk remains'], 'synthetic_impact': True}
- Injury scenario (Synthetic Wing D (NY), Questionable, impact 2.5 pts): p_home if OUT = 0.352 (swing -0.0799); teammate prop-mean multiplier 1.075
### GB @ CHI — KXNFLGAME-SYNTH-CHIGB (sim_edge_1unit)
- Gates: 4/10 gates passed (40%); threshold 75% -> BLOCK · failed: ['G01:edge_ev', 'G03:data_freshness', 'G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: FAIL value=-0.0174 evidence=EV/contract $-0.0174 vs model p=0.5626 price=0.58 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.1139 evidence=disagreement=0.1139 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: FAIL value=1.7157993219444443 evidence=stats age=1.7157993219444443h source=bundled snapshot (fixture) fixture_only=True threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.04 evidence=spread=0.04 volume24h=3000 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: FAIL value={'historical_games': 4, 'recent_games': 4} evidence=games=4 recent=4 threshold=>= 5
  - G06 luck_band: PASS value=0.363 evidence=max |luck z| among involved teams = 0.363 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-25T22:50:55.882387+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': False, 'duplicate': True, 'units': 0.0, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.0, 'risk_usd': 0.0, 'contracts_at_price': 0.0, 'kelly': 0.0, 'agreement_scaler': 0.7, 'ev_per_contract': -0.0174, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G01:edge_ev', 'G03:data_freshness', 'G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=-0.0174; disagreement=0.1139; fixture_only=True
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 1, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': 0.0, 'n_prior': 3} · away: {'rest_days': 1, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': 0.0, 'n_prior': 4}
- Injury adjustment: {'p_home_adjusted': 0.5625695530756258, 'delta_pts': 0.0, 'flags': []}

## Placed trades (full detail)

| Time (s-precise UTC) | Ticker | Side | Price $ | Contracts | Units | Model p | EV $ | Outcome | PnL $ | ROI |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-25T21:11:21.285974+00:00 | KXNBAGAME-SYNTH-NYSA | bid_yes_SA | 0.4 | 1.25 | 0.5 | 0.4319 | 0.0319 | None | None | None |

- **KXNBAGAME-SYNTH-NYSA**: entry — Entered 1.25 contracts of KXNBAGAME-SYNTH-NYSA (bid_yes_SA) at $0.4 = 0.5 units (1-unit system). Model p=0.4319 vs market $0.4, EV $0.0319/contract. Estimators: Elo 0.5657 / Stats 0.4607 (home), disagreement 0.105 = HEADLINE confidence MEDIUM. Gates 8/10 gates passed (80%); threshold 75% -> ALLOW. Exit plan: hold to settlement unless sharp adverse move >=$0.10 with sourced news or post-injury disagreement >0.20 — then exit with logged reason.
  exit — Hold to settlement (strategy exit_rule in pre-registration). 

## Best-performing trades ranking

| Rank | Ticker | Event type | PnL $ | ROI | Outcome |
|---|---|---|---|---|---|
| — | no settled trades yet |  |  |  |  |

## Parlay pricing: correlated (rho) vs naive product

- Daily parlay — cleared line 9+ of last 10 (2026-12-25): legs=[{'player': 'Synthetic Guard A (NY)', 'prop': 'points', 'line': 24.5}, {'player': 'Synthetic QB C (CHI)', 'prop': 'passing_yards', 'line': 225.5}] rho=0.3 correlated p=0.4782 (fair $0.4782) vs naive product p=0.43947 — correlated price printed, never withheld.

## Sharp moves (>= $0.10) & possible news links

- No >=$0.10 moves detected in collected candlestick windows this run (see TIME_PRICE report).

## Luck z-scores (refuse to lean on teams outside noise band)

### NBA
| Team | n | W | ExpW | luck z | |z|>2? |
|---|---|---|---|---|---|
| BOS | 2 | 1 | 1.09 | -0.13 | False |
| HOU | 1 | 0 | 0.26 | -0.6 | False |
| NY | 5 | 2 | 2.11 | -0.1 | False |
| SA | 4 | 3 | 2.54 | 0.49 | False |
### NFL
| Team | n | W | ExpW | luck z | |z|>2? |
|---|---|---|---|---|---|
| CHI | 3 | 1 | 1.31 | -0.36 | False |
| DAL | 1 | 1 | 0.59 | 0.83 | False |
| GB | 4 | 2 | 2.1 | -0.1 | False |

## Lessons learned & strategy testing

- Gates that most often block: see failed-gate counts in candidates above; G03/G09 block early runs by design (fixture data / no settled history) — that is the system working, not failing.
- Out-of-sample discipline: thresholds may only change via a NEW pre-registration version (hash-freeze), never mid-sample tweaks.
- Weather markets get special attention in WEATHER_MARKET_RESEARCH (forecast vs actual vs revision).

## Collection log (provenance + failures — work continued past each failure)

- results history file (0 rows): ok=True at 2026-12-25T22:49:50.344751+00:00 /home/user/SaveHumanity/data/sh8b3f2a9c_edecd174_results_history.jsonl
- ESPN NBA scoreboard: ok=False at 2026-12-25T22:49:50.344784+00:00 https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- ESPN NFL scoreboard: ok=False at 2026-12-25T22:49:50.386035+00:00 https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- ESPN NCAAF scoreboard: ok=False at 2026-12-25T22:49:50.416276+00:00 https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- ESPN NCAAM scoreboard: ok=False at 2026-12-25T22:49:50.454655+00:00 https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- ESPN NCAAW scoreboard: ok=False at 2026-12-25T22:49:50.484276+00:00 https://site.api.espn.com/apis/site/v2/sports/basketball/womens-college-basketball/scoreboard URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXAAPL: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXAAPL KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXBTC: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXBTC KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXCBB: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXCBB KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXCFB: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXCFB KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXCONGRESS: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXCONGRESS KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXDOGE15M: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXDOGE15M KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXENT: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXENT KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXFED: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXFED KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXHIGH: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXHIGH KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXHIGHNY: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXHIGHNY KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXINX: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXINX KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXMENTION: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXMENTION KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXNBA: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNBA KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXNBAGAME: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNBAGAME KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXNCAA: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNCAA KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXNFL: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNFL KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXNFLGAME: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNFLGAME KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXPRES: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXPRES KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXRAIN: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXRAIN KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXWBB: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXWBB KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXWTI: ok=False at 2026-12-25T22:49:50.514751+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXWTI KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NBA injury PDFs: ok=False at 2026-12-25T22:50:55.882387+00:00 https://official.nba.com/nba-injury-report/ URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NBA stats traditional page: ok=False at 2026-12-25T22:50:55.921242+00:00 https://stats.nba.com/stats/leagueteamstats?LeagueID=00&Season=2026-27&SeasonType=Regular%20Season&PerMode=Totals&MeasureType=Base URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NBA stats opponent page: ok=False at 2026-12-25T22:50:55.960160+00:00 https://stats.nba.com/stats/leagueteamstats?LeagueID=00&Season=2026-27&SeasonType=Regular%20Season&PerMode=Totals&MeasureType=Opponent URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NBA stats advanced page: ok=False at 2026-12-25T22:50:56.001100+00:00 https://stats.nba.com/stats/leagueteamstats?LeagueID=00&Season=2026-27&SeasonType=Regular%20Season&PerMode=Totals&MeasureType=Advanced URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NWS forecast Chicago: ok=False at 2026-12-25T22:50:56.042186+00:00 https://api.weather.gov/points/41.8781,-87.6298 URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- ESPN NBA standings: ok=False at 2026-12-25T22:50:56.082307+00:00 https://site.api.espn.com/apis/site/v2/sports/basketball/nba/standings URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- ESPN NFL standings: ok=False at 2026-12-25T22:50:56.125217+00:00 https://site.api.espn.com/apis/site/v2/sports/football/nfl/standings URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NWS forecast New York: ok=False at 2026-12-25T22:50:56.165950+00:00 https://api.weather.gov/points/40.7128,-74.006 URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NWS obs KNYC New York: ok=False at 2026-12-25T22:50:56.219088+00:00 https://api.weather.gov/stations/KNYC/observations/latest URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NWS forecast Chicago: ok=False at 2026-12-25T22:50:56.268989+00:00 https://api.weather.gov/points/41.8781,-87.6298 URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NWS obs KORD Chicago: ok=False at 2026-12-25T22:50:56.302431+00:00 https://api.weather.gov/stations/KORD/observations/latest URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NWS forecast Los Angeles: ok=False at 2026-12-25T22:50:56.343574+00:00 https://api.weather.gov/points/34.0522,-118.2437 URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NWS obs KLAX Los Angeles: ok=False at 2026-12-25T22:50:56.388298+00:00 https://api.weather.gov/stations/KLAX/observations/latest URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NWS forecast Denver: ok=False at 2026-12-25T22:50:56.463367+00:00 https://api.weather.gov/points/39.7392,-104.9903 URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NWS obs KDEN Denver: ok=False at 2026-12-25T22:50:56.522142+00:00 https://api.weather.gov/stations/KDEN/observations/latest URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NWS forecast Miami: ok=False at 2026-12-25T22:50:56.559347+00:00 https://api.weather.gov/points/25.7617,-80.1918 URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NWS obs KMIA Miami: ok=False at 2026-12-25T22:50:56.602843+00:00 https://api.weather.gov/stations/KMIA/observations/latest URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NWS forecast Dallas: ok=False at 2026-12-25T22:50:56.657158+00:00 https://api.weather.gov/points/32.7767,-96.797 URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NWS obs KDFW Dallas: ok=False at 2026-12-25T22:50:56.704769+00:00 https://api.weather.gov/stations/KDFW/observations/latest URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NWS forecast Houston: ok=False at 2026-12-25T22:50:56.737135+00:00 https://api.weather.gov/points/29.7604,-95.3698 URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NWS obs KIAH Houston: ok=False at 2026-12-25T22:50:56.769597+00:00 https://api.weather.gov/stations/KIAH/observations/latest URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NWS forecast San Francisco: ok=False at 2026-12-25T22:50:56.802384+00:00 https://api.weather.gov/points/37.7749,-122.4194 URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NWS obs KSFO San Francisco: ok=False at 2026-12-25T22:50:56.835924+00:00 https://api.weather.gov/stations/KSFO/observations/latest URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>

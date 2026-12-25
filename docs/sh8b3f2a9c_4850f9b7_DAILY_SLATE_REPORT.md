# DAILY SLATE REPORT — 2026-12-25

_Generated 2026-12-25T22:50:56.950169+00:00. Market observations at epoch seconds 1798239056 (Kalshi demo public poll). Prices in USD._

## ESPN schedule / games (official-scoreboard adapter; source per game)

| League | Date | Start UTC | Game | Status | Venue | Source |
|---|---|---|---|---|---|---|
| NBA | 2026-12-26 | 2026-12-26 | SA @ NY | None | None |  |
| NFL | 2026-12-27 | 2026-12-27 | GB @ CHI | None | None |  |

## Kalshi full-game / event markets (demo public poll)

| Ticker | Title | Status | Yes bid $ | Yes ask $ | Last $ | Vol 24h | Obs epoch s |
|---|---|---|---|---|---|---|---|
| — | no markets collected (egress/secrets; Actions collects live) |  |  |  |  |  | 1798239056 |

## Kalshi player-prop-like markets (keyword filter — discovery, not exhaustive)

| Ticker | Title | Yes bid $ | Yes ask $ | Last $ | Obs epoch s |
|---|---|---|---|---|---|
| — | none matched keyword filter this poll |  |  |  | 1798239056 |

## Audited player-prop simulations (Normal vs empirical last-10)

| Player | Prop | Line | P(over) Normal | P(over) last-10 | Cleared 9/10? | Synthetic fixture? |
|---|---|---|---|---|---|---|
| Synthetic Guard A (NY) | points | 24.5 | 0.684 | 1.0 | True | True |
| Synthetic Forward B (SA) | points | 28.5 | 0.531 | 0.6 | False | True |
| Synthetic QB C (CHI) | passing_yards | 225.5 | 0.6425 | 0.9 | True | True |

## Official team-stat re-cut (traditional / opponent / advanced)

| Team | GP | PF/game | PA/game | Base diff | Pace | OffRtg | DefRtg | Rating diff | diff_recut (model input) |
|---|---|---|---|---|---|---|---|---|---|
| — | stats pages unreachable this run (403s logged below); estimator B falls back to results pf/pa |  |  |  |  |  |  |  |  |

## Standings snapshot (ESPN standings adapter)

### NBA
| Team | W | L | Win% |
|---|---|---|---|
| — | no records parsed this run (see log) |  |  |
### NFL
| Team | W | L | Win% |
|---|---|---|---|
| — | no records parsed this run (see log) |  |  |

## Collection log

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

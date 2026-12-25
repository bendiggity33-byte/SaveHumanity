# DAILY SLATE REPORT — 2026-12-25

_Generated 2026-12-25T21:27:48.170803+00:00. Market observations at epoch seconds 1798234068 (Kalshi demo public poll). Prices in USD._

## ESPN schedule / games (official-scoreboard adapter; source per game)

| League | Date | Start UTC | Game | Status | Venue | Source |
|---|---|---|---|---|---|---|
| NBA | 2026-12-26 | 2026-12-26 | SA @ NY | None | None |  |
| NFL | 2026-12-27 | 2026-12-27 | GB @ CHI | None | None |  |

## Kalshi full-game / event markets (demo public poll)

| Ticker | Title | Status | Yes bid $ | Yes ask $ | Last $ | Vol 24h | Obs epoch s |
|---|---|---|---|---|---|---|---|
| — | no markets collected (egress/secrets; Actions collects live) |  |  |  |  |  | 1798234068 |

## Kalshi player-prop-like markets (keyword filter — discovery, not exhaustive)

| Ticker | Title | Yes bid $ | Yes ask $ | Last $ | Obs epoch s |
|---|---|---|---|---|---|
| — | none matched keyword filter this poll |  |  |  | 1798234068 |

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

## Collection log

- results history file (0 rows): ok=True at 2026-12-25T21:26:42.540876+00:00 /home/user/SaveHumanity/data/sh8b3f2a9c_edecd174_results_history.jsonl
- ESPN NBA scoreboard: ok=False at 2026-12-25T21:26:42.540902+00:00 https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- ESPN NFL scoreboard: ok=False at 2026-12-25T21:26:42.584832+00:00 https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- ESPN NCAAF scoreboard: ok=False at 2026-12-25T21:26:42.623156+00:00 https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- ESPN NCAAM scoreboard: ok=False at 2026-12-25T21:26:42.654425+00:00 https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- ESPN NCAAW scoreboard: ok=False at 2026-12-25T21:26:42.695120+00:00 https://site.api.espn.com/apis/site/v2/sports/basketball/womens-college-basketball/scoreboard URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXAAPL: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXAAPL KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXBTC: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXBTC KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXCBB: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXCBB KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXCFB: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXCFB KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXCONGRESS: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXCONGRESS KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXDOGE15M: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXDOGE15M KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXENT: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXENT KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXFED: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXFED KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXHIGH: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXHIGH KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXHIGHNY: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXHIGHNY KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXINX: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXINX KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXMENTION: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXMENTION KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXNBA: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNBA KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXNBAGAME: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNBAGAME KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXNCAA: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNCAA KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXNFL: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNFL KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXNFLGAME: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNFLGAME KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXPRES: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXPRES KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXRAIN: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXRAIN KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXWBB: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXWBB KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- Kalshi poll KXWTI: ok=False at 2026-12-25T21:26:42.732395+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXWTI KalshiError: Kalshi 0: URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NBA injury PDFs: ok=False at 2026-12-25T21:27:47.851391+00:00 https://official.nba.com/nba-injury-report/ URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NBA stats traditional page: ok=False at 2026-12-25T21:27:47.941038+00:00 https://stats.nba.com/stats/leagueteamstats?LeagueID=00&Season=2026-27&SeasonType=Regular%20Season&PerMode=Totals&MeasureType=Base URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NBA stats opponent page: ok=False at 2026-12-25T21:27:47.986574+00:00 https://stats.nba.com/stats/leagueteamstats?LeagueID=00&Season=2026-27&SeasonType=Regular%20Season&PerMode=Totals&MeasureType=Opponent URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NBA stats advanced page: ok=False at 2026-12-25T21:27:48.025705+00:00 https://stats.nba.com/stats/leagueteamstats?LeagueID=00&Season=2026-27&SeasonType=Regular%20Season&PerMode=Totals&MeasureType=Advanced URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>
- NWS forecast Chicago: ok=False at 2026-12-25T21:27:48.055106+00:00 https://api.weather.gov/points/41.8781,-87.6298 URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>

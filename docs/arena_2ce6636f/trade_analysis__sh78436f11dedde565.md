# Trade Analysis & Strategy Research — isolated evidence

Date: `2026-12-26`; generated `2026-12-26T22:49:36Z`. Session: `arena/2ce6636f-savehumanity`.

> DEMO ONLY. Projections, canonical historical records and session fills are separate. No real-money trading.

## Executive evidence

- Canonical local records: **10**; locally closed: **1**; recorded P&L: **$-1.25** (not independently reconciled).
- Session order attempts: **0**; session verified fills: **0**.
- Snapshot markets: **9,552**; compact dashboard displays **60** selected rows. Browser capture: `['2026-12-26T21:22:17Z', '2026-12-26T22:23:47Z']`.
- Canonical DB SHA-256: `586cd7a53d8d644aa9ad6da33f5cf15dd5ac6526d27cf7c8e875821e531908f4` (read-only).

## Isolated strategy

`SH-2CE6636F-FULLGAME-DUAL-v1`: NBA full-game only; 10 gates, trade at ≥75% (8/10 minimum), hard PROVENANCE and RISK, edge/EV ≥$0.03, disagreement ≤0.15, spread ≤$0.06, OI ≥50, max 1 unit/trade and 20 units/day, event exposure ≤20%, 1 unit = 1% bankroll. 7% fee and NBA SD=12 are assumptions, not verified constants.

A uses official traditional/opponent points; B uses official advanced pace/offense/defense Monte Carlo. Disagreement is the headline confidence; equal blend underneath. HCA is unavailable below 30 verified official final samples. NFL/NCAA and other categories remain observational until independently verified.

## Canonical historical trade records

| Ticker | Local status | Contracts × entry | Units | Gates | Recorded P&L | Recorded ROI | Fill verification |
|---|---|---:|---:|---:|---:|---:|---|
| `KXNBAGAME-26DEC25PHILAL-LAL` | closed | 125 × $0.02 | 0.25 | 9/10 | $-1.25 | -50.0% | not_checked_in_this_session |
| `KXNBAGAME-26DEC25OKCMIN-OKC` | resting | 6 × $0.39 | 0.25 | 9/10 | — | — | not_checked_in_this_session |
| `KXNBAGAME-26DEC26PHXDAL-PHX` | resting | 6 × $0.36 | 0.25 | 8/10 | — | — | not_checked_in_this_session |
| `KXNBAGAME-26DEC26MEMLAC-LAC` | resting | 10 × $0.25 | 0.25 | 9/10 | — | — | not_checked_in_this_session |
| `KXNBAGAME-26DEC26CHAATL-CHA` | resting | 6 × $0.37 | 0.25 | 9/10 | — | — | not_checked_in_this_session |
| `KXNBAGAME-26DEC27PHILAC-LAC` | resting | 8 × $0.29 | 0.25 | 9/10 | — | — | not_checked_in_this_session |
| `KXNBAGAME-26DEC27CHAMIA-CHA` | resting | 7 × $0.35 | 0.25 | 9/10 | — | — | not_checked_in_this_session |
| `KXNBAGAME-26DEC27MILORL-MIL` | resting | 9 × $0.27 | 0.25 | 8/10 | — | — | not_checked_in_this_session |
| `KXNBAGAME-26DEC27OKCHOU-OKC` | resting | 8 × $0.29 | 0.25 | 8/10 | — | — | not_checked_in_this_session |
| `KXNBAGAME-26DEC28CLEBOS-CLE` | resting | 11 × $0.21 | 0.25 | 9/10 | — | — | not_checked_in_this_session |

## ROI by event type

| Event type | Local closed | Recorded P&L | Independently verified fills |
|---|---:|---:|---:|
| NBA | 1 | $-1.25 | 0 (not checked in session) |

## Full-game illustration (not executable)

- Phoenix Suns at Dallas Mavericks: home-side A=56.6%, B=55.2%, disagreement=1.4%, equal blend=55.9%. browser-transcribed official stats; no HCA applied; illustrative only.

## Player screen / daily parlay

`9 of last 10` means ≥9 of 10, inclusive `≥` for plus-point markets. These are browser-transcribed official NBA observations, not executable bets or calibrated probabilities. No measured ρ means no joint parlay probability; naive product is not a claim.

| Player | Line | Hits / 10 | Official logs |
|---|---:|---:|---|
| Devin Booker | 20+ | 9/10 | [NBA](https://www.nba.com/stats/player/1626164/boxscores-traditional?Season=2026-27) |
| Pascal Siakam | 15+ | 9/10 | [NBA](https://www.nba.com/stats/player/1627783/boxscores-traditional?Season=2026-27) |
| Keyonte George | 10+ | 9/10 | [NBA](https://www.nba.com/stats/player/1641718/boxscores-traditional?Season=2026-27) |
| Naz Reid | 30+ | 0/10 | [NBA](https://www.nba.com/stats/player/1629675/boxscores-traditional?Season=2026-27) |
| Grant Williams | 5+ | 7/10 | [NBA](https://www.nba.com/stats/player/1629684/boxscores-traditional?Season=2026-27) |
| Grant Williams | 15+ | 1/10 | [NBA](https://www.nba.com/stats/player/1629684/boxscores-traditional?Season=2026-27) |

## Price / time, news and weather

Dollar quotes and seconds to close are measured at capture; a zero-size boundary is not a tradable quote. Canonical moves are not causal evidence; links are context only. The NWS grid forecast is independent context, not Kalshi’s The Weather Company CLINYC settlement source.

## Isolated runtime

- Auth: `missing_secrets`; isolated public markets: 0; player attempts/with logs: 6/0; issue records: 64 (top: kalshi_markets=28, nba_player_career=6, nba_player_logs=6); ledger entries: 1.

## Limitations / next verification

- Sandbox shell TLS to public non-GitHub hosts failed; the browser fetch tool verified selected public official/demo URLs. GitHub Actions uses its own network and secrets.
- KALSHI_KEY_ID and KALSHI_PRIVATE_KEY are absent from this sandbox; private account authentication and fills were not independently reverified here.
- Canonical prior order IDs are local repository evidence only; an order acknowledgment is not a fill, and local P&L is not independently reconciled.
- GitHub connector is unsupported; gh CLI works. GitHub Projects v2 returned no projects; Issues #25/#104 are the coordination fallback.
- Canonical GitHub Actions run 51982389969: auth and cycle steps succeeded; artifact commit/push failed. This isolated workflow uploads artifacts without writing shared outputs.
- Root file_registry.json was already stale in the base checkout: the baseline test failed before this session changed files. The registry is owned/shared; this isolated scope does not overwrite it.

## Source links

- [NBA official games, 2026-12-26](https://www.nba.com/games?date=2026-12-26)
- [NBA official traditional 2026-27](https://www.nba.com/stats/teams/traditional?Season=2026-27)
- [NBA official opponent 2026-27](https://www.nba.com/stats/teams/opponent?Season=2026-27)
- [NBA official advanced 2026-27](https://www.nba.com/stats/teams/advanced?Season=2026-27)
- [NBA official injury report index](https://official.nba.com/nba-injury-report-2026-27-season/)
- [NFL official week 16 schedule](https://www.nfl.com/schedules/2026/reg16)
- [NFL official injuries](https://www.nfl.com/injuries/)
- [NCAA official football postseason scoreboard](https://www.ncaa.com/scoreboard/football/fbs/2026/P/all-conf)
- [NCAA official men's basketball D1 2026-12-26](https://www.ncaa.com/scoreboard/basketball-men/d1/2026/12/26/all-conf)
- [NCAA official women's basketball D1 2026-12-26](https://www.ncaa.com/scoreboard/basketball-women/d1/2026/12/26/all-conf)
- [NWS official API documentation](https://www.weather.gov/documentation/services-web-api)
- [Kalshi official demo environments and read/write routing](https://docs.kalshi.com/getting_started/api_environments)
- [Kalshi official authenticated requests and Ed25519](https://docs.kalshi.com/getting_started/quick_start_authenticated_requests)
- [Kalshi official V2 order lifecycle and idempotency](https://docs.kalshi.com/getting_started/quick_start_create_order)
- [Kalshi official WebSocket authentication and channels](https://docs.kalshi.com/getting_started/quick_start_websockets)
- [Kalshi official market data and cache lag](https://docs.kalshi.com/getting_started/quick_start_market_data)
- [Kalshi official fee schedule](https://kalshi.com/fee-schedule)
- [Kalshi demo NBA series fee metadata](https://external-api.demo.kalshi.co/trade-api/v2/series/KXNBAGAME)
- [NBA official full season schedule JSON](https://cdn.nba.com/static/json/staticData/scheduleLeagueV2_1.json)

Coordination: [claim #104](https://github.com/bendiggity33-byte/SaveHumanity/issues/104) · [board #25](https://github.com/bendiggity33-byte/SaveHumanity/issues/25).

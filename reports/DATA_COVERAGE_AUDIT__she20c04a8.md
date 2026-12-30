# Verified historical data coverage audit (2026-12-30, session arena/e20c04a8)

Measured read-only from the committed databases. Existence of a
resolved market is NOT usable prediction history: usable research
data needs two-sided quotes BEFORE the event, timestamps, and a
verified outcome. Nothing below was invented in this session; no
new external data was collected (sandbox egress to Kalshi demo and
ESPN failed SSL connect on 2026-12-30 — curl rc=35 — so collection
continues only via the scheduled GitHub workflows with secrets).

## Inventory (committed DBs)

| table | rows |
|---|---|
| signals | 351 |
| trades | 32 |
| settlements | 0 |
| markets | 104789 |
| games | 94 |
| market_resolutions | 4793 |
| simulations | 99 |
| validation_gates | 3510 |
| price_ticks | 85073 |
| price_moves | 4356 |
| team_stats | 956 |
| injuries | 20 |
| player_game_stats | 0 |
| weather_actuals | 0 |
| ledger | 4102 |
| finals (separate sqlite3) | 102 |

## Signals and games

- Signals by decision: [('BET', 23), ('REJECT', 328)]
- Signals by league: [('NBA', 319), ("NCAA Men's Basketball", 16), ('NFL', 16)]
- Games verified=1: 0 of 94 (all committed `games` rows are unverified; verified finals live in the ESPN finals DB: 99 usable/provenance-bearing of 102).
- Trades by status/source: [('closed', 'kalshi_demo', 5), ('executed', 'kalshi_demo', 17), ('resting', 'kalshi_demo', 10)]; settlements rows: 0 (no trade has reached status='settled' via the canonical settler yet).

## Market-data depth (from the authoritative dashboard)

| category | classification | market rows | settled markets | settled w/ pre-close tick | settled w/ usable quote |
|---|---|---|---|---|---|
| NBA | MARGINAL | 29666 | 665 | 75 | 32 |
| NFL | MARGINAL | 14053 | 635 | 30 | 22 |
| NCAA Football | INSUFFICIENT | 2059 | 565 | 14 | 10 |
| NCAA Men's Basketball | MARGINAL | 4896 | 622 | 48 | 3 |
| NCAA Women's Basketball | MARGINAL | 2512 | 634 | 48 | 0 |
| Weather | INSUFFICIENT | 1864 | 40 | 0 | 0 |
| Culture | NO_USABLE_INPUTS | 387 | 0 | 0 | 0 |
| Politics | NO_USABLE_INPUTS | 57 | 0 | 0 | 0 |
| Mentions | NO_USABLE_INPUTS | 45 | 0 | 0 | 0 |
| Economics | INSUFFICIENT | 10311 | 868 | 1 | 1 |
| Crypto | INSUFFICIENT | 8270 | 137 | 0 | 0 |
| Finance | NO_USABLE_INPUTS | 6018 | 0 | 0 | 0 |
| Commodities | NO_USABLE_INPUTS | 1774 | 0 | 0 | 0 |
| Companies | NO_USABLE_INPUTS | 0 | 0 | 0 | 0 |
| Esports | INSUFFICIENT | 4045 | 89 | 0 | 0 |
| NHL | INSUFFICIENT | 4147 | 35 | 0 | 0 |
| Soccer | NO_USABLE_INPUTS | 2479 | 0 | 0 | 0 |
| Other | INSUFFICIENT | 7799 | 494 | 6 | 6 |

## Gaps that block stronger claims

- **Signals exist for only 3 leagues** (NBA, NFL, NCAA men's basketball).
  NHL/soccer/tennis/MLB/weather/culture/elections/mentions markets are
  ingested as quotes but have no emitted signals and no verified outcomes
  joined to predictions — coverage of quotes is not coverage of research data.
- **Zero verified finals in `games`**; simulations score against the
  separate ESPN finals DB only where game_ids join (dashboard: most
  simulations have no joined final). Out-of-sample probability claims
  remain exploratory until joins are verified.
- **Player props:** `player_game_stats` is empty — no prop validation
  (minutes/injuries/usage/pace) is possible from committed data yet.
- **Weather:** `weather_actuals` empty; weather settlement lane has no
  verified actuals committed.
- **Historical two-sided ticks** exist (`price_ticks`) but pre-close
  coverage per settled market is thin outside NBA/NFL (see table).
- **Simulation history:** pre-2026-12-30 rows lack seed/batch columns
  (persisted only from this session's schema forward); margin
  distributions were never stored historically.


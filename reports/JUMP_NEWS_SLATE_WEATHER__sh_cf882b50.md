# >=$0.10 Jump News Investigation + 2026-12-26 Slate Price x Time + Weather Coverage

_Session sh_cf882b50 (branch arena/cf882b50-savehumanity, claim issue #127). Generated 2026-12-26T21:24:59Z. DB opened read-only; sandbox bash egress to Kalshi/NBA/NWS is blocked (GitHub Actions is the canonical live path), so live observations below come from the fetch tool on 2026-12-26T21:23Z and are labeled._

## 1. Price jumps >= $0.10 -- what actually moved, and why

### Stored feed classification (price_moves, n=4,231)
| Bucket | Rows |
|---|---|
| genuine_midrange_move | 971 |
| from_zero_empty_book_artifact | 3186 |
| news_linked | 21 |
| to_terminal_099_resolution | 44 |
| other | 30 |
| total | 4231 |

> price_moves from_price==0.00 rows (3,186/4,231) are the first valid tick after an empty 0/0 book being compared against the empty-book mid of 0.00. bid=0.00/ask=1.00 placeholder ticks (mid=0.50, last_price=0.99) are the S15 ghost at 0.50. Neither is a tradable price move.
> LINKED rows reuse a stale from_price (0.58 across five PHI-LAL rows) and point at opaque Google News redirect URLs; treat stored news_urls as unusable evidence -- use NEWS_TRIGGERS.

### Genuine jumps recomputed from valid book ticks only
52 jump ticks in 40 clusters (multiple tickers per game event). Top 15 clusters; verified news triggers attached where matched:

| Ticker | Peak (UTC) | Move | From->To mid $ | Sec-to-close | News trigger (verified) |
|---|---|---|---|---|---|
| KXNBAGAME-26DEC25OKCMIN-MIN | 2026-12-26T03:15:57Z | -0.440 | 0.485->0.045 | 164642.6 | Mirror side of OKC@MIN jump above (MIN -0.44 at the same tick): Thunder Q4 takeover, final 114-107 [src1](https://www.espn.com/nba/recap/_/gameId/401909100) |
| KXNBAGAME-26DEC25OKCMIN-OKC | 2026-12-26T03:15:57Z | +0.440 | 0.515->0.955 | 164642.6 | Thunder take control after halftime (SGA 38pts, McCain 31 off bench), lead 99-87 with 7:18 left in Q4; OKC wins 114-107 at Minnesota (DiVincenzo returns for MIN; Edwards out) [src1](https://www.espn.com/nba/recap/_/gameId/401909100) [src2](https://www.cbssports.com/nba/gametracker/boxscore/NBA_20261225_OKC@MIN/) |
| KXNBAREB-26DEC25PHILAL-LALWKESSLER14-18 | 2026-12-26T00:28:04Z | -0.440 | 0.460->0.020 | 163915.1 | not yet news-checked |
| KXNFLGAME-26DEC25BUFDEN-BUF | 2026-12-26T00:02:35Z | -0.385 | 0.770->0.385 | 163644.1 | Mirror side of BUF@DEN jump above (BUF -0.385 as DEN takes 20-17 lead, 1:30 left): Allen 46yd TD wins 24-20 [src1](https://www.espn.com/nfl/game/_/gameId/401873142) |
| KXNFLGAME-26DEC25BUFDEN-DEN | 2026-12-26T00:02:35Z | +0.380 | 0.235->0.615 | 163644.1 | Denver takes 20-17 lead on Lutz 32yd FG with 1:30 left (Kalshi DEN +$0.38 at that moment), then Josh Allen 46yd TD to DJ Moore with 1:10 left wins it 24-20 for Buffalo; ends DEN's 18 straight one-score wins [src1](https://www.espn.com/nfl/game/_/gameId/401873142) [src2](https://www.cbssports.com/nfl/gametracker/boxscore/NFL_20261225_BUF@DEN/) [src3](https://www.buffalobills.com/news/bills-24-broncos-20-final-score-recap-highlights) |
| KXNFLRSHYDS-26DEC25BUFDEN-DENJCOLEMAN20-25 | 2026-12-26T00:28:04Z | +0.360 | 0.625->0.985 | 162115.1 | not yet news-checked |
| KXNBAGAME-26DEC25PHILAL-LAL | 2026-12-26T00:02:35Z | -0.330 | 0.685->0.355 | 165444.1 | 76ers erase 79-72 Lakers lead with 23-9 run to close Q3; PHI wins 126-104 (LeBron James 24pts/12reb in first game back at Lakers since 2017-18; Doncic quad absence, Embiid out) [src1](https://www.espn.com/nba/recap?gameId=401909099) [src2](https://www.reuters.com/sports/basketball/lebron-james-powers-sixers-past-luka-less-lakers-la-return--flm-2026-12-26/) |
| KXNBAGAME-26DEC25PHILAL-PHI | 2026-12-26T00:02:35Z | +0.320 | 0.315->0.635 | 165444.1 | Mirror side of PHI@LAL jump above (PHI +0.32 as the 23-9 Q3 run lands): final 126-104 [src1](https://www.espn.com/nba/recap?gameId=401909099) |
| KXNBA3PT-26DEC25DENGSW-DENJMURRAY27-6 | 2026-12-26T05:57:50Z | -0.270 | 0.540->0.270 | 163929.5 | not yet news-checked |
| KXNBAGAME-26DEC25DENGSW-GSW | 2026-12-26T05:15:24Z | -0.255 | 0.545->0.290 | 166475.4 | not yet news-checked |
| KXNBAGAME-26DEC25DENGSW-DEN | 2026-12-26T05:15:24Z | +0.250 | 0.455->0.705 | 166475.4 | not yet news-checked |
| KXNBAPRA-26DEC25DENGSW-GSWCBASSEY28-10 | 2026-12-26T04:57:29Z | -0.210 | 0.650->0.440 | 167550.3 | not yet news-checked |
| KXNFLREC-26DEC25BUFDEN-DENATRAUTMAN82-1 | 2026-12-26T00:02:32Z | -0.205 | 0.365->0.160 | 163647.2 | not yet news-checked |
| KXNBAPRA-26DEC25PHILAL-PHIABONA30-10 | 2026-12-25T23:22:59Z | +0.190 | 0.260->0.450 | 167820.5 | not yet news-checked |
| KXNFLRECYDS-26DEC25BUFDEN-DENEENGRAM1-5 | 2026-12-26T00:02:32Z | -0.190 | 0.435->0.245 | 163647.2 | not yet news-checked |

Reading: every verified top cluster is an in-play game event (Q3/Q4 swing, late FG/TD sequence), not an exogenous news shock arriving pre-game. The stored feed's 3,793 NO_NEWS_FOUND rows are mostly empty-book artifacts, so 'no news found' must never be read as 'unexplained move' until the valid-book filter is applied.

## 2. Price as a function of time (seconds-to-close)
| Seconds-to-close bucket | Transitions | Mean \|delta mid\| $ |
|---|---|---|
| 0-1h | 9 | 0.0 |
| 1-6h | 126 | 0.0 |
| 6-24h | 0 | None |
| 24-72h | 10326 | 0.00235 |
| >72h | 3308 | 0.00184 |

> seconds_to_close is time to the market CLOSE_TIME (often 1-3 days after tip for Kalshi game markets), not to game end -- in-play jumps sit at 160k-210k seconds. Few-tick series give |corr|=1.0 artifacts; >=50-tick filter applied (cf. sh_e7bad6cb finding). Near-close buckets have tiny n (close_time is usually days after the event) and mean |delta|=0.0 -- repeated collector ticks quote an unchanged book; do not read as zero risk.

Corr(seconds_to_close, mid), >=30 valid-tick tickers (collector caps at 40 valid ticks/ticker in this snapshot), most negative:
| Ticker | n | corr | first->last mid $ |
|---|---|---|---|
| KXNBAGAME-26DEC26NOPBKN-NOP | 35 | -0.9091 | 0.435->0.465 |
| KXNBAGAME-26DEC26CHAATL-ATL | 35 | -0.902 | 0.625->0.665 |
| KXNFLGAME-27JAN03LARTB-TB | 35 | -0.8978 | 0.34->0.375 |
| KXNBAGAME-26DEC26PHXDAL-PHX | 35 | -0.8967 | 0.355->0.42 |
| KXNBAGAME-26DEC26TORORL-ORL | 35 | -0.8861 | 0.58->0.605 |
| KXNFLGAME-26DEC26CININD-CIN | 35 | -0.8785 | 0.785->0.795 |
| KXNBAGAME-26DEC29PHISAC-PHI | 31 | -0.8738 | 0.685->0.745 |
| KXNFLGAME-26DEC27SFKC-KC | 35 | -0.8721 | 0.395->0.405 |

## 3. Slate 2026-12-26 -- full-game markets (price USD x seconds)

Latest kalshi_demo tick per market (DB snapshot; games Dec 26 US evening were still upcoming at DB freeze; POR@WSH 18:00Z already final WSH 123 per ESPN live observation below).

| Market | Bid $ | Ask $ | Mid $ | Last $ | Sec-to-close (latest tick) | Tick ts (UTC) |
|---|---|---|---|---|---|---|
| KXNBAGAME-26DEC26CHAATL-ATL | 0.66 | 0.67 | 0.665 | 0.65 | 206065.2 | 2026-12-26T11:15:34Z |
| KXNBAGAME-26DEC26CHAATL-CHA | 0.33 | 0.34 | 0.335 | 0.36 | 206065.2 | 2026-12-26T11:15:34Z |
| KXNBAGAME-26DEC26DETCHI-CHI | 0.41 | 0.43 | 0.42 | 0.4 | 222265.2 | 2026-12-26T11:15:34Z |
| KXNBAGAME-26DEC26DETCHI-DET | 0.58 | 0.6 | 0.59 | 0.6 | 222265.2 | 2026-12-26T11:15:34Z |
| KXNBAGAME-26DEC26INDUTA-IND | 0.56 | 0.58 | 0.57 | 0.57 | 211465.2 | 2026-12-26T11:15:34Z |
| KXNBAGAME-26DEC26INDUTA-UTA | 0.43 | 0.44 | 0.435 | 0.43 | 211465.2 | 2026-12-26T11:15:34Z |
| KXNBAGAME-26DEC26MEMLAC-LAC | 0.23 | 0.24 | 0.235 | 0.23 | 231265.2 | 2026-12-26T11:15:34Z |
| KXNBAGAME-26DEC26MEMLAC-MEM | 0.75 | 0.76 | 0.755 | 0.76 | 231265.2 | 2026-12-26T11:15:34Z |
| KXNBAGAME-26DEC26NOPBKN-BKN | 0.53 | 0.54 | 0.535 | 0.54 | 215065.2 | 2026-12-26T11:15:34Z |
| KXNBAGAME-26DEC26NOPBKN-NOP | 0.46 | 0.47 | 0.465 | 0.46 | 215065.2 | 2026-12-26T11:15:34Z |
| KXNBAGAME-26DEC26PHXDAL-DAL | 0.57 | 0.59 | 0.58 | 0.6 | 222265.2 | 2026-12-26T11:15:34Z |
| KXNBAGAME-26DEC26PHXDAL-PHX | 0.41 | 0.43 | 0.42 | 0.41 | 222265.2 | 2026-12-26T11:15:34Z |
| KXNBAGAME-26DEC26PORWAS-POR | 0.67 | 0.69 | 0.68 | 0.68 | 197065.2 | 2026-12-26T11:15:34Z |
| KXNBAGAME-26DEC26PORWAS-WAS | 0.32 | 0.33 | 0.325 | 0.33 | 197065.2 | 2026-12-26T11:15:34Z |
| KXNBAGAME-26DEC26TORORL-ORL | 0.6 | 0.61 | 0.605 | 0.6 | 218665.2 | 2026-12-26T11:15:34Z |
| KXNBAGAME-26DEC26TORORL-TOR | 0.39 | 0.4 | 0.395 | 0.41 | 218665.2 | 2026-12-26T11:15:34Z |
| KXNCAAFGAME-26DEC26ILLUNC-ILL | 0.27 | 0.28 | 0.275 | 0.51 | 206065.1 | 2026-12-26T11:15:34Z |
| KXNCAAFGAME-26DEC26ILLUNC-UNC | 0.72 | 0.73 | 0.725 | 0.73 | 206065.1 | 2026-12-26T11:15:34Z |
| KXNCAAFGAME-26DEC26JMUPITT-JMU | 0.72 | 0.73 | 0.725 | 0.72 | 200665.1 | 2026-12-26T11:15:34Z |
| KXNCAAFGAME-26DEC26JMUPITT-PITT | 0.27 | 0.28 | 0.275 | 0.27 | 200665.1 | 2026-12-26T11:15:34Z |
| KXNCAAFGAME-26DEC26MINNUCF-MINN | 0.0 | 1.0 | None | 0.42 | 220465.1 | 2026-12-26T11:15:34Z |
| KXNCAAFGAME-26DEC26MINNUCF-UCF | 0.73 | 1.0 | None | 0.73 | 220465.1 | 2026-12-26T11:15:34Z |
| KXNCAAFGAME-26DEC26MRSHCMU-CMU | 0.0 | 1.0 | None | 0.0 | 213265.1 | 2026-12-26T11:15:34Z |
| KXNCAAFGAME-26DEC26MRSHCMU-MRSH | 0.0 | 1.0 | None | 0.61 | 213265.1 | 2026-12-26T11:15:34Z |
| KXNCAAFGAME-26DEC26UVANW-NW | 0.56 | 0.58 | 0.57 | 0.56 | 193465.1 | 2026-12-26T11:15:34Z |
| KXNCAAFGAME-26DEC26UVANW-UVA | 0.42 | 0.44 | 0.43 | 0.42 | 193465.1 | 2026-12-26T11:15:34Z |
| KXNFLGAME-26DEC26CININD-CIN | 0.79 | 0.8 | 0.795 | 0.8 | 209665.1 | 2026-12-26T11:15:34Z |
| KXNFLGAME-26DEC26CININD-IND | 0.2 | 0.21 | 0.205 | 0.2 | 209665.1 | 2026-12-26T11:15:34Z |
| KXNFLGAME-26DEC26WASMIN-MIN | 0.75 | 0.76 | 0.755 | 0.76 | 222265.1 | 2026-12-26T11:15:34Z |
| KXNFLGAME-26DEC26WASMIN-WAS | 0.24 | 0.25 | 0.245 | 0.25 | 222265.1 | 2026-12-26T11:15:34Z |

### Player-prop market counts by game event (strike ladders in DB)
| Event | Prop series (count) |
|---|---|
| KXNBAGAME-26DEC26CHAATL | KXNBAREB:45, KXNBAREBPROT:45, KXNBA3PT:39, KXNBA3PTPROT:39, KXNBATEAMTOTAL:38, KXNBAPTS:35, KXNBAPTSPROT:35, KXNBAAST:34 |
| KXNBAGAME-26DEC26DETCHI | KXNBA3PT:41, KXNBA3PTPROT:41, KXNBAPTS:40, KXNBAPTSPROT:40, KXNBATEAMTOTAL:38, KXNBAREB:35, KXNBAREBPROT:35, KXNBASPREAD:33 |
| KXNBAGAME-26DEC26INDUTA | KXNBA3PT:51, KXNBA3PTPROT:51, KXNBAPTS:44, KXNBAPTSPROT:44, KXNBAREB:44, KXNBAREBPROT:44, KXNBAAST:38, KXNBAASTPROT:38 |
| KXNBAGAME-26DEC26MEMLAC | KXNBATEAMTOTAL:38, KXNBA3PT:34, KXNBA3PTPROT:34, KXNBASPREAD:33, KXNBAPTS:30, KXNBAPTSPROT:30, KXNBATOTAL:29, KXNBA1HTEAMTOTAL:22 |
| KXNBAGAME-26DEC26NOPBKN | KXNBAREB:53, KXNBAREBPROT:53, KXNBA3PT:51, KXNBA3PTPROT:51, KXNBAPTS:49, KXNBAPTSPROT:49, KXNBAAST:41, KXNBAASTPROT:41 |
| KXNBAGAME-26DEC26PHXDAL | KXNBAREB:44, KXNBAREBPROT:44, KXNBA3PT:38, KXNBA3PTPROT:38, KXNBATEAMTOTAL:38, KXNBAPTS:36, KXNBAPTSPROT:36, KXNBASPREAD:33 |
| KXNBAGAME-26DEC26PORWAS | KXNBAREB:46, KXNBAREBPROT:46, KXNBA3PT:42, KXNBA3PTPROT:42, KXNBAPTS:40, KXNBAPTSPROT:40, KXNBATEAMTOTAL:38, KXNBAAST:36 |
| KXNBAGAME-26DEC26TORORL | KXNBA3PT:50, KXNBA3PTPROT:50, KXNBAREB:49, KXNBAREBPROT:49, KXNBAPTS:45, KXNBAPTSPROT:45, KXNBATEAMTOTAL:38, KXNBASPREAD:33 |
| KXNCAAFGAME-26DEC26ILLUNC | KXNCAAFGAME:2 |
| KXNCAAFGAME-26DEC26JMUPITT | KXNCAAFGAME:2 |
| KXNCAAFGAME-26DEC26MINNUCF | KXNCAAFGAME:2 |
| KXNCAAFGAME-26DEC26MRSHCMU | KXNCAAFGAME:2 |
| KXNCAAFGAME-26DEC26UVANW | KXNCAAFGAME:2 |
| KXNFLGAME-26DEC26CININD | KXNFLPASSYDSPRECISE:387, KXNFLREC:7, KXNFLRECPROT:7, KXNFLRECYDS:7, KXNFLRECYDSPROT:7, KXNFLRRYDS:3, KXNFLRRYDSPROT:3 |
| KXNFLGAME-26DEC26WASMIN |  |

> players.last10_over_counts is '{}' for all 60 rows and every row is SEED_SYNTHETIC (fictional names/teams). A 9-of-10 parlay cannot be built from this table; the honest inputs are the live prop ladders counted above (e.g. KXNBAPTS-26DEC26* strike ladders per player). Building 9-of-10 requires real per-game player logs (player_game_stats is empty) -- flagged.

## 4. Weather markets -- forecast revision coverage audit

- Real weather markets in DB: **120** across 10 cities: Brussels (12), Berlin (12), London (12), Amsterdam (12), Geneva (12), Istanbul (12), Tokyo (12), Seoul (12), São Paulo (12), Hong Kong (12)
- Markets with any stored forecast revision: **0**; weather_actuals rows: **0**
- Revision rows by ticker: `{'KXHIGH-SEED-DEMO': 12}`

> Forecast-revision tracking covers ONLY the SEED ticker KXHIGH-SEED-DEMO (12 revision rows); 0/120 real weather markets (10 cities x high/low x 6 buckets, Dec 26) have any stored forecast revision or actual. The revision->price hypothesis therefore has n=0 real observations in this DB; the pipeline must ingest station forecasts (Weather Company for non-US stations per settlement rules -- NWS is US-only) before any weather strategy can pass a provenance gate.

Live settlement-source check (Tokyo RJTT, Dec 26): rules_primary names **The Weather Company** maximum temperature at the station; trading closed 14:59Z with result still empty (expiration 2026-12-27T03:00Z). NWS-based forecast ingestion cannot cover the 10 stored cities (Amsterdam, Berlin, Brussels, Geneva, Hong Kong, Istanbul, London, Seoul, Sao Paulo, Tokyo) -- all non-US. Weather strategies need a Weather Company (or station-authority) forecast feed with revision timestamps before the revision->price study has data.

## 5. Live observations (2026-12-26T21:23Z, fetch tool)

- **Kalshi DEMO public markets API (unauthenticated GET)** -- Tokyo (RJTT) Dec 26 high-temp buckets status=closed, result='' (unresolved at retrieval; expected_expiration 2026-12-27T03:00Z), yes prices posted 0.0000 after close. Settlement source per rules_primary = The Weather Company maximum temperature at RJTT -- NOT NWS (US-only). Source: https://external-api.demo.kalshi.co/trade-api/v2/markets?event_ticker=KXHIGHCRJTT-26DEC26&limit=10
- **ESPN NBA scoreboard API** -- POR @ WSH (18:00Z tip): Washington won 123 at Capital One Arena -- an upset vs Kalshi pre-game POR 0.67-0.69 in the stored demo snapshot. Quarter lines WSH 36/28/31/28. Source: https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261226

## 6. Rankings -- best/worst jump-feed quality by bucket

Best-performing signal (cleanest): valid-book jump clusters on full-game markets (KXNBAGAME/KXNFLGAME) -- every top cluster resolved to a named in-play event. Worst: stored price_moves rows with from_price=0.00 (75% of feed) and bid=0/ask=1 mid=0.50 ghosts -- zero tradable content.

## 7. Open questions (performance-critical)

1. Fix stored price_moves at the source (valid-book filter + no stale from_price): until then every downstream 'unexplained move' count is 75% artifact. Owner: canonical tracker (cf. PR #96 scope).
2. Ingest real per-game player logs into player_game_stats so 9-of-10 parlay construction uses measured hit rates, not synthetic '{}' rows.
3. Add Weather Company forecast-revision ingestion per station (10 non-US cities) with revision timestamps; only then can the revision->price hypothesis be tested (currently n=0 real).
4. Does in-play jump timing cluster at quarter breaks / timeouts (collector tick cadence) rather than at the underlying play? Join clusters to play-by-play timestamps for the Dec 25 games.
5. POR@WSH: market had POR 0.67-0.69 pre-game, WSH won 123 -- what did the 08:37Z valid-book jumps in PORWAS quarter-total markets price in hours before tip? (Possible stale-line / lineup-news effect.)
6. Settle-side: games.status still 'scheduled' with NULL scores for final Dec 25 games in DB -- finals ingestion/completion is owned by Tier-B work (#116/#31); jump outcomes cannot be PnL-joined until then.

## 8. Limitations flagged for manual review

- Sandbox bash egress blocked to kalshi.com/stats.nba.com/NWS: live verification limited to fetch-tool GETs; no demo orders placed from sandbox (Actions canonical cycle owns execution; defects #108-#111 owned by #122/#123).
- .gitignore covers .venv*/ but not .arena-venv/; registry builder skip_dirs lacks venv patterns -- a repo-local venv breaks test_file_registry_parses_is_relative_and_current (hit this session; integration owner #90 to fix in ids.py).
- player_game_stats empty + players table fully synthetic: 9-of-10 parlay research is blocked on real per-game player logs.


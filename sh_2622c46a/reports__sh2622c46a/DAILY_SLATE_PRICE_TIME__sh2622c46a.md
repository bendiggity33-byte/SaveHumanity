# DAILY SLATE — PROPS & FULL-GAME MARKETS 2026-12-28 — sh2622c46a

- Session: `sh2622c46a` (claim #213, branch `arena/2622c46a-savehumanity`) | Generated (UTC): 2026-12-28T00:41:47.240001+00:00 | Today (user tz): 2026-12-28
- Source DB (read-only): `data/savehumanity.db` sha256 `6e8c9d49f3d083dcdaa3e026…` | Ledger verify: `{'ok': True, 'entries': 656, 'first_bad_seq': None, 'reason': ''}`
- Kalshi: DEMO only. Live probe present: False (sandbox egress blocked; see Limitations)
- Labels: SEED = synthetic fixture (never performance) · DEMO = Kalshi demo account · PROBE = Actions-fetched live snapshot


## Coverage matrix (DB snapshot)

| Category (Kalshi demo snapshot) | Markets | Quoted (ask>0) | Zero-quote |
| --- | --- | --- | --- |
| Other | 11420 | 4261 | 7159 |
| NBA | 11061 | 3070 | 7991 |
| NFL | 5215 | 558 | 4657 |
| Crypto | 781 | 0 | 781 |
| NCAA Men's Basketball | 638 | 116 | 522 |
| NCAA Women's Basketball | 475 | 9 | 466 |
| NCAA Football | 464 | 81 | 383 |
| Esports | 225 | 12 | 213 |
| Weather | 120 | 0 | 120 |
| NHL | 56 | 8 | 48 |
| Soccer | 46 | 0 | 46 |
| Baseball | 15 | 0 | 15 |
| Intl Basketball | 14 | 0 | 14 |
| Commodities | 3 | 0 | 3 |
| Intl Hockey | 2 | 0 | 2 |
| Politics | 1 | 0 | 1 |
| Perps/Futures | 1 | 1 | 0 |

Requested Kalshi categories NOT present as classified categories in snapshot (they appear inside 'Other'/series tickers and need series→category mapping): weather (present, 0 quoted), culture, elections, politics, tech & science, mentions, economics, commodities, finance, companies, perps, invest — see Limitations. Crypto present (255, 0 quoted in snapshot).

## Full-game markets for 2026-12-28 — requested leagues only (NBA/NFL/NCAAF/NCAA M&W); price USD + seconds
_Scope note: 2341 other Dec-28-dated tickers (AHL/KHL/soccer/baseball backups etc. in the demo snapshot) are excluded from this table; they remain in the DB `markets` table._

`seconds_to_close` below is computed at each row's `retrieved_at` from the stored `close_time`. Kalshi demo close_time frequently sits ~2 days after tip (settlement buffer) — treat as exchange close, not tip-off.

| Ticker | Title | Bid $ | Ask $ | Last $ | Close (exchange) | Sec to close @retrieval | Retrieved (UTC) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| KXNBAGAME-26DEC28CLEBOS-BOS | Boston wins | 0.82 | 0.83 | 0.83 | 2026-12-31T01:00:00Z | 260327 | 2026-12-28T00:41:12Z |
| KXNBAGAME-26DEC28CLEBOS-CLE | Cleveland wins | 0.17 | 0.19 | 0.18 | 2026-12-31T01:00:00Z | 260327 | 2026-12-28T00:41:12Z |
| KXNBAGAME-26DEC28GSWPHX-GSW | Golden State wins | 0.28 | 0.31 | 0.29 | 2026-12-31T02:00:00Z | 263927 | 2026-12-28T00:41:12Z |
| KXNBAGAME-26DEC28GSWPHX-PHX | Phoenix wins | 0.70 | 0.71 | 0.71 | 2026-12-31T02:00:00Z | 263927 | 2026-12-28T00:41:12Z |
| KXNBAGAME-26DEC28MINDEN-DEN | Denver wins | 0.57 | 0.59 | 0.60 | 2026-12-31T03:30:00Z | 269327 | 2026-12-28T00:41:12Z |
| KXNBAGAME-26DEC28MINDEN-MIN | Minnesota wins | 0.41 | 0.43 | 0.42 | 2026-12-31T03:30:00Z | 269327 | 2026-12-28T00:41:12Z |
| KXNBAGAME-26DEC28NOPTOR-NOP | New Orleans wins | 0.36 | 0.38 | 0.38 | 2026-12-31T00:30:00Z | 258527 | 2026-12-28T00:41:12Z |
| KXNBAGAME-26DEC28NOPTOR-TOR | Toronto wins | 0.63 | 0.64 | 0.64 | 2026-12-31T00:30:00Z | 258527 | 2026-12-28T00:41:12Z |
| KXNCAAFGAME-26DEC28ARMYVT-ARMY | Army wins | 0.59 | 0.60 | 0.59 | 2026-12-30T19:00:00Z | 238727 | 2026-12-28T00:41:12Z |
| KXNCAAFGAME-26DEC28ARMYVT-VT | Virginia Tech wins | 0.39 | 0.40 | 0.39 | 2026-12-30T19:00:00Z | 238727 | 2026-12-28T00:41:12Z |
| KXNCAAFGAME-26DEC28DUKEARIZ-ARIZ | Arizona wins | 0.75 | 0.76 | 0.75 | 2026-12-30T22:00:00Z | 249527 | 2026-12-28T00:41:12Z |
| KXNCAAFGAME-26DEC28DUKEARIZ-DUKE | Duke wins | 0.24 | 0.25 | 0.24 | 2026-12-30T22:00:00Z | 249527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28CAIRDREX-CAIR | Cairn wins | 0.00 | 1.00 | 0.00 | 2026-12-30T17:00:00Z | 231527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28CAIRDREX-DREX | Drexel wins | 0.00 | 0.00 | 0.00 | 2026-12-30T17:00:00Z | 231527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28CAMPMSST-CAMP | Campbell wins | 0.00 | 0.07 | 0.00 | 2026-12-31T00:30:00Z | 258527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28CAMPMSST-MSST | Mississippi St. wins | 0.94 | 1.00 | 0.00 | 2026-12-31T00:30:00Z | 258527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28CHSOODU-CHSO | Charleston Southern wins | 0.00 | 1.00 | 0.00 | 2026-12-30T22:00:00Z | 249527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28CHSOODU-ODU | Old Dominion wins | 0.00 | 1.00 | 0.00 | 2026-12-30T22:00:00Z | 249527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28COBSGRAM-COBS | College of Biblical Studies wins | 0.00 | 1.00 | 0.00 | 2026-12-30T20:00:00Z | 242327 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28COBSGRAM-GRAM | Grambling St. wins | 0.00 | 0.00 | 0.00 | 2026-12-30T20:00:00Z | 242327 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28COLMUNCW-COLM | Columbia College wins | 0.00 | 0.00 | 0.00 | 2026-12-30T22:00:00Z | 249527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28COLMUNCW-UNCW | UNC Wilmington wins | 0.00 | 0.00 | 0.00 | 2026-12-30T22:00:00Z | 249527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28CORWASH-COR | Cornell wins | 0.00 | 0.10 | 0.00 | 2026-12-31T03:00:00Z | 267527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28CORWASH-WASH | Washington wins | 0.90 | 1.00 | 0.00 | 2026-12-31T03:00:00Z | 267527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28ESCPORT-ESC | Evergreen St. wins | 0.00 | 0.00 | 0.00 | 2026-12-30T22:00:00Z | 249527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28ESCPORT-PORT | Portland wins | 0.00 | 0.00 | 0.00 | 2026-12-30T22:00:00Z | 249527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28FITFGCU-FGCU | Florida Gulf Coast wins | 0.94 | 1.00 | 0.99 | 2026-12-30T19:00:00Z | 238727 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28FITFGCU-FIT | Florida Tech wins | 0.00 | 0.06 | 0.01 | 2026-12-30T19:00:00Z | 238727 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28IWARIZ-ARIZ | Arizona wins | 0.00 | 0.00 | 0.00 | 2026-12-31T02:00:00Z | 263927 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28IWARIZ-IW | Incarnate Word wins | 0.00 | 0.00 | 0.00 | 2026-12-31T02:00:00Z | 263927 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28JHUTOWS-JHU | Johns Hopkins wins | 0.00 | 0.00 | 0.00 | 2026-12-30T23:00:00Z | 253127 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28JHUTOWS-TOWS | Towson wins | 0.00 | 0.00 | 0.00 | 2026-12-30T23:00:00Z | 253127 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28JKSTMISS-JKST | Jackson St. wins | 0.00 | 0.00 | 0.00 | 2026-12-31T00:00:00Z | 256727 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28JKSTMISS-MISS | Ole Miss wins | 0.00 | 0.00 | 0.00 | 2026-12-31T00:00:00Z | 256727 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28MANVFDU-FDU | FDU wins | 0.00 | 1.00 | 0.99 | 2026-12-30T17:00:00Z | 231527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28MANVFDU-MANV | Manhattanville wins | 0.00 | 0.00 | 0.00 | 2026-12-30T17:00:00Z | 231527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28MCWIN-MC | Morris College wins | 0.00 | 0.00 | 0.00 | 2026-12-30T20:00:00Z | 242327 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28MCWIN-WIN | Winthrop wins | 0.00 | 0.00 | 0.00 | 2026-12-30T20:00:00Z | 242327 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28MVSUTTU-MVSU | Mississippi Valley St. wins | 0.00 | 0.00 | 0.00 | 2026-12-31T00:30:00Z | 258527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28MVSUTTU-TTU | Texas Tech wins | 0.00 | 0.00 | 0.00 | 2026-12-31T00:30:00Z | 258527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28RWCSBON-RWC | Roberts Wesleyan wins | 0.00 | 1.00 | 0.00 | 2026-12-30T19:00:00Z | 238727 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28RWCSBON-SBON | St. Bonaventure wins | 0.00 | 0.00 | 0.00 | 2026-12-30T19:00:00Z | 238727 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28STETCARK-CARK | Central Arkansas wins | 0.00 | 1.00 | 0.90 | 2026-12-31T00:30:00Z | 258527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28STETCARK-STET | Stetson wins | 0.00 | 1.00 | 0.00 | 2026-12-31T00:30:00Z | 258527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28STUBFAU-FAU | Florida Atlantic wins | 0.00 | 1.00 | 0.00 | 2026-12-30T18:00:00Z | 235127 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28STUBFAU-STUB | St. Thomas (FL) wins | 0.00 | 0.00 | 0.00 | 2026-12-30T18:00:00Z | 235127 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28SUNOSOU-SOU | Southern University wins | 0.00 | 0.00 | 0.00 | 2026-12-30T20:00:00Z | 242327 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28SUNOSOU-SUNO | Southern University at New Orleans wins | 0.00 | 0.00 | 0.00 | 2026-12-30T20:00:00Z | 242327 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28TRUENCCU-NCCU | North Carolina Central wins | 0.00 | 1.00 | 0.00 | 2026-12-30T19:00:00Z | 238727 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28TRUENCCU-TRUE | Truett-McConnell wins | 0.00 | 0.00 | 0.00 | 2026-12-30T19:00:00Z | 238727 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28UFTLJAC-JAC | Jacksonville wins | 0.00 | 1.00 | 0.00 | 2026-12-30T19:00:00Z | 238727 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28UFTLJAC-UFTL | Fort Lauderdale wins | 0.00 | 0.00 | 0.00 | 2026-12-30T19:00:00Z | 238727 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28ULMOKLA-OKLA | Oklahoma wins | 0.00 | 1.00 | 0.00 | 2026-12-31T01:00:00Z | 260327 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28ULMOKLA-ULM | Louisiana-Monroe wins | 0.00 | 1.00 | 0.00 | 2026-12-31T01:00:00Z | 260327 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28ULYNLONG-LONG | Longwood wins | 0.00 | 0.00 | 0.00 | 2026-12-30T22:00:00Z | 249527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28ULYNLONG-ULYN | Lynchburg wins | 0.00 | 0.00 | 0.00 | 2026-12-30T22:00:00Z | 249527 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28UWFLTARL-TARL | Tarleton St. wins | 0.00 | 0.00 | 0.00 | 2026-12-31T01:00:00Z | 260327 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28UWFLTARL-UWFL | West Florida wins | 0.00 | 1.00 | 0.00 | 2026-12-31T01:00:00Z | 260327 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28VULSCUS-SCUS | USC Upstate wins | 0.00 | 1.00 | 0.00 | 2026-12-30T19:00:00Z | 238727 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28VULSCUS-VUL | Virginia-Lynchburg wins | 0.00 | 0.00 | 0.00 | 2026-12-30T19:00:00Z | 238727 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28WEBBUK-UK | Kentucky wins | 0.00 | 0.00 | 0.00 | 2026-12-31T00:00:00Z | 256727 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28WEBBUK-WEBB | Gardner-Webb wins | 0.00 | 0.00 | 0.00 | 2026-12-31T00:00:00Z | 256727 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28WSULSU-LSU | LSU wins | 0.99 | 1.00 | 0.00 | 2026-12-31T01:00:00Z | 260327 | 2026-12-28T00:41:12Z |
| KXNCAAMBGAME-26DEC28WSULSU-WSU | Washington St. wins | 0.00 | 0.01 | 0.00 | 2026-12-31T01:00:00Z | 260327 | 2026-12-28T00:41:12Z |
| KXNFLGAME-26DEC28NYGDET-DET | Detroit wins | 0.71 | 0.72 | 0.71 | 2026-12-31T01:15:00Z | 261227 | 2026-12-28T00:41:12Z |
| KXNFLGAME-26DEC28NYGDET-NYG | New York G wins | 0.27 | 0.29 | 0.29 | 2026-12-31T01:15:00Z | 261227 | 2026-12-28T00:41:12Z |
## Games dated 2026-12-28 in DB

| Game ID | League | Away | Home | Status | Source |
| --- | --- | --- | --- | --- | --- |
| MK-KXNBAGAME-26DEC28CLEBOS | NBA | Cleveland Cavaliers | Boston Celtics | scheduled | kalshi_demo_event_ticker |
| MK-KXNBAGAME-26DEC28MINDEN | NBA | Minnesota Timberwolves | Denver Nuggets | scheduled | kalshi_demo_event_ticker |
| SEED-NCAA-20261228-GLK-PAC | NCAA Men's Basketball | Pacific Current | Great Lakes Whitecaps | scheduled | SEED_SYNTHETIC |

## Player props — 'cleared the line in ≥9 of last 10' (measured candidates)

player_game_stats rows (verified game logs): 0 — so last-10 counts below come from `players.last10_over_counts` (source labelled per row; currently SEED_SYNTHETIC). This is a measurement report, NOT a verified betting signal.

| Player | Team | League | Line | Last10 over | Season PPG | Career PPG | SD | z | P(over) season | P(over) career | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sam Synthetic 56 | Pacific Current | NCAA Men's Basketball | points_12 | 10 | 12.9 | 13.0 | 4.1 | 0.22 | 0.587 | 0.596 | SEED_SYNTHETIC |
| Morgan Synthetic 55 | Pacific Current | NCAA Men's Basketball | points_16 | 9 | 16.8 | 17.1 | 5.4 | 0.15 | 0.559 | 0.581 | SEED_SYNTHETIC |
| Drew Example 13 | Capital Comets | NBA | points_23 | 9 | 23.8 | 24.0 | 7.6 | 0.11 | 0.542 | 0.552 | SEED_SYNTHETIC |
| Jamie Example 25 | Empire Statesmen | NBA | points_23 | 10 | 23.7 | 23.5 | 7.6 | 0.09 | 0.537 | 0.526 | SEED_SYNTHETIC |
| Alex Demo 37 | Lakeside Otters | NBA | points_23 | 9 | 23.7 | 21.7 | 7.6 | 0.09 | 0.537 | 0.432 | SEED_SYNTHETIC |
| Quinn Example 43 | River City Racers | NBA | points_23 | 10 | 23.7 | 23.3 | 7.6 | 0.09 | 0.537 | 0.516 | SEED_SYNTHETIC |
| Jamie Placeholder 14 | Capital Comets | NBA | points_20 | 9 | 20.6 | 22.6 | 6.6 | 0.09 | 0.536 | 0.653 | SEED_SYNTHETIC |
| Jamie Sample 8 | Bay City Mariners | NBA | points_21 | 10 | 21.6 | 21.8 | 6.9 | 0.09 | 0.535 | 0.546 | SEED_SYNTHETIC |
| Robin Sample 1 | Aurora Aces | NBA | points_24 | 9 | 24.6 | 25.5 | 7.9 | 0.08 | 0.530 | 0.575 | SEED_SYNTHETIC |
| Alex Fiction 2 | Aurora Aces | NBA | points_22 | 9 | 22.5 | 20.7 | 7.2 | 0.07 | 0.528 | 0.428 | SEED_SYNTHETIC |
| Jordan Armchair 31 | Harbor City Tides | NBA | points_26 | 9 | 26.4 | 27.8 | 8.4 | 0.05 | 0.519 | 0.585 | SEED_SYNTHETIC |
| Riley Testman 50 | Great Lakes Whitecaps | NCAA Men's Basketball | points_13 | 9 | 13.2 | 14.4 | 4.2 | 0.05 | 0.519 | 0.631 | SEED_SYNTHETIC |
| Jordan Seedling 44 | River City Racers | NBA | points_21 | 9 | 21.3 | 22.6 | 6.8 | 0.04 | 0.518 | 0.593 | SEED_SYNTHETIC |
| Casey Armchair 20 | Desert Vipers | NBA | points_23 | 9 | 23.3 | 23.3 | 7.5 | 0.04 | 0.516 | 0.516 | SEED_SYNTHETIC |
| Jamie Synthetic 19 | Desert Vipers | NBA | points_26 | 9 | 26.2 | 25.7 | 8.4 | 0.02 | 0.509 | 0.486 | SEED_SYNTHETIC |
| Casey Armchair 26 | Empire Statesmen | NBA | points_24 | 10 | 24.0 | 26.0 | 7.7 | 0.00 | 0.500 | 0.602 | SEED_SYNTHETIC |

Kalshi prop markets in snapshot: [{'n': 4, 'quoted': 4}] (market_kind='player_prop'; live prop series are mostly unclassified rows — counts by series below).

| Prop-like series | Markets | Quoted |
| --- | --- | --- |
| KXNBAPTS | 417 | 153 |
| KXNBAREB | 414 | 153 |
| KXNBAREBPROT | 394 | 36 |
| KXNBAPTSPROT | 390 | 57 |
| KXNBAAST | 288 | 176 |
| KXNBAASTPROT | 278 | 139 |
| KXNBAPRAPROT | 261 | 86 |
| KXNBAPRA | 260 | 94 |
| KXNBASTLPROT | 165 | 72 |
| KXNBASTL | 165 | 77 |
| KXNBAPTSLEADER | 87 | 40 |
| KXNBASTOCKPROT | 64 | 35 |
| KXNBASTOCK | 64 | 43 |
| KXNBAESCALATORPTS | 24 | 15 |
| KXNBAPTSDAYLEADER | 14 | 6 |
| KXNFLFFPTS | 13 | 0 |
| KXNFLFFPTSLADDER | 6 | 0 |
| KXNHLPTS | 5 | 0 |
| KXNHLAST | 4 | 1 |

## Daily parlay built ONLY from ≥9/10 legs (distinct teams), naive vs copula-rho pricing

| Leg player | Team | Line | Last10 | P(over) |
| --- | --- | --- | --- | --- |
| Sam Synthetic 56 | Pacific Current | points_12 | 10 | 0.587 |
| Drew Example 13 | Capital Comets | points_23 | 9 | 0.542 |
| Jamie Example 25 | Empire Statesmen | points_23 | 10 | 0.537 |
| Alex Demo 37 | Lakeside Otters | points_23 | 9 | 0.537 |

| Assumed latent rho | Naive product (independence) | Copula joint P(all over) |
| --- | --- | --- |
| 0.0 | 0.0916 | 0.0916 |
| 0.1 | 0.0916 | 0.1203 |
| 0.2 | 0.0916 | 0.1495 |
| 0.3 | 0.0916 | 0.1795 |

_Rho is an assumption here (sensitivity table), not measured from verified logs — player_game_stats is empty. Do not bet this parlay on SEED legs._

## Fresh Actions probe (if present)

_No probe JSON in this run (expected in sandbox; Actions workflow `probe_live` fills it)._

# DAILY SLATE — 2026-12-26 (session sh8b476043)

_DB snapshot slice (max markets.retrieved_at in committed DB); seconds_to_close measured to Kalshi close_time at generation 2026-12-26T21:24:00Z._
> Sports markets are keyed by ticker game-date because Kalshi close_time for game markets lags tip by ~1-3 days in this snapshot; seconds_to_close is measured to Kalshi close_time and is therefore NOT seconds-to-tip.

## Official-ish schedule (ESPN, Tier-B, fetched 2026-12-26)
Sources: {"NBA": "https://www.espn.com/nba/scoreboard/_/date/20261226", "NFL": "https://www.espn.com/nfl/scoreboard/_/date/20261226", "NCAAF": "https://www.espn.com/college-football/scoreboard/_/date/20261226", "MBB": "https://www.espn.com/mens-college-basketball/scoreboard/_/date/20261226", "WBB": "https://www.espn.com/womens-college-basketball/scoreboard/_/date/20261226", "NBA_20261225_finals": "https://www.espn.com/nba/scoreboard/_/date/20261225"}
| League | Away | Home | Status at fetch | Score | Venue / DK line (ESPN display) | ESPN gameId |
|---|---|---|---|---|---|---|
| NBA | Portland Trail Blazers | Washington Wizards | Final | POR 113 @ WSH 123 (22/34/28/29 vs 36/28/31/28) | Capital One Arena, Washington DC | 401910187 |
| NBA | Charlotte Hornets | Atlanta Hawks | In progress 2Q ~3:30 left at fetch | CHA 56 @ ATL 53 (36/20 vs 37/16) | State Farm Arena (DK: - no line shown in fetch) | 401910188 |
| NBA | Indiana Pacers | Utah Jazz | Scheduled 5:00 PM ET | — | Delta Center, Salt Lake City; DK IND -2.5, O/U 232.5 | 401910189 |
| NBA | New Orleans Pelicans | Brooklyn Nets | Scheduled 6:00 PM ET | — | Barclays Center, Brooklyn; DK BKN -1.5, O/U 223.5 | 401910190 |
| NBA | Toronto Raptors | Orlando Magic | Scheduled 7:00 PM ET | — | Kia Center, Orlando; DK ORL -3.5, O/U 216.5 | 401910191 |
| NBA | Detroit Pistons | Chicago Bulls | Scheduled 8:00 PM ET | — | United Center, Chicago; DK DET -4.5, O/U 225.5 | 401910192 |
| NBA | Phoenix Suns | Dallas Mavericks | Scheduled 8:00 PM ET | — | American Airlines Center, Dallas; DK DAL -2.5, O/U 220.5 | 401910193 |
| NBA | Memphis Grizzlies | LA Clippers | Scheduled 10:30 PM ET | — | Intuit Dome, Inglewood; DK MEM -9.5, O/U 221.5 | 401910194 |
| NFL | Cincinnati Bengals | Indianapolis Colts | Scheduled 4:30 PM ET | — | Lucas Oil Stadium, Indianapolis; DK CIN -9.5, O/U 53.5 | 401873145 |
| NFL | Washington Commanders | Minnesota Vikings | Scheduled 8:00 PM ET | — | U.S. Bank Stadium, Minneapolis; DK MIN -7, O/U 41.5 | 401873147 |
| NCAAF | James Madison | Pittsburgh (Pitt) | In progress 3Q 8:40 left at fetch | JMU 21 @ PITT 10 (7/14/0 vs 0/10/0) | Wasabi Fenway Bowl (neutral) | 401874418 |
| NCAAF | Illinois | North Carolina | In progress 2Q 8:57 left at fetch | ILL 14 @ UNC 7 (7/7 vs 7/0) | Duke's Mayo Bowl (neutral) | 401874419 |
| NCAAF | Marshall | Central Michigan | Scheduled 5:30 PM ET | — | 68 Ventures Bowl, Mobile AL; DK MRSH -7, O/U 42.5 | — |
| MBB | — | — | No games on 2026-12-26 (ESPN scoreboard, verified negative) | — | holiday break | — |
| WBB | — | — | No games on 2026-12-26 (ESPN scoreboard, verified negative) | — | holiday break | — |


## Kalshi demo full-game markets with game-date = slate date
Count: 30 (valid books: 26). Prices are USD per $1 contract as stored (cents/100).
| Ticker | Title | Bid $ | Ask $ | Mid $ | Last $ | Secs to close | OI | Valid book? |
|---|---|---|---|---|---|---|---|---|
| KXNCAAFGAME-26DEC26UVANW-UVA | Virginia wins | 0.42 | 0.44 | 0.43 | 0.42 | 156960.0 | 21481.63 | yes |
| KXNCAAFGAME-26DEC26UVANW-NW | Northwestern wins | 0.56 | 0.58 | 0.57 | 0.56 | 156960.0 | 21140.79 | yes |
| KXNBAGAME-26DEC26PORWAS-WAS | Washington wins | 0.32 | 0.33 | 0.325 | 0.33 | 160560.0 | 281.6 | yes |
| KXNBAGAME-26DEC26PORWAS-POR | Portland wins | 0.67 | 0.69 | 0.68 | 0.68 | 160560.0 | 68 | yes |
| KXNCAAFGAME-26DEC26JMUPITT-PITT | Pittsburgh wins | 0.27 | 0.28 | 0.275 | 0.27 | 164160.0 | 1234.31 | yes |
| KXNCAAFGAME-26DEC26JMUPITT-JMU | James Madison wins | 0.72 | 0.73 | 0.725 | 0.72 | 164160.0 | 1177.65 | yes |
| KXNBAGAME-26DEC26CHAATL-CHA | Charlotte wins | 0.33 | 0.34 | 0.335 | 0.36 | 169560.0 | 399.25 | yes |
| KXNBAGAME-26DEC26CHAATL-ATL | Atlanta wins | 0.66 | 0.67 | 0.665 | 0.65 | 169560.0 | 136 | yes |
| KXNCAAFGAME-26DEC26ILLUNC-UNC | North Carolina wins | 0.72 | 0.73 | 0.725 | 0.73 | 169560.0 | 15 | yes |
| KXNCAAFGAME-26DEC26ILLUNC-ILL | Illinois wins | 0.27 | 0.28 | 0.275 | 0.51 | 169560.0 | 44 | yes |
| KXNFLGAME-26DEC26CININD-IND | Indianapolis wins | 0.2 | 0.21 | 0.205 | 0.2 | 173160.0 | 46834.87 | yes |
| KXNFLGAME-26DEC26CININD-CIN | Cincinnati wins | 0.79 | 0.8 | 0.795 | 0.8 | 173160.0 | 48572.9 | yes |
| KXNBAGAME-26DEC26INDUTA-UTA | Utah wins | 0.43 | 0.44 | 0.435 | 0.43 | 174960.0 | 31 | yes |
| KXNBAGAME-26DEC26INDUTA-IND | Indiana wins | 0.56 | 0.58 | 0.57 | 0.57 | 174960.0 | 534.14 | yes |
| KXNCAAFGAME-26DEC26MRSHCMU-MRSH | Marshall wins | 0.0 | 1.0 | 0.5 | 0.61 | 176760.0 | 1 | NO |
| KXNCAAFGAME-26DEC26MRSHCMU-CMU | Central Michigan wins | 0.0 | 1.0 | 0.5 | 0.0 | 176760.0 | 0 | NO |
| KXNBAGAME-26DEC26NOPBKN-NOP | New Orleans wins | 0.46 | 0.47 | 0.465 | 0.46 | 178560.0 | 44 | yes |
| KXNBAGAME-26DEC26NOPBKN-BKN | Brooklyn wins | 0.53 | 0.54 | 0.535 | 0.54 | 178560.0 | 62 | yes |
| KXNBAGAME-26DEC26TORORL-TOR | Toronto wins | 0.39 | 0.4 | 0.395 | 0.41 | 182160.0 | 55.07 | yes |
| KXNBAGAME-26DEC26TORORL-ORL | Orlando wins | 0.6 | 0.61 | 0.605 | 0.6 | 182160.0 | 137.21 | yes |
| KXNCAAFGAME-26DEC26MINNUCF-UCF | UCF wins | 0.73 | 1.0 | 0.865 | 0.73 | 183960.0 | 6 | NO |
| KXNCAAFGAME-26DEC26MINNUCF-MINN | Minnesota wins | 0.0 | 1.0 | 0.5 | 0.42 | 183960.0 | 26 | NO |
| KXNBAGAME-26DEC26PHXDAL-PHX | Phoenix wins | 0.41 | 0.43 | 0.42 | 0.41 | 185760.0 | 251 | yes |
| KXNBAGAME-26DEC26PHXDAL-DAL | Dallas wins | 0.57 | 0.59 | 0.58 | 0.6 | 185760.0 | 47 | yes |
| KXNBAGAME-26DEC26DETCHI-DET | Detroit wins | 0.58 | 0.6 | 0.59 | 0.6 | 185760.0 | 74 | yes |
| KXNBAGAME-26DEC26DETCHI-CHI | Chicago wins | 0.41 | 0.43 | 0.42 | 0.4 | 185760.0 | 284.11 | yes |
| KXNFLGAME-26DEC26WASMIN-WAS | Washington wins | 0.24 | 0.25 | 0.245 | 0.25 | 185760.0 | 1307.21 | yes |
| KXNFLGAME-26DEC26WASMIN-MIN | Minnesota wins | 0.75 | 0.76 | 0.755 | 0.76 | 185760.0 | 1085.05 | yes |
| KXNBAGAME-26DEC26MEMLAC-MEM | Memphis wins | 0.75 | 0.76 | 0.755 | 0.76 | 194760.0 | 963 | yes |
| KXNBAGAME-26DEC26MEMLAC-LAC | Los Angeles C wins | 0.23 | 0.24 | 0.235 | 0.23 | 194760.0 | 996.07 | yes |


## Kalshi demo player props with game-date = slate date
Count: 3621 (valid-book markets among all: 28; table shows earliest-closing 80). No verified last-10 player logs exist in the DB (player_game_stats = 0 rows), so no prop leg is bettable under PROVENANCE today.
| Ticker | Title | Bid $ | Ask $ | Mid $ | Last $ | Secs to close | OI | Valid book? |
|---|---|---|---|---|---|---|---|---|
| KXNBA3PT-26DEC26PORWAS-WASTYOUNG3-5 | Trae Young: 5+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-WASTYOUNG3-4 | Trae Young: 4+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-WASTYOUNG3-3 | Trae Young: 3+ threes | 0.02 | 0.82 | 0.42 | 0.0 | 160560.0 | 0 | yes |
| KXNBA3PT-26DEC26PORWAS-WASTYOUNG3-2 | Trae Young: 2+ threes | 0.04 | 0.78 | 0.41 | 0.0 | 160560.0 | 0 | yes |
| KXNBA3PT-26DEC26PORWAS-WASTYOUNG3-1 | Trae Young: 1+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-WASASARR20-4 | Alex Sarr: 4+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-WASASARR20-3 | Alex Sarr: 3+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-WASASARR20-2 | Alex Sarr: 2+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-WASASARR20-1 | Alex Sarr: 1+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-WASADYBANTSA4-4 | AJ Dybantsa: 4+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-WASADYBANTSA4-3 | AJ Dybantsa: 3+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-WASADYBANTSA4-2 | AJ Dybantsa: 2+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-WASADYBANTSA4-1 | AJ Dybantsa: 1+ threes | 0.05 | 0.95 | 0.5 | 0.0 | 160560.0 | 0 | yes |
| KXNBA3PT-26DEC26PORWAS-WASADAVIS23-4 | Anthony Davis: 4+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-WASADAVIS23-3 | Anthony Davis: 3+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-WASADAVIS23-2 | Anthony Davis: 2+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-WASADAVIS23-1 | Anthony Davis: 1+ threes | 0.04 | 0.95 | 0.495 | 0.0 | 160560.0 | 0 | yes |
| KXNBA3PT-26DEC26PORWAS-PORTCAMARA33-5 | Toumani Camara: 5+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-PORTCAMARA33-4 | Toumani Camara: 4+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-PORTCAMARA33-3 | Toumani Camara: 3+ threes | 0.04 | 0.75 | 0.395 | 0.0 | 160560.0 | 0 | yes |
| KXNBA3PT-26DEC26PORWAS-PORTCAMARA33-2 | Toumani Camara: 2+ threes | 0.02 | 0.81 | 0.415 | 0.0 | 160560.0 | 0 | yes |
| KXNBA3PT-26DEC26PORWAS-PORTCAMARA33-1 | Toumani Camara: 1+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-PORSHENDERSON00-5 | Scoot Henderson: 5+ threes | 0.17 | 0.91 | 0.54 | 0.0 | 160560.0 | 0 | yes |
| KXNBA3PT-26DEC26PORWAS-PORSHENDERSON00-4 | Scoot Henderson: 4+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-PORSHENDERSON00-3 | Scoot Henderson: 3+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-PORSHENDERSON00-2 | Scoot Henderson: 2+ threes | 0.0 | 0.55 | 0.275 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-PORSHENDERSON00-1 | Scoot Henderson: 1+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-PORJMORANT1-5 | Ja Morant: 5+ threes | 0.0 | 0.07 | 0.035 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-PORJMORANT1-4 | Ja Morant: 4+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-PORJMORANT1-3 | Ja Morant: 3+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-PORJMORANT1-2 | Ja Morant: 2+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-PORJMORANT1-1 | Ja Morant: 1+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-PORJHOLIDAY5-5 | Jrue Holiday: 5+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-PORJHOLIDAY5-4 | Jrue Holiday: 4+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-PORJHOLIDAY5-3 | Jrue Holiday: 3+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-PORJHOLIDAY5-2 | Jrue Holiday: 2+ threes | 0.05 | 0.95 | 0.5 | 0.0 | 160560.0 | 0 | yes |
| KXNBA3PT-26DEC26PORWAS-PORJHOLIDAY5-1 | Jrue Holiday: 1+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-PORDAVDIJA8-5 | Deni Avdija: 5+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-PORDAVDIJA8-4 | Deni Avdija: 4+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-PORDAVDIJA8-3 | Deni Avdija: 3+ threes | 0.02 | 0.8 | 0.41 | 0.0 | 160560.0 | 0 | yes |
| KXNBA3PT-26DEC26PORWAS-PORDAVDIJA8-2 | Deni Avdija: 2+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBA3PT-26DEC26PORWAS-PORDAVDIJA8-1 | Deni Avdija: 1+ threes | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-WASTYOUNG3-8 | Trae Young: 8+ assists | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-WASTYOUNG3-6 | Trae Young: 6+ assists | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-WASTYOUNG3-4 | Trae Young: 4+ assists | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-WASTYOUNG3-12 | Trae Young: 12+ assists | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-WASTYOUNG3-10 | Trae Young: 10+ assists | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-WASASARR20-6 | Alex Sarr: 6+ assists | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-WASASARR20-4 | Alex Sarr: 4+ assists | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-WASASARR20-2 | Alex Sarr: 2+ assists | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-WASADYBANTSA4-6 | AJ Dybantsa: 6+ assists | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-WASADYBANTSA4-4 | AJ Dybantsa: 4+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-WASADYBANTSA4-2 | AJ Dybantsa: 2+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-WASADAVIS23-6 | Anthony Davis: 6+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-WASADAVIS23-4 | Anthony Davis: 4+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-WASADAVIS23-2 | Anthony Davis: 2+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORTCAMARA33-6 | Toumani Camara: 6+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORTCAMARA33-4 | Toumani Camara: 4+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORTCAMARA33-2 | Toumani Camara: 2+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORSHENDERSON00-6 | Scoot Henderson: 6+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORSHENDERSON00-4 | Scoot Henderson: 4+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORSHENDERSON00-2 | Scoot Henderson: 2+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORJMORANT1-8 | Ja Morant: 8+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORJMORANT1-6 | Ja Morant: 6+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORJMORANT1-4 | Ja Morant: 4+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORJMORANT1-2 | Ja Morant: 2+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORJHOLIDAY5-8 | Jrue Holiday: 8+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORJHOLIDAY5-6 | Jrue Holiday: 6+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORJHOLIDAY5-4 | Jrue Holiday: 4+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORJHOLIDAY5-2 | Jrue Holiday: 2+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORDCLINGAN23-6 | Donovan Clingan: 6+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORDCLINGAN23-4 | Donovan Clingan: 4+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORDCLINGAN23-2 | Donovan Clingan: 2+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORDAVDIJA8-8 | Deni Avdija: 8+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORDAVDIJA8-6 | Deni Avdija: 6+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORDAVDIJA8-4 | Deni Avdija: 4+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAASTPROT-26DEC26PORWAS-PORDAVDIJA8-10 | Deni Avdija: 10+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |
| KXNBAAST-26DEC26PORWAS-WASTYOUNG3-8 | Trae Young: 8+ assists | 0.0 | 1.0 | 0.5 | 0.0 | 160560.0 | 0 | NO |
| KXNBAAST-26DEC26PORWAS-WASTYOUNG3-6 | Trae Young: 6+ assists | 0.0 | 0.99 | 0.495 | 0.0 | 160560.0 | 0 | NO |
| KXNBAAST-26DEC26PORWAS-WASTYOUNG3-4 | Trae Young: 4+ assists | 0.0 | 0.0 | 0.0 | 0.0 | 160560.0 | 0 | NO |


## Totals / spreads with game-date = slate date
Count: 2416 (table shows earliest-closing 40).
| Ticker | Title | Bid $ | Ask $ | Secs to close | Valid book? |
|---|---|---|---|---|---|
| KXNBATEAMTOTAL-26DEC26PORWAS-WAS98 | Washington over 97.5 points scored | 0.82 | 1.0 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-WAS96 | Washington over 95.5 points scored | 0.86 | 1.0 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-WAS94 | Washington over 93.5 points scored | 0.89 | 1.0 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-WAS92 | Washington over 91.5 points scored | 0.91 | 1.0 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-WAS128 | Washington over 127.5 points scored | 0.01 | 1.0 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-WAS126 | Washington over 125.5 points scored | 0.0 | 0.12 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-WAS124 | Washington over 123.5 points scored | 0.0 | 1.0 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-WAS122 | Washington over 121.5 points scored | 0.09 | 0.18 | 160560.0 | yes |
| KXNBATEAMTOTAL-26DEC26PORWAS-WAS120 | Washington over 119.5 points scored | 0.0 | 0.22 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-WAS118 | Washington over 117.5 points scored | 0.0 | 0.27 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-WAS116 | Washington over 115.5 points scored | 0.0 | 1.0 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-WAS114 | Washington over 113.5 points scored | 0.0 | 1.0 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-WAS112 | Washington over 111.5 points scored | 0.05 | 0.95 | 160560.0 | yes |
| KXNBATEAMTOTAL-26DEC26PORWAS-WAS110 | Washington over 109.5 points scored | 0.0 | 1.0 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-WAS108 | Washington over 107.5 points scored | 0.0 | 1.0 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-WAS106 | Washington over 105.5 points scored | 0.57 | 1.0 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-WAS104 | Washington over 103.5 points scored | 0.63 | 1.0 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-WAS102 | Washington over 101.5 points scored | 0.05 | 0.95 | 160560.0 | yes |
| KXNBATEAMTOTAL-26DEC26PORWAS-WAS100 | Washington over 99.5 points scored | 0.75 | 1.0 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-POR98 | Portland over 97.5 points scored | 0.9 | 1.0 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-POR134 | Portland over 133.5 points scored | 0.0 | 0.08 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-POR132 | Portland over 131.5 points scored | 0.0 | 0.1 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-POR130 | Portland over 129.5 points scored | 0.0 | 0.12 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-POR128 | Portland over 127.5 points scored | 0.0 | 0.16 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-POR126 | Portland over 125.5 points scored | 0.0 | 0.19 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-POR124 | Portland over 123.5 points scored | 0.0 | 0.26 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-POR122 | Portland over 121.5 points scored | 0.05 | 0.77 | 160560.0 | yes |
| KXNBATEAMTOTAL-26DEC26PORWAS-POR120 | Portland over 119.5 points scored | 0.0 | 1.0 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-POR118 | Portland over 117.5 points scored | 0.0 | 0.44 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-POR116 | Portland over 115.5 points scored | 0.0 | 0.51 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-POR114 | Portland over 113.5 points scored | 0.48 | 0.59 | 160560.0 | yes |
| KXNBATEAMTOTAL-26DEC26PORWAS-POR112 | Portland over 111.5 points scored | 0.55 | 0.66 | 160560.0 | yes |
| KXNBATEAMTOTAL-26DEC26PORWAS-POR110 | Portland over 109.5 points scored | 0.62 | 1.0 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-POR108 | Portland over 107.5 points scored | 0.0 | 1.0 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-POR106 | Portland over 105.5 points scored | 0.0 | 1.0 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-POR104 | Portland over 103.5 points scored | 0.81 | 1.0 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-POR102 | Portland over 101.5 points scored | 0.84 | 1.0 | 160560.0 | NO |
| KXNBATEAMTOTAL-26DEC26PORWAS-POR100 | Portland over 99.5 points scored | 0.88 | 1.0 | 160560.0 | NO |
| KXNBASPREAD-26DEC26PORWAS-WAS9 | Washington wins by over 8.5 points | 0.16 | 0.18 | 160560.0 | yes |
| KXNBASPREAD-26DEC26PORWAS-WAS7 | Washington wins by over 6.5 points | 0.18 | 0.2 | 160560.0 | yes |


## Markets closing on the slate date (all categories)
Count: 910 by kind {'other': 802, 'weather': 108}; valid books among them: 61.
### Non-sports category coverage (mandate list, prefix evidence from DB titles/series)
| Requested category | Prefixes | In DB | Future close | Valid books (future) |
|---|---|---|---|---|
| Weather | KXHIGH, KXLOW, KXRAIN, KXWIND… | 456 | 408 | 35 |
| Culture | KXYTVIEWS | 280 | 280 | 0 |
| Crypto | KXBTC, KXETH, KXXRP, KXSOL… | 3728 | 3061 | 0 |
| Elections/Politics | KXTRUMP, KXVHAPRPOTUS, KXAPRPOTUS, KXEOWEEK | 52 | 43 | 6 |
| Economics | KXTSAD, KXSUEZ, KXTAIWANSTRAIT, KXPANAMA… | 94 | 79 | 1 |
| Commodities | KXWTIW, KXAAAGAS, KXDIESEL | 315 | 277 | 0 |
| Perps/Futures | KXDEMOFUT | 14 | 0 | 0 |

- Stored category counts in DB: {'Other': 10686, 'NFL': 4568, 'NBA': 9790, 'NCAA Football': 368, "NCAA Men's Basketball": 332, "NCAA Women's Basketball": 100, 'Weather': 120, 'Crypto': 255}
- DB total markets: 26227; stored market_kind NULL: 26171 (kind classified here from series_ticker — see slate module rules).
- League x kind (classified): {'NBA|full_game': 78, 'NBA|game_total_or_spread': 5304, 'NBA|player_prop': 3880, 'NBA|sports_other': 528, 'NCAA Football|full_game': 50, 'NCAA Football|game_total_or_spread': 262, 'NCAA Football|player_prop': 6, 'NCAA Football|sports_other': 50, "NCAA Men's Basketball|full_game": 180, "NCAA Men's Basketball|game_total_or_spread": 152, "NCAA Men's Basketball|sports_other": 1, "NCAA Women's Basketball|full_game": 100, 'NFL|full_game': 68, 'NFL|game_total_or_spread': 164, 'NFL|player_prop': 4158, 'NFL|sports_other': 179}

## 9-of-10 parlay candidate legs (synthetic seed — NOT bettable)
- ALL players rows in the committed DB are SEED_SYNTHETIC; player_game_stats has 0 verified rows. Real 9-of-10 legs require official per-game logs (Tier-A) — absent today.
| Player | Team | Stat line | Last-10 over | Empirical p | Source |
|---|---|---|---|---|---|
| Casey Armchair 26 | Empire Statesmen | points_24 | 10 | 1.0 | SEED_SYNTHETIC |
| Jamie Example 25 | Empire Statesmen | points_23 | 10 | 1.0 | SEED_SYNTHETIC |
| Jamie Sample 8 | Bay City Mariners | points_21 | 10 | 1.0 | SEED_SYNTHETIC |
| Quinn Example 43 | River City Racers | points_23 | 10 | 1.0 | SEED_SYNTHETIC |
| Sam Synthetic 56 | Pacific Current | points_12 | 10 | 1.0 | SEED_SYNTHETIC |
| Alex Demo 37 | Lakeside Otters | points_23 | 9 | 0.9 | SEED_SYNTHETIC |
| Alex Fiction 2 | Aurora Aces | points_22 | 9 | 0.9 | SEED_SYNTHETIC |
| Casey Armchair 20 | Desert Vipers | points_23 | 9 | 0.9 | SEED_SYNTHETIC |
| Drew Example 13 | Capital Comets | points_23 | 9 | 0.9 | SEED_SYNTHETIC |
| Jamie Placeholder 14 | Capital Comets | points_20 | 9 | 0.9 | SEED_SYNTHETIC |
| Jamie Synthetic 19 | Desert Vipers | points_26 | 9 | 0.9 | SEED_SYNTHETIC |
| Jordan Armchair 31 | Harbor City Tides | points_26 | 9 | 0.9 | SEED_SYNTHETIC |
| Jordan Seedling 44 | River City Racers | points_21 | 9 | 0.9 | SEED_SYNTHETIC |
| Morgan Synthetic 55 | Pacific Current | points_16 | 9 | 0.9 | SEED_SYNTHETIC |
| Riley Testman 50 | Great Lakes Whitecaps | points_13 | 9 | 0.9 | SEED_SYNTHETIC |
| Robin Sample 1 | Aurora Aces | points_24 | 9 | 0.9 | SEED_SYNTHETIC |



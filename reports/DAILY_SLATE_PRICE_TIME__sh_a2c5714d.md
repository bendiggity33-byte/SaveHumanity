# Daily slate — price (USD) × seconds-to-close — session sh_a2c5714d

- **Snapshot (as-of):** 2026-12-28T05:53:56.366451+00:00 (ts=1798437236.3664508) — the last price tick in the canonical DB. Seconds-to-close = exchange `close_time` − snapshot.
- **DEMO ONLY.** Prices are Kalshi demo quotes stored in `data/savehumanity.db`.
- **Caveat (verified in data):** demo `close_time` often falls DAYS after the sporting resolution, so rows for already-played games remain 'open' here with decided asks ($0.01/$0.99/$1.00). Treat seconds-to-close as exchange-close-relative, not tip-relative.
- SEED synthetic rows are labelled; they are never tradable.

## Counts at snapshot

- Sports markets with future close: **16768** (moneyline full-game 910, player props 5018, other game markets spread/total/team-total 10840)
- Weather markets open at snapshot: **0** (120 weather-category rows exist in the universe; daily temperature markets had closed)

| League | Moneyline | Player props | Other game |
|---|---:|---:|---:|
| NBA | 104 | 3350 | 8951 |
| NCAA Men's Basketball | 1 | 0 | 0 |
| NCAA-FB | 50 | 62 | 521 |
| NCAA-MB | 360 | 0 | 303 |
| NCAA-WB | 338 | 0 | 293 |
| NFL | 57 | 1606 | 772 |

Classifier: moneyline = `board wins` titles / moneyline kind; player prop = `Player: N+ stat` titles; other = spread/total/team-total ladders. NCAA-MB/WB prop titles do not match the NBA/NFL pattern (0 counted) — classifier limitation.

## Full-game moneyline — top 60 by open interest (price USD × seconds-to-close)

| Ticker | Market | YES ask $ | YES bid $ | Last $ | OI | Sec to close | Close (UTC) |
|---|---|---:|---:|---:|---:|---:|---|
| `KXNCAAMBGAME-26DEC28FITFGCU-FGCU` | Florida Gulf Coast wins | 0.99 | 0.98 | 0.98 | 66240.8 | 219963 | 2026-12-30T19:00:00Z |
| `KXNFLGAME-26DEC27JACDAL-DAL` | Dallas wins | 0.28 | 0.27 | 0.27 | 62206.54 | 156363 | 2026-12-30T01:20:00Z |
| `KXNCAAMBGAME-26DEC28FITFGCU-FIT` | Florida Tech wins | 0.02 | 0.01 | 0.01 | 60781.46 | 219963 | 2026-12-30T19:00:00Z |
| `KXNFLGAME-26DEC27JACDAL-JAC` | Jacksonville wins | 0.73 | 0.72 | 0.73 | 58729.08 | 156363 | 2026-12-30T01:20:00Z |
| `KXNCAAFGAME-27JAN01BYUUGA-UGA` | Georgia wins | 0.87 | 0.86 | 0.86 | 48734.52 | 572763 | 2027-01-03T21:00:00Z |
| `KXNFLGAME-26DEC26CININD-CIN` | Cincinnati wins | 0.8 | 0.79 | 0.8 | 48572.9 | 56163 | 2026-12-28T21:30:00Z |
| `KXNCAAFGAME-27JAN01BYUUGA-BYU` | BYU wins | 0.14 | 0.13 | 0.13 | 47006.54 | 572763 | 2027-01-03T21:00:00Z |
| `KXNFLGAME-26DEC26CININD-IND` | Indianapolis wins | 0.21 | 0.2 | 0.2 | 46834.87 | 56163 | 2026-12-28T21:30:00Z |
| `KXNFLGAME-26DEC27SFKC-KC` | Kansas City wins | 0.41 | 0.4 | 0.41 | 36936.12 | 142263 | 2026-12-29T21:25:00Z |
| `KXNFLGAME-26DEC27NENYJ-NE` | New England wins | 0.43 | 0.41 | 0.43 | 31145.79 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLGAME-26DEC27SFKC-SF` | San Francisco wins | 0.6 | 0.59 | 0.59 | 31081.74 | 142263 | 2026-12-29T21:25:00Z |
| `KXNFLGAME-26DEC27NENYJ-NYJ` | New York J wins | 0.58 | 0.56 | 0.56 | 30585.51 | 129963 | 2026-12-29T18:00:00Z |
| `KXNBAGAME-26DEC27ATLSAS-SAS` | San Antonio wins | 1.0 | 0.99 | 0.99 | 28329.39 | 151563 | 2026-12-30T00:00:00Z |
| `KXNBAGAME-26DEC27ATLSAS-ATL` | Atlanta wins | 0.01 | 0.0 | 0.02 | 24922.42 | 151563 | 2026-12-30T00:00:00Z |
| `KXNCAAFGAME-26DEC26UVANW-UVA` | Virginia wins | 0.44 | 0.42 | 0.42 | 21481.63 | 39963 | 2026-12-28T17:00:00Z |
| `KXNBAGAME-26DEC27BKNNYK-BKN` | Brooklyn wins | 1.0 | 0.0 | 0.01 | 21159.5 | 147963 | 2026-12-29T23:00:00Z |
| `KXNCAAFGAME-26DEC26UVANW-NW` | Northwestern wins | 0.58 | 0.56 | 0.56 | 21140.79 | 39963 | 2026-12-28T17:00:00Z |
| `KXNBAGAME-26DEC27WASCLE-WAS` | Washington wins | 1.0 | 0.0 | 0.01 | 20433.87 | 147963 | 2026-12-29T23:00:00Z |
| `KXNBAGAME-26DEC27BKNNYK-NYK` | New York wins | 1.0 | 0.0 | 0.99 | 20041.51 | 147963 | 2026-12-29T23:00:00Z |
| `KXNBAGAME-26DEC27CHAMIA-MIA` | Miami wins | 0.35 | 0.0 | 0.35 | 19007.84 | 147963 | 2026-12-29T23:00:00Z |
| `KXNBAGAME-26DEC27CHAMIA-CHA` | Charlotte wins | 1.0 | 0.0 | 0.99 | 18494.13 | 147963 | 2026-12-29T23:00:00Z |
| `KXNBAGAME-26DEC27UTASAC-SAC` | Sacramento wins | 1.0 | 0.0 | 0.01 | 18314.27 | 147963 | 2026-12-29T23:00:00Z |
| `KXNBAGAME-26DEC27MILORL-MIL` | Milwaukee wins | 1.0 | 0.0 | 0.01 | 16879.99 | 147963 | 2026-12-29T23:00:00Z |
| `KXNBAGAME-26DEC27WASCLE-CLE` | Cleveland wins | 1.0 | 0.0 | 0.99 | 16479.55 | 147963 | 2026-12-29T23:00:00Z |
| `KXNFLGAME-26DEC28NYGDET-NYG` | New York G wins | 0.27 | 0.26 | 0.27 | 16018.83 | 242463 | 2026-12-31T01:15:00Z |
| `KXNBAGAME-26DEC27MILORL-ORL` | Orlando wins | 1.0 | 0.0 | 0.99 | 15737.06 | 147963 | 2026-12-29T23:00:00Z |
| `KXNFLGAME-26DEC28NYGDET-DET` | Detroit wins | 0.74 | 0.73 | 0.73 | 14956.83 | 242463 | 2026-12-31T01:15:00Z |
| `KXNBAGAME-26DEC27UTASAC-UTA` | Utah wins | 1.0 | 0.0 | 0.99 | 14691.15 | 147963 | 2026-12-29T23:00:00Z |
| `KXNBAGAME-26DEC27PORDET-POR` | Portland wins | 0.03 | 0.02 | 0.03 | 12882.25 | 151563 | 2026-12-30T00:00:00Z |
| `KXNBAGAME-26DEC27PHILAC-LAC` | Los Angeles C wins | 0.19 | 0.18 | 0.19 | 12190.99 | 158763 | 2026-12-30T02:00:00Z |
| `KXNBAGAME-26DEC27PORDET-DET` | Detroit wins | 0.98 | 0.97 | 0.97 | 11051.36 | 151563 | 2026-12-30T00:00:00Z |
| `KXNBAGAME-26DEC27PHILAC-PHI` | Philadelphia wins | 0.81 | 0.8 | 0.81 | 10653.04 | 158763 | 2026-12-30T02:00:00Z |
| `KXNBAGAME-26DEC27MEMLAL-LAL` | Los Angeles L wins | 0.54 | 0.53 | 0.54 | 8243.09 | 158763 | 2026-12-30T02:00:00Z |
| `KXNBAGAME-26DEC27MEMLAL-MEM` | Memphis wins | 0.48 | 0.47 | 0.47 | 8039.84 | 158763 | 2026-12-30T02:00:00Z |
| `KXNCAAFGAME-26DEC28ARMYVT-VT` | Virginia Tech wins | 0.39 | 0.38 | 0.38 | 7224.8 | 219963 | 2026-12-30T19:00:00Z |
| `KXNCAAFGAME-26DEC28ARMYVT-ARMY` | Army wins | 0.62 | 0.61 | 0.61 | 6878.67 | 219963 | 2026-12-30T19:00:00Z |
| `KXNCAAFGAME-26DEC28DUKEARIZ-ARIZ` | Arizona wins | 0.76 | 0.75 | 0.75 | 5831.03 | 230763 | 2026-12-30T22:00:00Z |
| `KXNCAAFGAME-26DEC28DUKEARIZ-DUKE` | Duke wins | 0.24 | 0.23 | 0.24 | 5619.86 | 230763 | 2026-12-30T22:00:00Z |
| `KXNCAAFGAME-27JAN01IOWAND-ND` | Notre Dame wins | 0.77 | 0.76 | 0.77 | 5449.69 | 558363 | 2027-01-03T17:00:00Z |
| `KXNFLGAME-27JAN03BUFMIA-MIA` | Miami wins | 0.1 | 0.09 | 0.1 | 5402.05 | 734763 | 2027-01-05T18:00:00Z |
| `KXNCAAFGAME-27JAN01TEXWAKE-WAKE` | Wake Forest wins | 1.0 | 0.37 | 0.38 | 5278.69 | 587163 | 2027-01-04T01:00:00Z |
| `KXNFLGAME-26DEC27CARPIT-PIT` | Pittsburgh wins | 0.41 | 0.4 | 0.4 | 5006.41 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLGAME-26DEC27CARPIT-CAR` | Carolina wins | 0.6 | 0.59 | 0.59 | 4277.73 | 129963 | 2026-12-29T18:00:00Z |
| `KXNCAAFGAME-27JAN01IOWAND-IOWA` | Iowa wins | 0.24 | 0.23 | 0.24 | 3549.33 | 558363 | 2027-01-03T17:00:00Z |
| `KXNCAAMBGAME-26DEC30CVSTWIU-CVST` | Culver-Stockton wins | 0.02 | 0.01 | 0.01 | 3047.38 | 392763 | 2027-01-01T19:00:00Z |
| `KXNFLGAME-27JAN03BUFMIA-BUF` | Buffalo wins | 0.91 | 0.9 | 0.91 | 3041.2 | 734763 | 2027-01-05T18:00:00Z |
| `KXNBAGAME-26DEC27INDDEN-IND` | Indiana wins | 0.12 | 0.11 | 0.11 | 2975.82 | 155163 | 2026-12-30T01:00:00Z |
| `KXNFLGAME-27JAN03PHISF-SF` | San Francisco wins | 0.92 | 0.91 | 0.92 | 2353.22 | 761163 | 2027-01-06T01:20:00Z |
| `KXNCAAFGAME-27JAN01TEXWAKE-TEX` | Texas wins | 0.63 | 0.6 | 0.61 | 2285.61 | 587163 | 2027-01-04T01:00:00Z |
| `KXNFLGAME-26DEC27CLEBAL-CLE` | Cleveland wins | 0.39 | 0.38 | 0.39 | 2186.48 | 129963 | 2026-12-29T18:00:00Z |
| `KXNBAGAME-26DEC27INDDEN-DEN` | Denver wins | 0.89 | 0.88 | 0.88 | 2165.2 | 155163 | 2026-12-30T01:00:00Z |
| `KXNBAGAME-26DEC27MINGSW-GSW` | Golden State wins | 0.52 | 0.51 | 0.53 | 2117.35 | 156963 | 2026-12-30T01:30:00Z |
| `KXNFLGAME-26DEC27TBATL-ATL` | Atlanta wins | 0.4 | 0.38 | 0.38 | 2105.73 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLGAME-26DEC27CLEBAL-BAL` | Baltimore wins | 0.61 | 0.6 | 0.61 | 2056.1 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLGAME-27JAN03PHISF-PHI` | Philadelphia wins | 0.1 | 0.09 | 0.1 | 1938.05 | 761163 | 2027-01-06T01:20:00Z |
| `KXNCAAMBGAME-26DEC30CVSTWIU-WIU` | Western Illinois wins | 0.99 | 0.98 | 0.98 | 1917.65 | 392763 | 2027-01-01T19:00:00Z |
| `KXNFLGAME-26DEC31BALCIN-BAL` | Baltimore wins | 0.23 | 0.22 | 0.23 | 1648.3 | 501663 | 2027-01-03T01:15:00Z |
| `KXNFLGAME-26DEC31BALCIN-CIN` | Cincinnati wins | 0.78 | 0.77 | 0.78 | 1558.97 | 501663 | 2027-01-03T01:15:00Z |
| `KXNCAAFGAME-26DEC30MIAUTAH-MIA` | Miami (FL) wins | 0.51 | 0.5 | 0.51 | 1551.76 | 412563 | 2027-01-02T00:30:00Z |
| `KXNCAAFGAME-26DEC30MIAUTAH-UTAH` | Utah wins | 0.5 | 0.49 | 0.49 | 1447.16 | 412563 | 2027-01-02T00:30:00Z |

## Player props — top 40 by open interest (price USD × seconds-to-close)

| Ticker | Market | YES ask $ | YES bid $ | Last $ | OI | Sec to close | Close (UTC) |
|---|---|---:|---:|---:|---:|---:|---|
| `KXNBAPTS-26DEC27WASCLE-WASADAVIS23-35` | Anthony Davis: 35+ points | 1.0 | 0.0 | 0.01 | 1200 | 147963 | 2026-12-29T23:00:00Z |
| `KXNBAPTS-26DEC27UTASAC-UTALMARKKANEN23-35` | Lauri Markkanen: 35+ points | 1.0 | 0.0 | 0.01 | 440 | 147963 | 2026-12-29T23:00:00Z |
| `KXNBAPTS-26DEC27BKNNYK-NYKKTOWNS32-35` | Karl-Anthony Towns: 35+ points | 1.0 | 0.0 | 0.01 | 417.89 | 147963 | 2026-12-29T23:00:00Z |
| `KXNBAPTS-26DEC27WASCLE-CLEJHARDEN1-35` | James Harden: 35+ points | 1.0 | 0.0 | 0.01 | 331.17 | 147963 | 2026-12-29T23:00:00Z |
| `KXNRA-SEEDP001-PROP` | Robin Sample 1 over 24.0 points (SEED synthetic) **(SEED synthetic)** | 0.54 | 0.48 | 0.51 | 120 | 65163 | 2026-12-29T00:00:00Z |
| `KXNRA-SEEDP002-PROP` | Alex Fiction 2 over 22.0 points (SEED synthetic) **(SEED synthetic)** | 0.54 | 0.48 | 0.51 | 120 | 65163 | 2026-12-29T00:00:00Z |
| `KXNRA-SEEDP025-PROP` | Jamie Example 25 over 23.0 points (SEED synthetic) **(SEED synthetic)** | 0.54 | 0.48 | 0.51 | 120 | 65163 | 2026-12-29T00:00:00Z |
| `KXNRA-SEEDP026-PROP` | Casey Armchair 26 over 24.0 points (SEED synthetic) **(SEED synthetic)** | 0.54 | 0.48 | 0.51 | 120 | 65163 | 2026-12-29T00:00:00Z |
| `KXNFLTD-26DEC27SFKC-SFJCOWING4-1` | Jacob Cowing: 1+ touchdowns | 0.07 | 0.02 | 0.08 | 20 | 142263 | 2026-12-29T21:25:00Z |
| `KXNBAAST-26DEC27UTASAC-SACDSABONIS11-10` | Domantas Sabonis: 10+ assists | 1.0 | 0.0 | 0.03 | 20 | 147963 | 2026-12-29T23:00:00Z |
| `KXNBAPTS-26DEC27CHAMIA-CHAGALLEN8-30` | Grayson Allen: 30+ points | 0.01 | 0.0 | 0.05 | 20 | 147963 | 2026-12-29T23:00:00Z |
| `KXNBAREB-26DEC27BKNNYK-BKNJRANDLE30-12` | Julius Randle: 12+ rebounds | 0.01 | 0.0 | 0.02 | 20 | 147963 | 2026-12-29T23:00:00Z |
| `KXNFLRECYDS-26DEC26CININD-CINSPERINE34-20` | Samaje Perine: 20+ receiving yards | 1.0 | 0.0 | 0.96 | 10 | 56163 | 2026-12-28T21:30:00Z |
| `KXNFLRECYDS-26DEC26CININD-CINSPERINE34-10` | Samaje Perine: 10+ receiving yards | 1.0 | 0.0 | 0.01 | 10 | 56163 | 2026-12-28T21:30:00Z |
| `KXNBAAST-26DEC27UTASAC-UTAKGEORGE3-14` | Keyonte George: 14+ assists | 1.0 | 0.0 | 0.88 | 10 | 147963 | 2026-12-29T23:00:00Z |
| `KXNBAPTS-26DEC27CHAMIA-MIAKTHOMPSON11-25` | Klay Thompson: 25+ points | 0.01 | 0.0 | 0.03 | 10 | 147963 | 2026-12-29T23:00:00Z |
| `KXNBAPTS-26DEC27UTASAC-SACDSABONIS11-30` | Domantas Sabonis: 30+ points | 1.0 | 0.0 | 0.05 | 10 | 147963 | 2026-12-29T23:00:00Z |
| `KXNBAREB-26DEC27BKNNYK-NYKJBRUNSON11-8` | Jalen Brunson: 8+ rebounds | 0.01 | 0.0 | 0.03 | 10 | 147963 | 2026-12-29T23:00:00Z |
| `KXNBAREB-26DEC27ATLSAS-ATLJLANDALE31-8` | Jock Landale: 8+ rebounds | 0.38 | 0.26 | 0.39 | 10 | 151563 | 2026-12-30T00:00:00Z |
| `KXNBAREB-26DEC27ATLSAS-ATLJLANDALE31-6` | Jock Landale: 6+ rebounds | 0.73 | 0.71 | 0.8 | 10 | 151563 | 2026-12-30T00:00:00Z |
| `KXNFL1HTD-26DEC27CLEBAL-CLEQJUDKINS10-1` | Quinshon Judkins: 1+ 1st Half Touchdowns | 1.0 | 0.01 | 0.0 | 0 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLRECPROT-26DEC27CLEBAL-CLEQJUDKINS10-5` | Quinshon Judkins: 5+ receptions (Protected) | 1.0 | 0.01 | 0.0 | 0 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLRECPROT-26DEC27CLEBAL-CLEQJUDKINS10-4` | Quinshon Judkins: 4+ receptions (Protected) | 1.0 | 0.01 | 0.0 | 0 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLRECPROT-26DEC27CLEBAL-CLEQJUDKINS10-3` | Quinshon Judkins: 3+ receptions (Protected) | 1.0 | 0.01 | 0.0 | 0 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLRECPROT-26DEC27CLEBAL-CLEQJUDKINS10-2` | Quinshon Judkins: 2+ receptions (Protected) | 1.0 | 0.01 | 0.0 | 0 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLRECPROT-26DEC27CLEBAL-CLEKCONCEPCION1-9` | KC Concepcion Jr.: 9+ receptions (Protected) | 1.0 | 0.01 | 0.0 | 0 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLRECPROT-26DEC27CLEBAL-CLEKCONCEPCION1-8` | KC Concepcion Jr.: 8+ receptions (Protected) | 1.0 | 0.01 | 0.0 | 0 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLRECPROT-26DEC27CLEBAL-CLEKCONCEPCION1-7` | KC Concepcion Jr.: 7+ receptions (Protected) | 1.0 | 0.01 | 0.0 | 0 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLRECPROT-26DEC27CLEBAL-CLEKCONCEPCION1-6` | KC Concepcion Jr.: 6+ receptions (Protected) | 1.0 | 0.01 | 0.0 | 0 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLRECPROT-26DEC27CLEBAL-CLEKCONCEPCION1-5` | KC Concepcion Jr.: 5+ receptions (Protected) | 1.0 | 0.01 | 0.0 | 0 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLRECPROT-26DEC27CLEBAL-CLEKCONCEPCION1-4` | KC Concepcion Jr.: 4+ receptions (Protected) | 1.0 | 0.01 | 0.0 | 0 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLRECPROT-26DEC27CLEBAL-CLEKCONCEPCION1-3` | KC Concepcion Jr.: 3+ receptions (Protected) | 1.0 | 0.01 | 0.0 | 0 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLRECPROT-26DEC27CLEBAL-CLEKCONCEPCION1-2` | KC Concepcion Jr.: 2+ receptions (Protected) | 1.0 | 0.01 | 0.0 | 0 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLRECPROT-26DEC27CLEBAL-CLEKCONCEPCION1-10` | KC Concepcion Jr.: 10+ receptions (Protected) | 1.0 | 0.01 | 0.0 | 0 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLREC-26DEC27CLEBAL-CLEQJUDKINS10-5` | Quinshon Judkins: 5+ receptions | 1.0 | 0.01 | 0.0 | 0 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLREC-26DEC27CLEBAL-CLEQJUDKINS10-4` | Quinshon Judkins: 4+ receptions | 1.0 | 0.01 | 0.0 | 0 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLREC-26DEC27CLEBAL-CLEQJUDKINS10-3` | Quinshon Judkins: 3+ receptions | 0.0 | 0.0 | 0.0 | 0 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLREC-26DEC27CLEBAL-CLEQJUDKINS10-2` | Quinshon Judkins: 2+ receptions | 0.0 | 0.0 | 0.0 | 0 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLREC-26DEC27CLEBAL-CLEKCONCEPCION1-9` | KC Concepcion Jr.: 9+ receptions | 0.0 | 0.0 | 0.0 | 0 | 129963 | 2026-12-29T18:00:00Z |
| `KXNFLREC-26DEC27CLEBAL-CLEKCONCEPCION1-8` | KC Concepcion Jr.: 8+ receptions | 0.0 | 0.0 | 0.0 | 0 | 129963 | 2026-12-29T18:00:00Z |

## Kalshi demo universe by category (all stored markets, top 20)

| Category | Markets |
|---|---:|
| NBA | 13107 |
| Other | 11500 |
| NFL | 5529 |
| NCAA Men's Basketball | 664 |
| NCAA Football | 633 |
| NCAA Women's Basketball | 631 |
| NHL | 422 |
| Crypto | 355 |
| Esports | 271 |
| Weather | 120 |
| Baseball | 63 |
| Soccer | 51 |
| Intl Hockey | 50 |
| Intl Basketball | 45 |
| Cricket | 18 |
| Mentions | 8 |
| Culture | 3 |
| Perps/Futures | 2 |

_Generated read-only from `data/savehumanity.db` by `savehumanity/session_research__sh_a2c5714d.py`; payload `data/session_research_payload__sh_a2c5714d.json`._

# Weather METAR Recovery, Parlay Gaussian Copula & Schedule Fatigue (sh5d9766f0)

- **Session:** `arena/5d9766f0-savehumanity` | **Generated:** `2026-12-26T22:21:34.128919+00:00`

## 1. Live NWS Observations & METAR RMK T-Group Recovery (2026-12-26)

Verified catch: **KDEN** JSON returned `temperature.value = null (QC=Z)` while the raw METAR string in the *same* API response contained `T00611167` (**+6.1°C / 42.98°F**, dewpoint **-16.7°C**).

| Station | Timestamp | JSON Temp | METAR 0.1°C | METAR °F | Wind | Altimeter | SLP | Recovered? |
|---|---|---|---|---|---|---|---|---|
| `KDEN` | `2026-12-26T20:53:00+00:00` | None (QC=Z) | **6.1°C** | 42.98°F | 300 7kt | 30.28 | 1025.0 hPa | True |
| `KNYC` | `2026-12-26T19:51:00+00:00` | 7.8 (QC=V) | **7.8°C** | 46.04°F | VRB 4kt | 30.31 | 1025.6 hPa | False |

- Archived observations (`sh8b3f2a9c_510c1949_weather_observations.jsonl`): 9/17 ok across 8 stations (KDEN, KDFW, KIAH, KLAX, KMIA, KNYC, KORD, KSFO); null JSON temps recovered via METAR: 0.
- Archived forecasts (`sh8b3f2a9c_ef410d93_weather_forecasts.jsonl`): 8/16 ok; errors: `{'URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>': 8}`.

## 2. Parlay Pricing: Gaussian Copula vs Naive Product

Same-game positive correlation (rho > 0) INCREASES joint hit probability above the naive product (e.g., team wins + star player scores over). Negative correlation (e.g., opposing players or under + high-scoring star) DECREASES joint hit probability. Always price with measured rho alongside naive product.

### Scenario: `2-leg_9of10_laplace` (market=$0.68)

| ρ | Naive Πp | Copula P | Δ (C−N) | Ratio | Fee Est | Naive EV | Copula EV |
|---|---|---|---|---|---|---|---|
| -0.2000 | 0.694389 | **0.681100** | -0.013289 | 0.9809× | $0.02 | $-0.0056 | **$-0.0189** |
| -0.1216 | 0.694389 | **0.685213** | -0.009176 | 0.9868× | $0.02 | $-0.0056 | **$-0.0148** |
| +0.0000 | 0.694389 | **0.694389** | +0.000000 | 1.0000× | $0.02 | $-0.0056 | **$-0.0056** |
| +0.1000 | 0.694389 | **0.700926** | +0.006537 | 1.0094× | $0.02 | $-0.0056 | **$+0.0009** |
| +0.2000 | 0.694389 | **0.708063** | +0.013674 | 1.0197× | $0.02 | $-0.0056 | **$+0.0081** |
| +0.3000 | 0.694389 | **0.715843** | +0.021454 | 1.0309× | $0.02 | $-0.0056 | **$+0.0158** |
| +0.4500 | 0.694389 | **0.728904** | +0.034515 | 1.0497× | $0.02 | $-0.0056 | **$+0.0289** |

### Scenario: `3-leg_9of10_laplace` (market=$0.56)

| ρ | Naive Πp | Copula P | Δ (C−N) | Ratio | Fee Est | Naive EV | Copula EV |
|---|---|---|---|---|---|---|---|
| -0.2000 | 0.578634 | **0.545863** | -0.032772 | 0.9434× | $0.02 | $-0.0014 | **$-0.0341** |
| -0.1216 | 0.578634 | **0.557137** | -0.021497 | 0.9628× | $0.02 | $-0.0014 | **$-0.0229** |
| +0.0000 | 0.578634 | **0.578634** | +0.000000 | 1.0000× | $0.02 | $-0.0014 | **$-0.0014** |
| +0.1000 | 0.578634 | **0.594515** | +0.015880 | 1.0274× | $0.02 | $-0.0014 | **$+0.0145** |
| +0.2000 | 0.578634 | **0.610938** | +0.032304 | 1.0558× | $0.02 | $-0.0014 | **$+0.0309** |
| +0.3000 | 0.578634 | **0.627965** | +0.049331 | 1.0853× | $0.02 | $-0.0014 | **$+0.0480** |
| +0.4500 | 0.578634 | **0.654954** | +0.076320 | 1.1319× | $0.02 | $-0.0014 | **$+0.0750** |

### Scenario: `4-leg_9of10_laplace` (market=$0.46)

| ρ | Naive Πp | Copula P | Δ (C−N) | Ratio | Fee Est | Naive EV | Copula EV |
|---|---|---|---|---|---|---|---|
| -0.2000 | 0.482176 | **0.428938** | -0.053238 | 0.8896× | $0.02 | $+0.0022 | **$-0.0511** |
| -0.1216 | 0.482176 | **0.450437** | -0.031738 | 0.9342× | $0.02 | $+0.0022 | **$-0.0296** |
| +0.0000 | 0.482176 | **0.482176** | +0.000000 | 1.0000× | $0.02 | $+0.0022 | **$+0.0022** |
| +0.1000 | 0.482176 | **0.508038** | +0.025862 | 1.0536× | $0.02 | $+0.0022 | **$+0.0280** |
| +0.2000 | 0.482176 | **0.533718** | +0.051542 | 1.1069× | $0.02 | $+0.0022 | **$+0.0537** |
| +0.3000 | 0.482176 | **0.559449** | +0.077273 | 1.1603× | $0.02 | $+0.0022 | **$+0.0794** |
| +0.4500 | 0.482176 | **0.598805** | +0.116629 | 1.2419× | $0.02 | $+0.0022 | **$+0.1188** |

### Scenario: `3-leg_shrunk_72pct` (market=$0.36)

| ρ | Naive Πp | Copula P | Δ (C−N) | Ratio | Fee Est | Naive EV | Copula EV |
|---|---|---|---|---|---|---|---|
| -0.2000 | 0.373248 | **0.321062** | -0.052185 | 0.8602× | $0.02 | $-0.0068 | **$-0.0589** |
| -0.1216 | 0.373248 | **0.340763** | -0.032485 | 0.9130× | $0.02 | $-0.0068 | **$-0.0392** |
| +0.0000 | 0.373248 | **0.373248** | +0.000000 | 1.0000× | $0.02 | $-0.0068 | **$-0.0068** |
| +0.1000 | 0.373248 | **0.397526** | +0.024278 | 1.0650× | $0.02 | $-0.0068 | **$+0.0175** |
| +0.2000 | 0.373248 | **0.421614** | +0.048366 | 1.1296× | $0.02 | $-0.0068 | **$+0.0416** |
| +0.3000 | 0.373248 | **0.445820** | +0.072572 | 1.1944× | $0.02 | $-0.0068 | **$+0.0658** |
| +0.4500 | 0.373248 | **0.483100** | +0.109852 | 1.2943× | $0.02 | $-0.0068 | **$+0.1031** |

### Scenario: `2-leg_same_game_coinflip` (market=$0.31)

| ρ | Naive Πp | Copula P | Δ (C−N) | Ratio | Fee Est | Naive EV | Copula EV |
|---|---|---|---|---|---|---|---|
| -0.2000 | 0.302500 | **0.269263** | -0.033238 | 0.8901× | $0.02 | $-0.0275 | **$-0.0607** |
| -0.1216 | 0.302500 | **0.282413** | -0.020088 | 0.9336× | $0.02 | $-0.0275 | **$-0.0476** |
| +0.0000 | 0.302500 | **0.302500** | +0.000000 | 1.0000× | $0.02 | $-0.0275 | **$-0.0275** |
| +0.1000 | 0.302500 | **0.318204** | +0.015704 | 1.0519× | $0.02 | $-0.0275 | **$-0.0118** |
| +0.2000 | 0.302500 | **0.334089** | +0.031589 | 1.1044× | $0.02 | $-0.0275 | **$+0.0041** |
| +0.3000 | 0.302500 | **0.350329** | +0.047829 | 1.1581× | $0.02 | $-0.0275 | **$+0.0203** |
| +0.4500 | 0.302500 | **0.375829** | +0.073329 | 1.2424× | $0.02 | $-0.0275 | **$+0.0458** |

## 3. Schedule Fatigue & Travel Distance (NBA 2026-12-25 & 2026-12-26)

- Arenas loaded: **30** (note: approximate coords flagged for manual verification).
- Games analyzed: **13** ({'2026-12-25': 3, '2026-12-26': 6, '2026-12-27': 4}).
- Avg away→home distance: **1211.0 mi** | Max: **2389.6 mi**.
- League max arena pair: **MIA ↔ POR** (2704.3 mi).
- Back-to-back instances detected: **0**.

| Date | Matchup | Arena | Distance (mi) | Away B2B | Home B2B |
|---|---|---|---|---|---|
| 2026-12-25 | SAS@NYK | Madison Square Garden | 1580.2 | False | False |
| 2026-12-25 | MIA@BOS | TD Garden | 1257.5 | False | False |
| 2026-12-25 | PHI@LAL | Crypto.com Arena | 2389.6 | False | False |
| 2026-12-26 | OKC@MIN | Target Center | 694.3 | False | False |
| 2026-12-26 | DEN@GSW | Chase Center | 944.8 | False | False |
| 2026-12-26 | POR@WAS | Capital One Arena | 2347.7 | False | False |
| 2026-12-26 | CHA@ATL | State Farm Arena | 226.5 | False | False |
| 2026-12-26 | IND@UTA | Delta Center | 1354.2 | False | False |
| 2026-12-26 | NOP@BKN | Barclays Center | 1169.0 | False | False |
| 2026-12-27 | TOR@ORL | Kia Center | 1049.5 | False | False |
| 2026-12-27 | DET@CHI | United Center | 238.8 | False | False |
| 2026-12-27 | PHX@DAL | American Airlines Center | 883.5 | False | False |
| 2026-12-27 | MEM@LAC | Intuit Dome | 1606.9 | False | False |

# TRADE ANALYSIS & STRATEGY RESEARCH — arena/9d216590

_Captured 2026-12-28T06:31:22.632381Z (epoch 1798439482.632381 s). Session: `arena/9d216590-savehumanity`._

> **READ-ONLY Kalshi DEMO RESEARCH — 0 orders placed.**  Live demo attempt state: **KALSHI_DEMO_LIVE_PARTIAL**. Authentication and public market reads are reported separately; no official sports provenance is implied.

This report is branch-local evidence for integration review. It does not modify the canonical database, dashboard, ledger, or shared reports.

## Capture and provenance

| Field | Value |
|---|---|
| Mode | live_demo |
| Data class | KALSHI_DEMO_LIVE_PARTIAL |
| Authenticated | True |
| Authentication attempted | True |
| Signing key type | ed25519 |
| Unique markets | 4558 |
| Nonzero-price markets | 1659 |
| Zero/unpriced markets | 2899 |
| Parseable close times (including past) | 4558 |
| Nonnegative seconds-to-close | 4552 |
| Negative seconds-to-close | 6 |
| Missing close times | 0 |
| Invalid close times | 0 |
| Repeated tick rows | 0 |
| Capture count | 1 |
| Captures with rows | 1 |
| Empty captures | 0 |
| Distinct capture epochs | 1 |
| Capture window first UTC | — |
| Capture window last UTC | — |
| Listings truncated | 2 |
| Targeted series candidates | 21 |
| Orders placed | 0 |
| Official sports provenance verified | False |
_Close-time quality: negative seconds-to-close values are retained for audit but are not counted as nonnegative time-to-close observations. Missing and invalid values are counted separately; no close time is inferred._

## Portfolio read summary (demo only; raw account state withheld)

| Component | Safe summary |
|---|---|
| Balance payload | received; amounts withheld |
| Position rows returned | 74 event + 102 market rows; pre-existing account state |
| Resting order rows returned | 5 rows; pre-existing account state |
| Session attribution | 0 orders placed by this capture; prior rows are not session performance |
_Raw balances, position/order tickers, prices, exposures, PnL, and account identifiers are deliberately withheld. Counts are returned payload rows, not complete account totals. Use the authenticated private integration view for portfolio performance._

## Market coverage by category

| Category (heuristic) | Markets | Nonzero price | Zero/unpriced | Median sec to close | Min sec | Max sec |
|---|---|---|---|---|---|---|
| Crypto | 406 | 1 | 405 | 36817.4 | 817.368 | 80857.368 |
| NBA | 1197 | 273 | 924 | 332917.4 | 237517.368 | 750517.368 |
| NCAA Football | 68 | 40 | 28 | 329317.4 | 217717.368 | 1447117.368 |
| NCAA Men's Basketball | 399 | 116 | 283 | 332917.4 | 210517.368 | 502117.368 |
| NCAA Women's Basketball | 334 | 5 | 329 | 410317.4 | 214117.368 | 502117.368 |
| NFL | 115 | 42 | 73 | 499417.4 | 80857.368 | 21896917.368 |
| Other | 1919 | 1182 | 737 | 412117.4 | -1882.632 | 5992117.368 |
| Weather | 120 | 0 | 120 | 59257.4 | 30457.368 | 73657.368 |

## Price USD and time in seconds — captured markets

| Ticker | Category | Title | Yes bid $ | Yes ask $ | Mid $ | Last $ | Captured epoch s | Seconds to close | OI |
|---|---|---|---|---|---|---|---|---|---|
| KXBTCTHRESHOLD-28DEC26-ABOVE | Crypto | Where will Bitcoin end today? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 80857.368 | 0 |
| KXBTCTHRESHOLD-28DEC26-BELOW | Crypto | Where will Bitcoin end today? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 80857.368 | 0 |
| KXBTCTHRESHOLD-28DEC26-BETWEEN | Crypto | Where will Bitcoin end today? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 80857.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280145-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:30AM EST to 1:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280145-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:30AM EST to 1:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280145-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:30AM EST to 1:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280145-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:30AM EST to 1:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280145-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:30AM EST to 1:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280200-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:45AM EST to 2:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 1717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280200-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:45AM EST to 2:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 1717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280200-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:45AM EST to 2:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 1717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280200-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:45AM EST to 2:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 1717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280200-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:45AM EST to 2:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 1717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280215-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:00AM EST to 2:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 2617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280215-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:00AM EST to 2:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 2617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280215-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:00AM EST to 2:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 2617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280215-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:00AM EST to 2:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 2617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280215-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:00AM EST to 2:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 2617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280230-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:15AM EST to 2:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 3517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280230-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:15AM EST to 2:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 3517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280230-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:15AM EST to 2:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 3517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280230-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:15AM EST to 2:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 3517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280230-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:15AM EST to 2:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 3517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280245-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:30AM EST to 2:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 4417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280245-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:30AM EST to 2:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 4417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280245-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:30AM EST to 2:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 4417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280245-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:30AM EST to 2:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 4417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280245-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:30AM EST to 2:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 4417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280300-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:45AM EST to 3:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 5317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280300-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:45AM EST to 3:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 5317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280300-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:45AM EST to 3:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 5317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280300-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:45AM EST to 3:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 5317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280300-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:45AM EST to 3:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 5317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280315-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:00AM EST to 3:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 6217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280315-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:00AM EST to 3:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 6217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280315-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:00AM EST to 3:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 6217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280315-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:00AM EST to 3:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 6217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280315-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:00AM EST to 3:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 6217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280330-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:15AM EST to 3:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 7117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280330-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:15AM EST to 3:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 7117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280330-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:15AM EST to 3:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 7117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280330-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:15AM EST to 3:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 7117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280330-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:15AM EST to 3:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 7117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280345-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:30AM EST to 3:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 8017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280345-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:30AM EST to 3:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 8017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280345-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:30AM EST to 3:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 8017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280345-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:30AM EST to 3:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 8017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280345-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:30AM EST to 3:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 8017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280400-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:45AM EST to 4:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 8917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280400-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:45AM EST to 4:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 8917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280400-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:45AM EST to 4:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 8917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280400-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:45AM EST to 4:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 8917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280400-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:45AM EST to 4:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 8917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280415-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:00AM EST to 4:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 9817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280415-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:00AM EST to 4:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 9817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280415-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:00AM EST to 4:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 9817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280415-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:00AM EST to 4:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 9817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280415-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:00AM EST to 4:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 9817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280430-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:15AM EST to 4:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 10717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280430-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:15AM EST to 4:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 10717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280430-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:15AM EST to 4:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 10717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280430-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:15AM EST to 4:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 10717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280430-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:15AM EST to 4:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 10717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280445-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:30AM EST to 4:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 11617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280445-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:30AM EST to 4:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 11617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280445-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:30AM EST to 4:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 11617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280445-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:30AM EST to 4:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 11617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280445-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:30AM EST to 4:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 11617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280500-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:45AM EST to 5:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 12517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280500-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:45AM EST to 5:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 12517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280500-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:45AM EST to 5:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 12517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280500-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:45AM EST to 5:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 12517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280500-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:45AM EST to 5:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 12517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280515-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:00AM EST to 5:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 13417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280515-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:00AM EST to 5:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 13417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280515-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:00AM EST to 5:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 13417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280515-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:00AM EST to 5:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 13417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280515-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:00AM EST to 5:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 13417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280530-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:15AM EST to 5:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 14317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280530-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:15AM EST to 5:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 14317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280530-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:15AM EST to 5:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 14317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280530-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:15AM EST to 5:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 14317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280530-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:15AM EST to 5:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 14317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280545-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:30AM EST to 5:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 15217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280545-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:30AM EST to 5:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 15217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280545-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:30AM EST to 5:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 15217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280545-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:30AM EST to 5:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 15217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280545-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:30AM EST to 5:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 15217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280600-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:45AM EST to 6:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 16117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280600-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:45AM EST to 6:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 16117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280600-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:45AM EST to 6:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 16117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280600-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:45AM EST to 6:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 16117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280600-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:45AM EST to 6:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 16117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280615-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:00AM EST to 6:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 17017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280615-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:00AM EST to 6:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 17017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280615-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:00AM EST to 6:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 17017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280615-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:00AM EST to 6:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 17017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280615-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:00AM EST to 6:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 17017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280630-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:15AM EST to 6:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 17917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280630-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:15AM EST to 6:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 17917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280630-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:15AM EST to 6:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 17917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280630-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:15AM EST to 6:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 17917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280630-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:15AM EST to 6:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 17917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280645-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:30AM EST to 6:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 18817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280645-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:30AM EST to 6:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 18817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280645-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:30AM EST to 6:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 18817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280645-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:30AM EST to 6:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 18817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280645-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:30AM EST to 6:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 18817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280700-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:45AM EST to 7:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 19717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280700-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:45AM EST to 7:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 19717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280700-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:45AM EST to 7:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 19717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280700-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:45AM EST to 7:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 19717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280700-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:45AM EST to 7:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 19717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280715-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:00AM EST to 7:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 20617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280715-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:00AM EST to 7:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 20617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280715-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:00AM EST to 7:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 20617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280715-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:00AM EST to 7:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 20617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280715-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:00AM EST to 7:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 20617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280730-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:15AM EST to 7:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 21517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280730-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:15AM EST to 7:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 21517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280730-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:15AM EST to 7:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 21517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280730-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:15AM EST to 7:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 21517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280730-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:15AM EST to 7:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 21517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280745-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:30AM EST to 7:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 22417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280745-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:30AM EST to 7:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 22417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280745-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:30AM EST to 7:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 22417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280745-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:30AM EST to 7:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 22417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280745-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:30AM EST to 7:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 22417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280800-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:45AM EST to 8:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 23317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280800-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:45AM EST to 8:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 23317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280800-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:45AM EST to 8:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 23317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280800-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:45AM EST to 8:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 23317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280800-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:45AM EST to 8:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 23317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280815-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:00AM EST to 8:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 24217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280815-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:00AM EST to 8:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 24217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280815-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:00AM EST to 8:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 24217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280815-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:00AM EST to 8:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 24217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280815-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:00AM EST to 8:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 24217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280830-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:15AM EST to 8:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 25117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280830-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:15AM EST to 8:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 25117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280830-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:15AM EST to 8:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 25117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280830-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:15AM EST to 8:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 25117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280830-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:15AM EST to 8:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 25117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280845-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:30AM EST to 8:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 26017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280845-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:30AM EST to 8:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 26017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280845-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:30AM EST to 8:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 26017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280845-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:30AM EST to 8:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 26017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280845-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:30AM EST to 8:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 26017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280900-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:45AM EST to 9:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 26917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280900-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:45AM EST to 9:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 26917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280900-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:45AM EST to 9:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 26917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280900-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:45AM EST to 9:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 26917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280900-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:45AM EST to 9:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 26917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280915-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:00AM EST to 9:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 27817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280915-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:00AM EST to 9:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 27817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280915-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:00AM EST to 9:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 27817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280915-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:00AM EST to 9:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 27817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280915-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:00AM EST to 9:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 27817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280930-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:15AM EST to 9:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 28717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280930-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:15AM EST to 9:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 28717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280930-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:15AM EST to 9:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 28717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280930-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:15AM EST to 9:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 28717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280930-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:15AM EST to 9:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 28717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280945-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:30AM EST to 9:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 29617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280945-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:30AM EST to 9:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 29617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280945-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:30AM EST to 9:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 29617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280945-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:30AM EST to 9:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 29617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC280945-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:30AM EST to 9:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 29617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281000-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:45AM EST to 10:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 30517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281000-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:45AM EST to 10:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 30517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281000-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:45AM EST to 10:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 30517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281000-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:45AM EST to 10:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 30517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281000-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:45AM EST to 10:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 30517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281015-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 10:00AM EST to 10:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 31417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281015-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 10:00AM EST to 10:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 31417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281015-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 10:00AM EST to 10:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 31417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281015-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 10:00AM EST to 10:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 31417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281015-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 10:00AM EST to 10:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 31417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281030-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 10:15AM EST to 10:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 32317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281030-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 10:15AM EST to 10:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 32317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281030-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 10:15AM EST to 10:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 32317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281030-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 10:15AM EST to 10:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 32317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281030-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 10:15AM EST to 10:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 32317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281045-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 10:30AM EST to 10:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 33217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281045-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 10:30AM EST to 10:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 33217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281045-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 10:30AM EST to 10:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 33217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281045-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 10:30AM EST to 10:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 33217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281045-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 10:30AM EST to 10:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 33217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281100-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 10:45AM EST to 11:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 34117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281100-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 10:45AM EST to 11:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 34117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281100-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 10:45AM EST to 11:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 34117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281100-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 10:45AM EST to 11:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 34117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281100-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 10:45AM EST to 11:00AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 34117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281115-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 11:00AM EST to 11:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 35017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281115-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 11:00AM EST to 11:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 35017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281115-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 11:00AM EST to 11:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 35017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281115-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 11:00AM EST to 11:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 35017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281115-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 11:00AM EST to 11:15AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 35017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281130-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 11:15AM EST to 11:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 35917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281130-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 11:15AM EST to 11:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 35917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281130-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 11:15AM EST to 11:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 35917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281130-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 11:15AM EST to 11:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 35917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281130-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 11:15AM EST to 11:30AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 35917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281145-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 11:30AM EST to 11:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 36817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281145-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 11:30AM EST to 11:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 36817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281145-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 11:30AM EST to 11:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 36817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281145-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 11:30AM EST to 11:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 36817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281145-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 11:30AM EST to 11:45AM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 36817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281200-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 11:45AM EST to 12:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 37717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281200-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 11:45AM EST to 12:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 37717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281200-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 11:45AM EST to 12:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 37717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281200-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 11:45AM EST to 12:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 37717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281200-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 11:45AM EST to 12:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 37717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281215-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 12:00PM EST to 12:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 38617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281215-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 12:00PM EST to 12:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 38617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281215-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 12:00PM EST to 12:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 38617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281215-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 12:00PM EST to 12:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 38617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281215-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 12:00PM EST to 12:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 38617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281230-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 12:15PM EST to 12:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 39517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281230-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 12:15PM EST to 12:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 39517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281230-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 12:15PM EST to 12:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 39517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281230-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 12:15PM EST to 12:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 39517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281230-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 12:15PM EST to 12:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 39517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281245-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 12:30PM EST to 12:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 40417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281245-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 12:30PM EST to 12:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 40417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281245-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 12:30PM EST to 12:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 40417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281245-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 12:30PM EST to 12:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 40417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281245-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 12:30PM EST to 12:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 40417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281300-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 12:45PM EST to 1:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 41317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281300-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 12:45PM EST to 1:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 41317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281300-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 12:45PM EST to 1:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 41317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281300-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 12:45PM EST to 1:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 41317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281300-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 12:45PM EST to 1:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 41317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281315-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:00PM EST to 1:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 42217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281315-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:00PM EST to 1:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 42217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281315-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:00PM EST to 1:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 42217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281315-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:00PM EST to 1:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 42217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281315-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:00PM EST to 1:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 42217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281330-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:15PM EST to 1:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 43117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281330-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:15PM EST to 1:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 43117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281330-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:15PM EST to 1:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 43117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281330-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:15PM EST to 1:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 43117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281330-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:15PM EST to 1:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 43117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281345-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:30PM EST to 1:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 44017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281345-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:30PM EST to 1:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 44017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281345-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:30PM EST to 1:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 44017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281345-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:30PM EST to 1:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 44017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281345-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:30PM EST to 1:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 44017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281400-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:45PM EST to 2:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 44917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281400-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:45PM EST to 2:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 44917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281400-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:45PM EST to 2:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 44917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281400-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:45PM EST to 2:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 44917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281400-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 1:45PM EST to 2:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 44917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281415-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:00PM EST to 2:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 45817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281415-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:00PM EST to 2:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 45817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281415-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:00PM EST to 2:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 45817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281415-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:00PM EST to 2:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 45817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281415-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:00PM EST to 2:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 45817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281430-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:15PM EST to 2:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 46717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281430-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:15PM EST to 2:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 46717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281430-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:15PM EST to 2:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 46717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281430-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:15PM EST to 2:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 46717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281430-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:15PM EST to 2:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 46717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281445-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:30PM EST to 2:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 47617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281445-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:30PM EST to 2:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 47617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281445-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:30PM EST to 2:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 47617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281445-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:30PM EST to 2:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 47617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281445-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:30PM EST to 2:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 47617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281500-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:45PM EST to 3:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 48517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281500-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:45PM EST to 3:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 48517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281500-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:45PM EST to 3:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 48517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281500-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:45PM EST to 3:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 48517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281500-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 2:45PM EST to 3:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 48517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281515-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:00PM EST to 3:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 49417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281515-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:00PM EST to 3:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 49417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281515-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:00PM EST to 3:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 49417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281515-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:00PM EST to 3:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 49417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281515-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:00PM EST to 3:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 49417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281530-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:15PM EST to 3:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 50317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281530-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:15PM EST to 3:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 50317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281530-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:15PM EST to 3:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 50317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281530-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:15PM EST to 3:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 50317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281530-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:15PM EST to 3:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 50317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281545-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:30PM EST to 3:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 51217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281545-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:30PM EST to 3:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 51217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281545-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:30PM EST to 3:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 51217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281545-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:30PM EST to 3:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 51217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281545-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:30PM EST to 3:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 51217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281600-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:45PM EST to 4:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 52117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281600-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:45PM EST to 4:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 52117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281600-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:45PM EST to 4:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 52117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281600-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:45PM EST to 4:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 52117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281600-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 3:45PM EST to 4:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 52117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281615-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:00PM EST to 4:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 53017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281615-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:00PM EST to 4:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 53017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281615-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:00PM EST to 4:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 53017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281615-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:00PM EST to 4:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 53017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281615-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:00PM EST to 4:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 53017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281630-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:15PM EST to 4:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 53917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281630-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:15PM EST to 4:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 53917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281630-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:15PM EST to 4:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 53917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281630-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:15PM EST to 4:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 53917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281630-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:15PM EST to 4:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 53917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281645-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:30PM EST to 4:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 54817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281645-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:30PM EST to 4:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 54817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281645-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:30PM EST to 4:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 54817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281645-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:30PM EST to 4:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 54817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281645-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:30PM EST to 4:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 54817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281700-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:45PM EST to 5:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 55717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281700-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:45PM EST to 5:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 55717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281700-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:45PM EST to 5:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 55717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281700-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:45PM EST to 5:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 55717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281700-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 4:45PM EST to 5:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 55717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281715-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:00PM EST to 5:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 56617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281715-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:00PM EST to 5:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 56617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281715-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:00PM EST to 5:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 56617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281715-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:00PM EST to 5:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 56617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281715-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:00PM EST to 5:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 56617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281730-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:15PM EST to 5:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 57517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281730-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:15PM EST to 5:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 57517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281730-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:15PM EST to 5:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 57517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281730-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:15PM EST to 5:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 57517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281730-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:15PM EST to 5:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 57517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281745-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:30PM EST to 5:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 58417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281745-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:30PM EST to 5:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 58417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281745-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:30PM EST to 5:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 58417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281745-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:30PM EST to 5:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 58417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281745-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:30PM EST to 5:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 58417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281800-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:45PM EST to 6:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 59317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281800-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:45PM EST to 6:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 59317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281800-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:45PM EST to 6:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 59317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281800-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:45PM EST to 6:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 59317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281800-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 5:45PM EST to 6:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 59317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281815-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:00PM EST to 6:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 60217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281815-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:00PM EST to 6:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 60217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281815-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:00PM EST to 6:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 60217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281815-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:00PM EST to 6:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 60217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281815-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:00PM EST to 6:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 60217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281830-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:15PM EST to 6:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 61117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281830-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:15PM EST to 6:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 61117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281830-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:15PM EST to 6:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 61117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281830-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:15PM EST to 6:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 61117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281830-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:15PM EST to 6:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 61117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281845-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:30PM EST to 6:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 62017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281845-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:30PM EST to 6:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 62017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281845-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:30PM EST to 6:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 62017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281845-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:30PM EST to 6:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 62017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281845-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:30PM EST to 6:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 62017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281900-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:45PM EST to 7:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 62917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281900-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:45PM EST to 7:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 62917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281900-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:45PM EST to 7:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 62917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281900-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:45PM EST to 7:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 62917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281900-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 6:45PM EST to 7:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 62917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281915-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:00PM EST to 7:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 63817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281915-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:00PM EST to 7:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 63817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281915-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:00PM EST to 7:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 63817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281915-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:00PM EST to 7:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 63817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281915-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:00PM EST to 7:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 63817.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281930-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:15PM EST to 7:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 64717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281930-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:15PM EST to 7:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 64717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281930-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:15PM EST to 7:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 64717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281930-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:15PM EST to 7:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 64717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281930-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:15PM EST to 7:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 64717.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281945-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:30PM EST to 7:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 65617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281945-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:30PM EST to 7:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 65617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281945-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:30PM EST to 7:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 65617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281945-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:30PM EST to 7:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 65617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC281945-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:30PM EST to 7:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 65617.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282000-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:45PM EST to 8:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 66517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282000-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:45PM EST to 8:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 66517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282000-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:45PM EST to 8:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 66517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282000-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:45PM EST to 8:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 66517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282000-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 7:45PM EST to 8:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 66517.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282015-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:00PM EST to 8:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 67417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282015-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:00PM EST to 8:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 67417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282015-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:00PM EST to 8:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 67417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282015-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:00PM EST to 8:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 67417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282015-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:00PM EST to 8:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 67417.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282030-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:15PM EST to 8:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 68317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282030-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:15PM EST to 8:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 68317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282030-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:15PM EST to 8:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 68317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282030-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:15PM EST to 8:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 68317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282030-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:15PM EST to 8:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 68317.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282045-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:30PM EST to 8:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 69217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282045-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:30PM EST to 8:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 69217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282045-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:30PM EST to 8:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 69217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282045-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:30PM EST to 8:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 69217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282045-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:30PM EST to 8:45PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 69217.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282100-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:45PM EST to 9:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 70117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282100-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:45PM EST to 9:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 70117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282100-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:45PM EST to 9:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 70117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282100-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:45PM EST to 9:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 70117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282100-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 8:45PM EST to 9:00PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 70117.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282115-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:00PM EST to 9:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 71017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282115-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:00PM EST to 9:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 71017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282115-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:00PM EST to 9:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 71017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282115-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:00PM EST to 9:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 71017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282115-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:00PM EST to 9:15PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 71017.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282130-BTC | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:15PM EST to 9:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 71917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282130-ETH | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:15PM EST to 9:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 71917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282130-HYPE | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:15PM EST to 9:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 71917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282130-SOL | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:15PM EST to 9:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 71917.368 | 0 |
| KXCRYPTOLEAD15M-26DEC282130-XRP | Crypto | Which of these cryptocurrencies will have the highest return from Dec 28 - 9:15PM EST to 9:30PM EST? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 71917.368 | 0 |
| KXETHTHRESHOLD-28DEC26-ABOVE | Crypto | Where will Ethereum end today? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 80857.368 | 0 |
| KXETHTHRESHOLD-28DEC26-BELOW | Crypto | Where will Ethereum end today? | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 80857.368 | 0 |
| KXETHTHRESHOLD-28DEC26-BETWEEN | Crypto | Where will Ethereum end today? | 0.0000 | 1.0000 | 0.5000 | 0.0000 | 1798439482.632381 | 80857.368 | 0 |
| KXNBA1H-26DEC29HOULAL-HOU | NBA | Houston wins the 1st half | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBA1H-26DEC29HOULAL-LAL | NBA | Los Angeles L wins the 1st half | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBA1H-26DEC29HOULAL-TIE | NBA | Tie in the 1st half | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBA1Q-26DEC29HOULAL-HOU | NBA | Houston wins the 1st quarter | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBA1Q-26DEC29HOULAL-LAL | NBA | Los Angeles L wins the 1st quarter | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBA1Q-26DEC29HOULAL-TIE | NBA | 1st quarter tie | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBA2H-26DEC29HOULAL-HOU | NBA | Houston wins the 2nd half | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBA2H-26DEC29HOULAL-LAL | NBA | Los Angeles L wins the 2nd half | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBA2H-26DEC29HOULAL-TIE | NBA | Tie in the 2nd half | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBA2Q-26DEC29HOULAL-HOU | NBA | Houston wins the 2nd quarter | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBA2Q-26DEC29HOULAL-LAL | NBA | Los Angeles L wins the 2nd quarter | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBA2Q-26DEC29HOULAL-TIE | NBA | 2nd quarter tie | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBA3Q-26DEC29HOULAL-HOU | NBA | Houston wins the 3rd quarter | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBA3Q-26DEC29HOULAL-LAL | NBA | Los Angeles L wins the 3rd quarter | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBA3Q-26DEC29HOULAL-TIE | NBA | 3rd quarter tie | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBA4Q-26DEC29HOULAL-HOU | NBA | Houston wins the 4th quarter | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBA4Q-26DEC29HOULAL-LAL | NBA | Los Angeles L wins the 4th quarter | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBA4Q-26DEC29HOULAL-TIE | NBA | 4th quarter tie | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBAGAME-26DEC28CLEBOS-BOS | NBA | Boston wins | 0.7700 | 0.7800 | 0.7750 | 0.7800 | 1798439482.632381 | 239317.368 | 968.23 |
| KXNBAGAME-26DEC28CLEBOS-CLE | NBA | Cleveland wins | 0.2200 | 0.2300 | 0.2250 | 0.2300 | 1798439482.632381 | 239317.368 | 1181.15 |
| KXNBAGAME-26DEC28GSWPHX-GSW | NBA | Golden State wins | 0.2300 | 0.2400 | 0.2350 | 0.2400 | 1798439482.632381 | 242917.368 | 630.92 |
| KXNBAGAME-26DEC28GSWPHX-PHX | NBA | Phoenix wins | 0.7700 | 0.7800 | 0.7750 | 0.7800 | 1798439482.632381 | 242917.368 | 782.6 |
| KXNBAGAME-26DEC28MINDEN-DEN | NBA | Denver wins | 0.6400 | 0.6500 | 0.6450 | 0.6000 | 1798439482.632381 | 248317.368 | 604.17 |
| KXNBAGAME-26DEC28MINDEN-MIN | NBA | Minnesota wins | 0.3600 | 0.3700 | 0.3650 | 0.4100 | 1798439482.632381 | 248317.368 | 144 |
| KXNBAGAME-26DEC28NOPTOR-NOP | NBA | New Orleans wins | 0.3700 | 0.3800 | 0.3750 | 0.3600 | 1798439482.632381 | 237517.368 | 75 |
| KXNBAGAME-26DEC28NOPTOR-TOR | NBA | Toronto wins | 0.6200 | 0.6300 | 0.6250 | 0.6300 | 1798439482.632381 | 237517.368 | 432 |
| KXNBAGAME-26DEC29BKNPOR-BKN | NBA | Brooklyn wins | 0.3100 | 0.3200 | 0.3150 | 0.2900 | 1798439482.632381 | 332917.368 | 278 |
| KXNBAGAME-26DEC29BKNPOR-POR | NBA | Portland wins | 0.6800 | 0.6900 | 0.6850 | 0.6800 | 1798439482.632381 | 332917.368 | 69 |
| KXNBAGAME-26DEC29CHIATL-ATL | NBA | Atlanta wins | 0.6700 | 0.6800 | 0.6750 | 0.6800 | 1798439482.632381 | 322117.368 | 14 |
| KXNBAGAME-26DEC29CHIATL-CHI | NBA | Chicago wins | 0.3300 | 0.3400 | 0.3350 | 0.3300 | 1798439482.632381 | 322117.368 | 616 |
| KXNBAGAME-26DEC29HOULAL-HOU | NBA | Houston wins | 0.5100 | 0.5300 | 0.5200 | 0.5500 | 1798439482.632381 | 334717.368 | 43 |
| KXNBAGAME-26DEC29HOULAL-LAL | NBA | Los Angeles L wins | 0.4800 | 0.5000 | 0.4900 | 0.4700 | 1798439482.632381 | 334717.368 | 47 |
| KXNBAGAME-26DEC29LACIND-IND | NBA | Indiana wins | 0.7600 | 0.7700 | 0.7650 | 0.7600 | 1798439482.632381 | 322117.368 | 6 |
| KXNBAGAME-26DEC29LACIND-LAC | NBA | Los Angeles C wins | 0.2500 | 0.2600 | 0.2550 | 0.2500 | 1798439482.632381 | 322117.368 | 42 |
| KXNBAGAME-26DEC29MIADAL-DAL | NBA | Dallas wins | 0.5400 | 0.5500 | 0.5450 | 0.5500 | 1798439482.632381 | 325717.368 | 412 |
| KXNBAGAME-26DEC29MIADAL-MIA | NBA | Miami wins | 0.4600 | 0.4700 | 0.4650 | 0.4600 | 1798439482.632381 | 325717.368 | 82 |
| KXNBAGAME-26DEC29MILOKC-MIL | NBA | Milwaukee wins | 0.2200 | 0.2300 | 0.2250 | 0.2200 | 1798439482.632381 | 325717.368 | 45 |
| KXNBAGAME-26DEC29MILOKC-OKC | NBA | Oklahoma City wins | 0.7800 | 0.7900 | 0.7850 | 0.7900 | 1798439482.632381 | 325717.368 | 47 |
| KXNBAGAME-26DEC29ORLCHA-CHA | NBA | Charlotte wins | 0.5600 | 0.5800 | 0.5700 | 0.5900 | 1798439482.632381 | 322117.368 | 24 |
| KXNBAGAME-26DEC29ORLCHA-ORL | NBA | Orlando wins | 0.4400 | 0.4500 | 0.4450 | 0.4300 | 1798439482.632381 | 322117.368 | 60 |
| KXNBAGAME-26DEC29PHISAC-PHI | NBA | Philadelphia wins | 0.7600 | 0.7700 | 0.7650 | 0.7500 | 1798439482.632381 | 332917.368 | 62 |
| KXNBAGAME-26DEC29PHISAC-SAC | NBA | Sacramento wins | 0.2300 | 0.2400 | 0.2350 | 0.2500 | 1798439482.632381 | 332917.368 | 49 |
| KXNBAGAME-26DEC29SASMEM-MEM | NBA | Memphis wins | 0.3800 | 0.3900 | 0.3850 | 0.3500 | 1798439482.632381 | 325717.368 | 55 |
| KXNBAGAME-26DEC29SASMEM-SAS | NBA | San Antonio wins | 0.5900 | 0.6100 | 0.6000 | 0.5900 | 1798439482.632381 | 325717.368 | 41 |
| KXNBAGAME-26DEC30BOSCHI-BOS | NBA | Boston wins | 0.7600 | 0.7900 | 0.7750 | 0.7900 | 1798439482.632381 | 412117.368 | 122 |
| KXNBAGAME-26DEC30BOSCHI-CHI | NBA | Chicago wins | 0.2300 | 0.2400 | 0.2350 | 0.2300 | 1798439482.632381 | 412117.368 | 48 |
| KXNBAGAME-26DEC30HOUGSW-GSW | NBA | Golden State wins | 0.3700 | 0.3800 | 0.3750 | 0.4200 | 1798439482.632381 | 419317.368 | 6 |
| KXNBAGAME-26DEC30HOUGSW-HOU | NBA | Houston wins | 0.6200 | 0.6300 | 0.6250 | 0.6400 | 1798439482.632381 | 419317.368 | 12 |
| KXNBAGAME-26DEC30NOPDET-DET | NBA | Detroit wins | 0.7300 | 0.7500 | 0.7400 | 0.7200 | 1798439482.632381 | 408517.368 | 24 |
| KXNBAGAME-26DEC30NOPDET-NOP | NBA | New Orleans wins | 0.2600 | 0.2800 | 0.2700 | 0.2600 | 1798439482.632381 | 408517.368 | 51 |
| KXNBAGAME-26DEC30NYKUTA-NYK | NBA | New York wins | 0.6100 | 0.6200 | 0.6150 | 0.6200 | 1798439482.632381 | 415717.368 | 5 |
| KXNBAGAME-26DEC30NYKUTA-UTA | NBA | Utah wins | 0.3600 | 0.3900 | 0.3750 | 0.3900 | 1798439482.632381 | 415717.368 | 31 |
| KXNBAGAME-26DEC30PHIPHX-PHI | NBA | Philadelphia wins | 0.5600 | 0.5700 | 0.5650 | 0.5700 | 1798439482.632381 | 415717.368 | 15 |
| KXNBAGAME-26DEC30PHIPHX-PHX | NBA | Phoenix wins | 0.4500 | 0.4600 | 0.4550 | 0.4400 | 1798439482.632381 | 415717.368 | 20 |
| KXNBAGAME-26DEC30WASTOR-TOR | NBA | Toronto wins | 0.6100 | 0.6300 | 0.6200 | 0.6400 | 1798439482.632381 | 410317.368 | 70 |
| KXNBAGAME-26DEC30WASTOR-WAS | NBA | Washington wins | 0.3700 | 0.3900 | 0.3800 | 0.3600 | 1798439482.632381 | 410317.368 | 60 |
| KXNBAGAME-26DEC31BKNSAC-BKN | NBA | Brooklyn wins | 0.5300 | 0.6000 | 0.5650 | 0.5300 | 1798439482.632381 | 491317.368 | 6 |
| KXNBAGAME-26DEC31BKNSAC-SAC | NBA | Sacramento wins | 0.3900 | 0.4700 | 0.4300 | 0.5000 | 1798439482.632381 | 491317.368 | 1 |
| KXNBAGAME-26DEC31DENMIN-DEN | NBA | Denver wins | 0.4900 | 0.5100 | 0.5000 | 0.5300 | 1798439482.632381 | 484117.368 | 55 |
| KXNBAGAME-26DEC31DENMIN-MIN | NBA | Minnesota wins | 0.5000 | 0.5100 | 0.5050 | 0.5100 | 1798439482.632381 | 484117.368 | 22 |
| KXNBAGAME-26DEC31LACCLE-CLE | NBA | Cleveland wins | 0.7400 | 0.7600 | 0.7500 | 0.7400 | 1798439482.632381 | 480517.368 | 6 |
| KXNBAGAME-26DEC31LACCLE-LAC | NBA | Los Angeles C wins | 0.2400 | 0.2500 | 0.2450 | 0.2500 | 1798439482.632381 | 480517.368 | 30 |
| KXNBAGAME-26DEC31LALNOP-LAL | NBA | Los Angeles L wins | 0.7000 | 0.7300 | 0.7150 | 0.6800 | 1798439482.632381 | 498517.368 | 0 |
| KXNBAGAME-26DEC31LALNOP-NOP | NBA | New Orleans wins | 0.2700 | 0.3000 | 0.2850 | 0.2900 | 1798439482.632381 | 498517.368 | 3 |
| KXNBAGAME-26DEC31MIAOKC-MIA | NBA | Miami wins | 0.4900 | 0.5300 | 0.5100 | 0.0000 | 1798439482.632381 | 498517.368 | 0 |
| KXNBAGAME-26DEC31MIAOKC-OKC | NBA | Oklahoma City wins | 0.4700 | 0.5000 | 0.4850 | 0.5200 | 1798439482.632381 | 498517.368 | 5 |
| KXNBAGAME-26DEC31MILATL-ATL | NBA | Atlanta wins | 0.7100 | 0.7300 | 0.7200 | 0.0000 | 1798439482.632381 | 480517.368 | 0 |
| KXNBAGAME-26DEC31MILATL-MIL | NBA | Milwaukee wins | 0.2500 | 0.2700 | 0.2600 | 0.2900 | 1798439482.632381 | 480517.368 | 26 |
| KXNBAGAME-26DEC31NYKPHX-NYK | NBA | New York wins | 0.5000 | 0.5700 | 0.5350 | 0.0000 | 1798439482.632381 | 502117.368 | 0 |
| KXNBAGAME-26DEC31NYKPHX-PHX | NBA | Phoenix wins | 0.4100 | 0.5000 | 0.4550 | 0.0000 | 1798439482.632381 | 502117.368 | 0 |
| KXNBAGAME-26DEC31ORLIND-IND | NBA | Indiana wins | 0.5000 | 0.5200 | 0.5100 | 0.5300 | 1798439482.632381 | 480517.368 | 1 |
| KXNBAGAME-26DEC31ORLIND-ORL | NBA | Orlando wins | 0.4600 | 0.5000 | 0.4800 | 0.5100 | 1798439482.632381 | 480517.368 | 2 |
| KXNBAGAME-26DEC31SASCHA-CHA | NBA | Charlotte wins | 0.2700 | 0.3000 | 0.2850 | 0.2900 | 1798439482.632381 | 473317.368 | 71 |
| KXNBAGAME-26DEC31SASCHA-SAS | NBA | San Antonio wins | 0.6900 | 0.7200 | 0.7050 | 0.7100 | 1798439482.632381 | 473317.368 | 8 |
| KXNBAGAME-27JAN01DALHOU-DAL | NBA | Dallas wins | 0.3200 | 0.3500 | 0.3350 | 0.0000 | 1798439482.632381 | 586717.368 | 0 |
| KXNBAGAME-27JAN01DALHOU-HOU | NBA | Houston wins | 0.6500 | 0.6800 | 0.6650 | 0.6900 | 1798439482.632381 | 586717.368 | 1 |
| KXNBAGAME-27JAN02BOSPOR-BOS | NBA | Boston wins | 0.5200 | 0.5600 | 0.5400 | 0.5200 | 1798439482.632381 | 678517.368 | 4 |
| KXNBAGAME-27JAN02BOSPOR-POR | NBA | Portland wins | 0.4400 | 0.4800 | 0.4600 | 0.4700 | 1798439482.632381 | 678517.368 | 4 |
| KXNBAGAME-27JAN03MEMORL-MEM | NBA | Memphis wins | 0.4800 | 0.5300 | 0.5050 | 0.0000 | 1798439482.632381 | 750517.368 | 0 |
| KXNBAGAME-27JAN03MEMORL-ORL | NBA | Orlando wins | 0.4600 | 0.5000 | 0.4800 | 0.0000 | 1798439482.632381 | 750517.368 | 0 |
| KXNBAOT-26DEC29HOULAL-1 | NBA | Game goes to overtime | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBARACE-26DEC29HOULAL-10-HOU | NBA | Houston reaches 10 points first | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBARACE-26DEC29HOULAL-10-LAL | NBA | Los Angeles L reaches 10 points first | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBARACE-26DEC29HOULAL-20-HOU | NBA | Houston reaches 20 points first | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBARACE-26DEC29HOULAL-20-LAL | NBA | Los Angeles L reaches 20 points first | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBARACE-26DEC29HOULAL-30-HOU | NBA | Houston reaches 30 points first | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBARACE-26DEC29HOULAL-30-LAL | NBA | Los Angeles L reaches 30 points first | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1798439482.632381 | 334717.368 | 0 |
| KXNBASPREAD-26DEC28CLEBOS-BOS10 | NBA | Boston wins by over 9.5 points | 0.5000 | 0.5300 | 0.5150 | 0.0000 | 1798439482.632381 | 239317.368 | 0 |
| KXNBASPREAD-26DEC28CLEBOS-BOS11 | NBA | Boston wins by over 10.5 points | 0.4700 | 0.4800 | 0.4750 | 0.4800 | 1798439482.632381 | 239317.368 | 10 |
| KXNBASPREAD-26DEC28CLEBOS-BOS12 | NBA | Boston wins by over 11.5 points | 0.4400 | 0.4500 | 0.4450 | 0.0000 | 1798439482.632381 | 239317.368 | 0 |
| KXNBASPREAD-26DEC28CLEBOS-BOS13 | NBA | Boston wins by over 12.5 points | 0.4100 | 0.4400 | 0.4250 | 0.0000 | 1798439482.632381 | 239317.368 | 0 |
| KXNBASPREAD-26DEC28CLEBOS-BOS14 | NBA | Boston wins by over 13.5 points | 0.3800 | 0.4100 | 0.3950 | 0.3800 | 1798439482.632381 | 239317.368 | 1.51 |
| KXNBASPREAD-26DEC28CLEBOS-BOS15 | NBA | Boston wins by over 14.5 points | 0.3500 | 0.3700 | 0.3600 | 0.0000 | 1798439482.632381 | 239317.368 | 0 |
| KXNBASPREAD-26DEC28CLEBOS-BOS16 | NBA | Boston wins by over 15.5 points | 0.3200 | 0.3500 | 0.3350 | 0.3400 | 1798439482.632381 | 239317.368 | 1.95 |

_Showing 500 of 4558 markets; the content-addressed JSON snapshot contains the complete captured list._

## Historical trades — existing records only

| Metric | Value |
|---|---|
| Database (read-only) | savehumanity.db |
| Trade rows | 0 |
| Realized rows | 0 |
| Realized PnL $ | 0 |
| Cost basis $ | 0 |
| ROI on cost | — |
| Synthetic game sources | {'SEED_SYNTHETIC': 6} |

> **Flagged:** the historical database contains synthetic game source labels. Its rows are not verified live performance.

### Every recorded trade and its reasoning

_No rows._
_No trades are present. Empty rankings are intentional; no synthetic bet is presented as a verified demo fill._

## Best performing trades and event types

_Aggregate ROI is PnL divided by realized cost basis. Mean/median per-trade ROI are unweighted and can differ; Wilson intervals describe win-rate uncertainty only. The n>=5 flag is descriptive, not proof of predictive edge or out-of-sample performance. These are descriptive historical rows, not verified demo performance; the separate provenance/backtest audit is [Issue #64](https://github.com/bendiggity33-byte/SaveHumanity/issues/64)._

### Ranked realized trades (ROI; small samples are provisional)

_No rows._

### Event-type ranking

_No rows._

### Strategy ranking

_No rows._

## Validation-gate record and 1-unit confidence staking

The existing implementation describes ten gates per signal, at least 75% passed (>=75%, normally 8/10), with PROVENANCE and RISK_LIMITS hard gates. **Flagged semantics:** the standing request wording is 'up to 75%', which differs from that existing >=75% behavior. This read-only pack preserves the implementation and does not create a new signal, relax a gate, or resolve the policy discrepancy; the integration/safety owners must decide it. Historical gate rows are rendered below for review; they are not re-evaluated or promoted. Historical rows may include frozen v1 strategy IDs and unit ladders; those values are audit history, not authorization for a new trade.


### Historical gate audit (aggregate; decisions preserved)

| Audit metric | Value |
|---|---|
| Signal rows | 56 |
| Rows with exactly 10 gates | 56 |
| Signals with a hard-gate failure | 56 |
| Observed pass fraction >=75% | 21 |
| Observed >=75% but decision=REJECT | 21 |
| Observed >=75% with hard-gate failure | 21 |
| PROVENANCE failures | 56 |
| RISK_LIMITS failures | 35 |
| Decision counts | {'REJECT': 56} |
| All gate failure counts | {'PROVENANCE': 56, 'EDGE_EV': 35, 'RISK_LIMITS': 35, 'AGREEMENT': 14, 'LIQUIDITY': 28} |
_The 75% column is an observation of existing rows, not a new trade threshold or authorization. Hard-gate status is evaluated from PROVENANCE and RISK_LIMITS in the canonical historical validator; verify strategy-specific provenance before reuse._
| Signal | Ticker | Strategy | Decision | Gates passed | Pass fraction | Hard gates OK | Failed gates | Reason |
|---|---|---|---|---|---|---|---|---|
| 56 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator-v2 | REJECT | 7/10 | 0.7 | False | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$0.004/contract; tier=Low Low tier: disagreement=0.0779 EV=$0.0037/contract edge_pct=0.029 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.057; kelly=0.057.  |
| 55 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator-v2 | REJECT | 8/10 | 0.8 | False | PROVENANCE, AGREEMENT | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, AGREEMENT; EV=$0.051/contract; tier=Low Low tier: disagreement=0.1633 EV=$0.0508/contract edge_pct=0.145 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.129; kelly=0.129.  |
| 54 | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator-v2 | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS; EV=$-0.075/contract; tier=None EV=$-0.0747 <= 0 after fees; no stake; kelly=0.000.  |
| 53 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | REJECT | 8/10 | 0.8 | False | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.247/contract; tier=Low Low tier: disagreement=0.1082 EV=$0.2473/contract edge_pct=0.519 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.540; kelly=0.540. prop Casey Armchair 26 edge_z=0.77 sim_mean=29.9 line=24.0 Kelly cross-check 0.540 > 0.35 would size up, but the standardized 1-unit cap binds by design (Kelly never sizes). |
| 52 | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z-v2 | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.526/contract; tier=None EV=$-0.5263 <= 0 after fees; no stake; kelly=0.000. prop Jamie Example 25 edge_z=-2.63 sim_mean=3.0 line=23.0 |
| 51 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z-v2 | REJECT | 8/10 | 0.8 | False | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.104/contract; tier=Low Low tier: disagreement=0.1082 EV=$0.1036/contract edge_pct=0.237 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.247; kelly=0.247. prop Alex Fiction 2 edge_z=0.32 sim_mean=24.3 line=22.0 |
| 50 | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z-v2 | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.331/contract; tier=None EV=$-0.3306 <= 0 after fees; no stake; kelly=0.000. prop Robin Sample 1 edge_z=-0.85 sim_mean=17.3 line=24.0 |
| 49 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator-v2 | REJECT | 7/10 | 0.7 | False | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$-0.024/contract; tier=None EV=$-0.0236 <= 0 after fees; no stake; kelly=0.000.  |
| 48 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | 0.7 | False | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$0.004/contract; 1 + floor(0.029*20) - floor(0.078*10) = 1, clamped [0,5]; kelly=0.057.  |
| 47 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 8/10 | 0.8 | False | PROVENANCE, AGREEMENT | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, AGREEMENT; EV=$0.051/contract; 1 + floor(0.145*20) - floor(0.163*10) = 2, clamped [0,5]; kelly=0.129.  |
| 46 | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS; EV=$-0.075/contract; edge_pct -0.095 <= minimum 0.0; kelly=0.000.  |
| 45 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | 0.8 | False | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.247/contract; 1 + floor(0.519*20) - floor(0.108*10) = 10, clamped [0,5]; kelly=0.540. prop Casey Armchair 26 edge_z=0.77 sim_mean=29.9 line=24.0 |
| 44 | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.526/contract; edge_pct -0.998 <= minimum 0.0; kelly=0.000. prop Jamie Example 25 edge_z=-2.63 sim_mean=3.0 line=23.0 |
| 43 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | 0.8 | False | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.104/contract; 1 + floor(0.237*20) - floor(0.108*10) = 4, clamped [0,5]; kelly=0.247. prop Alex Fiction 2 edge_z=0.32 sim_mean=24.3 line=22.0 |
| 42 | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.331/contract; edge_pct -0.614 <= minimum 0.0; kelly=0.000. prop Robin Sample 1 edge_z=-0.85 sim_mean=17.3 line=24.0 |
| 41 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | 0.7 | False | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$-0.024/contract; edge_pct -0.011 <= minimum 0.0; kelly=0.000.  |
| 40 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | 0.7 | False | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$0.004/contract; 1 + floor(0.029*20) - floor(0.078*10) = 1, clamped [0,5]; kelly=0.057.  |
| 39 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 8/10 | 0.8 | False | PROVENANCE, AGREEMENT | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, AGREEMENT; EV=$0.051/contract; 1 + floor(0.145*20) - floor(0.163*10) = 2, clamped [0,5]; kelly=0.129.  |
| 38 | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS; EV=$-0.075/contract; edge_pct -0.095 <= minimum 0.0; kelly=0.000.  |
| 37 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | 0.8 | False | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.247/contract; 1 + floor(0.519*20) - floor(0.108*10) = 10, clamped [0,5]; kelly=0.540. prop Casey Armchair 26 edge_z=0.77 sim_mean=29.9 line=24.0 |
| 36 | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.526/contract; edge_pct -0.998 <= minimum 0.0; kelly=0.000. prop Jamie Example 25 edge_z=-2.63 sim_mean=3.0 line=23.0 |
| 35 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | 0.8 | False | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.104/contract; 1 + floor(0.237*20) - floor(0.108*10) = 4, clamped [0,5]; kelly=0.247. prop Alex Fiction 2 edge_z=0.32 sim_mean=24.3 line=22.0 |
| 34 | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.331/contract; edge_pct -0.614 <= minimum 0.0; kelly=0.000. prop Robin Sample 1 edge_z=-0.85 sim_mean=17.3 line=24.0 |
| 33 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | 0.7 | False | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$-0.024/contract; edge_pct -0.011 <= minimum 0.0; kelly=0.000.  |
| 32 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | 0.7 | False | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$0.004/contract; 1 + floor(0.029*20) - floor(0.078*10) = 1, clamped [0,5]; kelly=0.057.  |
| 31 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 8/10 | 0.8 | False | PROVENANCE, AGREEMENT | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, AGREEMENT; EV=$0.051/contract; 1 + floor(0.145*20) - floor(0.163*10) = 2, clamped [0,5]; kelly=0.129.  |
| 30 | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS; EV=$-0.075/contract; edge_pct -0.095 <= minimum 0.0; kelly=0.000.  |
| 29 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | 0.8 | False | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.247/contract; 1 + floor(0.519*20) - floor(0.108*10) = 10, clamped [0,5]; kelly=0.540. prop Casey Armchair 26 edge_z=0.77 sim_mean=29.9 line=24.0 |
| 28 | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.526/contract; edge_pct -0.998 <= minimum 0.0; kelly=0.000. prop Jamie Example 25 edge_z=-2.63 sim_mean=3.0 line=23.0 |
| 27 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | 0.8 | False | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.104/contract; 1 + floor(0.237*20) - floor(0.108*10) = 4, clamped [0,5]; kelly=0.247. prop Alex Fiction 2 edge_z=0.32 sim_mean=24.3 line=22.0 |
| 26 | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.331/contract; edge_pct -0.614 <= minimum 0.0; kelly=0.000. prop Robin Sample 1 edge_z=-0.85 sim_mean=17.3 line=24.0 |
| 25 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | 0.7 | False | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$-0.024/contract; edge_pct -0.011 <= minimum 0.0; kelly=0.000.  |
| 24 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | 0.7 | False | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$0.004/contract; 1 + floor(0.029*20) - floor(0.078*10) = 1, clamped [0,5]; kelly=0.057.  |
| 23 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 8/10 | 0.8 | False | PROVENANCE, AGREEMENT | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, AGREEMENT; EV=$0.051/contract; 1 + floor(0.145*20) - floor(0.163*10) = 2, clamped [0,5]; kelly=0.129.  |
| 22 | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS; EV=$-0.075/contract; edge_pct -0.095 <= minimum 0.0; kelly=0.000.  |
| 21 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | 0.8 | False | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.247/contract; 1 + floor(0.519*20) - floor(0.108*10) = 10, clamped [0,5]; kelly=0.540. prop Casey Armchair 26 edge_z=0.77 sim_mean=29.9 line=24.0 |
| 20 | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.526/contract; edge_pct -0.998 <= minimum 0.0; kelly=0.000. prop Jamie Example 25 edge_z=-2.63 sim_mean=3.0 line=23.0 |
| 19 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | 0.8 | False | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.104/contract; 1 + floor(0.237*20) - floor(0.108*10) = 4, clamped [0,5]; kelly=0.247. prop Alex Fiction 2 edge_z=0.32 sim_mean=24.3 line=22.0 |
| 18 | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.331/contract; edge_pct -0.614 <= minimum 0.0; kelly=0.000. prop Robin Sample 1 edge_z=-0.85 sim_mean=17.3 line=24.0 |
| 17 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | 0.7 | False | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$-0.024/contract; edge_pct -0.011 <= minimum 0.0; kelly=0.000.  |
| 16 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | 0.7 | False | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$0.004/contract; 1 + floor(0.029*20) - floor(0.078*10) = 1, clamped [0,5]; kelly=0.057.  |
| 15 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 8/10 | 0.8 | False | PROVENANCE, AGREEMENT | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, AGREEMENT; EV=$0.051/contract; 1 + floor(0.145*20) - floor(0.163*10) = 2, clamped [0,5]; kelly=0.129.  |
| 14 | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS; EV=$-0.075/contract; edge_pct -0.095 <= minimum 0.0; kelly=0.000.  |
| 13 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | 0.8 | False | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.247/contract; 1 + floor(0.519*20) - floor(0.108*10) = 10, clamped [0,5]; kelly=0.540. prop Casey Armchair 26 edge_z=0.77 sim_mean=29.9 line=24.0 |
| 12 | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.526/contract; edge_pct -0.998 <= minimum 0.0; kelly=0.000. prop Jamie Example 25 edge_z=-2.63 sim_mean=3.0 line=23.0 |
| 11 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | 0.8 | False | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.104/contract; 1 + floor(0.237*20) - floor(0.108*10) = 4, clamped [0,5]; kelly=0.247. prop Alex Fiction 2 edge_z=0.32 sim_mean=24.3 line=22.0 |
| 10 | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.331/contract; edge_pct -0.614 <= minimum 0.0; kelly=0.000. prop Robin Sample 1 edge_z=-0.85 sim_mean=17.3 line=24.0 |
| 9 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | 0.7 | False | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$-0.024/contract; edge_pct -0.011 <= minimum 0.0; kelly=0.000.  |
| 8 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | 0.7 | False | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$0.004/contract; 1 + floor(0.029*20) - floor(0.078*10) = 1, clamped [0,5]; kelly=0.057.  |
| 7 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 8/10 | 0.8 | False | PROVENANCE, AGREEMENT | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, AGREEMENT; EV=$0.051/contract; 1 + floor(0.145*20) - floor(0.163*10) = 2, clamped [0,5]; kelly=0.129.  |
| 6 | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS; EV=$-0.075/contract; edge_pct -0.095 <= minimum 0.0; kelly=0.000.  |
| 5 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | 0.8 | False | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.247/contract; 1 + floor(0.519*20) - floor(0.108*10) = 10, clamped [0,5]; kelly=0.540. prop Casey Armchair 26 edge_z=0.77 sim_mean=29.9 line=24.0 |
| 4 | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.526/contract; edge_pct -0.998 <= minimum 0.0; kelly=0.000. prop Jamie Example 25 edge_z=-2.63 sim_mean=3.0 line=23.0 |
| 3 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | 0.8 | False | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.104/contract; 1 + floor(0.237*20) - floor(0.108*10) = 4, clamped [0,5]; kelly=0.247. prop Alex Fiction 2 edge_z=0.32 sim_mean=24.3 line=22.0 |
| 2 | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | 0.6 | False | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.331/contract; edge_pct -0.614 <= minimum 0.0; kelly=0.000. prop Robin Sample 1 edge_z=-0.85 sim_mean=17.3 line=24.0 |
| 1 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | 0.7 | False | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$-0.024/contract; edge_pct -0.011 <= minimum 0.0; kelly=0.000.  |

**1 unit = 1% of demo bankroll.** Existing canonical tiers are High 1.0u, Medium 0.5u, Low 0.25u, and 0u when EV is non-positive; disagreement and after-fee EV determine the tier. This capture places **0 contracts and 0 units** because it has no model probabilities, verified official sports provenance, or order authorization. Fractional Kelly is never allowed to exceed the one-unit cap.

## Repeated targeted REST tick sample (observational)

_No repeated targeted tick sample was collected. A single snapshot cannot estimate a time-price slope._

### Live price-jump review (at least $0.10; descriptive only)

_No repeated live tick review is available. A single snapshot cannot establish price jumps or their causes._

## Time-price research (observational)

The current capture supplies seconds-to-close for each market but only one timestamp per market. It therefore cannot estimate a time-price slope or claim causation. If a read-only historical DB was supplied, the table below uses only `source='kalshi_demo'` ticks, requires at least three unique timestamps and two distinct seconds-to-close values per ticker, and reports Pearson correlations plus slope in USD/hour. Synthetic ticks are excluded.

### Time-price coverage and quality

| Metric | Value |
|---|---|
| Demo tick rows | 39868 |
| Structurally eligible series (not inference-ready) | 9950 |
| Inference-ready series with verified provenance | 0 |
| Reliable series (n>=10 and positive span) | 0 |
| Displayed series | 25 |
| Eligible series omitted by display cap | 9925 |
| Point-count distribution | {'3': 3998, '4': 1959, '5': 3993} |
| Median r(seconds-to-close, price) | 0.622112 |
| Median r(observation time, price) | -0.622112 |
| Defined / undefined correlation series | [453, 9497] |
| Constant-price series | 9497 |
| Positive / negative / zero r(seconds, price) | [232, 221, 0] |
| Series with first/last price change | 453 |
| Median observation span (s) | 6451.914346 |
| Duplicate timestamps excluded | 0 |
| Negative seconds-to-close rows excluded | 35 |
| Invalid rows excluded | 0 |
_Display is reliable-first, then absolute seconds-to-close correlation, capped at 25. Omissions are counted; the displayed rows are not a representative sample or an out-of-sample test._
> **Provenance boundary:** structural eligibility and a `kalshi_demo` source label are not verified live provenance. The separate [#64 audit](https://github.com/bendiggity33-byte/SaveHumanity/issues/64) reports wide/locked/invalid tick exclusions and zero inference-ready series; these descriptive calculations must not be used as trading evidence until that audit is reconciled.

| Ticker | n | r(seconds,price) | r(timestamp,price) | Span s | Slope USD/hour | First price $ | Last price $ | Range $ | First sec | Last sec | Reliable |
|---|---|---|---|---|---|---|---|---|---|---|---|
| KXNFLRECYDS-26DEC25BUFDEN-DENATRAUTMAN82-5 | 3 | -0.977348 | 0.977348 | 1271.064735 | -1.254655 | 0 | 0.42 | 0.42 | 166922.314491 | 165651.249756 | False |
| KXNFLRSHYDS-26DEC25BUFDEN-DENJCOLEMAN20-35 | 3 | -0.974083 | 0.974083 | 1271.064206 | -1.559559 | 0 | 0.52 | 0.52 | 166922.308412 | 165651.244206 | False |
| KXNBAREB-26DEC25DENGSW-GSWCBASSEY28-6 | 3 | -0.972468 | 0.972468 | 1271.056085 | -0.026785 | 0.5 | 0.51 | 0.01 | 188522.244303 | 187251.188218 | False |
| KXNBAAST-26DEC25PHILAL-PHIABONA30-6 | 3 | 0.972369 | -0.972369 | 1270.683016 | 0.080362 | 0.045 | 0.015 | 0.03 | 168720.272056 | 167449.58904 | False |
| KXNBAPRA-26DEC25PHILAL-PHIABONA30-10 | 3 | -0.970487 | 0.970487 | 1270.640412 | -0.602599 | 0.26 | 0.46 | 0.2 | 168720.078504 | 167449.438092 | False |
| KXNBA3PT-26DEC25DENGSW-GSWGSANTOS15-5 | 3 | -0.970265 | 0.970265 | 1271.057902 | -1.521242 | 0 | 0.505 | 0.505 | 188522.255484 | 187251.197582 | False |
| KXNFLRRYDS-26DEC25BUFDEN-DENJCOLEMAN20-45 | 3 | -0.967798 | 0.967798 | 1271.064544 | -2.356012 | 0 | 0.78 | 0.78 | 166922.309787 | 165651.245243 | False |
| KXNBA3PT-26DEC25PHILAL-LALSMAMUKELASHVILI54-1 | 3 | 0.967004 | -0.967004 | 1270.684361 | 0.43854 | 0.46 | 0.315 | 0.145 | 168720.28094 | 167449.596579 | False |
| KXNFLRECYDS-26DEC25BUFDEN-DENRHARVEY12-75 | 3 | 0.966383 | -0.966383 | 1271.064636 | 0.937789 | 0.495 | 0.185 | 0.31 | 166922.317036 | 165651.2524 | False |
| KXNFLRECYDS-26DEC25BUFDEN-DENEENGRAM1-5 | 3 | -0.964901 | 0.964901 | 1271.064709 | -1.757322 | 0 | 0.58 | 0.58 | 166922.315778 | 165651.251069 | False |
| KXNFLREC-26DEC25BUFDEN-BUFKCOLEMAN0-1 | 3 | -0.96425 | 0.96425 | 1271.064832 | -1.970754 | 0 | 0.65 | 0.65 | 166922.319681 | 165651.254849 | False |
| KXNFLREC-26DEC25BUFDEN-DENATRAUTMAN82-1 | 3 | -0.961159 | 0.961159 | 1271.064935 | -1.505565 | 0 | 0.495 | 0.495 | 166922.320312 | 165651.255377 | False |
| KXNBAREB-26DEC25DENGSW-GSWCBASSEY28-4 | 3 | -0.961115 | 0.961115 | 1271.056007 | -1.536067 | 0 | 0.505 | 0.505 | 188522.243623 | 187251.187616 | False |
| KXNBAREB-26DEC25DENGSW-GSWCBASSEY28-8 | 3 | -0.961115 | 0.961115 | 1271.055982 | -1.536067 | 0 | 0.505 | 0.505 | 188522.244964 | 187251.188982 | False |
| KXNBAPTS-26DEC25DENGSW-GSWCBASSEY28-15 | 3 | -0.961114 | 0.961114 | 1271.057384 | -1.536065 | 0 | 0.505 | 0.505 | 188522.253258 | 187251.195874 | False |
| KXNBAPTS-26DEC25DENGSW-GSWCBASSEY28-5 | 3 | -0.961114 | 0.961114 | 1271.057448 | -1.536065 | 0 | 0.505 | 0.505 | 188522.253919 | 187251.196471 | False |
| KXNFLREC-26DEC25BUFDEN-DENEENGRAM1-1 | 3 | -0.960576 | 0.960576 | 1271.065401 | -1.978164 | 0 | 0.65 | 0.65 | 166922.321855 | 165651.256454 | False |
| KXNBASTOCK-26DEC25DENGSW-DENDJONES5-4 | 3 | -0.958836 | 0.958836 | 1270.622397 | -1.525089 | 0 | 0.5 | 0.5 | 188519.996945 | 187249.374548 | False |
| KXNBABLKPROT-26DEC25PHILAL-PHIABONA30-1 | 3 | -0.958821 | 0.958821 | 1270.681431 | -1.525014 | 0 | 0.5 | 0.5 | 168720.263466 | 167449.582035 | False |
| KXNBABLK-26DEC25PHILAL-PHIABONA30-1 | 3 | -0.95882 | 0.95882 | 1270.683789 | -1.525011 | 0 | 0.5 | 0.5 | 168720.276285 | 167449.592495 | False |
| KXNBABLK-26DEC25PHILAL-PHIABONA30-2 | 3 | -0.95882 | 0.95882 | 1270.683718 | -1.525011 | 0 | 0.5 | 0.5 | 168720.276885 | 167449.593167 | False |
| KXNBABLK-26DEC25PHILAL-PHITMAXEY0-2 | 3 | -0.95882 | 0.95882 | 1270.684388 | -2.043513 | 0 | 0.67 | 0.67 | 168720.280307 | 167449.595919 | False |
| KXNFLPASSYDSPRECISE-26DEC25BUFDEN-DENBNIX10-460 | 3 | 0.958715 | -0.958715 | 1271.002497 | 0.015246 | 0.505 | 0.5 | 0.005 | 166921.973715 | 165650.971217 | False |
| KXNFLPASSYDSPRECISE-26DEC25BUFDEN-DENBNIX10-461 | 3 | 0.958715 | -0.958715 | 1271.002642 | 0.015246 | 0.505 | 0.5 | 0.005 | 166921.974412 | 165650.97177 | False |
| KXNFLPASSYDSPRECISE-26DEC25BUFDEN-DENBNIX10-462 | 3 | 0.958715 | -0.958715 | 1271.003029 | 0.015246 | 0.505 | 0.5 | 0.005 | 166921.975304 | 165650.972275 | False |
_Three-point correlations are displayed only to expose data-quality questions; they are not reliable trading evidence. Require at least 10 unique timestamped points, a positive observation span, and out-of-sample validation before strategy use._

### Aligned trade correlations

| Analysis | n | Pearson r | Alignment |
|---|---|---|---|
| Predicted EV vs realized PnL/contract | 0 | — | signal_id |
_Correlations are descriptive, not causal; n<3 or zero variance yields no coefficient._

## Weather-market watchlist

| Ticker | Title | Mid $ | Last $ | Seconds to close |
|---|---|---|---|---|
| KXHIGHCEBBR-26DEC28-B11.95 | Will the maximum temperature in Brussels on Dec 28, 2026 be between 11° and 12.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCEBBR-26DEC28-B13.95 | Will the maximum temperature in Brussels on Dec 28, 2026 be between 13° and 14.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCEBBR-26DEC28-B7.95 | Will the maximum temperature in Brussels on Dec 28, 2026 be between 7° and 8.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCEBBR-26DEC28-B9.95 | Will the maximum temperature in Brussels on Dec 28, 2026 be between 9° and 10.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCEBBR-26DEC28-T14.9 | Will the maximum temperature in Brussels on Dec 28, 2026 be 15° or above? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCEBBR-26DEC28-T7 | Will the maximum temperature in Brussels on Dec 28, 2026 be 6.9° or below? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCEDDB-26DEC28-B11.95 | Will the maximum temperature in Berlin on Dec 28, 2026 be between 11° and 12.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCEDDB-26DEC28-B5.95 | Will the maximum temperature in Berlin on Dec 28, 2026 be between 5° and 6.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCEDDB-26DEC28-B7.95 | Will the maximum temperature in Berlin on Dec 28, 2026 be between 7° and 8.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCEDDB-26DEC28-B9.95 | Will the maximum temperature in Berlin on Dec 28, 2026 be between 9° and 10.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCEDDB-26DEC28-T12.9 | Will the maximum temperature in Berlin on Dec 28, 2026 be 13° or above? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCEDDB-26DEC28-T5 | Will the maximum temperature in Berlin on Dec 28, 2026 be 4.9° or below? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCEGLL-26DEC28-B11.95 | Will the maximum temperature in London on Dec 28, 2026 be between 11° and 12.9°, inclusive? | 0.0000 | 0.0000 | 62857.368 |
| KXHIGHCEGLL-26DEC28-B13.95 | Will the maximum temperature in London on Dec 28, 2026 be between 13° and 14.9°, inclusive? | 0.0000 | 0.0000 | 62857.368 |
| KXHIGHCEGLL-26DEC28-B7.95 | Will the maximum temperature in London on Dec 28, 2026 be between 7° and 8.9°, inclusive? | 0.0000 | 0.0000 | 62857.368 |
| KXHIGHCEGLL-26DEC28-B9.95 | Will the maximum temperature in London on Dec 28, 2026 be between 9° and 10.9°, inclusive? | 0.0000 | 0.0000 | 62857.368 |
| KXHIGHCEGLL-26DEC28-T14.9 | Will the maximum temperature in London on Dec 28, 2026 be 15° or above? | 0.0000 | 0.0000 | 62857.368 |
| KXHIGHCEGLL-26DEC28-T7 | Will the maximum temperature in London on Dec 28, 2026 be 6.9° or below? | 0.0000 | 0.0000 | 62857.368 |
| KXHIGHCEHAM-26DEC28-B11.95 | Will the maximum temperature in Amsterdam on Dec 28, 2026 be between 11° and 12.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCEHAM-26DEC28-B13.95 | Will the maximum temperature in Amsterdam on Dec 28, 2026 be between 13° and 14.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCEHAM-26DEC28-B7.95 | Will the maximum temperature in Amsterdam on Dec 28, 2026 be between 7° and 8.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCEHAM-26DEC28-B9.95 | Will the maximum temperature in Amsterdam on Dec 28, 2026 be between 9° and 10.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCEHAM-26DEC28-T14.9 | Will the maximum temperature in Amsterdam on Dec 28, 2026 be 15° or above? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCEHAM-26DEC28-T7 | Will the maximum temperature in Amsterdam on Dec 28, 2026 be 6.9° or below? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCLSGG-26DEC28-B11.95 | Will the maximum temperature in Geneva on Dec 28, 2026 be between 11° and 12.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCLSGG-26DEC28-B5.95 | Will the maximum temperature in Geneva on Dec 28, 2026 be between 5° and 6.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCLSGG-26DEC28-B7.95 | Will the maximum temperature in Geneva on Dec 28, 2026 be between 7° and 8.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCLSGG-26DEC28-B9.95 | Will the maximum temperature in Geneva on Dec 28, 2026 be between 9° and 10.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCLSGG-26DEC28-T12.9 | Will the maximum temperature in Geneva on Dec 28, 2026 be 13° or above? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCLSGG-26DEC28-T5 | Will the maximum temperature in Geneva on Dec 28, 2026 be 4.9° or below? | 0.0000 | 0.0000 | 59257.368 |
| KXHIGHCLTFM-26DEC28-B3.95 | Will the maximum temperature in Istanbul on Dec 28, 2026 be between 3° and 4.9°, inclusive? | 0.0000 | 0.0000 | 52057.368 |
| KXHIGHCLTFM-26DEC28-B5.95 | Will the maximum temperature in Istanbul on Dec 28, 2026 be between 5° and 6.9°, inclusive? | 0.0000 | 0.0000 | 52057.368 |
| KXHIGHCLTFM-26DEC28-B7.95 | Will the maximum temperature in Istanbul on Dec 28, 2026 be between 7° and 8.9°, inclusive? | 0.0000 | 0.0000 | 52057.368 |
| KXHIGHCLTFM-26DEC28-B9.95 | Will the maximum temperature in Istanbul on Dec 28, 2026 be between 9° and 10.9°, inclusive? | 0.0000 | 0.0000 | 52057.368 |
| KXHIGHCLTFM-26DEC28-T10.9 | Will the maximum temperature in Istanbul on Dec 28, 2026 be 11° or above? | 0.0000 | 0.0000 | 52057.368 |
| KXHIGHCLTFM-26DEC28-T3 | Will the maximum temperature in Istanbul on Dec 28, 2026 be 2.9° or below? | 0.0000 | 0.0000 | 52057.368 |
| KXHIGHCRJTT-26DEC28-B10.95 | Will the maximum temperature in Tokyo on Dec 28, 2026 be between 10° and 11.9°, inclusive? | 0.0000 | 0.0000 | 30457.368 |
| KXHIGHCRJTT-26DEC28-B12.95 | Will the maximum temperature in Tokyo on Dec 28, 2026 be between 12° and 13.9°, inclusive? | 0.0000 | 0.0000 | 30457.368 |
| KXHIGHCRJTT-26DEC28-B6.95 | Will the maximum temperature in Tokyo on Dec 28, 2026 be between 6° and 7.9°, inclusive? | 0.0000 | 0.0000 | 30457.368 |
| KXHIGHCRJTT-26DEC28-B8.95 | Will the maximum temperature in Tokyo on Dec 28, 2026 be between 8° and 9.9°, inclusive? | 0.0000 | 0.0000 | 30457.368 |
| KXHIGHCRJTT-26DEC28-T13.9 | Will the maximum temperature in Tokyo on Dec 28, 2026 be 14° or above? | 0.0000 | 0.0000 | 30457.368 |
| KXHIGHCRJTT-26DEC28-T6 | Will the maximum temperature in Tokyo on Dec 28, 2026 be 5.9° or below? | 0.0000 | 0.0000 | 30457.368 |
| KXHIGHCRKSI-26DEC28-B-0.05 | Will the maximum temperature in Seoul on Dec 28, 2026 be between -1° and 0.9°, inclusive? | 0.0000 | 0.0000 | 30457.368 |
| KXHIGHCRKSI-26DEC28-B1.95 | Will the maximum temperature in Seoul on Dec 28, 2026 be between 1° and 2.9°, inclusive? | 0.0000 | 0.0000 | 30457.368 |
| KXHIGHCRKSI-26DEC28-B3.95 | Will the maximum temperature in Seoul on Dec 28, 2026 be between 3° and 4.9°, inclusive? | 0.0000 | 0.0000 | 30457.368 |
| KXHIGHCRKSI-26DEC28-B5.95 | Will the maximum temperature in Seoul on Dec 28, 2026 be between 5° and 6.9°, inclusive? | 0.0000 | 0.0000 | 30457.368 |
| KXHIGHCRKSI-26DEC28-T-1 | Will the maximum temperature in Seoul on Dec 28, 2026 be -1.1° or below? | 0.0000 | 0.0000 | 30457.368 |
| KXHIGHCRKSI-26DEC28-T6.9 | Will the maximum temperature in Seoul on Dec 28, 2026 be 7° or above? | 0.0000 | 0.0000 | 30457.368 |
| KXHIGHCSBGR-26DEC28-B26.95 | Will the maximum temperature in São Paulo on Dec 28, 2026 be between 26° and 27.9°, inclusive? | 0.0000 | 0.0000 | 73657.368 |
| KXHIGHCSBGR-26DEC28-B28.95 | Will the maximum temperature in São Paulo on Dec 28, 2026 be between 28° and 29.9°, inclusive? | 0.0000 | 0.0000 | 73657.368 |
| KXHIGHCSBGR-26DEC28-B30.95 | Will the maximum temperature in São Paulo on Dec 28, 2026 be between 30° and 31.9°, inclusive? | 0.0000 | 0.0000 | 73657.368 |
| KXHIGHCSBGR-26DEC28-B32.95 | Will the maximum temperature in São Paulo on Dec 28, 2026 be between 32° and 33.9°, inclusive? | 0.0000 | 0.0000 | 73657.368 |
| KXHIGHCSBGR-26DEC28-T26 | Will the maximum temperature in São Paulo on Dec 28, 2026 be 25.9° or below? | 0.0000 | 0.0000 | 73657.368 |
| KXHIGHCSBGR-26DEC28-T33.9 | Will the maximum temperature in São Paulo on Dec 28, 2026 be 34° or above? | 0.0000 | 0.0000 | 73657.368 |
| KXHIGHCVHHH-26DEC28-B13.95 | Will the maximum temperature in Hong Kong on Dec 28, 2026 be between 13° and 14.9°, inclusive? | 0.0000 | 0.0000 | 34057.368 |
| KXHIGHCVHHH-26DEC28-B15.95 | Will the maximum temperature in Hong Kong on Dec 28, 2026 be between 15° and 16.9°, inclusive? | 0.0000 | 0.0000 | 34057.368 |
| KXHIGHCVHHH-26DEC28-B17.95 | Will the maximum temperature in Hong Kong on Dec 28, 2026 be between 17° and 18.9°, inclusive? | 0.0000 | 0.0000 | 34057.368 |
| KXHIGHCVHHH-26DEC28-B19.95 | Will the maximum temperature in Hong Kong on Dec 28, 2026 be between 19° and 20.9°, inclusive? | 0.0000 | 0.0000 | 34057.368 |
| KXHIGHCVHHH-26DEC28-T13 | Will the maximum temperature in Hong Kong on Dec 28, 2026 be 12.9° or below? | 0.0000 | 0.0000 | 34057.368 |
| KXHIGHCVHHH-26DEC28-T20.9 | Will the maximum temperature in Hong Kong on Dec 28, 2026 be 21° or above? | 0.0000 | 0.0000 | 34057.368 |
| KXLOWCEBBR-26DEC28-B10.95 | Will the minimum temperature in Brussels on Dec 28, 2026 be between 10° and 11.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCEBBR-26DEC28-B4.95 | Will the minimum temperature in Brussels on Dec 28, 2026 be between 4° and 5.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCEBBR-26DEC28-B6.95 | Will the minimum temperature in Brussels on Dec 28, 2026 be between 6° and 7.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCEBBR-26DEC28-B8.95 | Will the minimum temperature in Brussels on Dec 28, 2026 be between 8° and 9.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCEBBR-26DEC28-T11.9 | Will the minimum temperature in Brussels on Dec 28, 2026 be 12° or above? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCEBBR-26DEC28-T4 | Will the minimum temperature in Brussels on Dec 28, 2026 be 3.9° or below? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCEDDB-26DEC28-B0.95 | Will the minimum temperature in Berlin on Dec 28, 2026 be between 0° and 1.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCEDDB-26DEC28-B2.95 | Will the minimum temperature in Berlin on Dec 28, 2026 be between 2° and 3.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCEDDB-26DEC28-B4.95 | Will the minimum temperature in Berlin on Dec 28, 2026 be between 4° and 5.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCEDDB-26DEC28-B6.95 | Will the minimum temperature in Berlin on Dec 28, 2026 be between 6° and 7.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCEDDB-26DEC28-T0 | Will the minimum temperature in Berlin on Dec 28, 2026 be -0.1° or below? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCEDDB-26DEC28-T7.9 | Will the minimum temperature in Berlin on Dec 28, 2026 be 8° or above? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCEGLL-26DEC28-B10.95 | Will the minimum temperature in London on Dec 28, 2026 be between 10° and 11.9°, inclusive? | 0.0000 | 0.0000 | 62857.368 |
| KXLOWCEGLL-26DEC28-B4.95 | Will the minimum temperature in London on Dec 28, 2026 be between 4° and 5.9°, inclusive? | 0.0000 | 0.0000 | 62857.368 |
| KXLOWCEGLL-26DEC28-B6.95 | Will the minimum temperature in London on Dec 28, 2026 be between 6° and 7.9°, inclusive? | 0.0000 | 0.0000 | 62857.368 |
| KXLOWCEGLL-26DEC28-B8.95 | Will the minimum temperature in London on Dec 28, 2026 be between 8° and 9.9°, inclusive? | 0.0000 | 0.0000 | 62857.368 |
| KXLOWCEGLL-26DEC28-T11.9 | Will the minimum temperature in London on Dec 28, 2026 be 12° or above? | 0.0000 | 0.0000 | 62857.368 |
| KXLOWCEGLL-26DEC28-T4 | Will the minimum temperature in London on Dec 28, 2026 be 3.9° or below? | 0.0000 | 0.0000 | 62857.368 |
| KXLOWCEHAM-26DEC28-B10.95 | Will the minimum temperature in Amsterdam on Dec 28, 2026 be between 10° and 11.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCEHAM-26DEC28-B4.95 | Will the minimum temperature in Amsterdam on Dec 28, 2026 be between 4° and 5.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCEHAM-26DEC28-B6.95 | Will the minimum temperature in Amsterdam on Dec 28, 2026 be between 6° and 7.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCEHAM-26DEC28-B8.95 | Will the minimum temperature in Amsterdam on Dec 28, 2026 be between 8° and 9.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCEHAM-26DEC28-T11.9 | Will the minimum temperature in Amsterdam on Dec 28, 2026 be 12° or above? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCEHAM-26DEC28-T4 | Will the minimum temperature in Amsterdam on Dec 28, 2026 be 3.9° or below? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCLSGG-26DEC28-B-0.05 | Will the minimum temperature in Geneva on Dec 28, 2026 be between -1° and 0.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCLSGG-26DEC28-B1.95 | Will the minimum temperature in Geneva on Dec 28, 2026 be between 1° and 2.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCLSGG-26DEC28-B3.95 | Will the minimum temperature in Geneva on Dec 28, 2026 be between 3° and 4.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCLSGG-26DEC28-B5.95 | Will the minimum temperature in Geneva on Dec 28, 2026 be between 5° and 6.9°, inclusive? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCLSGG-26DEC28-T-1 | Will the minimum temperature in Geneva on Dec 28, 2026 be -1.1° or below? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCLSGG-26DEC28-T6.9 | Will the minimum temperature in Geneva on Dec 28, 2026 be 7° or above? | 0.0000 | 0.0000 | 59257.368 |
| KXLOWCLTFM-26DEC28-B1.95 | Will the minimum temperature in Istanbul on Dec 28, 2026 be between 1° and 2.9°, inclusive? | 0.0000 | 0.0000 | 52057.368 |
| KXLOWCLTFM-26DEC28-B3.95 | Will the minimum temperature in Istanbul on Dec 28, 2026 be between 3° and 4.9°, inclusive? | 0.0000 | 0.0000 | 52057.368 |
| KXLOWCLTFM-26DEC28-B5.95 | Will the minimum temperature in Istanbul on Dec 28, 2026 be between 5° and 6.9°, inclusive? | 0.0000 | 0.0000 | 52057.368 |
| KXLOWCLTFM-26DEC28-B7.95 | Will the minimum temperature in Istanbul on Dec 28, 2026 be between 7° and 8.9°, inclusive? | 0.0000 | 0.0000 | 52057.368 |
| KXLOWCLTFM-26DEC28-T1 | Will the minimum temperature in Istanbul on Dec 28, 2026 be 0.9° or below? | 0.0000 | 0.0000 | 52057.368 |
| KXLOWCLTFM-26DEC28-T8.9 | Will the minimum temperature in Istanbul on Dec 28, 2026 be 9° or above? | 0.0000 | 0.0000 | 52057.368 |
| KXLOWCRJTT-26DEC28-B-1.05 | Will the minimum temperature in Tokyo on Dec 28, 2026 be between -2° and -0.1°, inclusive? | 0.0000 | 0.0000 | 30457.368 |
| KXLOWCRJTT-26DEC28-B0.95 | Will the minimum temperature in Tokyo on Dec 28, 2026 be between 0° and 1.9°, inclusive? | 0.0000 | 0.0000 | 30457.368 |
| KXLOWCRJTT-26DEC28-B2.95 | Will the minimum temperature in Tokyo on Dec 28, 2026 be between 2° and 3.9°, inclusive? | 0.0000 | 0.0000 | 30457.368 |
| KXLOWCRJTT-26DEC28-B4.95 | Will the minimum temperature in Tokyo on Dec 28, 2026 be between 4° and 5.9°, inclusive? | 0.0000 | 0.0000 | 30457.368 |
| KXLOWCRJTT-26DEC28-T-2 | Will the minimum temperature in Tokyo on Dec 28, 2026 be -2.1° or below? | 0.0000 | 0.0000 | 30457.368 |
| KXLOWCRJTT-26DEC28-T5.9 | Will the minimum temperature in Tokyo on Dec 28, 2026 be 6° or above? | 0.0000 | 0.0000 | 30457.368 |
| KXLOWCRKSI-26DEC28-B-1.05 | Will the minimum temperature in Seoul on Dec 28, 2026 be between -2° and -0.1°, inclusive? | 0.0000 | 0.0000 | 30457.368 |
| KXLOWCRKSI-26DEC28-B-3.05 | Will the minimum temperature in Seoul on Dec 28, 2026 be between -4° and -2.1°, inclusive? | 0.0000 | 0.0000 | 30457.368 |
| KXLOWCRKSI-26DEC28-B0.95 | Will the minimum temperature in Seoul on Dec 28, 2026 be between 0° and 1.9°, inclusive? | 0.0000 | 0.0000 | 30457.368 |
| KXLOWCRKSI-26DEC28-B2.95 | Will the minimum temperature in Seoul on Dec 28, 2026 be between 2° and 3.9°, inclusive? | 0.0000 | 0.0000 | 30457.368 |
| KXLOWCRKSI-26DEC28-T-4 | Will the minimum temperature in Seoul on Dec 28, 2026 be -4.1° or below? | 0.0000 | 0.0000 | 30457.368 |
| KXLOWCRKSI-26DEC28-T3.9 | Will the minimum temperature in Seoul on Dec 28, 2026 be 4° or above? | 0.0000 | 0.0000 | 30457.368 |
| KXLOWCSBGR-26DEC28-B18.95 | Will the minimum temperature in São Paulo on Dec 28, 2026 be between 18° and 19.9°, inclusive? | 0.0000 | 0.0000 | 73657.368 |
| KXLOWCSBGR-26DEC28-B20.95 | Will the minimum temperature in São Paulo on Dec 28, 2026 be between 20° and 21.9°, inclusive? | 0.0000 | 0.0000 | 73657.368 |
| KXLOWCSBGR-26DEC28-B22.95 | Will the minimum temperature in São Paulo on Dec 28, 2026 be between 22° and 23.9°, inclusive? | 0.0000 | 0.0000 | 73657.368 |
| KXLOWCSBGR-26DEC28-B24.95 | Will the minimum temperature in São Paulo on Dec 28, 2026 be between 24° and 25.9°, inclusive? | 0.0000 | 0.0000 | 73657.368 |
| KXLOWCSBGR-26DEC28-T18 | Will the minimum temperature in São Paulo on Dec 28, 2026 be 17.9° or below? | 0.0000 | 0.0000 | 73657.368 |
| KXLOWCSBGR-26DEC28-T25.9 | Will the minimum temperature in São Paulo on Dec 28, 2026 be 26° or above? | 0.0000 | 0.0000 | 73657.368 |
| KXLOWCVHHH-26DEC28-B10.95 | Will the minimum temperature in Hong Kong on Dec 28, 2026 be between 10° and 11.9°, inclusive? | 0.0000 | 0.0000 | 34057.368 |
| KXLOWCVHHH-26DEC28-B12.95 | Will the minimum temperature in Hong Kong on Dec 28, 2026 be between 12° and 13.9°, inclusive? | 0.0000 | 0.0000 | 34057.368 |
| KXLOWCVHHH-26DEC28-B6.95 | Will the minimum temperature in Hong Kong on Dec 28, 2026 be between 6° and 7.9°, inclusive? | 0.0000 | 0.0000 | 34057.368 |
| KXLOWCVHHH-26DEC28-B8.95 | Will the minimum temperature in Hong Kong on Dec 28, 2026 be between 8° and 9.9°, inclusive? | 0.0000 | 0.0000 | 34057.368 |
| KXLOWCVHHH-26DEC28-T13.9 | Will the minimum temperature in Hong Kong on Dec 28, 2026 be 14° or above? | 0.0000 | 0.0000 | 34057.368 |
| KXLOWCVHHH-26DEC28-T6 | Will the minimum temperature in Hong Kong on Dec 28, 2026 be 5.9° or below? | 0.0000 | 0.0000 | 34057.368 |
_No forecast revision or actual-weather series was collected by this pack. Forecast revisions, actual conditions, and news attribution remain required before a weather trading conclusion._

## Questions to answer to significantly increase performance

1. Does estimator disagreement predict calibration error out-of-sample, rather than only in-sample?
2. Does the market-anchored blend beat model-only and market-only log-loss on held-out games?
3. Which validation gate blocks the most genuinely positive-EV signals, and is that a data or edge problem?
4. Does the pinned home-court estimate remain calibrated as official finals accumulate?
5. Do injury-report revisions change simulated minutes, game flow, and win probability by the predicted amount?
6. Are rest, back-to-back, three-in-four, and travel penalties calibrated out-of-sample?
7. Does rho-adjusted parlay pricing beat the naive product on held-out settled parlays?
8. How do NWS forecast revisions and unexpected weather affect contract prices and resolution?
9. Does price converge toward model probability as seconds-to-close approaches zero?
10. Which live demo price jumps of at least $0.10 coincide with verifiable official news, forecast revisions, or resolution events, and which remain unexplained?
11. How many eligible series have constant prices or undefined correlations, and can additional timestamped quotes resolve them?
12. Do reliable series with at least 10 unique timestamped points show stable out-of-sample correlation after controlling for settlement and duplicate ticks?
13. Are 9-of-10 player form screens persistent after multiple-testing correction?
14. Do actual Kalshi fees and spread at fills match the assumed EV formula?
15. What settled sample size is needed before ROI rankings are distinguishable from luck?
16. Do event and strategy ROI rankings remain stable after uncertainty intervals, multiple-comparison correction, and out-of-sample validation?
17. Only 0 realized historical trade row(s) are available; should data collection take priority over threshold tuning?

## Errors and Flagged for Review

_No rows._

- Live verification requires the Actions artifact/result; sandbox network restrictions are not evidence that Kalshi itself failed.
- A single snapshot is not a 24/7 tracker and does not establish news causation.
- Market category/league labels are heuristics until checked against official series metadata.
- Historical synthetic rows, if present, are flagged and never used as verified performance.
- See the sibling `RESEARCH_LIMITATIONS` artifact and GitHub Issue #86 for manual review and integration handoff.

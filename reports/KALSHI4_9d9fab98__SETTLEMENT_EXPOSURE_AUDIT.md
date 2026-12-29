# KALSHI 4.0 — Settlement-Starvation & Exposure Audit (session 9d9fab98)

_Generated 2026-12-29T02:38:47.876200+00:00 by `savehumanity/kalshi4_9d9fab98.py` (issue #296) · DB `data/savehumanity.db` · SHA-256 `50cfeb7240e2d6e4…` · 19,349,504 bytes · opened READ-ONLY · demo money only, no orders, no settlement writes._

> A `games` final is **not** a Kalshi settlement. `settleable_from_resolution` means a `market_resolutions` row exists for the ticker — the authoritative input for a settler such as the #262/#270 settlement bridge (not duplicated here).

## Headline

- Trades total: **19** (by status: `closed`×2, `executed`×15, `resting`×2)
- Settled with PnL: **2** · PnL $-0.59
- Open trades: **17** · exposure $67.47 · 7.00 units · overdue (event date past): **9**
- Open & settleable from a Kalshi resolution: **0** · open with a `games` final: **0**
- `settlements` table rows: **0** · `market_resolutions` rows: **600** (for traded tickers: **0**)

## Verdicts

- INSUFFICIENT SAMPLE: 2 settled trades (< 30 required) — no strategy ranking, promotion or retirement is statistically supported.
- SETTLEMENT STARVATION: no traded ticker has a market_resolutions row; the resolver universe does not cover the traded (NBA game) series.
- OVERDUE OPEN EXPOSURE: 9 open trade(s) whose event date has passed remain executed/resting with no resolution or final — exposure cannot be released until verified settlement lands.
- SIMULATION DUPLICATES (#277): 48 of 56 simulation rows are exact payload repeats from before the #275 insert-dedupe; new inserts are deduped, historic rows remain.
- SIMULATION COVERAGE GAP (#277): 37 of 41 games have no persisted simulation (slate-sim persistence landed in session 9d9fab98; historic slate games predate it and are not backfilled here).

## Open trades

| Ticker | Side | Status | Price | Contracts | Units | Placed (UTC) | Event date | Age (d) | Resolution | Games final | Flags |
|---|---|---|---:|---:|---:|---|---|---:|---|---|---|
| `KXNBAGAME-26DEC26PHXDAL-PHX` | yes | executed | 0.36 | 6 | 0.25 | 2026-12-26T00:45:21.552479+00:00 | 2026-12-26 | 3.079 | — | no | EVENT_DATE_PAST_STILL_OPEN, EXECUTED_WITHOUT_RESOLUTION |
| `KXNBAGAME-26DEC26MEMLAC-LAC` | yes | executed | 0.25 | 10 | 0.25 | 2026-12-26T00:45:21.591608+00:00 | 2026-12-26 | 3.079 | — | no | EVENT_DATE_PAST_STILL_OPEN, EXECUTED_WITHOUT_RESOLUTION |
| `KXNBAGAME-26DEC26CHAATL-CHA` | yes | executed | 0.37 | 6 | 0.25 | 2026-12-26T00:45:21.614424+00:00 | 2026-12-26 | 3.079 | — | no | EVENT_DATE_PAST_STILL_OPEN, EXECUTED_WITHOUT_RESOLUTION |
| `KXNBAGAME-26DEC27PHILAC-LAC` | yes | executed | 0.29 | 8 | 0.25 | 2026-12-26T00:45:21.739204+00:00 | 2026-12-27 | 3.079 | — | no | EVENT_DATE_PAST_STILL_OPEN, EXECUTED_WITHOUT_RESOLUTION |
| `KXNBAGAME-26DEC27CHAMIA-CHA` | yes | executed | 0.35 | 7 | 0.25 | 2026-12-26T00:45:21.770918+00:00 | 2026-12-27 | 3.079 | — | no | EVENT_DATE_PAST_STILL_OPEN, EXECUTED_WITHOUT_RESOLUTION |
| `KXNBAGAME-26DEC27MILORL-MIL` | yes | executed | 0.27 | 9 | 0.25 | 2026-12-26T00:45:21.799224+00:00 | 2026-12-27 | 3.079 | — | no | EVENT_DATE_PAST_STILL_OPEN, EXECUTED_WITHOUT_RESOLUTION |
| `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | executed | 0.29 | 8 | 0.25 | 2026-12-26T00:45:21.822031+00:00 | 2026-12-27 | 3.079 | — | no | EVENT_DATE_PAST_STILL_OPEN, EXECUTED_WITHOUT_RESOLUTION |
| `KXNBAGAME-26DEC28CLEBOS-CLE` | yes | executed | 0.21 | 11 | 0.25 | 2026-12-26T00:45:21.870839+00:00 | 2026-12-28 | 3.079 | — | no | EVENT_DATE_PAST_STILL_OPEN, EXECUTED_WITHOUT_RESOLUTION |
| `KXNBAGAME-26DEC28MINDEN-MIN` | yes | executed | 0.35 | 14 | 0.5 | 2026-12-28T07:12:16.166488+00:00 | 2026-12-28 | 0.81 | — | no | EVENT_DATE_PAST_STILL_OPEN, EXECUTED_WITHOUT_RESOLUTION |
| `KXNBAGAME-26DEC29MIADAL-MIA` | yes | executed | 0.47 | 10 | 0.5 | 2026-12-28T07:12:16.361767+00:00 | 2026-12-29 | 0.81 | — | no | DUPLICATE_OPEN_TICKER_SIDE, SAME_EVENT_MULTI_LEG_OPEN, EXECUTED_WITHOUT_RESOLUTION |
| `KXNBAGAME-26DEC29PHISAC-SAC` | yes | executed | 0.24 | 20 | 0.5 | 2026-12-28T07:12:16.487619+00:00 | 2026-12-29 | 0.81 | — | no | EXECUTED_WITHOUT_RESOLUTION |
| `KXNBAGAME-26DEC29LACIND-LAC` | yes | executed | 0.25 | 40 | 1 | 2026-12-28T07:12:16.593239+00:00 | 2026-12-29 | 0.81 | — | no | EXECUTED_WITHOUT_RESOLUTION |
| `KXNBAGAME-26DEC31MILATL-MIL` | yes | executed | 0.28 | 17 | 0.5 | 2026-12-28T07:12:16.756410+00:00 | 2026-12-31 | 0.81 | — | no | EXECUTED_WITHOUT_RESOLUTION |
| `KXNBAGAME-26DEC31ORLIND-ORL` | yes | executed | 0.5 | 10 | 0.5 | 2026-12-28T07:12:16.846973+00:00 | 2026-12-31 | 0.81 | — | no | EXECUTED_WITHOUT_RESOLUTION |
| `KXNBAGAME-26DEC31LACCLE-LAC` | yes | executed | 0.25 | 40 | 1 | 2026-12-28T07:12:16.951833+00:00 | 2026-12-31 | 0.81 | — | no | EXECUTED_WITHOUT_RESOLUTION |
| `KXNBAGAME-26DEC29MIADAL-DAL` | no | resting | 0.45 | 5 | 0.25 | 2026-12-28T08:06:58.980437+00:00 | 2026-12-29 | 0.772 | — | no | SAME_EVENT_MULTI_LEG_OPEN |
| `KXNBAGAME-26DEC29MIADAL-MIA` | yes | resting | 0.47 | 5 | 0.25 | 2026-12-28T08:06:58.980437+00:00 | 2026-12-29 | 0.772 | — | no | DUPLICATE_OPEN_TICKER_SIDE, SAME_EVENT_MULTI_LEG_OPEN |

## Simulations (Issue #277)

- Rows: **56** · distinct payloads: **8** · duplicate rows: **48**
- Games: 41 total · with simulations: **4** · without: **37** · sim rows whose game is absent from `games`: 0

Top games by simulation rows:

| Game | Rows |
|---|---:|
| `SEED-NBA-20261226-AUR-EMP` | 14 |
| `SEED-NFL-20261227-MTN-SUM` | 14 |
| `SEED-NBA-20261227-HAR-LAK` | 14 |
| `SEED-NCAA-20261228-GLK-PAC` | 14 |

## Markets coverage

- `markets` rows: **37,472** · category `Other`/null share: **0.0046**
- By category: `NBA`×13793, `NFL`×5529, `Crypto`×3822, `Finance`×2792, `Multivariate (MVE)`×1959, `Esports`×1593, `Soccer`×1339, `Economics`×1070, `Intl Basketball`×883, `NHL`×775, `Weather`×687, `NCAA Men's Basketball`×664, `NCAA Football`×633, `NCAA Women's Basketball`×631, `Culture`×336, `Commodities`×330, `Other`×171, `Baseball`×133, `Intl Hockey`×96, `Tennis`×80, `Cricket`×54, `Politics`×47, `Mentions`×29, `Perps/Futures`×17, `Tech/Science`×9.

Top series: `KXNBATOTALPRECISE`×5240, `KXNFLPASSYDSPRECISE`×2795, `KXNASDAQ100U`×2612, `KXXRP`×1471, `KXXRPD`×1387, `KXESOCCERGAME`×1230, `KXMVECROSSCATEGORY`×1104, `KXMVEONEMISS`×836, `KXNFLRSHYDSPRECISE`×756, `KXNBATEAMTOTAL`×475.

## Recommended next actions (in order)

1. Land verified finals/resolutions for the **traded** series (settlement bridge #262/PR #270; resolver coverage of KXNBAGAME) so executed trades can actually close — until then every ROI cell stays PROVISIONAL.
2. Run this audit in Actions after each settlement ingest; treat any growth in `EVENT_DATE_PAST_STILL_OPEN` as a settlement-pipeline defect, not as trading performance.
3. Do not promote/retire any strategy below 30 settled trades; the gate-count sweep (#292) already showed its only 'supported' cells are fragile on a two-day TEST window.

_Method: event dates are parsed from Kalshi tickers (`26DEC29` → 2026-12-29); game status is joined via `markets.game_id`; no value in this report is hand-entered._

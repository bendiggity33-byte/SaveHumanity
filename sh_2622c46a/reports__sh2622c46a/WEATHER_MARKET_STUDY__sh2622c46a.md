# WEATHER MARKET STUDY — sh2622c46a

- Session: `sh2622c46a` (claim #213, branch `arena/2622c46a-savehumanity`) | Generated (UTC): 2026-12-28T00:41:47.240001+00:00 | Today (user tz): 2026-12-28
- Source DB (read-only): `data/savehumanity.db` sha256 `6e8c9d49f3d083dcdaa3e026…` | Ledger verify: `{'ok': True, 'entries': 656, 'first_bad_seq': None, 'reason': ''}`
- Kalshi: DEMO only. Live probe present: False (sandbox egress blocked; see Limitations)
- Labels: SEED = synthetic fixture (never performance) · DEMO = Kalshi demo account · PROBE = Actions-fetched live snapshot


- weather_events rows: 18 revisions stored (see below); weather_actuals rows: 0.
- Kalshi Weather-category markets in snapshot: 120 (quoted: 0).
- Ticks for KXHIGH-SEED-DEMO in price_ticks: 6 (source SEED_SYNTHETIC).

## Deduped revision series

| Ticker | TS (UTC) | Forecast | Source |
| --- | --- | --- | --- |
| KXHIGH-SEED-DEMO | 2026-12-25T19:11:18Z | 58.5 | SEED_SYNTHETIC |
| KXHIGH-SEED-DEMO | 2026-12-25T20:11:18Z | 61.0 | SEED_SYNTHETIC |
| KXHIGH-SEED-DEMO | 2026-12-25T21:11:08Z | 60.2 | SEED_SYNTHETIC |
| KXHIGH-SEED-DEMO | 2026-12-25T22:32:24Z | 58.5 | SEED_SYNTHETIC |
| KXHIGH-SEED-DEMO | 2026-12-25T23:32:24Z | 61.0 | SEED_SYNTHETIC |
| KXHIGH-SEED-DEMO | 2026-12-26T00:32:14Z | 60.2 | SEED_SYNTHETIC |
| KXHIGH-SEED-DEMO | 2026-12-26T19:18:10Z | 58.5 | SEED_SYNTHETIC |
| KXHIGH-SEED-DEMO | 2026-12-26T20:18:10Z | 61.0 | SEED_SYNTHETIC |
| KXHIGH-SEED-DEMO | 2026-12-26T21:18:00Z | 60.2 | SEED_SYNTHETIC |

Stored revisions: 18 → deduped (same ticker/value within 300s collapsed): 9.

## Event study: forecast revision → price change

- Window 900s: events with usable price 2, mean Δprice 0.0800, mean |Δprice| 0.0800.

- Window 3600s: events with usable price 2, mean Δprice 0.0800, mean |Δprice| 0.0800.

- Corr(forecast Δ, Δprice@900s): n/a

| Ticker | Revision TS | Forecast Δ | Pre mid $ | Δprice 900s | Δprice 3600s |
| --- | --- | --- | --- | --- | --- |
| KXHIGH-SEED-DEMO | 2026-12-25T20:11:18Z | 2.5 | n/a | n/a | n/a |
| KXHIGH-SEED-DEMO | 2026-12-25T21:11:08Z | -0.8 | n/a | n/a | n/a |
| KXHIGH-SEED-DEMO | 2026-12-25T22:32:24Z | -1.7 | n/a | n/a | n/a |
| KXHIGH-SEED-DEMO | 2026-12-25T23:32:24Z | 2.5 | n/a | n/a | n/a |
| KXHIGH-SEED-DEMO | 2026-12-26T00:32:14Z | -0.8 | n/a | n/a | n/a |
| KXHIGH-SEED-DEMO | 2026-12-26T19:18:10Z | -1.7 | 0.420 | 0.080 | 0.080 |
| KXHIGH-SEED-DEMO | 2026-12-26T20:18:10Z | 2.5 | 0.500 | 0.080 | 0.080 |
| KXHIGH-SEED-DEMO | 2026-12-26T21:18:00Z | -0.8 | 0.580 | n/a | n/a |

## Verdict
The only weather series in the DB is the SEED demo ticker with ~6 ticks whose spacing does not align to revision windows, and there are zero weather_actuals. The 2 usable event-study rows both show Δprice=+0.08 regardless of forecast-delta sign (−1.7 and +2.5) — that is the seed tick ramp (0.42→0.50→0.58), not a market response. **No live weather effect (lead/lag, revision beta, surprise response) is estimable from this snapshot.** The method above is the frozen protocol for when live data exists: dedupe revisions → align cleaned quoted ticks → pre/post windows 900s/3600s → report corr(forecast Δ, Δprice) and mean |Δ| by |forecast Δ| tercile, split by direction vs threshold. Flagged, not filled with invented station mappings.

# KXHIGHNY-26DEC27 close study: price vs. observed maximum (Kalshi DEMO)

**Status: market closed, not yet settled.** Close time 2026-12-28T04:59:00Z. Result field empty at read time. No order was placed, and nothing here is a trade.

## 1. What the market showed at close (last prints, not quotes)
Every bucket had `yes_bid` 0.00 and `yes_ask` 1.00 at read time, so there is no two-sided book. The `last_price` is the last trade before close. It is a price record, not a tradable quote.

| Bucket | Range | Last print | yes bid / ask | Volume | Open interest |
|---|---|---|---|---|---|
| 26DEC27-T46 | <46 (45 or below) | 0.01 | 0.00 / 1.00 | 181.81 | 163.00 |
| 26DEC27-B46.5 | 46-47 | 0.98 | 0.00 / 1.00 | 2710.56 | 1259.50 |
| 26DEC27-B48.5 | 48-49 | 0.24 | 0.00 / 1.00 | 1772.94 | 409.20 |
| 26DEC27-B50.5 | 50-51 | 0.23 | 0.00 / 1.00 | 49.25 | 19.25 |
| 26DEC27-B52.5 | 52-53 | 0.06 | 0.00 / 1.00 | 7.00 | 7.00 |
| 26DEC27-T53 | >53 (54 or above) | 0.82 | 0.00 / 1.00 | 2.36 | 2.00 |

Source: `data/raw/kalshi_kxhighny_26dec27_close_snapshot__37TNXVNDNC5YTJCG34G50HXNQG.json` (Kalshi event endpoint, chunks 0–2 of 3).

## 2. What KNYC recorded for the local day
Maximum through the last reading: **7.8 °C = 46.0 °F**, first reached at **2026-12-27T16:51:00Z**, the 16:51Z reading. The last reading is 2026-12-28T04:51:00Z.

| Time (UTC, Dec 27/28) | °C | °F |
|---|---|---|
| 05:51Z 12-27 | 6.1 | 43.0 |
| 06:51Z 12-27 | 6.1 | 43.0 |
| 07:51Z 12-27 | 6.1 | 43.0 |
| 08:51Z 12-27 | 5.0 | 41.0 |
| 09:51Z 12-27 | 5.0 | 41.0 |
| 10:51Z 12-27 | 3.3 | 37.9 |
| 11:51Z 12-27 | 2.2 | 36.0 |
| 12:51Z 12-27 | 4.4 | 39.9 |
| 13:51Z 12-27 | 5.0 | 41.0 |
| 14:51Z 12-27 | 6.1 | 43.0 |
| 15:51Z 12-27 | 7.2 | 45.0 |
| 16:51Z 12-27 | 7.8 | 46.0 |
| 17:51Z 12-27 | 7.8 | 46.0 |
| 18:51Z 12-27 | 7.8 | 46.0 |
| 19:51Z 12-27 | 7.8 | 46.0 |
| 20:51Z 12-27 | 7.2 | 45.0 |
| 21:51Z 12-27 | 7.2 | 45.0 |
| 22:51Z 12-27 | 7.2 | 45.0 |
| 23:51Z 12-27 | 6.7 | 44.1 |
| 00:51Z 12-28 | 7.2 | 45.0 |
| 01:51Z 12-28 | 7.2 | 45.0 |
| 02:38Z 12-28 | 7.2 | 45.0 |
| 02:51Z 12-28 | 7.2 | 45.0 |
| 03:51Z 12-28 | 7.2 | 45.0 |
| 04:12Z 12-28 | 7.8 | 46.0 |
| 04:51Z 12-28 | 7.8 | 46.0 |

Source: `data/raw/knyc_observations_2026-12-27__5VXTCXM72VX21VPAX1AW2Y3KD4.json` (api.weather.gov, chunks 0–7 of 8).

## 3. Logic check (the floor rule)
- The daily maximum cannot fall during the local day. From 16:51Z onward the floor was 46 °F.
- **T46 (below 46)** was therefore logically NO from 16:51Z on. Its last print of 0.01 agrees, and its volume was 181.81.
- **B46.5 (46–47)** needed the max to stay at 46 or 47. The feed supports that. Its last print of 0.98 is on 2,710.56 contracts of volume.
- **B48.5 (48–49)** last printed 0.24 on 1,772.94 contracts. **B50.5** printed 0.23 on only 49.25. Both need the max to rise to 48 or more. The feed shows no such rise through its last reading (04:51Z).
- **T53 (above 53)** last printed 0.82 on only 2.36 contracts. **B52.5** printed 0.06 on 7.00. On volume this thin, a last print can be stale, so it is not evidence of anything.

**What this study can and cannot say.** The market closed at 04:59Z, about 8 minutes after the last reading, so the prices reflect what traders expected for the rest of the day. The B48.5 and B50.5 prints are the open question. They are not a finding of mispricing. They are only consistent with some chance that the max rose after the feed's last reading. Settling that needs the CLI or the Weather Company value, and a price history rather than close prints.

## 4. Limitations
- **Not settlement.** Kalshi settles on The Weather Company CLINYC. The NWS CLI for Dec 27 is not in this sandbox yet.
- **First local hour missing.** The feed has no readings from 05:00Z to 05:50Z (see the Dec 25 gap in the README). The local-day maximum could sit in that window.
- **Rounding.** 7.8 °C converts to 46.0 °F. A different rounding or source could shift the value by 1 °F.
- **Volume caveat.** Last prints on thin buckets (T53: 2.36 contracts; B50.5: 49.25) may be stale and are weak evidence.
- **No price history here.** This branch has no intraday price series for the event. The study cannot show how prices moved over time.
- **Clock conflict.** Kalshi `updated_time` values (2026-12-28T04:59Z) are later than the sandbox clock (about 2026-12-28T00:40Z when read). The task date (2026-12-25) also conflicts with both. The README flags this.
- **Floor rule not frozen.** The rule is post hoc. It must be pre-registered before any bet.

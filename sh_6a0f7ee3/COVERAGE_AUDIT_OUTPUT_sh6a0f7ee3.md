# Coverage audit — data/savehumanity.db

| sport | status | markets(cat) | markets(series) | two-sided | resolutions | games | stats | signals | trades |
|---|---|---|---|---|---|---|---|---|---|
| NHL | ingest_wired | 3465 | 2674 | 0.1% | 35 | 0 | 0 | 0 | 0 |
| Soccer | model_ready | 2357 | 2142 | 2.8% | 0 | 0 | 0 | 0 | 0 |
| Tennis | model_ready | 218 | 220 | 1.8% | 0 | 0 | 0 | 0 | 0 |
| Golf | research_only | 0 | 1 | n/a | 0 | 0 | 0 | 0 | 0 |
| MMA | research_only | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 |
| Cricket | research_only | 70 | 72 | 0.0% | 0 | 0 | 0 | 0 | 0 |
| Boxing | research_only | 0 | 8 | n/a | 0 | 0 | 0 | 0 | 0 |
| Rugby | research_only | 0 | 4 | n/a | 0 | 0 | 0 | 0 | 0 |

## Betting gates (nothing below is order-enabled)

- **NHL**: requires frozen SH-STRAT-007 (NHL) spec; SH-STRAT-005 universe does not include NHL
- **Soccer**: requires 3-way slate support + frozen spec; binary slate must never price soccer
- **Tennis**: requires player-rating store + frozen spec
- **Golf**: requires field model calibration + frozen spec
- **MMA**: blocked on evidenced series + rating store + frozen spec
- **Cricket**: requires format-specific calibration + frozen spec
- **Boxing**: requires rating store + frozen spec
- **Rugby**: requires league feed + calibration + frozen spec

## Trade/position integrity

- trades: 32, open: 27
- findings by level: {'WARN': 11, 'ERROR': 13, 'INFO': 1}
- [WARN] STALE_OPEN_TRADE: open trade 3 (KXNBAGAME-26DEC26PHXDAL-PHX) closed 2026-12-29T01:00:00Z but is still 'executed'; exit/settlement path must resolve it (never back-fill)
- [WARN] STALE_OPEN_TRADE: open trade 4 (KXNBAGAME-26DEC26MEMLAC-LAC) closed 2026-12-29T03:30:00Z but is still 'executed'; exit/settlement path must resolve it (never back-fill)
- [WARN] STALE_OPEN_TRADE: open trade 5 (KXNBAGAME-26DEC26CHAATL-CHA) closed 2026-12-28T20:30:00Z but is still 'executed'; exit/settlement path must resolve it (never back-fill)
- [WARN] STALE_OPEN_TRADE: open trade 6 (KXNBAGAME-26DEC27PHILAC-LAC) closed 2026-12-30T02:00:00Z but is still 'executed'; exit/settlement path must resolve it (never back-fill)
- [WARN] STALE_OPEN_TRADE: open trade 7 (KXNBAGAME-26DEC27CHAMIA-CHA) closed 2026-12-29T23:00:00Z but is still 'executed'; exit/settlement path must resolve it (never back-fill)
- [WARN] STALE_OPEN_TRADE: open trade 8 (KXNBAGAME-26DEC27MILORL-MIL) closed 2026-12-29T23:00:00Z but is still 'executed'; exit/settlement path must resolve it (never back-fill)
- [WARN] STALE_OPEN_TRADE: open trade 9 (KXNBAGAME-26DEC27OKCHOU-OKC) closed 2026-12-29T20:30:00Z but is still 'executed'; exit/settlement path must resolve it (never back-fill)
- [ERROR] SIGNAL_MISMATCH: trade 18 (KXNBAGAME-26DEC29MIADAL-DAL no) does not correlate to a BET signal with matching ticker+side (signal 213: decision=REJECT, side=yes, ticker=KXNBAGAME-26DEC29MIADAL-DAL)
- [ERROR] SIGNAL_MISMATCH: trade 20 (KXNBAGAME-27JAN03MEMORL-MEM no) does not correlate to a BET signal with matching ticker+side (signal 297: decision=REJECT, side=yes, ticker=KXNBAGAME-27JAN03MEMORL-MEM)
- [ERROR] SIGNAL_MISMATCH: trade 21 (KXNBAGAME-26DEC31ORLIND-IND no) does not correlate to a BET signal with matching ticker+side (signal 279: decision=REJECT, side=yes, ticker=KXNBAGAME-26DEC31ORLIND-IND)
- [ERROR] SIGNAL_MISMATCH: trade 22 (KXNBAGAME-26DEC31ORLIND-ORL yes) does not correlate to a BET signal with matching ticker+side (signal 278: decision=REJECT, side=yes, ticker=KXNBAGAME-26DEC31ORLIND-ORL)
- [ERROR] SIGNAL_MISMATCH: trade 23 (KXNBAGAME-26DEC31MIAOKC-MIA no) does not correlate to a BET signal with matching ticker+side (signal 273: decision=REJECT, side=yes, ticker=KXNBAGAME-26DEC31MIAOKC-MIA)
- [ERROR] SIGNAL_MISMATCH: trade 24 (KXNBAGAME-26DEC28MINDEN-DEN yes) does not correlate to a BET signal with matching ticker+side (signal 203: decision=REJECT, side=yes, ticker=KXNBAGAME-26DEC28MINDEN-DEN)
- [ERROR] SIGNAL_MISMATCH: trade 27 (KXNBAGAME-26DEC30PHIPHX-PHI no) does not correlate to a BET signal with matching ticker+side (signal 323: decision=REJECT, side=yes, ticker=KXNBAGAME-26DEC30PHIPHX-PHI)
- [ERROR] SIGNAL_MISMATCH: trade 28 (KXNBAGAME-26DEC29HOULAL-HOU yes) does not correlate to a BET signal with matching ticker+side (signal 309: decision=REJECT, side=yes, ticker=KXNBAGAME-26DEC29HOULAL-HOU)
- [ERROR] SIGNAL_MISMATCH: trade 29 (KXNBAGAME-26DEC29LACIND-IND yes) does not correlate to a BET signal with matching ticker+side (signal 321: decision=REJECT, side=yes, ticker=KXNBAGAME-26DEC29LACIND-IND)
- [ERROR] SIGNAL_MISMATCH: trade 30 (KXNBAGAME-26DEC29LACIND-LAC no) does not correlate to a BET signal with matching ticker+side (signal 320: decision=REJECT, side=yes, ticker=KXNBAGAME-26DEC29LACIND-LAC)
- [ERROR] SIGNAL_MISMATCH: trade 31 (KXNBAGAME-26DEC29CHIATL-ATL yes) does not correlate to a BET signal with matching ticker+side (signal 311: decision=REJECT, side=yes, ticker=KXNBAGAME-26DEC29CHIATL-ATL)
- [ERROR] SIGNAL_MISMATCH: trade 32 (KXNBAGAME-26DEC29CHIATL-CHI no) does not correlate to a BET signal with matching ticker+side (signal 310: decision=REJECT, side=yes, ticker=KXNBAGAME-26DEC29CHIATL-CHI)
- [WARN] DUPLICATE_EXPOSURE: event KXNBAGAME-26DEC29CHIATL: 2 open trades back ATL (trades [31, 32], 0.50 units) — same outcome stacked
- [ERROR] HEDGE_PAIR: event KXNBAGAME-26DEC29LACIND has open exposure on BOTH outcomes ['IND', 'LAC'] via trades [14, 29, 30]; hedging is out of policy (never add an offsetting order)
- [WARN] DUPLICATE_EXPOSURE: event KXNBAGAME-26DEC29LACIND: 2 open trades back IND (trades [29, 30], 0.50 units) — same outcome stacked
- [WARN] DUPLICATE_EXPOSURE: event KXNBAGAME-26DEC29MIADAL: 3 open trades back MIA (trades [12, 18, 19], 1.00 units) — same outcome stacked
- [WARN] DUPLICATE_EXPOSURE: event KXNBAGAME-26DEC31ORLIND: 2 open trades back ORL (trades [16, 22], 0.75 units) — same outcome stacked
- [INFO] BET_WITHOUT_TRADE: 4 BET signal(s) have no correlating trade (expected on failed/geo-blocked order attempts; verify each has a limitations_log entry): [(140, 'KXNBAGAME-26DEC26TORORL-TOR'), (176, 'KXNBAGAME-26DEC29LACIND-LAC'), (253, 'KXNBAGAME-26DEC29MILOKC-MIL'), (270, 'KXNBAGAME-26DEC30BOSCHI-CHI')]

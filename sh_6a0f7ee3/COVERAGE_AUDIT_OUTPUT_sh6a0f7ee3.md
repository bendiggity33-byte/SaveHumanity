# 8-sport evidence + position audit — data/savehumanity.db

| sport | tier | structure | markets | two-sided | signals | trades |
|---|---|---|---|---|---|---|
| NHL | slate | two_leg_moneyline | 2157 | 0.1% | 0 | 0 |
| Soccer | research | three_way_incl_tie | 556 | 10.8% | 0 | 0 |
| Tennis | research | two_leg_match_winner | 138 | 2.9% | 0 | 0 |
| Golf | research | outright_field | 1 | 100.0% | 0 | 0 |
| MMA | research | two_leg_head_to_head | 0 | n/a | 0 | 0 |
| Cricket | research | two_leg_match_winner | 70 | 0.0% | 0 | 0 |
| Boxing | research | two_leg_head_to_head | 8 | 0.0% | 0 | 0 |
| Rugby | research | two_leg_moneyline_observed | 4 | 0.0% | 0 | 0 |

## Trades <-> signals correlation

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

## Open-book clustering (sports_coverage.audit_open_positions)

- open trades: 27, events: 21, hedges_found: True
- [correlated_duplicate] KXNBAGAME-26DEC29CHIATL: trades [31, 32]
- [hedge_or_offset] KXNBAGAME-26DEC29LACIND: trades [14, 29, 30]
- [duplicate_same_position] KXNBAGAME-26DEC29MIADAL: trades [12, 18, 19]
- [correlated_duplicate] KXNBAGAME-26DEC29MIADAL: trades [12, 18, 19]
- [duplicate_same_position] KXNBAGAME-26DEC31ORLIND: trades [16, 22]
- [correlated_duplicate] KXNBAGAME-26DEC31ORLIND: trades [16, 22]

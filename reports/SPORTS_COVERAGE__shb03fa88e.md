# Sports Coverage Expansion — NHL, Soccer, Tennis, Golf, MMA, Cricket, Boxing, Rugby

Session: `arena/b03fa88e` · module: `savehumanity/multi_sport_slate__shb03fa88e.py` (read-only audit)

Payload sha256 `2e72c7bc5857a4ebc43111b2b31146f3c181780c9d292a1df0ff7ca8af7cf01e` · DB sha256 `91829b64e060d937afd9af6445acc4326eca53f3f97909797b5f30dd6404aeb5`

Every number below is recomputed from `data/savehumanity.db` (`kalshi_demo` rows only) by the module; `--check` verifies the committed artifacts against a recompute. Wall-clock fields are excluded from the fingerprint.

## Requested-sport coverage in the demo DB

| Sport | Category | Markets | Series | Events | Match events (classified OK) |
|---|---|---:|---:|---:|---:|
| NHL | NHL | 2809 | 20 | 356 | 15 |
| Soccer | Soccer | 1680 | 111 | 483 | 66 |
| Tennis | Tennis | 122 | 7 | 61 | 31 |
| Cricket | Cricket | 58 | 4 | 29 | 29 |
| Rugby | Rugby | 2 | 1 | 1 | 1 |
| Golf | Golf | 0 | 0 | 0 | 0 |
| MMA | MMA | 0 | 0 | 0 | 0 |
| Boxing | Boxing | 0 | 0 | 0 | 0 |

**Coverage gaps: Golf, MMA, Boxing — zero markets in the demo DB today.** Distinctive tokens (UFC/MMA/FIGHT, GOLF/PGA/LPGA, BOXING/BOUT, RUGBY, TENNIS/ATP/WTA, CRICKET) were added to `config._TOKEN_CATEGORIES` so the first such markets classify on arrival instead of landing in "Other". No series prefix is mapped for them yet — that requires title evidence, per repo convention.

## Match-structured series (evidence table)

Every series below was verified to carry exactly 2 (2-way winner) or exactly 3 (3-way with tie) markets per event in the committed DB. This is the table a future multi-sport slate would build from.

| Series | Sport | Structure | Events | Markets | Classified OK | Unclassified | Example sides |
|---|---|---|---:|---:|---:|---:|---|
| `KXALEAGUEGAME` | Soccer | 3way | 2 | 6 | 2 | 0 | Newcastle wins / Tie is the result |
| `KXALEAGUEWGAME` | Soccer | 3way | 2 | 6 | 2 | 0 | Brisbane Roar wins / Perth Glory wins |
| `KXBOTOLAGAME` | Soccer | 3way | 2 | 6 | 2 | 0 | Berkane wins / FUS Rabat wins |
| `KXBUNDESLIGAGAME` | Soccer | 3way | 6 | 18 | 6 | 0 | Bayern Munich wins / M´gladbach wins |
| `KXEFLL1GAME` | Soccer | 3way | 3 | 9 | 3 | 0 | Cambridge wins / Mansfield wins |
| `KXEFLL2GAME` | Soccer | 3way | 10 | 30 | 10 | 0 | Accrington wins / Shrewsbury wins |
| `KXHKPLGAME` | Soccer | 3way | 1 | 3 | 1 | 0 | Eastern wins / North District wins |
| `KXISRNLGAME` | Soccer | 3way | 5 | 15 | 5 | 0 | Bnei Yehuda wins / Hapoel Acre wins |
| `KXISRPLGAME` | Soccer | 3way | 3 | 9 | 3 | 0 | Hapoel Haifa wins / Netanya wins |
| `KXITFMATCH` | Tennis | 2way | 13 | 26 | 13 | 0 | Robert Strombachs wins / Thijs Boogaard wins |
| `KXITFWMATCH` | Tennis | 2way | 18 | 36 | 18 | 0 | Ella Seidel wins / Victoria Milovanova wins |
| `KXLALIGAGAME` | Soccer | 3way | 4 | 12 | 4 | 0 | Atletico wins / Santander wins |
| `KXLIGAMXGAME` | Soccer | 3way | 6 | 18 | 6 | 0 | Atlante wins / Queretaro wins |
| `KXLIGAPORTUGAL2GAME` | Soccer | 3way | 2 | 6 | 2 | 0 | Feirense wins / Tie is the result |
| `KXLIGAPORTUGALGAME` | Soccer | 3way | 2 | 6 | 2 | 0 | Santa Clara Azores wins / Sporting CP wins |
| `KXMYSLGAME` | Soccer | 3way | 1 | 3 | 1 | 0 | Kuching City wins / Penang FA wins |
| `KXNHLGAME` | NHL | 2way | 15 | 30 | 15 | 0 | Boston wins / Chicago wins |
| `KXODIMATCH` | Cricket | 2way | 8 | 16 | 8 | 0 | Kerala wins / Odisha wins |
| `KXPREMMATCH` | Rugby | 2way | 1 | 2 | 1 | 0 | Harlequin FC wins / Northampton Saints wins |
| `KXSAUDIPLGAME` | Soccer | 3way | 3 | 9 | 3 | 0 | Al-Shabab wins / Diriyah Club wins |
| `KXSCOTTISHPREMGAME` | Soccer | 3way | 4 | 12 | 4 | 0 | Dundee FC wins / Dundee United wins |
| `KXSERIEAGAME` | Soccer | 3way | 5 | 15 | 5 | 0 | Bologna wins / Genoa wins |
| `KXT20MATCH` | Cricket | 2way | 14 | 28 | 14 | 0 | Auscon Melbourne United wins / Melbourne Pirates wins |
| `KXTHAIL1GAME` | Soccer | 3way | 2 | 6 | 2 | 0 | Buriram wins / Pathum United wins |
| `KXUAEPLGAME` | Soccer | 3way | 3 | 9 | 3 | 0 | Al Wahda wins / Hatta wins |
| `KXWODIMATCH` | Cricket | 2way | 1 | 2 | 1 | 0 | Chhattisgarh Women wins / Uttarakhand Women wins |
| `KXWT20MATCH` | Cricket | 2way | 6 | 12 | 6 | 0 | Pearl Panthers wins / Super Strikers (THA) wins |

## Deliberate exclusions

- `KXESOCCERGAME` — esports (virtual clubs); stays "Esports".
- Period/half/quarter/set series (`KXNHL1P`, `KXEPL1H`, `KXNBA2Q`, `KXITFSETWINNER`, ...) — sub-game markets, not full-match slates.
- `KXDARTSMATCH`, `KXNLLGAME` — single-event series outside the requested sports; left in "Other" until a wave claims them.

## Largest remaining "Other" clusters (next evidence wave)

3667 markets across 20 series (5+ markets each) still classify as "Other". Top clusters:

| Series | Markets | Sample title |
|---|---:|---|
| `KXPALLADIUMH` | 400 | Will the palladium close price be above 964.99 USD/ounce on December 30, 2026 at 10:00 AM  |
| `KXPLATINUMH` | 400 | Will the platinum close price be above 1434.99 USD/ounce on December 30, 2026 at 10:00 AM  |
| `KXSILVERH` | 400 | Will the silver close price be above 41.499 USD/ounce on December 30, 2026 at 10:00 AM ET? |
| `KXWTIH` | 400 | Will the WTI Oil close price be above 78.89 USD/barrel on December 30, 2026 at 10:00 AM ET |
| `KX10YRRATEH` | 380 | Will the Pyth 10Y U.S. Treasury yield be above 5.03% on Dec 30 at 10:00am ET? |
| `KX30YRRATEH` | 380 | Will the Pyth 30Y U.S. Treasury yield be above 5.44% on Dec 30 at 10:00am ET? |
| `KX5YRRATEH` | 380 | Will the Pyth 5Y U.S. Treasury yield be above 4.85% on Dec 30 at 10:00am ET? |
| `KX7YRRATEH` | 376 | Will the Pyth 7Y U.S. Treasury yield be above 4.93% on Dec 30 at 10:00am ET? |
| `KX2YRRATEH` | 340 | Will the Pyth 2Y U.S. Treasury yield be above 4.82% on Dec 30 at 10:00am ET? |
| `KXQUICKSETTLE` | 90 | 1+1 = 2 |
| `KXAUDUSDAD` | 20 | Will AUDUSD be Above 0.631 at 5pm ET on Dec 29? |
| `KXGBPUSDAD` | 20 | Will GBPUSD be Above 1.259 at 5pm ET on Dec 29? |

## Why these sports are not in the trading slate yet (recommendation)

The live slate (`market_slate.GAME_SERIES_LEAGUE`) prices full-game margins with basketball-calibrated parameters and requires sourced club-code maps per league. NHL/tennis/cricket/rugby have neither, and soccer is 3-way, which the two-leg complementary-quote invariant cannot represent. Wiring them in unchanged would mis-price signals the gates then trust. Ordered path (owner decision):

1. per-sport margin SDs and estimators (no NBA constants on NHL pucks);
2. a draw-aware 3-way pricer for soccer (the tie market is its own YES contract);
3. per-league sourced club-code feeds (hashed provenance, refuse-rather-than-guess code splits);
4. extend `GAME_SERIES_LEAGUE` sport by sport behind tests.

None of the eight sports has an official data feed (NBA only), so even classified signals stay research-only under the provenance gates — by design. Demo account only; no real-money orders are possible in this codebase.

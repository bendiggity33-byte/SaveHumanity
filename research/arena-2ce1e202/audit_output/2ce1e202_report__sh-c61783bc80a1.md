# Branch-local provenance, market & trade-integrity audit

_Session `arena/2ce1e202-savehumanity` · generated 2026-12-25T23:29:00.847485Z · read-only audit_

> **No orders were placed.** Stored `kalshi_demo` rows are snapshots, not a new live verification. Synthetic, paper, replay, and unverified records are excluded from verified-demo performance rankings.

## Headline

| Check | Result |
|---|---:|
| Stored demo market snapshots | 5961 |
| Stored demo price ticks | 9961 |
| Inputs changed/new during audit | 0 / 0 |
| Wide/locked ticks excluded from slope fitting | 5133 / 4741 |
| Price/time series with >=2 usable observations | 36 |
| Maximum observations in one usable series | 2 |
| Series eligible for even descriptive slope inference (n>=30, span>=1h) | 0 |
| Unique trade-like records audited | 424 |
| Explicit verified demo fills | 0 |
| Eligible settled verified-demo trades | 0 |
| Critical findings | 30 |
| High findings | 31 |
| Review findings | 160 |

**Verified-demo best-trade and event-type rankings are intentionally empty when the eligible count is zero.** Synthetic ROI is not a substitute for demo performance.

## Provenance and database coverage

| Database | Status | Tables / records | Ledger verification |
|---|---|---|---|
| `/home/user/SaveHumanity/data/savehumanity.db` | ok | games=6, ingestions=6, injuries=12, injury_diffs=0, ledger=96, limitations_log=8, markets=5969, meta=1, players=60, portfolio_snapshots=6, preregistrations=4, price_moves=6, price_ticks=10036, research_log=0, settlements=0, signals=48, simulations=24, sqlite_sequence=14, suggestions=6, team_stats=12, trades=0, validation_gates=480, weather_actuals=0, weather_events=3, weather_revisions=9 | verified (96) |
| `/home/user/SaveHumanity/data/savehumanity.sqlite3` | ok | finals=3, injury_reports=0, ledger=6, snapshots=0, sqlite_sequence=2, ticks=0, trades=3 | verified (6) |

### File-based hash-chain verification

| File | Status | Entries | Algorithm / coverage / reason |
|---|---|---:|---|
| `data/LEDGER.jsonl` | verified | 712 | entry_without_hash — all entry fields except the hash; previous-hash link checked |
| `data/h8bfe51cf408__trade_ledger.json` | verified_with_exclusions | 2 | body_without_seal — hash body plus previous-hash link; listed envelope fields are not hashed; unhashed: sealed_at |
| `data/hf9285d8a43b__backtest_ledger.json` | verified_with_exclusions | 12 | body_without_seal — hash body plus previous-hash link; listed envelope fields are not hashed; unhashed: sealed_at |
| `data/sh-arena8804f45e-ledger.jsonl` | unverified | 10 | — — no supported hash-chain format detected |
| `data/tamper_evident_ledger_sh2c8d0.jsonl` | verified | 82 | core_ledger — all entry fields except the hash; previous-hash link checked |
| `sh_c3c1f71f/data/generated/ledger/trade-ledger__8313f7f0cd1e.jsonl` | verified_with_exclusions | 18 | payload_only — hash body plus previous-hash link; listed envelope fields are not hashed; unhashed: seq, t_s, type |
| `sh_c3c1f71f/data/generated/selfimprove/changelog__f804bbe09e01.jsonl` | unverified | 4 | — — no supported hash-chain format detected |
| `state/hash-ledger__sh-09207668e4014150.jsonl` | verified | 10 | body_with_seal_fields — all entry fields except the hash; previous-hash link checked |

### Input snapshot integrity

Hashed inputs at audit start: **208**. Changed/unavailable during the run: **0**; new during the run and excluded from this snapshot: **0**.


The audit does not treat a source string such as `kalshi_demo` as proof that a quote was fetched in this session. It preserves the source label and marks the snapshot accordingly.

## Stored demo market coverage

### By league

| League | Markets | Valid non-locked quotes | Two-sided | 0/1 wide | With open interest |
|---|---:|---:|---:|---:|---:|
| (unspecified) | 5197 | 2357 | 9 | 2182 | 1589 |
| NBA | 415 | 355 | 24 | 257 | 23 |
| NFL | 145 | 71 | 2 | 30 | 26 |
| NCAA-FB | 130 | 0 | 0 | 0 | 0 |
| NCAA-MB | 60 | 2 | 0 | 2 | 0 |
| NCAA-WB | 14 | 0 | 0 | 0 | 0 |

### By category

| Category | Markets | Valid non-locked quotes | Two-sided | 0/1 wide | With open interest |
|---|---:|---:|---:|---:|---:|
| Other | 5077 | 2357 | 9 | 2182 | 1589 |
| NBA | 415 | 355 | 24 | 257 | 23 |
| NFL | 145 | 71 | 2 | 30 | 26 |
| NCAA Football | 130 | 0 | 0 | 0 | 0 |
| Weather | 120 | 0 | 0 | 0 | 0 |
| NCAA Men's Basketball | 60 | 2 | 0 | 2 | 0 |
| NCAA Women's Basketball | 14 | 0 | 0 | 0 | 0 |

### Requested category label coverage

Counts below use exact stored category labels (including common sports aliases). `Other` is not guessed into a requested category; a zero means no exact label in this snapshot, not proof that no related market exists elsewhere.

| Requested category | Exact-label markets | Interpretation |
|---|---:|---|
| NBA | 415 | exact stored category label; Other is not inferred |
| NFL | 145 | exact stored category label; Other is not inferred |
| NCAA football | 130 | exact stored category label; Other is not inferred |
| NCAA men's basketball | 60 | exact stored category label; Other is not inferred |
| NCAA women's basketball | 14 | exact stored category label; Other is not inferred |
| Weather | 120 | exact stored category label; Other is not inferred |
| Culture | 0 | exact stored category label; Other is not inferred |
| Crypto | 0 | exact stored category label; Other is not inferred |
| Elections | 0 | exact stored category label; Other is not inferred |
| Politics | 0 | exact stored category label; Other is not inferred |
| Technology/science | 0 | exact stored category label; Other is not inferred |
| Mentions | 0 | exact stored category label; Other is not inferred |
| Economics | 0 | exact stored category label; Other is not inferred |
| Commodities | 0 | exact stored category label; Other is not inferred |
| Finance | 0 | exact stored category label; Other is not inferred |
| Companies | 0 | exact stored category label; Other is not inferred |
| Perps | 0 | exact stored category label; Other is not inferred |
| Invest | 0 | exact stored category label; Other is not inferred |

### Sports/full-game and prop snapshot (price USD; time in seconds)

Kind inference is labelled `inferred` because the stored rows have no normalized market kind. `seconds_to_close` is close time minus retrieval time; epoch UTC is also shown. Zero/one and one-sided quotes are retained but flagged.

| League | Kind | Ticker | Title | Bid | Ask | Mid | OI | Retrieved UTC | Seconds to close | Quote quality |
|---|---|---|---|---:|---:|---:|---:|---|---:|---|
| NBA | full_game_moneyline_inferred | `KXNBAGAME-26DEC29MILOKC-MIL` | Milwaukee wins | 0.26 | 0.29 | 0.275 | 0.0 | 2026-12-25T21:41:01.527762Z | 530338.472 | two_sided |
| NBA | full_game_moneyline_inferred | `KXNBAGAME-26DEC29MILOKC-OKC` | Oklahoma City wins | 0.71 | 0.75 | 0.73 | 9.0 | 2026-12-25T21:41:01.527762Z | 530338.472 | two_sided |
| NBA | full_game_moneyline_inferred | `KXNBAGAME-26DEC29HOULAL-HOU` | Houston wins | 0.44 | 0.56 | 0.5 | 0.0 | 2026-12-25T21:41:01.527762Z | 539338.472 | wide |
| NBA | full_game_moneyline_inferred | `KXNBAGAME-26DEC29HOULAL-LAL` | Los Angeles L wins | 0.37 | 0.58 | 0.475 | 0.0 | 2026-12-25T21:41:01.527762Z | 539338.472 | wide |
| NBA | player_prop_or_total_inferred | `KXNBA3PT-26DEC25MIABOS-BOSJTATUM0-7` | Jayson Tatum: 7+ threes | 0.01 | 0.02 | 0.015 | 990.0 | 2026-12-25T21:41:01.527762Z | 164938.472 | two_sided |
| NBA | player_prop_or_total_inferred | `KXNBA3PT-26DEC25MIABOS-MIABPORTIS95-3` | Bobby Portis: 3+ threes | 0.01 | 0.03 | 0.02 | 30.0 | 2026-12-25T21:41:01.527762Z | 164938.472 | two_sided |
| NBA | player_prop_or_total_inferred | `KXNBA3PT-26DEC25MIABOS-MIAPLARSSON9-1` | Pelle Larsson: 1+ threes | 0.01 | 0.02 | 0.015 | 10.0 | 2026-12-25T21:41:01.527762Z | 164938.472 | two_sided |
| NBA | player_prop_or_total_inferred | `KXNBA3PT-26DEC25MIABOS-MIARCONWELL4-2` | Ryan Conwell: 2+ threes | 0.31 | 0.33 | 0.32 | 12.0 | 2026-12-25T21:41:01.527762Z | 164938.472 | two_sided |
| NBA | player_prop_or_total_inferred | `KXNBA3PT-26DEC25MIABOS-MIARCONWELL4-3` | Ryan Conwell: 3+ threes | 0.07 | 0.09 | 0.08 | 12.0 | 2026-12-25T21:41:01.527762Z | 164938.472 | two_sided |
| NBA | player_prop_or_total_inferred | `KXNBA3PT-26DEC25PHILAL-PHIKCALDWELLPOPE1-1` | Kentavious Caldwell-Pope: 1+ threes | 0.62 | 0.63 | 0.625 | 15.0 | 2026-12-25T21:41:01.527762Z | 173938.472 | two_sided |
| NBA | sports_other_inferred | `KXNBA2D-26DEC25PHILAL-PHIDBARLOW25` | Dominick Barlow: Double Double | 0.0 | 0.05 | 0.025 | 0.0 | 2026-12-25T21:41:01.527762Z | 173938.472 | one_sided |
| NBA | sports_other_inferred | `KXNBA2D-26DEC25PHILAL-PHIKCALDWELLPOPE1` | Kentavious Caldwell-Pope: Double Double | 0.0 | 0.04 | 0.02 | 0.0 | 2026-12-25T21:41:01.527762Z | 173938.472 | one_sided |
| NBA | sports_other_inferred | `KXNBA2D-26DEC25DENGSW-DENKDUNN8` | Kris Dunn: Double Double | 0.02 | 0.95 | 0.485 | 0.0 | 2026-12-25T21:41:01.527762Z | 193738.472 | wide |
| NBA | sports_other_inferred | `KXNBA2D-26DEC25PHILAL-PHIDWADE45` | Dean Wade: Double Double | 0.0 | 0.96 | 0.48 | 0.0 | 2026-12-25T21:41:01.527762Z | 173938.472 | wide |
| NBA | sports_other_inferred | `KXNBA2D-26DEC25DENGSW-DENJSTRAWTHER1` | Julian Strawther: Double Double | 0.0 | 1.0 | 0.5 | 10.0 | 2026-12-25T21:41:01.527762Z | 193738.472 | zero_one_wide |
| NBA | sports_other_inferred | `KXNBA2DPROT-26DEC25DENGSW-DENJSTRAWTHER1` | Julian Strawther: Double Double | 0.0 | 1.0 | 0.5 | 0.0 | 2026-12-25T21:41:01.527762Z | 193738.472 | zero_one_wide |
| NCAA-FB | player_prop_or_total_inferred | `KXNCAAF1QSPREAD-26DEC28ARMYVT-ARMY11` | Army wins 1Q by over 10.5 points | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 422338.472 | locked |
| NCAA-FB | player_prop_or_total_inferred | `KXNCAAF1QSPREAD-26DEC28ARMYVT-ARMY3` | Army wins 1Q by over 2.5 points | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 422338.472 | locked |
| NCAA-FB | player_prop_or_total_inferred | `KXNCAAF1QSPREAD-26DEC28ARMYVT-ARMY4` | Army wins 1Q by over 3.5 points | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 422338.472 | locked |
| NCAA-FB | player_prop_or_total_inferred | `KXNCAAF1QSPREAD-26DEC28ARMYVT-ARMY7` | Army wins 1Q by over 6.5 points | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 422338.472 | locked |
| NCAA-FB | player_prop_or_total_inferred | `KXNCAAF1QSPREAD-26DEC28ARMYVT-ARMY8` | Army wins 1Q by over 7.5 points | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 422338.472 | locked |
| NCAA-FB | player_prop_or_total_inferred | `KXNCAAF1QSPREAD-26DEC28ARMYVT-VT11` | Virginia Tech wins 1Q by over 10.5 points | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 422338.472 | locked |
| NCAA-FB | sports_other_inferred | `KXNCAAF1Q-26DEC28ARMYVT-ARMY` | Army wins the 1st quarter | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 422338.472 | locked |
| NCAA-FB | sports_other_inferred | `KXNCAAF1Q-26DEC28ARMYVT-TIE` | 1st quarter tie | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 422338.472 | locked |
| NCAA-FB | sports_other_inferred | `KXNCAAF1Q-26DEC28ARMYVT-VT` | Virginia Tech wins the 1st quarter | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 422338.472 | locked |
| NCAA-FB | sports_other_inferred | `KXNCAAF2H-26DEC28ARMYVT-ARMY` | Army wins the 2nd half | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 422338.472 | locked |
| NCAA-FB | sports_other_inferred | `KXNCAAF2H-26DEC28ARMYVT-TIE` | Tie in the 2nd half | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 422338.472 | locked |
| NCAA-FB | sports_other_inferred | `KXNCAAF2H-26DEC28ARMYVT-VT` | Virginia Tech wins the 2nd half | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 422338.472 | locked |
| NCAA-MB | full_game_moneyline_inferred | `KXNCAAMBGAME-26DEC29HCUOKST-HCU` | Houston Christian wins | 0.0 | 1.0 | 0.5 | 0.0 | 2026-12-25T21:41:01.527762Z | 508738.472 | zero_one_wide |
| NCAA-MB | full_game_moneyline_inferred | `KXNCAAMBGAME-26DEC29UVACLEM-UVA` | Virginia wins | 0.0 | 1.0 | 0.5 | 0.0 | 2026-12-25T21:41:01.527762Z | 501538.472 | zero_one_wide |
| NCAA-MB | full_game_moneyline_inferred | `KXNCAAMBGAME-26DEC29AMCCHOU-AMCC` | Texas A&M-Corpus Christi wins | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 508738.472 | locked |
| NCAA-MB | full_game_moneyline_inferred | `KXNCAAMBGAME-26DEC29AMCCHOU-HOU` | Houston wins | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 508738.472 | locked |
| NCAA-MB | full_game_moneyline_inferred | `KXNCAAMBGAME-26DEC29BRSTOHIO-BRST` | Bryant & Stratton (OH) wins | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 512338.472 | locked |
| NCAA-MB | full_game_moneyline_inferred | `KXNCAAMBGAME-26DEC29BRSTOHIO-OHIO` | Ohio wins | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 512338.472 | locked |
| NCAA-MB | player_prop_or_total_inferred | `KXNCAAMBSPREAD-26DEC29UVACLEM-CLEM10` | Clemson wins by over 9.5 points | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 501538.472 | locked |
| NCAA-MB | player_prop_or_total_inferred | `KXNCAAMBSPREAD-26DEC29UVACLEM-CLEM14` | Clemson wins by over 13.5 points | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 501538.472 | locked |
| NCAA-MB | player_prop_or_total_inferred | `KXNCAAMBSPREAD-26DEC29UVACLEM-CLEM2` | Clemson wins by over 1.5 points | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 501538.472 | locked |
| NCAA-MB | player_prop_or_total_inferred | `KXNCAAMBSPREAD-26DEC29UVACLEM-CLEM6` | Clemson wins by over 5.5 points | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 501538.472 | locked |
| NCAA-MB | player_prop_or_total_inferred | `KXNCAAMBSPREAD-26DEC29UVACLEM-UVA10` | Virginia wins by over 9.5 points | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 501538.472 | locked |
| NCAA-MB | player_prop_or_total_inferred | `KXNCAAMBSPREAD-26DEC29UVACLEM-UVA11` | Virginia wins by over 10.5 points | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 501538.472 | locked |
| NCAA-WB | full_game_moneyline_inferred | `KXNCAAWBGAME-26DEC29HOWCHS-CHS` | Chicago St. wins | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 508738.472 | locked |
| NCAA-WB | full_game_moneyline_inferred | `KXNCAAWBGAME-26DEC29HOWCHS-HOW` | Howard wins | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 508738.472 | locked |
| NCAA-WB | full_game_moneyline_inferred | `KXNCAAWBGAME-26DEC29INSTVALP-INST` | Indiana St. wins | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 512338.472 | locked |
| NCAA-WB | full_game_moneyline_inferred | `KXNCAAWBGAME-26DEC29INSTVALP-VALP` | Valparaiso wins | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 512338.472 | locked |
| NCAA-WB | full_game_moneyline_inferred | `KXNCAAWBGAME-26DEC29IOWAILL-ILL` | Illinois wins | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 505138.472 | locked |
| NCAA-WB | full_game_moneyline_inferred | `KXNCAAWBGAME-26DEC29IOWAILL-IOWA` | Iowa wins | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 505138.472 | locked |
| NFL | player_prop_or_total_inferred | `KXNFLTD-26DEC25LARSEA-SEAJMIXON28-1` | Joe Mixon: 1+ touchdowns | 0.22 | 0.23 | 0.225 | 20153.28 | 2026-12-25T21:41:01.527762Z | 185638.472 | two_sided |
| NFL | player_prop_or_total_inferred | `KXNFLTDPROT-26DEC25LARSEA-SEAJMIXON28-1` | Joe Mixon: 1+ touchdowns (Protected) | 0.22 | 0.24 | 0.23 | 4.0 | 2026-12-25T21:41:01.527762Z | 185638.472 | two_sided |
| NFL | player_prop_or_total_inferred | `KXNFL1HTD-26DEC27CLEBAL-CLEQJUDKINS10-1` | Quinshon Judkins: 1+ 1st Half Touchdowns | 0.01 | 1.0 | 0.505 | 0.0 | 2026-12-25T21:41:01.527762Z | 332338.472 | wide |
| NFL | player_prop_or_total_inferred | `KXNFL2HSPREAD-26DEC25GBCHI-CHI15` | Chicago wins 2H by over 14.5 points? | 0.01 | 1.0 | 0.505 | 0.0 | 2026-12-25T21:41:01.527762Z | 159538.472 | wide |
| NFL | player_prop_or_total_inferred | `KXNFLRRYDS-26DEC25GBCHI-CHIDSWIFT4-45` | D'Andre Swift: 45+ rushing and receiving yards combined | 0.81 | 1.0 | 0.905 | 20.0 | 2026-12-25T21:41:01.527762Z | 159538.472 | wide |
| NFL | player_prop_or_total_inferred | `KXNFLRRYDS-26DEC25GBCHI-CHILBURDEN10-35` | Luther Burden III: 35+ rushing and receiving yards combined | 0.0 | 0.22 | 0.11 | 2.0 | 2026-12-25T21:41:01.527762Z | 159538.472 | wide |
| NFL | sports_other_inferred | `KXNFLESCALATORREC-26DEC27CLEBAL-CLEQJUDKINS10` | Quinshon Judkins Receptions Escalator | 0.01 | 1.0 | 0.505 | 0.0 | 2026-12-25T21:41:01.527762Z | 332338.472 | wide |
| NFL | sports_other_inferred | `KXNFLLADDERREC-26DEC27CLEBAL-CLEQJUDKINS10` | Quinshon Judkins Receptions Ladder | 0.01 | 1.0 | 0.505 | 0.0 | 2026-12-25T21:41:01.527762Z | 332338.472 | wide |
| NFL | sports_other_inferred | `KXNFLREC-26DEC27CLEBAL-CLEQJUDKINS10-4` | Quinshon Judkins: 4+ receptions | 0.01 | 1.0 | 0.505 | 0.0 | 2026-12-25T21:41:01.527762Z | 332338.472 | wide |
| NFL | sports_other_inferred | `KXNFLREC-26DEC27CLEBAL-CLEQJUDKINS10-5` | Quinshon Judkins: 5+ receptions | 0.01 | 1.0 | 0.505 | 0.0 | 2026-12-25T21:41:01.527762Z | 332338.472 | wide |
| NFL | sports_other_inferred | `KXNFLRECPROT-26DEC27CLEBAL-CLEKCONCEPCION1-10` | KC Concepcion Jr.: 10+ receptions (Protected) | 0.01 | 1.0 | 0.505 | 0.0 | 2026-12-25T21:41:01.527762Z | 332338.472 | wide |
| NFL | sports_other_inferred | `KXNFLRECPROT-26DEC27CLEBAL-CLEKCONCEPCION1-2` | KC Concepcion Jr.: 2+ receptions (Protected) | 0.01 | 1.0 | 0.505 | 0.0 | 2026-12-25T21:41:01.527762Z | 332338.472 | wide |
| Other | other | `KXAAAGASD-26DEC26-3.3450` | Will average **gas prices** be above $3.3450? | 0.98 | 0.99 | 0.985 | 115.0 | 2026-12-25T21:41:01.527762Z | 26278.472 | two_sided |
| Other | other | `KXAAAGASD-26DEC26-3.3500` | Will average **gas prices** be above $3.3500? | 0.67 | 0.68 | 0.675 | 193.37 | 2026-12-25T21:41:01.527762Z | 26278.472 | two_sided |
| Other | other | `KXDIESELD-26DEC26-T4.940` | Will Diesel Price on December 26, 2026 be above $4.940? | 0.94 | 0.95 | 0.945 | 24.0 | 2026-12-25T21:41:01.527762Z | 26278.472 | two_sided |
| Other | other | `KXDIESELD-26DEC26-T4.950` | Will Diesel Price on December 26, 2026 be above $4.950? | 0.09 | 0.1 | 0.095 | 212.0 | 2026-12-25T21:41:01.527762Z | 26278.472 | two_sided |
| Other | other | `KXDIESELD-26DEC26-T4.955` | Will Diesel Price on December 26, 2026 be above $4.955? | 0.03 | 0.04 | 0.035 | 405.0 | 2026-12-25T21:41:01.527762Z | 26278.472 | two_sided |
| Other | other | `KXDIESELD-26DEC26-T4.960` | Will Diesel Price on December 26, 2026 be above $4.960? | 0.02 | 0.03 | 0.025 | 236.0 | 2026-12-25T21:41:01.527762Z | 26278.472 | two_sided |
| Weather | other | `KXHIGHCEBBR-26DEC26-B10.95` | Will the maximum temperature in Brussels on Dec 26, 2026 be between 10° an… | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 91078.472 | locked |
| Weather | other | `KXHIGHCEBBR-26DEC26-B12.95` | Will the maximum temperature in Brussels on Dec 26, 2026 be between 12° an… | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 91078.472 | locked |
| Weather | other | `KXHIGHCEBBR-26DEC26-B14.95` | Will the maximum temperature in Brussels on Dec 26, 2026 be between 14° an… | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 91078.472 | locked |
| Weather | other | `KXHIGHCEBBR-26DEC26-B8.95` | Will the maximum temperature in Brussels on Dec 26, 2026 be between 8° and… | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 91078.472 | locked |
| Weather | other | `KXHIGHCEBBR-26DEC26-T15.9` | Will the maximum temperature in Brussels on Dec 26, 2026 be 16° or above? | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 91078.472 | locked |
| Weather | other | `KXHIGHCEBBR-26DEC26-T8` | Will the maximum temperature in Brussels on Dec 26, 2026 be 7.9° or below? | 0.0 | 0.0 | 0.0 | 0.0 | 2026-12-25T21:41:01.527762Z | 91078.472 | locked |

The companion markets CSV contains the normalized stored-demo rows used for this table. Synthetic rows are not presented as live markets.

## Price × time

Only stored `kalshi_demo` ticks are used. A slope is not called statistically established when there are fewer than 30 observations or less than one hour of span.

| Ticker | n | Span (s) | First UTC | Last UTC | Δ price USD | Slope USD/hour | Pearson r | Slope z | Status |
|---|---:|---:|---|---|---:|---:|---:|---:|---|
| `KXNBA3PT-26DEC25MIABOS-MIAPLARSSON9-4` | 2 | 188.631 | 2026-12-25T21:38:25.449832Z | 2026-12-25T21:41:34.081252Z | -0.02 | -0.381697 | -1.0 | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBAREB-26DEC25MIABOS-BOSSHAUSER30-2` | 2 | 188.007 | 2026-12-25T21:38:26.615728Z | 2026-12-25T21:41:34.623065Z | -0.02 | -0.382964 | -1.0 | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBA3PT-26DEC25MIABOS-MIAPLARSSON9-3` | 2 | 188.631 | 2026-12-25T21:38:25.451138Z | 2026-12-25T21:41:34.081938Z | -0.015 | -0.286274 | -1.0 | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBA3PT-26DEC25PHILAL-PHIKCALDWELLPOPE1-1` | 2 | 188.007 | 2026-12-25T21:38:26.620487Z | 2026-12-25T21:41:34.627894Z | 0.01 | 0.191482 | 1.0 | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBAPTS-26DEC25MIABOS-BOSJTATUM0-40` | 2 | 188.893 | 2026-12-25T21:38:24.858912Z | 2026-12-25T21:41:33.751999Z | -0.01 | -0.190584 | -1.0 | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBAREB-26DEC25MIABOS-BOSSHAUSER30-4` | 2 | 188.007 | 2026-12-25T21:38:26.614974Z | 2026-12-25T21:41:34.621970Z | -0.01 | -0.191482 | -1.0 | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBA3PT-26DEC25MIABOS-MIARCONWELL4-5` | 2 | 188.631 | 2026-12-25T21:38:25.446167Z | 2026-12-25T21:41:34.077111Z | -0.01 | -0.190849 | -1.0 | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBA3PT-26DEC25MIABOS-MIABPORTIS95-5` | 2 | 188.631 | 2026-12-25T21:38:25.453541Z | 2026-12-25T21:41:34.084466Z | -0.01 | -0.190849 | -1.0 | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBA3PT-26DEC25MIABOS-MIARCONWELL4-3` | 2 | 188.631 | 2026-12-25T21:38:25.447626Z | 2026-12-25T21:41:34.078934Z | -0.01 | -0.190848 | -1.0 | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBAPTS-26DEC25PHILAL-PHIKCALDWELLPOPE1-10` | 2 | 188.008 | 2026-12-25T21:38:26.633906Z | 2026-12-25T21:41:34.642075Z | 0.01 | 0.191481 | 1.0 | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBA3PT-26DEC25MIABOS-MIARCONWELL4-2` | 2 | 188.631 | 2026-12-25T21:38:25.448381Z | 2026-12-25T21:41:34.079752Z | -0.01 | -0.190848 | -1.0 | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBAPTS-26DEC25PHILAL-PHIDBARLOW25-5` | 2 | 188.295 | 2026-12-25T21:38:26.171156Z | 2026-12-25T21:41:34.465827Z | 0.005 | 0.095595 | 1.0 | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBAPTS-26DEC25PHILAL-PHIKCALDWELLPOPE1-5` | 2 | 188.008 | 2026-12-25T21:38:26.632460Z | 2026-12-25T21:41:34.640471Z | 0.005 | 0.095741 | 1.0 | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBA3PT-26DEC25PHILAL-PHIKCALDWELLPOPE1-2` | 2 | 188.007 | 2026-12-25T21:38:26.619745Z | 2026-12-25T21:41:34.627047Z | 0.005 | 0.095741 | 1.0 | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBA3PT-26DEC25MIABOS-MIAPLARSSON9-1` | 2 | 188.631 | 2026-12-25T21:38:25.452759Z | 2026-12-25T21:41:34.083717Z | -0.005 | -0.095424 | -1.0 | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBA3PT-26DEC25MIABOS-MIAPLARSSON9-2` | 2 | 188.631 | 2026-12-25T21:38:25.451991Z | 2026-12-25T21:41:34.082735Z | -0.005 | -0.095425 | -1.0 | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBAREB-26DEC25MIABOS-BOSSHAUSER30-6` | 2 | 188.007 | 2026-12-25T21:38:26.614152Z | 2026-12-25T21:41:34.621002Z | -0.005 | -0.095741 | -1.0 | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBAPTS-26DEC25PHILAL-PHIKCALDWELLPOPE1-15` | 2 | 188.008 | 2026-12-25T21:38:26.633162Z | 2026-12-25T21:41:34.641228Z | 0.005 | 0.095741 | 1.0 | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBA3PT-26DEC25OKCMIN-OKCIHARTENSTEIN55-2` | 2 | 188.895 | 2026-12-25T21:38:24.897612Z | 2026-12-25T21:41:33.792141Z | 0.0 | 0.0 | n/a | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBA3PT-26DEC25MIABOS-BOSJTATUM0-7` | 2 | 188.893 | 2026-12-25T21:38:24.860483Z | 2026-12-25T21:41:33.753620Z | 0.0 | 0.0 | n/a | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBAGAME-26DEC29MILOKC-OKC` | 2 | 188.875 | 2026-12-25T21:38:25.163827Z | 2026-12-25T21:41:34.038871Z | 0.0 | 0.0 | n/a | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBAGAME-26DEC29MILOKC-MIL` | 2 | 188.875 | 2026-12-25T21:38:25.164562Z | 2026-12-25T21:41:34.039536Z | 0.0 | 0.0 | n/a | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBA3PT-26DEC25MIABOS-MIARCONWELL4-1` | 2 | 188.631 | 2026-12-25T21:38:25.449096Z | 2026-12-25T21:41:34.080453Z | 0.0 | 0.0 | n/a | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBA3PT-26DEC25MIABOS-MIARCONWELL4-4` | 2 | 188.631 | 2026-12-25T21:38:25.446910Z | 2026-12-25T21:41:34.078125Z | 0.0 | 0.0 | n/a | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBA3PT-26DEC25MIABOS-MIABPORTIS95-3` | 2 | 188.631 | 2026-12-25T21:38:25.455038Z | 2026-12-25T21:41:34.085974Z | 0.0 | 0.0 | n/a | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBA3PT-26DEC25MIABOS-MIABPORTIS95-4` | 2 | 188.631 | 2026-12-25T21:38:25.454297Z | 2026-12-25T21:41:34.085189Z | 0.0 | 0.0 | n/a | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBA3PT-26DEC25MIABOS-MIABPORTIS95-2` | 2 | 188.631 | 2026-12-25T21:38:25.455790Z | 2026-12-25T21:41:34.086651Z | 0.0 | 0.0 | n/a | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBAPTS-26DEC25PHILAL-PHIDBARLOW25-10` | 2 | 188.295 | 2026-12-25T21:38:26.172807Z | 2026-12-25T21:41:34.468260Z | 0.0 | 0.0 | n/a | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBA2D-26DEC25PHILAL-PHIDBARLOW25` | 2 | 188.295 | 2026-12-25T21:38:26.170383Z | 2026-12-25T21:41:34.465132Z | 0.0 | 0.0 | n/a | n/a | descriptive_only_insufficient_span_or_n |
| `KXNBAPTS-26DEC25PHILAL-PHIDBARLOW25-15` | 2 | 188.295 | 2026-12-25T21:38:26.172083Z | 2026-12-25T21:41:34.466640Z | 0.0 | 0.0 | n/a | n/a | descriptive_only_insufficient_span_or_n |

Detected stored-demo jumps of at least $0.10: **6**; only **0** have two slope-eligible endpoint quotes. These are price movements only; this audit does not attribute them to news without a verified article and timestamp. Wide-book transitions are flagged for raw-book review, not presented as reliable tradable jumps.

| Ticker | From → to USD | Δ USD | Window seconds | Start UTC | End UTC | Quote quality | News attribution |
|---|---:|---:|---:|---|---|---|---|
| `KXNBAAST-26DEC25PHILAL-LALZWILLIAMS11-6` | 0.5050 → 0.0350 | -0.4700 | 188.893 | 2026-12-25T21:38:24.878577Z | 2026-12-25T21:41:33.771116Z | wide->two_sided | not_verified_by_this_audit |
| `KXNBAAST-26DEC25MIABOS-MIAPLARSSON9-2` | 0.0650 → 0.5000 | +0.4350 | 188.613 | 2026-12-25T21:38:25.491140Z | 2026-12-25T21:41:34.104505Z | wide->zero_one_wide | not_verified_by_this_audit |
| `KXNBAPRA-26DEC25PHILAL-PHIDWADE45-10` | 0.7100 → 0.5000 | -0.2100 | 188.615 | 2026-12-25T21:38:25.502961Z | 2026-12-25T21:41:34.118104Z | wide->zero_one_wide | not_verified_by_this_audit |
| `KXNBAPRA-26DEC25DENGSW-DENKDUNN8-15` | 0.7050 → 0.5000 | -0.2050 | 188.294 | 2026-12-25T21:38:26.233310Z | 2026-12-25T21:41:34.526851Z | wide->zero_one_wide | not_verified_by_this_audit |
| `KXNBAREB-26DEC25PHILAL-PHIDBARLOW25-4` | 0.5000 → 0.6950 | +0.1950 | 188.296 | 2026-12-25T21:38:26.175112Z | 2026-12-25T21:41:34.471064Z | wide->wide | not_verified_by_this_audit |
| `KXNBAPTS-26DEC25MIABOS-MIAPLARSSON9-5` | 0.2600 → 0.1350 | -0.1250 | 188.614 | 2026-12-25T21:38:25.495088Z | 2026-12-25T21:41:34.109329Z | wide->wide | not_verified_by_this_audit |

### Stored jump register (prior collector output; not independently re-fetched)

| Ticker | From → to USD | Δ USD | Timestamp | News status |
|---|---:|---:|---|---|
| `KXNBAAST-26DEC25MIABOS-MIAPLARSSON9-2` | 0.065 → 0.5 | 0.435 | 2026-12-25T21:41:34.104505Z | NO_NEWS_FOUND |
| `KXNBAAST-26DEC25PHILAL-LALZWILLIAMS11-6` | 0.505 → 0.034999999999999996 | -0.47000000000000003 | 2026-12-25T21:41:33.771116Z | NO_NEWS_FOUND |
| `KXNBAPRA-26DEC25DENGSW-DENKDUNN8-15` | 0.705 → 0.5 | -0.20499999999999996 | 2026-12-25T21:41:34.526851Z | NO_NEWS_FOUND |
| `KXNBAPRA-26DEC25PHILAL-PHIDWADE45-10` | 0.71 → 0.5 | -0.20999999999999996 | 2026-12-25T21:41:34.118104Z | NO_NEWS_FOUND |
| `KXNBAPTS-26DEC25MIABOS-MIAPLARSSON9-5` | 0.26 → 0.135 | -0.125 | 2026-12-25T21:41:34.109329Z | NO_NEWS_FOUND |
| `KXNBAREB-26DEC25PHILAL-PHIDBARLOW25-4` | 0.5 → 0.6950000000000001 | 0.19500000000000006 | 2026-12-25T21:41:34.471064Z | NO_NEWS_FOUND |

## Trade analysis & strategy research

### Eligible verified-demo performance

| Rank | Ticker | Event type | Side | Price USD | Contracts | PnL USD | ROI |
|---:|---|---|---|---:|---:|---:|---:|
| — | No eligible verified-demo settled trades | — | — | — | — | — | — |

### Event-type ranking

| Event type | Settled n | PnL USD | ROI |
|---|---:|---:|---:|
| No eligible event type | 0 | — | — |

### Correlations (eligible verified-demo settled sample only)

No synthetic/paper correlation is used as live performance evidence. Pearson r requires at least three eligible settled observations and non-zero variance; otherwise it is not estimable.

| Relationship | n | Pearson r | Status |
|---|---:|---:|---|
| gate pass fraction vs win | 0 | n/a | insufficient_eligible_settled_sample |
| entry price USD vs PnL USD | 0 | n/a | insufficient_eligible_settled_sample |
| units vs PnL USD | 0 | n/a | insufficient_eligible_settled_sample |

### Trade-class accounting (not performance)

| Class | Unique records |
|---|---:|
| stored_demo_snapshot | 104 |
| synthetic_backtest | 36 |
| synthetic_mock | 10 |
| synthetic_paper | 21 |
| synthetic_seed | 34 |
| unverified | 219 |

The companion trade-audit CSV lists every parsed trade-like record, its class, entry/exit fields available in the source, and the exact reason it is excluded from verified-demo performance.

## Validation gates and 1-unit sizing

| Check | Result |
|---|---:|
| Signal/gate consistency checks in primary DB | 48 |
| Records above 1.0 unit (legacy review) | 68 |
| Replay-waiver allowed-trade findings | 12 |
| Below-75%/hard-gate bypass findings | 2 |
| Gate-fraction mismatches | 0 |
| Size/notional mismatches | 0 |

### Sizing by provenance class

Unit-dollar values are reported as stored; they are not silently harmonized. A class with multiple values or missing unit dollars is not comparable to another class without a frozen definition.

| Class | Sized records | Min units | Max units | >1 unit | Unit-$ values | Non-positive | Notional mismatches |
|---|---:|---:|---:|---:|---|---:|---:|
| stored_demo_snapshot | 104 | 0.0 | 2.649 | 15 | 10.0 | 64 | 0 |
| synthetic_backtest | 24 | 0.25 | 1.34 | 5 | not recorded | 0 | 0 |
| synthetic_mock | 5 | 0.25 | 0.906 | 0 | 25.0 | 0 | 0 |
| synthetic_paper | 21 | 0.5 | 3.0 | 11 | 10.0 | 0 | 0 |
| synthetic_seed | 24 | 0.0 | 3.0 | 9 | 10.0 | 3 | 0 |
| unverified | 175 | 0.0 | 3.0 | 28 | not recorded | 108 | 0 |

The v2 confidence ladder must be frozen before a new strategy is used: 1.0 / 0.5 / 0.25 / 0 units, with no order above 1.0 unit unless a separately pre-registered legacy strategy explicitly says otherwise. This audit flags rather than silently rewrites legacy records.

## Findings for manual review

| Severity | Rule | Count | Example location |
|---|---|---:|---|
| critical | `HARD_GATE_VETO_BYPASSED` | 2 | `h34ffd845025__gate_evaluations.json.evaluations[4]` |
| critical | `MARKDOWN_SYNTHETIC_VERIFIED_FINAL` | 3 | `SH-8ae4804618ed9070332348f0_trade-analysis-and-strategy-research.md:line56` |
| critical | `SEED_FIXTURE_MARKED_OFFICIAL` | 18 | `savehumanity.sqlite3:trades[1]` |
| critical | `SYNTHETIC_FINAL_CALLED_VERIFIED` | 7 | `savehumanity.sqlite3:trades[1]` |
| high | `MARKDOWN_NEGATIVE_EDGE_TRADE` | 2 | `h89fffcd8e9e6c1c4__trade-analysis-2026-12-25.md:line113` |
| high | `MARKDOWN_ZERO_CONTRACT_TRADE` | 2 | `trade_analysis_report_20261225_sh20ee935e49bda.md:line22` |
| high | `MARKET_CLOSE_BEFORE_RETRIEVAL` | 1 | `savehumanity.db:markets:KXMVECROSSCATEGORY-S2026T7V3UA2BGTSY3LBT-5G65K7PSB` |
| high | `NEGATIVE_EDGE_TRADE` | 2 | `h6f4c94c3dc6__backtest_evals.json.evaluations[17]` |
| high | `REPLAY_WAIVER_ALLOWS_TRADE` | 12 | `h6f4c94c3dc6__backtest_evals.json.evaluations[0]` |
| high | `SYNTHETIC_FINAL_IN_LEDGER` | 3 | `savehumanity.sqlite3:finals[seed-nba-001]` |
| high | `SYNTHETIC_RECORD_WITH_VERIFIED_LABEL` | 3 | `savehumanity.sqlite3:trades[1]` |
| high | `WIDE_BOOK_JUMP_REQUIRES_VERIFICATION` | 6 | `price_ticks:KXNBAAST-26DEC25PHILAL-LALZWILLIAMS11-6` |
| review | `LEGACY_UNIT_CAP_REVIEW` | 160 | `savehumanity.sqlite3:trades[1]` |

### Detailed high/critical evidence

- **HIGH · `MARKET_CLOSE_BEFORE_RETRIEVAL` · `savehumanity.db:markets:KXMVECROSSCATEGORY-S2026T7V3UA2BGTSY3LBT-5G65K7PSB`** — Stored market close time precedes its retrieval timestamp.
  - Evidence: {"close_time":"2026-12-25T21:30:00Z","retrieved_utc":"2026-12-25T21:37:52.798443Z","seconds_to_close":-472.79844331741333,"ticker":"KXMVECROSSCATEGORY-S2026T7V3UA2BGTSY3LBT-5G65K7PSB"}
  - Action: Treat seconds-to-close and quote freshness as invalid until the source timestamps are reconciled.
- **CRITICAL · `SEED_FIXTURE_MARKED_OFFICIAL` · `savehumanity.sqlite3:trades[1]`** — 1: synthetic fixture is represented as an official/provenance-passing input.
  - Evidence: {"action":"buy","client_order_id":"paper","count":52.0,"disagreement":0.15032348714385224,"edge":0.0655021974287705,"estimator_a":0.7611984871438522,"estimator_b":0.610875,"event_type":"sports_moneyline","exit_reasoning…
  - Action: Set official=false and provenance gate to FAIL; exclude the record from live bets and ROI.
- **CRITICAL · `SYNTHETIC_FINAL_CALLED_VERIFIED` · `savehumanity.sqlite3:trades[1]`** — 1: a synthetic final is described as verified.
  - Evidence: {"action":"buy","client_order_id":"paper","count":52.0,"disagreement":0.15032348714385224,"edge":0.0655021974287705,"estimator_a":0.7611984871438522,"estimator_b":0.610875,"event_type":"sports_moneyline","exit_reasoning…
  - Action: Require an official final-score source and content hash before settlement.
- **HIGH · `SYNTHETIC_RECORD_WITH_VERIFIED_LABEL` · `savehumanity.sqlite3:trades[1]`** — 1: synthetic/paper record carries a verified/executed label.
  - Evidence: {"class":"synthetic_paper","outcome":"win","status":"settled"}
  - Action: Separate mechanism-test results from demo execution and official settlement.
- **CRITICAL · `SEED_FIXTURE_MARKED_OFFICIAL` · `savehumanity.sqlite3:trades[2]`** — 2: synthetic fixture is represented as an official/provenance-passing input.
  - Evidence: {"action":"buy","client_order_id":"paper","count":35.0,"disagreement":0.07154653642473485,"edge":0.018871807284947084,"estimator_a":0.6706715364247349,"estimator_b":0.599125,"event_type":"sports_moneyline","exit_reasoni…
  - Action: Set official=false and provenance gate to FAIL; exclude the record from live bets and ROI.
- **CRITICAL · `SYNTHETIC_FINAL_CALLED_VERIFIED` · `savehumanity.sqlite3:trades[2]`** — 2: a synthetic final is described as verified.
  - Evidence: {"action":"buy","client_order_id":"paper","count":35.0,"disagreement":0.07154653642473485,"edge":0.018871807284947084,"estimator_a":0.6706715364247349,"estimator_b":0.599125,"event_type":"sports_moneyline","exit_reasoni…
  - Action: Require an official final-score source and content hash before settlement.
- **HIGH · `SYNTHETIC_RECORD_WITH_VERIFIED_LABEL` · `savehumanity.sqlite3:trades[2]`** — 2: synthetic/paper record carries a verified/executed label.
  - Evidence: {"class":"synthetic_paper","outcome":"lose","status":"settled"}
  - Action: Separate mechanism-test results from demo execution and official settlement.
- **CRITICAL · `SEED_FIXTURE_MARKED_OFFICIAL` · `savehumanity.sqlite3:trades[3]`** — 3: synthetic fixture is represented as an official/provenance-passing input.
  - Evidence: {"action":"buy","client_order_id":"paper","count":45.0,"disagreement":0.14665466719611864,"edge":0.0597059334392237,"estimator_a":0.8174046671961186,"estimator_b":0.67075,"event_type":"sports_moneyline","exit_reasoning"…
  - Action: Set official=false and provenance gate to FAIL; exclude the record from live bets and ROI.
- **CRITICAL · `SYNTHETIC_FINAL_CALLED_VERIFIED` · `savehumanity.sqlite3:trades[3]`** — 3: a synthetic final is described as verified.
  - Evidence: {"action":"buy","client_order_id":"paper","count":45.0,"disagreement":0.14665466719611864,"edge":0.0597059334392237,"estimator_a":0.8174046671961186,"estimator_b":0.67075,"event_type":"sports_moneyline","exit_reasoning"…
  - Action: Require an official final-score source and content hash before settlement.
- **HIGH · `SYNTHETIC_RECORD_WITH_VERIFIED_LABEL` · `savehumanity.sqlite3:trades[3]`** — 3: synthetic/paper record carries a verified/executed label.
  - Evidence: {"class":"synthetic_paper","outcome":"win","status":"settled"}
  - Action: Separate mechanism-test results from demo execution and official settlement.
- **HIGH · `SYNTHETIC_FINAL_IN_LEDGER` · `savehumanity.sqlite3:finals[seed-nba-001]`** — Synthetic final is present in a settlement-results table.
  - Evidence: {"away_score":109,"away_team":"New York Knicks","date":"2026-12-26","fetched_at":1798232929.192683,"game_id":"seed-nba-001","home_score":118,"home_team":"Boston Celtics","quarters_json":"[30, 32, 28, 28, 29, 27, 27, 26]…
  - Action: Do not settle or rank a trade from this row; replace with an official final and hash.
- **HIGH · `SYNTHETIC_FINAL_IN_LEDGER` · `savehumanity.sqlite3:finals[seed-nba-002]`** — Synthetic final is present in a settlement-results table.
  - Evidence: {"away_score":112,"away_team":"Minnesota Timberwolves","date":"2026-12-26","fetched_at":1798232929.1937137,"game_id":"seed-nba-002","home_score":104,"home_team":"Denver Nuggets","quarters_json":"[27, 30, 24, 23, 28, 26,…
  - Action: Do not settle or rank a trade from this row; replace with an official final and hash.
- **HIGH · `SYNTHETIC_FINAL_IN_LEDGER` · `savehumanity.sqlite3:finals[seed-wbb-001]`** — Synthetic final is present in a settlement-results table.
  - Evidence: {"away_score":71,"away_team":"South Carolina Women","date":"2026-12-26","fetched_at":1798232929.194596,"game_id":"seed-wbb-001","home_score":76,"home_team":"UConn Women","quarters_json":"[20, 18, 19, 19, 18, 18, 20, 15]…
  - Action: Do not settle or rank a trade from this row; replace with an official final and hash.
- **CRITICAL · `SYNTHETIC_FINAL_CALLED_VERIFIED` · `dashboard_data.json`** — record: a synthetic final is described as verified.
  - Evidence: {"all_opportunities_with_reasoning":[{"_pnl_usd":-10.0,"_roi":-1.0,"away":"SYN-NYK","blend_p":0.4609,"contracts":26,"data_mode":"sample","disagreement":0.3252,"entry_price":0.38,"estimator_detail":{"adjustment_notes":["…
  - Action: Require an official final-score source and content hash before settlement.
- **CRITICAL · `SEED_FIXTURE_MARKED_OFFICIAL` · `evaluations.jsonl:line1`** — seed-nba-001: synthetic fixture is represented as an official/provenance-passing input.
  - Evidence: {"away":"New York Knicks","confidence_tier":"C (low)","disagreement":0.15032348714385224,"edge":0.0655021974287705,"estimator_a":0.7611984871438522,"estimator_b":0.610875,"ev_cents":6.550219742877044,"event_type":"sport…
  - Action: Set official=false and provenance gate to FAIL; exclude the record from live bets and ROI.
- **CRITICAL · `SEED_FIXTURE_MARKED_OFFICIAL` · `evaluations.jsonl:line1.gates`** — record: synthetic fixture is represented as an official/provenance-passing input.
  - Evidence: {"allowed":true,"gates":[{"evidence":{"age_hours":0.0},"gate":"G1","name":"data_freshness","pass":true,"reasoning":"Inputs are 0.0h old (limit 30h for NBA)."},{"evidence":{"sources":[{"official":true,"sha256":"seed","ti…
  - Action: Set official=false and provenance gate to FAIL; exclude the record from live bets and ROI.
- **CRITICAL · `SEED_FIXTURE_MARKED_OFFICIAL` · `evaluations.jsonl:line1.gates.gates[1]`** — record: synthetic fixture is represented as an official/provenance-passing input.
  - Evidence: {"evidence":{"sources":[{"official":true,"sha256":"seed","tier":"SEED_FIXTURE_SYNTHETIC","url":"seed-fixture://seed-nba-001"}]},"gate":"G2","name":"provenance_official","pass":true,"reasoning":"1/1 inputs trace to an of…
  - Action: Set official=false and provenance gate to FAIL; exclude the record from live bets and ROI.
- **CRITICAL · `SEED_FIXTURE_MARKED_OFFICIAL` · `evaluations.jsonl:line1.gates.gates[1].evidence`** — record: synthetic fixture is represented as an official/provenance-passing input.
  - Evidence: {"sources":[{"official":true,"sha256":"seed","tier":"SEED_FIXTURE_SYNTHETIC","url":"seed-fixture://seed-nba-001"}]}
  - Action: Set official=false and provenance gate to FAIL; exclude the record from live bets and ROI.
- **CRITICAL · `SEED_FIXTURE_MARKED_OFFICIAL` · `evaluations.jsonl:line1.gates.gates[1].evidence.sources[0]`** — record: synthetic fixture is represented as an official/provenance-passing input.
  - Evidence: {"official":true,"sha256":"seed","tier":"SEED_FIXTURE_SYNTHETIC","url":"seed-fixture://seed-nba-001"}
  - Action: Set official=false and provenance gate to FAIL; exclude the record from live bets and ROI.
- **CRITICAL · `SEED_FIXTURE_MARKED_OFFICIAL` · `evaluations.jsonl:line2`** — seed-nba-002: synthetic fixture is represented as an official/provenance-passing input.
  - Evidence: {"away":"Minnesota Timberwolves","confidence_tier":"C (low)","disagreement":0.07154653642473485,"edge":0.018871807284947084,"estimator_a":0.6706715364247349,"estimator_b":0.599125,"ev_cents":1.8871807284947018,"event_ty…
  - Action: Set official=false and provenance gate to FAIL; exclude the record from live bets and ROI.
- **CRITICAL · `SEED_FIXTURE_MARKED_OFFICIAL` · `evaluations.jsonl:line2.gates`** — record: synthetic fixture is represented as an official/provenance-passing input.
  - Evidence: {"allowed":true,"gates":[{"evidence":{"age_hours":0.0},"gate":"G1","name":"data_freshness","pass":true,"reasoning":"Inputs are 0.0h old (limit 30h for NBA)."},{"evidence":{"sources":[{"official":true,"sha256":"seed","ti…
  - Action: Set official=false and provenance gate to FAIL; exclude the record from live bets and ROI.
- **CRITICAL · `SEED_FIXTURE_MARKED_OFFICIAL` · `evaluations.jsonl:line2.gates.gates[1]`** — record: synthetic fixture is represented as an official/provenance-passing input.
  - Evidence: {"evidence":{"sources":[{"official":true,"sha256":"seed","tier":"SEED_FIXTURE_SYNTHETIC","url":"seed-fixture://seed-nba-002"}]},"gate":"G2","name":"provenance_official","pass":true,"reasoning":"1/1 inputs trace to an of…
  - Action: Set official=false and provenance gate to FAIL; exclude the record from live bets and ROI.
- **CRITICAL · `SEED_FIXTURE_MARKED_OFFICIAL` · `evaluations.jsonl:line2.gates.gates[1].evidence`** — record: synthetic fixture is represented as an official/provenance-passing input.
  - Evidence: {"sources":[{"official":true,"sha256":"seed","tier":"SEED_FIXTURE_SYNTHETIC","url":"seed-fixture://seed-nba-002"}]}
  - Action: Set official=false and provenance gate to FAIL; exclude the record from live bets and ROI.
- **CRITICAL · `SEED_FIXTURE_MARKED_OFFICIAL` · `evaluations.jsonl:line2.gates.gates[1].evidence.sources[0]`** — record: synthetic fixture is represented as an official/provenance-passing input.
  - Evidence: {"official":true,"sha256":"seed","tier":"SEED_FIXTURE_SYNTHETIC","url":"seed-fixture://seed-nba-002"}
  - Action: Set official=false and provenance gate to FAIL; exclude the record from live bets and ROI.
- **CRITICAL · `SEED_FIXTURE_MARKED_OFFICIAL` · `evaluations.jsonl:line3`** — seed-wbb-001: synthetic fixture is represented as an official/provenance-passing input.
  - Evidence: {"away":"South Carolina Women","confidence_tier":"C (low)","disagreement":0.14665466719611864,"edge":0.0597059334392237,"estimator_a":0.8174046671961186,"estimator_b":0.67075,"ev_cents":5.970593343922374,"event_type":"s…
  - Action: Set official=false and provenance gate to FAIL; exclude the record from live bets and ROI.
- **CRITICAL · `SEED_FIXTURE_MARKED_OFFICIAL` · `evaluations.jsonl:line3.gates`** — record: synthetic fixture is represented as an official/provenance-passing input.
  - Evidence: {"allowed":true,"gates":[{"evidence":{"age_hours":0.0},"gate":"G1","name":"data_freshness","pass":true,"reasoning":"Inputs are 0.0h old (limit 30h for WBB)."},{"evidence":{"sources":[{"official":true,"sha256":"seed","ti…
  - Action: Set official=false and provenance gate to FAIL; exclude the record from live bets and ROI.
- **CRITICAL · `SEED_FIXTURE_MARKED_OFFICIAL` · `evaluations.jsonl:line3.gates.gates[1]`** — record: synthetic fixture is represented as an official/provenance-passing input.
  - Evidence: {"evidence":{"sources":[{"official":true,"sha256":"seed","tier":"SEED_FIXTURE_SYNTHETIC","url":"seed-fixture://seed-wbb-001"}]},"gate":"G2","name":"provenance_official","pass":true,"reasoning":"1/1 inputs trace to an of…
  - Action: Set official=false and provenance gate to FAIL; exclude the record from live bets and ROI.
- **CRITICAL · `SEED_FIXTURE_MARKED_OFFICIAL` · `evaluations.jsonl:line3.gates.gates[1].evidence`** — record: synthetic fixture is represented as an official/provenance-passing input.
  - Evidence: {"sources":[{"official":true,"sha256":"seed","tier":"SEED_FIXTURE_SYNTHETIC","url":"seed-fixture://seed-wbb-001"}]}
  - Action: Set official=false and provenance gate to FAIL; exclude the record from live bets and ROI.
- **CRITICAL · `SEED_FIXTURE_MARKED_OFFICIAL` · `evaluations.jsonl:line3.gates.gates[1].evidence.sources[0]`** — record: synthetic fixture is represented as an official/provenance-passing input.
  - Evidence: {"official":true,"sha256":"seed","tier":"SEED_FIXTURE_SYNTHETIC","url":"seed-fixture://seed-wbb-001"}
  - Action: Set official=false and provenance gate to FAIL; exclude the record from live bets and ROI.
- **CRITICAL · `HARD_GATE_VETO_BYPASSED` · `h34ffd845025__gate_evaluations.json.evaluations[4]`** — SEED-NFL-1001: allowed decision has non-waived hard-gate failure(s).
  - Evidence: ["data_freshness_provenance"]
  - Action: Block the order until every hard gate passes without a replay waiver.
- **HIGH · `REPLAY_WAIVER_ALLOWS_TRADE` · `h6f4c94c3dc6__backtest_evals.json.evaluations[0]`** — BT-NBA-1000: replay waiver(s) contribute to a TRADE/allowed decision.
  - Evidence: {"decision":"TRADE","replay":true,"trade_allowed":true,"waived_gates":["data_freshness_provenance"]}
  - Action: Keep replay results in a separate mechanism-test surface; never use waived gates for live execution.
- **HIGH · `REPLAY_WAIVER_ALLOWS_TRADE` · `h6f4c94c3dc6__backtest_evals.json.evaluations[2]`** — BT-NBA-1002: replay waiver(s) contribute to a TRADE/allowed decision.
  - Evidence: {"decision":"TRADE","replay":true,"trade_allowed":true,"waived_gates":["data_freshness_provenance"]}
  - Action: Keep replay results in a separate mechanism-test surface; never use waived gates for live execution.
- **HIGH · `REPLAY_WAIVER_ALLOWS_TRADE` · `h6f4c94c3dc6__backtest_evals.json.evaluations[4]`** — BT-NBA-1004: replay waiver(s) contribute to a TRADE/allowed decision.
  - Evidence: {"decision":"TRADE","replay":true,"trade_allowed":true,"waived_gates":["data_freshness_provenance"]}
  - Action: Keep replay results in a separate mechanism-test surface; never use waived gates for live execution.
- **HIGH · `REPLAY_WAIVER_ALLOWS_TRADE` · `h6f4c94c3dc6__backtest_evals.json.evaluations[9]`** — BT-NBA-1009: replay waiver(s) contribute to a TRADE/allowed decision.
  - Evidence: {"decision":"TRADE","replay":true,"trade_allowed":true,"waived_gates":["data_freshness_provenance"]}
  - Action: Keep replay results in a separate mechanism-test surface; never use waived gates for live execution.
- **HIGH · `REPLAY_WAIVER_ALLOWS_TRADE` · `h6f4c94c3dc6__backtest_evals.json.evaluations[11]`** — BT-NBA-1011: replay waiver(s) contribute to a TRADE/allowed decision.
  - Evidence: {"decision":"TRADE","replay":true,"trade_allowed":true,"waived_gates":["data_freshness_provenance"]}
  - Action: Keep replay results in a separate mechanism-test surface; never use waived gates for live execution.
- **HIGH · `REPLAY_WAIVER_ALLOWS_TRADE` · `h6f4c94c3dc6__backtest_evals.json.evaluations[13]`** — BT-NBA-1013: replay waiver(s) contribute to a TRADE/allowed decision.
  - Evidence: {"decision":"TRADE","replay":true,"trade_allowed":true,"waived_gates":["data_freshness_provenance"]}
  - Action: Keep replay results in a separate mechanism-test surface; never use waived gates for live execution.
- **HIGH · `REPLAY_WAIVER_ALLOWS_TRADE` · `h6f4c94c3dc6__backtest_evals.json.evaluations[15]`** — BT-NBA-1015: replay waiver(s) contribute to a TRADE/allowed decision.
  - Evidence: {"decision":"TRADE","replay":true,"trade_allowed":true,"waived_gates":["data_freshness_provenance"]}
  - Action: Keep replay results in a separate mechanism-test surface; never use waived gates for live execution.
- **HIGH · `REPLAY_WAIVER_ALLOWS_TRADE` · `h6f4c94c3dc6__backtest_evals.json.evaluations[17]`** — BT-NBA-1017: replay waiver(s) contribute to a TRADE/allowed decision.
  - Evidence: {"decision":"TRADE","replay":true,"trade_allowed":true,"waived_gates":["data_freshness_provenance"]}
  - Action: Keep replay results in a separate mechanism-test surface; never use waived gates for live execution.
- **HIGH · `NEGATIVE_EDGE_TRADE` · `h6f4c94c3dc6__backtest_evals.json.evaluations[17]`** — BT-NBA-1017: TRADE decision has negative edge/EV.
  - Evidence: {"decision":"TRADE","edge":-0.0397}
  - Action: Require positive net EV after fees before allowing an entry.
- **HIGH · `REPLAY_WAIVER_ALLOWS_TRADE` · `h6f4c94c3dc6__backtest_evals.json.evaluations[18]`** — BT-NBA-1018: replay waiver(s) contribute to a TRADE/allowed decision.
  - Evidence: {"decision":"TRADE","replay":true,"trade_allowed":true,"waived_gates":["data_freshness_provenance"]}
  - Action: Keep replay results in a separate mechanism-test surface; never use waived gates for live execution.
- **HIGH · `REPLAY_WAIVER_ALLOWS_TRADE` · `h6f4c94c3dc6__backtest_evals.json.evaluations[19]`** — BT-NBA-1019: replay waiver(s) contribute to a TRADE/allowed decision.
  - Evidence: {"decision":"TRADE","replay":true,"trade_allowed":true,"waived_gates":["data_freshness_provenance"]}
  - Action: Keep replay results in a separate mechanism-test surface; never use waived gates for live execution.
- **HIGH · `REPLAY_WAIVER_ALLOWS_TRADE` · `h6f4c94c3dc6__backtest_evals.json.evaluations[22]`** — BT-NFL-2002: replay waiver(s) contribute to a TRADE/allowed decision.
  - Evidence: {"decision":"TRADE","replay":true,"trade_allowed":true,"waived_gates":["data_freshness_provenance"]}
  - Action: Keep replay results in a separate mechanism-test surface; never use waived gates for live execution.
- **HIGH · `REPLAY_WAIVER_ALLOWS_TRADE` · `h6f4c94c3dc6__backtest_evals.json.evaluations[25]`** — BT-NFL-2005: replay waiver(s) contribute to a TRADE/allowed decision.
  - Evidence: {"decision":"TRADE","replay":true,"trade_allowed":true,"waived_gates":["data_freshness_provenance"]}
  - Action: Keep replay results in a separate mechanism-test surface; never use waived gates for live execution.
- **HIGH · `NEGATIVE_EDGE_TRADE` · `h6f4c94c3dc6__backtest_evals.json.evaluations[25]`** — BT-NFL-2005: TRADE decision has negative edge/EV.
  - Evidence: {"decision":"TRADE","edge":-0.0346}
  - Action: Require positive net EV after fees before allowing an entry.
- **CRITICAL · `SYNTHETIC_FINAL_CALLED_VERIFIED` · `7ce5fec3d3f18b67__dashboard.json`** — record: a synthetic final is described as verified.
  - Evidence: {"bet_surface_gated_only":[{"applicable_gates":10,"client_order_id":"4b477b39-96e8-5ac0-88e1-4b75d618b4fd","confidence_tier":"MODERATE_AGREEMENT","contracts":17,"decision":"TRADE","edge":0.1343,"entry_reasoning":"G01 DA…
  - Action: Require an official final-score source and content hash before settlement.
- **CRITICAL · `SYNTHETIC_FINAL_CALLED_VERIFIED` · `dashboard_latest.json`** — record: a synthetic final is described as verified.
  - Evidence: {"bet_surface_gated_only":[{"applicable_gates":10,"client_order_id":"4b477b39-96e8-5ac0-88e1-4b75d618b4fd","confidence_tier":"MODERATE_AGREEMENT","contracts":17,"decision":"TRADE","edge":0.1343,"entry_reasoning":"G01 DA…
  - Action: Require an official final-score source and content hash before settlement.
- **CRITICAL · `HARD_GATE_VETO_BYPASSED` · `h4c1f9d2a7e6__dashboard_data.json.gate_evaluations[4]`** — SEED-NFL-1001: allowed decision has non-waived hard-gate failure(s).
  - Evidence: ["data_freshness_provenance"]
  - Action: Block the order until every hard gate passes without a replay waiver.
- **CRITICAL · `SYNTHETIC_FINAL_CALLED_VERIFIED` · `STRAT-A_full_game_simulation_basketball__PREREG_v1.json`** — record: a synthetic final is described as verified.
  - Evidence: {"estimators":{"A":"adjusted point differential, HCA pinned to measured home-win rate","B":"efficiency (off/def RTG, pace) + injury-adjusted Monte Carlo game flow"},"first_bet_gate":"No demo bet under this strategy unti…
  - Action: Require an official final-score source and content hash before settlement.
- **CRITICAL · `MARKDOWN_SYNTHETIC_VERIFIED_FINAL` · `SH-8ae4804618ed9070332348f0_trade-analysis-and-strategy-research.md:line56`** — Markdown calls a synthetic final verified.
  - Evidence: - **Exit/settlement reasoning:** Settled from verified final seed-nba-001: New York Knicks 109 @ Boston Celtics 118 (source SEED_FIXTURE_SYNTHETIC (not official)). Selected Boston Celtics; winner Boston Celtics -> WIN. …
  - Action: Require an official final feed before settlement.
- **CRITICAL · `MARKDOWN_SYNTHETIC_VERIFIED_FINAL` · `SH-8ae4804618ed9070332348f0_trade-analysis-and-strategy-research.md:line66`** — Markdown calls a synthetic final verified.
  - Evidence: - **Exit/settlement reasoning:** Settled from verified final seed-nba-002: Minnesota Timberwolves 112 @ Denver Nuggets 104 (source SEED_FIXTURE_SYNTHETIC (not official)). Selected Denver Nuggets; winner Minnesota Timber…
  - Action: Require an official final feed before settlement.
- **CRITICAL · `MARKDOWN_SYNTHETIC_VERIFIED_FINAL` · `SH-8ae4804618ed9070332348f0_trade-analysis-and-strategy-research.md:line76`** — Markdown calls a synthetic final verified.
  - Evidence: - **Exit/settlement reasoning:** Settled from verified final seed-wbb-001: South Carolina Women 71 @ UConn Women 76 (source SEED_FIXTURE_SYNTHETIC (not official)). Selected UConn Women; winner UConn Women -> WIN. PNL +1…
  - Action: Require an official final feed before settlement.
- **HIGH · `MARKDOWN_NEGATIVE_EDGE_TRADE` · `h89fffcd8e9e6c1c4__trade-analysis-2026-12-25.md:line113`** — Trade block reports negative edge while labelled TRADE.
  - Evidence: **Trade 4 — KXNBAGAME-26DEC25NYKSAS-NYK (NO @ 43c, 0.78u) — demo_failed** - *Entry reason:* SIM-FULLGAME-ML: model 0.471 vs market 0.43 → edge +0.099; 9/10 gates - *Model vs market:* model 47.1% vs market 43.0% → edge 9…
  - Action: Require positive net EV before entry.
- **HIGH · `MARKDOWN_NEGATIVE_EDGE_TRADE` · `h89fffcd8e9e6c1c4__trade-analysis-2026-12-25.md:line123`** — Trade block reports negative edge while labelled TRADE.
  - Evidence: **Trade 5 — KXNBAGAME-26DEC25GSWDEN-GSW (NO @ 61c, 0.66u) — demo_failed** - *Entry reason:* SIM-FULLGAME-ML: model 0.657 vs market 0.61 → edge -0.267; 9/10 gates - *Model vs market:* model 65.7% vs market 61.0% → edge -…
  - Action: Require positive net EV before entry.
- **HIGH · `MARKDOWN_ZERO_CONTRACT_TRADE` · `trade_analysis_report_20261225_sh20ee935e49bda.md:line22`** — Markdown trade row has zero contracts.
  - Evidence: - **Entry reasoning:** WOULD TRADE (gates passed: 4/5 applicable gates passed (80% >= 75% required), hard failures=[]) but placement blocked: dry-run flag. Sizing={'contracts': 0, 'units': 0.0}
  - Action: Classify as no-order evaluation.
- **HIGH · `MARKDOWN_ZERO_CONTRACT_TRADE` · `trade_analysis_report_20261225_sh20ee935e49bda.md:line30`** — Markdown trade row has zero contracts.
  - Evidence: - **Entry reasoning:** WOULD TRADE (gates passed: 4/5 applicable gates passed (80% >= 75% required), hard failures=[]) but placement blocked: dry-run flag. Sizing={'contracts': 0, 'units': 0.0}
  - Action: Classify as no-order evaluation.
- **HIGH · `WIDE_BOOK_JUMP_REQUIRES_VERIFICATION` · `price_ticks:KXNBAAST-26DEC25PHILAL-LALZWILLIAMS11-6`** — A >=$0.10 move has at least one wide/zero-one endpoint and is not slope-eligible.
  - Evidence: {"delta_usd":-0.47000000000000003,"direction":"DOWN","end_utc":"2026-12-25T21:41:33.771116Z","from_price":0.505,"news_attribution":"not_verified_by_this_audit","quote_quality":"wide->two_sided","slope_eligible":false,"s…
  - Action: Re-read the raw order book and news timeline before calling this a tradable price jump.
- **HIGH · `WIDE_BOOK_JUMP_REQUIRES_VERIFICATION` · `price_ticks:KXNBAAST-26DEC25MIABOS-MIAPLARSSON9-2`** — A >=$0.10 move has at least one wide/zero-one endpoint and is not slope-eligible.
  - Evidence: {"delta_usd":0.435,"direction":"UP","end_utc":"2026-12-25T21:41:34.104505Z","from_price":0.065,"news_attribution":"not_verified_by_this_audit","quote_quality":"wide->zero_one_wide","slope_eligible":false,"start_utc":"20…
  - Action: Re-read the raw order book and news timeline before calling this a tradable price jump.
- **HIGH · `WIDE_BOOK_JUMP_REQUIRES_VERIFICATION` · `price_ticks:KXNBAPRA-26DEC25PHILAL-PHIDWADE45-10`** — A >=$0.10 move has at least one wide/zero-one endpoint and is not slope-eligible.
  - Evidence: {"delta_usd":-0.20999999999999996,"direction":"DOWN","end_utc":"2026-12-25T21:41:34.118104Z","from_price":0.71,"news_attribution":"not_verified_by_this_audit","quote_quality":"wide->zero_one_wide","slope_eligible":false…
  - Action: Re-read the raw order book and news timeline before calling this a tradable price jump.
- **HIGH · `WIDE_BOOK_JUMP_REQUIRES_VERIFICATION` · `price_ticks:KXNBAPRA-26DEC25DENGSW-DENKDUNN8-15`** — A >=$0.10 move has at least one wide/zero-one endpoint and is not slope-eligible.
  - Evidence: {"delta_usd":-0.20499999999999996,"direction":"DOWN","end_utc":"2026-12-25T21:41:34.526851Z","from_price":0.705,"news_attribution":"not_verified_by_this_audit","quote_quality":"wide->zero_one_wide","slope_eligible":fals…
  - Action: Re-read the raw order book and news timeline before calling this a tradable price jump.
- **HIGH · `WIDE_BOOK_JUMP_REQUIRES_VERIFICATION` · `price_ticks:KXNBAREB-26DEC25PHILAL-PHIDBARLOW25-4`** — A >=$0.10 move has at least one wide/zero-one endpoint and is not slope-eligible.
  - Evidence: {"delta_usd":0.19500000000000006,"direction":"UP","end_utc":"2026-12-25T21:41:34.471064Z","from_price":0.5,"news_attribution":"not_verified_by_this_audit","quote_quality":"wide->wide","slope_eligible":false,"start_utc":…
  - Action: Re-read the raw order book and news timeline before calling this a tradable price jump.
- **HIGH · `WIDE_BOOK_JUMP_REQUIRES_VERIFICATION` · `price_ticks:KXNBAPTS-26DEC25MIABOS-MIAPLARSSON9-5`** — A >=$0.10 move has at least one wide/zero-one endpoint and is not slope-eligible.
  - Evidence: {"delta_usd":-0.125,"direction":"DOWN","end_utc":"2026-12-25T21:41:34.109329Z","from_price":0.26,"news_attribution":"not_verified_by_this_audit","quote_quality":"wide->wide","slope_eligible":false,"start_utc":"2026-12-2…
  - Action: Re-read the raw order book and news timeline before calling this a tradable price jump.

## Questions that would most improve performance

1. How many verified demo fills, with official settlements, exist per strategy after duplicates are removed?
2. Does estimator disagreement predict calibration error on held-out verified settlements?
3. Which individual gate has positive out-of-sample lift after hard gates are enforced?
4. Does the market-anchored blend beat model-only and market-only log-loss out of sample?
5. Are rest, travel, and injury-minute adjustments calibrated against official game flows?
6. Does joint parlay simulation with measured rho beat the naive product out of sample?
7. Do verified news-linked jumps predict subsequent price reversion or continuation?
8. What is the minimum settled sample size needed before changing the 75% threshold?
9. Do actual demo fees and spreads match the fee model used in expected value?
10. Can synthetic replay waivers be isolated completely from every live execution and ROI surface?

## Limitations / flagged for review

- This session performed a read-only local audit; it did not independently re-fetch Kalshi, ESPN, NBA, NCAA, NWS, or news sources. The input manifest records hashes; changed/new inputs are flagged and require a fresh run.
- Stored source labels and order IDs are evidence of a prior record, not a fresh verification in this session.
- JSON/CSV parsing covers structured artifacts; Markdown checks are heuristic and do not reconstruct every historical trade.
- Hash-chain verification is reported only for formats implemented here. `unverified` is not a claim that a chain is intact; `verified_with_exclusions` means the listed envelope fields are outside the hash body.
- Credential values are not included in audit outputs; sensitive-looking files and records are excluded from structured findings.
- No real-money or demo order was sent, and no shared output was modified.

## Integration recommendations

1. Integration owner: publish separate `verified_demo`, `paper`, `synthetic_backtest`, and `synthetic_seed` surfaces.
2. Integration owner: suppress synthetic/paper PnL from all-trades ROI and best-event rankings.
3. Integration owner: make official provenance a non-waivable hard gate for live orders and settlements.
4. Integration owner: reconcile unit caps and strategy versions before promoting any legacy backtest.
5. Next research cycle: collect a longer, timestamped demo tick series before fitting price/time slopes or news causal claims.

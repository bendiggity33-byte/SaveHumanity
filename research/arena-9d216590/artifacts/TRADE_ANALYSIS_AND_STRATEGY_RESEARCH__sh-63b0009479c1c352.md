# TRADE ANALYSIS & STRATEGY RESEARCH — arena/9d216590

_Captured 2026-12-25T23:36:12.785637Z (epoch 1798241772.786 s). Session: `arena/9d216590-savehumanity`._

> **READ-ONLY Kalshi DEMO RESEARCH — 0 orders placed.**  **SYNTHETIC_MOCK:** all market rows in this artifact are fictional; no live claim.

This report is branch-local evidence for integration review. It does not modify the canonical database, dashboard, ledger, or shared reports.

## Capture and provenance

| Field | Value |
|---|---|
| Mode | mock |
| Data class | SYNTHETIC_MOCK |
| Authenticated | True |
| Authentication attempted | True |
| Signing key type | synthetic |
| Unique markets | 3 |
| Nonzero-price markets | 3 |
| Zero/unpriced markets | 0 |
| Parseable close times | 3 |
| Listings truncated | 0 |
| Targeted series candidates | 0 |
| Orders placed | 0 |
| Official sports provenance verified | False |

## Portfolio read summary (demo only; raw account state withheld)

| Component | Safe summary |
|---|---|
| Balance payload | received; amounts withheld |
| Position rows returned | 0 event + 0 market rows; synthetic mock; no account state |
| Resting order rows returned | 0 rows; synthetic mock; no account state |
| Session attribution | 0 orders placed by this capture; prior rows are not session performance |
_Synthetic mock only; no real account state or portfolio performance is represented._

## Market coverage by category

| Category (heuristic) | Markets | Nonzero price | Zero/unpriced | Median sec to close | Min sec | Max sec |
|---|---|---|---|---|---|---|
| Crypto | 1 | 1 | 0 | 87827.2 | 87827.214 | 87827.214 |
| NBA | 1 | 1 | 0 | 260627.2 | 260627.214 | 260627.214 |
| Weather | 1 | 1 | 0 | 44627.2 | 44627.214 | 44627.214 |

## Price USD and time in seconds — captured markets

| Ticker | Category | Title | Yes bid $ | Yes ask $ | Mid $ | Last $ | Captured epoch s | Seconds to close | OI |
|---|---|---|---|---|---|---|---|---|---|
| MOCK-CRYPTO-BTC | Crypto | SYNTHETIC crypto contract example | 0.6000 | 0.6200 | 0.6100 | 0.6100 | 1798241772.786 | 87827.214 | 5 |
| MOCK-NBA-GAME | NBA | SYNTHETIC NBA game example | 0.5100 | 0.5500 | 0.5300 | 0.5300 | 1798241772.786 | 260627.214 | 25 |
| MOCK-WEATHER-HIGH | Weather | SYNTHETIC weather threshold example | 0.4000 | 0.4400 | 0.4200 | 0.4200 | 1798241772.786 | 44627.214 | 10 |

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

### Ranked realized trades (ROI; small samples are provisional)

_No rows._

### Event-type ranking

_No rows._

### Strategy ranking

_No rows._

## Validation-gate record and 1-unit confidence staking

The canonical policy is ten gates per signal, at least 75% passed, with PROVENANCE and RISK_LIMITS hard gates. This read-only pack does not create a new signal or relax any gate. Historical gate rows are rendered below for review; they are not re-evaluated or promoted. Historical rows may include frozen v1 strategy IDs and unit ladders; those values are audit history, not authorization for a new trade.

| Signal | Ticker | Strategy | Decision | Gates passed | Failed gates | Reason |
|---|---|---|---|---|---|---|
| 56 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator-v2 | REJECT | 7/10 | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$0.004/contract; tier=Low Low tier: disagreement=0.0779 EV=$0.0037/contract edge_pct=0.029 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.057; kelly=0.057.  |
| 55 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator-v2 | REJECT | 8/10 | PROVENANCE, AGREEMENT | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, AGREEMENT; EV=$0.051/contract; tier=Low Low tier: disagreement=0.1633 EV=$0.0508/contract edge_pct=0.145 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.129; kelly=0.129.  |
| 54 | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator-v2 | REJECT | 6/10 | PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS; EV=$-0.075/contract; tier=None EV=$-0.0747 <= 0 after fees; no stake; kelly=0.000.  |
| 53 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | REJECT | 8/10 | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.247/contract; tier=Low Low tier: disagreement=0.1082 EV=$0.2473/contract edge_pct=0.519 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.540; kelly=0.540. prop Casey Armchair 26 edge_z=0.77 sim_mean=29.9 line=24.0 Kelly cross-check 0.540 > 0.35 would size up, but the standardized 1-unit cap binds by design (Kelly never sizes). |
| 52 | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z-v2 | REJECT | 6/10 | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.526/contract; tier=None EV=$-0.5263 <= 0 after fees; no stake; kelly=0.000. prop Jamie Example 25 edge_z=-2.63 sim_mean=3.0 line=23.0 |
| 51 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z-v2 | REJECT | 8/10 | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.104/contract; tier=Low Low tier: disagreement=0.1082 EV=$0.1036/contract edge_pct=0.237 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.247; kelly=0.247. prop Alex Fiction 2 edge_z=0.32 sim_mean=24.3 line=22.0 |
| 50 | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z-v2 | REJECT | 6/10 | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.331/contract; tier=None EV=$-0.3306 <= 0 after fees; no stake; kelly=0.000. prop Robin Sample 1 edge_z=-0.85 sim_mean=17.3 line=24.0 |
| 49 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator-v2 | REJECT | 7/10 | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$-0.024/contract; tier=None EV=$-0.0236 <= 0 after fees; no stake; kelly=0.000.  |
| 48 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$0.004/contract; 1 + floor(0.029*20) - floor(0.078*10) = 1, clamped [0,5]; kelly=0.057.  |
| 47 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 8/10 | PROVENANCE, AGREEMENT | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, AGREEMENT; EV=$0.051/contract; 1 + floor(0.145*20) - floor(0.163*10) = 2, clamped [0,5]; kelly=0.129.  |
| 46 | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator | REJECT | 6/10 | PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS; EV=$-0.075/contract; edge_pct -0.095 <= minimum 0.0; kelly=0.000.  |
| 45 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.247/contract; 1 + floor(0.519*20) - floor(0.108*10) = 10, clamped [0,5]; kelly=0.540. prop Casey Armchair 26 edge_z=0.77 sim_mean=29.9 line=24.0 |
| 44 | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.526/contract; edge_pct -0.998 <= minimum 0.0; kelly=0.000. prop Jamie Example 25 edge_z=-2.63 sim_mean=3.0 line=23.0 |
| 43 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.104/contract; 1 + floor(0.237*20) - floor(0.108*10) = 4, clamped [0,5]; kelly=0.247. prop Alex Fiction 2 edge_z=0.32 sim_mean=24.3 line=22.0 |
| 42 | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.331/contract; edge_pct -0.614 <= minimum 0.0; kelly=0.000. prop Robin Sample 1 edge_z=-0.85 sim_mean=17.3 line=24.0 |
| 41 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$-0.024/contract; edge_pct -0.011 <= minimum 0.0; kelly=0.000.  |
| 40 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$0.004/contract; 1 + floor(0.029*20) - floor(0.078*10) = 1, clamped [0,5]; kelly=0.057.  |
| 39 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 8/10 | PROVENANCE, AGREEMENT | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, AGREEMENT; EV=$0.051/contract; 1 + floor(0.145*20) - floor(0.163*10) = 2, clamped [0,5]; kelly=0.129.  |
| 38 | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator | REJECT | 6/10 | PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS; EV=$-0.075/contract; edge_pct -0.095 <= minimum 0.0; kelly=0.000.  |
| 37 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.247/contract; 1 + floor(0.519*20) - floor(0.108*10) = 10, clamped [0,5]; kelly=0.540. prop Casey Armchair 26 edge_z=0.77 sim_mean=29.9 line=24.0 |
| 36 | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.526/contract; edge_pct -0.998 <= minimum 0.0; kelly=0.000. prop Jamie Example 25 edge_z=-2.63 sim_mean=3.0 line=23.0 |
| 35 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.104/contract; 1 + floor(0.237*20) - floor(0.108*10) = 4, clamped [0,5]; kelly=0.247. prop Alex Fiction 2 edge_z=0.32 sim_mean=24.3 line=22.0 |
| 34 | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.331/contract; edge_pct -0.614 <= minimum 0.0; kelly=0.000. prop Robin Sample 1 edge_z=-0.85 sim_mean=17.3 line=24.0 |
| 33 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$-0.024/contract; edge_pct -0.011 <= minimum 0.0; kelly=0.000.  |
| 32 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$0.004/contract; 1 + floor(0.029*20) - floor(0.078*10) = 1, clamped [0,5]; kelly=0.057.  |
| 31 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 8/10 | PROVENANCE, AGREEMENT | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, AGREEMENT; EV=$0.051/contract; 1 + floor(0.145*20) - floor(0.163*10) = 2, clamped [0,5]; kelly=0.129.  |
| 30 | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator | REJECT | 6/10 | PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS; EV=$-0.075/contract; edge_pct -0.095 <= minimum 0.0; kelly=0.000.  |
| 29 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.247/contract; 1 + floor(0.519*20) - floor(0.108*10) = 10, clamped [0,5]; kelly=0.540. prop Casey Armchair 26 edge_z=0.77 sim_mean=29.9 line=24.0 |
| 28 | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.526/contract; edge_pct -0.998 <= minimum 0.0; kelly=0.000. prop Jamie Example 25 edge_z=-2.63 sim_mean=3.0 line=23.0 |
| 27 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.104/contract; 1 + floor(0.237*20) - floor(0.108*10) = 4, clamped [0,5]; kelly=0.247. prop Alex Fiction 2 edge_z=0.32 sim_mean=24.3 line=22.0 |
| 26 | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.331/contract; edge_pct -0.614 <= minimum 0.0; kelly=0.000. prop Robin Sample 1 edge_z=-0.85 sim_mean=17.3 line=24.0 |
| 25 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$-0.024/contract; edge_pct -0.011 <= minimum 0.0; kelly=0.000.  |
| 24 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$0.004/contract; 1 + floor(0.029*20) - floor(0.078*10) = 1, clamped [0,5]; kelly=0.057.  |
| 23 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 8/10 | PROVENANCE, AGREEMENT | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, AGREEMENT; EV=$0.051/contract; 1 + floor(0.145*20) - floor(0.163*10) = 2, clamped [0,5]; kelly=0.129.  |
| 22 | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator | REJECT | 6/10 | PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS; EV=$-0.075/contract; edge_pct -0.095 <= minimum 0.0; kelly=0.000.  |
| 21 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.247/contract; 1 + floor(0.519*20) - floor(0.108*10) = 10, clamped [0,5]; kelly=0.540. prop Casey Armchair 26 edge_z=0.77 sim_mean=29.9 line=24.0 |
| 20 | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.526/contract; edge_pct -0.998 <= minimum 0.0; kelly=0.000. prop Jamie Example 25 edge_z=-2.63 sim_mean=3.0 line=23.0 |
| 19 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.104/contract; 1 + floor(0.237*20) - floor(0.108*10) = 4, clamped [0,5]; kelly=0.247. prop Alex Fiction 2 edge_z=0.32 sim_mean=24.3 line=22.0 |
| 18 | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.331/contract; edge_pct -0.614 <= minimum 0.0; kelly=0.000. prop Robin Sample 1 edge_z=-0.85 sim_mean=17.3 line=24.0 |
| 17 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$-0.024/contract; edge_pct -0.011 <= minimum 0.0; kelly=0.000.  |
| 16 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$0.004/contract; 1 + floor(0.029*20) - floor(0.078*10) = 1, clamped [0,5]; kelly=0.057.  |
| 15 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 8/10 | PROVENANCE, AGREEMENT | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, AGREEMENT; EV=$0.051/contract; 1 + floor(0.145*20) - floor(0.163*10) = 2, clamped [0,5]; kelly=0.129.  |
| 14 | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator | REJECT | 6/10 | PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS; EV=$-0.075/contract; edge_pct -0.095 <= minimum 0.0; kelly=0.000.  |
| 13 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.247/contract; 1 + floor(0.519*20) - floor(0.108*10) = 10, clamped [0,5]; kelly=0.540. prop Casey Armchair 26 edge_z=0.77 sim_mean=29.9 line=24.0 |
| 12 | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.526/contract; edge_pct -0.998 <= minimum 0.0; kelly=0.000. prop Jamie Example 25 edge_z=-2.63 sim_mean=3.0 line=23.0 |
| 11 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.104/contract; 1 + floor(0.237*20) - floor(0.108*10) = 4, clamped [0,5]; kelly=0.247. prop Alex Fiction 2 edge_z=0.32 sim_mean=24.3 line=22.0 |
| 10 | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.331/contract; edge_pct -0.614 <= minimum 0.0; kelly=0.000. prop Robin Sample 1 edge_z=-0.85 sim_mean=17.3 line=24.0 |
| 9 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$-0.024/contract; edge_pct -0.011 <= minimum 0.0; kelly=0.000.  |
| 8 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$0.004/contract; 1 + floor(0.029*20) - floor(0.078*10) = 1, clamped [0,5]; kelly=0.057.  |
| 7 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 8/10 | PROVENANCE, AGREEMENT | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, AGREEMENT; EV=$0.051/contract; 1 + floor(0.145*20) - floor(0.163*10) = 2, clamped [0,5]; kelly=0.129.  |
| 6 | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator | REJECT | 6/10 | PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS; EV=$-0.075/contract; edge_pct -0.095 <= minimum 0.0; kelly=0.000.  |
| 5 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.247/contract; 1 + floor(0.519*20) - floor(0.108*10) = 10, clamped [0,5]; kelly=0.540. prop Casey Armchair 26 edge_z=0.77 sim_mean=29.9 line=24.0 |
| 4 | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.526/contract; edge_pct -0.998 <= minimum 0.0; kelly=0.000. prop Jamie Example 25 edge_z=-2.63 sim_mean=3.0 line=23.0 |
| 3 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 8/10 | PROVENANCE, LIQUIDITY | 8/10 gates (80%); hard_ok=False; failed: PROVENANCE, LIQUIDITY; EV=$0.104/contract; 1 + floor(0.237*20) - floor(0.108*10) = 4, clamped [0,5]; kelly=0.247. prop Alex Fiction 2 edge_z=0.32 sim_mean=24.3 line=22.0 |
| 2 | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z | REJECT | 6/10 | PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS | 6/10 gates (60%); hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.331/contract; edge_pct -0.614 <= minimum 0.0; kelly=0.000. prop Robin Sample 1 edge_z=-0.85 sim_mean=17.3 line=24.0 |
| 1 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator | REJECT | 7/10 | PROVENANCE, EDGE_EV, RISK_LIMITS | 7/10 gates (70%); hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$-0.024/contract; edge_pct -0.011 <= minimum 0.0; kelly=0.000.  |

**1 unit = 1% of demo bankroll.** Existing canonical tiers are High 1.0u, Medium 0.5u, Low 0.25u, and 0u when EV is non-positive; disagreement and after-fee EV determine the tier. This capture places **0 contracts and 0 units** because it has no model probabilities, verified official sports provenance, or order authorization. Fractional Kelly is never allowed to exceed the one-unit cap.

## Time-price research (observational)

The current capture supplies seconds-to-close for each market but only one timestamp per market. It therefore cannot estimate a time-price slope or claim causation. If a read-only historical DB was supplied, the table below uses only `source='kalshi_demo'` ticks, requires at least three points and two distinct times per ticker, and reports Pearson correlation plus slope in USD/hour. Synthetic ticks are excluded.

| Ticker | n | r(seconds,price) | Slope USD/hour | First price $ | Last price $ | First sec | Last sec | Reliable (n>=10) |
|---|---|---|---|---|---|---|---|---|
| KXNFLRECYDS-26DEC25BUFDEN-DENATRAUTMAN82-5 | 3 | -0.977348 | -1.254655 | 0 | 0.42 | 166922.314491 | 165651.249756 | False |
| KXNFLRSHYDS-26DEC25BUFDEN-DENJCOLEMAN20-35 | 3 | -0.974083 | -1.559559 | 0 | 0.52 | 166922.308412 | 165651.244206 | False |
| KXNBAREB-26DEC25DENGSW-GSWCBASSEY28-6 | 3 | -0.972468 | -0.026785 | 0.5 | 0.51 | 188522.244303 | 187251.188218 | False |
| KXNBAAST-26DEC25PHILAL-PHIABONA30-6 | 3 | 0.972369 | 0.080362 | 0.045 | 0.015 | 168720.272056 | 167449.58904 | False |
| KXNBAPRA-26DEC25PHILAL-PHIABONA30-10 | 3 | -0.970487 | -0.602599 | 0.26 | 0.46 | 168720.078504 | 167449.438092 | False |
| KXNBA3PT-26DEC25DENGSW-GSWGSANTOS15-5 | 3 | -0.970265 | -1.521242 | 0 | 0.505 | 188522.255484 | 187251.197582 | False |
| KXNFLRRYDS-26DEC25BUFDEN-DENJCOLEMAN20-45 | 3 | -0.967798 | -2.356012 | 0 | 0.78 | 166922.309787 | 165651.245243 | False |
| KXNBA3PT-26DEC25PHILAL-LALSMAMUKELASHVILI54-1 | 3 | 0.967004 | 0.43854 | 0.46 | 0.315 | 168720.28094 | 167449.596579 | False |
| KXNFLRECYDS-26DEC25BUFDEN-DENRHARVEY12-75 | 3 | 0.966383 | 0.937789 | 0.495 | 0.185 | 166922.317036 | 165651.2524 | False |
| KXNFLRECYDS-26DEC25BUFDEN-DENEENGRAM1-5 | 3 | -0.964901 | -1.757322 | 0 | 0.58 | 166922.315778 | 165651.251069 | False |
| KXNFLREC-26DEC25BUFDEN-BUFKCOLEMAN0-1 | 3 | -0.96425 | -1.970754 | 0 | 0.65 | 166922.319681 | 165651.254849 | False |
| KXNFLREC-26DEC25BUFDEN-DENATRAUTMAN82-1 | 3 | -0.961159 | -1.505565 | 0 | 0.495 | 166922.320312 | 165651.255377 | False |
| KXNBAREB-26DEC25DENGSW-GSWCBASSEY28-4 | 3 | -0.961115 | -1.536067 | 0 | 0.505 | 188522.243623 | 187251.187616 | False |
| KXNBAREB-26DEC25DENGSW-GSWCBASSEY28-8 | 3 | -0.961115 | -1.536067 | 0 | 0.505 | 188522.244964 | 187251.188982 | False |
| KXNBAPTS-26DEC25DENGSW-GSWCBASSEY28-15 | 3 | -0.961114 | -1.536065 | 0 | 0.505 | 188522.253258 | 187251.195874 | False |
| KXNBAPTS-26DEC25DENGSW-GSWCBASSEY28-5 | 3 | -0.961114 | -1.536065 | 0 | 0.505 | 188522.253919 | 187251.196471 | False |
| KXNFLREC-26DEC25BUFDEN-DENEENGRAM1-1 | 3 | -0.960576 | -1.978164 | 0 | 0.65 | 166922.321855 | 165651.256454 | False |
| KXNBASTOCK-26DEC25DENGSW-DENDJONES5-4 | 3 | -0.958836 | -1.525089 | 0 | 0.5 | 188519.996945 | 187249.374548 | False |
| KXNBABLKPROT-26DEC25PHILAL-PHIABONA30-1 | 3 | -0.958821 | -1.525014 | 0 | 0.5 | 168720.263466 | 167449.582035 | False |
| KXNBABLK-26DEC25PHILAL-PHIABONA30-1 | 3 | -0.95882 | -1.525011 | 0 | 0.5 | 168720.276285 | 167449.592495 | False |
| KXNBABLK-26DEC25PHILAL-PHIABONA30-2 | 3 | -0.95882 | -1.525011 | 0 | 0.5 | 168720.276885 | 167449.593167 | False |
| KXNBABLK-26DEC25PHILAL-PHITMAXEY0-2 | 3 | -0.95882 | -2.043513 | 0 | 0.67 | 168720.280307 | 167449.595919 | False |
| KXNFLPASSYDSPRECISE-26DEC25BUFDEN-DENBNIX10-460 | 3 | 0.958715 | 0.015246 | 0.505 | 0.5 | 166921.973715 | 165650.971217 | False |
| KXNFLPASSYDSPRECISE-26DEC25BUFDEN-DENBNIX10-461 | 3 | 0.958715 | 0.015246 | 0.505 | 0.5 | 166921.974412 | 165650.97177 | False |
| KXNFLPASSYDSPRECISE-26DEC25BUFDEN-DENBNIX10-462 | 3 | 0.958715 | 0.015246 | 0.505 | 0.5 | 166921.975304 | 165650.972275 | False |
_Three-point correlations are displayed only to expose data-quality questions; they are not reliable trading evidence. Require at least 10 points and out-of-sample validation before strategy use._

### Aligned trade correlations

| Analysis | n | Pearson r | Alignment |
|---|---|---|---|
| Predicted EV vs realized PnL/contract | 0 | — | signal_id |
_Correlations are descriptive, not causal; n<3 or zero variance yields no coefficient._

## Weather-market watchlist

| Ticker | Title | Mid $ | Last $ | Seconds to close |
|---|---|---|---|---|
| MOCK-WEATHER-HIGH | SYNTHETIC weather threshold example | 0.4200 | 0.4200 | 44627.214 |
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
10. Are 9-of-10 player form screens persistent after multiple-testing correction?
11. Do actual Kalshi fees and spread at fills match the assumed EV formula?
12. What settled sample size is needed before ROI rankings are distinguishable from luck?
13. Only 0 realized historical trade row(s) are available; should data collection take priority over threshold tuning?

## Errors and Flagged for Review

_No rows._

- Live verification requires the Actions artifact/result; sandbox network restrictions are not evidence that Kalshi itself failed.
- A single snapshot is not a 24/7 tracker and does not establish news causation.
- Market category/league labels are heuristics until checked against official series metadata.
- Historical synthetic rows, if present, are flagged and never used as verified performance.
- See the sibling `RESEARCH_LIMITATIONS` artifact and GitHub Issue #86 for manual review and integration handoff.

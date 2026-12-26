# TRADE ANALYSIS & STRATEGY RESEARCH — session sh-c1e62bc3

_Generated 2026-12-26T21:21:27.965941+00:00 UTC by `sh_c1e62bc3/run_cycle__shc1e62bc3.py` (GitHub claim #118). Canonical system: `savehumanity/`. This cycle only READS the canonical DB; it places no orders._

> **Kalshi DEMO only.** Real-money trading is hard-disabled canonically. Read-only auth probe: `{"ran": false, "reason": "KALSHI_KEY_ID/KALSHI_PRIVATE_KEY not in environment (sandbox cannot list repo secrets; Actions provides them). Read-only check must run in GitHub Actions first."}`

## 1. Every candidate decision, with reasoning (accepted AND rejected)

| # | Strategy | Ticker | Side | Model p | Price | Gates | Decision | Reasoning (truncated) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | SH-STRAT-001-fullgame-dual-e | KXNRA-SEED-AUREMP-AUR | yes | 0.573 | $0.58 | 7/10 | REJECT | 7/10 gates (70%); complete; hard_ok=False; failed: PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$-0.024/contract; tier=None EV=$-0.0236 <= 0 after fees; no stake; kelly |
| 2 | SH-STRAT-002-player-prop-edg | KXNRA-SEEDP001-PROP | yes | 0.197 | $0.51 | 6/10 | REJECT | 6/10 gates (60%); complete; hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.331/contract; tier=None EV=$-0.3306 <= 0 after fees; no s |
| 3 | SH-STRAT-002-player-prop-edg | KXNRA-SEEDP002-PROP | yes | 0.631 | $0.51 | 7/10 | REJECT | 7/10 gates (70%); complete; hard_ok=False; failed: PROVENANCE, LIQUIDITY, RISK_LIMITS; EV=$0.104/contract; tier=Low Low tier: disagreement=0.1082 EV=$0.1036/con |
| 4 | SH-STRAT-002-player-prop-edg | KXNRA-SEEDP025-PROP | yes | 0.001 | $0.51 | 6/10 | REJECT | 6/10 gates (60%); complete; hard_ok=False; failed: PROVENANCE, EDGE_EV, LIQUIDITY, RISK_LIMITS; EV=$-0.526/contract; tier=None EV=$-0.5263 <= 0 after fees; no s |
| 5 | SH-STRAT-002-player-prop-edg | KXNRA-SEEDP026-PROP | yes | 0.775 | $0.51 | 7/10 | REJECT | 7/10 gates (70%); complete; hard_ok=False; failed: PROVENANCE, LIQUIDITY, RISK_LIMITS; EV=$0.247/contract; tier=Low Low tier: disagreement=0.1082 EV=$0.2473/con |
| 6 | SH-STRAT-001-fullgame-dual-e | KXNFL-SEED-MTNSUM-MTN | yes | 0.552 | $0.61 | 5/10 | REJECT | 5/10 gates (50%); complete; hard_ok=False; failed: FRESHNESS, PROVENANCE, EDGE_EV, AGREEMENT, RISK_LIMITS; EV=$-0.075/contract; tier=None EV=$-0.0747 <= 0 after |
| 7 | SH-STRAT-001-fullgame-dual-e | KXNRA-SEED-HARLAK-HAR | yes | 0.538 | $0.47 | 6/10 | REJECT | 6/10 gates (60%); complete; hard_ok=False; failed: FRESHNESS, PROVENANCE, AGREEMENT, RISK_LIMITS; EV=$0.051/contract; tier=Low Low tier: disagreement=0.1633 EV= |
| 8 | SH-STRAT-001-fullgame-dual-e | KXNCAAM-SEED-GLKPA | yes | 0.679 | $0.66 | 6/10 | REJECT | 6/10 gates (60%); complete; hard_ok=False; failed: FRESHNESS, PROVENANCE, EDGE_EV, RISK_LIMITS; EV=$0.004/contract; tier=Low Low tier: disagreement=0.0779 EV=$0 |


Candidates: 8 · settled with knowable outcome: 0 · accepted ROI: None · rejected would-have ROI: None

> ⚠️ **No settled candidates in this DB** — ablation is structurally ready but statistically empty. ROI rankings below therefore show INSUFFICIENT_N rather than fabricated numbers. Settlement requires verified official finals joined to placed demo trades (Actions live cycle).

## 2. Gate ablation — which of the 10 gates earn their place?

| Gate | Pass n | Pass ROI | Fail n | Fail ROI | Value/contract | z | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AGREEMENT | 0 | None | 0 | None | None | None | INSUFFICIENT_N |
| CONCENTRATION | 0 | None | 0 | None | None | None | INSUFFICIENT_N |
| EDGE_EV | 0 | None | 0 | None | None | None | INSUFFICIENT_N |
| FRESHNESS | 0 | None | 0 | None | None | None | INSUFFICIENT_N |
| INJURY_RISK | 0 | None | 0 | None | None | None | INSUFFICIENT_N |
| LIQUIDITY | 0 | None | 0 | None | None | None | INSUFFICIENT_N |
| LUCK_BAND | 0 | None | 0 | None | None | None | INSUFFICIENT_N |
| PROVENANCE | 0 | None | 0 | None | None | None | INSUFFICIENT_N |
| RISK_LIMITS | 0 | None | 0 | None | None | None | INSUFFICIENT_N |
| SAMPLE_MC | 0 | None | 0 | None | None | None | INSUFFICIENT_N |


Flags: none. Tuning: settled n = 0 < 30: threshold tuning PROHIBITED (overfitting guard).

corr(disagreement, |error|) = None · corr(EV, outcome) = None

## 3. Rankings — best-performing trades & event types

| Group | Settled n | Win rate | ROI | Verdict |
| --- | --- | --- | --- | --- |
| accepted (all) | 0 | None | None | INSUFFICIENT_N |
| rejected would-have (all) | 0 | None | None | control group |


_Per-event-type ranking activates automatically once settled trades carry category/league labels with n≥30 per cell; cells below that are not ranked._

## 4. Injury-flow impact (pre-game status + in-game exit hazard)

| Game | Src | Win p healthy→injured | Swing (pp) | With exit hazard (pp) | Points cost mean [P10,P90] | Top cost player |
| --- | --- | --- | --- | --- | --- | --- |
| SEED-NBA-20261223-AUR-BAY | SEED | 0.569→0.531 | -3.8 | -3.88 | 1.107 [1.107,1.107] | Robin Sample 1 QUESTIONABLE |
| SEED-NBA-20261224-CAP-DES | SEED | 0.495→0.495 | 0.0 | 0.05 | 0.0 [0.0,0.0] | — |
| SEED-NBA-20261226-AUR-EMP | SEED | 0.561→0.646 | 8.43 | 8.35 | -2.448 [-2.448,-2.448] | Robin Sample 1 QUESTIONABLE |
| SEED-NBA-20261227-HAR-LAK | SEED | 0.794→0.794 | 0.0 | -0.08 | 0.0 [0.0,0.0] | — |
| SEED-NCAA-20261228-GLK-PAC | SEED | 0.735→0.735 | 0.0 | -0.18 | 0.0 [0.0,0.0] | — |


- **SEED-NBA-20261223-AUR-BAY** P(home leads after period q) healthy [0.5242, 0.5403, 0.557, 0.5693] vs injured [0.507, 0.5165, 0.5242, 0.5312]; pre-game points cost home 1.107 / away 0.0; hazard cost {'p10': 1.107, 'p50': 1.107, 'p90': 1.107, 'mean': 1.082, 'sd': 1.026}; MC SE 0.0079; exit-risk players: home Robin Sample 1, away Sam Placeholder 7.

- **SEED-NBA-20261224-CAP-DES** P(home leads after period q) healthy [0.4885, 0.4988, 0.4985, 0.495] vs injured [0.4885, 0.4988, 0.4985, 0.495]; pre-game points cost home 0.0 / away 0.0; hazard cost {'p10': 0.0, 'p50': 0.0, 'p90': 0.0, 'mean': -0.024, 'sd': 0.99}; MC SE 0.0079; exit-risk players: home Drew Example 13, away Jamie Synthetic 19.

- **SEED-NBA-20261226-AUR-EMP** P(home leads after period q) healthy [0.5215, 0.5363, 0.5523, 0.5615] vs injured [0.5635, 0.5915, 0.616, 0.6458]; pre-game points cost home 1.107 / away 3.555; hazard cost {'p10': -2.448, 'p50': -2.448, 'p90': -2.448, 'mean': -2.449, 'sd': 0.961}; MC SE 0.0076; exit-risk players: home Robin Sample 1, away Casey Armchair 26.

- **SEED-NBA-20261227-HAR-LAK** P(home leads after period q) healthy [0.6478, 0.7115, 0.7515, 0.7945] vs injured [0.6478, 0.7115, 0.7515, 0.7945]; pre-game points cost home 0.0 / away 0.0; hazard cost {'p10': 0.0, 'p50': 0.0, 'p90': 0.0, 'mean': 0.015, 'sd': 0.991}; MC SE 0.0064; exit-risk players: home Jordan Armchair 31, away Alex Demo 37.

- **SEED-NCAA-20261228-GLK-PAC** P(home leads after period q) healthy [0.6667, 0.735] vs injured [0.6667, 0.735]; pre-game points cost home 0.0 / away 0.0; hazard cost {'p10': 0.0, 'p50': 0.0, 'p90': 0.0, 'mean': 0.022, 'sd': 0.583}; MC SE 0.007; exit-risk players: home Riley Mock 49, away Morgan Synthetic 55.

## 5. Questions whose answers most increase performance

1. Only 0 settled candidates: which data collection (live slate lines, closing prices) most quickly reaches n>=30 settled, stratified across sports/event types?
2. Does the in-game exit hazard (Section 4) widen the swing distribution enough that Gate G7 should price QUESTIONABLE stars at their hazard-adjusted win prob rather than the pre-game prob? Test: paired-sim swing P90 vs the G7 injury-risk threshold on settled games.
3. Time-price: conditional on seconds-to-close, does price converge to the injury-adjusted model prob, or does the market under-react to late injury news? Test: bin |price − model| by injury-revision recency in price_ticks.

## 6. Limitations for manual review

- Seed DB ⇒ synthetic provenance: every ROI cell is empty by design; nothing here is a performance claim. Live numbers require the Actions cycle with demo secrets.
- Auth probe: {'ran': False, 'reason': 'KALSHI_KEY_ID/KALSHI_PRIVATE_KEY not in environment (sandbox cannot list repo secrets; Actions provides them). Read-only check must run in GitHub Actions first.'}
- Replacement efficiency (0.85), exit hazard as a flat per-period probability, and per-period normal margins are documented assumptions to calibrate OOS.
- NCAA MBB modeled in 2 half-periods; quarter detail collapses accordingly.

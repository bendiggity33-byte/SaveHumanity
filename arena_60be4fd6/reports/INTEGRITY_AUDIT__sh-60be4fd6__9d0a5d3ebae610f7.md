# READ-ONLY EXECUTION & RESEARCH INTEGRITY AUDIT

**Session:** `arena/60be4fd6-savehumanity`
**Generated:** 2026-12-28T00:40:00Z
**Audit schema:** `sh-60be4fd6-integrity-v1`

> **READ ONLY / FLAGGED FOR REVIEW.** The audit function placed no orders and made no API calls. It did not change the source database. A separate unsigned connectivity probe is logged in the session limitations. A local `resting` record is not proof of a fill, and this report is not a live portfolio statement.

## Source and scope

| Property | Value |
|---|---|
| Source path | data/savehumanity.db |
| Source SHA-256 | bc3412df77acd961e7a7930c3b9e5354100b7900c51bac6ef37b05602367c9fc |
| SQLite query_only | True |
| Games / markets | 30 / 26227 |
| Signals / gate rows | 193 / 1930 |
| Trades / open order records | 10 / 8 |
| Realized non-synthetic trades | 2 |

## Verdict and check matrix

**FLAGGED FOR REVIEW — not a clean verification.** High-severity items require exchange, official-source, or owner review. Clean checks are retained so the audit is reproducible.

| Check | Severity | Status | Count | Impact |
|---|---|---|---|---|
| DUPLICATE_EXCHANGE_ORDER_ID | high | pass | 0 | Duplicate exchange IDs can indicate a duplicated order or incorrect reconciliation. |
| GATE_DECISION_CONSISTENCY | high | pass | 0 | A BET may bypass the 75% rule or a hard gate; a REJECT may hide an executable signal. |
| GATE_STRUCTURE | high | pass | 0 | A passing percentage is meaningless if gates are missing, duplicated, or from an unknown profile. |
| OPEN_ORDER_CLOSE_PASSED | high | pass | 0 | The stored order may be expired, filled, cancelled, or stale; local status alone is insufficient. |
| OPEN_ORDER_FINAL_UNVERIFIED | high | pass | 0 | Settlement must wait for verified official finals; exiting from an unverified result would be unsafe. |
| OPEN_ORDER_PAST_EVENT | high | flagged_for_review | 7 | A past event with a future close_time is inconsistent and needs exchange/schedule review before any further action. |
| OPEN_ORDER_UNCONFIRMED_FILL | high | flagged_for_review | 8 | Resting/accepted/pending records can overstate positions and exposure; they are not necessarily filled contracts. |
| PREREGISTRATION_FIRST_FREEZE | high | pass | 0 | A traded strategy lacks proof that its signal, thresholds, universe, and settlement rule were frozen first. |
| PREREGISTRATION_HASH_MISMATCH | high | pass | 0 | The frozen strategy specification cannot be proven unchanged. |
| SETTLED_PNL_MISMATCH | high | pass | 0 | Realized ROI and rankings are mathematically inconsistent. |
| SETTLED_PNL_MISSING | high | pass | 0 | Settled rows with no PnL disappear from realized-performance aggregates. |
| SETTLED_WITHOUT_EXCHANGE_ORDER_ID | high | pass | 0 | A settled live-demo row without an exchange order ID can represent a fictitious or unreconciled position. |
| SETTLED_WITHOUT_VERIFIED_FINAL | high | pass | 0 | Settlement PnL would be based on an unverified or guessed outcome. |
| SIMULATION_ARITHMETIC | high | pass | 0 | The headline confidence signal is invalid if disagreement is not the absolute estimator difference. |
| SIMULATION_COVERAGE | high | flagged_for_review | 89 | 12 BET signal(s) and 10 traded signal(s) lack direct simulation evidence. |
| STALE_MARKET_SNAPSHOT | high | flagged_for_review | 1 | The database is not a live market feed; current prices and exits cannot be inferred from it. |
| TRADE_SIGNAL_MISMATCH | high | pass | 0 | Ticker, strategy, units, or BET provenance mismatch can invalidate the audit trail. |
| V2_STAKING_VIOLATION | high | pass | 0 | Current strategies must use only 0, 0.25, 0.5, or 1 units and never exceed one unit. |
| CLOSED_PNL_MISSING | medium | pass | 0 | Closed positions disappear from realized-performance totals. |
| LEGACY_STAKE_MIXED_IN_REPORTS | medium | flagged_for_review | 18 | Historical 2/4/5-unit rows can make the current 1-unit policy look inconsistent or inflate aggregate exposure. |
| OPEN_ORDER_CLOSE_MISSING | medium | pass | 0 | Expiry and stale-order analysis cannot be performed reliably. |
| PREREGISTRATION_ROW_TIMESTAMP | medium | flagged_for_review | 1 | The visible frozen_at timestamp is not reliable proof of pre-bet freezing because identical rows are overwritten. |
| SIGNAL_RUN_ATTRIBUTION | medium | flagged_for_review | 58 | Repeated rows cannot be reliably attributed to pipeline runs, so deduplication and out-of-sample analysis are ambiguous. |
| TRADED_TICK_COVERAGE | medium | flagged_for_review | 1 | Raw or dead-book rows can masquerade as time-price evidence; usable observations require a two-sided book, timestamp, and seconds-to-close. |
| SMALL_SAMPLE_NO_STRATEGY_CLAIM | info | review | 1 | A handful of closed trades is not evidence of a profitable or reliable strategy. |

## Priority findings and recommended actions

| Code | Severity | Count | Recommended action |
|---|---|---|---|
| OPEN_ORDER_PAST_EVENT | high | 7 | Verify event date, close_time, order status, and official final through read-only sources; do not auto-settle from this audit. |
| OPEN_ORDER_UNCONFIRMED_FILL | high | 8 | Reconcile read-only Kalshi DEMO orders and positions; separate requested notional from confirmed filled exposure. |
| SIMULATION_COVERAGE | high | 89 | Persist estimator A/B, disagreement, blend, and simulation metadata for every emitted signal before the next v2 bet. |
| STALE_MARKET_SNAPSHOT | high | 1 | Run the read-only Actions collector and verify freshness before any new demo decision. |
| LEGACY_STAKE_MIXED_IN_REPORTS | medium | 18 | Segment legacy v1 history from current v2 rankings and label it explicitly; do not alter frozen history. |
| PREREGISTRATION_ROW_TIMESTAMP | medium | 1 | Preserve first_frozen_at separately and use the earliest ledger event for audit; retain the current row only as latest-run metadata. |
| SIGNAL_RUN_ATTRIBUTION | medium | 58 | Add an immutable run_id to future signals/simulations and deduplicate reports by run and business key without deleting history. |
| TRADED_TICK_COVERAGE | medium | 1 | Collect a two-sided tick series and retain timestamps in seconds-to-close before drawing time-price conclusions. |

## Execution evidence — every stored trade

`resting` and other unconfirmed open statuses are shown as **unconfirmed fill evidence**, not as confirmed positions. Entry and exit reasoning is copied from the stored audit trail without editing it.

| # | Ticker | Local status | Fill evidence | Event date | Close time | Contracts | Entry $ | Units | PnL $ | Audit flags | Entry reasoning | Exit reasoning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | closed | not_applicable_realized | 2026-12-25 | 2026-12-27T22:00:00Z | 125 | 0.02 | 0.25 | -1.25 | none | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.239/contract at ask $0.02; tier=Low Low tier: disagreement=0.5215 EV=$0.2394/contract edge_pct=12.037 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.246; kelly=0.246; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 162878s | HARD_STOP: held-side price <= 50% of entry (entry=$0.02 now=$0.01 adverse=$0.01 gain=$-0.01 EV_now=$0.250) [exit_coid=sh-8c1364ac6a9f33001ae618e5] |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | closed | not_applicable_realized | 2026-12-25 | 2026-12-28T01:00:00Z | 6 | 0.39 | 0.25 | 0.66 | none | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.39; tier=Low Low tier: disagreement=0.2101 EV=$0.0784/contract edge_pct=0.244 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.156; kelly=0.156; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 173678s | THESIS_INVALIDATED: model EV at current price is negative; simulation no longer supports the position (entry=$0.39 now=$0.50 adverse=$-0.11 gain=$0.11 EV_now=$-0.032) [exit_coid=sh-fc11038f9d4eb4f23c7768b1] |
| 3 | KXNBAGAME-26DEC26PHXDAL-PHX | resting | unconfirmed_open_status | 2026-12-26 | 2026-12-29T01:00:00Z | 6 | 0.36 | 0.25 | — | UNCONFIRMED_FILL, PAST_EVENT_OPEN_ORDER | gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.089/contract at ask $0.36; tier=Low Low tier: disagreement=0.2308 EV=$0.0893/contract edge_pct=0.293 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.165; kelly=0.165; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 260078s | — |
| 4 | KXNBAGAME-26DEC26MEMLAC-LAC | resting | unconfirmed_open_status | 2026-12-26 | 2026-12-29T03:30:00Z | 10 | 0.25 | 0.25 | — | UNCONFIRMED_FILL, PAST_EVENT_OPEN_ORDER | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.138/contract at ask $0.25; tier=Low Low tier: disagreement=0.3626 EV=$0.1382/contract edge_pct=0.605 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.202; kelly=0.202; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 269078s | — |
| 5 | KXNBAGAME-26DEC26CHAATL-CHA | resting | unconfirmed_open_status | 2026-12-26 | 2026-12-28T20:30:00Z | 6 | 0.37 | 0.25 | — | UNCONFIRMED_FILL, PAST_EVENT_OPEN_ORDER | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.057/contract at ask $0.37; tier=Low Low tier: disagreement=0.1671 EV=$0.0572/contract edge_pct=0.199 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.117; kelly=0.117; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 243878s | — |
| 6 | KXNBAGAME-26DEC27PHILAC-LAC | resting | unconfirmed_open_status | 2026-12-27 | 2026-12-30T02:00:00Z | 8 | 0.29 | 0.25 | — | UNCONFIRMED_FILL, PAST_EVENT_OPEN_ORDER | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.29; tier=Low Low tier: disagreement=0.2641 EV=$0.0776/contract edge_pct=0.317 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.130; kelly=0.130; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 350078s | — |
| 7 | KXNBAGAME-26DEC27CHAMIA-CHA | resting | unconfirmed_open_status | 2026-12-27 | 2026-12-29T23:00:00Z | 7 | 0.35 | 0.25 | — | UNCONFIRMED_FILL, PAST_EVENT_OPEN_ORDER | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.063/contract at ask $0.35; tier=Low Low tier: disagreement=0.1981 EV=$0.0631/contract edge_pct=0.226 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.122; kelly=0.122; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 339278s | — |
| 8 | KXNBAGAME-26DEC27MILORL-MIL | resting | unconfirmed_open_status | 2026-12-27 | 2026-12-29T23:00:00Z | 9 | 0.27 | 0.25 | — | UNCONFIRMED_FILL, PAST_EVENT_OPEN_ORDER | gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.046/contract at ask $0.27; tier=Low Low tier: disagreement=0.1805 EV=$0.0465/contract edge_pct=0.223 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.083; kelly=0.083; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 339278s | — |
| 9 | KXNBAGAME-26DEC27OKCHOU-OKC | resting | unconfirmed_open_status | 2026-12-27 | 2026-12-29T20:30:00Z | 8 | 0.29 | 0.25 | — | UNCONFIRMED_FILL, PAST_EVENT_OPEN_ORDER | gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.120/contract at ask $0.29; tier=Low Low tier: disagreement=0.2883 EV=$0.1197/contract edge_pct=0.463 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.189; kelly=0.189; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 330278s | — |
| 10 | KXNBAGAME-26DEC28CLEBOS-CLE | resting | unconfirmed_open_status | 2026-12-28 | 2026-12-31T01:00:00Z | 11 | 0.21 | 0.25 | — | UNCONFIRMED_FILL | gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.102/contract at ask $0.21; tier=Low Low tier: disagreement=0.2672 EV=$0.1020/contract edge_pct=0.541 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.144; kelly=0.144; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 432878s | — |

### Recorded but unconfirmed notional

The local open-order records contain **$18.71** of requested notional across 8 unconfirmed record(s). This is not confirmed exchange exposure and must not be treated as filled PnL or risk without reconciliation.


## Gate, staking, and pre-registration audit

| Metric | Value |
|---|---|
| BET signals | 12 |
| Signals with incomplete gate structure | 0 |
| Decision/gate inconsistencies | 0 |
| v2 staking violations | 0 |
| Legacy integer-stake signals to segment | 18 |
| Pre-registration hash mismatches | 0 |
| Pre-registration row timestamp findings | 1 |
| Pre-bet freeze evidence findings | 0 |

The current visible `preregistrations.frozen_at` can be overwritten by later identical runs. The audit therefore checks the earliest surviving `preregistration` ledger event separately; a row timestamp after a trade is a review finding, not automatically proof of a freeze-after-bet violation.


## Suggestions and changes for owner review

These are **proposed, not applied** changes. Requested scopes are handed to the designated owners; this isolated session did not edit canonical pipeline, registry, dashboard, or shared report files.

| ID | Priority | Status | Proposed change | Requested owner scope | Validation required |
|---|---|---|---|---|---|
| SH60-P0-RECONCILE | P0 | proposed_not_applied | Reconcile local open records against read-only Kalshi DEMO orders and positions; separate unfilled requested notional from confirmed filled exposure. | canonical exits/order-status reconciliation owner | Fake-client fill/cancel/expire cases plus a read-only live reconciliation; no automatic status rewrite from this audit. |
| SH60-P0-SIM-RUN | P0 | proposed_not_applied | Persist estimator A/B, disagreement, blend, simulation metadata, and an immutable run_id for every emitted signal. | canonical market-slate simulation and signal persistence owner | Every BET and traded signal has a same-game simulation row and run_id; duplicate evaluations remain distinguishable. |
| SH60-P1-FREEZE | P1 | proposed_not_applied | Preserve first_frozen_at separately from latest-run metadata instead of overwriting the visible timestamp on identical specs. | canonical pre-registration/ledger owner | Repeated identical freeze calls preserve first timestamp; changed specs require a new strategy version. |
| SH60-P1-REPORT | P1 | proposed_not_applied | Segment legacy integer-stake history from current v2 rankings and label early exits separately from settlements. | designated report/dashboard integration agent | Legacy rows are labelled and excluded from current-policy aggregates; small samples carry explicit warnings. |
| SH60-P1-FRESH | P1 | proposed_not_applied | Refresh stale market/tick snapshots through the scheduled read-only collector before any new demo decision. | canonical collection workflow owner | Freshness and provenance gates pass; no order is placed by the collector itself. |
| SH60-P2-PNL | P2 | proposed_not_applied | Add explicit fee and exit-fill fields so gross and net ROI, correlations, and out-of-sample performance can be evaluated honestly. | canonical trade ledger/report owner | Fee-aware PnL reconciles to fills and settlement; insufficient samples never produce a profitability claim. |

## Simulation and evaluation coverage

| Metric | Value |
|---|---|
| Signals without a game simulation row | 89 |
| BET signals without simulation evidence | 12 |
| Traded signals without simulation evidence | 10 |
| Repeated signal business-key groups | 58 |
| Signals table has run_id | False |

Repeated evaluations are retained as history. They are **not** automatically duplicate orders; the missing run identifier is the actual ambiguity. Simulation coverage is especially important for the traded market-slate strategy because its signal-strength report must show estimator disagreement rather than only a blended probability.

### Repeated evaluation groups (first 25)

| Game | Ticker | Strategy | Side | Evaluations | Signal IDs | First | Last |
|---|---|---|---|---|---|---|---|
| SEED-NCAA-20261228-GLK-PAC | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator-v2 | yes | 7 | 56, 64, 72, 80, 133, 185, 193 | 2026-12-25T23:07:52.858522Z | 2026-12-26T21:21:12.940811Z |
| SEED-NFL-20261227-MTN-SUM | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator-v2 | yes | 7 | 54, 62, 70, 78, 131, 183, 191 | 2026-12-25T23:07:52.614297Z | 2026-12-26T21:21:12.451452Z |
| SEED-NBA-20261226-AUR-EMP | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator-v2 | yes | 7 | 49, 57, 65, 73, 126, 178, 186 | 2026-12-25T23:07:52.591060Z | 2026-12-26T21:21:12.393610Z |
| SEED-NBA-20261227-HAR-LAK | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator-v2 | yes | 7 | 55, 63, 71, 79, 132, 184, 192 | 2026-12-25T23:07:52.735047Z | 2026-12-26T21:21:12.697084Z |
| SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z-v2 | yes | 7 | 50, 58, 66, 74, 127, 179, 187 | 2026-12-25T23:07:52.592693Z | 2026-12-26T21:21:12.396513Z |
| SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z-v2 | yes | 7 | 51, 59, 67, 75, 128, 180, 188 | 2026-12-25T23:07:52.594616Z | 2026-12-26T21:21:12.399431Z |
| SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z-v2 | yes | 7 | 52, 60, 68, 76, 129, 181, 189 | 2026-12-25T23:07:52.596223Z | 2026-12-26T21:21:12.402618Z |
| SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | yes | 7 | 53, 61, 69, 77, 130, 182, 190 | 2026-12-25T23:07:52.598059Z | 2026-12-26T21:21:12.405169Z |
| SEED-NCAA-20261228-GLK-PAC | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator | yes | 6 | 8, 16, 24, 32, 40, 48 | 2026-12-25T21:11:19.336373Z | 2026-12-25T21:41:31.942057Z |
| SEED-NFL-20261227-MTN-SUM | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator | yes | 6 | 6, 14, 22, 30, 38, 46 | 2026-12-25T21:11:18.850949Z | 2026-12-25T21:41:31.481253Z |
| SEED-NBA-20261226-AUR-EMP | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator | yes | 6 | 1, 9, 17, 25, 33, 41 | 2026-12-25T21:11:18.810804Z | 2026-12-25T21:41:31.443529Z |
| SEED-NBA-20261227-HAR-LAK | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator | yes | 6 | 7, 15, 23, 31, 39, 47 | 2026-12-25T21:11:19.119096Z | 2026-12-25T21:41:31.711527Z |
| SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z | yes | 6 | 2, 10, 18, 26, 34, 42 | 2026-12-25T21:11:18.813966Z | 2026-12-25T21:41:31.446092Z |
| SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | yes | 6 | 3, 11, 19, 27, 35, 43 | 2026-12-25T21:11:18.816600Z | 2026-12-25T21:41:31.448188Z |
| SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z | yes | 6 | 4, 12, 20, 28, 36, 44 | 2026-12-25T21:11:18.818870Z | 2026-12-25T21:41:31.450670Z |
| SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | yes | 6 | 5, 13, 21, 29, 37, 45 | 2026-12-25T21:11:18.821441Z | 2026-12-25T21:41:31.452697Z |
| MK-KXNBAGAME-26DEC26CHAATL | KXNBAGAME-26DEC26CHAATL-ATL | SH-STRAT-005-market-slate-neutral-fullgame-v1 | yes | 2 | 89, 139 | 2026-12-26T00:45:21.637865Z | 2026-12-26T08:07:56.360408Z |
| MK-KXNBAGAME-26DEC26CHAATL | KXNBAGAME-26DEC26CHAATL-CHA | SH-STRAT-005-market-slate-neutral-fullgame-v1 | yes | 2 | 88, 138 | 2026-12-26T00:45:21.613326Z | 2026-12-26T08:07:56.351827Z |
| MK-KXNBAGAME-26DEC26DETCHI | KXNBAGAME-26DEC26DETCHI-CHI | SH-STRAT-005-market-slate-neutral-fullgame-v1 | yes | 2 | 93, 143 | 2026-12-26T00:45:21.671060Z | 2026-12-26T08:07:56.550541Z |
| MK-KXNBAGAME-26DEC26DETCHI | KXNBAGAME-26DEC26DETCHI-DET | SH-STRAT-005-market-slate-neutral-fullgame-v1 | yes | 2 | 92, 142 | 2026-12-26T00:45:21.663043Z | 2026-12-26T08:07:56.541752Z |
| MK-KXNBAGAME-26DEC26MEMLAC | KXNBAGAME-26DEC26MEMLAC-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | yes | 2 | 87, 137 | 2026-12-26T00:45:21.590680Z | 2026-12-26T08:07:56.340739Z |
| MK-KXNBAGAME-26DEC26MEMLAC | KXNBAGAME-26DEC26MEMLAC-MEM | SH-STRAT-005-market-slate-neutral-fullgame-v1 | yes | 2 | 86, 136 | 2026-12-26T00:45:21.583120Z | 2026-12-26T08:07:56.331658Z |
| MK-KXNBAGAME-26DEC26PHXDAL | KXNBAGAME-26DEC26PHXDAL-DAL | SH-STRAT-005-market-slate-neutral-fullgame-v1 | yes | 2 | 85, 135 | 2026-12-26T00:45:21.574625Z | 2026-12-26T08:07:56.320248Z |
| MK-KXNBAGAME-26DEC26PHXDAL | KXNBAGAME-26DEC26PHXDAL-PHX | SH-STRAT-005-market-slate-neutral-fullgame-v1 | yes | 2 | 84, 134 | 2026-12-26T00:45:21.551374Z | 2026-12-26T08:07:56.310737Z |
| MK-KXNBAGAME-26DEC26TORORL | KXNBAGAME-26DEC26TORORL-ORL | SH-STRAT-005-market-slate-neutral-fullgame-v1 | yes | 2 | 91, 141 | 2026-12-26T00:45:21.654212Z | 2026-12-26T08:07:56.530212Z |


## Rankings — descriptive, not proof of profitability

> Descriptive only: fewer than five realized non-synthetic trades; do not infer a profitable strategy. Early exits are not settlement wins.

### Best realized non-synthetic trades

| Trade | Ticker | Category | Status | Outcome | Entry cost $ | Realized PnL $ | ROI on entry cost | Small sample? |
|---|---|---|---|---|---|---|---|---|
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | NBA | closed | — (early exit) | 2.34 | 0.66 | 28.21% | yes |
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | NBA | closed | — (early exit) | 2.50 | -1.25 | -50.00% | yes |

### Event-type ranking

| Event type | Realized | Settled | Wins | Exited | Win rate (settled) | PnL $ | ROI on entry cost | Reliable (n>=5)? |
|---|---|---|---|---|---|---|---|---|
| NBA | 2 | 0 | 0 | 2 | — | -0.59 | -12.19% | NO — small n |

Early exits have realized cash PnL but no settlement outcome; they are not counted as settlement wins. ROI uses entry cost and does not claim to be net of unknown fees.

### Signal-selection ranking (not profit ranking)

| Signal | Ticker | Strategy | Model p | Price $ | EV $/contract | Units | Gates | Simulation supported? |
|---|---|---|---|---|---|---|---|---|
| 81 | KXNBAGAME-26DEC25PHILAL-LAL | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.2607 | 0.02 | 0.2394 | 0.25 | 9/10 | NO |
| 87 | KXNBAGAME-26DEC26MEMLAC-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.4013 | 0.25 | 0.1382 | 0.25 | 9/10 | NO |
| 106 | KXNBAGAME-26DEC27OKCHOU-OKC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.4241 | 0.29 | 0.1197 | 0.25 | 8/10 | NO |
| 176 | KXNBAGAME-26DEC29LACIND-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.4476 | 0.32 | 0.1124 | 0.25 | 8/10 | NO |
| 110 | KXNBAGAME-26DEC28CLEBOS-CLE | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.3236 | 0.21 | 0.1020 | 0.25 | 9/10 | NO |
| 84 | KXNBAGAME-26DEC26PHXDAL-PHX | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.4654 | 0.36 | 0.0893 | 0.25 | 8/10 | NO |
| 82 | KXNBAGAME-26DEC25OKCMIN-OKC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.4850 | 0.39 | 0.0784 | 0.25 | 9/10 | NO |
| 101 | KXNBAGAME-26DEC27PHILAC-LAC | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.3821 | 0.29 | 0.0776 | 0.25 | 9/10 | NO |
| 103 | KXNBAGAME-26DEC27CHAMIA-CHA | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.4290 | 0.35 | 0.0631 | 0.25 | 9/10 | NO |
| 88 | KXNBAGAME-26DEC26CHAATL-CHA | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.4435 | 0.37 | 0.0572 | 0.25 | 9/10 | NO |
| 105 | KXNBAGAME-26DEC27MILORL-MIL | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.3302 | 0.27 | 0.0465 | 0.25 | 8/10 | NO |
| 140 | KXNBAGAME-26DEC26TORORL-TOR | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 0.4622 | 0.41 | 0.0353 | 0.25 | 10/10 | NO |

## Gate-failure rankings (learning diagnostics)

Failures identify data or strategy weaknesses to investigate; they are not a reason to weaken validation gates. Samples below 20 are flagged as unreliable.

| Strategy | Gate | Signals | Failed | BET blocked | Pass rate | Reliable (n>=20)? |
|---|---|---|---|---|---|---|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | RISK_LIMITS | 89 | 77 | 77 | 13.48% | yes |
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | EDGE_EV | 89 | 69 | 69 | 22.47% | yes |
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | LIQUIDITY | 89 | 50 | 46 | 43.82% | yes |
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | AGREEMENT | 89 | 37 | 26 | 58.43% | yes |
| SH-STRAT-001-fullgame-dual-estimator-v2 | PROVENANCE | 28 | 28 | 28 | 0.00% | yes |
| SH-STRAT-002-player-prop-edge-z-v2 | LIQUIDITY | 28 | 28 | 28 | 0.00% | yes |
| SH-STRAT-002-player-prop-edge-z-v2 | PROVENANCE | 28 | 28 | 28 | 0.00% | yes |
| SH-STRAT-001-fullgame-dual-estimator | PROVENANCE | 24 | 24 | 24 | 0.00% | yes |
| SH-STRAT-002-player-prop-edge-z | LIQUIDITY | 24 | 24 | 24 | 0.00% | yes |
| SH-STRAT-002-player-prop-edge-z | PROVENANCE | 24 | 24 | 24 | 0.00% | yes |
| SH-STRAT-001-fullgame-dual-estimator-v2 | RISK_LIMITS | 28 | 24 | 24 | 14.29% | yes |
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | EDGE_VS_MARKET | 89 | 22 | 22 | 75.28% | yes |
| SH-STRAT-001-fullgame-dual-estimator-v2 | EDGE_EV | 28 | 21 | 21 | 25.00% | yes |
| SH-STRAT-002-player-prop-edge-z-v2 | RISK_LIMITS | 28 | 20 | 20 | 28.57% | yes |
| SH-STRAT-001-fullgame-dual-estimator-v2 | FRESHNESS | 28 | 19 | 19 | 32.14% | yes |
| SH-STRAT-001-fullgame-dual-estimator | EDGE_EV | 24 | 18 | 18 | 25.00% | yes |
| SH-STRAT-001-fullgame-dual-estimator | RISK_LIMITS | 24 | 18 | 18 | 25.00% | yes |
| SH-STRAT-001-fullgame-dual-estimator-v2 | AGREEMENT | 28 | 14 | 14 | 50.00% | yes |
| SH-STRAT-002-player-prop-edge-z-v2 | EDGE_EV | 28 | 14 | 14 | 50.00% | yes |
| SH-STRAT-001-fullgame-dual-estimator | AGREEMENT | 24 | 12 | 12 | 50.00% | yes |

### Event-type signal-selection diagnostics

| Event type | Signals | Median gates | Mean EV $/contract | BET signals | Without simulation | Interpretation |
|---|---|---|---|---|---|---|
| NBA | 167 | 7 | -0.056661 | 12 | 89 | Selection diagnostics only; not realized ROI |
| NCAA Men's Basketball | 13 | 7 | 0.003730 | 0 | 0 | Selection diagnostics only; not realized ROI |
| NFL | 13 | 6 | -0.074667 | 0 | 0 | Selection diagnostics only; not realized ROI |

**Correlation status:** insufficient_sample (2 realized non-synthetic trade(s)). No cross-category correlation is claimed from this small, non-independent trade sample; fees and exit fills must be verified first.


## Freshness and time-price evidence coverage

| Metric | Value |
|---|---|
| Latest stored market retrieval | 2026-12-26T21:21:12.129580Z |
| Market age (hours) | 27.313 |
| Latest stored price tick | 2026-12-26T21:20:02.135200Z |
| Price tick age (hours) | 27.333 |
| Traded tickers with <2 usable time-price observations | 1 |

### Traded-ticker observation coverage

| Ticker | Raw rows | Two-sided rows | Usable time-price rows | Latest raw tick | Latest usable tick |
|---|---|---|---|---|---|
| KXNBAGAME-26DEC25PHILAL-LAL | 1 | 0 | 0 | 2026-12-26T01:15:21.678419Z | — |

A stale snapshot cannot support a current price, exit, or live performance claim. Time-price research requires usable two-sided observations with timestamps and seconds-to-close; pseudo/dead-book prices must be excluded from that analysis.


## Questions to answer to significantly improve performance

1. Can a read-only Kalshi DEMO orders/positions reconciliation confirm whether every resting record is unfilled, partially filled, filled, expired, or cancelled?
2. Why do some event dates and close_time values disagree, and which official schedule/exchange timestamp is authoritative?
3. Why are market-slate signals missing simulation rows, and what estimator A/B and disagreement evidence will be persisted before the next v2 entry?
4. What immutable run_id should be added so repeated evaluations can be deduplicated without deleting historical evidence?
5. Should requested notional on unfilled orders be excluded from exposure, with a separate requested-notional metric shown instead?
6. Can the scheduled read-only collector refresh the stale market and price snapshots before any new demo decision?
7. Will the pre-registration store preserve first_frozen_at instead of overwriting it on identical later runs?
8. Will reports segment frozen legacy integer-stake history from the current 1-unit strategy performance?
9. What out-of-sample sample size and confidence interval are required before calling any event type or strategy profitable?
10. Which fees are included in recorded PnL, and can gross and net ROI be reported separately after fee fields are added?
11. Which official sources can verify NFL, NCAA football, and NCAA men's/women's basketball inputs and finals for settlement?
12. How should forecast revisions, actual weather, and unexpected weather events be linked to price moves without inventing news causation?

## Limitations and Flagged for Review

- Offline audit only: exchange order/position state, official finals, live prices, fees, and news attribution are not independently verified here.
- A resting local status is treated as unconfirmed fill evidence, not as proof that a position exists or does not exist.
- Historical v1 strategies are checked for structural integrity and base hard gates; their frozen rules are not retrospectively rewritten.
- Repeated signal evaluations are review items, not automatically duplicate orders. No rows are deleted or auto-repaired.
- Realized rankings exclude identifiable synthetic fixtures and label early exits separately from settlement wins/losses.
- The audit function placed no orders and made no API calls. Any separate read-only connectivity probe is logged as a session artifact, not as account verification.

### Evidence links

- [Session claim and scope (GitHub Issue #209)](https://github.com/bendiggity33-byte/SaveHumanity/issues/209)
- [Canonical market-slate implementation](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/savehumanity/market_slate.py)
- [Canonical pipeline](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/savehumanity/pipeline.py)
- [Canonical report generator](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/savehumanity/reports.py)
- [Source database (repository artifact)](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/savehumanity.db)

---

Machine-readable evidence, including every finding item and every trade reason, is in the sibling JSON artifact.

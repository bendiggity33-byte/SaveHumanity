# 02 — The 10 validation gates (per event)

Decision rule: **trade iff (passes / applicable) ≥ GATE_PASS_FRACTION (default
0.75) AND hard gates G01+G10 pass AND ≥5 applicable gates.** `na` gates are
excluded from the fraction but their reason is logged. Configurable via env
`GATE_PASS_FRACTION` — changing it is a logged strategy change.

> Interpretation note (flagged for review): the brief says *"Allow up to 75%
> validation gates passed to place trade."* Implemented above as *at least*
> 75% must pass. If the intent was a different threshold, change the env var —
> the code, tests (`test_75pct_boundary`), and reports all read the same value.

| Gate | Name | Pass condition (measured value always logged) |
|---|---|---|
| G01 HARD | Freshness & provenance | Data age within limit (default 48h in refresh workflow) and sha256 provenance manifest present |
| G02 | EV after fees/spread | model_p(side) − market_p(side) − expected fee > 0 |
| G03 | Estimator agreement | disagreement ≤ 0.15 (configurable) |
| G04 | Uncertainty & sample | MC SE ≤ 0.03 and effective n ≥ 30 (sport-specific; NCAA-FB early season will often fail — intended) |
| G05 | Luck band | \|luck z\| < 2. Refuse to lean on a team outside the noise band (see caveat below) |
| G06 | Injuries | Official report checked (revision + retrieval times stamped) AND minutes/production adjustment applied in Estimator B |
| G07 | Liquidity | spread ≤ 0.06 and volume ≥ min (default 10 contracts/24h) |
| G08 | Rest & travel | Rest/B2B/3-in-4 from official schedule AND travel km from arena-coordinate table (haversine) both accounted |
| G09 | Market prior calibration | OOS log-loss weights exist and are applied; uncalibrated + \|model−market\|>0.25 blocks |
| G10 HARD | Risk/duplicate/demo | No duplicate client_order_id, demo host only, price ∈ [0.01,0.99], within exposure |

Caveats, honestly logged:
- G05 currently evaluates the **home** team's luck z (expected wins from its
  game-by-game probabilities vs actual wins). The stricter rule — evaluate the
  team the *trade side* leans on — is listed in docs/06 as a proposed refinement.
- G02's fee is an approximation (`0.07·P·(1−P)` per contract). Kalshi's exact
  fee schedule is per-series (maker/taker, multipliers) — verify against the
  series fee schedule before live demo sizing (docs/13).
- G09 is `na` until ≥1 settled OOS batch exists per event type. That is honest
  uncalibration, not a pass.
- Every gate result (status, value, reasoning sentence) is stored on the trade
  record and printed in the report — accepted and rejected alike.

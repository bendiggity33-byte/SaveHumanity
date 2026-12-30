# Trades↔positions correlation audit + coverage evidence

Session **arena/b682dfa8-savehumanity**, claim **#377** (complementary lane).
Coverage-registry build is owned by **#376** (arena/688f5eaf) — this file
supplies evidence to it and deliberately builds no registry.

Method: read-only (`sqlite mode=ro`) audit of tracked `data/savehumanity.db`
plus code inspection. **No order was placed, cancelled, or hedged by this
session.** Keys remain env/Actions-secrets only; real-money stays
hard-disabled. Reproduce with:

```
python3 scripts/audit_trades_positions_b682dfa8.py            # DB-only
python3 scripts/audit_trades_positions_b682dfa8.py --exchange-check   # + live DEMO positions (needs env secrets; read-only GET)
```

## Findings (27 trades, all NBA, 22 open)

| Check | Result |
|---|---|
| Orphan trades (missing signal or market row) | **0** |
| Duplicate `client_order_id` | **0** |
| Trades missing `kalshi_order_id` | **0** (exchange accepted every recorded trade) |
| Same-ticker YES+NO open | **0** |
| True hedge (both teams backed, same event) | **0** |
| **Trades not correlatable to a BET signal** | **7 ERROR** — trades 18, 20, 21, 22, 23, 24, 27, all `SH-9531E0EA-integrated-cycle-v1`, all linked to **REJECT** signals, 5 with flipped side |
| **Same-direction stacking (open)** | **2 WARN** — `KXNBAGAME-26DEC29MIADAL`: trades 12+19 (YES-MIA) + 18 (NO-DAL) = 1.00u on MIA; `…ORLIND`: trades 16+22 (YES-ORL) = 0.75u |
| BET signals with no trade | 4 INFO — signals 140/176/253/270; `limitations_log` shows exchange 403/409 order failures (safe direction: signal without position, already logged) |

So: every trade *does* have an exchange order behind it, but 7 trades do not
correlate to any BET decision — another agent's cycle placed them. They are
**not hedges** (all legs point the same way), so the risk is silent stacking
past per-signal intent, not offset locked exposure.

### Mechanism — three order paths, three different guards

| Path | Duplicate check before this session | Status |
|---|---|---|
| `pipeline.py` `_emit_signal` | `client_order_id` only (strategy+ticker+side) | **patched by #377** (below) |
| `market_slate.py:633-634` | client_order_id **OR** `_open_position_in_event` (any leg) | already correct — model to copy |
| `cycle__sh9531e0ea.py:476` | `client_order_id` only, and places its own sizing against other strategies' signal rows (including REJECTs) | **owner action required** (not edited here — other session's file) |

### Fix shipped (#377)

- NEW `savehumanity/position_guard_b682dfa8.py` — event-direction logic:
  YES-A ≡ NO-B equivalence for binary pair events; opposite-outcome exposure
  classified `HEDGE_OPPOSITE` (blocked); >2-ticker events block on any open
  position (conservative, same stance as market_slate); pure SELECTs.
- `pipeline.py` `_emit_signal` — one hunk OR-ing
  `event_direction_blocked()` into the existing `duplicate_open_order`
  computation, fail-closed on guard error. Mirrors the existing
  `execution_ready` fail-closed style.
- NEW `scripts/audit_trades_positions_b682dfa8.py` — operator auditor above.
- NEW `tests/test_position_guard_b682dfa8.py` — 12 tests incl. end-to-end
  wiring (second equivalent order never reaches the transport).

### Exchange-side correlation status

**Not run in this sandbox** — it has no Kalshi secrets by design, and they
must stay in GitHub Actions secrets. Local evidence (every trade carries a
`kalshi_order_id`) says exchange positions exist; proof requires one
read-only run where secrets live:

```
python3 scripts/audit_trades_positions_b682dfa8.py --exchange-check
```

(run in the canonical Actions cycle; the existing `reconcile-demo` workflow
already reconciles exchange↔DB orders the same way).

### Disposition of existing stacked positions — no action taken

Resting duplicates (trades 18, 19, 22) are same-direction and within the
1-unit event aggregate (MIA exactly 1.00u, ORL 0.75u). Per directive they
were **not hedged or cancelled** by this session. Recommendation to the
owner/integrator: either let the exit engine/settlement run its course, or
cancel the *resting remainder* legs manually via the demo runbook after
reviewing the exchange position list. The guard prevents recurrence on the
pipeline path; `cycle__sh9531e0ea.py` needs the same event check (and a
BET-only placement rule) from its owner.

## Coverage evidence for #376 (NHL/soccer/tennis/golf/MMA/cricket/boxing/rugby)

Tracked-DB market counts vs pipeline readiness (games/signals = 0 for all):

| Sport | Markets in DB | Evidence | Gap to tradable |
|---|---|---|---|
| NHL | **2,809** (KXNHLGAME only 30; rest props: GOAL/PTS/AST/…) | binary game markets fit existing estimator shape | no games feed, no ESPN mapping, no estimator params; geo-blocked category (probe needed) |
| Soccer | **1,648** (~30 series: totals/spreads/scores) | deep ingest | 3-way draw outcomes break the binary estimator — needs Poisson 3-outcome model; no games feed |
| Tennis | 120 (KXITF* only) | KXSIXKINGSMATCH unmapped (Other) | no ATP/WTA series evidence in demo DB; set-based model needed |
| Cricket | 56 (T20/ODI) | KXWODIMATCH unmapped (Other) | thin; runs/wickets margins ≠ points model |
| Golf | 1 (KXPGATOUR, Other) | outright field market ("Masters: Koepka wins") | field/softmax structure; no head-to-head estimator applies |
| Rugby | 2 (KXPREMMATCH, Other) | Premiership Rugby pair (Northampton v Harlequins) | near-zero demo depth so far |
| MMA / Boxing | **0 series found** | no KX* evidence in 725-series demo DB | cannot invent tickers; research-only until a demo series is proven |

Code gaps confirmed: `collectors.SPORT_MAP` and `estimators.MARGIN_SD /
PYTH_EXPONENT` cover only NBA/NFL/NCAAF/NCAAMB/NCAWB (unknown leagues
silently fall back to SD 12.0 — onboarding must add calibrated params and
prefer fail-closed over the default); `category_gates.GEO_BLOCKED_CATEGORIES`
lists NHL/Soccer/Tennis/Cricket as geo-restricted for *some* runner regions
(NBA executed from Actions, so status is region-dependent — probe per
category from Actions egress, never assume).

Proposed `config.py` categorization wave (title evidence in DB; #376 owns
applying it): `KXPGATOUR→Golf`, `KXPREMMATCH→Rugby`, `KXWODIMATCH→Cricket`,
`KXSIXKINGSMATCH→Tennis`.

Recommended onboarding order for #376: **NHL → Soccer → Tennis/Cricket →
Rugby/Golf → MMA/Boxing (evidence-gated)**, phased as: registry+auditor →
Tier-B ESPN ingest into `games`/`team_stats` → estimator calibration from
finals → paper signals + per-category geo probe → per-league order-path
enablement. Invariants at every phase: demo-host allowlist, provenance
gates, one correlating position per signal/event-direction (this guard),
**no hedging**.

## Verification

- `pytest tests/test_position_guard_b682dfa8.py` — 12 passed (incl. pipeline
  wiring: NO-DAL second order never reaches transport).
- Adjacent suites passed: test_order_safety_3615704a,
  test_defects_108_111__sh0b44cda2, test_canonical_safety_66858f31,
  test_pipeline, test_pipeline_seed, test_market_slate_signals__sh685652bf,
  test_demo_guard_b682dfa8, test_signing.
- Auditor on tracked DB reproduces the table above (exit 1: 7 ERROR,
  2 WARN, 1 INFO group); `--exchange-check` without secrets skips safely.
- `scripts/verify_no_secrets.py` — PASS (2,365 files).

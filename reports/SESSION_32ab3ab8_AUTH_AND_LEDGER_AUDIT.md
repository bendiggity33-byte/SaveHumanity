# Session 32ab3ab8 — Kalshi DEMO auth evidence + ledger / demo-execution audit

Branch: `arena/32ab3ab8-savehumanity` (base `30f116ca`, main)
Claim: issue #37 (comment posted at session start). Scope: read-only auth check,
ledger audit, flagged defects. No strategy, gate, or staking code was changed.
Shared outputs (`data/`, `file_registry.json`, `reports/` main index) were NOT modified.

## 1. Read-only Kalshi DEMO authentication check (run on this branch)

| Item | Value |
|---|---|
| Workflow | `.github/workflows/kalshi-auth-check.yml` ("kalshi-auth-check (READ-ONLY)") |
| Trigger | `workflow_dispatch` on `arena/32ab3ab8-savehumanity` |
| Run | [52009829639](https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52009829639) |
| Job conclusion | **success** (step "Read-only authentication check against Kalshi DEMO": success) |
| Orders placed | none (workflow only calls `exchange/status` + `portfolio/balance`) |
| Secrets | `KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY` present (repo secrets are readable by Actions, not by the sandbox) |
| Log text | **not retrievable** from the sandbox: the log blob host returned `EOF`. Pass/fail is taken from the step conclusion. |

Earlier evidence: the same workflow succeeded on `main` (schedule run 51910086667)
and on `arena/76c8e7e5…` and `arena/9d216590…` (workflow_dispatch). Those runs are
listed in the GitHub Actions tab.

Conclusion: demo credentials authenticate from GitHub Actions. Issue #37 /
#30 / #20 can be closed as "secrets set and read-only auth verified" with the run
links above.

## 2. Local sandbox connectivity (what this sandbox can and cannot reach)

| Host | Result from sandbox |
|---|---|
| api.github.com | reachable (200) |
| external-api.demo.kalshi.co | **blocked** (no response) |
| stats.nba.com | **blocked** |
| api.weather.gov | **blocked** |

The sandbox egress allow-list is GitHub, npm, and PyPI only. All market, stats,
and weather calls therefore run in GitHub Actions, not in this sandbox.

## 3. Test suite on this branch

`pytest tests/` → **1 failed**, rest passed.

- Failing test: `tests/h9c4e2a7b803__test_data_integrity.py::test_file_registry_parses_is_relative_and_current`
- Cause: `file_registry.json` is stale. New injury PDFs/JSON files were added to `data/injuries/…` after the registry was last rebuilt, so the registry no longer matches a fresh build.
- Not fixed here: issue #90 (`arena/cfe21722`) and #65 already claim the registry-integrity fix. Logged for that owner (see Flagged §6).

## 4. Ledger integrity (`data/LEDGER.jsonl`)

| Record type | Count |
|---|---|
| DATA_FETCH | 4,754 |
| PICK_PUBLISHED | 970 |
| EVALUATION | 970 |
| ORDER_ATTEMPT | 344 |
| AUTH_CHECK | 37 |
| FINDING | 34 |
| PICK_SETTLED | 7 |
| STRATEGY_PREREGISTERED | 4 |
| **Total** | **7,120** |

- Hash-chain links (`prev_hash` == previous record's `hash`): **0 breaks** across 7,120 records.
- Sequence numbers contiguous `0…7119`.
- I did **not** recompute each record's SHA-256 body hash in this session. The chain links are verified only.

### 4a. Demo order attempts (ORDER_ATTEMPT, 344 total)

| Status | Count | Meaning |
|---|---|---|
| DUPLICATE_PREVENTED | 224 | idempotency guard blocked a repeat `client_order_id` (working as designed) |
| DRY_RUN | 100 | `KALSHI_DEMO_LIVE` not set; nothing sent |
| FAILED_LOGGED | 13 | Kalshi rejected the order (see below) |
| SENT | 7 | accepted by Kalshi DEMO with an `order_id` |

Order tickers by series prefix (all attempts): KXNBAPTS 51, KXNBAGAME 47, KXNFLGAME 10, KXNCAAFGAME 5, KXNBAREB 4, KXNCAAMBGAME 2, KXNBAAST 1.

**Rejections seen (FAILED_LOGGED, real Kalshi error codes):**

| Error | Count (approx) | Interpretation |
|---|---|---|
| HTTP 400 `invalid_price` | 4 | price format/tick rejected (e.g. `0.5450`); see issue #23 |
| HTTP 403 "Trading is not currently allowed in Washington on markets in Sports, Elections, Politics, Culture, Tech and Science, and Mentions" | 9 | geo-restriction applied to the Actions runner's location; demo sports markets blocked from that region |

**SENT orders:** 7 orders on 2026-12-25 (KXNBAAST, KXNBAPTS). All show
`fill_count = 0.00` at placement, so they are resting, unfilled limit orders.
No fill or settlement records exist for them in the ledger.

### 4b. Settled picks (PICK_SETTLED, 7 total) — **integrity defect**

| pick_id (prefix) | event_label (from PICK_PUBLISHED) | Contracts | Price | Issue |
|---|---|---|---|---|
| 5cdcea2f… | New York (SYN) @ Boston (SYN), 2026-12-24 | 17 | 0.58 | SYNTHETIC history |
| cf477445… | Boston (SYN) @ New York (SYN), 2026-12-23 | 33 | 0.45 | SYNTHETIC history |
| 450496ba… | Chicago (SYN) @ Los Angeles (SYN), 2026-12-22 | 26 | 0.38 | SYNTHETIC history |
| c5ef9735… | Los Angeles (SYN) @ Chicago (SYN), 2026-12-21 | 37 | 0.40 | SYNTHETIC history |
| 64af9c1b… | Miami (SYN) @ Denver (SYN), 2026-12-20 | 18 | 0.55 | SYNTHETIC history |
| e442e45c… | Denver (SYN) @ Miami (SYN), 2026-12-19 | 34 | 0.44 | SYNTHETIC history |
| 97abc402… | NBA: Miami Heat @ Boston Celtics, 2026-12-25 | **3,000** | **0.005** | real-looking event, no matching ORDER_ATTEMPT, sizing far above 1-unit policy |

- The six `(SYN)` picks are fictional seed-slate settlements. They must **not** be counted in real ROI, win-rate, or PnL. Current `realized_pnl` figures in the portfolio/dashboard may include them.
- The 3,000-contract pick: `decision = TRADE` with `edge = 0.325` at a $0.005 market price. It has a PICK_PUBLISHED and an EVALUATION record, **no ORDER_ATTEMPT**, and a PICK_SETTLED record. Settlement without an order is a ledger gap. The size is also far above the 1-unit (1% bankroll, ~$10) policy, so a sizing guard did not apply to it.

## 5. Results (what was verified vs. not)

| Claim | Verified? | Evidence |
|---|---|---|
| Kalshi DEMO credentials authenticate from Actions | Yes (step success) | run 52009829639 |
| Demo orders reach Kalshi DEMO | Yes, 7 SENT with order_ids | ledger ORDER_ATTEMPT |
| Those orders filled | **No** | fill_count 0.00 |
| Real demo P&L is non-zero and trustworthy | **No** | settled set is 6/7 synthetic + 1 unexplained |
| Hash chain intact | Yes (links only) | 0 breaks / 7,120 |

## 6. Flagged for review (blocks trusting P&L; does not block the project)

1. **Synthetic picks counted in settled P&L** (6 of 7 settled records). Owner: integration agent. Recommended fix: exclude `SYNTHETIC`/`(SYN)` events from every performance aggregate and keep them in a separate `synthetic_history` bucket.
2. **Settlement without order + oversize** (3,000 contracts at $0.005, no ORDER_ATTEMPT). Needs a sizing cap at 1 unit and a rule that PICK_SETTLED requires a matching SENT order. Filed as an issue.
3. **Kalshi geo-restriction (403 Washington)** on Actions runners. Sports markets blocked from the runner region. Needs a region check before order attempts and a documented alternative; logged as a limitation.
4. **`invalid_price` 400s** on some limit prices (e.g. 0.5450). Check tick size and price format against the Kalshi docs (issue #23).
5. **Log retrieval blocked** for Actions job logs from the sandbox (blob host EOF). Auth verification relies on the step conclusion.
6. **Stale `file_registry.json`** fails `test_file_registry_parses_is_relative_and_current`. Claimed by #90 / #65.

## 7. Questions to answer next (to improve performance)

1. How many of the 7 SENT orders fill, and at what price relative to the quote at placement? (Resting limits may never fill, which would make the realized edge zero by construction.)
2. Does the 1-unit staking function get applied before the order is built? Why did the 3,000-contract pick bypass it?
3. What is the realized ROI on **real-event** picks only (excluding SYN)? The sample is currently 1 pick, so no conclusion is possible.
4. Which Kalshi markets remain tradeable from the runner's region? Can the runner be moved to a permitted region, or should sports markets be dropped for that runner?
5. Is `invalid_price` tied to tick size on the specific market (e.g. $0.005 floor, or 1¢ increments)?

## 8. Next steps

- Post results on #37, #30, #20 (secrets verified via run 52009829639).
- Open issues: ledger synthetic-exclusion + settlement-without-order; sizing guard; geo restriction; invalid_price.
- Keep the data pipeline in Actions; this sandbox cannot reach market or stats hosts.

## 9. Issues opened from this audit

- #108 — synthetic (SYN) picks in settled P&L (§4b, §6.1)
- #109 — 3,000-contract settlement without order; 1-unit cap (§4b, §6.2)
- #110 — Kalshi DEMO 403 geo-restriction on sports markets from the runner (§4a, §6.3)
- #111 — `invalid_price` 400s on limit prices (§4a, §6.4)
- Evidence comment on #37 (secrets verified via run 52009829639)

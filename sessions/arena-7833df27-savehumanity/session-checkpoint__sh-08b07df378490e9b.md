# Session checkpoint — arena/7833df27-savehumanity

**Generated (UTC):** 2026-12-26T21:36:43Z
**Base branch:** `arena/7833df27-savehumanity` (branched from main @ 9be0c00850207f7b30ea1a4808463ef12cb3d26d)
**Scope:** read-only session checkpoint + auth verification attempt. No shared outputs were modified or deployed.
**Data provenance:** figures come from the committed `data/savehumanity.db` (SHA-256 `586cd7a53d8d644a…`) and `file_registry.json`. Projections/replays in this repository are **SYNTHETIC SEED** unless labelled live; only `ingestions` rows produced by the live pipeline count as live evidence.

## 1. Pipeline status (committed state)
| Metric | Value |
|---|---|
| Signals evaluated | 177 |
| BET (accepted) | 12 |
| REJECT (rejected) | 165 |
| Validation-gate rows | 1770 |
| Ledger entries (hash-chain) | 596 — verify: OK |
| Registry files | 1295 |

## 2. Ten-gate pass rates (all signals)
| Gate | Gates evaluated | Passed | Pass rate |
|---|---|---|---|
| AGREEMENT | 177 | 118 | 66.7% |
| CONCENTRATION | 177 | 177 | 100.0% |
| EDGE_EV | 177 | 53 | 29.9% |
| EDGE_VS_MARKET | 89 | 67 | 75.3% |
| EVENT_INTEGRITY | 89 | 89 | 100.0% |
| FRESHNESS | 177 | 160 | 90.4% |
| INJURY_RISK | 88 | 88 | 100.0% |
| LIQUIDITY | 177 | 83 | 46.9% |
| LUCK_BAND | 88 | 88 | 100.0% |
| PROVENANCE | 177 | 89 | 50.3% |
| RISK_LIMITS | 177 | 42 | 23.7% |
| SAMPLE_MC | 177 | 177 | 100.0% |


> Gate failures dominate: **RISK_LIMITS 23.7%** and **EDGE_EV 29.9%**, then **LIQUIDITY 46.9%**.
> PROVENANCE 50.3% reflects the SYNTHETIC-seed design (the anti-hallucination guard); the accepted BET signals come from the prior live run recorded in the DB.

## 3. 1-unit confidence staking — cross-check
| Metric | Value |
|---|---|
| BET signals | 12 |
| Low tier (0.25 u) | 12 |
| Medium/High tiers | 0 |
| EV per contract — min | 0.035 |
| EV per contract — max | 0.239 |

All bets are staked at the **Low** tier (0.25 units). This matches the v2 standardization finding (game-level disagreement drives the ladder; high-EV props were de-staked). The 1-unit system is working as designed — it is *risk-disciplined*, not edge-maximizing. Kelly cross-check values are recorded in the trade entry reasons.

## 4. Trade rollup (ledger — historical, prior live session)
| Metric | Value |
|---|---|
| Trades placed | 10 (NBA) |
| Closed | 1 |
| Resting / open | 9 |
| Realized PnL ($) | -1.25 |
| Settlement records | 0 |

Per-trade rows: see the JSON snapshot. Trade #1 (125 contracts @ $0.02, LAL) is the only closed trade; P&L $-1.25 after the HARD_STOP exit. The rest are resting (unsettled); no live positions may be settled until official finals verify.

## 5. Price-time & jump analysis
| Metric | Value |
|---|---|
| Price ticks | 640,941 (committed state) |
| Moves logged (jumps only; all ≥ $0.10 by definition) | 4231 |
| Jumps with a news link attached | 21 |

> 2026-12-26 feed note: `kalshi_demo` ingestions show 4,466 markets per page-20 scan (`truncated=True`) — the demo slate is deeper
> than the collector paginates. Jump news attach is sparse (21 of 4,231); the news-link step needs investigation, not just collection.

## 6. Ingestion & provenance
- kalshi_demo: 34 ingestions
- SEED_SYNTHETIC: 8 ingestions
- official.nba.com: 4 ingestions
- site.api.espn.com: 3 ingestions

Representative ingest rows (live pipeline, prior sessions): `kalshi_demo` (4,466 markets, 20-page scans, truncated), `official.nba.com` (injury report PDF stored), `site.api.espn.com` (Tier-B standings fallback, provenance stays official-only).

## 7. Auth verification (this session, first action)
A **read-only** `kalshi-auth-check` workflow (`kalshi-auth-check.yml`, `contents: read`) was dispatched on this branch before any trade.
Result (run id `52011734729`): **COMPLETED / conclusion=success / step conclusion=success** — the read-only probe step exited 0, which means
the repo secrets (`KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY`) are configured and the signed `GET /exchange/status` + `GET /portfolio/balance` probe passed.

> **Caveat, stated plainly:** the job-log download endpoint is outside this sandbox's allowlist (results-receiver host, `EOF`), so the exact balance payload
> cannot be independently audited from here. The workflow job conclusion is the only evidence available in-session; treat the balance figure as
> "passed, unverified payload". The run is recorded in issue #37. No orders were placed by this session (and none are possible from the sandbox).

Also observed on this branch (pre-existing, not session-caused): `deploy_dashboard__sh05e56a7778408887.yml` fails with "workflow file issue"
and `CI — tests` failed on the first push until the registry was regenerated to include this session's files (fixed in `bce8f58`).

## 8. Questions to answer to significantly increase performance
1. **Win-rate vs gates**: which gate combinations on accepted signals predict eventual settlement wins? (gate ablation at n>=100 settled trades — already issue #18.)
2. **Time/price relationship**: does seconds-to-close predict closing-price divergence? Price-vs-time series exist; a convergence curve per series/ticker would sharpen exits.
3. **Low-EV stacks**: 12 accepted BET signals range 0.25 units; do the winners concentrate in the 0.35+ EV band? If yes, raise the EV floor; if no, the ladder is correct.
4. **News-link attach rate**: 21/4,231 jumps carry a news link — is this an integration gap or a genuine lack of explainable jumps?
5. **Market depth on the demo slate**: 4,466 markets paginated at 20 pages is ambiguous; is the collector truncating the universe?
6. **Ledger-to-settlement**: no settled trades yet; is settlement gated on finals that have not happened yet, or is the settler broken? (Issue #18.)
7. **1-unit ladder**: does Low tier (0.25u) actually keep risk-of-ruin under control as the demo ledger matures? Track realized PnL per tier.

## 9. Limitations / flagged items
- No live orders placed by this session (and none were possible from the sandbox).
- The committed DB is the source of truth above; the local seed pipeline was NOT re-run against the shared DB.
- Synthetic/seed numbers are never presented as live.
- Full ledger integrity verified OK by the hash-chain check at generation time.

*Generated by checkpoint_generator.py — do not hand-edit the hashed files; re-run the generator.*

# LIMITATIONS & FLAGGED FOR REVIEW — arena/24f09b77

## Flagged for review

| ID | Limitation / risk | Evidence | Required treatment |
|---|---|---|---|
| R1 | No fresh external sports or Kalshi verification was performed by this session. | Corrected results derive only from preserved stored snapshots, including original SHA-256 `475b3d7b…61ded` and newer main SHA-256 `46ecee8b…32d`; source hashes before/after were identical. | Label derived, not live. Read-only Actions verification remains required. |
| R2 | ESPN public feeds are Tier-B, not league-direct official sources. | `src/core_identity_sh24f09b77.py` stamps `source_tier="Tier-B"`. | Do not describe resulting settlements as league-official merely because identity/linescores validate. |
| R3 | Exact club-code matching can reject valid markets whose taxonomies differ. | Stored NBA/NFL/NCAA examples include differing code forms; no alias table was guessed. | Safe unmatched state; add only sourced league-scoped mappings with tests. |
| R4 | Legacy/incomplete/tied trades may remain open in records. | Settlement refuses incomplete identity, wrong legs, duplicate IDs, invalid/missing linescores, and ties without rules. | Migrate only with explicit evidence/rules; never pair-guess or rewrite history silently. |
| R5 | Idempotency is sequential, not a concurrent-writer lock. | Two consecutive `settle()` calls produce one settlement in tests; no multi-process test is claimed. | #309/#297 must own locking, reconciliation, and push-race safety. |
| R6 | Legacy execution risks predate and survive this patch. | Hard-coded live age, zero exposure reconstruction, arena/placeholder history inputs, legacy tick pricer, and previously documented stale order endpoint. | Keep order placement disabled pending owner review; no enablement was changed here. |
| R7 | Canonical market table lacks exchange status. | `PRAGMA table_info(markets)` has `close_time` but no `status`. | Use `close_time_passed`, not verified `closed`; collect status prospectively. |
| R8 | Stored market data was stale at audit. | Latest retrieval `2026-12-28T07:02:42.171128+00:00`; age 19.89h at audit. | Do not treat 938 valid-shape/future-close rows as currently executable without refresh and identity/status checks. |
| R9 | Simulation versions conflict. | Four games each have `[13,1]`; all singletons use 6,000 vs 20,000 sims; three have additional model differences. | #293 conflict refusal/archive required; no automatic latest-wins migration. |
| R10 | Actions root cause is unknown. | Both log routes ended in blob EOF; annotations only identify failed test steps. | Obtain real logs before fixes; do not generalize from old `data/ci-tests.txt`. |
| R11 | No new ROI or strategy promotion evidence exists. | Offline identity tests and read-only censuses produce no new settled OOS trades. | Leave frozen strategies, thresholds, leaderboard promotion, and sizing unchanged. |

## Safe degraded behavior implemented

- Missing/conflicting identity produces no model, no market match, no order price, or no settlement as applicable.
- Valid rows from other events/leagues survive an isolated malformed final.
- Legacy settlements are excluded from verified OOS statistics and counted separately rather than erased.
- Refusals are append-only and idempotent per trade/reason on sequential reruns.
- Original snapshot and canonical DB remain byte-identical after read-only audits.

Final merged-tree local validation: **1,577 passed, 1 skipped, 4 xfailed, 5 xpassed** under pytest; **136 unittest-discovery tests passed**. Session-focused tests: **41 passed**. Integration and live read-only verification remain pending under PR #327.

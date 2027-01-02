# Tier-B Rolling-Window Policy Monitor

**Status: MEASUREMENT ONLY — the pre-registered Tier-B policy is a DRAFT and is NOT ACTIVATED.** The Tier-B acceptance decision belongs to the pipeline owner (issue #97). Default state is fail-closed TIER-C. Source: live-agreement history from the sh_9ff923da loop (read-only).

## Current state

- **State:** `MEASUREMENT-PASS`
- **Reason:** window meets all PROPOSED thresholds; policy remains DRAFT-NOT-ACTIVATED — owner decision per issue #97
- **As of newest evidence:** 2027-01-02T13:43:41Z (outputs are deterministic: no wall-clock stamps; the workflow run log carries the wall-clock)
- **History file:** sh_9ff923da/data/agreement/live-agreement__*.json

## Measured rolling window

| Metric | Value | PROPOSED threshold | Check |
| --- | --- | --- | --- |
| Matched games (sample) | 59 | >= 40 | PASS |
| Finals agreement | 1.0000 | >= 0.995 | PASS |
| Winner agreement | 1.0000 | >= 0.990 | PASS |
| Coverage (matched / distinct) | 1.0000 | >= 0.950 | PASS |
| Stats fresh (<= 90 days) | yes | newest success 2027-01-02T13:43:41Z | PASS |

## Per-day detail (deduped: last successful record per game date)

| Date | Run | Matched | Finals mism. | Winner mism. | Coverage gaps |
| --- | --- | --- | --- | --- | --- |
| 2026-12-25 | 2026-12-26T21:40:00 | 5 | 0 | 0 | 0 |
| 2026-12-26 | 2026-12-27T13:42:43 | 8 | 0 | 0 | 0 |
| 2026-12-27 | 2026-12-28T13:59:09 | 12 | 0 | 0 | 0 |
| 2026-12-28 | 2026-12-29T13:55:10 | 4 | 0 | 0 | 0 |
| 2026-12-29 | 2026-12-30T13:54:51 | 9 | 0 | 0 | 0 |
| 2026-12-30 | 2026-12-31T13:56:58 | 6 | 0 | 0 | 0 |
| 2026-12-31 | 2027-01-01T13:53:04 | 9 | 0 | 0 | 0 |
| 2027-01-01 | 2027-01-02T13:43:41 | 6 | 0 | 0 | 0 |

Skipped (no-comparison) dates, logged honestly and excluded: _none_

## Notes

- Records with `agreement: null` (a source failed that day) are never counted as agreement or disagreement — they only widen the gap to min_sample.
- Thresholds are the policy draft's PROPOSED values (owner sets finals before any formal measurement counts, per the draft's §3).
- After a threshold miss, the draft's degradation ladder applies (TIER-C until 7 consecutive passing days — informational until the owner activates the policy).
- Continues daily via workflow `sh-38396c98-tierb-monitor` at 13:33 UTC, after the 13:00 sh_9ff923da agreement refresh.


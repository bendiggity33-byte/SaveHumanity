# Frozen ROI fixture — `roi_fixture__sh6cae3694`

Immutable SQLite snapshot used by `tests/test_roi_rank__sh6cae3694.py::FrozenFixtureInvariants`
to assert the historical ROI invariants without coupling them to the
continuously growing production database (`data/savehumanity.db`).

## What this is

A trimmed, frozen extract of the production DB as of the commit where the
ROI artifacts (`data/roi_rankings__sh6cae3694.json` /
`reports/ROI_ANALYSIS.md`) were last regenerated against these exact
invariants (settled=63, distinct games=16, stored-bet staked=12,
all-settled ladder staked=24, 144-config grid, 0 Bonferroni-significant).

It contains only the tables the ROI replay joins: `signals`, `trades`,
`validation_gates`, `simulations`, `market_resolutions`, `games`, plus the
`markets` rows referenced by `signals`/`market_resolutions` (727 of 46078
rows) and the ESPN `finals` rows that pass the ROI resolver's filters
(50 of 53 rows). Rows not reachable from the ROI joins are omitted on
purpose to keep the fixture small; the frozen invariants reproduce exactly.

## Files

- `savehumanity.db` — frozen main DB extract (immutable).
- `finals.sqlite3` — frozen ESPN finals extract (immutable).
- `MANIFEST.sha256` — SHA-256 of both files plus the `expected_payload_sha256`
  the fixture must recompute to. `FrozenFixtureInvariants` verifies all of
  these on every run, so tampering with the fixture fails loudly.

## Why not use the live DB for these assertions

The production DB gains settlements and trades on every scheduled cycle.
Asserting frozen historical counts against it made the invariants fail
as soon as any new settlement landed — a live-data invalidation of a
historical assertion, not a code regression. The live DB is still used for
the *artifact-consistency* checks in
`CommittedArtifactConsistency` (committed JSON/CSV/MD must match a live
recompute), which is the correct drift detector for growing data.

## Regenerating (only when the invariants intentionally change)

If the ROI invariants are intentionally updated (new fee assumption, new
staking ladder, intentional artifact refresh), regenerate the fixture from
the new base commit, recompute the manifest, and update the frozen
expectations in the test:

```bash
# extract from the new base commit
git show <commit>:data/savehumanity.db > tests/fixtures/roi_fixture__sh6cae3694/savehumanity.db
git show <commit>:data/savehumanity.sqlite3 > tests/fixtures/roi_fixture__sh6cae3694/finals.sqlite3
# (trim as above if the fixture is to stay small)
sha256sum savehumanity.db finals.sqlite3 >> MANIFEST.sha256
# expected_payload_sha256 is the payload_sha256 of a `compute()` over the fixture
python3 -m savehumanity.roi_rank__sh6cae3694 --check   # then regenerate live artifacts
```

Never regenerate this fixture to make a failing test pass without an
intentional, documented input change.

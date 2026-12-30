# Integration handoff — arena/3ab10323-savehumanity

## Delivered scope

New isolated files are under `sh_3ab10323/`; sanitized generated evidence is under
`research/arena-3ab10323/`. Claim #258 records the branch and exclusions. The
session-local `index.md` contains working relative links to the JSON and Markdown
artifacts. No shared canonical file was modified.

## Verified results

- Isolated regression suite: 20 passed.
- Audit database opened read-only; database hash remained unchanged in tests.
- Ledger chain independently recomputed successfully for 672 entries.
- 193 signals and 10 stored demo trades audited with all stored decision/entry/
  exit reasons preserved.
- Zero independently verified official finals and zero verified settlements.
- 396 jumps of at least $0.10 identified; stored news links remain unverified.
- Nine legacy fractional/ladder staking registrations flagged without rewriting
  frozen history.
- Weather actuals and leg-level parlay payloads are absent; no values were
  fabricated to fill those gaps.

## Required integration actions (not performed here)

1. **Registry:** Issue #90 is active. A read-only comparison on 2026-12-28 found
   2,044 committed entries versus 2,068 fresh entries: 24 missing paths, zero
   extras, two volatile changed paths, and no content collisions. The code-scope
   failure is the two `scripts/sh_f100c565_*` files; the other missing paths are
   the previously identified f100c565 artifacts plus this session's new files.
   Perform only an authorized mechanical rebuild after overlapping claims are
   resolved. Do not manually delete or rename legacy session artifacts.
2. **Master links/dashboard/docs:** Integration owner should review the
   session-local addendum/index and decide whether to publish them. Root master
   links, `reports/`, `docs/`, and `dashboard/` were intentionally untouched.
3. **Workflow/Pages:** The YAML under `sh_3ab10323/` is an inactive template.
   It must be reviewed and manually activated by integration if desired. It has
   no order or push step. GitHub Pages deployment is not performed.
4. **Canonical safety review:** Issue #63 and the canonical owners should review
   prior offline findings concerning `was_order_sent`, player-prop side semantics,
   and mock order validation. This session did not change canonical code/tests.
5. **Weather/multi-league work:** Issue #266 remains active; avoid duplicate
   edits to canonical weather, resolution, exits, news, and ESPN/injury files.
6. **Live hold:** Incidents #182 and #229 are open. Keep live mode disabled and
   reconcile demo orders before any future canary. This pack has no order method.

## Known limitations

No official-league payload, Kalshi payload, credential, or live account state was
accessed in this sandbox. Current-season/career statistics, schedules, standings,
injuries, and finals therefore remain unverified by this run. Stored demo PnL is
not verified performance. Synthetic fixtures are labelled and excluded from
verified aggregates. The Gaussian copula and Monte Carlo models are research
estimators, not executable market quotes.

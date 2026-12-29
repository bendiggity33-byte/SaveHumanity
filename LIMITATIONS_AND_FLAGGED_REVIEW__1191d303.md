# LIMITATIONS & FLAGGED FOR REVIEW — sh_1191d303

1. **Sandbox egress and bounded captures:** direct TLS to Kalshi/ESPN/NWS is
   blocked in the coding sandbox. Public GET reachability was checked through
   the page-fetch tool, and Actions captures reached the public sources. The
   final routine run is explicitly incomplete (`kalshi_complete=false`) because
   it is bounded by the 100-page routine cap; the expanded run also remained
   incomplete at the 1,000-page ceiling. Neither is a full-universe claim.
   GitHub log/artifact downloads also returned external EOF/sign-in/truncation
   errors, so diagnosis used committed failure artifacts and a sanitized
   temporary diagnostic rather than unavailable raw logs.
2. **No authenticated demo-account check in this pack:** public market GETs do
   not require or use `KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY`. Balance, fills,
   positions, and order reconciliation remain the canonical owner's separate
   read-only workflow. This pack never places or cancels orders.
3. **ESPN provenance:** scoreboards and scoring averages are Tier B. They are
   labelled `verified_final=false` and cannot satisfy official provenance or
   settlement gates. In-progress and post states without two scores are not
   called final.
4. **Quotes:** a mid is emitted only for a positive, ordered, two-sided book
   with ask below $1.00. Zero/one-sided and placeholder books remain unpriced;
   raw bid/ask values are preserved for audit.
5. **Exploratory simulation:** exact Kalshi/ESPN date and team-code matching is
   required. The model uses ESPN season average points and legacy `MARGIN_SD`
   values with an independent-normal margin assumption. Those values are not
   fitted here, and no home-court, injury, or player-rotation adjustment is
   claimed. Results are not eligible for trading and are not ROI evidence.
6. **Category evidence:** series-prefix classification is preferred. Title
   hints are used only for `Other` and are marked `title_heuristic_unverified`.
   Market titles are not independent news verification for culture, politics,
   elections, or mentions.
7. **Workflow persistence:** the dispatch/push workflow writes only its session
   paths on `arena/1191d303-savehumanity`. Its retry overlay preserves existing
   destination files and merges indexes instead of replacing the capture
   directory. A push race can still lose a bot commit if all retries fail; the
   workflow uploads a backup and exits nonzero rather than silently claiming
   durable persistence. Canonical fleet consolidation remains #71/#297 scope.
8. **Retention:** compressed raw snapshots are intentionally preserved rather
   than deleted. Repository size/retention policy must be reviewed as daily or
   frequent captures accumulate; no temporary workflow storage is the only
   copy when the commit succeeds.
9. **ROI evidence is provisional and narrow:** the replay joins only finalized
   Kalshi outcomes to 131 non-synthetic stored signals. After deduplication it
   has 27 settled legs from 14 NBA games; 80 raw signals remain unresolved and
   112 synthetic rows are excluded. One-contract replay fees are estimates, not
   fill receipts, and REJECT-as-bets is counterfactual. Recorded demo exits are
   a separate two-row book. No full-universe, out-of-sample, or live-edge claim
   is made; positive small subgroups are not promoted. Thirteen two-leg games
   have 13/13 opposite-outcome pairs (ticker-pair win correlation -1.0), so the
   leg count is not an independent-sample count.
10. **Generic CI is separately red:** the pre-existing
    `test_pipeline_seed_fallback_skipped_when_real_rows_exist` test allows live
    ESPN Tier-B rows into a database where it expects only one sentinel row.
    This is visible in the base commit's `data/ci-tests.txt` and is not changed
    by this capture pack. Fixing that canonical test/network interaction is
    separate scope; no claim of generic CI resolution is made.
11. **Independent implementation:** open PR #331 was inspected as a candidate
    design only. This branch did not merge or adopt it; the numbers and tests in
    this session come from the local read-only replay and its offline fixtures.

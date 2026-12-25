# Arena 66858f31 — canonical safety remediation

Session: `arena/66858f31-savehumanity`  
Issue: #63  
Base: `0ebcd0609596f3943589f1495f8d0500d5cfdfa9`

## Scope and safety boundary

Owned changes are limited to the canonical gate, validation, Kalshi client,
pipeline, conditional ingestion files, this branch-local research directory,
and `tests/test_canonical_safety_66858f31.py`. No real-money endpoint is
allowed. No live Kalshi request, authenticated demo order, or real-money order
was performed in this session.

## Findings and remediation

1. `validation.evaluate_gates` accepted a freshness dictionary containing only
   one input class. It now requires finite, non-negative ages for schedule,
   stats, injuries, and market data, with the corresponding SLA for each.
2. Ten-gate decisions now require ten distinct evaluated gates. NA/incomplete
   contexts cannot be made executable by dropping gates from the denominator.
   PROVENANCE and RISK_LIMITS remain hard gates. RISK_LIMITS also requires an
   authenticated, demo-ready execution context.
3. Kalshi base URLs are exact allowlist matches, not substring checks. The
   check runs at construction, every request, the order boundary, and market
   ingest. Redirects and response-origin changes are refused.
4. Market refresh preserves linkage only for a live row attached to a
   non-synthetic official game. Synthetic, orphaned, or contradictory linkage
   is cleared rather than laundered into a verified row.
5. Official ingest now pins one batch timestamp to the hashed payload records
   so rows can be matched to the exact ingestion batch.
6. Pipeline processing now computes provenance and freshness per game and per
   market instead of using a global MAX timestamp. Missing official player,
   team, scoreboard, injury, or demo-batch evidence blocks execution while
   leaving a labelled projection/rejection for research.
7. Moneyline YES semantics are explicit. Away-team YES prices are converted
   to the home scale before blending and the result is converted back afterward.
   Ambiguous titles/sides and ambiguous prop OVER/UNDER titles are not guessed.
   Newer injury revisions no longer get overwritten by older rows.
8. Live authentication failure no longer aborts official-data research. Kalshi
   market ingest is skipped, official sports ingest continues, and execution
   remains blocked. Live mode without a client can no longer create a local
   `placed_local` trade.

## Gate-rule reconciliation

The executable interpretation is: **all 10 gates evaluated; at least 8/10
(75%) passed; PROVENANCE and RISK_LIMITS hard-pass; execution ready**. NA is a
non-executable result, not a pass and not a way to shrink the denominator.

`docs/UNIT_BETTING_AND_GATES.md` still contains older wording about an
*applicable-gate denominator* and older staking/cap values. It was not edited
because shared documentation is outside this claim. Integration should reconcile
that document with the frozen execution rule before any live demo run.

## Offline verification (mock/local only)

- Lookalike, production-looking, userinfo, non-HTTPS, and non-default-port
  demo URLs are refused; exact external/demo Kalshi URLs are accepted.
- Mutating a client to an invalid host blocks both order and read requests.
- A fully linked offline official/demo fixture produces exactly one mock demo
  order to `external-api.demo.kalshi.co`; no network transport is used.
- Removing the player-stat batch, or supplying no live client, produces a
  REJECT signal and zero trades/orders.
- An away-team moneyline probe produced `1 - simulated_home_win` and remained
  rejected for synthetic provenance.
- A mocked auth failure still ran the official-research adapter while keeping
  `kalshi_authenticated=false`.
- Focused safety tests pass with `.venv/bin/python -m pytest`.
- The full suite's only failure is the pre-existing
  `tests/h9c4e2a7b803__test_data_integrity.py::test_no_conflict_markers_in_committed_artefacts`
  failure for nine committed report snapshots. The same full run with only that
  known integrity test excluded passed. Shared snapshots were restored, not edited.

## Remaining flagged limitations

- The canonical live injury adapter stores a report blob but does not yet parse
  verified per-team injury rows. Consequently affected live games remain
  projection-only until that parser and its official-source checks exist.
- Complete official provenance adapters for NFL, NCAA football, NCAA men's and
  women's basketball, weather, politics, crypto, economics, and other markets
  are not implemented by this remediation. They must not inherit NBA provenance.
- No claim is made that live official endpoints or Kalshi demo credentials were
  reachable or verified in this sandbox. Those require the separately approved
  read-only Actions authentication check and official-source verification.

# Durable order-intent journal checkpoint

Session: `arena/e7cf33b9-savehumanity`  
GitHub claim: #278  
Date: 2026-12-28 UTC  
Base commit: `ad88931d3cac638f42a5ac24266d3e6c93320fd7`

## Implemented offline

- `savehumanity/durable_order_journal__sh_e7cf33b9.py`: an independent JSONL
  hash-chained journal and `JournalledDemoClient` wrapper.
- Intents are appended and fsynced before the wrapped order call. A mandatory
  client order ID is bound to the complete order fingerprint.
- Identical retries return the journalled response without another POST.
  Different fingerprints, duplicate records, unresolved intents, and prior
  errors fail closed.
- Every new attempt requires the wrapped client's read-only `auth_check` to
  return `authenticated=True` before its order POST.
- Exact demo-base-URL validation is reused at construction and order time;
  direct non-GET wrapper requests are disabled.
- Order fields are whitelisted. Credentials, PEM material, signatures, and
  arbitrary exception text are not persisted.
- The audit reads SQLite with `mode=ro` in one read snapshot, verifies the
  hash chain and JSON-object payload semantics, and compares trades with
  journal intents. Orphan/mismatched outcomes and legacy trades block a clean
  result. The pre-trade duplicate checks use that same audited snapshot.
- The pre-trade helper returns `ALLOW` only with a clean local audit, no
  duplicate, and an explicit fresh DEMO reconciliation attestation; otherwise
  it returns `BLOCK`.
- `.github/workflows/order-journal-verify__sh-e7cf33b9.yml` runs only offline
  focused tests on dispatch/path changes. It has no schedule, credentials, or
  order command.

## Verification

- Focused offline suite: **15 passed**.
- Full `tests/` suite: exit status **0**; existing skip/xfail/xpass markers
  remain visible. No test contacted Kalshi or used credentials.
- Canonical DB before/after SHA-256:
  `e98d3e7b5874d07911b81fe5ed01423148b0f5233d45c801573f9666fcbfea92`.
  The DB was not changed.
- Canonical read-only audit: `BLOCK_PENDING_MIGRATION`; 10 DB trades have no
  journal intent, 8 are resting/open, and the DB ledger has 704 valid entries.
  Full evidence: `canonical_read_only_audit.json` in this directory.

## Deliberate non-goals / unresolved blockers

- This component is **not wired into the canonical pipeline**. Existing callers
  of `KalshiClient` are not automatically protected by this wrapper.
- No fresh Kalshi authentication, exchange query, reconciliation, simulation,
  or order was performed. Incident #182 remains unresolved.
- No real-money path was added or enabled. No live mode should be dispatched
  while reconciliation is unresolved.
- Existing canonical pipeline, client, settlement, reconciliation, DB, reports,
  and workflow files were not edited. `file_registry.json` received only the
  generated entries for the three new code/config files.
- Tier-A provenance and the existing validation gates remain unchanged. The
  ablation harness still lacks sufficient verified settlements; no gate tuning
  or performance claim is made.

## Resume here

1. Review #278 and this checkpoint.
2. Keep the component isolated until an integration owner reviews the wrapper
   and explicitly wires it into a demo-only order path.
3. Reconcile the legacy DB trades and incident #182 using the existing GET-only
   reconciliation process; do not blindly retry any unresolved intent.
4. After a clean, fresh exchange reconciliation, rerun offline tests and the
   read-only audit. Only then consider a separately reviewed demo integration.

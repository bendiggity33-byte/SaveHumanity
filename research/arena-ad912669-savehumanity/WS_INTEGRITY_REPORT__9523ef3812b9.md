# Demo WebSocket integrity repair — arena/ad912669-savehumanity

**Date:** 2026-12-28 UTC
**Claim:** [GitHub issue #204](https://github.com/bendiggity33-byte/SaveHumanity/issues/204)
**Integration PR:** [PR #216](https://github.com/bendiggity33-byte/SaveHumanity/pull/216)
**Branch:** `arena/ad912669-savehumanity`
**Base:** `e0d5fcd0eb279ba9516afd3ee3b5718b588b1fcd`
**Mode:** offline engineering verification plus one read-only Kalshi DEMO authentication check. **No orders were placed.**

## Executive result

The closed #83 WebSocket pack had three concrete integrity defects: distinct ticks could be collapsed when they shared an integer receive second and price, the daemon did not call the raw-frame capture callback, and the parser did not normalize explicit dollar-denominated fields. The repair preserves exchange identity/sequence information, uses a conservative fingerprint fallback, captures raw frames before parsing, records sequence gaps without dropping frames, and fails closed when supplied demo credentials cannot be signed.

The read-only Actions authentication check succeeded. It used the existing `Kalshi DEMO read-only auth check` workflow and a GET to `/portfolio/balance`; it did not call an order endpoint.

| Measurement | Result |
|---|---:|
| New offline regression tests | 11 |
| Existing WebSocket-pack tests | 25 |
| Focused tests | **36 passed** |
| Broader suite with five known baseline failures deselected | **1,205 passed, 1 skipped, 3 xfailed, 4 xpassed** |
| Mock self-test, normal | **PASS** (117 rows; 50 raw samples) |
| Mock self-test, reconnect | **PASS** (115 rows; 50 raw samples; 1 disconnect) |
| New demo orders / fills / realized ROI | **0 / 0 / not applicable** |

## Defects and repairs

| Defect | Repair | Verification |
|---|---|---|
| `(ticker, integer second, price)` deduplication could delete distinct observations | Exchange event/trade ID or sequence identity is used when available; otherwise the complete event fingerprint, including high-resolution receipt time and raw hash, is used | Same-second/same-price events with different sequence IDs both persist; exact duplicates remain idempotent across restart |
| Raw frames were documented but never captured by `stream()` | `on_raw` is called for every received frame; the daemon wires it to `TickStore.append_raw` | Mock stream test and both CLI self-tests show raw samples on disk |
| Explicit dollar fields were not normalized | Added explicit dollar/cent field handling plus normalized `price_usd`, book-side USD aliases, trade metadata, and lifecycle metadata | Dollar ticker and trade tests; legacy cent compatibility test |
| A bad supplied key could silently become an unauthenticated request | Strict signing in the CLI; no unauthenticated fallback after a signing failure | Invalid-key CLI regression test |
| Remote lookalike/production URLs were not bounded by this pack | Exact demo-host/path allowlist; loopback is limited to mock transport | URL allowlist and pre-I/O rejection tests |
| Restart counts mixed old rows with new rows | Added `new_kept` versus loaded-row accounting | Restart regression and daemon totals tests |
| Sequence gaps were invisible | Gap metadata is attached to the event and counted; frames are retained | Loopback sequence-gap regression test |

## Validation and provenance

| Engineering gate | Status | Evidence |
|---|---|---|
| Demo-only remote URL boundary | PASS offline | Exact host/path tests; production and lookalike hosts rejected |
| Supplied credentials fail closed | PASS offline | Strict signer and CLI tests |
| Raw-frame evidence captured | PASS offline | 50 raw samples in each mock self-test |
| No same-second tick collapsing | PASS offline | Dedicated persistence regression |
| Restart idempotency | PASS offline | Resume test with three final rows |
| Sequence-gap visibility | PASS offline | Gap 10 → 12 retained and flagged |
| Existing pack compatibility | PASS offline | Original 25 tests still pass |
| Live WS payload schema | **Flagged for review** | No live socket was opened from the sandbox; raw capture is ready for an Actions evidence run |
| Live demo order/fill verification | **Not performed** | Read-only auth only; incident #182 remains a reason not to re-dispatch live mode |

These are engineering gates for this repair, not a claim that any trading strategy passed its ten trading validation gates.

## Commands run

```bash
/tmp/savehumanity-ad912669-venv/bin/python -m pytest -o addopts='' \
  tests/test_ws_tracker_ad912669__1afeb983e02f.py sh_dcdc714b/tests -q
# 36 passed in 6.13s

/tmp/savehumanity-ad912669-venv/bin/python -m sh_dcdc714b self-test --budget-seconds 3
# PASS; 117 normalized rows, 50 raw samples

/tmp/savehumanity-ad912669-venv/bin/python -m sh_dcdc714b self-test \
  --budget-seconds 3 --flaky-after 10
# PASS; 115 normalized rows, 50 raw samples, reconnect observed
```

The broader offline run deselected only these five already-failing baseline tests (stale registry hashes and brittle exact-count assertions owned by active claims):

```text
1205 passed, 1 skipped, 5 deselected, 3 xfailed, 4 xpassed
```

A full unfiltered local run still reports those same five failures. The root registry was deliberately not regenerated because it is a shared integration output and other agents have active claims over it.

## Read-only Kalshi DEMO authentication

| Field | Verified value |
|---|---|
| Workflow run | [52195816752](https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52195816752) |
| Run conclusion | `success` |
| Secrets present | `true` (values were not read or printed) |
| Authenticated | `true` |
| Exchange status OK | `true` |
| Sanitized result commit | `cefb9c23b2ef3292bec0446182db9c45a69f7e8b` |
| Orders placed | **0** |

The sanitized result is `data/auth_checks/latest_auth_check.json`. The Actions log archive download returned an EOF from the log host; the run API and committed sanitized result were used instead. This is a limitation, not a claim of live WebSocket verification.

## Trade analysis and strategy research

There are no new trades to rank. The correct trade report for this session is therefore:

| Trade/event type | Entries | Exits | Realized PnL | ROI | Reason |
|---|---:|---:|---:|---:|---|
| Demo WebSocket repair / auth only | 0 | 0 | N/A | N/A | No order path was invoked; incident #182 and the read-only scope prohibit guessing fills |

No historical PnL was rewritten, no synthetic result was promoted to realized performance, and no strategy was declared profitable. The existing ledger and shared database were not edited by this session.

## Questions to answer next

1. What exact envelope and unit fields does the live demo ticker/trade stream emit? Use the next raw Actions capture as authoritative evidence.
2. Are `seq`, `sid`, `event_id`, and `trade_id` stable across reconnects, and what is the required resynchronization procedure after a gap?
3. How often do REST and WebSocket observations disagree on price, timestamp, and fill quantity?
4. What retention budget is required before normalized event rows become too large for Git? A copy-first archive belongs to the active #141 integration scope.
5. Can a bounded Actions segment verify both demo WS hosts without triggering any portfolio write?
6. Which heartbeat and reconnect policy best balances blind-window duration against exchange rate limits?
7. After incident #182 is reconciled, what read-only order/fill reconciliation should precede any future gated demo execution?

## Limitations and connected-tool review

- The sandbox egress policy permits GitHub/package hosts, not the Kalshi or live sports/weather hosts. No direct live market or WS claim is made.
- The official [Kalshi starter client](https://github.com/Kalshi/kalshi-starter-code-python/blob/main/clients.py) was fetched through the GitHub API to verify the upgrade signing path. It does not provide a live payload schema; defensive normalization is therefore explicitly flagged.
- The existing raw-sample cap is 50 frames per day. It is schema evidence, not a claim of unlimited raw archival.
- Loopback URLs are accepted only for the in-process mock tests. Production use must use the exact demo `wss` endpoints.
- Active claims for canonical dashboards, registry/master links, price-tick archives, injury reports, and incident reconciliation were not modified.
- The root `file_registry.json` and `SUPREME_MASTER_RESEARCH_LINKS.md` require the designated integration agent after this scoped patch.

## Files in this scoped patch

- `sh_dcdc714b/ws_client__884d813446e0.py`
- `sh_dcdc714b/state_store__18aa6e58c0a8.py`
- `sh_dcdc714b/daemon__5555970603bc.py`
- `sh_dcdc714b/cli__f33c98075a8c.py`
- `tests/test_ws_tracker_ad912669__1afeb983e02f.py`
- `research/arena-ad912669-savehumanity/WS_INTEGRITY_EVIDENCE__9523ef3812b9.json`
- `research/arena-ad912669-savehumanity/SESSION_LOG__c7c3544f81c3.md`

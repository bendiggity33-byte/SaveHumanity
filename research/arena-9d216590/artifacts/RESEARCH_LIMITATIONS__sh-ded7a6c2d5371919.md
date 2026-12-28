# RESEARCH LIMITATIONS & FLAGGED FOR REVIEW — arena/9d216590

_Manual review is required for the items below. They do not authorize orders or suppress other research._

## Connected-tool and environment limitations

| Limitation | Impact | Workaround / status |
|---|---|---|
| Sandbox outbound allowlist | Kalshi and official sports hosts may be unreachable locally | Run the isolated Actions workflow; never claim local live verification without its result |
| GitHub Actions secrets | Authenticated demo balance/positions may be unavailable | Secrets presence is checked without printing values; missing secrets produce a labelled mock capture |
| Account-state publication | Raw demo balances, positions, and orders can expose prior account state | Public artifacts contain returned-row counts only; raw payloads are withheld and legacy raw copies are removed from the current branch |
| Price-field coverage | A present zero quote is not a nonzero market price | Coverage separately reports nonzero-price and zero/unpriced market counts |
| Gate threshold semantics | Request wording 'up to 75%' differs from the existing >=75% (8/10) implementation | Preserved and flagged for integration/safety review; no gate policy was changed by this pack |
| WebSocket / 24/7 tracking | This pack is a finite REST capture, not a persistent stream | Persistent tracker ownership remains with Issue #83/#39; the finite repeated REST sample is observational only |
| Pagination and rate limits | The captured universe can be incomplete | Record pages, truncation, repeated cursors, and errors; narrow by verified series rather than guessing |
| Time-price sample coverage | Eligible series can have constant prices, undefined correlations, or be omitted by the bounded display | Report eligible/defined/undefined/reliable/omitted counts; require at least 10 unique timestamped points and out-of-sample validation before strategy use |
| Targeted series provenance | Weather/crypto candidates may be stale or return zero rows | The snapshot records read-only DB discovery versus explicit CLI input; verify current Kalshi series metadata before interpretation |
| Official sports provenance | No official schedule/stats/injury verification is performed by this pack | PROVENANCE remains false for new signals; no order authorization |
| Historical DB provenance | Seed/synthetic rows and unverified demo labels can contaminate performance interpretation | SQLite mode=ro; descriptive rows are not verified performance; reconcile with [Issue #64](https://github.com/bendiggity33-byte/SaveHumanity/issues/64); inference_ready_series=0 in this pack |
| ROI ranking uncertainty | Small settled samples and multiple event/strategy comparisons can make ROI leaders look better than they are | Report Wilson win-rate intervals and per-trade ROI dispersion; n>=5 is descriptive only and out-of-sample validation remains required |
| Short-sample time-price analysis | A few REST captures cannot establish a reliable causal or lagged relationship | Retain capture metadata and collect a longer timestamped series plus news evidence before drawing conclusions |
| Shared-output coordination | Another agent owns canonical integration and the general audit | Only branch-local files are written; handoff through Issue #86 and Issue #64/#5 |

## Capture errors requiring review

_No rows._

## Manual review checklist

- [ ] Confirm the Actions run used the intended current branch and demo secrets.
- [ ] Confirm no POST/order/cancel request appears in the capture evidence.
- [ ] Verify any live market ticker against Kalshi's current official series metadata.
- [ ] Verify official sports results and provenance before any future execution.
- [ ] Reconcile this branch-local report with the integration agent's canonical report.
- [ ] Review synthetic/source labels before using any historical ROI.

## Integration handoff

Issue: https://github.com/bendiggity33-byte/SaveHumanity/issues/86. No shared data, dashboard, registry, or canonical source file was modified by this pack.

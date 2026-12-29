# ROI analysis — improvements, next experiments & flagged review

_ Session: `arena/29baa8b4-savehumanity` · 2026-12-29 UTC _

## Verified snapshot

The read-only analysis used `data/savehumanity.db` SHA-256
`dd56cf124df0bd120a28f2bedb849831054994aa1612ae94c5e2eb269fb3a24c` and frozen method
`SH-ROI-ANALYSIS-v1` SHA-256 `8115af9ef3e0bf9c330be732834c79445ed0dd4471da88f29daa85946ba450ba`.
The result hash is `41725dc088bfa0c31ecf8705d06aecda15fd7ab380dae29fe867b5aace11a330`.

- 297 stored signals: 51 settled with exchange resolutions, 120 synthetic/seed excluded,
  126 unresolved/no-evidence. The settled rows cover 14 distinct games.
- Recorded DEMO closed trades: 2, stored net PnL **−$0.59**, ROI **−12.19%** on $4.84 entry cost.
- Counterfactual emitted-BET ladder replay: 10 signals, net **+$2.13**, ROI **9.01%** on $23.70 cost;
  this is not recorded account PnL.
- Normalized one-contract replay across all 51 settled emissions: net **−$1.325887**, ROI **−5.19%**.
- Counterfactual hold-to-settlement view for demo trades: 9 rows, net **+$4.696406**, ROI **22.11%**;
  it is separate from the two recorded exits and is not a second account balance.
- The best-signal table keeps the first eligible emission per ticker/side (27 rows). All 297 rows,
  including 212 later repeat emissions, remain in `data/roi_signal_ranking.csv`.
- The 144-configuration frozen grid was replayed. No configuration met the report's RANKED sample
  requirement or Bonferroni significance threshold; time-half stability is diagnostic only.

Primary report: [`reports/ROI_ANALYSIS.md`](./ROI_ANALYSIS.md). Machine-readable results:
[`data/roi_analysis.json`](../data/roi_analysis.json). Immutable run history:
[`data/roi_analysis_history.jsonl`](../data/roi_analysis_history.jsonl).

## Implemented and tested

1. Plain-English ROI formula with gross/net PnL, entry-cost denominator, and an explicitly assumed fee model.
2. Side-aware YES/NO settlement, strict entry/evidence timestamp checks, synthetic exclusion, and separate recorded/replay views.
3. First-eligible-emission deduplication for the best-signal table without deleting history.
4. Game-clustered significance diagnostics so repeated signals do not masquerade as independent evidence.
5. Strategy, league/category, market, game, gate, and UTC execution-time rankings; all 144 frozen configurations retained in JSON.
6. Optional hash-linked JSONL history with idempotent entry IDs and output hashes.
7. Offline focused tests and a secrets-free scheduled/dispatch GitHub Actions workflow.

Verification: 10 new ROI tests passed; the broader focused regression selection passed 169 tests.
An independent raw-SQL recomputation matched all 51 signal PnL rows and all 9 demo hold-to-settlement rows.
A pinned rerun reproduced all four durable files byte-for-byte and did not duplicate history.

## Queued experiments — do not promote on this snapshot

| ID | Next experiment | Why it is still open |
|---|---|---|
| ROI-N1 | Accumulate at least 30 distinct settled games, then freeze a new out-of-sample event set before comparing gate configurations. | Current sample is 14 games and repeated emissions are not independent observations. |
| ROI-N2 | Reconcile the 22 open/resting/executed DEMO positions through read-only order status and verified settlements. | Open entry cost is not current exposure and open rows are excluded from recorded ROI. |
| ROI-N3 | Verify the actual DEMO fee receipts and replace the assumed `0.07 * price * (1-price)` model if needed. | Gross and net replay are shown, but net account ROI is not claimed until fees are verified. |
| ROI-N4 | Expand verified coverage beyond the currently settled NBA sample to NFL, NCAA football, NCAA men's/women's basketball, and non-sports categories. | The committed snapshot has only NBA settled signals; no new market data was collected in this analysis run. |
| ROI-N5 | Re-run the frozen grid on identical historical and untouched out-of-sample events after new settlements arrive. | In-sample gate sweeps cannot validate a durable edge. |

## FLAGGED FOR REVIEW

- **Fee assumption:** net replay uses an assumed fee formula; recorded closed-trade PnL is read from the DB and is not fee-recomputed.
- **Small and dependent sample:** 14 distinct games, repeated ticker/side emissions, and paired legs limit statistical inference.
- **No fresh collection or authentication:** this run used only the committed DB. It did not contact Kalshi, verify live account state, or place orders.
- **Counterfactual labels:** ladder and hold-to-settlement results are research replays, never realized profit from new trades.
- **Workflow review:** `.github/workflows/roi-analysis.yml` is intentionally secrets-free and read-only; its scheduled commit-back still needs a live Actions run for operational verification. A manual dispatch on the pushed session branch returned GitHub 404 because the new workflow is not registered in the repository's default-branch Actions list; an owner-approved PR/default-branch update is required.

No real-money trading, Kalshi authentication, demo order, or new external data collection occurred in this session.

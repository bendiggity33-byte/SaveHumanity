# Session log — arena/9d216590-savehumanity

**Date:** 2026-12-25–2026-12-26 UTC

**Base:** `e9af9f13c779c3109fdff1e21ebc35d42b7ab149`

**Coordination:** [Issue #86](https://github.com/bendiggity33-byte/SaveHumanity/issues/86)

## Completed

- Reviewed open GitHub claims and avoided the canonical files owned by Issues #5, #63, and #64.
- Claimed an isolated read-only Kalshi verification/evidence scope on Issue #86.
- Added `ReadOnlyDemoClient`: exact HTTPS demo-host allowlist and GET-only request enforcement.
- Added cursor pagination, ticker dedupe, repeated-cursor protection, per-listing error isolation, and explicit truncation coverage.
- Added sanitized capture of authentication, exchange status, markets, and optional demo portfolio reads. No keys, signatures, headers, or private-key material are emitted.
- Added normalized USD prices and seconds-to-close, with mock rows labelled `SYNTHETIC_MOCK`.
- Added an optional SQLite `mode=ro` historical view for trade reasoning, ROI/rankings, gate records, aligned EV correlations, and descriptive demo-tick price/time analysis.
- Added content-addressed Windows-safe JSON, Markdown, limitations, and manifest artifacts.
- Added an isolated Actions workflow with dispatch and a narrowly scoped session-branch push trigger; it commits only this session's artifact directory.

## Verification performed

- Isolated pytest suite: **10 passed** after adding read-only series discovery and crypto-category regression coverage.
- Offline mock smoke run: 3 fictional markets, 3 priced rows, 3 parseable close times, 0 errors, 0 orders.
- Local live-mode degradation run without credentials: logged incomplete credentials and blocked TLS connections for exchange status and markets; still wrote artifacts and placed 0 orders. This is an environment limitation, not a claim about Kalshi availability.
- Existing `data/savehumanity.db` was opened read-only for inspection: 0 trades, 56 signals, 560 gate rows, 39,967 price ticks; game rows are labelled `SEED_SYNTHETIC`. No database writes were made.
- Existing suite excluding the stale-registry integrity test: **446 passed, 3 xpassed, 1 deselected**. The unfiltered run has one failure because `file_registry.json` is stale relative to both pre-existing parallel-agent files and this session's new files; the shared registry was deliberately not edited under this claim. No tracked files were changed by tests.

## Actions verification attempts

- Run `51865357264` (`kalshi-auth-check (READ-ONLY)`) completed successfully, but its shell wrapper can mask a CLI error; it is **not** counted as proof of authentication.
- Run `51865429665` (`kalshi-auth-check`, direct exit-code client) failed before the test step. Actions log download is blocked by the sandbox egress policy, so the exact error is flagged rather than guessed.
- Run `51865481743` (`sh-c3c1f71f auth-check`, direct exit-code client) completed successfully. Its CLI returns success only when `authenticated=true`; this verifies demo authentication through that independent client. It performed read-only GETs, placed no orders, and committed no files.
- The new isolated workflow initially returned 404 because GitHub only registers new dispatch workflows from the default branch. A narrowly scoped session-branch push trigger registered it.
- Isolated workflow run `51865578690` completed successfully with secrets present. Its snapshot authenticated successfully and captured 920 demo markets with 0 orders, but was explicitly `KALSHI_DEMO_LIVE_PARTIAL` because the global listing was truncated. The first snapshot included operational account/order identifiers; those artifacts were removed from the current branch and the sanitizer was strengthened to remove user/order/client-order/cursor identifiers before the next capture. No private-key or signature patterns were found.
- Targeted discovery run `51865954215` completed successfully: 3,060 unique priced markets, 144 Weather, 200 Crypto, 21 DB-derived candidate series, zero errors, and zero new orders/write attempts. Two listings remained truncated, so the capture is still partial. Pattern inspection found none of the previously forbidden operational identifier patterns; this is not a guarantee against every possible identifier.
- The read-only client now also removes `subaccount_number`, account ID/number, and account-identifier fields from sanitized payloads and errors. Two earlier live artifact sets containing that account field were removed from this branch with their manifests; earlier Git/run history may still retain them and must not be reused or published. The final live evidence must be regenerated; no new order is authorized.
- Final live run `51866263847` completed successfully at commit `aab9444`, producing evidence commit `91d3fd3`: **4,060 unique priced markets**, **400 Crypto**, **144 Weather**, 21 targeted candidates, zero errors, authenticated demo access, and zero new orders/write attempts. Global and `KXCRYPTOLEAD15M` listings remain truncated; data class is `KALSHI_DEMO_LIVE_PARTIAL`. The final branch-local artifact scan found no checked account/credential identifier patterns. Snapshot: `read_only_demo_snapshot__sh-0c1fc0ebc459fbc1.json`; manifest: `research_manifest__sh-6010f100259ca477.json`.
- Separate dashboard deployment run `51865577385` is failed, has no job steps, and its log is unavailable (`log not found`). No cause is inferred and no dashboard/shared workflow file was modified.

## Flagged for review / pending

- The final live capture is real demo data but partial. Do not claim a live demo fill or portfolio performance result from this pack; the successful independent auth check and capture are not order or performance verification. Portfolio rows are pre-existing account state, not trades created by this session.
- The local sandbox cannot reach Kalshi due TLS egress restrictions; the Actions run is the live verification channel.
- The general provenance/backtest audit remains owned by Issue #64; canonical execution safety remains owned by Issue #63.
- This pack is not a 24/7 WebSocket tracker. The short repeated REST sample is observational only; persistent streaming and official news/forecast data are still required for causal time-price and weather conclusions.
- No orders are authorized by this session. Any future execution requires the separate gated execution claim and verified official provenance.

## Change log

- Initial isolated read-only collector, report generator, tests, and Actions workflow.
- Corrected sports-series reuse, series-filter forwarding, duplicate counting, mock source labels, and live degraded-state labeling before final verification.

## 2026-12-26 correction and revalidation

- Manual read-only Actions run `52010944415` succeeded with authenticated DEMO access, `KALSHI_DEMO_LIVE_PARTIAL`, 4,013 captured market rows, zero request errors, and zero orders/write attempts. The run URL is https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52010944415.
- Audit correction: the earlier field-presence metric called all 4,013 rows “priced,” but only 1,748 had any nonzero price; 2,265 were zero/unpriced. Earlier “unique priced markets” counts in this log are historical labels, not the corrected coverage metric.
- Audit correction: raw pre-existing demo balance, position, and resting-order payloads had been embedded in branch-local artifacts. Those raw copies and their superseded reports/manifests were removed from the current branch; sanitized replacements retain capture timestamps and market/historical research. Older Git/run history may still contain raw account state and must not be published or reused.
- The collector now records only the signing algorithm label, reduces portfolio responses to returned-row counts, distinguishes mock state, and applies publication sanitization again at artifact-write time. It does not infer a legacy key type.
- Isolated regression suite after the corrections: **13 passed**. No canonical/shared file or database was modified and no order was authorized or placed.
- Added an optional targeted repeated-REST tick mode for `KXNBAGAME`, `KXNFLGAME`, `KXHIGH`, and `KXCRYPTOLEAD15M`. It uses exact series only, one page per series per capture, no global listing, and no portfolio position/order reads. Repeated mode is explicitly partial and retains capture epoch/seconds-to-close for descriptive price/time analysis. Offline fake-client regression coverage brought the isolated suite to **14 passed**; live tick verification is completed below.

## 2026-12-26 targeted tick verification and final handoff

- Commit `2709207` corrected targeted provenance and CLI validation: exact series are labelled `explicit_cli`, unused position/order URLs are omitted, targeted-only mode does not read positions/orders, conflicting flags are rejected, and setup errors are preserved once. Isolated regression suite: **19 passed**. A fresh mock smoke produced 3 fictional markets, 0 errors, 0 orders, and left the SQLite file hash unchanged.
- Targeted live run **52012257083** succeeded (job `160817137426`; evidence commit `a5b3f3d`): https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52012257083. The snapshot `research/arena-9d216590/artifacts/read_only_demo_snapshot__sh-3f9ca252b194995d.json` records Ed25519 demo authentication, **3 captures**, **852 tick rows**, **284 unique markets**, **3 distinct capture epochs**, 145 nonzero-price and 139 zero/unpriced markets, `complete_universe: false`, zero errors, `orders_placed: 0`, and `write_methods_attempted: []`. It performed no position/order reads; raw-account marker scans were negative and manifest hashes validated. Report: `TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__sh-4086b1e5a970227f.md`; manifest: `research_manifest__sh-e8f38d25bde44a26.json`.
- Full live run **52012338568** succeeded (job `160817407114`; evidence commit `4e5cb26`): https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52012338568. Snapshot `read_only_demo_snapshot__sh-8d3468186f78aca1.json` records **4,008 unique markets**, **1,747 nonzero-price**, **2,261 zero/unpriced**, 26 duplicate rows removed, one truncated listing, zero errors, Ed25519 demo authentication, and zero orders/write attempts. Portfolio output contains returned-row counts only (100 event + 151 market position rows and 8 resting-order rows), explicitly pre-existing demo state rather than session performance. Report: `TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__sh-a753ce1117398055.md`; manifest: `research_manifest__sh-82101a0630b6b3a7.json`. Hash and selected raw-marker audits passed.
- The short targeted sample had **4 of 145 priced tickers with first-to-last price changes** (`KXNFLGAME-26DEC26CININD-CIN`, `KXNFLGAME-26DEC26CININD-IND`, `KXNFLGAME-26DEC27NENYJ-NYJ`, and `KXNFLGAME-27JAN02KCLAC-LAC`) and no reliable (n>=10) price/time relationships. Its three-point descriptive output is inconclusive, not evidence of causation or a trading signal; the report retains the individual values and correlations for review. Persistent streaming, official news/forecast revisions, official sports provenance, and a separately authorized execution scope remain required.
- Issue #86 remains open for integration review. No canonical/shared file, database, dashboard, registry, master-links document, or order was modified or authorized by this work. Older Git/Actions history may retain superseded raw-account exposure; staged cleanup is not historical certification.

## 2026-12-26 read-only boundary hardening

- Commit `e5759ab` added defense in depth to `ReadOnlyDemoClient`: normal requests, direct `_request_once` calls, and supplied transports all reject non-GET or body-bearing requests before the underlying transport runs. Offline isolated suite: **20 passed**. Broader suite with only the known stale-registry test deselected: **446 passed, 3 xpassed, 1 deselected**.
- Live full run **52013598295** succeeded (job `160821425313`; evidence commit `62ce8d7`): https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52013598295. Snapshot `read_only_demo_snapshot__sh-9deddbbfd0a647b6.json` records 4,003 unique markets, 1,779 nonzero-price and 2,224 zero/unpriced markets, 26 duplicate rows removed, one truncated listing, Ed25519 demo authentication, zero errors, and zero orders/write attempts. Manifest `research_manifest__sh-3b1d1ff2054d981b.json` hashes validated; selected raw-account markers were absent.
- A recursive audit of every retained #86 JSON artifact found no credential/account/order identifier keys or raw balance/position payload fields. This is a pattern/key audit, not a guarantee against every possible identifier or historical Git/Actions exposure.

## 2026-12-26 publication allowlist hardening

- Commit `14245e8` replaced shallow evidence copying with explicit public field allowlists for markets, repeated ticks, listing statistics, coverage, URLs, and legacy nested payloads. Unknown top-level fields and raw listing rows are dropped; sensitive text is redacted without truncating historical reasoning. The regression suite now has **21 passed**, and the broader suite remains **446 passed, 3 xpassed, 1 deselected**.
- Live full run **52014101400** succeeded (job `160823024330`; evidence commit `a43c401`): https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52014101400. Snapshot `read_only_demo_snapshot__sh-c83c13c75f198416.json` retains 4,003 market rows and 56 historical signals, records Ed25519 demo authentication, zero errors, and zero orders/write attempts. Recursive sensitive-key and selected marker scans were negative; manifest `research_manifest__sh-416ee3f0aa39e8ca.json` hashes validated. Report: `TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__sh-ce1d272637e15f23.md`.

## 2026-12-26 workflow input hardening

- Commit `81a6984` removed direct dispatch-input interpolation from the targeted shell step. `repeat_captures` and `repeat_delay_s` now arrive through quoted environment variables. CLI and direct collector validation bound samples to 1–20 captures and finite 0–60 second delays. Isolated suite: **26 passed**; broader suite: **446 passed, 3 xpassed, 1 deselected**. Mock smoke retained 3 fictional markets, zero errors/orders, and an unchanged DB hash.
- Targeted live run **52014316957** succeeded (job `160823714765`; evidence commit `e974fc4`): https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52014316957. Snapshot `read_only_demo_snapshot__sh-9762196ea1de14f4.json` records **837 ticks**, **279 unique markets**, **3 distinct epochs**, explicit CLI provenance, Ed25519 demo authentication, zero errors, and zero orders/write attempts. Manifest `research_manifest__sh-df13fbafa1e40433.json` hashes and selected raw-marker scans passed. A local quoted-input injection test exited 2 and created no marker file or network capture.

## 2026-12-26 repeated-capture audit metadata

- Commit `042417b` added per-capture timestamps, authentication/error/row counts, capture IDs on every tick, first/last capture window, captures-with-rows, empty-capture count, and distinct-epoch coverage. Empty responses are explicitly counted; zero rows are not treated as proof of absence. Focused suite: **27 passed**.
- Targeted live run **52014547977** succeeded (job `160824455506`; evidence commit `171feb3`): https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52014547977. Snapshot `read_only_demo_snapshot__sh-780b97f9d6f2c264.json` contains three metadata records, capture IDs 1–3, **837 ticks / 279 markets / 3 epochs**, zero empty captures, zero errors, and zero orders/write attempts. Manifest `research_manifest__sh-6e829c3fe4d577bb.json` hashes and selected raw-marker scans passed. Report: `TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__sh-2616166a635f01a1.md`.

## 2026-12-26 final review and presentation checkpoint

- Commit `fd219f3` explicitly flags the standing gate wording discrepancy: the request says **up to 75%**, while the existing implementation describes **>=75% (8/10)**. No gate policy was changed; integration/safety owners retain resolution. Commit `228932f` adds a per-capture audit table and separate first/last UTC fields to the repeated-tick report. Focused suite: **27 passed**; broader suite: **446 passed, 3 xpassed, 1 deselected**.
- Final full live run **52014679191** succeeded (job `160824885746`; evidence commit `a134d1c`): https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52014679191. Snapshot `read_only_demo_snapshot__sh-ebdfd5942222ec69.json` records **4,003 markets**, 1,780 nonzero-price and 2,223 zero/unpriced, 26 duplicates removed, one truncated listing, 56 historical signals, Ed25519 demo authentication, zero errors, and zero orders/write attempts. Report `TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__sh-1720bf36ec66ddb1.md` and limitations `RESEARCH_LIMITATIONS__sh-4697ffeed3700a4f.md` contain the gate flag; manifest `research_manifest__sh-22089b1daa6440c4.json` hashes and selected raw-marker scans passed.
- Final targeted live run **52014814939** succeeded (job `160825332602`; evidence commit `c46566d`): https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52014814939. Snapshot `read_only_demo_snapshot__sh-fcb3ab997addf8e6.json` records **832 ticks / 279 markets / 3 epochs**, capture IDs 1–3, three metadata records, 150 nonzero-price and 129 zero/unpriced markets, zero empty captures, zero errors, and zero orders/write attempts. Report `TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__sh-73241453c4b278de.md` includes the capture audit table and gate flag; manifest `research_manifest__sh-ea6f3747a93f9d7d.json` hashes and selected raw-marker scans passed.
- Issue #86 remains open for integration review. The short tick sample is not a persistent stream or causal trading signal; official sports provenance and a separately authorized execution scope remain absent. No canonical/shared file, database, dashboard, registry, master-links document, or order was modified or authorized. Older Git/Actions history may retain superseded raw-account exposure; staged cleanup is not historical certification.

## Continuation: historical audit safeguards and descriptive analysis

- Commit `85121e8` added a read-only aggregate gate audit with per-signal pass fraction and hard-gate status. Live run **52195414728** succeeded (evidence `9860558`): https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52195414728. The 56 historical signals all have a hard-gate failure; **21** meet the observed numeric 75% fraction but remain `REJECT`, and all 21 also fail a hard gate. PROVENANCE failed 56/56 and RISK_LIMITS failed 35/56. No decision was recomputed or promoted.
- Commit `f0bf110` added structural time-price coverage, unique-timestamp handling, observation spans, duplicate/negative/invalid-row accounting, reliable-first bounded display, and full-set aggregate summaries. Live run **52195900216** succeeded (evidence `d5e89a0`): https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52195900216. The DB contains **39,868** demo-labelled ticks and **9,950** structurally eligible series; **9,497** are constant-price/undefined-correlation, **453** have defined correlations, **0** are reliable, **25** are displayed, and **9,925** are explicitly omitted by the cap. Thirty-five negative seconds-to-close rows were excluded. These are descriptive data-quality findings, not trading evidence.
- Commit `88348a8` added Wilson 95% win-rate intervals, mean/median per-trade ROI, and ROI standard error to event/strategy rankings. Live run **52196161208** succeeded (evidence `2962f98`): https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52196161208. The current DB has **zero trades**, so no ROI leader or verified performance is claimed; synthetic report-render tests cover the new columns.
- Ownership review identified semantic overlap with the general audit claimed by **Issue #64**. Work was paused in that area. Commit `59aeb78` adds an explicit `DESCRIPTIVE_HISTORICAL_ROWS_NOT_VERIFIED_DEMO_PERFORMANCE` scope, `provenance_verified=false`, and `inference_ready_series=0`, plus a report link to #64. Final live run **52196407160** succeeded (evidence `dd316cb`): https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52196407160. Snapshot `read_only_demo_snapshot__sh-b2e0ace76043fac0.json`, report `TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__sh-0431f0728ecfba56.md`, limitations `RESEARCH_LIMITATIONS__sh-ded7a6c2d5371919.md`, and manifest `research_manifest__sh-257cd858e45c9edc.json` passed hash/privacy audits with zero orders/write attempts. The integration request is to reconcile these descriptive branch-local calculations with #64; no #64 files were modified.
- Final focused suite: **31 passed**. Broader suite: **446 passed, 3 xpassed, 1 deselected** (known stale-registry test). No canonical/shared output, database, dashboard, registry, master-links document, or order was modified or authorized.

## Publication and network hardening checkpoint

- Expanded the branch-local artifact verifier to fail closed on content-address mismatches, broken manifest role/hash links, unreferenced artifacts, duplicate or non-finite JSON values, unsafe/nested/symlink/unexpected files, Windows case collisions, oversized files, and nonzero order/write/account-state invariants. Safe boolean balance-receipt metadata remains explicitly allowed; raw balances and payloads remain forbidden.
- Hardened the real read-only network transport with exact request/response URL validation, redirect rejection before a second request, final-host checks, bounded response reads, and HTTP error-body withholding. Injected mock transports retain the same GET-only and URL guards.
- Added regression coverage for redirect/credential forwarding, unsafe paths, response-host changes, manifest tampering, malformed JSON, unexpected files, and write-attempt redaction. Focused suite: **40 passed**. Broader suite: **446 passed, 1 deselected, 3 xpassed**.
- Clean mock end-to-end capture with the existing DB opened read-only produced four verified artifacts and **zero findings**; the DB SHA-256 was unchanged. An intentional unknown `run.json` in an artifact directory was rejected, confirming the new unexpected-file guard. No live capture or order was performed for this checkpoint; Actions verification will be recorded in the Issue #86 handoff after dispatch.

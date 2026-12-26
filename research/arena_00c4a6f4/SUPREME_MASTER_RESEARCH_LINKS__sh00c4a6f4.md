# SUPREME MASTER RESEARCH LINKS

## SaveHumanity — isolated price archive & operational evidence

**Session:** `arena/00c4a6f4-savehumanity` · **claim:** [#141](https://github.com/bendiggity33-byte/SaveHumanity/issues/141) · **base:** `7dd31e59524991a3ec1b5497316fd2d98678e063` · **status:** needs review / integration handoff (shared registry only).

This is the session-local master index. It does not replace or edit the repository-wide [SUPREME_MASTER_RESEARCH_LINKS.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/SUPREME_MASTER_RESEARCH_LINKS.md), which is owned by the integration agent. All links below to this session use the branch explicitly so they remain accessible before merge. New filenames are Windows-safe and include `sh00c4a6f4`; generated daily archive filenames additionally contain the full SHA-256 of their compressed bytes.

## 1. Deliverables and source

| Resource | GitHub link | Purpose |
|---|---|---|
| This master index | [research/arena_00c4a6f4/SUPREME_MASTER_RESEARCH_LINKS__sh00c4a6f4.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/00c4a6f4-savehumanity/research/arena_00c4a6f4/SUPREME_MASTER_RESEARCH_LINKS__sh00c4a6f4.md) | Coordination and handoff index |
| Archive, audit, verify, copy-prune and restore | [archive__sh00c4a6f4.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/00c4a6f4-savehumanity/research/arena_00c4a6f4/archive__sh00c4a6f4.py) | Stdlib-only implementation; source SQLite opened read-only |
| Dashboard generator | [dashboard__sh00c4a6f4.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/00c4a6f4-savehumanity/research/arena_00c4a6f4/dashboard__sh00c4a6f4.py) | Dependency-free static HTML; projection and trade surfaces are not mixed |
| Published dashboard source | [docs/arena_00c4a6f4/index__sh00c4a6f4.html](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/00c4a6f4-savehumanity/docs/arena_00c4a6f4/index__sh00c4a6f4.html) | Download/open; after integration the Pages URL is listed below |
| Read-only operations snapshot | [operations_snapshot__sh00c4a6f4.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/00c4a6f4-savehumanity/research/arena_00c4a6f4/operations_snapshot__sh00c4a6f4.json) | Real DB evidence, source hash, UTC days, quality and Git size |
| Real archive manifest | [archive_manifest__sh00c4a6f4.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/00c4a6f4-savehumanity/research/arena_00c4a6f4/archive_manifest__sh00c4a6f4.json) | Partition filenames, compressed/raw/row hashes, counts and provenance |
| Offline regression tests | [test_sh00c4a6f4__archive.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/00c4a6f4-savehumanity/tests/test_sh00c4a6f4__archive.py) | UTC boundaries, corruption, backfill, copy-prune, restore, HTML escaping |
| GitHub Actions workflow | [sh00c4a6f4__price_archive.yml](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/00c4a6f4-savehumanity/.github/workflows/sh00c4a6f4__price_archive.yml) | Daily archive, 90-day Actions artifact and optional/daily prerelease |
| GitHub prerelease (real data) | [sh00c4a6f4-price-ticks-2026-12-26](https://github.com/bendiggity33-byte/SaveHumanity/releases/tag/sh00c4a6f4-price-ticks-2026-12-26) | Public, content-addressed gzip JSONL and hashed manifest/dashboard assets |
| Direct archive asset | [price_ticks_2026-12-26__sh00c4a6f4__1baadc61b5bc9f70af6390f5c69fe6a7cbe081fac4b2697e7ab3f4cecddf60aa.jsonl.gz](https://github.com/bendiggity33-byte/SaveHumanity/releases/download/sh00c4a6f4-price-ticks-2026-12-26/price_ticks_2026-12-26__sh00c4a6f4__1baadc61b5bc9f70af6390f5c69fe6a7cbe081fac4b2697e7ab3f4cecddf60aa.jsonl.gz) | 13,650,586 bytes; full SHA-256 in filename |
| Verified archive workflow run | [Actions run 52014581410](https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52014581410) | All 9 steps succeeded, including source verification and release publication |
| Integration pull request | [PR #173](https://github.com/bendiggity33-byte/SaveHumanity/pull/173) | Branch-local deliverables and registry handoff |
| Canonical dashboard | [GitHub Pages root](https://bendiggity33-byte.github.io/SaveHumanity/) | Existing main trading/research dashboard; separate from this operations surface |
| Canonical trade report | [TRADE_ANALYSIS_STRATEGY_RESEARCH.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md) | Main strategy/ROI surface; this scope does not calculate ROI or claim fills |
| Canonical scientific method | [SCIENTIFIC_METHOD.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/SCIENTIFIC_METHOD.md) | Existing strategy hypothesis and falsification criteria |
| Central coordination | [Issue #25](https://github.com/bendiggity33-byte/SaveHumanity/issues/25) · [integration #5](https://github.com/bendiggity33-byte/SaveHumanity/issues/5) · [registry owner #106](https://github.com/bendiggity33-byte/SaveHumanity/issues/106) | Shared outputs and registry are integration-owned |

**Pages publication after integration:** `https://bendiggity33-byte.github.io/SaveHumanity/arena_00c4a6f4/index__sh00c4a6f4.html`. This URL is intentionally not claimed live until the branch is merged and the Pages workflow publishes it; the branch HTML and release asset are available independently.

## 2. Real evidence and safety boundaries

- Canonical SQLite snapshot at base `7dd31e5`: **573,413 ticks**, **26,228 distinct tickers**, **573,155 `kalshi_demo`**, **258 synthetic/seed rows**, **0 prune-eligible rows** at a 7-day retention cutoff on 2026-12-26. Database size: **89,350,144 bytes** (Git warning threshold exceeded; hard limit 100,000,000 bytes).
- Source database SHA-256: `c94e9103996a07faa9f992a5e2956f5523815b9e414c9cc39b944b60f7fad27e`.
- All archived rows are preserved with their original `id`, `ticker`, `ts`, `seconds_to_close`, bid/ask/mid/last prices and source. Open-day archives are labeled `open`; closed UTC days are required for pruning. The real archive is **13,650,586 bytes** compressed; SHA-256 `1baadc61b5bc9f70af6390f5c69fe6a7cbe081fac4b2697e7ab3f4cecddf60aa`. The same 573,413 rows were restored to a fresh SQLite database and verified against the archive. A real copy-only prune run found 0 eligible rows, retained all 573,413 rows, and verified all 26 non-price tables and SQLite integrity without modifying the source.
- The archive scope never places orders, never opens the source database for writing, and never edits the canonical ledger, trades, reports, dashboard, registry or master links. The read-only audit reports 10 stored trade rows (2 `closed`, 8 `resting`) only as context; it does **not** assert those are verified fills or profitable trades.
- Read-only Kalshi DEMO authentication was dispatched first using GitHub Actions secrets `KALSHI_KEY_ID` / `KALSHI_PRIVATE_KEY`: [run 52011462894](https://github.com/bendiggity33-byte/SaveHumanity/actions/runs/52011462894), job `auth-check` succeeded. The workflow exits non-zero if secrets are absent or signed GETs fail; it calls exchange status and portfolio balance only. Raw log retrieval from this sandbox returned `EOF`, so only the job/step success and workflow source are cited. No order was placed by this scope.
- GitHub Projects v2 repository discovery returned an empty project list; project creation is forbidden for the integration token (evidence: [#36](https://github.com/bendiggity33-byte/SaveHumanity/issues/36)). Issues remain the coordination fallback. The sandbox also cannot list repository secrets (HTTP 403); the Actions read-only job is the evidence for secret presence, not a secret listing. GitHub API rate limiting was also observed after successful publication; Git operations and local verification continued.
- Offline regression suite: **16 tests** covering deterministic archives, UTC boundaries, corruption, path traversal, backfills, copy-prune safety, external archive directories, restore conflicts and dashboard separation.

## 3. Reproduce (stdlib only)

```bash
python -m unittest discover -s tests -p 'test_sh00c4a6f4__*.py' -v
python -m research.arena_00c4a6f4.archive__sh00c4a6f4 audit \
  --db data/savehumanity.db --as-of 2026-12-26 --retain-days 7 \
  --output /tmp/sh00c4a6f4-operations.json
python -m research.arena_00c4a6f4.archive__sh00c4a6f4 archive \
  --db data/savehumanity.db --as-of 2026-12-26 --include-today \
  --output /tmp/sh00c4a6f4-archives
python -m research.arena_00c4a6f4.archive__sh00c4a6f4 verify \
  --manifest /tmp/sh00c4a6f4-archives/manifest__sh00c4a6f4.json \
  --db data/savehumanity.db
python -m research.arena_00c4a6f4.dashboard__sh00c4a6f4 \
  --snapshot /tmp/sh00c4a6f4-operations.json \
  --manifest /tmp/sh00c4a6f4-archives/manifest__sh00c4a6f4.json \
  --output /tmp/sh00c4a6f4-dashboard.html
```

**Copy-only retention (never overwrites the source):**

```bash
python -m research.arena_00c4a6f4.archive__sh00c4a6f4 prune-copy \
  --db data/savehumanity.db --manifest /path/to/closed-day-manifest.json \
  --as-of 2026-12-26 --retain-days 7 --output /tmp/hot-copy.db
python -m research.arena_00c4a6f4.archive__sh00c4a6f4 restore \
  --manifest /path/to/manifest.json --base /tmp/hot-copy.db \
  --output /tmp/restored.db
```

`prune-copy` refuses if an eligible closed day is missing, if a historical partition changed, if non-price tables differ, if retained ticks differ, or if the output already exists. It `VACUUM`s only the new copy. The integration owner must explicitly decide whether to replace the shared DB; this scope does not do so. If you download the manifest from Git and archives from the release into a different directory, add `--archive-dir /path/to/downloads` to `verify`, `restore`, or `prune-copy`.

## 4. Flagged for review / integration handoff

1. **Shared registry:** the global integrity test compares `file_registry.json` to every file in the checkout. New isolated files are intentionally not added to that shared registry while [#106](https://github.com/bendiggity33-byte/SaveHumanity/issues/106) owns regeneration. The integration owner should regenerate it after this branch’s files are accepted; this scope verifies that the only fresh-registry differences are its own new paths.
2. **Git size:** the canonical DB is 89.35 MB and prior PR #99 documented a 100 MB push failure. The archive is lossless, but the shared DB remains unchanged; integration must apply a verified pruned copy when eligible days exist. Today’s snapshot has no eligible days.
3. **Pages:** the existing Pages workflow publishes from `main`; this branch’s unique HTML is shareable through GitHub and the prerelease now. The subpage URL is marked pending until integration.
4. **Release retention:** GitHub Releases are the durable public archive; Actions artifacts are a 90-day secondary copy. If a release upload fails, the workflow logs the failure and the artifact remains available.
5. **Open questions:** How quickly does the hot DB approach 100 MB? How often do late/backfilled ticks change a closed day? Which sources produce duplicate `(ticker,ts)` rows? The archive preserves all rows and records those findings instead of silently dropping them.
6. **Naming:** existing importable/shared filenames are not renamed by this scope; doing so would break other agents’ imports and links. All new files carry the session identifier, and generated archive filenames carry the full content SHA-256.
7. **Live trading / WebSocket:** this scope did not send orders or probe WebSocket. The canonical trading defects and live tracking are claimed elsewhere; no trade is asserted as verified from this archive. GitHub cron is best-effort, not a 24/7 uptime guarantee.

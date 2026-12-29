# PROVENANCE INPUT ARCHIVE — `sh_a46ec4f9`

- **Source DB:** `data/savehumanity.db` (read-only; SHA-256 unchanged: **True**)
- **Snapshot:** `1798437236.3664508`
- **Archive:** `data/provenance_input_archive__sh_a46ec4f9.jsonl`
- **Archive SHA-256:** `5c42049dbb4d9d46932eb2daf69ce7e175ad9135cd28987464cfaef704b84842`
- **Records:** **9,344**
- **Verification:** **True** (9,344 rows; bad row lines: none)

## Archived tables

| Table | Rows |
|---|---:|
| `games` | 30 |
| `ingestions` | 53 |
| `injuries` | 20 |
| `markets` | 3,364 |
| `players` | 60 |
| `price_ticks` | 5,775 |
| `team_stats` | 42 |

## Scope and limitations

Current retained ingestions, games, team stats, players, injuries, signal-relevant markets, and their relevant price ticks.

- This archive preserves currently retained rows only; it cannot reconstruct overwritten historical rows.
- Price-tick rows are hashed as raw rows but are not assigned an invented ingestion retrieval time or batch hash.
- Source URLs are sanitized to scheme/host/path; no credentials or query tokens are exported.
- The canonical DB was opened read-only and its SHA-256 was unchanged during export.

## SUGGESTIONS & IMPROVEMENTS

1. Keep this archive beside future signal audits so current retained inputs can be reproduced without relying on temporary workflow storage.
2. Add immutable raw-payload storage or row-level hashes for players, games, and markets; a timestamp alone is not row-level proof.
3. Do not describe this archive as recovery of overwritten history. Re-ingest verified sources and archive each future batch before upserts can discard prior rows.
4. Re-run `verify_archive()` after every export and preserve unsuccessful/tampered exports as audit evidence.

## FLAGGED FOR REVIEW

- No network calls, credentials, orders, settlements, or real-money actions were performed.
- The archive contains sanitized source links and database rows, not raw external payload blobs.
- Verification proves internal archive integrity, not the truth or completeness of the original external feeds.

## Verification command

```bash
python3 savehumanity/provenance_archive__sh_a46ec4f9.py --verify
```

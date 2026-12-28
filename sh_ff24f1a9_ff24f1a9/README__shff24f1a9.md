# Session arena/ff24f1a9 — time-price / weather / gate-ablation research pack

Claim: https://github.com/bendiggity33-byte/SaveHumanity/issues/261
Branch: `arena/ff24f1a9-savehumanity` · Namespace: `sh_ff24f1a9` · Date: 2026-12-28

## What this pack does (read-only, no orders, no secrets)

| File | Purpose |
|---|---|
| `analysis__shff24f1a9.py` | Pure functions: tradable-quote filter, per-ticker time×price stats (vol/√h, lag-1 autocorr, ≥$0.10 steps), seconds-to-close convergence bins, weather revision→price event study with lag windows, 8-of-10 gate ablation + hard-gate audit, 1-unit staking MARK audit, daily slate builder (price USD + seconds-to-close), trade rankings, open questions, category backfill (one transaction). |
| `run_research__shff24f1a9.py` | CLI. Default: read-only DB → `reports/SESSION_2026-12-28__shff24f1a9__TIME_PRICE_GATES_SLATE.md` + `artifacts__shff24f1a9.json`. `--backfill-categories` applies the category UPDATE and writes `category_backfill_audit__shff24f1a9.json` (DB sha256 before/after). |
| `live_snapshot_2026-12-28__shff24f1a9.json` | Public Kalshi DEMO GET evidence (KXNBAGAME BOS/POR, NYK/PHX + NCAA placeholder-quote examples), retrieved ≈2026-12-28T06:33Z via fetch tool (sandbox TLS blocked). Re-fetchable from `source_url`. |
| `category_backfill_audit__shff24f1a9.json` | Audit of the 11,411-row category update with title evidence and DB hashes. |
| `artifacts__shff24f1a9.json` | Full machine payload behind the session report. |

Tests: `tests/test_ff24f1a9_time_price_gates.py` (8 tests, synthetic in-memory DB).

## Headline findings (see report for tables)

1. **Placeholder quotes dominate stored ticks:** only 5,315/36,181 ticks (14.7%) are tradable (0<bid≤ask<1, spread≤$0.20); 4,242 `price_moves` ≥$0.10 are mostly quote-placeholder artefacts (3,804 NO_NEWS_FOUND). Jump/news attribution must filter first.
2. **Gate funnel:** 193 signals → 5/10:8, 6/10:62, 7/10:74, 8/10:41, 9/10:7, 10/10:1; 12 BETs. **Zero always-hard violations** among BETs. 11 Dec-26 slate BETs fail today's AGREEMENT gate — it became slate-hard *after* that incident (motivated by trade #1, disagreement 0.52); flagged post-hoc, not as live violations.
3. **Staking unproven:** all 12 BETs are 0.25-unit Low tier; settlements in DB = 0. MARK-to-last-tick values are diagnostics, never settlement ROI.
4. **Weather data is SEED-only:** 18 revisions, all SEED_SYNTHETIC; 0 actuals; 120 Weather markets exist in DB. Live NWS ingestion is the blocking build.
5. **9-of-10 props blocked:** `player_game_stats` = 0 rows. No official game logs yet → no parlay legs can be evidenced.
6. **Categories repaired:** 'Other' 11,500 → 161 markets via title-verified categorizer extensions (KXUSD→Finance (FX), KXTEMP→Weather, snow suffix, Billboard Mexico, Truflation, etc.) + one-transaction backfill. Remaining 161 = ambiguous small leagues + KXQUICKSETTLE joke series (pinned Other by sh_6cc22927) — flagged, not guessed.

Reproduce: `python sh_ff24f1a9_ff24f1a9/run_research__shff24f1a9.py`

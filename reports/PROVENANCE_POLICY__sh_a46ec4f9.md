# TRADE ANALYSIS & STRATEGY RESEARCH — Provenance Policy Research (`sh_a46ec4f9`)

- **Claim:** GitHub Issue #311
- **Branch:** `arena/a46ec4f9-savehumanity`
- **Snapshot:** `2026-12-28T05:53:56.366451+00:00` (latest stored event time)
- **Source DB:** `data/savehumanity.db` — opened with SQLite `mode=ro`
- **Preregistration:** `strategies/prereg_provenance_tierb_demo__sh_a46ec4f9.json` (`sha256=d318a3a37144f0c9df713e9fe5a34ba3c1e9052630164379d2cc3068602902de`)
- **Status:** `FROZEN_PROPOSAL_NOT_AUTHORIZED`; emitting=`False`; execution_enabled=`False`
- **Orders placed:** 0. No credentials, network calls, real-money path, or settlement changes.

## Executive finding

The stored database contains **193 signals**: **104 sports-profile** signals (0 stored PROVENANCE passes) and **89 market-slate signals** (89 stored PROVENANCE passes). The conservative Tier-B sports screen leaves **0 newly unlocked candidates**; 104 sports signals remain blocked or unassessable.

The older blanket statement that every real input is blocked is therefore not supported by this snapshot: the market-slate path already has stored provenance passes. Those passes are **not** evidence that the sports full-game path has official schedule, player, injury, and advanced-stat inputs. The frozen proposal keeps those paths separate and remains non-emitting.

## Source inventory

| table | rows | verified | fresh | Tier-A | Tier-B | demo | synthetic |
|---|---|---|---|---|---|---|---|
| `games` | 30 | 24 | 0 | 0 | 0 | 24 | 6 |
| `team_stats` | 42 | 30 | 42 | 0 | 30 | 0 | 12 |
| `players` | 60 | 0 | 60 | 0 | 0 | 0 | 60 |
| `injuries` | 20 | 0 | 0 | 0 | 0 | 0 | 20 |
| `markets` | 33,472 | 27,529 | 4,806 | 0 | 0 | 33,464 | 8 |

`verified` means an exact ingestion match plus a recognized non-synthetic source and hash evidence; it does **not** mean Tier-A official sports provenance (demo-event rows can be verified demo evidence). `fresh` applies the table-specific SLA at the snapshot timestamp. Batch-only hash linkage is shown in the JSON inventory and is not silently treated as row-level hashing.

## Signal provenance audit

| path | signals | stored PROVENANCE pass | Tier-A game inputs OK | Tier-B game inputs OK | Tier-B full provenance OK | potential unlock |
|---|---|---|---|---|---|---|
| sports | 104 | 0 | 0 | 0 | 0 | 0 |
| market-slate | 89 | 89 | separate profile | not redefined | not applicable | 0 (proposal excludes this path) |

The time-aware market-slate ratings screen reproduced **44/89** signals from currently retained rows; **45** were not reconstructable because earlier ratings were overwritten or not retained. This is a durability limitation, not a claim that the stored passes were invalid. A current quote row that postdates a signal is never used as a lookahead substitute.

### Leading blocking reasons (Tier-B sports screen)

| reason | signals |
|---|---|
| schedule source tier SYNTHETIC is not eligible | 104 |
| schedule/game row lacks exact verified ingestion | 104 |
| schedule input is stale or missing | 96 |
| injury batch kind missing/invalid for Jamie Example 25 | 65 |
| injury batch kind missing/invalid for Robin Sample 1 | 65 |
| injury row lacks verified row hash/batch for Jamie Example 25 | 65 |
| injury row lacks verified row hash/batch for Robin Sample 1 | 65 |
| injury tier SYNTHETIC for Aurora Aces is not eligible | 65 |
| injury tier SYNTHETIC for Empire Statesmen is not eligible | 65 |
| missing player-stat rows for Aurora Aces | 60 |
| missing player-stat rows for Empire Statesmen | 60 |
| missing team statistics for Aurora Aces | 60 |
| missing team statistics for Empire Statesmen | 60 |
| current injury rows are missing for one or both teams | 39 |
| missing player-stat rows for Mountain Lions | 13 |
| missing player-stat rows for Summit Peaks | 13 |
| missing player-stat rows for Great Lakes Whitecaps | 12 |
| missing player-stat rows for Harbor City Tides | 12 |
| missing player-stat rows for Lakeside Otters | 12 |
| missing player-stat rows for Pacific Current | 12 |

## Frozen proposal and decision rule

The preregistration is a **research proposal only**. It permits evaluation of explicitly labelled, hash-linked ESPN Tier-B inputs in a future separate sports research profile, but requires a complete input set, 0.25-unit cap, demo-only execution controls, read-only authentication before any future execution, duplicate-order prevention, and verified settlement. It does not alter the existing Tier-A sports gate, the market-slate profile, any historical signal, or any order.

**Recommendation:** DO NOT ACTIVATE Tier-B execution on this snapshot. The sports-profile inputs remain blocked; keep the proposal non-emitting and complete verified feeds first.

## SUGGESTIONS & IMPROVEMENTS

1. **Keep Tier-B non-emitting until complete inputs exist.** ESPN standings alone lacks the advanced statistics, player batches, and real injury evidence required by the full sports profile.
2. **Strengthen batch linkage before any emitting version.** Players, games, and markets do not all carry row-level payload hashes; require an explicit schema migration or immutable batch manifest rather than assuming a timestamp proves every row.
3. **Measure source disagreement before policy activation.** Compare ESPN and official finals on identical completed games, with at least 30 settled out-of-sample events per proposed strategy, and preserve null results.
4. **Audit the market-slate profile independently.** Its stored provenance passes are real stored evidence, but they must not be cited as official sports provenance or used to justify loosening the sports hard gate.
5. **Retain the no-trade default.** Any future activation requires a new emitting preregistration, owner approval, read-only Kalshi DEMO auth, and duplicate-order reconciliation.

## FLAGGED FOR REVIEW

- No network request, credential read, authentication call, order, cancellation, or settlement was performed.
- Stored PROVENANCE gate outcomes are historical evidence; recomputed screens use inputs available at each signal timestamp and do not rewrite those outcomes.
- A current markets row that postdates a signal is not treated as a historical quote; that signal remains unassessable/blocked rather than being backfilled with lookahead.
- Some historical inputs were overwritten or not retained in the current tables. A failed reconstruction is labelled not reproducible, not as proof that the original stored gate failed.
- This is a provenance screen, not an ROI, calibration, or settlement study. No verified final-score outcome dataset was used.
- Source tiers are based on explicit source/host labels; unknown sources remain UNVERIFIED.

## Verification and checkpoint

- DB SHA-256 before: `e98d3e7b5874d07911b81fe5ed01423148b0f5233d45c801573f9666fcbfea92`
- DB SHA-256 after:  `e98d3e7b5874d07911b81fe5ed01423148b0f5233d45c801573f9666fcbfea92`
- Read-only hash unchanged: **True**
- Re-run: `python3 savehumanity/provenance_policy__sh_a46ec4f9.py`
- Tests: `python3 -m pytest tests/test_provenance_policy__sh_a46ec4f9.py -q`

---
*Offline, demo-only research. No performance or profitability claim is made without verified outcomes.*

# SESSION LOG — arena/eab5d488-savehumanity (2026-12-29)

## Task (user)
"We need to turn our ROI analysis and make it simple to understand and way to reproduce the results and rank best signals by ROI."

## What was delivered

| Piece | Path |
|---|---|
| Generator (stdlib-only, read-only DB) | `savehumanity/roi.py` (run: `python -m savehumanity.roi`) |
| Human report (60-second explainer + worked example + tables) | `reports/ROI_SIMPLE.md` |
| Machine-readable output (all rows + fingerprint) | `reports/roi_summary.json` |
| Reproduction walkthrough + hand-verification recipe | `docs/ROI_REPRODUCTION.md` |
| Fixture-DB tests (8/8 pass, no network) | `tests/test_roi__eab5d488.py` |
| README "Start here" pointer, SESSION_NOTES + SUGGESTIONS entries | `README.md`, `SESSION_NOTES.md`, `SUGGESTIONS_AND_CHANGES.md` |

## Design decisions (and why)

1. **Two lenses, never blended.** Lens A = actual Kalshi DEMO book
   (`trades.source='kalshi_demo'`, settled/closed with `pnl_usd` only). Lens B =
   counterfactual replay of every signal whose ticker joins to verified
   `market_resolutions` (one contract at recorded price, hold-to-settlement,
   REJECT signals included). Blending them is the failure mode that made the
   old reports hard to trust; each lens is now separately answerable and
   separately caveated.
2. **Per-contract ROI as the ranking key.** Stake-independent, comparable
   across unit sizes, and computable for REJECT signals too — so the ranking
   is defined exactly once, for all 51 resolvable signals, with no cherry-
   picking by decision. BET-only cut is shown as §3b for the actionable read.
3. **Fingerprinted inputs.** `input_sha256` covers every field consumed from
   `signals` ⋈ `market_resolutions` (with per-signal gate counts) and demo
   `trades`. Wall-clock, paths and ordering are excluded. The DB is
   git-tracked, so a clean checkout reproduces `c7c021577872b860…` exactly;
   `--generated-at` makes the markdown byte-identical.
4. **Simple over exhaustive.** Plain-English §0 (worked example:
   buy YES at 39¢ → +152.1% if YES, −104.3% if not, fee math shown), one
   command, two output files, a checklist for hand verification. Deep dives
   remain in `reports/STRATEGY_LEADERBOARD.md` / `reports/RANKINGS.md`; those
   files were not edited by hand (they are generated).
5. **No overclaiming.** Everything stays PROVISIONAL (30-settled-trade bar
   unmet, n=2 in Lens A). No strategy is promoted or retired. Longshot bias
   of ROI ranking is stated next to the table, with the EV-claimed column
   retained beside every ROI.

## Verified

- Metrics hand-checked against DB (signal #106: fee 0.07×0.29×0.71=0.0144;
  pnl=0.6956; ROI=+239.9% ✓). Lens A totals match `STRATEGY_LEADERBOARD.md`
  ($4.84 staked, −$0.59, −12.2% ✓).
- `python -m savehumanity.roi` run twice → identical `input_sha256` and
  byte-identical JSON/markdown with `--generated-at`.
- `pytest tests/test_roi__eab5d488.py -q` → 8 passed.

## Key numbers (input fingerprint c7c021577872b860…, 2026-12-29)

- Lens A: 2/24 settled, 1W/1L, ROI −12.2%, PnL −$0.59 (PROVISIONAL).
- Lens B (51 resolved, all NBA, one strategy): mean ROI −8.2%, win rate 49.0%.
  BET-only (n=10): +10.8% mean ROI, 40% win, Σ +$0.86/ctr; REJECT (n=41):
  −12.9%. Gate rollup: 9/10 +30.3% (n=6) > 8/10 +16.7% (n=12) > 7/10 −35.2%
  (n=22); 10/10 n=1 −104%; 6/10 n=10 +7.4%. Directionally consistent with the
  gate philosophy; everything < 30 ⇒ PROVISIONAL.
- Best signals by realized ROI: #106 (+239.9%, BET), #156 (+228.4%, REJECT),
  #153 (+228.4%, REJECT), #138 (+181.2%, REJECT), #103 (+181.2%, BET),
  #88 (+165.9%, BET), #82 (+152.1%, BET). Worst: #81 (−106.9%, BET @ 2¢ LAL).

## Not done / flagged

- Lens B ignores exits, partial fills, queue position; units not mapped to
  dollars (ROI is per contract by design).
- Resolved-signal coverage is NBA-only and single-strategy
  (`SH-STRAT-005-market-slate-neutral-fullgame-v1`). Weather/crypto/politics
  coverage appears automatically once `market_resolutions` covers those tickers.
- Fees are the unrounded 7% approximation (cent rounding < $0.01/ctr).
- `file_registry.json` and `SUPREME_MASTER_RESEARCH_LINKS.md` WERE refreshed
  via `python scripts/build_master_links.py` after all files landed:
  2402/2415 tracked files, 0 collisions; registry-freshness and
  master-link integrity tests green. Full suite after refresh:
  **1579 passed, 1 skipped, 4 xfailed, 5 xpassed** (97.7s).
  (`cryptography` + `websockets` had to be installed in the sandbox first —
  pre-existing env gap, not a repo defect.)

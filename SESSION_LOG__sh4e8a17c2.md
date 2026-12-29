# SESSION LOG — arena/7e6ad29c-savehumanity (“Kalshi github 4.0”) — 2026-12-29

## Ask

"We need to turn our ROI analysis and make it simple to understand and way to
reproduce the results and rank best signals by ROI. Organize and provide easy
clear to read tables at the beginning of the repository."

## What changed

1. **New `ROI_AT_A_GLANCE.md` (repo root)** — the canonical one-page front door:
   - §1 the book at a glance, one row per method (R1 recorded demo / R2 counterfactual
     / R3 stored-BET ladder / R4 all-settled ladder / R5 one-contract / R6
     model-implied) with the rule, n, net P&L, staked, ROI, verdict — never blended;
   - §2 model-vs-price calibration (Brier 0.2069 vs 0.2121; realized 49.2% vs
     market 48.1%);
   - §3 strategies ranked by ROI (v1 −5.1% n=59 RANKED-not-significant; v2 −3.7%
     n=4 NO EVIDENCE);
   - §4 ROI by validation-gate count; §5 BET/REJECT filter; §6 ROI by entry price;
   - §7 best individual signals by ROI (#106 +228.4% … top 10); §7b per-gate ROI
     edges (`risk_limits` +44.2 helpful, `edge_ev` +34.3 helpful, `edge_vs_market`
     −38.8 counter-productive);
   - §8 exact reproduce commands with expected outputs; §9 links; §10 what would
     change the page (grow resolved n; redesign `edge_vs_market`; verify the 7%
     fee assumption; then an out-of-sample gate tournament).
2. **README.md** — new "⭐ ROI at a glance — start here (tables first)" section at
   the very top (headline tables + 3 verify commands); new session block;
   "Start here" list now points at `ROI_AT_A_GLANCE.md` first; stale fingerprint
   `4dca033f…` → `79fa3cdd…` with the numbers-only contract documented.
3. **`savehumanity/roi_rank__sh6cae3694.py`** — `payload_sha256` no longer covers
   `db_sha256`/`finals_sha256` (numbers-only contract, same as `signal_roi.py`'s
   documented behavior). Root cause: the bot commits a price-time snapshot
   (`[skip ci]`) that changes DB bytes with zero consumed-row change, which
   broke `--check` and would fail the `roi-reproduce__sh6cae3694` CI gate on any
   PR touching the DB. Both hashes remain recorded in the payload and printed
   by the run as informational evidence. No number changed (63 settled / 16
   games / 31 wins before and after).
4. **`reports/ROI_RANKING.md` regenerated** — it was linked from the README but
   absent from the tree (never committed / lost in squash). Rebuilt
   deterministically from `data/roi_dataset/signals_snapshot.csv`;
   `python -m savehumanity.roi_rank rank --check` passes.
5. **`reports/ROI_ANALYSIS.md`, `data/roi_rankings__sh6cae3694.json`,
   `data/signal_roi_rankings__sh6cae3694.csv` regenerated** against the committed
   DBs (hashes/timestamps only; numbers identical).
6. **`file_registry.json` regenerated** (registry test was failing on the edited
   module).

## Verification (this machine, 2026-12-29)

- `python3 -m savehumanity.signal_roi --verify` → **REPRODUCTION MATCH**
  (input fingerprint `935eb82c…`, result fingerprint `21c2dc8e…`; DB hash
  informational).
- `python -m savehumanity.roi_rank rank --check` → **check OK**.
- `python3 -m savehumanity.roi_rank__sh6cae3694 --check` → **REPRODUCE OK**
  (payload `79fa3cdd…`).
- ROI unit tests: `test_roi_rank.py` + `test_roi_rank__sh214a4f89.py` +
  `test_roi_rank__sh6cae3694.py` → 66 passed.
- Full suite: 2 registry tests failed before registry regeneration; re-run after
  (see final status in commit message / PROJECT_BOARD).

## Numbers quoted (all verified against committed artifacts, 2026-12-29)

- signal_roi (one-contract, published taker fee): 63/160/128 of 351 stored;
  −$1.65 on $32.65, ROI −5.1%, p=0.654, max DD $2.24; Brier 0.2069 vs 0.2121.
- roi_rank (flat stake, ASSUMED fee): 51 settled of 297; −5.2% on $25.55;
  BET +28.7% n=10 vs REJECT −9.7% n=41 (p=0.646); 0/23 groups Bonferroni-significant;
  walk-forward inconclusive.
- roi_rank__sh6cae3694 (1-unit ladder, ASSUMED fee): stored-BET 12 bets
  +$8.57/$30.91 (+27.7%); all-settled 24 bets +$7.34/$61.73 (+11.9%); R1 recorded
  5 trades +$5.95 (+40.5%); grid 144 configs → 0 STABLE / 0 Bonferroni / 120
  net-positive.

## Honest status / flagged

- Nothing is promotable: resolved n=63 / 16 games; every top group is a
  small-n hypothesis. Do not scale size off these tables.
- `edge_vs_market` gate is counter-productive at this n (−38.8 pts ROI edge);
  redesign candidate, logged in ROI_AT_A_GLANCE.md §10.
- Fee treatment differs across the three tools (published schedule vs ASSUMED
  flat 7%); labeled everywhere it appears.
- The canonical DB changes bytes every collect commit; pass/fail for the
  ladder tool is now the numbers fingerprint (input hashes informational),
  matching `signal_roi.py`.
- Demo-only; no orders placed; no keys touched; no network used except pip
  (pytest) in the sandbox venv.

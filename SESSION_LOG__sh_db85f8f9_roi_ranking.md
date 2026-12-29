# Session sh_db85f8f9 — "Kalshi github 4.0": simple, reproducible ROI ranking

Branch `arena/db85f8f9-savehumanity` (from `c2d5826`). Date 2026-12-29.

## Task (user, verbatim core)

> "We need to turn our ROI analysis and make it simple to understand and way to
> reproduce the results and rank best signals by ROI."

Plus the standing directive: autonomous execution, freeze definitions before
outcomes, never claim untested results, demo money only.

## Diagnosis (why the numbers looked contradictory)

Three ROI views disagreed because they counted different things:

| Report | Counted | n | Headline |
|---|---|---:|---|
| `reports/RANKINGS.md` §§1–3 | exited trades only; duplicate REJECT/synthetic signals ranked by EV | 2 | −12.2%, "win rate 0.0%" for a 1W/1L book |
| `reports/STRATEGY_LEADERBOARD.md` | recorded `pnl_usd` only | 2 | −12.2% PROVISIONAL |
| `SETTLEMENT_REPLAY__sh5b82e809` | signal-level 1-contract replay | 51 signals/14 games | stored-BET +9.0% ROI, 0 configs significant |

Meanwhile the DB held verified resolutions for 9 of the traded tickers, so 7
filled trades had a knowable cash outcome that no ROI report was counting.

## Delivered

- **`savehumanity/roi_ranking.py`** — canonical module. Read-only DB; fixed
  definitions (realized = recorded exit for `closed`, hold-to-settlement for
  `executed`+resolution; `resting` never counted; fee `0.07*C*P*(1-P)`
  assumed, gross always alongside net; RANKED bar n≥30 as in `leaderboard.py`).
  CLI: regenerate, or `--check` (replays and compares input/payload hashes,
  detects tampered numbers, writes nothing).
- **`reports/ROI_RANKING.md`** — TL;DR, 30-second ROI explainer, best signals
  by realized ROI, strategy ROI, exits-vs-holding, open exposure, claimed-vs-
  realized signal ranking, reproduce section, data-quality appendix.
- **`data/roi_ranking.json`** (payload SHA-256 `b86d85a5…`, timestamps excluded
  from the hash) and **`data/roi_ranking_trades.csv`** (one row/trade).
- **`tests/test_roi_ranking.py`** — 8 tests, hand-computed expectations
  (YES/NO wins & losses, exits vs holding, resting/unresolved exclusion,
  dedupe + synthetic exclusion in the claimed ranking, tamper detection,
  read-only smoke test on the live DB).
- **`.github/workflows/roi-ranking.yml`** — dispatch + weekly `--check`.
- Pointer appended to `reports/STRATEGY_LEADERBOARD.md`.

## Headline results (canonical DB at session start, 24 demo trades)

- Realized: **9 trades, 4W/5L, +$3.22 on $21.24 staked = +15.2% ROI, PROVISIONAL** (n<30).
- Best realized signal: trade #9 `KXNBAGAME-26DEC27OKCHOU-OKC` +239.9% (+$5.56 on $2.32).
- Only v1 strategy has realized trades; v2 ($44.16) and integrated-cycle
  (resting only) have **no realized ROI yet** — not zero, uncountable.
- Exits vs holding: exit #1 saved +$1.42 vs holding; exit #2 gave up −$2.90 vs holding.
- Open: $46.47 filled/unresolved (worst ≈ −$48.72) + $16.35 contingent resting.

## Verification (independent second path)

Raw-SQL recomputation using no module functions reproduced the module totals
exactly (stake $21.24; PnL $3.2178 aggregate-fee vs $3.2177 per-trade-rounded;
ROI +15.15%). `--check` passes; tampering a JSON number fails the check
(self-hash over committed payload). Recorded-exit subset (−$0.59/4.84 = −12.2%,
n=2) reconciles to the existing leaderboard.

## Flags carried forward (appendix of ROI report)

1. Trades #18, #20–#24 (integrated cycle, resting) sit on REJECT signals,
   several on the opposite side — audit order path before they can fill.
2. Trade #10 (CLEBOS) executed with no resolution row and no final in `games`
   — resolution-sweep ingestion gap.
3. Signal #81 claimed +1197% ROI at $0.02 with `market_prob=0` — bad price
   input inflates claimed ROI; realized 1-ctr was −107%.
4. Older `RANKINGS.md` §§1–3 superseded (defects listed in ROI appendix);
   gate-funnel sections untouched. No existing code paths were modified.

## Reproduce / resume

```bash
python3 -m savehumanity.roi_ranking            # regenerate all artifacts
python3 -m savehumanity.roi_ranking --check    # verify committed numbers
python3 -m pytest tests/test_roi_ranking.py -q
```

Next highest-value work when data refreshes: re-run the command (new
resolutions flow in automatically), close flag #2 in the resolution sweep,
and accumulate ≥30 realized trades / ≥30 distinct games before promoting any
strategy. Demo only; no real-money orders were or will be placed.

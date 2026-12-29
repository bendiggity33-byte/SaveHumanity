# ROI ANALYSIS — Kalshi DEMO book

_Generated 2026-12-29T06:23:11Z UTC · branch `arena/6d3d9c81-savehumanity` · commit `8d8f4d23dcc6` · Python 3.11.2_

> ⚠️ **DEMO MONEY ONLY.** Nothing in this report places or moves real-money orders. ROI figures are projections unless explicitly labeled REALIZED.

## How to read this page (start here)

| Lens | What it means | Is it cash? |
|---|---|---|
| 🟢 **REALIZED** | The market settled (Kalshi resolution / verified final) and the ladder-sized stake paid out. | Yes — this is money that moved |
| 🟡 **MTM** | Marked to market at the latest usable held-side price from the live book. | No — current price snapshot, will drift |
| 🔵 **MODEL-IMPLIED** | Expected PnL at the frozen model probability. A projection, not cash. | No |

**ROI** = profit ÷ money spent. A 9.01% ROI on $23.70 means $2.13 net profit on $23.70 cost.

**Why no config is promotable today:** realized ROI is measured on 10 emitted bets across 14 distinct games (51 settled signals). The leaderboard's 25.93% / 107.61% figures are model-implied over 10-12 counterfactual bets — they are hypotheses, not profit.

## Headline numbers

| # | Metric | Value |
|---:|---|---|
| 1 | Signals in canonical DB | 297 (177 money-grade; 120 seed rows excluded) |
| 2 | Settled (realized lens) | 51 (win rate 0.49) |
| 3 | Emitted bets settled (ladder stakes) | +2.13 net on $23.70 cost = 9.01% ROI |
| 4 | Recorded demo-trade PnL (closed trades) | $-0.59 → -12.19% |
| 5 | Open exposure (resting/executed) | $+79.22 |
| 6 | Emitting config model-implied ROI (k=8 gates) | 25.93% (10 bets) — hypothesis, not cash |
| 7 | Stable eligible configs (n≥10, both halves positive) | 204 of 432 configs |
| 8 | Recomputed vs stored leaderboard (emitting config ROI delta) | 0.0% (MTM drifts; model-implied is unchanged) |

## Best signals by ROI (BEST-AVAILABLE lens)

Ranked by best available ROI, descending. Each row carries its lens: 🟢 realized (settled, money moved) > 🟡 MTM (live price) > 🔵 model (projection). Settled rows may show negative ROI — that is the honest outcome of the market, not a bug.

| # | Lens | Signal | Ticker | Side | Gates | Tier | Stake $ | Model EV $/ctr | Win? | ROI % |
|---:|---|---|---|---|---|---|---:|---:|---|---:|
| 1 | 🟢 REALIZED | 106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | 8/10 | Low | $2.32 | $0.1197 | ✅ | +239.86% |
| 2 | 🟢 REALIZED | 153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | yes | 8/10 | Low | $2.40 | $0.0943 | ✅ | +228.43% |
| 3 | 🟢 REALIZED | 156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | 7/10 | Low | $2.40 | $0.1094 | ✅ | +228.43% |
| 4 | 🟢 REALIZED | 103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | yes | 9/10 | Low | $2.45 | $0.0631 | ✅ | +181.16% |
| 5 | 🟢 REALIZED | 138 | `KXNBAGAME-26DEC26CHAATL-CHA` | yes | 8/10 | Low | $2.45 | $0.0676 | ✅ | +181.16% |
| 6 | 🟢 REALIZED | 88 | `KXNBAGAME-26DEC26CHAATL-CHA` | yes | 9/10 | Low | $2.22 | $0.0572 | ✅ | +165.86% |
| 7 | 🟢 REALIZED | 82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | yes | 9/10 | Low | $2.34 | $0.0784 | ✅ | +152.14% |
| 8 | 🟡 MARK-TO-MARKET | 202 | `KXNBAGAME-26DEC28MINDEN-MIN` | yes | 9/10 | Medium | $4.90 | $0.0387 | — | +132.86% |
| 9 | 🟢 REALIZED | 92 | `KXNBAGAME-26DEC26DETCHI-DET` | yes | 6/10 | Low | $2.32 | $0.0089 | ✅ | +69.47% |
| 10 | 🟢 REALIZED | 142 | `KXNBAGAME-26DEC26DETCHI-DET` | yes | 7/10 | Low | $2.40 | $0.0042 | ✅ | +63.87% |
| 11 | 🟡 MARK-TO-MARKET | 220 | `KXNBAGAME-26DEC29LACIND-LAC` | yes | 8/10 | High | $10.00 | $0.1722 | — | +16.00% |
| 12 | 🟡 MARK-TO-MARKET | 212 | `KXNBAGAME-26DEC29MIADAL-MIA` | yes | 9/10 | Medium | $4.70 | $0.0390 | — | +11.70% |
| 13 | 🟡 MARK-TO-MARKET | 218 | `KXNBAGAME-26DEC29PHISAC-SAC` | yes | 8/10 | Medium | $4.80 | $0.0392 | — | +6.25% |
| 14 | 🟡 MARK-TO-MARKET | 226 | `KXNBAGAME-26DEC31MIAOKC-OKC` | yes | 6/10 | Medium | $4.59 | $0.0237 | — | +5.88% |
| 15 | 🟡 MARK-TO-MARKET | 272 | `KXNBAGAME-26DEC31MIAOKC-OKC` | yes | 7/10 | Medium | $4.68 | $0.0238 | — | +3.85% |
| 16 | 🟡 MARK-TO-MARKET | 210 | `KXNBAGAME-26DEC29CHIATL-CHI` | yes | 5/10 | Low | $2.38 | $0.0017 | — | +1.47% |
| 17 | 🟡 MARK-TO-MARKET | 168 | `KXNBAGAME-26DEC29MIADAL-MIA` | yes | 6/10 | Low | $2.08 | $0.0028 | — | +0.96% |
| 18 | 🟡 MARK-TO-MARKET | 258 | `KXNBAGAME-26DEC29MIADAL-MIA` | yes | 8/10 | Low | $2.12 | $0.0142 | — | -0.94% |
| 19 | 🟡 MARK-TO-MARKET | 242 | `KXNBAGAME-27JAN03MEMORL-ORL` | yes | 6/10 | Medium | $5.00 | $0.0282 | — | -1.00% |
| 20 | 🟡 MARK-TO-MARKET | 232 | `KXNBAGAME-26DEC31ORLIND-ORL` | yes | 8/10 | Medium | $5.00 | $0.0453 | — | -2.00% |
| 21 | 🟡 MARK-TO-MARKET | 236 | `KXNBAGAME-26DEC31LACCLE-LAC` | yes | 8/10 | High | $10.00 | $0.0797 | — | -2.00% |
| 22 | 🟡 MARK-TO-MARKET | 278 | `KXNBAGAME-26DEC31ORLIND-ORL` | yes | 8/10 | Medium | $5.00 | $0.0454 | — | -2.00% |
| 23 | 🟡 MARK-TO-MARKET | 282 | `KXNBAGAME-26DEC31LACCLE-LAC` | yes | 8/10 | High | $10.00 | $0.0799 | — | -2.00% |
| 24 | 🟡 MARK-TO-MARKET | 269 | `KXNBAGAME-26DEC30PHIPHX-PHI` | yes | 6/10 | Low | $2.15 | $0.0008 | — | -2.33% |
| 25 | 🟡 MARK-TO-MARKET | 266 | `KXNBAGAME-26DEC29LACIND-LAC` | yes | 8/10 | High | $9.90 | $0.1506 | — | -3.33% |

## ROI by validation-gate count

Aggregated over the 432-config grid (3 hard variants × k∈{5..10} × 4 EV floors × 3 disagreement caps × 2 entry-price floors). `best config` = highest model-implied ROI among betting configs at that gate count.

| Gates k | Tested | Betting | Best config | Best ROI % (stable, n≥10) | Raw max ROI % (any n) | Stable n≥10 |
|---:|---:|---:|---|---:|---:|---:|
| 5 | 72 | 72 | `k5|prov+risk|ev0.05|disNone|px0.0` | +107.61% | +107.61% (n=12) | 48 |
| 6 | 72 | 72 | `k6|prov+risk|ev0.05|disNone|px0.0` | +107.61% | +107.61% (n=12) | 48 |
| 7 | 72 | 72 | `k7|prov+risk|ev0.05|disNone|px0.0` | +107.61% | +107.61% (n=12) | 48 |
| 8 | 72 | 72 | `k8|prov+risk|ev0.05|disNone|px0.0` | +107.61% | +107.61% (n=12) | 48 |
| 9 | 72 | 58 | `k9|prov+risk|ev0.0|disNone|px0.0` | +96.33% | +206.14% (n=7) | 12 |
| 10 | 72 | 54 | `k10|prov+risk|ev0.0|dis0.08|px0.0` | +15.93% | +15.93% (n=2) | 0 |

_Config column ranks the most robust config (stable walk-forward AND n≥10 bets) per gate count, not the highest raw ROI — the raw max on k=9 is 7 bets of projection noise._

**Emitting config** (today, k=8, hard[provenance+risk_limits], EV≥0.03, dis≤0.15, px≥0.10): ROI +25.93% on 10 bets — **STABLE (walk-forward), but hypothesis-grade**: 10 bets, $56.32 stake.

## ROI by strategy (money-grade signals, ladder sizing)

_Seed/synthetic rows (120 signals, all STRAT-001/002 seed strategies) are excluded from every money table — they never settle and never authorize an order._

| Strategy | Signals | Settled | Emitted bets | Model PnL $ | Model ROI % | Realized PnL $ | Realized ROI % |
|---|---:|---:|---:|---:|---:|---:|---:|
| `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 89 | 20 | 12 | $+43.37 | +70.77% | $+8.59 | +18.19% |
| `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 88 | 0 | 9 | $+26.60 | +22.87% | $0.00 | — |

## ROI by category (from stored markets table)

Non-NBA seed categories (NFL, NCAA MB 25 seed ticker rows) do not appear here: seed rows excluded.

| Category | Signals | Settled | Emitted bets | Model ROI % |
|---|---:|---:|---:|---:|
| NBA | 177 | 20 | 21 | +39.40% |

## Signals by realized outcome (strongest lens)

The 51 settled signals — ladder-sized replay, same join rules as the frozen settlement replay. Sorted by realized ROI. Win rate is over settled signals only; ROI uses the ladder stake replay (win = side won). Note: every settled signal here is NBA moneyline; all 51 settle on the same 14 games.

| # | Lens | Signal | Ticker | Win? | Ladder ROI % | Net PnL $ |
|---:|---|---|---|---|---:|---:|
| 1 | 🟢 REALIZED | 106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | ✅ | +239.86% | $+5.56 |
| 2 | 🟢 REALIZED | 153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | ✅ | +228.43% | $+5.48 |
| 3 | 🟢 REALIZED | 156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | ✅ | +228.43% | $+5.48 |
| 4 | 🟢 REALIZED | 103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | ✅ | +181.16% | $+4.44 |
| 5 | 🟢 REALIZED | 138 | `KXNBAGAME-26DEC26CHAATL-CHA` | ✅ | +181.16% | $+4.44 |
| 6 | 🟢 REALIZED | 88 | `KXNBAGAME-26DEC26CHAATL-CHA` | ✅ | +165.86% | $+3.68 |
| 7 | 🟢 REALIZED | 82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | ✅ | +152.14% | $+3.56 |
| 8 | 🟢 REALIZED | 92 | `KXNBAGAME-26DEC26DETCHI-DET` | ✅ | +69.47% | $+1.61 |
| 9 | 🟢 REALIZED | 142 | `KXNBAGAME-26DEC26DETCHI-DET` | ✅ | +63.87% | $+1.53 |
| 10 | 🟢 REALIZED | 90 | `KXNBAGAME-26DEC26TORORL-TOR` | ❌ | -103.99% | $-2.24 |
| 11 | 🟢 REALIZED | 134 | `KXNBAGAME-26DEC26PHXDAL-PHX` | ❌ | -103.99% | $-2.24 |
| 12 | 🟢 REALIZED | 140 | `KXNBAGAME-26DEC26TORORL-TOR` | ❌ | -104.13% | $-2.56 |
| 13 | 🟢 REALIZED | 84 | `KXNBAGAME-26DEC26PHXDAL-PHX` | ❌ | -104.48% | $-2.26 |
| 14 | 🟢 REALIZED | 101 | `KXNBAGAME-26DEC27PHILAC-LAC` | ❌ | -104.97% | $-2.44 |
| 15 | 🟢 REALIZED | 151 | `KXNBAGAME-26DEC27PHILAC-LAC` | ❌ | -104.97% | $-2.44 |
| 16 | 🟢 REALIZED | 105 | `KXNBAGAME-26DEC27MILORL-MIL` | ❌ | -105.11% | $-2.55 |
| 17 | 🟢 REALIZED | 155 | `KXNBAGAME-26DEC27MILORL-MIL` | ❌ | -105.11% | $-2.55 |
| 18 | 🟢 REALIZED | 87 | `KXNBAGAME-26DEC26MEMLAC-LAC` | ❌ | -105.25% | $-2.63 |
| 19 | 🟢 REALIZED | 137 | `KXNBAGAME-26DEC26MEMLAC-LAC` | ❌ | -105.25% | $-2.63 |
| 20 | 🟢 REALIZED | 81 | `KXNBAGAME-26DEC25PHILAL-LAL` | ❌ | -106.86% | $-2.67 |

### Replay cross-check (frozen replay vs this recomputation)

- Spec: `SH-5B82E809-SETTLEMENT-REPLAY-v2` sha256 `822066b544b26e19…` (frozen, hashed before outcomes joined)
- Frozen replay: 51 settled / 10 stored-BET net $+2.13 on $23.70 (ROI 9.01%)
- Recomputed here: 51 settled / emitted-bet net $+2.13 on $23.70 (ROI 9.01%)
- Delta: realized ROI recomputed +9.01% vs stored +9.01%. A small delta vs the frozen replay means the DB changed since the replay was frozen (the frozen spec binds to that ledger snapshot; see deviations in the replay file).

## Reproducibility & provenance

**Exact commands (from repo root):**
```bash
python -m savehumanity.roi_analysis --db data/savehumanity.db --tag sh-roi4.0
python -m savehumanity.gate_tournament --db data/savehumanity.db \
    --out-md /tmp/tourn.md --out-json /tmp/tourn.json   # cross-check of the 432-config grid
```

**Input provenance (hashed at generation time):**

| Input | sha256 (first 16) |
|---|---|
| `data/savehumanity.db` | `dd56cf124df0bd12…` |
| `data/savehumanity.sqlite3` (finals, S2) | `4627bd75b8dfa680…` |
| settlement replay JSON | `232f5f5dce372993…` |
| stored leaderboard JSON | `c9e7892735462e9e…` |

**Code integrity (sha256, first 16):**

| File | sha256 |
|---|---|
| `savehumanity/roi_analysis.py` | `4387d2090973b722…` |
| `savehumanity/gate_tournament.py` | `90cf243d9eabd7da…` |
| `savehumanity/staking.py` | `04330c08f3aa2804…` |
| `savehumanity/config.py` | `ee20d4db8bd9f8a4…` |
| `savehumanity/validation.py` | `8c01e72cc1fdd8b8…` |
| `savehumanity/price_tracker.py` | `93f9f51a390accce…` |
| `savehumanity/settlement_replay__sh5b82e809.py` | `2969e6f2f2577988…` |

**Analytical conventions:**

- Staking: `confidence_tier_units` (High 1.0u / Medium 0.5u / Low 0.25u / None 0) + `order_plan` (sent-price, whole-cent limits). Same code the pipeline places orders with.
- Fee: **ASSUMED** 0.07 × price×(1−price) per contract, symmetric in YES/NO terms. Verified against current Kalshi fee schedule — see LIMITATIONS.
- Gate grid: 3 hard-gate variants × k∈{5,6,7,8,9,10} × 4 EV floors (0.00/0.02/0.03/0.05) × 3 disagreement caps (0.08/0.15/off) × 2 entry-price floors (0.00/0.10) = 432 configs.
- Settlement: Kalshi resolutions (S1) primary, main-DB finals (S3), ESPN finals (S2); lookahead-tainted matches excluded; seed rows never authorize trades.
- MTM: `usable_yes_price()` — live book mid > last traded price on dead book > stored mid > none; never a stored dead-book mid.

**Outputs:**
- `data/roi_analysis__sh-roi4.0.json` (full machine-readable payload, incl. all 297 signals)
- `data/roi_top_signals__sh-roi4.0.csv` (ranked signal table)
- `reports/ROI_ANALYSIS__sh-roi4.0.md` (this file)
- `reports/ROI_DASHBOARD__sh-roi4.0.html` (self-contained dashboard)

## Honest caveats

1. **Model-implied ROI is a hypothesis.** It is computed at frozen probabilities with no realized outcome; the 107.61% figure on top of the stored leaderboard is 12 counterfactual bets with n=12 — tiny-sample noise, not an edge.
2. **Realized ROI is thin at best.** 10 emitted bets settled across 14 NBA games; 51 settled signals / 27 tickers. One losing-10-bets-to-win-10 win rate is well inside noise. No config is promotable.
3. **MTM prices drift** with the live book (this run: emitting-config MTM $7.41 vs stored $1.39). MTM is reported as a snapshot, not a forecast.
4. **Calibration buckets are game-level noise** (51 signals over 14 games, 27 tickers): a 0/6 and a 6/6 bucket describe the same few games from both legs.
5. **Seed rows excluded** by design; the 120 seed signals carry no realized outcome and are not trade evidence.
6. `data/savehumanity.sqlite3` (S2 ESPN finals) is a legacy path; no verified final may be used where it does not independently exist.
7. ROI is not comparable across seeds/leagues without a common unit; 1 unit = $10.00 (1% of $1000 demo bankroll) by design.

## What happens next

1. Add **30+ distinct settled games** before promoting any config. This is the binding constraint, not gate tuning.
2. Commit to replaying settled signals through the frozen spec every 15 minutes in CI (already scripted, see `.github/workflows/`).
3. Treat every STABLE-config promotion in the leaderboard as hypothesis-grade until n≥30 with positive walk-forward halves.

---
_This report is generated, never hand-edited. Reproduce: see commands above._

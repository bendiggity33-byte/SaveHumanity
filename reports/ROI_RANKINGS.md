# ROI Rankings — which signals actually make money?

_Generated 2026-12-29T06:23:34+00:00 from `data/savehumanity.db` (read-only) · trade-set SHA-256 `4b43d96823b9bec8…` · generator: `savehumanity/roi_ranking.py`._

## The 30-second answer

**No strategy is RANKED yet** — only 2 finished trade(s) exist in total (ranking needs ≥30 per strategy). Best so far (PROVISIONAL): `SH-STRAT-005-market-slate-neutral-fullgame-v1` at REALIZED ROI -12.2% on $4.84 risked.
MEASURED on resolved signals (real outcomes, simulated stakes): emitted BETs +9.0% counterfactual ROI (n=10, p=0.826) — no statistically significant edge yet.
Highest EXPECTED ROI (model forecast, not profit): `SH-STRAT-005-market-slate-neutral-fullgame-v1` at +125.7% mean (median +25.8%) over 12 BET signals.

## Words used below

| Term | Meaning |
|---|---|
| **ROI** | profit / money risked. Risk $2.50 and lose $1.25 -> -50%. |
| **EV per contract** | expected profit on ONE contract if the model's probability is right, after the estimated Kalshi fee (p - price - 0.07*price*(1-price)). |
| **Expected ROI** | EV per contract / price — the return the model EXPECTS per $1 staked. A forecast, not a result. |
| **REALIZED ROI** | actual profit / actual stake on trades that have FINISHED (closed/settled with recorded PnL). The only ground truth. |
| **Win rate** | finished trades with profit > $0, divided by finished trades. |
| **PROVISIONAL** | fewer than 30 finished trades — too few to trust the ranking, however good the ROI looks. RANKED means >= 30 finished trades. |
| **MEASURED (counterfactual)** | real Kalshi outcomes × ladder-simulated stakes from the frozen settlement replay — outcomes are facts, stakes are a faithful replay, fills unverified, fee ASSUMED. |
| **Gates** | the 10 validation checks a signal must pass before it can be bet on. |

## 1. REALIZED ROI — actual money won/lost (ground truth)

Finished trades only (`closed`/`settled` with recorded PnL). Sorted: RANKED first, then PROVISIONAL by ROI.

| # | Strategy | Status | Finished | Wins | Win rate | Stake | PnL | **ROI** | Max DD |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| prov. | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | PROVISIONAL | 2 | 1 | 50% | $4.84 | $-0.59 | **-12.2%** | $1.25 |
| prov. | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | PROVISIONAL | 0 | 0 | — | $0.00 | $+0.00 | **—** | $0.00 |
| prov. | `SH-9531E0EA-integrated-cycle-v1` | PROVISIONAL | 0 | 0 | — | $0.00 | $+0.00 | **—** | $0.00 |

## 2. MEASURED ROI — real outcomes, simulated stakes (settlement replay)

From the frozen settlement replay (`SH-5B82E809-SETTLEMENT-REPLAY-v2`, `data/settlement_replay__sh5b82e809.json`): 51 of 297 stored signals joined to verified Kalshi resolutions (27 tickers / 14 games). Stakes are the real 1-unit ladder replayed on those signals; fills are unverified and the fee is ASSUMED (0.07·price·(1−price) per contract, frozen spec). Real outcomes, hypothetical stakes — the bridge between forecast and banked money.

| Emitted BETs (resolved) | Win rate | Stake | Net $ | **ROI** | Max DD | t-stat | p-value | Stable |
|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| 10 | 40% | $23.70 | $+2.13 | **+9.0%** | $7.45 | 0.23 | 0.826 | — |
Walk-forward halves: H1 -4.6% (n=8); H2 +62.8% (n=2).

- Buying every settled signal's side (1 contract each, n=51): net -0.026 $/contract after assumed fees — what a blind follow-every-signal rule would have earned.
- Calibration on settled signals: model Brier 0.2048 vs market Brier 0.2138 (n=51; lower is better) — but the settled pool spans few games with both legs emitted, so treat this as noise-level evidence.
- Gate-configuration grid measured on real outcomes: 144 configs, 0 stable, 0 Bonferroni-significant (α=0.000347).
- Currently-emitting config `k>=8/10 hard[provenance+risk_limits] EV>=0.03 dis<=0.15 px>=0.1` measured: **-104.1%** on n=1 resolved bet(s) — compare its model-implied expectation in §4.
- Best-by-net-$ config (hypothesis, p=0.655): `k>=5/10 hard[provenance+risk_limits] EV>=0.0 disoff px>=0.1` at **+22.7%** on n=9 resolved bets. Searched over the whole grid — expect luck, not edge, until it proves out-of-sample.

## 3. EXPECTED ROI — what the model forecasts per BET signal

From stored model probabilities on signals the system actually bet on (`decision = BET`, fixtures excluded). This is a forecast: it assumes the model is right. The 95% CI is a bootstrap interval for mean EV/contract (seed 42); if it includes 0, the edge is not statistically clear.

| # | Strategy | BET signals | Mean EV/contract | EV 95% CI | t-stat | Mean expected ROI | Median expected ROI | Avg price | Avg gates | penny-price bets |
|---:|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 12 | 0.097 | [+0.070, +0.127] | 6.1 | **+125.7%** | +25.8% | $0.29 | 8.8 | 1 |
| 2 | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 9 | 0.057 | [+0.036, +0.088] | 3.7 | **+21.1%** | +13.8% | $0.30 | 8.7 | 0 |

## 4. Gate configurations — model-implied ROI (NOT realized)

From the committed gate-tournament snapshot (2026-12-29T03:25:19Z); its settled-trade count is **0**, so these ROIs are what the model *expects* under each gate configuration (mark-to-market also shown). Only stable configs (positive EV in both time halves) are listed.

| Config | Bets | Stake | Model-implied ROI | Mark-to-market ROI | Stable |
|---|---:|---:|---:|---:|:---:|
| k>=8/10 hard[provenance+risk_limits] EV>=0.03 dis<=0.15 px>=0.1 | 10 | $56.32 | **+25.9%** | +2.5% | ✓ |
| k>=9/10 hard[provenance+risk_limits] EV>=0.05 disoff px>=0.0 | 7 | $16.64 | **+206.1%** | +22.8% | ✓ |
| k>=9/10 hard[none] EV>=0.05 disoff px>=0.0 | 7 | $16.64 | **+206.1%** | +22.8% | ✓ |
| k>=5/10 hard[provenance+risk_limits] EV>=0.05 disoff px>=0.0 | 12 | $43.36 | **+107.6%** | +12.6% | ✓ |
| k>=6/10 hard[provenance+risk_limits] EV>=0.05 disoff px>=0.0 | 12 | $43.36 | **+107.6%** | +12.6% | ✓ |
| k>=7/10 hard[provenance+risk_limits] EV>=0.05 disoff px>=0.0 | 12 | $43.36 | **+107.6%** | +12.6% | ✓ |
| k>=8/10 hard[provenance+risk_limits] EV>=0.05 disoff px>=0.0 | 12 | $43.36 | **+107.6%** | +12.6% | ✓ |
| k>=9/10 hard[provenance+risk_limits] EV>=0.0 disoff px>=0.0 | 12 | $38.40 | **+96.3%** | +9.2% | ✓ |
| k>=9/10 hard[provenance+risk_limits] EV>=0.02 disoff px>=0.0 | 12 | $38.40 | **+96.3%** | +9.2% | ✓ |

## 5. Best individual signals (by expected ROI)

Highest model-implied return per $1 staked. `penny` = priced under $0.10, where % ROI looks huge on a tiny stake — treat with care. REALIZED shows the actual outcome where the trade has finished.

| Signal | Ticker | Side | Price | Model prob | EV/contract | Expected ROI | Gates | Realized |
|---:|---|---|---:|---:|---:|---:|---:|---|
| 81 | `KXNBAGAME-26DEC25PHILAL-LAL` | yes | $0.02 **penny** | 0.261 | 0.239 | **+1196.9%** | 9/10 | -50.0% ($-1.25, closed) |
| 220 | `KXNBAGAME-26DEC29LACIND-LAC` | yes | $0.25 | 0.435 | 0.172 | **+68.9%** | 8/10 | open |
| 87 | `KXNBAGAME-26DEC26MEMLAC-LAC` | yes | $0.25 | 0.401 | 0.138 | **+55.3%** | 9/10 | open |
| 110 | `KXNBAGAME-26DEC28CLEBOS-CLE` | yes | $0.21 | 0.324 | 0.102 | **+48.5%** | 9/10 | open |
| 106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | $0.29 | 0.424 | 0.120 | **+41.3%** | 8/10 | open |
| 176 | `KXNBAGAME-26DEC29LACIND-LAC` | yes | $0.32 | 0.448 | 0.112 | **+35.1%** | 8/10 | open |
| 236 | `KXNBAGAME-26DEC31LACCLE-LAC` | yes | $0.25 | 0.343 | 0.080 | **+31.9%** | 8/10 | open |
| 101 | `KXNBAGAME-26DEC27PHILAC-LAC` | yes | $0.29 | 0.382 | 0.078 | **+26.8%** | 9/10 | open |
| 84 | `KXNBAGAME-26DEC26PHXDAL-PHX` | yes | $0.36 | 0.465 | 0.089 | **+24.8%** | 8/10 | open |
| 82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | yes | $0.39 | 0.485 | 0.078 | **+20.1%** | 9/10 | +28.2% ($+0.66, closed) |
| 253 | `KXNBAGAME-26DEC29MILOKC-MIL` | yes | $0.18 | 0.223 | 0.033 | **+18.1%** | 10/10 | open |
| 103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | yes | $0.35 | 0.429 | 0.063 | **+18.0%** | 9/10 | open |
| 105 | `KXNBAGAME-26DEC27MILORL-MIL` | yes | $0.27 | 0.330 | 0.046 | **+17.2%** | 8/10 | open |
| 218 | `KXNBAGAME-26DEC29PHISAC-SAC` | yes | $0.24 | 0.292 | 0.039 | **+16.3%** | 8/10 | open |
| 88 | `KXNBAGAME-26DEC26CHAATL-CHA` | yes | $0.37 | 0.444 | 0.057 | **+15.5%** | 9/10 | open |
| 270 | `KXNBAGAME-26DEC30BOSCHI-CHI` | yes | $0.22 | 0.262 | 0.030 | **+13.8%** | 10/10 | open |
| 230 | `KXNBAGAME-26DEC31MILATL-MIL` | yes | $0.28 | 0.330 | 0.035 | **+12.7%** | 8/10 | open |
| 202 | `KXNBAGAME-26DEC28MINDEN-MIN` | yes | $0.35 | 0.405 | 0.039 | **+11.1%** | 9/10 | open |
| 232 | `KXNBAGAME-26DEC31ORLIND-ORL` | yes | $0.50 | 0.563 | 0.045 | **+9.1%** | 8/10 | open |
| 140 | `KXNBAGAME-26DEC26TORORL-TOR` | yes | $0.41 | 0.462 | 0.035 | **+8.6%** | 10/10 | open |
| 212 | `KXNBAGAME-26DEC29MIADAL-MIA` | yes | $0.47 | 0.526 | 0.039 | **+8.3%** | 9/10 | open |

## Caveats and data quality

- Only 2 finished trades in total — no strategy can be RANKED yet (needs >= 30). All realized ROIs below are PROVISIONAL.
- 2 finished trade(s) have no recorded win/loss outcome; wins are inferred from the sign of stored pnl_usd.
- 1 BET signal(s) priced under $0.10: their expected-ROI % is inflated by the tiny stake (flagged 'penny' in the signal list).
- 22 trade(s) not finished yet (executed/resting) — excluded from realized ROI.
- 120 seed/fixture signal(s) excluded from every aggregate (rule #108).
- MEASURED tier is counterfactual (real outcomes x ladder-stake replay; demo fills unverified; fee ASSUMED 0.07 in the frozen replay spec) and covers only resolved tickers (27 tickers / 14 games).
- Realized PnL is the stored demo-book `pnl_usd` (fees already reflected by the venue); stake = contracts × price. EV uses the approximate fee 0.07·price·(1−price) per contract (see `gates.fee_estimate`).
- Counts: 297 signals stored (120 seed/fixture excluded), 24 trades (2 finished, 22 open).

## Reproduce these numbers

```bash
# refresh the MEASURED tier first (frozen spec, read-only):
python -m savehumanity.settlement_replay__sh5b82e809 \
    --spec strategies_prereg/SH-5B82E809-SETTLEMENT-REPLAY-v2.json \
    --allow-different-db
python -m savehumanity.roi_ranking --db data/savehumanity.db \
    --out-md reports/ROI_RANKINGS.md --out-json data/roi_rankings.json
```

Same DB + same snapshot ⇒ same numbers (the timestamp, and only the timestamp, changes). Verify you used the same inputs by comparing the trade-set SHA-256 above. Related: `savehumanity/leaderboard.py` (permanent demo-book leaderboard), `savehumanity/settlement_replay__sh5b82e809.py` (frozen measured-outcome replay), `savehumanity/gate_tournament.py` (gate-config tournament), `savehumanity/analysis.py` (canonical per-trade ROI).

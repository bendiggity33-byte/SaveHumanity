# ROI RANKINGS — best signals by ROI (simple edition)

_Generated 2026-12-29T06:20:41Z by `savehumanity/roi.py` · payload SHA-256 `4aaa50cdbca5f56b…` · DB SHA-256 `dd56cf124df0bd12…` · Kalshi DEMO only; ASSUMED fee = 0.07 * price*(1-price) per contract (project frozen assumption)._

## 1. Answer in 30 seconds

- **Settled evidence so far: 51 signals, deduped to 27, spanning 14 distinct games.** A group needs >= 30 distinct games to be RANKED — currently **no group is RANKED**, so every ranking below is PROVISIONAL.
- **Bets actually emitted (Book B):** 10 settled bets, net $+2.13 on $23.70 staked (ROI +9.0%), p=0.826175 — **not statistically significant** at this sample size. Treat it as noise until more games settle.
- **Every settled signal, 1 contract each (Book C, headline ROI):** 27 deduped signals, win rate 48.1%, net $-0.73 on $13.32 (ROI -5.5%), p=0.64757.
- **Recorded demo-account exits (Book A):** 2 closed trade(s), net $-0.59
- **Promised vs delivered:** the model-implied EV of the deduped settled signals was $+35.23 at ladder stakes; holding them to settlement delivered $+4.07. The gap is the calibration error to fix — it is not profit.
- **Least-bad slice (still negative — nothing to promote):** SH-STRAT-005-market-slate-neutral-fullgame-v1 by strategy — ROI -5.5% on 14 games. Small slices swing wildly; wait for >= 30 distinct games and a significant p-value.
- **Bottom line: no signal type is proven profitable yet.** Keep collecting settlements; re-run this report as games accumulate.

## 2. The four numbers that must not be mixed up

They look contradictory because they are **different books**. Only B and C use verified settlements; A is what the demo account actually recorded (early exits); D is the model's promise.

| Book | Plain-English meaning | n | Net $ | Cost $ | ROI | Significant? |
|---|---|---:|---:|---:|---:|---|
| A. Recorded demo exits | Closed trades in the demo account (exits before settlement) | 2 | $-0.59 | $4.84 | -12.2% | n/a (recorded) |
| B. BET signals held to settlement | Signals the system actually bet, replayed at real ladder stakes to $1/$0 settlement | 10 | $+2.13 | $+23.70 | +9.0% | no (p=0.826175) |
| C. Every settled signal (1 contract) | Headline basis: each deduped settled signal bought for exactly 1 contract | 27 | $-0.73 | $13.32 | -5.5% | no (p=0.64757) |
| D. Model-implied (promised) | What the model's own EV said the deduped settled signals were worth at ladder stakes — a hypothesis, not cash | 11 ladder bets | $+35.23 | $25.71 | n/a | n/a |

**ROI, in one line:** `ROI% = 100 × net profit ÷ total cost`, after the assumed fee above. Win = $1.00 per contract, lose = $0. Resting/open trades are exposure, never counted as results.

## 3. Rankings — which kinds of signals made money?

Sorted by ROI within each dimension. RANKED requires >= 30 distinct games (signals repeat across cycles and both legs of a game are emitted, so games — not signals — are the honest sample size). Currently 14 settled games: **everything is PROVISIONAL**.

### By strategy

| Rank | Slice | Status | Games | Signals | Win% (95% CI) | Net $ (1 ctr) | Cost $ | ROI% | EV/signal $ | Ladder ROI% | p |
|---:|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | SH-STRAT-005-market-slate-neutral-fullgame-v1 | PROVISIONAL | 14 | 27 | 48% (0.3074,0.6601) | $-0.73 | $13.32 | -5.5% | $-0.03 | +15.8% | 0.64757 |

### By validation gates passed (more gates = supposedly safer)

| Rank | Slice | Status | Games | Signals | Win% (95% CI) | Net $ (1 ctr) | Cost $ | ROI% | EV/signal $ | Ladder ROI% | p |
|---:|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 9/10 | PROVISIONAL | 6 | 6 | 50% (0.1876,0.8124) | $+1.25 | $1.67 | +75.0% | $+0.21 | +27.5% | 0.640005 |
| 2 | 6/10 | PROVISIONAL | 5 | 6 | 67% (0.3,0.9032) | $+0.18 | $3.73 | +4.7% | $+0.03 | +69.5% | 0.946377 |
| 3 | 8/10 | PROVISIONAL | 4 | 5 | 40% (0.1176,0.7693) | $-0.05 | $1.97 | -2.4% | $-0.01 | +10.9% | 0.966938 |
| 4 | 7/10 | PROVISIONAL | 8 | 10 | 40% (0.1682,0.6873) | $-2.11 | $5.95 | -35.4% | $-0.21 | -104.0% | 0.098613 |

### By decision (did the BET filter help? BET vs REJECT)

| Rank | Slice | Status | Games | Signals | Win% (95% CI) | Net $ (1 ctr) | Cost $ | ROI% | EV/signal $ | Ladder ROI% | p |
|---:|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | BET | PROVISIONAL | 9 | 9 | 44% (0.1888,0.7334) | $+1.29 | $2.59 | +49.7% | $+0.14 | +22.1% | 0.659687 |
| 2 | REJECT | PROVISIONAL | 13 | 18 | 50% (0.2903,0.7097) | $-2.01 | $10.73 | -18.8% | $-0.11 | -14.0% | 0.17771 |

### By entry price

| Rank | Slice | Status | Games | Signals | Win% (95% CI) | Net $ (1 ctr) | Cost $ | ROI% | EV/signal $ | Ladder ROI% | p |
|---:|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | $0.50-$0.69 | PROVISIONAL | 9 | 9 | 67% (0.3542,0.8794) | $+0.24 | $5.61 | +4.3% | $+0.03 | +69.5% | 0.821762 |
| 2 | >= $0.70 | PROVISIONAL | 4 | 4 | 75% (0.3006,0.9544) | $-0.06 | $3.01 | -2.1% | $-0.02 | n/a | 0.922929 |
| 3 | < $0.30 | PROVISIONAL | 5 | 5 | 20% (0.0362,0.6245) | $-0.18 | $1.12 | -15.8% | $-0.04 | -39.2% | 0.625307 |
| 4 | $0.30-$0.49 | PROVISIONAL | 9 | 9 | 33% (0.1206,0.6458) | $-0.73 | $3.58 | -20.4% | $-0.08 | +63.5% | 0.765289 |

### By model edge (model probability minus price paid)

| Rank | Slice | Status | Games | Signals | Win% (95% CI) | Net $ (1 ctr) | Cost $ | ROI% | EV/signal $ | Ladder ROI% | p |
|---:|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | edge 0.05-0.14 | PROVISIONAL | 7 | 7 | 57% (0.2505,0.8418) | $+1.57 | $2.32 | +67.8% | $+0.22 | +61.6% | 0.346775 |
| 2 | edge 0.00-0.04 | PROVISIONAL | 2 | 2 | 50% (0.0945,0.9055) | $-0.04 | $1.01 | -4.4% | $-0.02 | -14.0% | 0.874885 |
| 3 | edge < 0 (model below price) | PROVISIONAL | 13 | 16 | 50% (0.28,0.72) | $-1.97 | $9.72 | -20.3% | $-0.12 | n/a | 0.181416 |
| 4 | edge >= 0.15 | PROVISIONAL | 2 | 2 | 0% (0.0,0.6576) | $-0.28 | $0.27 | -105.4% | $-0.14 | -106.1% | 0.005279 |

### By staking tier (confidence ladder)

| Rank | Slice | Status | Games | Signals | Win% (95% CI) | Net $ (1 ctr) | Cost $ | ROI% | EV/signal $ | Ladder ROI% | p |
|---:|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | Low | PROVISIONAL | 11 | 11 | 45% (0.2127,0.7199) | $+1.24 | $3.60 | +34.5% | $+0.11 | +15.8% | 0.718809 |
| 2 | None | PROVISIONAL | 13 | 16 | 50% (0.28,0.72) | $-1.97 | $9.72 | -20.3% | $-0.12 | n/a | 0.181416 |

### By category

| Rank | Slice | Status | Games | Signals | Win% (95% CI) | Net $ (1 ctr) | Cost $ | ROI% | EV/signal $ | Ladder ROI% | p |
|---:|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | NBA | PROVISIONAL | 14 | 27 | 48% (0.3074,0.6601) | $-0.73 | $13.32 | -5.5% | $-0.03 | +15.8% | 0.64757 |

## 4. Every settled signal, ranked by ROI (deduped)

One row per deduped settled signal, best ROI first. A single signal's ROI is mostly the luck of its entry price (buy at $0.27 and win = +250% before fees) — use section 3 to judge skill, this table to audit cases. Full machine-readable table: `data/roi_signals.csv`.

| ROI rank | Ticker | Side | Result | Price $ | Model p | Edge | Gates | Tier | Decision | Net $ (1 ctr) | ROI% |
|---:|---|---|---|---:|---:|---:|---|---|---|---:|---:|
| 1 | KXNBAGAME-26DEC27OKCHOU-OKC | yes | WIN | 0.29 | 0.4241 | +0.134 | 8/10 | Low | BET | $+0.70 | +239.9% |
| 2 | KXNBAGAME-26DEC27CHAMIA-CHA | yes | WIN | 0.35 | 0.429 | +0.079 | 9/10 | Low | BET | $+0.63 | +181.2% |
| 3 | KXNBAGAME-26DEC26CHAATL-CHA | yes | WIN | 0.37 | 0.4435 | +0.073 | 9/10 | Low | BET | $+0.61 | +165.9% |
| 4 | KXNBAGAME-26DEC25OKCMIN-OKC | yes | WIN | 0.39 | 0.485 | +0.095 | 9/10 | Low | BET | $+0.59 | +152.1% |
| 5 | KXNBAGAME-26DEC26DETCHI-DET | yes | WIN | 0.58 | 0.6059 | +0.026 | 6/10 | Low | REJECT | $+0.40 | +69.5% |
| 6 | KXNBAGAME-26DEC27PORDET-DET | yes | WIN | 0.58 | 0.5789 | -0.001 | 6/10 | None | REJECT | $+0.40 | +69.5% |
| 7 | KXNBAGAME-26DEC26TORORL-ORL | yes | WIN | 0.59 | 0.5218 | -0.068 | 7/10 | None | REJECT | $+0.39 | +66.6% |
| 8 | KXNBAGAME-26DEC27MEMLAL-LAL | yes | WIN | 0.62 | 0.58 | -0.040 | 8/10 | None | REJECT | $+0.36 | +58.6% |
| 9 | KXNBAGAME-26DEC26PHXDAL-DAL | yes | WIN | 0.65 | 0.5296 | -0.120 | 6/10 | None | REJECT | $+0.33 | +51.4% |
| 10 | KXNBAGAME-26DEC27INDDEN-DEN | yes | WIN | 0.66 | 0.6401 | -0.020 | 7/10 | None | REJECT | $+0.32 | +49.1% |
| 11 | KXNBAGAME-26DEC27PHILAC-PHI | yes | WIN | 0.75 | 0.5966 | -0.153 | 7/10 | None | REJECT | $+0.24 | +31.6% |
| 12 | KXNBAGAME-26DEC27MILORL-ORL | yes | WIN | 0.76 | 0.6545 | -0.105 | 6/10 | None | REJECT | $+0.23 | +29.9% |
| 13 | KXNBAGAME-26DEC26MEMLAC-MEM | yes | WIN | 0.78 | 0.5835 | -0.197 | 7/10 | None | REJECT | $+0.21 | +26.7% |
| 14 | KXNBAGAME-26DEC27OKCHOU-HOU | yes | lose | 0.72 | 0.5706 | -0.149 | 6/10 | None | REJECT | $-0.73 | -102.0% |
| 15 | KXNBAGAME-26DEC27CHAMIA-MIA | yes | lose | 0.67 | 0.5597 | -0.110 | 7/10 | None | REJECT | $-0.69 | -102.3% |
| 16 | KXNBAGAME-26DEC26CHAATL-ATL | yes | lose | 0.64 | 0.5503 | -0.090 | 7/10 | None | REJECT | $-0.66 | -102.5% |
| 17 | KXNBAGAME-26DEC25OKCMIN-MIN | yes | lose | 0.62 | 0.5094 | -0.111 | 7/10 | None | REJECT | $-0.64 | -102.7% |
| 18 | KXNBAGAME-26DEC26DETCHI-CHI | yes | lose | 0.44 | 0.3835 | -0.057 | 7/10 | None | REJECT | $-0.46 | -103.9% |
| 19 | KXNBAGAME-26DEC27PORDET-POR | yes | lose | 0.44 | 0.4102 | -0.030 | 6/10 | None | REJECT | $-0.46 | -103.9% |
| 20 | KXNBAGAME-26DEC26TORORL-TOR | yes | lose | 0.43 | 0.4672 | +0.037 | 7/10 | Low | REJECT | $-0.45 | -104.0% |
| 21 | KXNBAGAME-26DEC27MEMLAL-MEM | yes | lose | 0.43 | 0.3946 | -0.035 | 8/10 | None | REJECT | $-0.45 | -104.0% |
| 22 | KXNBAGAME-26DEC27INDDEN-IND | yes | lose | 0.37 | 0.3449 | -0.025 | 7/10 | None | REJECT | $-0.39 | -104.4% |
| 23 | KXNBAGAME-26DEC26PHXDAL-PHX | yes | lose | 0.36 | 0.4654 | +0.105 | 8/10 | Low | BET | $-0.38 | -104.5% |
| 24 | KXNBAGAME-26DEC27PHILAC-LAC | yes | lose | 0.29 | 0.3821 | +0.092 | 9/10 | Low | BET | $-0.30 | -105.0% |
| 25 | KXNBAGAME-26DEC27MILORL-MIL | yes | lose | 0.27 | 0.3302 | +0.060 | 8/10 | Low | BET | $-0.28 | -105.1% |
| 26 | KXNBAGAME-26DEC26MEMLAC-LAC | yes | lose | 0.25 | 0.4013 | +0.151 | 9/10 | Low | BET | $-0.26 | -105.2% |
| 27 | KXNBAGAME-26DEC25PHILAL-LAL | yes | lose | 0.02 | 0.2607 | +0.241 | 9/10 | Low | BET | $-0.02 | -107.0% |

## 5. Reproduce this exactly

Offline, no keys, no network. The DB is opened read-only; nothing is traded.

```bash
python -m savehumanity.roi            # regenerate MD/HTML/JSON/CSV
python -m savehumanity.roi --verify-only   # recompute & compare payload SHA-256
python -m pytest tests/test_roi_rankings.py -q
```

| Input | SHA-256 (prefix) | Rows used |
|---|---|---:|
| canonical DB (`data/savehumanity.db`) | `dd56cf124df0bd12…` | 297 signals, 4160 resolutions, 42845 markets, 24 demo trades |
| finals DB (`data/savehumanity.sqlite3`) | `4627bd75b8dfa680…` | S2 settlement source (lowest priority) |
| settlement counts | settled(all)=51, deduped=27, games=14, tickers=27 | by-status: {'seed_excluded': 120, 'settled': 51, 'unresolved_no_evidence': 126} |
| assumptions | fee_rate=0.07, bankroll=$1000.00, 1 unit=$10.00 | payload SHA-256 `4aaa50cdbca5f56bcfc3c479ab522c0c859520b57ac34ebe60d600a6eed18126` |

Same DB files + same code => same payload SHA-256. If a settlement lands tomorrow the hash changes — that is the point: the report is tied to an exact, auditable input snapshot.

## 6. Honest caveats

- Small n: with a handful of games, ROI rankings are mostly noise. PROVISIONAL slices must not be promoted, retired, or sized up.
- The fee is an *assumption* (labelled wherever used); gross ROI is in the JSON/CSV next to net. Losing slices can show ROI below -100% because the assumed fee is charged on top of the lost stake.
- Model-implied EV (Book D) routinely overstates edge if the model is miscalibrated — the D-vs-C gap, not D alone, is the diagnostic.
- Deep dives: `reports/SETTLEMENT_REPLAY__sh5b82e809.md` (frozen 144-config grid), `reports/STRATEGY_LEADERBOARD.md` (recorded book), `reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md` (per-trade reasoning).

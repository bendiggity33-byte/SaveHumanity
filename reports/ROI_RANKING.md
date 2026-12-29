# ROI Ranking — best signals & gate configs, ranked by realized ROI

_Generated 2026-12-29T06:21:12Z by `savehumanity/roi_ranking.py` (roi-ranking-v1) · DB `data/savehumanity.db` sha256 `dd56cf124df0bd12…` · fees ASSUMED (0.07 × price×(1−price)/contract). Demo money only._

## Answer in 30 seconds

- No gate configuration is proven profitable yet: 144 configs tested collapse to 5 distinct books on 51 settled signals (14 games); 0 books are Bonferroni-significant and 0 are stable across both time halves. Treat every ROI below as a hypothesis to test out-of-sample, not a discovered edge.
- Settled evidence: **51 signals** across **14 games / 27 tickers** (signals repeat across cycles and both legs of a game are emitted, so the effective sample is the game count, not the signal count).
- What the live system actually bet (stored BETs, ladder stakes): n=10, net $+2.13 on $23.70 cost = **+9.01%**, p=0.826175 (not significant).
- Best distinct gate book: `k5|prov+risk|ev0.0|disNone|px0.1` — n=9, net $+4.81, ROI **+22.67%**, p=0.654806.

## The 3 ROI numbers people kept confusing — do not blend them

| Number | What it means | When known | Current value |
|---|---|---|---|
| **Expected EV** (model-implied) | Profit *if the model probabilities are exactly right* | Before the game | see `ev_per_contract` in §1 |
| **Realized ROI** (this report) | Money actually won/lost at settlement, ladder stakes, after ASSUMED fees | After settlement | stored-BET +9.01%; best book +22.67% |
| **Recorded trade ROI** | Booked PnL on demo trades closed by early exits | At exit | -12.19% on 2 closed trades |

> Ranking by Expected EV is a *prediction* ranking. Ranking by Realized ROI is *descriptive* (it uses outcomes). §1 shows both ranks side by side so you can see whether the model's favourite signals actually won.

## 1. Best signals by realized ROI (distinct ticker+side, earliest signal)

Every distinct settled signal, ranked by stake-free 1-contract ROI (net $/contract ÷ entry price), so all signals share one footing. `Ladder net $ / ROI` shows what the real 1-unit system would have made (`—` = below first priced tier, no stake). `EV rank` is the ex-ante rank (1 = model liked it most before the game). Cheap longshots dominate ROI% mechanically — a $0.29 winner shows +200%+ even though the same model edge at $0.60 shows far less. Losses show below −100% because the fee is charged on top of the stake. Read net $ and n too.

| ROI rank | Signal | Ticker (side) | Entry $ | Model p | EV $/contract (EV rank) | Gates | Outcome | Net $/contract (1c) | 1-contract ROI | Ladder net $ | Ladder ROI |
|---:|---|---|---:|---:|---:|---|---|---:|---:|---:|---:|
| 1 | 106 | `KXNBAGAME-26DEC27OKCHOU-OKC` (yes) | 0.29 | 0.424 | +0.120 (#3) | 8/10 | WIN | +0.696 | +239.86% | +5.56 | +239.86% |
| 2 | 103 | `KXNBAGAME-26DEC27CHAMIA-CHA` (yes) | 0.35 | 0.429 | +0.063 (#7) | 9/10 | WIN | +0.634 | +181.16% | +4.44 | +181.16% |
| 3 | 88 | `KXNBAGAME-26DEC26CHAATL-CHA` (yes) | 0.37 | 0.444 | +0.057 (#8) | 9/10 | WIN | +0.614 | +165.86% | +3.68 | +165.86% |
| 4 | 82 | `KXNBAGAME-26DEC25OKCMIN-OKC` (yes) | 0.39 | 0.485 | +0.078 (#5) | 9/10 | WIN | +0.593 | +152.14% | +3.56 | +152.14% |
| 5 | 92 | `KXNBAGAME-26DEC26DETCHI-DET` (yes) | 0.58 | 0.606 | +0.009 (#11) | 6/10 | WIN | +0.403 | +69.47% | +1.61 | +69.47% |
| 6 | 97 | `KXNBAGAME-26DEC27PORDET-DET` (yes) | 0.58 | 0.579 | -0.018 (#12) | 6/10 | WIN | +0.403 | +69.47% | — | — |
| 7 | 91 | `KXNBAGAME-26DEC26TORORL-ORL` (yes) | 0.59 | 0.522 | -0.085 (#19) | 7/10 | WIN | +0.393 | +66.62% | — | — |
| 8 | 99 | `KXNBAGAME-26DEC27MEMLAL-LAL` (yes) | 0.62 | 0.580 | -0.057 (#17) | 8/10 | WIN | +0.364 | +58.63% | — | — |
| 9 | 85 | `KXNBAGAME-26DEC26PHXDAL-DAL` (yes) | 0.65 | 0.530 | -0.136 (#24) | 6/10 | WIN | +0.334 | +51.40% | — | — |
| 10 | 95 | `KXNBAGAME-26DEC27INDDEN-DEN` (yes) | 0.66 | 0.640 | -0.036 (#13) | 7/10 | WIN | +0.324 | +49.14% | — | — |
| 11 | 100 | `KXNBAGAME-26DEC27PHILAC-PHI` (yes) | 0.75 | 0.597 | -0.167 (#26) | 7/10 | WIN | +0.237 | +31.58% | — | — |
| 12 | 104 | `KXNBAGAME-26DEC27MILORL-ORL` (yes) | 0.76 | 0.654 | -0.118 (#21) | 6/10 | WIN | +0.227 | +29.90% | — | — |
| 13 | 86 | `KXNBAGAME-26DEC26MEMLAC-MEM` (yes) | 0.78 | 0.584 | -0.208 (#27) | 7/10 | WIN | +0.208 | +26.67% | — | — |
| 14 | 107 | `KXNBAGAME-26DEC27OKCHOU-HOU` (yes) | 0.72 | 0.571 | -0.163 (#25) | 6/10 | LOSS | -0.734 | -101.96% | — | — |
| 15 | 102 | `KXNBAGAME-26DEC27CHAMIA-MIA` (yes) | 0.67 | 0.560 | -0.126 (#22) | 7/10 | LOSS | -0.685 | -102.31% | — | — |
| 16 | 89 | `KXNBAGAME-26DEC26CHAATL-ATL` (yes) | 0.64 | 0.550 | -0.106 (#20) | 7/10 | LOSS | -0.656 | -102.52% | — | — |
| 17 | 83 | `KXNBAGAME-26DEC25OKCMIN-MIN` (yes) | 0.62 | 0.509 | -0.127 (#23) | 7/10 | LOSS | -0.636 | -102.66% | — | — |
| 18 | 93 | `KXNBAGAME-26DEC26DETCHI-CHI` (yes) | 0.44 | 0.384 | -0.074 (#18) | 7/10 | LOSS | -0.457 | -103.92% | — | — |
| 19 | 96 | `KXNBAGAME-26DEC27PORDET-POR` (yes) | 0.44 | 0.410 | -0.047 (#15) | 6/10 | LOSS | -0.457 | -103.92% | — | — |
| 20 | 90 | `KXNBAGAME-26DEC26TORORL-TOR` (yes) | 0.43 | 0.467 | +0.020 (#10) | 7/10 | LOSS | -0.447 | -103.99% | -2.24 | -103.99% |
| 21 | 98 | `KXNBAGAME-26DEC27MEMLAL-MEM` (yes) | 0.43 | 0.395 | -0.053 (#16) | 8/10 | LOSS | -0.447 | -103.99% | — | — |
| 22 | 94 | `KXNBAGAME-26DEC27INDDEN-IND` (yes) | 0.37 | 0.345 | -0.041 (#14) | 7/10 | LOSS | -0.386 | -104.41% | — | — |
| 23 | 84 | `KXNBAGAME-26DEC26PHXDAL-PHX` (yes) | 0.36 | 0.465 | +0.089 (#4) | 8/10 | LOSS | -0.376 | -104.48% | -2.26 | -104.48% |
| 24 | 101 | `KXNBAGAME-26DEC27PHILAC-LAC` (yes) | 0.29 | 0.382 | +0.078 (#6) | 9/10 | LOSS | -0.304 | -104.97% | -2.44 | -104.97% |
| 25 | 105 | `KXNBAGAME-26DEC27MILORL-MIL` (yes) | 0.27 | 0.330 | +0.046 (#9) | 8/10 | LOSS | -0.284 | -105.11% | -2.55 | -105.11% |
| 26 | 87 | `KXNBAGAME-26DEC26MEMLAC-LAC` (yes) | 0.25 | 0.401 | +0.138 (#2) | 9/10 | LOSS | -0.263 | -105.25% | -2.63 | -105.25% |
| 27 | 81 | `KXNBAGAME-26DEC25PHILAL-LAL` (yes) | 0.02 | 0.261 | +0.239 (#1) | 9/10 | LOSS | -0.021 | -106.86% | -2.67 | -106.86% |

### What the model liked most BEFORE each game (top 10 by EV) — and what happened

| EV rank | Signal | Entry $ | Model p | EV $/contract | Outcome | Realized ROI (1c) |
|---:|---|---:|---:|---:|---|---:|
| 1 | 81 (`KXNBAGAME-26DEC25PHILAL-LAL`) | 0.02 | 0.261 | +0.239 | LOSS | -106.86% |
| 2 | 87 (`KXNBAGAME-26DEC26MEMLAC-LAC`) | 0.25 | 0.401 | +0.138 | LOSS | -105.25% |
| 3 | 106 (`KXNBAGAME-26DEC27OKCHOU-OKC`) | 0.29 | 0.424 | +0.120 | WIN | +239.86% |
| 4 | 84 (`KXNBAGAME-26DEC26PHXDAL-PHX`) | 0.36 | 0.465 | +0.089 | LOSS | -104.48% |
| 5 | 82 (`KXNBAGAME-26DEC25OKCMIN-OKC`) | 0.39 | 0.485 | +0.078 | WIN | +152.14% |
| 6 | 101 (`KXNBAGAME-26DEC27PHILAC-LAC`) | 0.29 | 0.382 | +0.078 | LOSS | -104.97% |
| 7 | 103 (`KXNBAGAME-26DEC27CHAMIA-CHA`) | 0.35 | 0.429 | +0.063 | WIN | +181.16% |
| 8 | 88 (`KXNBAGAME-26DEC26CHAATL-CHA`) | 0.37 | 0.444 | +0.057 | WIN | +165.86% |
| 9 | 105 (`KXNBAGAME-26DEC27MILORL-MIL`) | 0.27 | 0.330 | +0.046 | LOSS | -105.11% |
| 10 | 90 (`KXNBAGAME-26DEC26TORORL-TOR`) | 0.43 | 0.467 | +0.020 | LOSS | -103.99% |

## 2. Best gate configurations (distinct books only)

144 frozen configs were replayed; identical bet sets are merged into **5 distinct books**. Ranking all 144 would rank the same bets repeatedly. Books are ordered by the frozen rule (STABLE across both time halves first, then highest net $) — ROI is shown per book, and a book with fewer bets can show a higher ROI% on less money (see book 2). Bonferroni α = 0.000347 (0.05 ÷ 144).

| Book rank | Representative config | #configs merged | Bets (signal ids) | Win% | Net $ | Cost $ | ROI | ROI 95% CI (bootstrap) | p | Stable both halves? | Verdict |
|---:|---|---:|---|---:|---:|---:|---:|---|---:|:--:|---|
| 1 | `k5|prov+risk|ev0.0|disNone|px0.1` | 16 | 9 (82, 84, 87, 88, 101, 103, 105, 106, 140) | 44.4 | +4.81 | 21.20 | +22.67% | [-72.4%, +118.3%] | 0.654806 | no | PROVISIONAL - do not promote |
| 2 | `k9|prov+risk|ev0.0|disNone|px0.1` | 4 | 6 (82, 87, 88, 101, 103, 140) | 50.0 | +4.05 | 14.29 | +28.36% | [-63.8%, +124.0%] | 0.633717 | no | PROVISIONAL - do not promote |
| 3 | `k5|prov+risk|ev0.0|disNone|px0.0` | 16 | 10 (81, 82, 84, 87, 88, 101, 103, 105, 106, 140) | 40.0 | +2.13 | 23.70 | +9.01% | [-75.9%, +98.0%] | 0.826175 | no | PROVISIONAL - do not promote |
| 4 | `k9|prov+risk|ev0.0|disNone|px0.0` | 4 | 7 (81, 82, 87, 88, 101, 103, 140) | 42.9 | +1.38 | 16.79 | +8.23% | [-70.5%, +122.4%] | 0.846218 | no | PROVISIONAL - do not promote |
| 5 | `k5|prov+risk|ev0.0|dis0.15|px0.0` | 104 | 1 (140) | 0.0 | -2.56 | 2.46 | -104.13% | n/a | None | no | PROVISIONAL - do not promote |

## 3. Breakdowns (same settled pool, 1-contract basis)

### By strategy

| Group | n signals | distinct games | Wins | Win% [95% CI] | Net $ (1 contract each) | ROI (1-contract) | Mean EV $/contract | Reliable? |
|---|---:|---:|---:|---|---:|---:|---:|---|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 51 | 14 | 25 | 49.0% [0.36, 0.62] | -1.33 | -5.19% | -0.0264 | YES |

### By category

| Group | n signals | distinct games | Wins | Win% [95% CI] | Net $ (1 contract each) | ROI (1-contract) | Mean EV $/contract | Reliable? |
|---|---:|---:|---:|---|---:|---:|---:|---|
| NBA | 51 | 14 | 25 | 49.0% [0.36, 0.62] | -1.33 | -5.19% | -0.0264 | YES |

### By validation gates passed

| Group | n signals | distinct games | Wins | Win% [95% CI] | Net $ (1 contract each) | ROI (1-contract) | Mean EV $/contract | Reliable? |
|---|---:|---:|---:|---|---:|---:|---:|---|
| 10 | 1 | 1 | 0 | 0.0% [0.00, 0.79] | -0.43 | -104.13% | +0.0353 | NO - small n, do not trust |
| 6 | 10 | 5 | 7 | 70.0% [0.40, 0.89] | +0.45 | +7.12% | -0.0902 | NO - small n, do not trust |
| 7 | 22 | 13 | 9 | 40.9% [0.23, 0.61] | -3.62 | -29.48% | -0.0671 | YES |
| 8 | 12 | 10 | 6 | 50.0% [0.25, 0.75] | +1.01 | +21.12% | +0.0287 | NO - small n, do not trust |
| 9 | 6 | 6 | 3 | 50.0% [0.19, 0.81] | +1.25 | +74.98% | +0.1090 | NO - small n, do not trust |

### By entry-price bucket

| Group | n signals | distinct games | Wins | Win% [95% CI] | Net $ (1 contract each) | ROI (1-contract) | Mean EV $/contract | Reliable? |
|---|---:|---:|---:|---|---:|---:|---:|---|
| $0.10-$0.29 | 7 | 4 | 1 | 14.3% [0.03, 0.51] | -1.01 | -52.73% | +0.0942 | NO - small n, do not trust |
| $0.30-$0.49 | 18 | 10 | 6 | 33.3% [0.16, 0.56] | -1.25 | -17.93% | +0.0167 | NO - small n, do not trust |
| $0.50-$0.69 | 16 | 9 | 12 | 75.0% [0.51, 0.90] | +1.77 | +17.73% | -0.0696 | NO - small n, do not trust |
| $0.70+ | 9 | 5 | 6 | 66.7% [0.35, 0.88] | -0.82 | -12.23% | -0.1588 | NO - small n, do not trust |
| <$0.10 | 1 | 1 | 0 | 0.0% [0.00, 0.79] | -0.02 | -106.86% | +0.2394 | NO - small n, do not trust |

### By ex-ante EV sign (did the model's edge filter winners?)

| Group | n signals | distinct games | Wins | Win% [95% CI] | Net $ (1 contract each) | ROI (1-contract) | Mean EV $/contract | Reliable? |
|---|---:|---:|---:|---|---:|---:|---:|---|
| EV<=0 | 31 | 13 | 16 | 51.6% [0.35, 0.68] | -3.23 | -17.24% | -0.0940 | YES |
| EV>0 | 20 | 11 | 9 | 45.0% [0.26, 0.66] | +1.91 | +28.03% | +0.0785 | YES |

### By stored decision (BET vs REJECT, counterfactual)

| Group | n signals | distinct games | Wins | Win% [95% CI] | Net $ (1 contract each) | ROI (1-contract) | Mean EV $/contract | Reliable? |
|---|---:|---:|---:|---|---:|---:|---:|---|
| BET | 10 | 10 | 4 | 40.0% [0.17, 0.69] | +0.86 | +28.70% | +0.0945 | NO - small n, do not trust |
| REJECT | 41 | 13 | 21 | 51.2% [0.36, 0.66] | -2.19 | -9.70% | -0.0559 | YES |

### Category coverage — where ROI evidence exists, and where it doesn't yet

Markets/resolutions are what Kalshi demo data exists; signals/settled are what our strategies have actually produced and settled there. ROI claims are only possible where settled_signals > 0. Pending tickers are signals awaiting a resolution/final (they enter this ranking automatically once settled — re-run the command in §5).

| Category | Markets | Resolutions | Signals (non-seed) | Settled signals | Pending tickers | Trades |
|---|---:|---:|---:|---:|---:|---:|
| Baseball | 133 | 0 | 0 | 0 | 0 | 0 |
| Commodities | 330 | 0 | 0 | 0 | 0 | 0 |
| Cricket | 56 | 0 | 0 | 0 | 0 | 0 |
| Crypto | 3867 | 137 | 0 | 0 | 0 | 0 |
| Culture | 342 | 0 | 0 | 0 | 0 | 0 |
| Economics | 1720 | 373 | 0 | 0 | 0 | 0 |
| Esports | 1877 | 85 | 0 | 0 | 0 | 0 |
| Finance | 2792 | 0 | 0 | 0 | 0 | 0 |
| Intl Basketball | 943 | 0 | 0 | 0 | 0 | 0 |
| Intl Hockey | 96 | 0 | 0 | 0 | 0 | 0 |
| Mentions | 37 | 0 | 0 | 0 | 0 | 0 |
| Multivariate (MVE) | 1959 | 0 | 0 | 0 | 0 | 0 |
| NBA | 15678 | 612 | 177 | 51 | 50 | 24 |
| NCAA Football | 791 | 565 | 0 | 0 | 0 | 0 |
| NCAA Men's Basketball | 1285 | 606 | 0 | 0 | 0 | 0 |
| NCAA Women's Basketball | 884 | 620 | 0 | 0 | 0 | 0 |
| NFL | 6694 | 616 | 0 | 0 | 0 | 0 |
| NHL | 942 | 26 | 0 | 0 | 0 | 0 |
| Other | 187 | 474 | 0 | 0 | 0 | 0 |
| Perps/Futures | 19 | 6 | 0 | 0 | 0 | 0 |
| Politics | 47 | 0 | 0 | 0 | 0 | 0 |
| Soccer | 1350 | 0 | 0 | 0 | 0 | 0 |
| Tech/Science | 9 | 0 | 0 | 0 | 0 | 0 |
| Tennis | 80 | 0 | 0 | 0 | 0 | 0 |
| Weather | 727 | 40 | 0 | 0 | 0 | 0 |

## 4. Calibration (settled signals)

- Brier score model=0.2048 vs market=0.2138 (n=51; lower is better).

## 5. How to reproduce (exact commands)

```bash
pip install -r requirements.txt
python -m savehumanity.roi_ranking            # rebuild report + JSON + CSVs
python -m savehumanity.roi_ranking --check    # verify stored numbers (exit 1 on drift)
python -m pytest tests/test_roi_ranking.py -q # unit + integration tests
```

- Inputs: canonical DB `data/savehumanity.db` (opened read-only), frozen 144-config grid + staking ladder + settlement resolver reused from `settlement_replay__sh5b82e809` (spec v2, S1>S3>S2).
- Outputs: this file, `data/roi_ranking.json` (full payload), `data/roi_signals.csv` (every distinct settled signal), `data/roi_configs.csv` (distinct books).
- Determinism: bootstrap seed fixed at 42; `--check` ignores only the `generated_at` timestamp.

## 6. Honest caveats

- Effective n is games/tickers, not signals: re-emitted signals and both legs of a game duplicate the same outcome.
- Realized-ROI ranking is ex-post/descriptive. A top-ranked signal is not evidence the model can pick winners live; the ex-ante EV rank (§1) is the predictive claim, and its track record is the outcome column next to it.
- Fees use the project's ASSUMED rate; verify against the current Kalshi fee schedule before trusting net $ to the cent.
- No book is promotable until it is Bonferroni-significant, stable in both time halves, and confirmed out-of-sample on future demo settlements.

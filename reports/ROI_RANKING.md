# ROI ranking — best Kalshi DEMO signals by ROI (simple view)

_Generated 2026-12-29T06:11:26Z by `savehumanity/roi_ranking.py` (roi_ranking-v1-sh591b5e34) · settled-signal-set SHA-256 `00a5824b6c643c44…` · DB SHA-256 `dd56cf124df0bd12…`._

> **Demo money only.** This page recomputes ROI from the canonical DB every run; nothing here is a claim about real-money returns.

## Answer in 30 seconds

- **All settled signals, 1 contract each:** **-5.2%** ROI ($-1.33 net on $25.55 staked, n=51 signals over 14 games, win rate 49.0%).
- **Signals the system actually marked BET:** **+28.7%** ROI on the same 1-contract basis (n=10, $+0.86 on $3.00). The REJECT-marked signals lost money (-9.7%), which is the gate doing its job — at this n.
- **Real demo book (recorded exits only):** -12.2% ($-0.59 on 2 closed trade(s)). Holding the 9 resolved trades to settlement would have been **+22.1%** ($+4.70 on $21.24) — the gap is what the exit rules gave back; neither number overwrites the other.
- **Trust level: PROVISIONAL.** 14 distinct settled games is far below the >=30-game evidence bar used elsewhere in this project. Treat every rank below as a hypothesis to test out-of-sample, not a discovered edge.

## The one ROI definition (used for every number below)

```text
ROI = total net PnL after fees / total cost staked (cost = price * contracts)
fee per contract = fee_rate * price * (1 - price)  [ASSUMED, frozen replay convention]
```

| Flavour | What it is | Where the detail lives |
|---|---|---|
| 1. Recorded demo-trade ROI | Actual closed demo trades with recorded PnL | § Actual demo trades below |
| 2. Settled-signal ROI, 1 contract each | Every verifiably settled signal scored at 1 contract | This page (main ranking) |
| 3. Model-implied ROI | Expected PnL at frozen model probabilities — a hypothesis | `reports/STRATEGY_LEADERBOARD__sh4b843912.md` (gate tournament) |

These three are never averaged together. If a number on this page surprises you, check which flavour it is before comparing it with an older report.

## Best signal groups by ROI

Groups are sorted with sample-size tiers first (RANKED > WATCH > PROVISIONAL), then ROI — so a one-game fluke cannot top a table, and a bigger-sample group can outrank a higher-ROI smaller-sample group on purpose. `Pure ROI rank` shows the naive ROI-only order for transparency. Read `Games` before `ROI`: signals repeat across cycles and both legs of a game appear, so games are the honest sample size.

### By stored decision (BET vs REJECT)

| Tiered rank | Group | Status | Signals | Games | Win% | Net $ | Cost $ | ROI | Pure ROI rank |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | BET | WATCH | 10 | 10 | 40.0% | $+0.86 | $3.00 | **+28.7%** | 1 |
| 2 | REJECT | WATCH | 41 | 13 | 51.2% | $-2.19 | $22.55 | **-9.7%** | 2 |

### By validation gates passed

| Tiered rank | Group | Status | Signals | Games | Win% | Net $ | Cost $ | ROI | Pure ROI rank |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8/10 | WATCH | 12 | 10 | 50.0% | $+1.01 | $4.80 | **+21.1%** | 2 |
| 2 | 7/10 | WATCH | 22 | 13 | 40.9% | $-3.62 | $12.28 | **-29.5%** | 4 |
| 3 | 9/10 | PROVISIONAL | 6 | 6 | 50.0% | $+1.25 | $1.67 | **+75.0%** | 1 |
| 4 | 6/10 | PROVISIONAL | 10 | 5 | 70.0% | $+0.45 | $6.39 | **+7.1%** | 3 |
| 5 | 10/10 | PROVISIONAL | 1 | 1 | 0.0% | $-0.43 | $0.41 | **-104.1%** | 5 |

### By entry price paid

| Tiered rank | Group | Status | Signals | Games | Win% | Net $ | Cost $ | ROI | Pure ROI rank |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | >=$0.50 | WATCH | 25 | 13 | 72.0% | $+0.95 | $16.67 | **+5.7%** | 1 |
| 2 | $0.30–$0.50 | WATCH | 18 | 10 | 33.3% | $-1.25 | $6.95 | **-17.9%** | 2 |
| 3 | $0.10–$0.30 | PROVISIONAL | 7 | 4 | 14.3% | $-1.01 | $1.91 | **-52.7%** | 3 |
| 4 | <$0.10 | PROVISIONAL | 1 | 1 | 0.0% | $-0.02 | $0.02 | **-106.9%** | 4 |

### By stored model EV per contract

| Tiered rank | Group | Status | Signals | Games | Win% | Net $ | Cost $ | ROI | Pure ROI rank |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | EV <$0.02/ct | WATCH | 33 | 13 | 54.5% | $-2.45 | $19.93 | **-12.3%** | 3 |
| 2 | EV >=$0.10/ct | PROVISIONAL | 5 | 3 | 40.0% | $+0.83 | $1.11 | **+75.1%** | 1 |
| 3 | EV $0.05–$0.10/ct | PROVISIONAL | 9 | 6 | 55.6% | $+1.89 | $2.97 | **+63.7%** | 2 |
| 4 | EV $0.02–$0.05/ct | PROVISIONAL | 4 | 3 | 0.0% | $-1.60 | $1.54 | **-104.2%** | 4 |

### By model probability

| Tiered rank | Group | Status | Signals | Games | Win% | Net $ | Cost $ | ROI | Pure ROI rank |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | model 50–60% | WATCH | 18 | 10 | 61.1% | $-1.31 | $12.04 | **-10.9%** | 3 |
| 2 | model >=60% | PROVISIONAL | 6 | 3 | 100.0% | $+1.88 | $4.03 | **+46.6%** | 1 |
| 3 | model 40–50% | PROVISIONAL | 16 | 8 | 50.0% | $+1.79 | $5.96 | **+30.0%** | 2 |
| 4 | model <40% | PROVISIONAL | 11 | 6 | 0.0% | $-3.68 | $3.52 | **-104.5%** | 4 |

### By estimator disagreement

| Tiered rank | Group | Status | Signals | Games | Win% | Net $ | Cost $ | ROI | Pure ROI rank |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | disagreement 0.08–0.15 | PROVISIONAL | 5 | 2 | 60.0% | $+0.31 | $2.61 | **+11.7%** | 1 |
| 2 | disagreement 0.03–0.08 | PROVISIONAL | 6 | 3 | 50.0% | $-0.12 | $3.02 | **-4.0%** | 2 |
| 3 | disagreement >0.15 | PROVISIONAL | 31 | 9 | 48.4% | $-0.76 | $15.32 | **-5.0%** | 3 |
| 4 | disagreement <=0.03 | PROVISIONAL | 9 | 3 | 44.4% | $-0.75 | $4.60 | **-16.2%** | 4 |

### By strategy

| Tiered rank | Group | Status | Signals | Games | Win% | Net $ | Cost $ | ROI | Pure ROI rank |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | SH-STRAT-005-market-slate-neutral-fullgame-v1 | WATCH | 51 | 14 | 49.0% | $-1.33 | $25.55 | **-5.2%** | 1 |

### By market category (from series ticker)

| Tiered rank | Group | Status | Signals | Games | Win% | Net $ | Cost $ | ROI | Pure ROI rank |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | NBA | WATCH | 51 | 14 | 49.0% | $-1.33 | $25.55 | **-5.2%** | 1 |

### By side bought

| Tiered rank | Group | Status | Signals | Games | Win% | Net $ | Cost $ | ROI | Pure ROI rank |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | yes | WATCH | 51 | 14 | 49.0% | $-1.33 | $25.55 | **-5.2%** | 1 |

## Best individual settled signals (1 contract each)

A single signal is a single outcome: a winning cheap contract always tops this list. Use it to audit *what* happened, and the group tables above to decide *what to test next*.

| Rank | Signal | Ticker | Decision | Gates | Price | Model | EV/ct | Outcome | Net/ct $ | ROI |
|---:|---:|---|---|---|---:|---:|---:|---|---:|---:|
| 1 | 106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | BET | 8/10 | $0.29 | 0.42 | $+0.12 | WIN | $+0.70 | +239.9% |
| 2 | 153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | REJECT | 8/10 | $0.30 | 0.41 | $+0.09 | WIN | $+0.69 | +228.4% |
| 3 | 156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | REJECT | 7/10 | $0.30 | 0.42 | $+0.11 | WIN | $+0.69 | +228.4% |
| 4 | 103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | BET | 9/10 | $0.35 | 0.43 | $+0.06 | WIN | $+0.63 | +181.2% |
| 5 | 138 | `KXNBAGAME-26DEC26CHAATL-CHA` | REJECT | 8/10 | $0.35 | 0.43 | $+0.07 | WIN | $+0.63 | +181.2% |
| 6 | 88 | `KXNBAGAME-26DEC26CHAATL-CHA` | BET | 9/10 | $0.37 | 0.44 | $+0.06 | WIN | $+0.61 | +165.9% |
| 7 | 82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | BET | 9/10 | $0.39 | 0.49 | $+0.08 | WIN | $+0.59 | +152.1% |
| 8 | 92 | `KXNBAGAME-26DEC26DETCHI-DET` | REJECT | 6/10 | $0.58 | 0.61 | $+0.01 | WIN | $+0.40 | +69.5% |
| 9 | 97 | `KXNBAGAME-26DEC27PORDET-DET` | REJECT | 6/10 | $0.58 | 0.58 | $-0.02 | WIN | $+0.40 | +69.5% |
| 10 | 91 | `KXNBAGAME-26DEC26TORORL-ORL` | REJECT | 7/10 | $0.59 | 0.52 | $-0.09 | WIN | $+0.39 | +66.6% |

Worst settled signals:

| Rank | Signal | Ticker | Decision | Gates | Price | Outcome | Net/ct $ | ROI |
|---:|---:|---|---|---|---:|---|---:|---:|
| 47 | 139 | `KXNBAGAME-26DEC26CHAATL-ATL` | REJECT | 7/10 | $0.66 | LOSS | $-0.68 | -102.4% |
| 48 | 102 | `KXNBAGAME-26DEC27CHAMIA-MIA` | REJECT | 7/10 | $0.67 | LOSS | $-0.69 | -102.3% |
| 49 | 152 | `KXNBAGAME-26DEC27CHAMIA-MIA` | REJECT | 7/10 | $0.71 | LOSS | $-0.72 | -102.0% |
| 50 | 107 | `KXNBAGAME-26DEC27OKCHOU-HOU` | REJECT | 6/10 | $0.72 | LOSS | $-0.73 | -102.0% |
| 51 | 157 | `KXNBAGAME-26DEC27OKCHOU-HOU` | REJECT | 6/10 | $0.72 | LOSS | $-0.73 | -102.0% |

## Actual demo trades

Recorded = exit PnL stored in the demo book. Hold = counterfactual if held to the verified settlement at the recorded entry (fee ASSUMED). Both are shown; neither replaces the other.

| Hold rank | Trade | Ticker | Side | Ct | Price | Status | Recorded $ | Hold outcome | Hold net $ | Hold ROI |
|---:|---:|---|---|---:|---:|---|---:|---|---:|---:|
| 9 | 1 | `KXNBAGAME-26DEC25PHILAL-LAL` | yes | 125 | $0.02 | closed | $-1.25 | LOSS | $-2.67 | -106.9% |
| 4 | 2 | `KXNBAGAME-26DEC25OKCMIN-OKC` | yes | 6 | $0.39 | closed | $+0.66 | WIN | $+3.56 | +152.1% |
| 5 | 3 | `KXNBAGAME-26DEC26PHXDAL-PHX` | yes | 6 | $0.36 | executed | — | LOSS | $-2.26 | -104.5% |
| 8 | 4 | `KXNBAGAME-26DEC26MEMLAC-LAC` | yes | 10 | $0.25 | executed | — | LOSS | $-2.63 | -105.2% |
| 3 | 5 | `KXNBAGAME-26DEC26CHAATL-CHA` | yes | 6 | $0.37 | executed | — | WIN | $+3.68 | +165.9% |
| 6 | 6 | `KXNBAGAME-26DEC27PHILAC-LAC` | yes | 8 | $0.29 | executed | — | LOSS | $-2.44 | -105.0% |
| 2 | 7 | `KXNBAGAME-26DEC27CHAMIA-CHA` | yes | 7 | $0.35 | executed | — | WIN | $+4.44 | +181.2% |
| 7 | 8 | `KXNBAGAME-26DEC27MILORL-MIL` | yes | 9 | $0.27 | executed | — | LOSS | $-2.55 | -105.1% |
| 1 | 9 | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | 8 | $0.29 | executed | — | WIN | $+5.56 | +239.9% |
| — | 10 | `KXNBAGAME-26DEC28CLEBOS-CLE` | yes | 11 | $0.21 | executed | — | unresolved (unresolved_no_evidence) | — | — |
| — | 11 | `KXNBAGAME-26DEC28MINDEN-MIN` | yes | 14 | $0.35 | executed | — | unresolved (unresolved_no_evidence) | — | — |
| — | 12 | `KXNBAGAME-26DEC29MIADAL-MIA` | yes | 10 | $0.47 | executed | — | unresolved (unresolved_no_evidence) | — | — |
| — | 13 | `KXNBAGAME-26DEC29PHISAC-SAC` | yes | 20 | $0.24 | executed | — | unresolved (unresolved_no_evidence) | — | — |
| — | 14 | `KXNBAGAME-26DEC29LACIND-LAC` | yes | 40 | $0.25 | executed | — | unresolved (unresolved_no_evidence) | — | — |
| — | 15 | `KXNBAGAME-26DEC31MILATL-MIL` | yes | 17 | $0.28 | executed | — | unresolved (unresolved_no_evidence) | — | — |
| — | 16 | `KXNBAGAME-26DEC31ORLIND-ORL` | yes | 10 | $0.50 | executed | — | unresolved (unresolved_no_evidence) | — | — |
| — | 17 | `KXNBAGAME-26DEC31LACCLE-LAC` | yes | 40 | $0.25 | executed | — | unresolved (unresolved_no_evidence) | — | — |
| — | 18 | `KXNBAGAME-26DEC29MIADAL-DAL` | no | 5 | $0.45 | resting | — | unresolved (unresolved_no_evidence) | — | — |
| — | 19 | `KXNBAGAME-26DEC29MIADAL-MIA` | yes | 5 | $0.47 | resting | — | unresolved (unresolved_no_evidence) | — | — |
| — | 20 | `KXNBAGAME-27JAN03MEMORL-MEM` | no | 4 | $0.55 | resting | — | unresolved (unresolved_no_evidence) | — | — |
| — | 21 | `KXNBAGAME-26DEC31ORLIND-IND` | no | 5 | $0.50 | resting | — | unresolved (unresolved_no_evidence) | — | — |
| — | 22 | `KXNBAGAME-26DEC31ORLIND-ORL` | yes | 5 | $0.50 | resting | — | unresolved (unresolved_no_evidence) | — | — |
| — | 23 | `KXNBAGAME-26DEC31MIAOKC-MIA` | no | 4 | $0.52 | resting | — | unresolved (unresolved_no_evidence) | — | — |
| — | 24 | `KXNBAGAME-26DEC28MINDEN-DEN` | yes | 13 | $0.19 | resting | — | unresolved (unresolved_no_evidence) | — | — |

## Cross-checks and coverage

- Coverage: 297 stored signals -> 51 settled (14 games, 27 tickers; seed-excluded 120, unresolved 126). Settlement sources: {'S1_kalshi_resolution': 51}.
- First-signal-per-ticker dedup: -5.5% ROI (n=27) — repeated emissions do not drive the headline.
- Ladder-staked stored-BET cross-check (same code as the frozen replay): +9.0% ($+2.13 on $+23.70, n=10). It differs from the 1-contract BET row only by stake weighting.

## Reproduce this page

```bash
pip install -r requirements.txt
python -m savehumanity.roi_ranking            # regenerate all outputs from data/savehumanity.db
python -m savehumanity.roi_ranking --check    # verify the committed JSON reproduces exactly
```

- Deterministic: no network, no randomness, DB opened read-only. Same DB content => settled-signal-set SHA-256 `00a5824b6c643c44c2f7ff5ca9de59ac823b7b0969f8c5f734ebf4c39ace37ce`.
- Outputs: `reports/ROI_RANKING.md` (this page), `reports/roi_ranking.json` (all numbers), `data/roi_ranking_signals.csv` (every settled signal ranked), `docs/roi_ranking.html` (static page).
- Deeper dives (unchanged): `reports/SETTLEMENT_REPLAY__sh5b82e809.md` (frozen 144-config realized grid), `reports/STRATEGY_LEADERBOARD__sh4b843912.md` (model-implied tournament).

## What this does NOT prove

- Settled signals repeat across cycles and include both legs of a game; signal n overstates independent evidence — always read n_games.
- Fee rate is an ASSUMED frozen convention (0.07), not a verified Kalshi schedule.
- Single-outcome rankings (one signal, one game) cannot prove an edge at this n.

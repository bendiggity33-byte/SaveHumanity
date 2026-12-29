# ROI — THE SIMPLE VERSION (Kalshi DEMO)

_Generated 2026-12-29T06:07:54Z by `python -m savehumanity.roi` · input SHA-256 `c7c021577872b860…` · read-only over `data/savehumanity.db` (tracked in git). Full machine-readable copy: `reports/roi_summary.json`._

> **Demo money only. Nothing here is a trade recommendation.** Two lenses are shown separately and never blended. Signal replay (Lens B) is a counterfactual — it replays recorded signals against verified resolutions; it is NOT the demo book.

## 0. How to read this in 60 seconds

Buy a YES contract at **39¢**. If YES happens you are paid **$1**; if not you get **$0**.

- Win: profit = $1.00 − $0.39 = **+$0.61** (before fees).
- Lose: profit = $0.00 − $0.39 = **−$0.39**.
- **ROI = profit ÷ what you paid.** Win → +$0.61/$0.39 = **+156.4%**. Lose → −100%.
- Kalshi taker fee ≈ `0.07 × price × (1 − price)` per contract ≈ **1.7¢** here; it is subtracted everywhere in this report.
- Ranking signals by ROI rewards cheap longshots (a 2¢ YES that wins returns ~+4800%). That is what ROI *is*; the EV column next to it shows what the model claimed at the time, so you can see whether ROI was luck or edge. Read §3b (BET-only) for the actionable cut.

**Worked example from this database:** signal #106 — `KXNBAGAME-26DEC27OKCHOU-OKC`, side `yes` at $0.29, decision **BET**, result **YES** → PnL $+0.696 per contract, ROI **+239.9%**. This is the exact row you can verify by hand from `signals` + `market_resolutions` in the DB.

## 1. Headline numbers

| Lens | Universe | n | Wins | Win rate | Mean ROI | Σ PnL / contract |
|---|---|---|---|---|---|---|
| A | Actual demo trades (settled) | 2 | 1 | 50.0% | — | $-0.59 total |
| B | Signal replay — ALL resolved signals | 51 | 25 | 49.0% | -8.2% | $-1.33 |
| B | Signal replay — BET signals only | 10 | 4 | 40.0% | +10.8% | $+0.86 |
| B | Signal replay — REJECT signals only | 41 | 21 | 51.2% | -12.9% | $-2.19 |

_Resolved-signal coverage: 51 signal(s) join to `market_resolutions`; 51 replayable; 0 excluded (missing/out-of-range price or unusable result)._

## 2. Lens A — actual Kalshi DEMO trades

Settled/closed trades only (2 of 24). Resting/open = 22 (exposure $+79.22, not results).

| ID | Ticker | Side | Contracts | Entry | Status | PnL $ | ROI |
|---|---|---|---|---|---|---|---|
| 1 | `KXNBAGAME-26DEC25PHILAL-LAL` | yes | 125 | $0.02 | closed | $-1.25 | -50.0% |
| 2 | `KXNBAGAME-26DEC25OKCMIN-OKC` | yes | 6 | $0.39 | closed | $+0.66 | +28.2% |
| 3 | `KXNBAGAME-26DEC26PHXDAL-PHX` | yes | 6 | $0.36 | executed | — (resting) | — |
| 4 | `KXNBAGAME-26DEC26MEMLAC-LAC` | yes | 10 | $0.25 | executed | — (resting) | — |
| 5 | `KXNBAGAME-26DEC26CHAATL-CHA` | yes | 6 | $0.37 | executed | — (resting) | — |
| 6 | `KXNBAGAME-26DEC27PHILAC-LAC` | yes | 8 | $0.29 | executed | — (resting) | — |
| 7 | `KXNBAGAME-26DEC27CHAMIA-CHA` | yes | 7 | $0.35 | executed | — (resting) | — |
| 8 | `KXNBAGAME-26DEC27MILORL-MIL` | yes | 9 | $0.27 | executed | — (resting) | — |
| 9 | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | 8 | $0.29 | executed | — (resting) | — |
| 10 | `KXNBAGAME-26DEC28CLEBOS-CLE` | yes | 11 | $0.21 | executed | — (resting) | — |
| 11 | `KXNBAGAME-26DEC28MINDEN-MIN` | yes | 14 | $0.35 | executed | — (resting) | — |
| 12 | `KXNBAGAME-26DEC29MIADAL-MIA` | yes | 10 | $0.47 | executed | — (resting) | — |
| 13 | `KXNBAGAME-26DEC29PHISAC-SAC` | yes | 20 | $0.24 | executed | — (resting) | — |
| 14 | `KXNBAGAME-26DEC29LACIND-LAC` | yes | 40 | $0.25 | executed | — (resting) | — |
| 15 | `KXNBAGAME-26DEC31MILATL-MIL` | yes | 17 | $0.28 | executed | — (resting) | — |
| 16 | `KXNBAGAME-26DEC31ORLIND-ORL` | yes | 10 | $0.50 | executed | — (resting) | — |
| 17 | `KXNBAGAME-26DEC31LACCLE-LAC` | yes | 40 | $0.25 | executed | — (resting) | — |
| 18 | `KXNBAGAME-26DEC29MIADAL-DAL` | no | 5 | $0.45 | resting | — (resting) | — |
| 19 | `KXNBAGAME-26DEC29MIADAL-MIA` | yes | 5 | $0.47 | resting | — (resting) | — |
| 20 | `KXNBAGAME-27JAN03MEMORL-MEM` | no | 4 | $0.55 | resting | — (resting) | — |
| 21 | `KXNBAGAME-26DEC31ORLIND-IND` | no | 5 | $0.50 | resting | — (resting) | — |
| 22 | `KXNBAGAME-26DEC31ORLIND-ORL` | yes | 5 | $0.50 | resting | — (resting) | — |
| 23 | `KXNBAGAME-26DEC31MIAOKC-MIA` | no | 4 | $0.52 | resting | — (resting) | — |
| 24 | `KXNBAGAME-26DEC28MINDEN-DEN` | yes | 13 | $0.19 | resting | — (resting) | — |

**Lens A verdict:** total PnL $-0.59 on $4.84 staked → ROI **-12.2%**. n is far below the 30-trade bar for RANKED status, so this is **PROVISIONAL and must not be used to promote or retire any strategy.**

## 3. Lens B — best signals, ranked by realized ROI

Every signal whose market later resolved YES/NO, replayed at its recorded price. ROI is per contract (stake-independent). Full list in `reports/roi_summary.json`.

### 3a. All resolved signals — top 25 by ROI

| Rank | Signal | Ticker | Strategy | Gates | Decision | Price | Result | ROI | EV claimed $/ctr |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8/10 | BET | $0.29 | YES | +239.9% | $+0.120 |
| 2 | 156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | REJECT | $0.30 | YES | +228.4% | $+0.109 |
| 3 | 153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8/10 | REJECT | $0.30 | YES | +228.4% | $+0.094 |
| 4 | 138 | `KXNBAGAME-26DEC26CHAATL-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8/10 | REJECT | $0.35 | YES | +181.2% | $+0.068 |
| 5 | 103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9/10 | BET | $0.35 | YES | +181.2% | $+0.063 |
| 6 | 88 | `KXNBAGAME-26DEC26CHAATL-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9/10 | BET | $0.37 | YES | +165.9% | $+0.057 |
| 7 | 82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9/10 | BET | $0.39 | YES | +152.1% | $+0.078 |
| 8 | 92 | `KXNBAGAME-26DEC26DETCHI-DET` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6/10 | REJECT | $0.58 | YES | +69.5% | $+0.009 |
| 9 | 97 | `KXNBAGAME-26DEC27PORDET-DET` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6/10 | REJECT | $0.58 | YES | +69.5% | $-0.018 |
| 10 | 147 | `KXNBAGAME-26DEC27PORDET-DET` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6/10 | REJECT | $0.59 | YES | +66.6% | $-0.028 |
| 11 | 91 | `KXNBAGAME-26DEC26TORORL-ORL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | REJECT | $0.59 | YES | +66.6% | $-0.085 |
| 12 | 142 | `KXNBAGAME-26DEC26DETCHI-DET` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | REJECT | $0.60 | YES | +63.9% | $+0.004 |
| 13 | 141 | `KXNBAGAME-26DEC26TORORL-ORL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8/10 | REJECT | $0.60 | YES | +63.9% | $-0.085 |
| 14 | 135 | `KXNBAGAME-26DEC26PHXDAL-DAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6/10 | REJECT | $0.60 | YES | +63.9% | $-0.122 |
| 15 | 99 | `KXNBAGAME-26DEC27MEMLAL-LAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8/10 | REJECT | $0.62 | YES | +58.6% | $-0.057 |
| 16 | 149 | `KXNBAGAME-26DEC27MEMLAL-LAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8/10 | REJECT | $0.63 | YES | +56.1% | $-0.051 |
| 17 | 85 | `KXNBAGAME-26DEC26PHXDAL-DAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6/10 | REJECT | $0.65 | YES | +51.4% | $-0.136 |
| 18 | 95 | `KXNBAGAME-26DEC27INDDEN-DEN` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | REJECT | $0.66 | YES | +49.1% | $-0.036 |
| 19 | 145 | `KXNBAGAME-26DEC27INDDEN-DEN` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | REJECT | $0.68 | YES | +44.8% | $-0.035 |
| 20 | 154 | `KXNBAGAME-26DEC27MILORL-ORL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6/10 | REJECT | $0.75 | YES | +31.6% | $-0.109 |
| 21 | 100 | `KXNBAGAME-26DEC27PHILAC-PHI` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | REJECT | $0.75 | YES | +31.6% | $-0.167 |
| 22 | 150 | `KXNBAGAME-26DEC27PHILAC-PHI` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | REJECT | $0.75 | YES | +31.6% | $-0.167 |
| 23 | 104 | `KXNBAGAME-26DEC27MILORL-ORL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6/10 | REJECT | $0.76 | YES | +29.9% | $-0.118 |
| 24 | 136 | `KXNBAGAME-26DEC26MEMLAC-MEM` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | REJECT | $0.76 | YES | +29.9% | $-0.189 |
| 25 | 86 | `KXNBAGAME-26DEC26MEMLAC-MEM` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | REJECT | $0.78 | YES | +26.7% | $-0.208 |

### 3b. BET-decision signals only (actionable cut)

10 BET signal(s) have resolutions. Sorted by ROI, best first.

| Rank | Signal | Ticker | Strategy | Gates | Decision | Price | Result | ROI | EV claimed $/ctr |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8/10 | BET | $0.29 | YES | +239.9% | $+0.120 |
| 5 | 103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9/10 | BET | $0.35 | YES | +181.2% | $+0.063 |
| 6 | 88 | `KXNBAGAME-26DEC26CHAATL-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9/10 | BET | $0.37 | YES | +165.9% | $+0.057 |
| 7 | 82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9/10 | BET | $0.39 | YES | +152.1% | $+0.078 |
| 39 | 140 | `KXNBAGAME-26DEC26TORORL-TOR` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 10/10 | BET | $0.41 | NO | -104.1% | $+0.035 |
| 43 | 84 | `KXNBAGAME-26DEC26PHXDAL-PHX` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8/10 | BET | $0.36 | NO | -104.5% | $+0.089 |
| 45 | 101 | `KXNBAGAME-26DEC27PHILAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9/10 | BET | $0.29 | NO | -105.0% | $+0.078 |
| 48 | 105 | `KXNBAGAME-26DEC27MILORL-MIL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8/10 | BET | $0.27 | NO | -105.1% | $+0.046 |
| 50 | 87 | `KXNBAGAME-26DEC26MEMLAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9/10 | BET | $0.25 | NO | -105.2% | $+0.138 |
| 51 | 81 | `KXNBAGAME-26DEC25PHILAL-LAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9/10 | BET | $0.02 | NO | -106.9% | $+0.239 |

### 3c. Worst 10 by ROI (losers stay visible)

| Rank | Signal | Ticker | Strategy | Gates | Decision | Price | Result | ROI | EV claimed $/ctr |
|---|---|---|---|---|---|---|---|---|---|
| 51 | 81 | `KXNBAGAME-26DEC25PHILAL-LAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9/10 | BET | $0.02 | NO | -106.9% | $+0.239 |
| 50 | 87 | `KXNBAGAME-26DEC26MEMLAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9/10 | BET | $0.25 | NO | -105.2% | $+0.138 |
| 49 | 137 | `KXNBAGAME-26DEC26MEMLAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8/10 | REJECT | $0.25 | NO | -105.2% | $+0.148 |
| 48 | 105 | `KXNBAGAME-26DEC27MILORL-MIL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8/10 | BET | $0.27 | NO | -105.1% | $+0.046 |
| 47 | 155 | `KXNBAGAME-26DEC27MILORL-MIL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | REJECT | $0.27 | NO | -105.1% | $+0.051 |
| 46 | 151 | `KXNBAGAME-26DEC27PHILAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8/10 | REJECT | $0.29 | NO | -105.0% | $+0.078 |
| 45 | 101 | `KXNBAGAME-26DEC27PHILAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9/10 | BET | $0.29 | NO | -105.0% | $+0.078 |
| 44 | 144 | `KXNBAGAME-26DEC27INDDEN-IND` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | REJECT | $0.33 | NO | -104.7% | $-0.011 |
| 43 | 84 | `KXNBAGAME-26DEC26PHXDAL-PHX` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8/10 | BET | $0.36 | NO | -104.5% | $+0.089 |
| 42 | 94 | `KXNBAGAME-26DEC27INDDEN-IND` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7/10 | REJECT | $0.37 | NO | -104.4% | $-0.041 |

## 4. Rollups (Lens B)

### 4a. By strategy

| Group | n | Wins | Win rate | Mean ROI | Median ROI | Σ PnL/ctr | Mean EV claimed |
|---|---|---|---|---|---|---|---|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 51 | 25 | 49.0% | -8.2% | -102.0% | $-1.33 | $-0.026 |

### 4b. By gates passed

| Group | n | Wins | Win rate | Mean ROI | Median ROI | Σ PnL/ctr | Mean EV claimed |
|---|---|---|---|---|---|---|---|
| 6/10 | 10 | 7 | 70.0% | +7.4% | +41.5% | $+0.45 | $-0.090 |
| 7/10 | 22 | 9 | 40.9% | -35.2% | -102.3% | $-3.62 | $-0.067 |
| 8/10 | 12 | 6 | 50.0% | +16.7% | -23.9% | $+1.01 | $+0.029 |
| 9/10 | 6 | 3 | 50.0% | +30.3% | +23.6% | $+1.25 | $+0.109 |
| 10/10 | 1 | 0 | 0.0% | -104.1% | -104.1% | $-0.43 | $+0.035 |

### 4c. By category

| Group | n | Wins | Win rate | Mean ROI | Median ROI | Σ PnL/ctr | Mean EV claimed |
|---|---|---|---|---|---|---|---|
| NBA | 51 | 25 | 49.0% | -8.2% | -102.0% | $-1.33 | $-0.026 |

### 4d. By decision (BET vs REJECT)

| Group | n | Wins | Win rate | Mean ROI | Median ROI | Σ PnL/ctr | Mean EV claimed |
|---|---|---|---|---|---|---|---|
| BET | 10 | 4 | 40.0% | +10.8% | -104.3% | $+0.86 | $+0.095 |
| REJECT | 41 | 21 | 51.2% | -12.9% | +26.7% | $-2.19 | $-0.056 |

## 5. Reproduce these numbers

```bash
# from the repo root, clean checkout — no network, no keys, no writes to the DB
python -m savehumanity.roi                       # writes reports/ROI_SIMPLE.md + reports/roi_summary.json
python -m savehumanity.roi --generated-at 2026-12-29T00:00:00Z   # byte-identical markdown on repeat runs
```

- Input fingerprint (SHA-256 over every signal/resolution/trade field used above): `c7c021577872b8603ab83f2f13b8551d948a6e9d818dc69df5f1b515d39c0871`
- The database `data/savehumanity.db` is tracked in git. If your fingerprint differs, your inputs differ — diff the DB before diffing the report.
- Verify: run the command twice; both runs must print the same `input_sha256` and the same metrics. Only `generated_at` changes (override with `--generated-at` to eliminate even that).
- Tests: `python -m pytest tests/test_roi__eab5d488.py -q`
- Longer walkthrough: `docs/ROI_REPRODUCTION.md`

## 6. Honest limitations

- 51 of 51 resolved signals are replayable; all current coverage is NBA full-game markets from one strategy. Do not generalize to weather/politics yet.
- Lens B is hold-to-settlement and ignores exits, partial fills, queue position and the fact that BET-sized stakes (units) are not normalized to dollars here — ROI is per contract by design.
- Fees use the unrounded 7% approximation; actual Kalshi fees round up to the cent.
- ROI rankings are longshot-biased (cheap contracts have huge percentage returns). Use §3b and the EV-claimed column together; never promote a strategy on this table alone (n < 30 ⇒ PROVISIONAL).
- `market_resolutions` proves the market's outcome, not that any order was filled. Lens A is the only actual-money lens and it is tiny.
